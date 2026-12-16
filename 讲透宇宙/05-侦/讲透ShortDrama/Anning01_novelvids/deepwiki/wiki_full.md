# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/images/screenshots/creation-agent-settings.png
- docs/images/screenshots/creation-agent.png
- main.py
- pyproject.toml
- services/media_types.py
- test/test_main_schema_startup.py
- test/test_services/test_media_types.py
- uv.lock
- web/.gitignore
- web/README.md
- web/index.html
- web/package.json
- web/pages/workflow/StepMerge.tsx
- web/public/favicon.ico
- web/src/main.ts
- web/tsconfig.app.json
- web/tsconfig.json
- web/tsconfig.node.json
- web/vite.config.ts

</details>



NovelVids (猫影短剧) is an open-source AI short-drama production platform designed to transform novels or existing videos into generated short-drama episodes. It automates the entire production workflow, from content ingestion and AI-driven analysis to asset generation, storyboarding, multi-modal video generation, and final chapter merging. The platform supports both AI Agent-driven and manual editing workflows, offering flexibility in content creation.

This page provides a high-level overview of NovelVids, its core architecture, and repository structure. For detailed information on specific components and functionalities, please refer to the linked child pages.

Sources:
- [README.md:41-46]()

## Core Capabilities

NovelVids streamlines the short-drama production process with the following key capabilities:

*   **Novel to Project Conversion**: Users can input novels (via text paste or file upload) which are then automatically parsed, chapterized, and analyzed by an AI Agent to extract entities and plan assets. Manual editing options are also available [README.md:80-83]().
*   **Remake Workshop**: Existing videos can be uploaded and processed to detect scenes, extract global characters, settings, and props, and generate professional storyboard prompts. This enables the transformation of existing video content into new short-drama projects [README.md:87-96]().
*   **Asset Management**: The platform automatically extracts and manages characters, scenes, and props, including their aliases and derivative forms. It supports image generation, uploads, and versioning for assets [README.md:97-103]().
*   **Storyboard and Prompt Engineering**: NovelVids offers various storyboarding strategies and generates detailed video prompts that specify timing, environment, character positioning, actions, and sound. It uses explicit tagging for assets and audio references [README.md:105-113]().
*   **Video Generation and Continuity**: The platform supports multi-model video generation, including reference-based and frame-continuous generation. It handles batch video generation, last-frame continuity, and merges individual video clips into complete chapters [README.md:130-137]().
*   **AI Agent for Creation**: A conversational AI Agent, powered by Pydantic AI, allows users to interact with the platform using natural language to query, create, modify, and delete assets and storyboards. It maintains context, manages tool calls, and provides verifiable operation records [README.md:150-159]().

Sources:
- [README.md:77-149]()
- [README.md:150-160]()

## High-Level Architecture

NovelVids employs a layered architecture consisting of a FastAPI backend, a Vue 3 frontend, and an asynchronous AI task execution system.

### Backend (FastAPI)

The backend is built with FastAPI and Python 3.12 [README.md:15-16](). It provides the API endpoints for the frontend and manages all core business logic, data persistence, and AI task orchestration. Key components include:

*   **API Routers**: Define the various API endpoints for interacting with the system [main.py:158]().
*   **Controllers**: Handle requests, interact with services, and prepare responses.
*   **Services**: Encapsulate business logic, such as AI task execution, media management, and data seeding.
*   **Models**: Define the data structures using Tortoise ORM for database interaction [main.py:53-67]().
*   **AI Task Executor**: Manages the lifecycle of AI-driven tasks, including scheduling, execution, and status tracking [main.py:25]().

### Frontend (Vue 3)

The frontend is a Single Page Application (SPA) developed using Vue 3, TypeScript, and Vite [README.md:15-18](). It provides the user interface for interacting with the NovelVids platform.

*   **Vite**: A fast build tool for modern web projects [web/package.json:38]().
*   **Vue Flow**: Used for the infinite canvas feature [web/package.json:19]().
*   **Element Plus**: A Vue 3 UI component library [web/package.json:21]().

### AI Task Execution

The platform heavily relies on asynchronous AI task execution. Tasks such as entity extraction, asset generation, storyboard creation, and video generation are handled by dedicated handlers registered with the `ai_task_executor` [main.py:25-32](). This allows for scalable and non-blocking processing of AI-intensive operations.

### Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface (Frontend)"
        FE_Browser["Web Browser (Vue 3 SPA)"]
    end

    subgraph "Backend (FastAPI)"
        BE_FastAPI["FastAPI Application (main.py)"]
        BE_APIRouter["API Routers (/api/*)"]
        BE_Controllers["Controllers"]
        BE_Services["Services"]
        BE_AITaskExecutor["AI Task Executor (ai_task_executor)"]
        BE_DB["Database (Tortoise ORM)"]
        BE_Storage["Media Storage (OSSProvider)"]
    end

    subgraph "AI Models & External Services"
        AI_LLM["LLM Providers"]
        AI_ImageGen["Image Generation Models"]
        AI_VideoGen["Video Generation Models"]
        AI_AudioGen["Audio Generation Models"]
        External_Storage["External Object Storage"]
    end

    FE_Browser -- "HTTP/S Requests" --> BE_FastAPI
    BE_FastAPI -- "Routes API calls" --> BE_APIRouter
    BE_APIRouter -- "Delegates to" --> BE_Controllers
    BE_Controllers -- "Orchestrates business logic" --> BE_Services
    BE_Services -- "Manages AI tasks" --> BE_AITaskExecutor
    BE_Services -- "Persists/Retrieves data" --> BE_DB
    BE_Services -- "Stores/Retrieves media" --> BE_Storage

    BE_AITaskExecutor -- "Calls AI APIs" --> AI_LLM
    BE_AITaskExecutor -- "Calls AI APIs" --> AI_ImageGen
    BE_AITaskExecutor -- "Calls AI APIs" --> AI_VideoGen
    BE_AITaskExecutor -- "Calls AI APIs" --> AI_AudioGen
    BE_Storage -- "Interacts with" --> External_Storage

    FE_Browser -- "Displays UI" --> User
    User -- "Interacts with" --> FE_Browser
```

Sources:
- [main.py:120-127]()
- [main.py:158]()
- [main.py:25]()
- [main.py:53-67]()
- [web/package.json:19]()
- [web/package.json:21]()
- [web/package.json:38]()
- [README.md:15-18]()

## Repository Layout

The NovelVids repository is structured to separate backend, frontend, and documentation components, facilitating development and maintenance.

```
.
├── api/                  # Backend API routers and handlers
├── auth/                 # Authentication and authorization modules
├── config.py             # Application configuration settings
├── controllers/          # Backend controllers for business logic
├── deploy/               # Deployment configurations (e.g., Docker)
├── docs/                 # Documentation, including images and design docs
├── exceptions/           # Custom exception definitions and handlers
├── main.py               # FastAPI application entry point and lifespan events
├── models/               # Tortoise ORM database models
├── services/             # Core business logic services and AI task handlers
├── test/                 # Backend test suite
├── utils/                # Utility functions and helpers
├── web/                  # Frontend Vue 3 application
│   ├── public/           # Static assets for the frontend
│   ├── src/              # Frontend source code (Vue components, TypeScript)
│   ├── index.html        # Frontend entry HTML file
│   ├── package.json      # Frontend dependencies and scripts
│   └── vite.config.ts    # Vite configuration for frontend development
├── pyproject.toml        # Python project configuration and dependencies
├── README.md             # Project README
└── uv.lock               # uv dependency lock file
```

Sources:
- [main.py]()
- [pyproject.toml]()
- [uv.lock]()
- [README.md]()
- [web/package.json]()
- [web/index.html]()
- [web/vite.config.ts]()

## Getting Started & Configuration

To set up and run NovelVids locally, you'll need to manage Python dependencies, environment variables, and potentially frontend development tools.

For detailed instructions on local setup, dependency management using `uv` and `pyproject.toml`, configuring environment variables in `config.py` and `.env.example`, frontend development with Vite, and running tests, see [Getting Started & Configuration](#1.1).

Sources:
- [pyproject.toml]()
- [uv.lock]()
- [web/vite.config.ts]()

## Application Startup & Lifecycle

The `main.py` file serves as the entry point for the FastAPI application. Its `lifespan` context manager orchestrates critical startup and shutdown procedures.

During startup, the application initializes the Tortoise ORM schema, performs schema compatibility migrations (e.g., `ensure_remake_schema`, `ensure_voice_reference_schema`) to ensure backward compatibility with older database versions [main.py:76-92](), seeds initial data (e.g., media library, model configurations) [main.py:100-103](), registers AI task handlers, and starts the `VideoTaskReconciler` for managing video generation tasks [main.py:69-73](). API routers are mounted under the `/api` prefix [main.py:158]().

For a comprehensive understanding of the application's startup sequence, database migrations, task handler registration, and the role of the `VideoTaskReconciler`, refer to [Application Startup & Lifecycle](#1.2).

Sources:
- [main.py:95-117]()
- [main.py:76-92]()
- [main.py:100-103]()
- [main.py:69-73]()
- [main.py:158]()
- [test/test_main_schema_startup.py:14-47]()

## End-to-End Production Pipeline

The core functionality of NovelVids revolves around its end-to-end production pipeline, which transforms raw input (novels or videos) into finished short-drama episodes. This pipeline involves several stages:

1.  **Novel Import / Video Upload**: Ingesting the source material.
2.  **Chapter Split / Video Understanding**: Breaking down the source into manageable segments and analyzing content.
3.  **Entity Extraction**: Identifying key characters, scenes, and props.
4.  **Asset Generation**: Creating visual and audio assets based on extracted entities.
5.  **Storyboard Generation**: Crafting detailed scene-by-scene descriptions and prompts.
6.  **Video Generation**: Producing video clips for each scene using AI models.
7.  **Chapter Merge**: Combining individual video clips into complete episodes.

Each stage is managed by specific services and AI task handlers within the platform.

For a detailed walkthrough of the content journey, including the specific subsystems responsible for each step, see [End-to-End Production Pipeline](#1.3).

Sources:
- [README.md:43-46]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- config.py
- docs/team-auth-deployment.md
- pyproject.toml
- services/oss/__init__.py
- services/oss/aliyun.py
- services/oss/base.py
- test/test_services/test_oss.py
- uv.lock
- web/.gitignore
- web/README.md
- web/index.html
- web/package.json
- web/pages/workflow/StepMerge.tsx
- web/public/favicon.ico
- web/src/main.ts
- web/tsconfig.app.json
- web/tsconfig.json
- web/tsconfig.node.json
- web/vite.config.ts

</details>



This page details the steps required to set up the NovelVids project locally for development, including dependency management, environment variable configuration, frontend development with Vite, and running tests.

## Local Setup

The NovelVids project uses `uv` for Python dependency management and `npm` (or `yarn`, `pnpm`) for JavaScript dependencies.

### Backend Dependencies

The backend dependencies are managed using `uv` and defined in `pyproject.toml` [pyproject.toml:1-21]().

To install the backend dependencies, navigate to the project root and run:

```bash
uv sync
```

This command will install all the dependencies listed in `pyproject.toml` [pyproject.toml:1-21]() and `uv.lock` [uv.lock:1-79](). The `uv.lock` file [uv.lock:1-79]() ensures reproducible installations by locking specific versions of dependencies.

The core dependencies include:
*   `fastapi`: For building the web API [pyproject.toml:9]().
*   `tortoise-orm`: An async ORM for database interactions [pyproject.toml:18]().
*   `uvicorn`: An ASGI server for running the FastAPI application [pyproject.toml:20]().
*   `asyncpg` or `aiosqlite`: Database drivers for PostgreSQL or SQLite respectively [pyproject.toml:7](), [uv.lock:18-24](). The default `DATABASE_URL` in `config.py` [config.py:26-27]() points to a SQLite database.

Development dependencies, such as `pytest` for testing, are listed under the `[dependency-groups]` section in `pyproject.toml` [pyproject.toml:36-44](). These are installed by `uv sync` by default.

Sources:
* `pyproject.toml`
* `uv.lock`

### Frontend Dependencies

The frontend is a Vue 3 application built with Vite. Its dependencies are defined in `web/package.json` [web/package.json:1-42]().

To install the frontend dependencies, navigate to the `web` directory and run:

```bash
npm install
# or yarn install
# or pnpm install
```

Key frontend dependencies include:
*   `vue`: The core Vue.js framework [web/package.json:24]().
*   `vite`: The build tool and development server [web/package.json:38]().
*   `element-plus`: A Vue 3 UI component library [web/package.json:21]().
*   `pinia`: Vue Store for state management [web/package.json:23]().
*   `vue-router`: For client-side routing [web/package.json:27]().
*   `vitest`: For frontend testing [web/package.json:39]().

Sources:
* `web/package.json`

## Environment Variables

The application's configuration is managed through environment variables, which are loaded via `dotenv` [config.py:6]() into the `Settings` class [config.py:23-139](). A `.env.example` file [.env.example:1-75]() provides a template for common settings. For local development, you should copy `.env.example` to `.env` and modify it as needed.

### Core Configuration

*   `DATABASE_URL`: Specifies the database connection string. Defaults to `sqlite://./data/novelvids.db` [config.py:26-27]().
*   `MEDIA_PATH`: The directory where generated media files (images, videos, audio) are stored. Defaults to `./media` [config.py:95]().
*   `DEBUG`: Enables or disables debug mode. Defaults to `True` [config.py:33]().
*   `GENERATE_SCHEMAS`: Controls whether missing database tables are automatically created on startup. Defaults to `True` [config.py:34]().

### Security Configuration

Several environment variables control HTTP security settings, which are crucial for production deployments.
*   `API_DOCS_ENABLED`: Enables or disables Swagger, ReDoc, and OpenAPI documentation. Defaults to `DEBUG` [config.py:37]().
*   `SECURITY_HEADERS_ENABLED`: Controls HTTP security headers like HSTS and CSP. Defaults to `not DEBUG` [config.py:38-40]().
*   `EXPOSE_INTERNAL_ERRORS`: Prevents internal error messages from being exposed to clients in production. Defaults to `DEBUG` [config.py:41]().
*   `ALLOWED_HOSTS`: A comma-separated list of allowed hostnames for the backend [config.py:42]().
*   `ALLOWED_ORIGINS`: A comma-separated list of allowed origins for CORS [config.py:43-45]().
*   `TRUSTED_PROXY_NETWORKS`: Specifies trusted proxy IP addresses or CIDR ranges [config.py:65-67]().

### Authentication and Team Features

The application supports an optional authentication and team management system, controlled by the `AUTH_ENABLED` environment variable [config.py:103]().
*   `AUTH_ENABLED`: If `True`, authentication and team features are enabled, requiring users to log in. Defaults to `False` [config.py:103]().
*   `SESSION_TTL_HOURS`: The validity period for login sessions in hours [config.py:106]().
*   `SUPER_ADMIN_USERNAME`, `SUPER_ADMIN_PASSWORD`: Credentials for an initial super admin account, created automatically if `AUTH_ENABLED` is `True` and no super admin exists [config.py:109-110]().

### Object Storage (OSS) Configuration

The application supports local disk storage or Aliyun OSS for media files.
*   `OSS_PROVIDER`: Specifies the OSS provider, either `local` or `aliyun` [config.py:113]().
*   `OSS_BUCKET`, `OSS_ENDPOINT`, `OSS_INTERNAL_ENDPOINT`, `OSS_PUBLIC_BASE`, `OSS_ACCESS_KEY_ID`, `OSS_ACCESS_KEY_SECRET`: These variables configure the Aliyun OSS provider [config.py:114-122](). The `AliyunProvider` class [services/oss/aliyun.py:22-201]() uses these settings to sign requests and resolve URLs.

#### OSS Provider Diagram

The following diagram illustrates the interaction between the application and different OSS providers based on configuration.

```mermaid
graph TD
    A[Application] --> B{OSS_PROVIDER configured?};
    B -- "No (local)" --> C[LocalProvider];
    B -- "Yes (aliyun)" --> D[AliyunProvider];

    C -- "resolve_media_url()" --> C1[Returns local path];
    C -- "normalize_media_url()" --> C2[Returns local path];

    D -- "resolve_media_url(key)" --> D1[public_url(key)];
    D -- "resolve_media_url(full_url)" --> D2[Returns full_url];
    D -- "normalize_media_url(full_url)" --> D3[Downgrades to key];
    D -- "sign_form_upload()" --> D4[Returns signed policy for frontend direct upload];
    D -- "put_bytes()/get_bytes()" --> D5[Uses internal_endpoint with V1 signature];

    subgraph LocalProvider
        C1; C2;
    end

    subgraph AliyunProvider
        D1; D2; D3; D4; D5;
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px;
    style D fill:#bbf,stroke:#333,stroke-width:2px;
```
Title: OSS Provider Selection and Media URL Handling
Sources:
* `config.py`
* `services/oss/base.py`
* `services/oss/aliyun.py`
* `test/test_services/test_oss.py`

The `OSSProvider` abstract base class [services/oss/base.py:24-109]() defines the interface for object storage. `LocalProvider` [services/oss/base.py:111-115]() is used when `OSS_PROVIDER` is `local`, and `AliyunProvider` [services/oss/aliyun.py:22-201]() is used for Aliyun OSS. The `oss` singleton [services/oss/base.py:132]() is initialized based on the `OSS_PROVIDER` setting [services/oss/base.py:117-128]().

*   `make_upload_key(team_id, filename)`: Generates a unique key for uploaded objects [services/oss/base.py:17-21]().
*   `resolve_media_url(raw)`: Converts a stored media reference (key or local path) into an accessible URL [services/oss/base.py:135-138](). If OSS is enabled and the reference is a key, it constructs a public URL using `public_url` [services/oss/aliyun.py:53-55](). Otherwise, it returns the raw URL.
*   `normalize_media_url(raw)`: Converts a media URL (potentially signed or full) into a persistent reference (e.g., an OSS key) before saving to the database [services/oss/base.py:141-145](). For Aliyun, this involves downgrading full URLs to just the object key [services/oss/aliyun.py:70-80]().

Sources:
* `config.py`
* `services/oss/base.py`
* `services/oss/aliyun.py`
* `services/oss/__init__.py`
* `test/test_services/test_oss.py`
* `docs/team-auth-deployment.md`

## Frontend Development with Vite

The frontend is a Vue 3 application that uses Vite for development and building.

### Development Server

To start the frontend development server, navigate to the `web` directory and run:

```bash
npm run dev
```

This command starts the Vite development server, typically on `http://localhost:3000` [web/vite.config.ts:7](). The `vite.config.ts` file [web/vite.config.ts:1-20]() configures a proxy to forward `/api` and `/media` requests to the backend server, which is expected to be running on `http://127.0.0.1:9000` [web/vite.config.ts:9-11]().

### Building for Production

To build the frontend for production, run:

```bash
npm run build
```

This command compiles the Vue application into static assets in the `web/dist` directory. The `VITE_API_BASE` environment variable can be used during the build process to specify the backend API's root URL if the frontend is hosted separately from the backend [docs/team-auth-deployment.md:69-73]().

Sources:
* `web/package.json`
* `web/vite.config.ts`
* `docs/team-auth-deployment.md`

## Running Tests

The project includes both backend (Python) and frontend (JavaScript) tests.

### Backend Tests

Backend tests are written using `pytest` and configured in `pyproject.toml` [pyproject.toml:23-34]().

To run all backend tests, navigate to the project root and execute:

```bash
uv run pytest
```

Specific test suites can be run, for example, authentication tests when `AUTH_ENABLED` is true:

```bash
AUTH_ENABLED=true uv run pytest test/test_auth -q --no-cov
```
The `pyproject.toml` [pyproject.toml:23-34]() specifies `asyncio_mode = "auto"` and `asyncio_default_fixture_loop_scope = "session"` for asynchronous test execution. Markers like `real_llm` are used to categorize tests that require specific external resources [pyproject.toml:32-34]().

Sources:
* `pyproject.toml`
* `docs/team-auth-deployment.md`

### Frontend Tests

Frontend tests are written using `vitest`.

To run frontend tests, navigate to the `web` directory and execute:

```bash
npm run test
```

This command runs the tests defined in the `web` directory. The `web/package.json` [web/package.json:9]() defines the `test` script.

Sources:
* `web/package.json`
* `docs/team-auth-deployment.md`

---

# Page: Application Startup & Lifecycle

# Application Startup & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- api/__init__.py
- docs/images/screenshots/creation-agent-settings.png
- docs/images/screenshots/creation-agent.png
- main.py
- models/config.py
- models/novel.py
- models/video.py
- schemas/config.py
- services/media_types.py
- services/schema_compat.py
- services/video/__init__.py
- test/test_api/test_config_api.py
- test/test_main_schema_startup.py
- test/test_services/test_media_types.py
- test/test_services/test_schema_compat.py

</details>



This page details the startup process and lifecycle management of the NovelVids FastAPI application, focusing on `main.py`. It covers database schema initialization, compatibility migrations, data seeding, task handler registration, the `VideoTaskReconciler` service, and API router mounting.

## Application Entry Point

The FastAPI application is initialized in `main.py` [main.py:120-127](). The core of the application's lifecycle is managed by an `asynccontextmanager` named `lifespan` [main.py:95-118](), which handles setup tasks before the application starts serving requests (`yield`) and teardown tasks when the application shuts down.

## Database Initialization and Schema Compatibility

One of the first critical steps during startup is the initialization of the Tortoise ORM and ensuring the database schema is up-to-date and compatible with the application's models.

### Tortoise ORM Initialization

The `_initialize_database_schema` asynchronous function [main.py:76-93]() is responsible for setting up the Tortoise ORM. It configures the database connection using `settings.DATABASE_URL` and registers the application's models [main.py:51-67]().

```python
# main.py
tortoise_config = {
    "connections": {"default": settings.DATABASE_URL},
    "apps": {
        "models": {
            "models": _model_modules,
            "default_connection": "default",
        }
    },
    "use_tz": True,
    "timezone": settings.TIMEZONE,
}

async def _initialize_database_schema() -> None:
    await Tortoise.init(config=tortoise_config)
    # ... schema compatibility and generation ...
```
Sources: [main.py:51-67](), [main.py:76-78]()

### Schema Compatibility Migrations

NovelVids employs a "schema compatibility" mechanism (`services.schema_compat`) to handle database schema updates without a full-fledged migration framework. This is particularly useful for existing installations that might not have a migration history. These functions are designed to be idempotent and add missing columns or tables incrementally.

The following compatibility functions are called during startup:
*   `ensure_remake_schema()`: Adds fields related to the remake feature to `novels` and `ai_tasks` tables [services/schema_compat.py:145-169](). It also creates unique indexes if `include_indexes` is `True` [test/test_services/test_schema_compat.py:184]().
*   `ensure_voice_reference_schema()`: Adds audio library fields to the `audio_references` table [test/test_services/test_schema_compat.py:129-132]().
*   `ensure_creation_agent_schema()`: Adds `supports_tool_calls` to `ai_model_configs` and `deleted_at` columns to several tables (`assets`, `asset_variants`, `scenes`, `creation_agent_conversations`) [services/schema_compat.py:8-32]().
*   `ensure_ai_model_config_schema()`: Adds various fields to `ai_model_configs` such as `supports_json_output`, `task_types`, `api_protocol`, `max_context_characters`, `image_model_type`, `video_model_type`, `pricing`, `thinking`, and `max_tokens` [services/schema_compat.py:35-94]().
*   `ensure_novel_analysis_schema()`: Adds analysis fields and workbench preferences to the `novels` table, including `tags`, `story_outline`, `project_type`, `storyboard_strategy`, `style_key`, `video_model_config_id`, and `narrator_audio_reference_id` [services/schema_compat.py:114-142]().
*   `ensure_usage_record_schema()`: Adds the `duration_seconds` field to the `model_usage_records` table [services/schema_compat.py:97-111]().
*   `ensure_shared_team_columns()`: Ensures team-related columns are present in shared tables [main.py:92]().
*   `ensure_team_schema()`: If authentication is enabled, this function ensures the team schema is up-to-date [main.py:108]().

These compatibility functions are designed to run before `Tortoise.generate_schemas(safe=True)` [main.py:87]() to prevent startup failures on legacy PostgreSQL installations by adding necessary fields first.

### Schema Generation

After compatibility migrations, `Tortoise.generate_schemas(safe=True)` [main.py:87]() is called. The `safe=True` argument ensures that existing tables and columns are not dropped, only new ones are created.

Sources: [main.py:76-93](), [services/schema_compat.py:8-32](), [services/schema_compat.py:35-94](), [services/schema_compat.py:97-111](), [services/schema_compat.py:114-142](), [services/schema_compat.py:145-169](), [test/test_services/test_schema_compat.py:184]()

## Data Seeding

The application can optionally seed initial data into the database:
*   `ensure_media_library_seed_data()`: If `settings.MEDIA_LIBRARY_SEED_ENABLED` is true, this function ensures seed data for the media library is present [main.py:100-101]().
*   `ensure_model_config_seed_data()`: If `settings.MODEL_CONFIG_SEED_ENABLED` is true, this function ensures seed data for AI model configurations is present [main.py:102-103]().

Sources: [main.py:100-103]()

## Authentication and Super Admin Setup

If `settings.AUTH_ENABLED` is true, the application performs additional authentication-related setup:
*   `ensure_team_schema()`: Ensures the team-related schema is in place [main.py:108]().
*   `ensure_super_admin()`: Ensures a super administrator account exists [main.py:109]().

Sources: [main.py:104-109]()

## AI Task Handler Registration

The application registers various AI task handlers with the `ai_task_executor`. These handlers are responsible for processing different types of AI tasks, identified by `AiTaskTypeEnum`.

| Task Type                 | Handler Class                      |
| :------------------------ | :--------------------------------- |
| `AiTaskTypeEnum.extraction` | `ExtractionTaskHandler`            |
| `AiTaskTypeEnum.reference_image` | `AssetReferenceHandler`            |
| `AiTaskTypeEnum.project_analysis` | `ProjectAnalysisTaskHandler`       |
| `AiTaskTypeEnum.storyboard` | `StoryboardTaskHandler`            |
| `AiTaskTypeEnum.creation_agent` | `CreationAgentTaskHandler`         |
| `AiTaskTypeEnum.remake_decomposition` | `RemakeDecompositionTaskHandler`   |

The `ai_task_executor` also handles cleaning up stale (pending/running) tasks from previous process runs by calling `ai_task_executor.fail_stale_on_boot()` [main.py:111](). This ensures task consistency across application restarts.

Sources: [main.py:27-34](), [main.py:111]()

## Video Task Reconciler

The `VideoTaskReconciler` is a crucial service for managing the lifecycle of video generation tasks. It periodically checks the status of ongoing video tasks with external providers and updates their status in the application's database.

During startup, an instance of `VideoTaskReconciler` is created [main.py:69-73](), configured with the `video_controller.query_status` method and an interval defined by `settings.VIDEO_RECONCILE_INTERVAL_SECONDS`. The reconciler is started with `video_task_reconciler.start()` [main.py:112]() within the `lifespan` context and stopped with `video_task_reconciler.stop()` [main.py:116]() during shutdown.

```python
# main.py
video_task_reconciler = VideoTaskReconciler(
    video_controller.query_status,
    interval_seconds=settings.VIDEO_RECONCILE_INTERVAL_SECONDS,
    batch_size=settings.VIDEO_RECONCILE_BATCH_SIZE,
)
```
Sources: [main.py:69-73](), [main.py:112](), [main.py:116]()

## Middleware Configuration

The FastAPI application configures several middleware components to handle cross-cutting concerns:
*   `LocaleMiddleware`: Handles locale-specific settings [main.py:129-131]().
*   `CORSMiddleware`: Manages Cross-Origin Resource Sharing, allowing requests from specified origins [main.py:132-138]().
*   `TrustedHostMiddleware`: If `settings.ALLOWED_HOSTS` is configured, this middleware restricts the hosts the application will respond to [main.py:139-140]().
*   `SecurityHeadersMiddleware`: If `settings.SECURITY_HEADERS_ENABLED` is true, this middleware adds various security headers, including Content Security Policy [main.py:141-146]().

Sources: [main.py:129-146]()

## Exception Handlers

The application registers global exception handlers to provide consistent error responses:
*   `StarletteHTTPException`: Handled by `http_exception_handler` [main.py:149]().
*   `RequestValidationError`: Handled by `validation_exception_handler` [main.py:150]().
*   `DoesNotExist`, `IntegrityError`, `TortoiseValidationError`: Database-related exceptions handled by `database_exception_handler` [main.py:151-153]().
*   `Exception`: A catch-all handler for unhandled exceptions, `global_exception_handler` [main.py:154]().
*   `RemakeError`: Specific error for remake operations, handled by `remake_exception_handler` [main.py:155]().

Sources: [main.py:149-155]()

## API Router Mounting

The application mounts various API routers under the `/api` prefix. This organizes the API endpoints into logical groups.

```python
# main.py
app.include_router(api_router, prefix="/api")

# ... authentication routers ...

if settings.AUTH_ENABLED:
    # ... additional authentication routers ...
```
Sources: [main.py:158](), [main.py:166-173]()

The main `api_router` [api/__init__.py:17]() includes routers for:
*   Novel/Script Management (`/novel`) [api/__init__.py:20]()
*   Chapter Management (`/chapter`) [api/__init__.py:21]()
*   Scene Management (`/scene`) [api/__init__.py:22]()
*   Asset Management (`/asset`) [api/__init__.py:23]()
*   AI Tasks (`/task`) [api/__init__.py:24]()
*   Model Configuration (`/config`) [api/__init__.py:25]()
*   File Management (`/file`) [api/__init__.py:26]()
*   Video Generation (`/video`) [api/__init__.py:27]()
*   Media Library (`/media-library`) [api/__init__.py:28]()
*   Creative Canvas (`/workbench`) [api/__init__.py:29]()
*   Billing (`/billing`) [api/__init__.py:30]()
*   Remake Workshop (`/remake`) [api/__init__.py:31]()
*   Creation Agent (`/creation-agent`) [api/__init__.py:32]()

Additionally, public authentication routes (`auth_public_router`) are always included under `/api/auth` [main.py:161-163](). If `settings.AUTH_ENABLED` is true, further authentication, team, and user management routes are included [main.py:166-173]().

Sources: [main.py:158](), [main.py:161-163](), [main.py:166-173](), [api/__init__.py:17](), [api/__init__.py:20-32]()

## Application Startup Flow

The following diagram illustrates the sequence of operations during the application's startup.

```mermaid
sequenceDiagram
    participant App as "FastAPI Application (main.py)"
    participant Tortoise as "Tortoise ORM"
    participant DB as "Database"
    participant SchemaCompat as "services/schema_compat.py"
    participant AITaskExecutor as "services/ai_task_executor.py"
    participant VideoReconciler as "services/video/reconciler.py"
    participant Auth as "auth/bootstrap.py"

    App->>App: Initialize FastAPI app with lifespan context
    activate App
    App->>App: Call _initialize_database_schema()
    activate App
    App->>Tortoise: Tortoise.init(config)
    Tortoise->>DB: Connect to database
    App->>SchemaCompat: ensure_remake_schema()
    SchemaCompat->>DB: Add/update remake-related columns (idempotent)
    App->>SchemaCompat: ensure_voice_reference_schema()
    SchemaCompat->>DB: Add/update voice reference columns (idempotent)
    App->>SchemaCompat: ensure_creation_agent_schema()
    SchemaCompat->>DB: Add/update creation agent columns (idempotent)
    App->>Tortoise: Tortoise.generate_schemas(safe=True)
    Tortoise->>DB: Create missing tables/columns safely
    App->>SchemaCompat: ensure_ai_model_config_schema()
    SchemaCompat->>DB: Add/update AI model config columns (idempotent)
    App->>SchemaCompat: ensure_novel_analysis_schema()
    SchemaCompat->>DB: Add/update novel analysis columns (idempotent)
    App->>SchemaCompat: ensure_usage_record_schema()
    SchemaCompat->>DB: Add/update usage record columns (idempotent)
    App->>SchemaCompat: ensure_shared_team_columns()
    SchemaCompat->>DB: Add/update shared team columns (idempotent)
    deactivate App

    App->>App: Call remake_upload_service.cleanup_expired()
    App->>App: Call backfill_last_frame_continuity()

    alt MEDIA_LIBRARY_SEED_ENABLED
        App->>App: Call ensure_media_library_seed_data()
        App->>DB: Insert media library seed data
    end

    alt MODEL_CONFIG_SEED_ENABLED
        App->>App: Call ensure_model_config_seed_data()
        App->>DB: Insert model config seed data
    end

    alt AUTH_ENABLED
        App->>SchemaCompat: ensure_team_schema()
        SchemaCompat->>DB: Add/update team schema (idempotent)
        App->>Auth: ensure_super_admin()
        Auth->>DB: Create super admin if not exists
    end

    App->>AITaskExecutor: ai_task_executor.fail_stale_on_boot()
    AITaskExecutor->>DB: Mark stale AI tasks as failed

    App->>VideoReconciler: video_task_reconciler.start()
    VideoReconciler->>VideoReconciler: Start periodic reconciliation loop

    App->>App: Register middleware (Locale, CORS, TrustedHost, SecurityHeaders)
    App->>App: Register exception handlers
    App->>App: Mount API routers under /api

    App->>App: Application ready to serve requests (yield)
    activate App

    ... Application runs ...

    App->>VideoReconciler: video_task_reconciler.stop()
    VideoReconciler->>VideoReconciler: Stop periodic reconciliation loop
    App->>Tortoise: Tortoise.close_connections()
    Tortoise->>DB: Close database connections
    deactivate App
```
Sources: [main.py:95-118](), [main.py:76-93](), [main.py:98-109](), [main.py:111-112](), [main.py:116-117](), [main.py:129-155](), [main.py:158-173]()

## Media Type Registration

The `register_media_mime_types()` function [services/media_types.py:8-11]() is called during application startup to ensure that common media types, such as `.webp`, are correctly recognized by the application and served with the appropriate `Content-Type` header, especially when `nosniff` policies are in place. This prevents browsers from misinterpreting file types.

Sources: [main.py:26](), [services/media_types.py:8-11](), [test/test_services/test_media_types.py:17-19]()

---

# Page: End-to-End Production Pipeline

# End-to-End Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/novel.py
- controllers/novel.py
- controllers/video.py
- prompts/storyboard.py
- schemas/novel.py
- schemas/scene.py
- schemas/video.py
- services/llm/json_output.py
- services/reference/handler.py
- services/storyboard/generator.py
- services/storyboard/handler.py
- services/video/merge.py
- test/test_api/test_novel_api.py
- test/test_controllers/test_novel_controller.py
- test/test_controllers/test_video_controller.py
- test/test_services/test_storyboard_prompts.py
- test/test_services/test_video_media_resolve.py
- test/test_services/test_video_merge.py
- web/src/pages/ShortDramaAgentChapterAssets.spec.ts
- web/src/pages/ShortDramaAgentPage.vue
- web/src/pages/ShortDramaVideoPage.vue

</details>



This page details the end-to-end content production pipeline within NovelVids, from novel import to final video generation and chapter merging. It outlines the key stages, the data flow between them, and the primary subsystems responsible for each step.

## 1. Novel Import and Chapter Splitting

The journey begins with importing a novel or script into the system. This involves uploading a document, which is then processed to extract its content and automatically split it into chapters.

### Implementation Details

1.  **Novel Creation**: A new novel project is initiated via `NovelController.create()` [controllers/novel.py:60-109](). The frontend can provide a `source_key` pointing to an uploaded file in Object Storage Service (OSS) [schemas/novel.py:85-86]().
2.  **Document Analysis**: If a `source_key` is provided, the `analyze_oss_document()` function [controllers/novel.py:77]() is called to read and parse the document. This function extracts the plain text content.
3.  **Chapter Recognition**: The extracted text is then passed to `services.nlp.RegexChapterRecognitionStrategy` [controllers/novel.py:18]() to identify chapter boundaries. This strategy uses regular expressions to detect common chapter title patterns.
4.  **Chapter Validation**: `validate_chapter_split()` [controllers/novel.py:20]() ensures the chapter splitting is logical and valid.
5.  **Persistence**: The novel's content and metadata are saved to the `Novel` model [models/novel.py](), and individual chapters are created as `Chapter` model instances [models/chapter.py]().

### Data Flow

```mermaid
graph TD
    A[User Uploads Document] --> B{NovelController.create};
    B --> C{OSS: analyze_oss_document};
    C --> D[Extracted Text];
    D --> E{RegexChapterRecognitionStrategy};
    E --> F[Chapter Boundaries];
    F --> G{validate_chapter_split};
    G --> H[Novel Model];
    G --> I[Chapter Models];
```

Sources:
* [controllers/novel.py:60-109]()
* [controllers/novel.py:77]()
* [controllers/novel.py:18]()
* [controllers/novel.py:20]()
* [models/novel.py]()
* [models/chapter.py]()
* [schemas/novel.py:85-86]()

## 2. Entity Extraction

After chapter splitting, key entities within the novel's text are extracted. These entities (characters, locations, items) are crucial for maintaining consistency in subsequent AI generation steps.

### Implementation Details

1.  **Trigger**: Entity extraction is typically triggered after a chapter is created or updated.
2.  **Extraction Handler**: The `ExtractionTaskHandler` (not shown in provided files, but implied by `AiTaskTypeEnum.extraction`) processes the chapter text.
3.  **Entity Identification**: An LLM-based extractor identifies named entities and their descriptions.
4.  **Asset Creation**: For each identified entity, an `Asset` model [models/asset.py]() is created or updated. These assets store the canonical name, aliases, description, and asset type (e.g., "人物" for character, "场景" for scene, "物品" for item) [schemas/scene.py:16-25]().
5.  **Asset Association**: Assets are associated with the novel and the specific chapters where they appear.

### Data Flow

```mermaid
graph TD
    A[Chapter Text] --> B{ExtractionTaskHandler};
    B --> C[LLM-based Extractor];
    C --> D[Identified Entities];
    D --> E[Asset Model (Create/Update)];
    E --> F[Novel & Chapter Association];
```

Sources:
* [models/asset.py]()
* [schemas/scene.py:16-25]()

## 3. Asset Generation

Once entities are extracted, visual assets (images) can be generated for them. These images serve as visual references for later video generation.

### Implementation Details

1.  **Asset Selection**: Users can select specific assets for image generation.
2.  **Generation Request**: A request is sent to the `AssetController` (not shown) to generate images for the selected assets.
3.  **Reference Handler**: The `services.reference.handler.ReferenceTaskHandler` (implied by `BaseTaskHandler` in [services/reference/handler.py:24]()) is responsible for executing the image generation task.
4.  **Prompt Engineering**: The handler constructs a prompt for the image generation model, incorporating the asset's description and project-specific style suffixes [services/reference/handler.py:18]().
5.  **Image Generation**: `generate_for_sora_consistency()` [services/reference/handler.py:25]() (or similar function) calls an external image generation service (e.g., OpenAI-compatible, Ark, MiniMax, Dashscope).
6.  **Image Persistence**: The generated images (either as URLs or base64 encoded content) are stored. If OSS is enabled, they are uploaded to OSS; otherwise, they are saved locally [services/reference/handler.py:55-91](). Derivatives (thumbnails, previews) are also generated [services/reference/handler.py:20]().
7.  **Asset Variant Creation**: Each generated image becomes an `AssetVariant` [models/asset_variant.py]() associated with the `Asset`.

### Data Flow

```mermaid
graph TD
    A[Asset Model] --> B{ReferenceTaskHandler};
    B --> C[Prompt Engineering];
    C --> D[Image Generation Service];
    D --> E[Generated Image (URL/Base64)];
    E --> F{_store_asset_image / _save_base64_image};
    F --> G[OSS / Local Storage];
    F --> H[AssetVariant Model];
```

Sources:
* [services/reference/handler.py:24]()
* [services/reference/handler.py:18]()
* [services/reference/handler.py:25]()
* [services/reference/handler.py:55-91]()
* [services/reference/handler.py:20]()
* [models/asset_variant.py]()

## 4. Storyboard Generation

The core creative step where the novel's chapters are transformed into detailed video storyboards (scenes).

### Implementation Details

1.  **Trigger**: Storyboard generation is initiated for a specific chapter.
2.  **Storyboard Task Handler**: The `StoryboardTaskHandler` [services/storyboard/handler.py:24]() processes the request.
3.  **Chapter and Asset Retrieval**: It fetches the `Chapter` content and relevant `Asset`s associated with the novel [services/storyboard/handler.py:47-52]().
4.  **Entity Context Building**: `SceneEntity` objects are created from the `Asset`s, providing names, aliases, descriptions, and asset types [services/storyboard/handler.py:56-67]().
5.  **Creative Constraints**: `creation_memory.for_generation()` [services/storyboard/handler.py:70]() retrieves any creative constraints or rules defined for the project or assets.
6.  **LLM Call**: `generate_storyboard()` [services/storyboard/handler.py:76]() is called, which in turn uses `create_json_completion()` [services/llm/json_output.py:70-81]() to interact with an LLM (e.g., OpenAI-compatible).
    *   The LLM receives a system prompt, asset messages, narrative messages, and constraint messages [test/test_services/test_storyboard_prompts.py:70-94]().
    *   The prompt includes instructions for structured JSON output based on `SoraScenePromptConfig` [schemas/scene.py:64-187]().
    *   `build_storyboard_messages()` [prompts/storyboard.py:210]() constructs the messages for the LLM, incorporating language instructions, entities, and the narrative.
7.  **Storyboard Parsing**: The LLM's JSON output is parsed into a `Storyboard` object (containing `SoraScenePromptConfig` instances for each shot) [schemas/scene.py:64-187]().
8.  **Reference Normalization**: `normalized_storyboard_reference_fields()` [prompts/storyboard.py:217]() ensures that asset mentions within the generated storyboard prompts are correctly formatted (e.g., `@ {CanonicalName}`) [prompts/storyboard.py:164-207]().
9.  **Scene Persistence**: Each `SoraScenePromptConfig` is saved as a `Scene` model instance [models/scene.py](), associated with the chapter [services/storyboard/handler.py:94-102](). The raw prompt JSON and other metadata are stored in the `Scene.metadata` field.

### Data Flow

```mermaid
graph TD
    A[Chapter Content] --> B{StoryboardTaskHandler};
    B --> C[Assets & SceneEntities];
    C --> D[Creative Constraints];
    D --> E{build_storyboard_messages};
    E --> F[LLM (create_json_completion)];
    F --> G[SoraScenePromptConfig JSON];
    G --> H{normalized_storyboard_reference_fields};
    H --> I[Scene Model (Persistence)];
```

Sources:
* [services/storyboard/handler.py:24]()
* [services/storyboard/handler.py:47-52]()
* [services/storyboard/handler.py:56-67]()
* [services/storyboard/handler.py:70]()
* [services/storyboard/handler.py:76]()
* [services/llm/json_output.py:70-81]()
* [test/test_services/test_storyboard_prompts.py:70-94]()
* [schemas/scene.py:64-187]()
* [prompts/storyboard.py:210]()
* [prompts/storyboard.py:217]()
* [prompts/storyboard.py:164-207]()
* [models/scene.py]()
* [services/storyboard/handler.py:94-102]()

## 5. Video Generation

Individual scenes are then used to generate video clips.

### Implementation Details

1.  **Video Generation Request**: A `VideoGenerateRequest` [schemas/video.py:62-78]() is submitted, specifying the `scene_id`, `model_config_id`, and optional parameters like `first_frame_url`, `last_frame_url`, and `reference_media`.
2.  **Video Controller**: The `video_controller.generate()` method [controllers/video.py:75]() handles the request.
3.  **Model Configuration**: It retrieves the AI model configuration using `ai_model_config_controller.get_active()` [controllers/video.py:400]().
4.  **Capabilities Validation**: `validate_selection()` [controllers/video.py:36]() checks if the requested parameters (e.g., resolution, aspect ratio) are supported by the chosen video model.
5.  **Asset Resolution**: `resolve_assets()` [controllers/video.py:33]() and `resolve_image_source()` [controllers/video.py:34]() process any selected asset variants or reference images/videos.
6.  **Reference Media Handling**: `select_referenced_media()` [controllers/video.py:41]() identifies and prepares reference media (images, videos) mentioned in the scene prompt or provided in the request. `reference_mention_syntax()` [controllers/video.py:39]() is used to format these references.
7.  **Last Frame Continuity**: If enabled, `last_frame_service` [controllers/video.py:44]() and `inject_last_frame_continuity_prompt()` [controllers/video.py:47]() ensure visual continuity between scenes by using the last frame of the previous video as a reference for the current one.
8.  **Voice References**: `resolve_voice_references()` [controllers/video.py:50]() handles any audio references for narration or dialogue.
9.  **Prompt Composition**: `_compose_video_prompt()` [controllers/video.py:163-175]() combines the scene prompt, reference media mentions, and project style suffixes to create the final prompt for the video generation model.
10. **Video Provider Call**: `get_generator()` [controllers/video.py:29]() returns a video generator instance, which then calls its `submit()` method to send the generation request to the external video AI service (e.g., Seedance, MiniMax, Sora, Vidu, Veo).
11. **Video Record Creation**: A `Video` model instance [models/video.py]() is created with a `pending` status and an `external_task_id` [test/test_controllers/test_video_controller.py:75-85]().
12. **Status Polling**: The frontend polls the `video_controller.query_status()` (not shown) to get updates on the video generation progress.
13. **Video Download & Persistence**: Once generation is complete, the remote video URL is downloaded to local storage or uploaded to OSS via `_download_video()` [controllers/video.py:89-127]().
14. **Poster Generation**: `video_poster_service.extract_and_store()` [controllers/video.py:79]() generates and stores poster images for the video.
15. **Last Frame Persistence**: If `return_last_frame` is true, the last frame of the generated video is downloaded and persisted via `_download_last_frame()` [controllers/video.py:130-160]() for use in the next scene.
16. **Metadata Resolution**: `VideoOut` and `VideoQueryOut` schemas [schemas/video.py:99-131]() resolve media URLs stored in `metadata` (e.g., `first_frame_url`, `last_frame_url`, `poster_url`, `reference_media`) to public URLs [schemas/video.py:8-36]().

### Data Flow

```mermaid
graph TD
    A[Scene Model] --> B{VideoGenerateRequest};
    B --> C{video_controller.generate};
    C --> D[AI Model Config];
    C --> E[Capabilities Validation];
    C --> F[Asset Resolution];
    C --> G[Reference Media Handling];
    C --> H[Last Frame Continuity];
    C --> I[Voice References];
    C --> J{_compose_video_prompt};
    J --> K[Video AI Service (get_generator.submit)];
    K --> L[Video Model (Pending)];
    L --> M[Frontend Polling];
    M --> N[Video AI Service (Query Status)];
    N --> O[Video URL / Last Frame URL];
    O --> P{_download_video / _download_last_frame};
    P --> Q[OSS / Local Storage];
    P --> R[Video Model (Completed)];
    R --> S[Video Poster Generation];
    S --> T[VideoOut / VideoQueryOut (URL Resolution)];
```

Sources:
* [schemas/video.py:62-78]()
* [controllers/video.py:75]()
* [controllers/video.py:400]()
* [controllers/video.py:36]()
* [controllers/video.py:33]()
* [controllers/video.py:34]()
* [controllers/video.py:41]()
* [controllers/video.py:39]()
* [controllers/video.py:44]()
* [controllers/video.py:47]()
* [controllers/video.py:50]()
* [controllers/video.py:163-175]()
* [controllers/video.py:29]()
* [models/video.py]()
* [test/test_controllers/test_video_controller.py:75-85]()
* [controllers/video.py:89-127]()
* [controllers/video.py:79]()
* [controllers/video.py:130-160]()
* [schemas/video.py:99-131]()
* [schemas/video.py:8-36]()

## 6. Chapter Merge

Finally, individual video clips for a chapter are merged into a single, cohesive video.

### Implementation Details

1.  **Merge Request**: A `VideoMergeRequest` [schemas/video.py:136-140]() is sent, specifying the `chapter_id`.
2.  **Video Merger Service**: The `services.video.merge.video_merger` [controllers/video.py:52]() handles the merging process.
3.  **Video Retrieval**: It retrieves all completed `Video` instances associated with the given `Chapter`.
4.  **Merging Logic**: The service concatenates the video files in the correct sequence.
5.  **Output Persistence**: The merged video is saved to storage (OSS or local).
6.  **Metadata Update**: The `Chapter` model is updated with the `merged_url` and other relevant metadata.
7.  **Poster Generation**: Posters for the merged video are generated and stored.
8.  **Response**: A `VideoMergeOut` [schemas/video.py:143-156]() schema returns the URL of the merged video and its posters, with media URLs resolved to public access.

### Data Flow

```mermaid
graph TD
    A[Chapter ID] --> B{VideoMergeRequest};
    B --> C{video_merger};
    C --> D[Completed Video Models];
    D --> E[Video Merging Logic];
    E --> F[Merged Video File];
    F --> G[OSS / Local Storage];
    G --> H[Chapter Model (Update)];
    H --> I[Merged Video Poster Generation];
    I --> J[VideoMergeOut (URL Resolution)];
```

Sources:
* [schemas/video.py:136-140]()
* [controllers/video.py:52]()
* [schemas/video.py:143-156]()

---

# Page: Backend Architecture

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

# Page: Data Models & Schemas

# Data Models & Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/scene.py
- api/workbench.py
- models/config.py
- models/creation_agent.py
- models/novel.py
- models/scene.py
- schemas/config.py
- schemas/workbench.py
- services/schema_compat.py
- test/test_api/test_config_api.py
- test/test_api/test_workbench_api.py
- test/test_services/test_schema_compat.py
- utils/enums.py
- web/src/api.test.ts

</details>



This page details the Tortoise ORM models and Pydantic schemas used throughout the NovelVids backend. It covers the core data structures for managing novels, chapters, scenes, AI-generated assets, videos, and AI tasks, along with supporting models for configuration, audio references, digital humans, and remake sources. It also explains the base and lifecycle mixins that provide common functionality and the `schema_compat` module for runtime database migrations.

## Tortoise ORM Models

The application uses Tortoise ORM for asynchronous database interactions. Models define the structure of the data stored in the database, including fields, relationships, and metadata.

### Core Content Models

These models represent the primary content entities within NovelVids.

#### `Novel`
Represents a novel or script, serving as the top-level container for a project.
[models/novel.py:11-108]()

```mermaid
erDiagram
    Novel {
        int id PK
        string name
        string author
        string cover
        text description
        text content
        int total_chapters
        json tags
        text story_outline
        string project_type
        text project_setting
        string storyboard_strategy
        text storyboard_setting
        string style_key
        string workflow_kind
        string aspect_ratio
        string resolution
        text custom_style_prompt
        string creation_idempotency_key
        string creation_payload_hash
        int video_model_config_id FK
        int narrator_audio_reference_id FK
        int team_id FK
        int created_by FK
        datetime created_at
        datetime updated_at
    }
```
Sources: [models/novel.py:11-108]()

#### `Chapter`
Represents a chapter within a novel.
```mermaid
erDiagram
    Chapter {
        int id PK
        int novel_id FK
        int number
        string name
        text content
        datetime created_at
        datetime updated_at
    }
    Novel ||--o{ Chapter : "contains"
```
Sources: [models/chapter.py:11-30]()

#### `Scene`
Represents a single scene or shot within a chapter. Scenes can have associated assets and videos. The `RecoverableModel` mixin allows for soft deletion and restoration.
[models/scene.py:12-40]()

```mermaid
erDiagram
    Scene {
        int id PK
        int chapter_id FK
        int sequence
        text description
        json prompt_params
        text prompt
        float duration
        int status
        json metadata
        datetime created_at
        datetime updated_at
        datetime deleted_at
    }
    Chapter ||--o{ Scene : "contains"
```
Sources: [models/scene.py:12-40]()

#### `Asset`
Represents an AI-generated or uploaded asset (e.g., character, scene, item). Assets can have multiple variants.
```mermaid
erDiagram
    Asset {
        int id PK
        int novel_id FK
        int type
        string name
        string description
        int source
        string object_key
        string storage_provider
        string mime_type
        int size_bytes
        int width
        int height
        json source_chapters
        int team_id FK
        int created_by FK
        datetime created_at
        datetime updated_at
        datetime deleted_at
    }
    Novel ||--o{ Asset : "has"
    Scene }o--o{ Asset : "uses"
```
Sources: [models/asset.py:12-54]()

#### `AssetVariant`
Represents a specific variant of an asset, such as a different image for a character.
```mermaid
erDiagram
    AssetVariant {
        int id PK
        int asset_id FK
        string object_key
        string storage_provider
        string mime_type
        int size_bytes
        int width
        int height
        string prompt
        json metadata
        datetime created_at
        datetime updated_at
        datetime deleted_at
    }
    Asset ||--o{ AssetVariant : "has"
```
Sources: [models/asset.py:57-60]()

#### `Video`
Represents a generated video for a scene.
```mermaid
erDiagram
    Video {
        int id PK
        int novel_id FK
        int chapter_id FK
        int scene_id FK
        string object_key
        string storage_provider
        string mime_type
        int size_bytes
        float duration
        int width
        int height
        string prompt
        json metadata
        int status
        datetime created_at
        datetime updated_at
    }
    Novel ||--o{ Video : "has"
    Chapter ||--o{ Video : "has"
    Scene ||--o{ Video : "has"
```
Sources: [models/video.py:11-27]()

### AI Task & Configuration Models

These models manage AI task execution and model configurations.

#### `AiTask`
Records the details and status of an AI task.
```mermaid
erDiagram
    AiTask {
        int id PK
        int novel_id FK
        int chapter_id FK
        int scene_id FK
        int type
        int status
        string stage
        int progress
        string error_message
        json payload
        json result
        int team_id FK
        int created_by FK
        datetime created_at
        datetime updated_at
    }
    Novel ||--o{ AiTask : "generates"
    Chapter ||--o{ AiTask : "generates"
    Scene ||--o{ AiTask : "generates"
```
Sources: [models/ai_task.py:11-40]()

#### `AiModelConfig`
Stores configuration for various AI models, including API keys, base URLs, and supported capabilities.
[models/config.py:8-99]()

```mermaid
erDiagram
    AiModelConfig {
        int id PK
        int task_type
        json task_types
        string name
        string base_url
        string api_key
        string model
        string api_protocol
        string image_model_type
        string video_model_type
        boolean is_active
        int concurrency
        boolean supports_json_output
        boolean supports_tool_calls
        int max_context_characters
        string thinking
        int max_tokens
        json pricing
        string scope
        int team_id FK
        datetime created_at
        datetime updated_at
    }
```
Sources: [models/config.py:8-99]()

#### `GeneralConfig`
Stores application-level general configurations, such as the default prompt language. This is a singleton model.
[models/config.py:102-113]()

```mermaid
erDiagram
    GeneralConfig {
        int id PK
        string prompt_language
        datetime created_at
        datetime updated_at
    }
```
Sources: [models/config.py:102-113]()

### Other Models

#### `AudioReference`
Stores references to audio files, used for voiceovers or background music.
```mermaid
erDiagram
    AudioReference {
        int id PK
        int novel_id FK
        string name
        string object_key
        string storage_provider
        string mime_type
        int size_bytes
        float duration
        string source
        int team_id FK
        int created_by FK
        datetime created_at
        datetime updated_at
    }
    Novel ||--o{ AudioReference : "has"
```
Sources: [models/audio_reference.py:11-26]()

#### `DigitalHuman`
Represents digital human assets.
```mermaid
erDiagram
    DigitalHuman {
        int id PK
        string name
        string description
        string avatar_url
        string provider
        string provider_id
        string gender
        string language
        string voice_type
        string voice_id
        string style_id
        json metadata
        int team_id FK
        int created_by FK
        datetime created_at
        datetime updated_at
    }
```
Sources: [models/digital_human.py:11-18]()

#### `RemakeSource`
Represents a source video or media file used for the remake pipeline.
```mermaid
erDiagram
    RemakeSource {
        int id PK
        int novel_id FK
        int chapter_id FK
        int episode_number
        string source_kind
        string object_key
        string storage_provider
        string original_filename
        string mime_type
        int size_bytes
        float duration_seconds
        int width
        int height
        string media_status
        int analysis_task_id FK
        int team_id FK
        int created_by FK
        datetime created_at
        datetime updated_at
    }
    Novel ||--o{ RemakeSource : "has"
    Chapter ||--o{ RemakeSource : "has"
    AiTask ||--o{ RemakeSource : "analyzes"
```
Sources: [models/remake_source.py:11-44]()

#### `UsageRecord`
Records usage of AI models for billing purposes.
```mermaid
erDiagram
    UsageRecord {
        int id PK
        int team_id FK
        int user_id FK
        int ai_model_config_id FK
        int ai_task_id FK
        string task_type
        string model_name
        string api_protocol
        string usage_type
        float input_tokens
        float output_tokens
        float input_price
        float output_price
        float total_price
        string currency
        float duration_seconds
        datetime created_at
    }
    AiModelConfig ||--o{ UsageRecord : "used_by"
    AiTask ||--o{ UsageRecord : "recorded_for"
```
Sources: [models/usage_record.py:11-36]()

### Creation Agent Models

These models support the Creation Agent functionality.
[models/creation_agent.py:8-85]()

```mermaid
erDiagram
    AgentSettings {
        int id PK
        json configuration
        datetime created_at
        datetime updated_at
    }
    AgentConversation {
        int id PK
        datetime deleted_at
        int novel_id FK
        int created_by FK
        int team_id FK
        uuid active_task_id
        text summary
        int summary_until_id
        datetime created_at
        datetime updated_at
    }
    AgentMessage {
        int id PK
        int conversation_id FK
        int task_id FK
        uuid request_id
        string request_hash
        string role
        text content
        json run_input
        json native_messages
        json events
        json usage
        json model_snapshot
        int billing_record_id FK
        datetime created_at
        datetime updated_at
    }
    PromptChange {
        int id PK
        int novel_id FK
        int task_id FK
        string tool_call_id
        string request_hash
        json changes
        datetime reverted_at
        datetime created_at
        datetime updated_at
    }
    CreationConstraint {
        int id PK
        int novel_id FK
        int source_message_id FK
        string fingerprint
        text content
        text source_quote
        json scope
        int supersedes_id
        int superseded_by_id
        datetime created_at
        datetime updated_at
    }
    AgentContextCheckpoint {
        int id PK
        int conversation_id FK
        int message_id
        int until_message_id
        string kind
        text content
        json payload
        datetime created_at
        datetime updated_at
    }

    Novel ||--o{ AgentConversation : "has"
    Novel ||--o{ PromptChange : "has"
    Novel ||--o{ CreationConstraint : "has"
    AgentConversation ||--o{ AgentMessage : "has"
    AgentConversation ||--o{ AgentContextCheckpoint : "has"
    AiTask ||--o{ AgentMessage : "generates"
    AiTask ||--o{ PromptChange : "generates"
    AgentMessage ||--o{ CreationConstraint : "defines"
```
Sources: [models/creation_agent.py:8-85]()

### Base and Lifecycle Mixins

#### `AbstractBaseModel`
A base model providing common fields like `id`, `created_at`, and `updated_at`.
Sources: [models/_base.py:7-13]()

#### `RecoverableModel`
Extends `AbstractBaseModel` with a `deleted_at` field for soft deletion and an `ActiveObjects` manager to filter out deleted records by default.
[models/_lifecycle.py:10-20]()

```mermaid
classDiagram
    direction LR
    AbstractBaseModel <|-- RecoverableModel
    class AbstractBaseModel {
        +int id
        +datetime created_at
        +datetime updated_at
    }
    class RecoverableModel {
        +datetime deleted_at
        +ActiveObjects objects
        +ActiveObjects with_deleted()
    }
```
Sources: [models/_base.py:7-13](), [models/_lifecycle.py:10-20]()

## Pydantic Schemas

Pydantic schemas are used for data validation and serialization/deserialization, primarily for API requests and responses. They mirror the structure of the Tortoise ORM models but are tailored for API interactions.

### `schemas/config.py`
Defines Pydantic schemas for `AiModelConfig` and related capabilities.
[schemas/config.py:12-114]()

```mermaid
classDiagram
    direction LR
    BaseModel <|-- AiModelConfigProperties
    AiModelConfigProperties <|-- AiModelConfigCreate
    AiModelConfigCreate <|-- AiModelConfigUpdate
    AiModelConfigProperties <|-- AiModelConfigPatch
    AiModelConfigProperties <|-- AiModelConfigOut
    BaseModel <|-- ImageGenerationCapabilitiesOut
    BaseModel <|-- ImageGenerationModelOut
    BaseModel <|-- VideoGenerationCapabilitiesOut

    class AiModelConfigProperties {
        +Optional[int] task_type
        +Optional[list[int]] task_types
        +Optional[str] name
        +Optional[str] base_url
        +Optional[str] api_key
        +Optional[str] model
        +ImageApiProtocol api_protocol
        +Optional[ImageModelTypeEnum] image_model_type
        +Optional[VideoGenerationModelTypeEnum] video_model_type
        +Optional[bool] is_active
        +Optional[int] concurrency
        +Optional[bool] supports_json_output
        +bool supports_tool_calls
        +Optional[int] max_context_characters
        +Optional[Literal["enabled", "disabled"]] thinking
        +Optional[int] max_tokens
        +Optional[dict] pricing
        +Optional[str] scope
        +Optional[int] team_id
    }
    class AiModelConfigCreate {
        +int task_type
        +list[int] task_types
        +str name
        +str base_url
        +str api_key
        +str model
    }
    class AiModelConfigUpdate
    class AiModelConfigPatch
    class AiModelConfigOut {
        +int id
        +int task_type
        +list[int] task_types
        +str name
        +bool is_active
        +int concurrency
        +bool supports_json_output
        +Optional[int] max_context_characters
        +ImageApiProtocol api_protocol
    }
    class ImageGenerationCapabilitiesOut {
        +list[str] clarities
        +list[str] aspect_ratios
        +list[str] output_formats
        +list[int] generation_counts
        +str default_clarity
        +str default_aspect_ratio
        +str default_output_format
        +int default_generation_count
    }
    class ImageGenerationModelOut {
        +int config_id
        +str name
        +str model
        +ImageModelTypeEnum model_type
        +int concurrency
        +Optional[dict] pricing
        +ImageGenerationCapabilitiesOut capabilities
    }
    class VideoGenerationCapabilitiesOut {
        +list[str] resolutions
        +list[str] aspect_ratios
        +dict[str, list[str]] aspect_ratios_by_mode
        +list[str] output_formats
        +list[str] generation_modes
        +int duration_min
        +int duration_max
        +bool supports_auto_duration
        +bool supports_audio
        +int max_reference_images
        +int max_reference_videos
        +int max_reference_audios
        +int reference_video_duration_max
        +int reference_video_total_duration_max
        +int reference_audio_duration_max
        +int reference_audio_total_duration_max
        +int reference_audio_duration_min
        +Optional[int] max_request_size_mb
        +Optional[str] system_audio_asset_scheme
        +bool supports_audio_data_uri
        +bool supports_temporary_file_upload
        +Optional[int] input_output_video_duration_max
        +Optional[int] reference_video_side_min
        +Optional[int] reference_video_side_max
        +bool supports_return_last_frame
        +list[str] reference_image_formats
        +list[str] reference_video_formats
        +list[str] reference_video_codecs
        +list[str] reference_video_audio_codecs
        +list[str] reference_video_resolutions
        +int reference_image_max_size_mb
    }
```
Sources: [schemas/config.py:12-114](), [schemas/config.py:116-135](), [schemas/config.py:138-168]()

### `schemas/scene.py`
Defines Pydantic schemas for `Scene` model, including input for creation, update, and output for API responses.
```mermaid
classDiagram
    direction LR
    BaseModel <|-- SceneBase
    SceneBase <|-- SceneCreate
    SceneCreate <|-- SceneUpdate
    SceneBase <|-- ScenePatch
    SceneBase <|-- SceneOut
    SceneOut <|-- SceneBriefOut
    BaseModel <|-- SceneGenerateCreate
    BaseModel <|-- StoryboardStrategyOut

    class SceneBase {
        +Optional[str] description
        +Optional[dict] prompt_params
        +Optional[str] prompt
        +Optional[float] duration
        +Optional[list[int]] asset_ids
        +Optional[dict] metadata
    }
    class SceneCreate {
        +int chapter_id
        +int sequence
        +str description
    }
    class SceneUpdate
    class ScenePatch
    class SceneOut {
        +int id
        +int chapter_id
        +int sequence
        +str description
        +dict prompt_params
        +str prompt
        +float duration
        +TaskStatusEnum status
        +dict metadata
        +list[AssetOut] assets
        +datetime created_at
        +datetime updated_at
    }
    class SceneBriefOut {
        +int id
        +int chapter_id
        +int sequence
        +str description
        +float duration
        +TaskStatusEnum status
        +datetime created_at
        +datetime updated_at
    }
    class SceneGenerateCreate {
        +int chapter_id
    }
    class StoryboardStrategyOut {
        +str key
        +str name
        +str description
        +bool is_default
    }
```
Sources: [schemas/scene.py:12-100]()

### `schemas/workbench.py`
Defines Pydantic schemas for the workbench capabilities and bootstrap data.
```mermaid
classDiagram
    direction LR
    BaseModel <|-- WorkbenchCapabilitiesOut
    BaseModel <|-- WorkbenchBootstrapOut
    BaseModel <|-- ProjectConfigOut
    BaseModel <|-- RemakeSourceOut
    BaseModel <|-- RemakeSourceAnalysisTaskOut

    class WorkbenchCapabilitiesOut {
        +bool upload_media
        +bool generate_asset
        +bool generate_video
        +bool apply_watermark
        +bool compose_video
    }
    class WorkbenchBootstrapOut {
        +ChapterOut chapter
        +ProjectConfigOut project_config
        +Optional[RemakeSourceOut] remake_source
        +list[AssetOut] assets
        +list[SceneOut] scenes
        +dict[int, list[VideoOut]] videos
    }
    class ProjectConfigOut {
        +str workflow_kind
        +Optional[str] aspect_ratio
        +Optional[str] resolution
        +Optional[str] style_key
        +Optional[str] custom_style_prompt
    }
    class RemakeSourceOut {
        +int id
        +int episode_number
        +str source_kind
        +str media_url
        +str original_filename
        +str mime_type
        +int size_bytes
        +float duration_seconds
        +int width
        +int height
        +str media_status
        +Optional[RemakeSourceAnalysisTaskOut] analysis_task
    }
    class RemakeSourceAnalysisTaskOut {
        +int id
        +TaskStatusEnum status
        +Optional[str] stage
        +int progress
        +Optional[str] error_message
        +datetime created_at
        +datetime updated_at
    }
```
Sources: [schemas/workbench.py:12-80]()

## `schema_compat` Runtime Migrations

The `services/schema_compat.py` module provides lightweight, runtime database schema compatibility functions. These functions are designed to incrementally add new columns or modify existing ones to support new features without requiring a full-fledged migration framework like Alembic for existing installations. This approach is particularly useful for SQLite databases where schema alterations can be more restrictive.

The `schema_compat` functions are typically called during application startup (e.g., in `main.py`'s lifespan event) to ensure the database schema is up-to-date before the application begins normal operations. They are idempotent, meaning they can be run multiple times without causing errors, as they check for the existence of columns before attempting to add them.

### Key `schema_compat` Functions

*   `ensure_creation_agent_schema()`: Adds `supports_tool_calls` to `ai_model_configs` and `deleted_at` to several tables (`assets`, `asset_variants`, `scenes`, `creation_agent_conversations`) for soft deletion.
    [services/schema_compat.py:8-33]()
*   `ensure_ai_model_config_schema()`: Adds various fields to `ai_model_configs` for enhanced model capabilities and pricing, such as `supports_json_output`, `task_types`, `api_protocol`, `max_context_characters`, `image_model_type`, `video_model_type`, `pricing`, `thinking`, and `max_tokens`.
    [services/schema_compat.py:35-94]()
*   `ensure_usage_record_schema()`: Adds `duration_seconds` to `model_usage_records`.
    [services/schema_compat.py:97-111]()
*   `ensure_novel_analysis_schema()`: Adds analysis-related fields to `novels`, including `tags`, `story_outline`, `project_type`, `project_setting`, `storyboard_strategy`, `storyboard_setting`, `style_key`, `video_model_config_id`, and `narrator_audio_reference_id`.
    [services/schema_compat.py:114-142]()
*   `ensure_remake_schema()`: Adds fields related to the remake pipeline to `novels` and `ai_tasks`, such as `workflow_kind`, `aspect_ratio`, `resolution`, `custom_style_prompt`, `creation_idempotency_key`, `creation_payload_hash` for `novels`, and `stage`, `progress` for `ai_tasks`. It also ensures indexes are created.
    [services/schema_compat.py:145-169]()

### `schema_compat` Workflow

1.  **Connection Acquisition**: The functions obtain a database connection using `Tortoise.get_connection("default")`.
    [services/schema_compat.py:103]()
2.  **Database Type Check**: They check `settings.DATABASE_URL` to determine if the database is SQLite or PostgreSQL, as DDL syntax differs.
    [services/schema_compat.py:118]()
3.  **Column Existence Check**: For SQLite, `PRAGMA table_info(table_name)` is used to inspect table columns. For PostgreSQL, `ALTER TABLE IF EXISTS ... ADD COLUMN IF NOT EXISTS ...` handles existence checks directly.
    [services/schema_compat.py:103-104]()
4.  **Schema Alteration**: If a column is missing, an `ALTER TABLE ADD COLUMN` statement is executed.
    [services/schema_compat.py:109-111]()

This mechanism ensures that older database installations are progressively updated to the latest schema without manual intervention, making deployments smoother.

```mermaid
graph TD
    A[Application Startup] --> B{Database Type?};
    B -- SQLite --> C[Check table_info for columns];
    B -- PostgreSQL --> D[Execute ALTER TABLE IF EXISTS ADD COLUMN IF NOT EXISTS];
    C -- Column missing --> E[Execute ALTER TABLE ADD COLUMN];
    C -- Column exists --> F[Skip];
    E --> G[Continue to next schema check];
    D --> G;
    G --> H[Application Ready];
```
Sources: [services/schema_compat.py:8-169](), [test/test_services/test_schema_compat.py:14-185]()

Sources:
- [api/scene.py:37-46]()
- [api/workbench.py:50-73]()
- [models/_base.py:7-13]()
- [models/_lifecycle.py:10-20]()
- [models/ai_task.py:11-40]()
- [models/asset.py:12-54]()
- [models/asset.py:57-60]()
- [models/audio_reference.py:11-26]()
- [models/chapter.py:11-30]()
- [models/config.py:8-99]()
- [models/config.py:102-113]()
- [models/creation_agent.py:8-85]()
- [models/digital_human.py:11-18]()
- [models/novel.py:11-108]()
- [models/remake_source.py:11-44]()
- [models/scene.py:12-40]()
- [models/usage_record.py:11-36]()
- [models/video.py:11-27]()
- [schemas/config.py:12-114]()
- [schemas/config.py:116-135]()
- [schemas/config.py:138-168]()
- [schemas/scene.py:12-100]()
- [schemas/workbench.py:12-80]()
- [services/schema_compat.py:8-33]()
- [services/schema_compat.py:35-94]()
- [services/schema_compat.py:97-111]()
- [services/schema_compat.py:103]()
- [services/schema_compat.py:103-104]()
- [services/schema_compat.py:109-111]()
- [services/schema_compat.py:114-142]()
- [services/schema_compat.py:118]()
- [services/schema_compat.py:145-169]()
- [services/schema_compat.py:145-169]()
- [test/test_api/test_config_api.py:40-59]()
- [test/test_api/test_config_api.py:105-145]()
- [test/test_api/test_config_api.py:149-192]()
- [test/test_api/test_config_api.py:68-84]()
- [test/test_api/test_config_api.py:87-101]()
- [test/test_api/test_workbench_api.py:26-27]()
- [test/test_services/test_schema_compat.py:14-185]()
- [test/test_services/test_schema_compat.py:14-57]()
- [test/test_services/test_schema_compat.py:60-100]()
- [test/test_services/test_schema_compat.py:136-185]()
- [test/test_services/test_schema_compat.py:104-133]()
- [web/src/api.test.ts:159-180]()
- [web/src/api.test.ts:8-32]()

---

# Page: API Layer & CRUD Conventions

# API Layer & CRUD Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/__init__.py
- api/scene.py
- api/workbench.py
- models/scene.py
- models/video.py
- schemas/team.py
- schemas/workbench.py
- services/invites.py
- services/video/__init__.py
- test/test_api/test_workbench_api.py
- test/test_auth/test_invites_and_limits.py
- test/test_services/test_video_generation_capabilities.py
- test/test_utils/test_response_format.py
- utils/enums.py
- utils/response_format.py
- web/src/api.test.ts

</details>



This page details the structure and conventions of the API layer in the NovelVids backend. It covers how API routes are registered, the common patterns for CRUD operations using `CRUDBase`, pagination, standardized response formats, the use of enums, exception handling, and internationalized messages.

## Router Registration

The API routes are organized into logical modules, each with its own `APIRouter` instance. These individual routers are then included in the main `api_router` in `api/__init__.py` [api/__init__.py:17-32](). This central registration point ensures all API endpoints are accessible under the `/api` prefix.

Each router is associated with a `prefix` and `tags`. The `prefix` defines the base path for all endpoints within that router (e.g., `/api/novel` for `novel_router`), while `tags` are used for API documentation generation (e.g., "小说/剧本管理").

```python
# api/__init__.py
api_router.include_router(novel_router, prefix="/novel", tags=["小说/剧本管理"])
api_router.include_router(chapter_router, prefix="/chapter", tags=["章节管理"])
api_router.include_router(scene_router, prefix="/scene", tags=["分镜管理"])
# ...
```

### API Router Registration Flow

```mermaid
graph TD
    A[main.py] --> B{FastAPI App}
    B --> C[api/__init__.py]
    C -- "Imports individual routers" --> D[api/novel.py]
    C -- "Imports individual routers" --> E[api/chapter.py]
    C -- "Imports individual routers" --> F[api/scene.py]
    C -- "Includes routers with prefix and tags" --> G{api_router}
    G -- "Mounted at /api" --> B
    D -- "Defines /novel endpoints" --> D_R[novel_router]
    E -- "Defines /chapter endpoints" --> E_R[chapter_router]
    F -- "Defines /scene endpoints" --> F_R[scene_router]
    D_R --> G
    E_R --> G
    F_R --> G
```
Sources:
- [api/__init__.py:1-32]()

## CRUD Conventions with `CRUDBase`

While not explicitly shown in the provided `api/scene.py` as `CRUDBase` is typically used within service or controller layers, the API endpoints adhere to standard CRUD (Create, Read, Update, Delete) patterns. For instance, `api/scene.py` demonstrates these operations for `Scene` objects:

*   **Create**: `POST /scene/` [api/scene.py:95-103]() for manual creation and `POST /scene/generate/` [api/scene.py:57-71]() for AI-generated scenes.
*   **Read**: `GET /scene/` [api/scene.py:139-149]() for listing scenes and `GET /scene/{scene_id}` [api/scene.py:153-159]() for retrieving a single scene.
*   **Update**: `PUT /scene/{scene_id}` [api/scene.py:116-124]() for full updates and `PATCH /scene/{scene_id}` [api/scene.py:127-135]() for partial updates.
*   **Delete**: `DELETE /scene/{scene_id}` [api/scene.py:163-171]() for removing a scene.

The `scene_controller` (an instance of a controller class, likely inheriting from a `CRUDBase` equivalent) handles the business logic for these operations [api/scene.py:12]().

### Example: Scene API Endpoints

```mermaid
graph TD
    subgraph "API Layer (api/scene.py)"
        A["POST /scene/generate/"] --> B{scene_controller.generate()}
        C["POST /scene/"] --> D{scene_controller.create()}
        E["GET /scene/"] --> F{scene_controller.list()}
        G["GET /scene/{scene_id}"] --> H{scene_controller._get_with_assets()}
        I["PUT /scene/{scene_id}"] --> J{scene_controller.update()}
        K["PATCH /scene/{scene_id}"] --> L{scene_controller.patch()}
        M["DELETE /scene/{scene_id}"] --> N{scene_controller.remove()}
        O["POST /{scene_id}/restore"] --> P{CreationObjects.restore()}
    end

    subgraph "Controller Layer (controllers/scene.py)"
        B --> Q[AI Task Executor]
        D --> R[Database Write]
        F --> S[Database Read]
        H --> T[Database Read]
        J --> U[Database Write]
        L --> V[Database Write]
        N --> W[Database Delete]
        P --> X[Database Update]
    end

    Q --> TaskOut[schemas.ai_task.AiTaskOut]
    R,U,V,X --> SceneOut[schemas.scene.SceneOut]
    S --> PaginationResponse[utils.response_format.PaginationResponse]
    T --> SceneOut

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [api/scene.py:37-46]()
- [api/scene.py:57-71]()
- [api/scene.py:95-103]()
- [api/scene.py:116-124]()
- [api/scene.py:127-135]()
- [api/scene.py:139-149]()
- [api/scene.py:153-159]()
- [api/scene.py:163-171]()

## Pagination

List endpoints, such as `GET /scene/` [api/scene.py:139-149](), utilize pagination to handle large datasets efficiently. The `QueryParams` dependency, obtained via `get_list_params` from `utils.page`, extracts pagination parameters like `page` and `page_size` from the request.

The response for paginated lists is wrapped in `PaginationResponse[DataT]` [utils/response_format.py:40-44](), which includes an `items` list and a `pagination` object containing `total`, `page`, `page_size`, and `pages` information.

```python
# utils/response_format.py
class Pagination(BaseModel):
    total: int
    page: int
    page_size: int
    pages: int

class PaginationResponse(BaseModel, Generic[DataT]):
    items: Optional[List[DataT]] = None
    pagination: Optional[Pagination] = None
```
Sources:
- [api/scene.py:139-149]()
- [utils/response_format.py:40-44]()

## Response Format

All API responses adhere to a unified format defined by `ResponseSchema[DataT]` [utils/response_format.py:14-30](). This schema includes:
*   `code` (int): `0` for success, non-zero for errors.
*   `data` (DataT): The actual response payload, typed generically.
*   `message` (str): A human-readable message, defaulting to "操作成功" (Operation successful) [utils/response_format.py:29]().

This consistent structure simplifies client-side error handling and data parsing. Pydantic's `model_validator` is used to ensure nested data is correctly normalized and validated [test/test_utils/test_response_format.py:9-12]().

```python
# utils/response_format.py
class ResponseSchema(BaseModel, Generic[DataT]):
    code: int = 0
    data: Optional[DataT] = None
    message: str = Field(default_factory=lambda: localized_message("操作成功"))
```
Sources:
- [utils/response_format.py:14-30]()
- [utils/response_format.py:29]()
- [test/test_utils/test_response_format.py:9-12]()

## Enums

The codebase makes extensive use of Python `enum` types, particularly `IntEnum` and `StrEnum`, to represent fixed sets of values. These enums are defined in `utils/enums.py` [utils/enums.py:1-175]() and often include a `nickname` attribute for human-readable descriptions.

A custom decorator `@enum_description` [utils/enums.py:7-10]() is used to automatically generate a `__doc__` string for enums, listing their values and nicknames.

Examples of enums include:
*   `TaskStatusEnum` [utils/enums.py:38-45](): Status of AI tasks (pending, running, completed, failed, etc.).
*   `AssetTypeEnum` [utils/enums.py:48-56](): Types of assets (person, scene, item, etc.).
*   `WorkflowStatus` [utils/enums.py:65-86](): States in the novel processing workflow.
*   `AiTaskTypeEnum` [utils/enums.py:117-127](): Different types of AI tasks (extraction, storyboard, video, etc.).
*   `VideoGenerationModelTypeEnum` [utils/enums.py:140-150](): Specific video generation models.
*   `TeamRoleEnum` [utils/enums.py:161-167](): Roles within a team (admin, creator, viewer).

These enums are used throughout the application, including in API schemas, model definitions (e.g., `Scene.status` uses `TaskStatusEnum` [models/scene.py:32]()), and business logic.

### Enum Usage Example

```mermaid
graph TD
    subgraph "utils/enums.py"
        A[NicknameIntEnum] --> B[TaskStatusEnum]
        A --> C[AssetTypeEnum]
        A --> D[WorkflowStatus]
        A --> E[AiTaskTypeEnum]
        F[NicknameStrEnum] --> G[VideoGenerationModelTypeEnum]
        F --> H[TeamRoleEnum]
    end

    subgraph "models/scene.py"
        I[Scene Model] --> J{status: TaskStatusEnum}
    end

    subgraph "api/scene.py"
        K[generate_scene endpoint] --> L{AiTaskOut schema}
        L --> M{AiTaskTypeEnum}
    end

    subgraph "services/video/__init__.py"
        N[get_record_model_type function] --> O{VideoModelTypeEnum}
    end

    subgraph "test/test_services/test_video_generation_capabilities.py"
        P[test_video_factory_selects_adapter_for_every_model_type] --> Q{VideoGenerationModelTypeEnum}
        P --> R{VideoModelTypeEnum}
    end

    B -- "Used in" --> J
    E -- "Used in" --> M
    G -- "Used in" --> Q
    O -- "Used in" --> R
```
Sources:
- [utils/enums.py:1-175]()
- [utils/enums.py:7-10]()
- [utils/enums.py:38-45]()
- [utils/enums.py:48-56]()
- [utils/enums.py:65-86]()
- [utils/enums.py:117-127]()
- [utils/enums.py:140-150]()
- [utils/enums.py:161-167]()
- [models/scene.py:32]()
- [services/video/__init__.py:15-17]()
- [test/test_services/test_video_generation_capabilities.py:167-186]()

## Exception Handling

The API layer uses FastAPI's `HTTPException` to signal errors to the client. These exceptions are typically raised within the API endpoints or the underlying service/controller logic.

For example, in `api/scene.py`, if a scene is not found during a restore operation, an `HTTPException(404, localized_message('分镜不存在'))` is raised [api/scene.py:40-41](). Similarly, `_ensure_chapter_team_access` raises a `404` if a chapter doesn't exist [api/scene.py:50-53]().

The `localized_message` utility is used to provide internationalized error messages.

### Exception Handling Example

```mermaid
graph TD
    A[API Endpoint Request] --> B{Validation/Logic}
    B -- "Error Condition Met" --> C[Raise HTTPException]
    C -- "FastAPI handles" --> D[Return Error Response]

    subgraph "api/scene.py"
        E["POST /{scene_id}/restore"] --> F{Scene.with_deleted().filter(...).first()}
        F -- "Scene not found" --> G[Raise HTTPException(404, localized_message('分镜不存在'))]
        H["_ensure_chapter_team_access(chapter_id, ctx)"] --> I{Chapter.get_or_none(id=chapter_id)}
        I -- "Chapter not found" --> J[Raise HTTPException(404, localized_message('章节不存在'))]
    end

    subgraph "services/invites.py"
        K[create_invite] --> L{Team.get_or_none(id=team_id)}
        L -- "Team not found" --> M[Raise HTTPException(404, localized_message('团队不存在'))]
        K --> N{Role validation}
        N -- "Invalid role" --> O[Raise HTTPException(422, localized_message('角色必须是 admin/creator/viewer'))]
        P[_valid_invite] --> Q{TeamInvite.get_or_none(token=token)}
        Q -- "Invite invalid/expired" --> R[Raise HTTPException(404, localized_message('邀请链接不存在或已过期'))]
        P --> S{Team status check}
        S -- "Team disabled" --> T[Raise HTTPException(403, localized_message('团队已停用'))]
        U[_enforce_member_limit] --> V{TeamMember.filter(team=team).count()}
        V -- "Member limit exceeded" --> W[Raise HTTPException(403, localized_message('团队人数已达上限'))]
    end
```
Sources:
- [api/scene.py:40-41]()
- [api/scene.py:50-53]()
- [services/invites.py:29-31]()
- [services/invites.py:32-34]()
- [services/invites.py:100-102]()
- [services/invites.py:103-104]()
- [services/invites.py:112-115]()

## I18n Messages

Internationalized messages are supported through the `localized_message` utility function [utils/messages.py](). This function is used to retrieve messages based on the current locale, ensuring that error messages and other user-facing strings are presented in the appropriate language.

Examples of its usage can be seen in exception details [api/scene.py:41](), [api/scene.py:53](), and in the default success message for `ResponseSchema` [utils/response_format.py:29]().

Sources:
- [api/scene.py:41]()
- [api/scene.py:53]()
- [utils/response_format.py:29]()

---

# Page: Novel, Chapter & Scene Management

# Novel, Chapter & Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/novel.py
- api/scene.py
- api/workbench.py
- controllers/chapter.py
- controllers/novel.py
- models/scene.py
- schemas/chapter.py
- schemas/novel.py
- schemas/workbench.py
- test/test_api/test_novel_api.py
- test/test_api/test_scene_api.py
- test/test_api/test_workbench_api.py
- test/test_controllers/test_scene_controller.py
- test/test_services/test_ai_task_executor.py
- utils/enums.py
- web/components/Pagination.tsx
- web/src/api.test.ts
- web/src/pages/ShortDramaAgentChapterAssets.spec.ts
- web/src/pages/ShortDramaAgentPage.vue
- web/src/pages/ShortDramaVideoPage.vue
- web/src/shared/analysisGate.test.ts
- web/src/shared/analysisGate.ts

</details>



This page details the backend architecture and functionality for managing novels, chapters, and scenes within the NovelVids platform. It covers the creation, splitting, and CRUD operations for these core content entities, including metadata normalization and transactional writes. The primary components involved are `NovelController`, `ChapterController`, and `SceneController`, which interact with their respective data models and schemas.

## Novel Management

The `NovelController` [controllers/novel.py:29-30]() handles all operations related to `Novel` entities. A novel represents a project in NovelVids, encapsulating the entire story content and associated metadata.

### Novel Creation

Novel creation is initiated via the `POST /api/novel` endpoint [api/novel.py:16-27](). The `NovelController.create()` method [controllers/novel.py:59-109]() is responsible for processing the incoming `NovelCreate` schema [schemas/novel.py:76-87]().

A key feature during creation is the handling of novel content. Instead of directly receiving the full text in the API request, the frontend uploads the document to an Object Storage Service (OSS) and provides a `source_key` and `source_filename` [schemas/novel.py:83-86](). The backend then reads and parses the document internally using `analyze_oss_document()` [controllers/novel.py:77](), preventing large text payloads from traversing the browser. This process includes:
1.  **OSS Document Analysis**: If a `source_key` is provided, the system attempts to read and analyze the document from OSS. This involves extracting the text content and performing initial chapter validation [controllers/novel.py:73-93]().
2.  **Content Validation**: The extracted text is validated to ensure it's not empty. If chapter validation fails, an `HTTPException` is raised [controllers/novel.py:87-92]().
3.  **Project Configuration Validation**: The incoming data, including any extracted content, is passed through `validate_project_config()` [controllers/novel.py:94]() to ensure consistency and apply default settings.
4.  **Narrator Audio Reference Validation**: If a `narrator_audio_reference_id` is provided, it's validated to ensure the reference exists and is accessible to the current user/team [controllers/novel.py:95-108]().

### Novel Metadata and Schemas

The `Novel` model [models/novel.py]() stores comprehensive information about a project. Pydantic schemas are used for data validation and serialization:
*   `NovelCreate` [schemas/novel.py:76-87](): Used for creating new novels, requiring a `name` and optionally `source_key` for content upload.
*   `NovelUpdate` [schemas/novel.py:90-91]() and `NovelPatch` [schemas/novel.py:94-96](): Used for full and partial updates, respectively.
*   `NovelBriefOut` [schemas/novel.py:125-139](): Provides a concise summary for lists, including derivative cover URLs.
*   `NovelMetaOut` [schemas/novel.py:100-123](): Offers lightweight metadata without the full content, suitable for project entry points.
*   `NovelOut` [schemas/novel.py:142-156](): Returns all details, including the novel's content.

The `_cover_urls` helper function [schemas/novel.py:8-14]() normalizes and resolves media URLs for covers, including generating thumbnail and preview derivatives.

### CRUD Operations

The `NovelController` extends `CRUDBase` [utils/crud.py](), providing standard CRUD functionalities:
*   `create()`: As described above.
*   `list()`: Retrieves a paginated list of novels, with optional filtering by `team_id` [controllers/novel.py:111-122]().
*   `get()`: Fetches a single novel by ID.
*   `update()`: Performs a full update of a novel's attributes [controllers/novel.py:124-132]().
*   `patch()`: Performs a partial update of a novel's attributes [controllers/novel.py:134-142]().
*   `remove()`: Deletes a novel.

Both `update()` and `patch()` methods include validation for `video_model_config_id` and `narrator_audio_reference_id` [controllers/novel.py:126-127](), ensuring that selected AI models and audio references are active and accessible.

### Chapter Splitting

The platform supports intelligent chapter splitting using NLP. The `split()` method [controllers/novel.py:207-240]() in `NovelController` processes the novel's content to identify and create individual chapters. This involves:
1.  **Content Retrieval**: Fetches the novel's content.
2.  **Chapter Recognition**: Uses `RegexChapterRecognitionStrategy` [services/nlp.py]() to identify chapter boundaries.
3.  **Validation**: `validate_chapter_split()` [services/nlp.py]() ensures the split is logical.
4.  **Transactional Write**: The creation of new chapters and deletion of old ones (if re-splitting) is wrapped in a `creation_write` transaction [controllers/novel.py:220](). This ensures atomicity, preventing partial updates to the novel's chapter structure.
5.  **Chapter Creation**: For each recognized chapter, a `Chapter` record is created, and its `name` is normalized using `normalize_chapter_title()` [services/chapter_titles.py:4]().

### Project Analysis

For Agent-driven projects, the `analyze()` method [controllers/novel.py:242-270]() submits an `AiTaskTypeEnum.project_analysis` task [utils/enums.py:124](). This task, executed by the `ai_task_executor` [services/ai_task_executor.py](), performs deeper analysis on the novel content, extracting key characters, story outlines, and other metadata. The `latest_analysis()` method [controllers/novel.py:272-285]() allows retrieving the most recent analysis task for a novel.

```mermaid
graph TD
    A[Frontend] -- POST /api/novel --> B(Novel API Router)
    B -- Calls novel_controller.create() --> C{NovelController}
    C -- If source_key present --> D(OSS Service)
    D -- analyze_oss_document() --> E{Document Analysis}
    E -- Extracts text, validates chapters --> F(Content)
    C -- validate_project_config() --> G(Validated Data)
    C -- Validates narrator_audio_reference_id --> H(AudioReference Model)
    C -- Persists Novel --> I(Novel Model)
    I -- Returns NovelBriefOut --> B
    B -- Returns ResponseSchema --> A

    J[Frontend] -- POST /api/novel/{id}/split --> K(Novel API Router)
    K -- Calls novel_controller.split() --> C
    C -- Fetches Novel Content --> I
    C -- RegexChapterRecognitionStrategy --> L(Chapter Boundaries)
    C -- validate_chapter_split() --> M(Validated Split)
    C -- creation_write transaction --> N(Chapter Model)
    N -- Creates/Deletes Chapters --> I
    C -- Returns NovelBriefOut --> K
    K -- Returns ResponseSchema --> J

    O[Frontend] -- POST /api/novel/{id}/analyze --> P(Novel API Router)
    P -- Calls novel_controller.analyze() --> C
    C -- Submits AiTaskTypeEnum.project_analysis --> Q(AiTaskExecutor)
    Q -- Creates AiTask --> R(AiTask Model)
    P -- Returns AiTaskOut --> O
```
Sources:
- [controllers/novel.py:29-30]()
- [api/novel.py:16-27]()
- [controllers/novel.py:59-109]()
- [schemas/novel.py:76-87]()
- [schemas/novel.py:83-86]()
- [controllers/novel.py:77]()
- [controllers/novel.py:73-93]()
- [controllers/novel.py:87-92]()
- [controllers/novel.py:94]()
- [controllers/novel.py:95-108]()
- [models/novel.py]()
- [schemas/novel.py:76-87]()
- [schemas/novel.py:90-91]()
- [schemas/novel.py:94-96]()
- [schemas/novel.py:125-139]()
- [schemas/novel.py:100-123]()
- [schemas/novel.py:142-156]()
- [schemas/novel.py:8-14]()
- [utils/crud.py]()
- [controllers/novel.py:111-122]()
- [controllers/novel.py:124-132]()
- [controllers/novel.py:134-142]()
- [controllers/novel.py:126-127]()
- [controllers/novel.py:207-240]()
- [services/nlp.py]()
- [services/nlp.py]()
- [controllers/novel.py:220]()
- [services/chapter_titles.py:4]()
- [controllers/novel.py:242-270]()
- [utils/enums.py:124]()
- [services/ai_task_executor.py]()
- [controllers/novel.py:272-285]()

## Chapter Management

The `ChapterController` [controllers/chapter.py:16-17]() manages individual chapters of a novel. Chapters are the primary units for content organization and AI processing.

### Chapter Creation and Ordering

When a chapter is created via `ChapterController.create()` [controllers/chapter.py:20-40](), it automatically assigns a `number` if not provided, ensuring sequential ordering within the novel. It finds the maximum existing chapter number for the given `novel_id` and assigns the next available integer [controllers/chapter.py:25-27](). The chapter's `name` is also normalized [controllers/chapter.py:29]().

Crucially, after a chapter is created or deleted, the `total_chapters` field of the associated `Novel` is updated to reflect the current count [controllers/chapter.py:33-39](), [controllers/chapter.py:60-65](). This ensures data consistency between `Novel` and `Chapter` models.

### Chapter Extraction

The `extract()` method [controllers/chapter.py:67-114]() initiates an AI extraction task for a specific chapter. This task, of type `AiTaskTypeEnum.extraction` [utils/enums.py:120](), is responsible for identifying entities (characters, scenes, items) within the chapter's text.
1.  **Configuration Retrieval**: It fetches the active AI model configuration for extraction tasks, prioritizing team-specific settings [controllers/chapter.py:74-77]().
2.  **Stale Task Cleanup**: Before submitting a new task, `ai_task_executor.cleanup_stale_tasks()` [controllers/chapter.py:80]() is called to clear any hanging or timed-out extraction tasks.
3.  **Active Task Check**: It checks for any existing `pending` or `running` extraction tasks for the same chapter to prevent duplicates [controllers/chapter.py:82-92]().
4.  **Task Submission**: The task is submitted to the `ai_task_executor` [controllers/chapter.py:110-112]() with relevant parameters, including model configuration and prompt language. The `ai_task_executor.run()` method is then added as a background task [api/chapter.py:69]().
The `latest_extraction_task()` method [controllers/chapter.py:115-129]() allows retrieving the most recent extraction task for a chapter.

```mermaid
graph TD
    A[Frontend] -- POST /api/chapter --> B(Chapter API Router)
    B -- Calls chapter_controller.create() --> C{ChapterController}
    C -- If number is None --> D(Query Max Chapter Number)
    C -- normalize_chapter_title() --> E(Normalized Name)
    C -- Persists Chapter --> F(Chapter Model)
    F -- Updates Novel.total_chapters --> G(Novel Model)
    C -- Returns Chapter --> B

    H[Frontend] -- POST /api/chapter/{id}/extract --> I(Chapter API Router)
    I -- Calls chapter_controller.extract() --> C
    C -- Gets AiModelConfig for extraction --> J(AiModelConfig Model)
    C -- ai_task_executor.cleanup_stale_tasks() --> K(AiTaskExecutor)
    C -- Checks for active AiTask --> L(AiTask Model)
    C -- Submits AiTaskTypeEnum.extraction --> K
    I -- BackgroundTasks.add_task(ai_task_executor.run) --> K
    I -- Returns AiTaskOut --> H
```
Sources:
- [controllers/chapter.py:16-17]()
- [controllers/chapter.py:20-40]()
- [controllers/chapter.py:25-27]()
- [controllers/chapter.py:29]()
- [controllers/chapter.py:33-39]()
- [controllers/chapter.py:60-65]()
- [controllers/chapter.py:67-114]()
- [utils/enums.py:120]()
- [controllers/chapter.py:74-77]()
- [controllers/chapter.py:80]()
- [controllers/chapter.py:82-92]()
- [controllers/chapter.py:110-112]()
- [api/chapter.py:69]()
- [controllers/chapter.py:115-129]()

## Scene Management

The `SceneController` [controllers/scene.py:16-17]() handles the creation, modification, and deletion of scenes within a chapter. Scenes are the granular units of a story, often corresponding to individual shots or narrative beats in the final video.

### Scene CRUD and Ordering

Scenes can be created manually or generated by AI.
*   **Manual Creation**: The `create()` method [controllers/scene.py:20-30]() allows manual creation of scenes. It automatically assigns a `sequence` number if not provided, ensuring correct ordering within a chapter [controllers/scene.py:25-27]().
*   **Insertion**: `insert_after()` [controllers/scene.py:32-44]() allows inserting a new scene after an existing one. This involves re-sequencing subsequent scenes to maintain order.
*   **Updates**: `update()` [controllers/scene.py:46-54]() and `patch()` [controllers/scene.py:56-64]() methods provide full and partial updates for scene attributes.
*   **Deletion**: `remove()` [controllers/scene.py:66-74]() deletes a scene.
*   **Restoration**: `restore()` [api/scene.py:37-46]() allows restoring soft-deleted scenes. This operation is wrapped in a `creation_write` transaction to ensure data integrity.

### AI Scene Generation

The `generate()` method [controllers/scene.py:76-113]() submits an `AiTaskTypeEnum.storyboard` task [utils/enums.py:122]() to generate scenes for a chapter. This process is similar to chapter extraction:
1.  **Configuration**: Retrieves AI model configuration for storyboard generation [controllers/scene.py:83-86]().
2.  **Stale Task Cleanup**: Cleans up any stale storyboard tasks [controllers/scene.py:89]().
3.  **Active Task Check**: Prevents duplicate generation tasks for the same chapter [controllers/scene.py:91-101]().
4.  **Task Submission**: Submits the task to `ai_task_executor` [controllers/scene.py:109-111](), including the resolved storyboard strategy (e.g., "cinematic" or "narration") [test/test_controllers/test_scene_controller.py:173-187](). The `ai_task_executor.run()` is added as a background task [api/scene.py:69-70]().

### Storyboard Strategies

The system supports different storyboard strategies (e.g., "cinematic", "narration") [api/scene.py:82-83](). These strategies influence how AI generates scenes from chapter text. The `storyboard_strategy_factory` [services/storyboard/strategies.py]() manages and provides available strategies.

### Transactional Writes with `creation_write`

The `creation_write` context manager [controllers/_creation.py]() is crucial for ensuring data consistency during complex operations that involve multiple related models, such as chapter splitting or scene restoration. It wraps database operations in a transaction, guaranteeing that either all changes are committed or none are. This is particularly important when modifying the structural integrity of a novel (e.g., adding/removing chapters or scenes).

```mermaid
graph TD
    A[Frontend] -- POST /api/scene/generate --> B(Scene API Router)
    B -- Calls scene_controller.generate() --> C{SceneController}
    C -- Gets AiModelConfig for storyboard --> D(AiModelConfig Model)
    C -- ai_task_executor.cleanup_stale_tasks() --> E(AiTaskExecutor)
    C -- Checks for active AiTask --> F(AiTask Model)
    C -- Submits AiTaskTypeEnum.storyboard --> E
    B -- BackgroundTasks.add_task(ai_task_executor.run) --> E
    B -- Returns AiTaskOut --> A

    G[Frontend] -- POST /api/scene --> H(Scene API Router)
    H -- Calls scene_controller.create() --> C
    C -- If sequence is None --> I(Query Max Scene Sequence)
    C -- Persists Scene --> J(Scene Model)
    J -- Returns SceneOut --> H

    K[Frontend] -- POST /api/scene/{id}/insert-after --> L(Scene API Router)
    L -- Calls scene_controller.insert_after() --> C
    C -- Re-sequences existing scenes --> J
    C -- Creates new Scene --> J
    J -- Returns SceneOut --> L

    M[Frontend] -- POST /api/scene/{id}/restore --> N(Scene API Router)
    N -- Calls CreationObjects.restore('scene', id) --> O(CreationObjects Service)
    O -- creation_write transaction --> P(Database Transaction)
    P -- Restores Scene --> J
    J -- Returns SceneOut --> N
```
Sources:
- [controllers/scene.py:16-17]()
- [controllers/scene.py:20-30]()
- [controllers/scene.py:25-27]()
- [controllers/scene.py:32-44]()
- [controllers/scene.py:46-54]()
- [controllers/scene.py:56-64]()
- [controllers/scene.py:66-74]()
- [api/scene.py:37-46]()
- [controllers/_creation.py]()
- [controllers/scene.py:76-113]()
- [utils/enums.py:122]()
- [controllers/scene.py:83-86]()
- [controllers/scene.py:89]()
- [controllers/scene.py:91-101]()
- [controllers/scene.py:109-111]()
- [test/test_controllers/test_scene_controller.py:173-187]()
- [api/scene.py:69-70]()
- [api/scene.py:82-83]()
- [services/storyboard/strategies.py]()
- [controllers/_creation.py]()

---

# Page: AI Task Executor

# AI Task Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- controllers/chapter.py
- controllers/scene.py
- docs/images/screenshots/creation-agent-settings.png
- docs/images/screenshots/creation-agent.png
- main.py
- schemas/chapter.py
- services/ai_task_executor.py
- services/media_types.py
- test/test_main_schema_startup.py
- test/test_services/test_ai_task_executor.py
- test/test_services/test_ai_task_executor_boot.py
- test/test_services/test_media_types.py
- web/components/Pagination.tsx
- web/src/pages/ShortDramaStoryboardPage.vue

</details>



The AI Task Executor is a core backend component responsible for managing the lifecycle of asynchronous AI-driven tasks. Its purpose is to schedule, execute, and monitor various AI tasks, ensuring proper concurrency, handling timeouts, and maintaining task state. It also includes mechanisms for cleaning up stale tasks on boot and provides a contract for frontend polling of task status.

## Purpose and Scope

The AI Task Executor (`services/ai_task_executor.py`) orchestrates the execution of AI tasks such as entity extraction, reference image generation, storyboard generation, project analysis, and remake decomposition. It provides a centralized mechanism for:
*   **Scheduling**: Accepting new AI tasks and placing them into a processing queue.
*   **Handler Registry**: Mapping `AiTaskTypeEnum` values to specific task handler implementations.
*   **Concurrency Control**: Limiting the number of concurrently running tasks for each type using semaphores.
*   **Timeouts**: Enforcing execution limits for tasks to prevent indefinite hangs.
*   **Stale-Task Cleanup**: Identifying and failing tasks that were left in a pending or running state after an application restart.
*   **Frontend Polling Contract**: Storing task status and results in the database (`models/ai_task.py`) for the frontend to query.

## Implementation Details

The core logic resides in the `AiTaskExecutor` class [services/ai_task_executor.py:57-281]().

### Task Types and Handlers

Each distinct AI operation is represented by an `AiTaskTypeEnum` [utils/enums.py]() and has a corresponding `BaseTaskHandler` implementation [services/ai_task_executor.py:25-44](). These handlers encapsulate the specific business logic for executing an AI task.

The `AiTaskExecutor` maintains a registry of these handlers:
*   `_handlers`: A dictionary mapping `AiTaskTypeEnum` to `BaseTaskHandler` instances [services/ai_task_executor.py:61]().
*   Handlers are registered during application startup in `main.py` [main.py:175-195](). For example, `ExtractionTaskHandler` is registered for `AiTaskTypeEnum.extraction` [main.py:185]().

```python
# main.py
# ...
# 注册 AI 任务处理器
ai_task_executor.register(AiTaskTypeEnum.extraction, ExtractionTaskHandler())
ai_task_executor.register(AiTaskTypeEnum.reference_image, AssetReferenceHandler())
ai_task_executor.register(AiTaskTypeEnum.storyboard, StoryboardTaskHandler())
ai_task_executor.register(AiTaskTypeEnum.project_analysis, ProjectAnalysisTaskHandler())
ai_task_executor.register(AiTaskTypeEnum.remake_decomposition, RemakeDecompositionTaskHandler())
ai_task_executor.register(AiTaskTypeEnum.creation_agent, CreationAgentTaskHandler())
```
Sources: [main.py:175-195]()

### Task Lifecycle and State Management

AI tasks progress through several states defined by `TaskStatusEnum` [utils/enums.py]():
*   `queued`: Task is submitted but not yet picked up for processing.
*   `pending`: Task is waiting for execution.
*   `running`: Task is actively being executed by a handler.
*   `completed`: Task finished successfully.
*   `failed`: Task encountered an error during execution.
*   `cancelled`: Task was explicitly cancelled.

The `AiTask` model [models/ai_task.py]() stores all relevant information about a task, including its type, request parameters, status, and any error messages or response data.

### Key Functions and Data Flow

#### `submit(task_type, request_params, db_connection)`
This asynchronous method is called by controllers (e.g., `ChapterController.extract` [controllers/chapter.py:67-113](), `SceneController.generate` [controllers/scene.py:135-154]()) to create a new AI task.
1.  **Balance Check**: It first calls `ensure_solvent` to verify if the associated team/user has sufficient balance to initiate the task [services/ai_task_executor.py:118-121]().
2.  **Language Resolution**: Determines the `prompt_language` for the task [services/ai_task_executor.py:123-127]().
3.  **Task Creation**: Creates a new `AiTask` record in the database with `status=TaskStatusEnum.pending` [services/ai_task_executor.py:128-133](). If a `db_connection` is provided (e.g., within a transaction), the task is created within that transaction.
4.  **Return Task**: Returns the newly created `AiTask` object, which includes its `id` for frontend polling.

Sources: [services/ai_task_executor.py:104-134](), [controllers/chapter.py:67-113](), [controllers/scene.py:135-154]()

#### `run(task)`
This method is typically called in a background task to execute a specific `AiTask`. It uses an `asyncio.Lock` to ensure that a task is only executed once, even if `run` is called multiple times for the same task ID [services/ai_task_executor.py:136-145]().

Sources: [services/ai_task_executor.py:136-145]()

#### `_run_once(task)`
This private method contains the core execution logic for a single task:
1.  **Handler Lookup**: Retrieves the appropriate `BaseTaskHandler` for the task's `task_type` [services/ai_task_executor.py:152-153](). If no handler is found, the task is immediately marked as failed [services/ai_task_executor.py:154-156]().
2.  **Stale Task Cleanup**: Calls `cleanup_stale_tasks` for the current task type to ensure no other tasks of the same type are stuck [services/ai_task_executor.py:159]().
3.  **Status Check**: Refreshes the task from the database and checks if its status is still `pending` or `queued`. If it has been cancelled or completed by another process, execution is skipped [services/ai_task_executor.py:161-168]().
4.  **Mark Running**: Updates the task status to `running` and records `started_at` timestamp [services/ai_task_executor.py:173-177]().
5.  **Execute Handler**: Executes the handler's `execute` method within an `asyncio.wait_for` call to enforce the task's timeout [services/ai_task_executor.py:183-186]().
6.  **Completion/Failure**:
    *   If `execute` succeeds, `_complete` is called to mark the task as `completed` and store the `response_data` [services/ai_task_executor.py:187]().
    *   If `execute` raises an exception or `asyncio.TimeoutError` occurs, `_fail` is called to mark the task as `failed` and record the error message [services/ai_task_executor.py:188-192]().
7.  **Usage Recording**: `record_ai_task_usage` is called to log billing information [services/ai_task_executor.py:269]().

Sources: [services/ai_task_executor.py:147-193]()

#### `cleanup_stale_tasks(task_type)`
This method is crucial for system robustness, especially after restarts. It identifies and marks as `failed` any tasks of a given `task_type` that are in `queued`, `pending`, or `running` states but have exceeded their defined timeout [services/ai_task_executor.py:78-102]().
*   **Timeout Calculation**: The timeout is determined by `TASK_TIMEOUT` dictionary [services/ai_task_executor.py:15-22]() or a handler-specific `timeout_seconds` method [services/ai_task_executor.py:97]().
*   **Baseline**: For `running` tasks, `started_at` is the baseline; for `pending` or `queued` tasks, `created_at` is used [services/ai_task_executor.py:99]().
*   This cleanup is performed on application boot via `ai_task_executor.fail_stale_on_boot()` [main.py:111]() and also before running any new task of the same type [services/ai_task_executor.py:159]().

Sources: [services/ai_task_executor.py:78-102](), [main.py:111]()

### Concurrency Semaphores

The executor uses `asyncio.Semaphore` to control the maximum number of concurrent tasks for each `AiTaskTypeEnum` [services/ai_task_executor.py:63]().
*   `get_semaphore(task_type, concurrency)`: Retrieves or creates a semaphore for a given task type with a specified concurrency limit [services/ai_task_executor.py:73-76]().
*   This ensures that the system doesn't get overloaded by too many simultaneous AI requests, especially for resource-intensive tasks.

Sources: [services/ai_task_executor.py:63](), [services/ai_task_executor.py:73-76]()

### Frontend Polling Contract

The frontend interacts with the backend to monitor task progress. When a task is submitted, the backend returns the `AiTask` object, including its `id`. The frontend can then periodically poll an API endpoint (e.g., `/api/ai_task/{task_id}`) to retrieve the latest status of the task. The `AiTask` model's `status`, `progress`, `error_message`, and `response_data` fields provide the necessary information for the UI to update.

The `ShortDramaStoryboardPage.vue` component, for instance, uses `pollingStoryboardTaskIds` to track tasks and `readPersistedStoryboardTasks` to restore task states across page refreshes [web/src/pages/ShortDramaStoryboardPage.vue:151-154]().

Sources: [web/src/pages/ShortDramaStoryboardPage.vue:151-154]()

## Diagrams

### AI Task Execution Flow

```mermaid
graph TD
    subgraph "Frontend (Vue.js)"
        FE[("User Action (e.g., Generate Storyboard)")] --> |API Call: POST /api/chapter/{id}/storyboard| BE_API
        FE_Poll[("Poll Task Status: GET /api/ai_task/{id}")] --> BE_API_TaskStatus
    end

    subgraph "Backend (FastAPI)"
        BE_API[API Endpoint] --> Controller[Controller (e.g., ChapterController.generate)]
        Controller --> ExecutorSubmit[ai_task_executor.submit()]
        ExecutorSubmit --> DB_CreateTask[DB: Create AiTask (status=pending)]
        DB_CreateTask --> ExecutorSubmit_Return[Return AiTask object (with ID)]
        ExecutorSubmit_Return --> Controller_Return[Return AiTask to Frontend]

        subgraph "Background Task"
            BT_Scheduler[Scheduler/Worker] --> ExecutorRun[ai_task_executor.run(task)]
            ExecutorRun --> ExecutorRunOnce[ai_task_executor._run_once(task)]
            ExecutorRunOnce --> Semaphore[Acquire Semaphore for TaskType]
            Semaphore --> Cleanup[ai_task_executor.cleanup_stale_tasks()]
            Cleanup --> DB_UpdateStale[DB: Update stale AiTasks to failed]
            Cleanup --> ExecutorRunOnce_Refresh[Refresh AiTask from DB]
            ExecutorRunOnce_Refresh --> |Status Check| ExecutorRunOnce_MarkRunning[DB: Update AiTask (status=running, started_at)]
            ExecutorRunOnce_MarkRunning --> HandlerExecute[Handler.execute(request_params)]
            HandlerExecute --> |Success| ExecutorComplete[ai_task_executor._complete()]
            HandlerExecute --> |Failure/Timeout| ExecutorFail[ai_task_executor._fail()]
            ExecutorComplete --> DB_UpdateComplete[DB: Update AiTask (status=completed, response_data)]
            ExecutorFail --> DB_UpdateFailed[DB: Update AiTask (status=failed, error_message)]
            DB_UpdateComplete --> Billing[record_ai_task_usage()]
            DB_UpdateFailed --> Billing
            Billing --> Semaphore_Release[Release Semaphore]
        end

        BE_API_TaskStatus[API Endpoint: GET /api/ai_task/{id}] --> DB_QueryTask[DB: Query AiTask by ID]
        DB_QueryTask --> BE_API_TaskStatus_Return[Return AiTask status/data to Frontend]
    end
```
Sources: [services/ai_task_executor.py:104-134](), [services/ai_task_executor.py:136-145](), [services/ai_task_executor.py:147-193](), [services/ai_task_executor.py:78-102](), [services/ai_task_executor.py:269](), [controllers/chapter.py:67-113](), [controllers/scene.py:135-154]()

### AI Task Executor Components

```mermaid
classDiagram
    direction LR

    class AiTaskExecutor {
        -_handlers: Dict[AiTaskTypeEnum, BaseTaskHandler]
        -_semaphores: Dict[AiTaskTypeEnum, asyncio.Semaphore]
        -_task_locks: Dict[str, asyncio.Lock]
        +register(task_type, handler)
        +get_semaphore(task_type, concurrency)
        +cleanup_stale_tasks(task_type)
        +submit(task_type, request_params) AiTask
        +run(task)
        -_run_once(task)
        -_complete(task, result)
        -_fail(task, error_message, error)
    }

    class BaseTaskHandler {
        <<abstract>>
        +execute(request_params) Dict
        +timeout_seconds(request_params) int | None
    }

    class AiTask {
        +id: int
        +task_type: AiTaskTypeEnum
        +status: TaskStatusEnum
        +request_params: Dict
        +response_data: Dict
        +error_message: str
        +created_at: datetime
        +started_at: datetime
        +finished_at: datetime
        +progress: float
    }

    class AiTaskTypeEnum {
        <<enum>>
        extraction
        reference_image
        storyboard
        video
        project_analysis
        remake_decomposition
        creation_agent
    }

    class TaskStatusEnum {
        <<enum>>
        queued
        pending
        running
        completed
        failed
        cancelled
    }

    AiTaskExecutor "1" -- "*" BaseTaskHandler : "registers"
    AiTaskExecutor "1" -- "*" AiTask : "manages"
    BaseTaskHandler <|-- ExtractionTaskHandler
    BaseTaskHandler <|-- AssetReferenceHandler
    BaseTaskHandler <|-- StoryboardTaskHandler
    BaseTaskHandler <|-- ProjectAnalysisTaskHandler
    BaseTaskHandler <|-- RemakeDecompositionTaskHandler
    BaseTaskHandler <|-- CreationAgentTaskHandler
    AiTask "1" -- "1" AiTaskTypeEnum : "has type"
    AiTask "1" -- "1" TaskStatusEnum : "has status"
```
Sources: [services/ai_task_executor.py:57-281](), [services/ai_task_executor.py:25-44](), [models/ai_task.py](), [utils/enums.py]()

## Stale Task Cleanup on Boot

During the application's lifespan initialization (`lifespan` in `main.py`), the `ai_task_executor.fail_stale_on_boot()` method is called [main.py:111](). This method iterates through all `EXECUTOR_TASK_TYPES` [services/ai_task_executor.py:47-54]() and calls `cleanup_stale_tasks` for each. This ensures that any tasks that were in a `pending`, `queued`, or `running` state when the application last shut down (or crashed) are marked as `failed`, preventing them from being stuck indefinitely. This is critical for maintaining data consistency and providing clear feedback to users about task failures.

Sources: [main.py:111](), [services/ai_task_executor.py:47-54](), [services/ai_task_executor.py:78-102]()

## Polling Contract with the Frontend

The frontend, particularly components like `ShortDramaStoryboardPage.vue`, relies on polling the backend for task status updates.
*   When a user initiates an AI task (e.g., storyboard generation), the frontend receives an `AiTask` object with a unique `id` [web/src/pages/ShortDramaStoryboardPage.vue:151-154]().
*   The frontend then periodically sends GET requests to `/api/ai_task/{task_id}`.
*   The backend retrieves the `AiTask` record from the database and returns its current status, progress, and any results or error messages.
*   This allows the UI to display real-time feedback to the user without requiring persistent connections like WebSockets for every task.

Sources: [web/src/pages/ShortDramaStoryboardPage.vue:151-154]()

---

# Page: AI Generation Subsystems

# AI Generation Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- controllers/video.py
- prompts/storyboard.py
- schemas/scene.py
- schemas/video.py
- services/extraction/extractor.py
- services/extraction/handler.py
- services/llm/json_output.py
- services/reference/handler.py
- services/storyboard/generator.py
- services/storyboard/handler.py
- services/video/merge.py
- test/test_controllers/test_novel_controller.py
- test/test_controllers/test_video_controller.py
- test/test_services/test_extraction_handler.py
- test/test_services/test_json_output.py
- test/test_services/test_storyboard_prompts.py
- test/test_services/test_video_media_resolve.py
- test/test_services/test_video_merge.py

</details>



This page provides a high-level overview of the AI-powered subsystems within NovelVids, which are responsible for transforming novel text into short-drama videos. Each subsystem represents a distinct stage in the content creation pipeline, leveraging various AI models and techniques. For detailed technical information, please refer to the linked child pages.

## Overview of AI Pipelines

The AI generation process in NovelVids is structured as a series of interconnected pipelines, each handling a specific aspect of video production. This modular approach allows for flexibility in model integration and iterative refinement of the generated content.

```mermaid
graph TD
    subgraph "AI Generation Subsystems"
        A[Novel Text] --> B(Entity Extraction)
        B --> C{Project Analysis}
        C --> D(Storyboard Generation)
        D --> E(Asset & Image Generation)
        D --> F(Video Generation)
        E --> F
        F --> G(Chapter Video Merge)
        G --> H[Final Short Drama]
        I(Remake Pipeline) --> H
        J(Creation Agent) --> B
        J --> C
        J --> D
        J --> E
        J --> F
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [controllers/video.py:1-976](), [prompts/storyboard.py:1-601](), [schemas/video.py:1-156](), [schemas/scene.py:1-315](), [services/reference/handler.py:1-384](), [services/storyboard/handler.py:1-227](), [services/storyboard/generator.py:1-138](), [services/video/merge.py:1-288]()

### Entity Extraction & Project Analysis
This subsystem is responsible for identifying key entities (characters, locations, items) from the novel text and performing an initial analysis of the project. It populates the database with structured data that informs subsequent generation steps. For details, see [Entity Extraction & Project Analysis](#3.2).

### Storyboard Generation
The storyboard generation pipeline takes the extracted entities and chapter text to create a detailed visual and narrative plan for each scene. This involves defining camera angles, visual styles, actions, and dialogue. For details, see [Storyboard Generation](#3.3).

### Asset & Image Generation
This subsystem focuses on creating visual assets, such as character designs, environment art, and props, based on the extracted entities and storyboard descriptions. It leverages various image generation models and manages asset variants and generation history. For details, see [Asset & Image Generation](#3.4).

### Video Generation & Merging
The core video generation process takes the detailed storyboard and generated assets to produce individual video clips for each scene. It handles provider integrations, continuity, and finally merges these clips into a complete chapter video. For details, see [Video Generation & Merging](#3.5).

### Remake Pipeline (Video → Short Drama)
The remake pipeline allows for the transformation of existing videos into short dramas, offering functionalities like scene detection, media preparation, and episode materialization. For details, see [Remake Pipeline (Video → Short Drama)](#3.6).

### Creation Agent
The Creation Agent acts as an orchestrator and intelligent assistant, interacting with various AI subsystems to manage the creation process, track changes, and maintain context. For details, see [Creation Agent](#3.7).

### Prompt Engineering & Templates
Underpinning all AI generation subsystems is a robust prompt engineering framework. This includes a catalog of templates, language resolution, and helpers for structured JSON output from LLMs. For details, see [Prompt Engineering & Templates](#3.1).

## AI Generation Workflow

The following diagram illustrates the high-level flow of AI generation, from initial text input to the final video output, highlighting the interaction between different components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Novel[Novel Text]
        NL_Chapter[Chapter Content]
        NL_Scene_Desc[Scene Description]
        NL_Prompt[Video Prompt]
    end

    subgraph "Code Entity Space"
        CE_Chapter[models.chapter.Chapter]
        CE_Scene[models.scene.Scene]
        CE_Asset[models.asset.Asset]
        CE_Video[models.video.Video]
        CE_AiModelConfig[models.config.AiModelConfig]
        CE_SceneEntity[schemas.scene.SceneEntity]
        CE_Storyboard[schemas.scene.Storyboard]
        CE_SoraScenePromptConfig[schemas.scene.SoraScenePromptConfig]
        CE_VideoGenerateRequest[schemas.video.VideoGenerateRequest]
        CE_VideoMergeRequest[schemas.video.VideoMergeRequest]
    end

    subgraph "AI Subsystems"
        S_Extraction[services.extraction.handler.ExtractionHandler]
        S_Storyboard[services.storyboard.handler.StoryboardTaskHandler]
        S_ImageGen[services.reference.handler.ReferenceImageTaskHandler]
        S_VideoGen[controllers.video.VideoController.generate]
        S_VideoMerge[services.video.merge.VideoMerger.merge_videos_from_storage]
        S_PromptEng[prompts.*]
    end

    NL_Novel --> CE_Chapter
    CE_Chapter --> S_Extraction
    S_Extraction --> CE_Asset
    CE_Chapter --> S_Storyboard
    CE_Asset --> S_Storyboard
    S_Storyboard --> CE_SceneEntity
    S_Storyboard --> CE_Storyboard
    CE_Storyboard --> CE_SoraScenePromptConfig
    CE_SoraScenePromptConfig --> CE_Scene
    CE_Scene --> S_ImageGen
    CE_Scene --> S_VideoGen
    CE_Asset --> S_VideoGen
    S_ImageGen --> CE_Asset
    S_VideoGen --> CE_VideoGenerateRequest
    S_VideoGen --> CE_Video
    CE_Video --> S_VideoMerge
    S_VideoMerge --> CE_VideoMergeRequest
    S_PromptEng --> S_Storyboard
    S_PromptEng --> S_VideoGen

    style NL_Novel fill:#bbf,stroke:#333,stroke-width:2px
    style NL_Chapter fill:#bbf,stroke:#333,stroke-width:2px
    style NL_Scene_Desc fill:#bbf,stroke:#333,stroke-width:2px
    style NL_Prompt fill:#bbf,stroke:#333,stroke-width:2px

    style CE_Chapter fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Scene fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Asset fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Video fill:#ccf,stroke:#333,stroke-width:2px
    style CE_AiModelConfig fill:#ccf,stroke:#333,stroke-width:2px
    style CE_SceneEntity fill:#ccf,stroke:#333,stroke-width:2px
    style CE_Storyboard fill:#ccf,stroke:#333,stroke-width:2px
    style CE_SoraScenePromptConfig fill:#ccf,stroke:#333,stroke-width:2px
    style CE_VideoGenerateRequest fill:#ccf,stroke:#333,stroke-width:2px
    style CE_VideoMergeRequest fill:#ccf,stroke:#333,stroke-width:2px

    style S_Extraction fill:#cfc,stroke:#333,stroke-width:2px
    style S_Storyboard fill:#cfc,stroke:#333,stroke-width:2px
    style S_ImageGen fill:#cfc,stroke:#333,stroke-width:2px
    style S_VideoGen fill:#cfc,stroke:#333,stroke-width:2px
    style S_VideoMerge fill:#cfc,stroke:#333,stroke-width:2px
    style S_PromptEng fill:#cfc,stroke:#333,stroke-width:2px
```
Sources: [controllers/video.py:1-976](), [prompts/storyboard.py:1-601](), [schemas/video.py:1-156](), [schemas/scene.py:1-315](), [services/reference/handler.py:1-384](), [services/storyboard/handler.py:1-227](), [services/storyboard/generator.py:1-138](), [services/video/merge.py:1-288]()

## Detailed Subsystem Breakdown

### Prompt Engineering & Templates
This subsystem manages all aspects of constructing effective prompts for various AI models. It includes a `prompts/` package containing templates for storyboard generation, entity extraction, reference image generation, video generation, and more. It also handles prompt language resolution and provides helpers for ensuring LLM outputs conform to JSON schemas, as seen in `services/llm/json_output.py` [services/llm/json_output.py:70-101]().
For details, see [Prompt Engineering & Templates](#3.1).

### Entity Extraction & Project Analysis
The entity extraction process, handled by `services.extraction.handler.ExtractionHandler`, takes raw chapter text and identifies key narrative elements. These elements are then persisted as `SceneEntity` objects [schemas/scene.py:16-26](), which are crucial for maintaining consistency across the entire generation pipeline. Project analysis further refines this data and can trigger asset backfill operations.
For details, see [Entity Extraction & Project Analysis](#3.2).

### Storyboard Generation
The `services.storyboard.handler.StoryboardTaskHandler` orchestrates the creation of detailed storyboards. It utilizes `services.storyboard.generator.generate_storyboard` [services/storyboard/generator.py:69-80]() to interact with LLMs, generating `SoraScenePromptConfig` objects [schemas/scene.py:65-187]() that define each shot's visual and narrative parameters. This process involves narrative chunking and continuation batches to manage context limits and ensure coherence across scenes.
For details, see [Storyboard Generation](#3.3).

### Asset & Image Generation
The `services.reference.handler.ReferenceImageTaskHandler` is responsible for generating and managing visual assets. This includes creating variants of assets, tracking generation history, and integrating with various image generation gateways and protocol adapters (e.g., OpenAI-compatible, Ark, MiniMax, Dashscope). Generated images are stored and resolved via `_persist_generated_image` [services/reference/handler.py:176-191]().
For details, see [Asset & Image Generation](#3.4).

### Video Generation & Merging
The `controllers.video.VideoController` manages the lifecycle of video generation. It handles requests to generate videos for individual scenes, queries their status, and integrates with various video providers. Key functionalities include `_compose_video_prompt` [controllers/video.py:163-175]() for prompt construction, `resolve_assets` [controllers/video.py:33]() for asset resolution, and `last_frame_service` [controllers/video.py:44]() for continuity. Once individual scene videos are ready, the `services.video.merge.VideoMerger` [services/video/merge.py:49-50]() combines them into a complete chapter video, as demonstrated by `merge_videos_from_storage` [services/video/merge.py:124-130]().
For details, see [Video Generation & Merging](#3.5).

### Remake Pipeline (Video → Short Drama)
The remake pipeline, located in `services/remake`, provides tools to convert existing videos into short drama episodes. This involves uploading source material, detecting scenes, preparing media, and dispatching a pipeline to materialize episodes. The `api/remake` endpoints and `RemakeWorkshopPage` in the frontend facilitate user interaction with this powerful feature.
For details, see [Remake Pipeline (Video → Short Drama)](#3.6).

### Creation Agent
The `services.creation_agent` module houses the intelligent agent responsible for overseeing and assisting the creative process. This agent utilizes tools, maintains sessions and memory, performs retrieval, and manages context budgets. It tracks changes to creation objects and interacts with various prompts and model boundaries to guide the generation workflow.
For details, see [Creation Agent](#3.7).

Sources: [controllers/video.py:1-976](), [prompts/storyboard.py:1-601](), [schemas/video.py:1-156](), [schemas/scene.py:1-315](), [services/reference/handler.py:1-384](), [services/storyboard/handler.py:1-227](), [services/storyboard/generator.py:1-138](), [services/video/merge.py:1-288](), [services/llm/json_output.py:70-101]()

---

# Page: Prompt Engineering & Templates

# Prompt Engineering & Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/superpowers/verification/2026-09-22-creation-agent-compact-ui.md
- docs/superpowers/verification/2026-09-22-creation-agent-prompt-standards.md
- docs/superpowers/verification/2026-09-22-creation-agent-selected-edit.md
- prompts/creation_standards.py
- prompts/extraction.py
- prompts/reference.py
- prompts/storyboard.py
- prompts/styles.py
- schemas/scene.py
- services/llm/json_output.py
- services/storyboard/generator.py
- services/storyboard/handler.py
- test/test_services/test_prompt_language.py
- test/test_services/test_storyboard_prompts.py
- test/test_services/test_style_prompts.py
- web/src/components/ShortDramaWorkspaceShell.spec.ts
- web/src/components/ShortDramaWorkspaceShell.vue

</details>



This page details the prompt engineering and templating mechanisms within the NovelVids codebase, primarily focusing on the `prompts/` package. It covers how prompts are constructed for various AI generation subsystems, including storyboard generation, entity extraction, reference image generation, video generation, and project analysis. The scope includes the use of templates, prompt language resolution, and helpers for LLM JSON output.

## Prompt Catalog and Language Resolution

The `prompts/` package centralizes prompt templates and their rendering logic. It uses a catalog system to manage different prompt variations, especially for multilingual support (Chinese and English).

The `prompts.catalog` module provides functions like `template` and `text` to load prompt content from `.md` files and JSON catalogs, respectively [prompts/catalog.py](). This allows for easy management and localization of prompt components.

Prompt language resolution is handled by `utils.prompt_language.normalize_prompt_language` [utils/prompt_language.py](). This function ensures that the correct language-specific templates and instructions are used when constructing prompts. For example, `STORYBOARD_LANGUAGE_INSTRUCTIONS` [prompts/storyboard.py:64-66]() dynamically loads language-specific instructions for storyboard generation.

Sources:
- [prompts/catalog.py]()
- [prompts/storyboard.py:64-66]()
- [utils/prompt_language.py]()

## Storyboard Prompt Engineering

Storyboard generation is a core feature, and its prompts are meticulously crafted to guide the LLM in producing detailed scene configurations. The `prompts/storyboard.py` module contains the logic for building these prompts.

The main function for constructing storyboard messages is `build_storyboard_messages` [prompts/storyboard.py:230-230](). This function takes narrative text, extracted entities, prompt language, and a storyboard strategy as input. It assembles a series of messages for the LLM, including:
- A system prompt (`STORYBOARD_SYSTEM_PROMPT`) [prompts/storyboard.py:69]() that sets the overall tone and instructions, including language rules and continuity requirements.
- Asset messages (`STORYBOARD_ASSET_MESSAGE`) [prompts/storyboard.py:72]() that provide details about the entities involved.
- Narrative messages (`STORYBOARD_NARRATIVE_MESSAGE`) [prompts/storyboard.py:74]() containing the chapter content.
- Task-specific messages (`STORYBOARD_INITIAL_TASK_MESSAGE`, `STORYBOARD_CONTINUATION_TASK_MESSAGE`) [prompts/storyboard.py:80-83]() for initial and continuation batches.

The `StoryboardEntity` and `StoryboardShot` protocols [prompts/storyboard.py:20-51]() define the minimum data required for prompt rendering. `SceneEntity` [schemas/scene.py:16-25]() is the concrete Pydantic model used for entities.

A crucial aspect of storyboard prompting is asset reference normalization. The `_asset_reference_candidates` function [prompts/storyboard.py:141-162]() identifies canonical asset names and their aliases. `_normalize_asset_reference_text` [prompts/storyboard.py:165-207]() and `normalize_storyboard_reference_text` [prompts/storyboard.py:210-214]() ensure that asset references in the prompt text are consistently formatted (e.g., `@ {CanonicalName}`). This helps the LLM correctly identify and use assets.

The `normalized_storyboard_reference_fields` function [prompts/storyboard.py:217-221]() updates shot fields with normalized asset references, ensuring that the LLM's output adheres to the expected format.

### Storyboard Generation Flow

The `services.storyboard.generator.generate_storyboard` function [services/storyboard/generator.py:68-80]() orchestrates the storyboard generation process. It uses `NarrativeChunker` [services/storyboard/generator.py:90-93]() to split long chapter texts into manageable chunks, especially when dealing with context limits. This allows for bounded continuation batches, where the LLM generates shots for one chunk, and then a continuity summary is passed to the next batch to maintain coherence.

The `StoryboardTaskHandler` [services/storyboard/handler.py:24-26]() is responsible for executing the storyboard generation task. It retrieves chapter and asset data, constructs `SceneEntity` objects [services/storyboard/handler.py:56-67](), and calls `generate_storyboard` [services/storyboard/handler.py:76-88](). After generation, it persists the generated scenes to the database using `_save_scenes` and `_persist_scenes` [services/storyboard/handler.py:119-164]().

#### Storyboard Generation Process
```mermaid
graph TD
    A[Chapter Content] --> B{NarrativeChunker.split};
    B --> C[Chunk 1];
    B --> D[Chunk 2];
    C --> E[build_storyboard_messages (initial)];
    D --> F[build_storyboard_messages (continuation)];
    E --> G{create_json_completion};
    F --> H{create_json_completion};
    G --> I[Storyboard (Batch 1)];
    H --> J[Storyboard (Batch 2)];
    I --> K[Aggregate Storyboard Shots];
    J --> K;
    K --> L[Persist Scenes];
    L --> M[Generated Scenes];

    subgraph "Prompt Engineering"
        E -- "System Prompt, Asset Details, Narrative" --> G;
        F -- "System Prompt, Asset Details, Narrative, Previous Shot Summary" --> H;
    end

    subgraph "Asset Reference Normalization"
        N[SceneEntity] --> O[_asset_reference_candidates];
        O --> P[_normalize_asset_reference_text];
        P --> Q[normalized_storyboard_reference_fields];
        Q --> L;
    end

    subgraph "LLM Interaction"
        G -- "Storyboard Pydantic Model" --> R[LLM];
        H -- "Storyboard Pydantic Model" --> R;
        R -- "JSON Output" --> G;
        R -- "JSON Output" --> H;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Storyboard Generation Data Flow**

Sources:
- [prompts/storyboard.py]()
- [schemas/scene.py:16-25]()
- [prompts/storyboard.py:20-51]()
- [prompts/storyboard.py:230-230]()
- [prompts/storyboard.py:69]()
- [prompts/storyboard.py:72]()
- [prompts/storyboard.py:74]()
- [prompts/storyboard.py:80-83]()
- [prompts/storyboard.py:141-162]()
- [prompts/storyboard.py:165-207]()
- [prompts/storyboard.py:210-214]()
- [prompts/storyboard.py:217-221]()
- [services/storyboard/generator.py:68-80]()
- [services/storyboard/generator.py:90-93]()
- [services/storyboard/handler.py:24-26]()
- [services/storyboard/handler.py:56-67]()
- [services/storyboard/handler.py:76-88]()
- [services/storyboard/handler.py:119-164]()
- [test/test_services/test_storyboard_prompts.py:68-94]()

## Entity Extraction Prompts

The `prompts/extraction.py` module defines prompts for extracting entities (characters, scenes, items) from novel text. This process is crucial for identifying key elements that will be used in subsequent generation steps.

The `render_extraction_system` function [prompts/extraction.py:127-134]() constructs the system prompt for asset extraction. This prompt includes detailed visual rules for different asset types (person, group, scene, item) loaded from templates like `character_rules.md`, `group_rules.md`, `scene_rules.md`, and `item_rules.md` [prompts/extraction.py:115-124]().

The `SINGLE_CHARACTER_TRAIT_LABELS` and `GROUP_PORTRAIT_TRAIT_LABELS` [prompts/extraction.py:8-41]() define the expected fields for character and group visual traits, respectively. The `ensure_ordered_trait_labels` function [prompts/extraction.py:61-96]() validates that the extracted traits adhere to these predefined structures and do not use placeholder values.

The `trait_labels` function [prompts/extraction.py:137-139]() provides the correct set of trait labels based on whether it's for a group or a single character, and also supports language localization.

Sources:
- [prompts/extraction.py]()
- [prompts/extraction.py:127-134]()
- [prompts/extraction.py:115-124]()
- [prompts/extraction.py:8-41]()
- [prompts/extraction.py:61-96]()
- [prompts/extraction.py:137-139]()
- [test/test_services/test_prompt_language.py:73-111]()

## Reference Image Prompts

The `prompts/reference.py` module handles the generation of prompts for creating reference images for assets. These prompts are designed to produce consistent visual representations of characters, scenes, and items.

The `render_default_asset_prompt` function [prompts/reference.py:44-82]() is the primary renderer. It takes the asset type, visual traits, prompt language, aspect ratio, and reference layout as input. It dynamically selects the appropriate template (e.g., `reference_character.md`, `reference_scene.md`, `reference_item.md`) [prompts/reference.py:73-79]() to construct the prompt.

A key feature is `is_complete_reference_prompt` [prompts/reference.py:38-41](), which checks if a given prompt already contains an explicit image generation task. This prevents redundant instructions when users provide their own detailed prompts.

The module also defines markers like `CHARACTER_TURNAROUND` and `GROUP_PORTRAIT` [prompts/reference.py:7-8]() to specify different reference image layouts.

Sources:
- [prompts/reference.py]()
- [prompts/reference.py:44-82]()
- [prompts/reference.py:73-79]()
- [prompts/reference.py:38-41]()
- [prompts/reference.py:7-8]()
- [test/test_services/test_prompt_language.py:114-199]()

## Video and Style Prompts

The `prompts/styles.py` module manages visual style prompts for both image and video generation. This allows users to select a predefined style or provide a custom one, influencing the aesthetic output of the AI models.

The `StylePromptSet` dataclass [prompts/styles.py:18-24]() encapsulates the key, label, and separate image and video prompts for each style. `STYLE_PROMPTS` [prompts/styles.py:26-29]() is a dictionary holding all predefined styles, loaded from `styles.json` [prompts/styles.py:28]().

Functions like `image_style_suffix` [prompts/styles.py:46-51]() and `video_style_suffix` [prompts/styles.py:54-59]() append style-specific instructions to the base prompts. `image_project_style_suffix` [prompts/styles.py:62-71]() and `video_project_style_suffix` [prompts/styles.py:74-83]() handle project-level style settings, allowing for custom style prompts to override predefined ones.

The `list_styles` [prompts/styles.py:86-90]() and `list_remake_styles` [prompts/styles.py:93-98]() functions provide lists of available styles, with `list_remake_styles` including an "AI recognition" option (`AUTO_STYLE_KEY`) [prompts/styles.py:14-15]() for the remake workshop.

Sources:
- [prompts/styles.py]()
- [prompts/styles.py:18-24]()
- [prompts/styles.py:26-29]()
- [prompts/styles.py:28]()
- [prompts/styles.py:46-51]()
- [prompts/styles.py:54-59]()
- [prompts/styles.py:62-71]()
- [prompts/styles.py:74-83]()
- [prompts/styles.py:86-90]()
- [prompts/styles.py:93-98]()
- [prompts/styles.py:14-15]()
- [test/test_services/test_style_prompts.py:39-53]()
- [test/test_services/test_style_prompts.py:94-105]()

## LLM JSON Output Helper

The `services.llm.json_output` module provides utilities for interacting with LLMs that are expected to return structured JSON output. This is critical for ensuring that the AI's responses can be reliably parsed and validated against Pydantic models.

The `create_json_completion` function [services/llm/json_output.py:70-81]() is the central entry point. It takes an `AsyncOpenAI` client, model name, messages, and a `response_model` (a Pydantic `BaseModel`) as input.
- It injects a JSON instruction into the system prompt to guide the LLM in producing valid JSON [services/llm/json_output.py:90-101]().
- It conditionally sets the `response_format` to `json_object` for models that support it [services/llm/json_output.py:107-108]().
- It handles `thinking` and `max_tokens` parameters to control the LLM's behavior [services/llm/json_output.py:109-112]().
- After receiving the completion, it extracts the JSON content using `_extract_json` [services/llm/json_output.py:128-129]() and validates it against the `response_model` using `model_validate` [services/llm/json_output.py:144]().

Error handling includes `JsonCompletionTruncatedError` [services/llm/json_output.py:120-123]() for cases where the output is cut short and `JsonCompletionError` [services/llm/json_output.py:124-143]() for other parsing or refusal issues. The `completion_usage` function [services/llm/json_output.py:29-37]() extracts token usage for billing purposes.

The `_extract_json` function [services/llm/json_output.py:40-62]() is robust, capable of extracting JSON from plain text, Markdown code blocks, or text with additional explanations.

```mermaid
graph TD
    A[Input Messages] --> B[create_json_completion];
    B -- "Inject JSON Instruction" --> C[Controlled Messages];
    C -- "Optional: response_format=json_object" --> D[AsyncOpenAI.chat.completions.create];
    D --> E[LLM Completion];
    E -- "Extract Content" --> F[_extract_json];
    F -- "Validate against Pydantic Model" --> G[response_model.model_validate];
    G --> H[Structured Output (BaseModel)];
    E --> I[Completion Usage];
    B -- "Error Handling" --> J[JsonCompletionTruncatedError / JsonCompletionError];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: LLM JSON Output Helper Flow**

Sources:
- [services/llm/json_output.py]()
- [services/llm/json_output.py:70-81]()
- [services/llm/json_output.py:90-101]()
- [services/llm/json_output.py:107-108]()
- [services/llm/json_output.py:109-112]()
- [services/llm/json_output.py:128-129]()
- [services/llm/json_output.py:144]()
- [services/llm/json_output.py:120-123]()
- [services/llm/json_output.py:124-143]()
- [services/llm/json_output.py:29-37]()
- [services/llm/json_output.py:40-62]()

## Creation Standards and Project Analysis Prompts

The `prompts/creation_standards.py` module (not fully shown but implied by the TOC) would likely contain templates and rules for maintaining consistency and quality across generated content. This could include guidelines for narrative structure, character consistency, or visual coherence.

The `prompts.project_analysis` module (not fully shown but implied by the TOC) would contain prompts used for analyzing the overall project, such as generating cover prompts (`render_cover_prompt` [prompts/project_analysis.py:33]()). This helps in creating high-level summaries or marketing materials for the novel.

Sources:
- [prompts/creation_standards.py]()
- [prompts/project_analysis.py]()
- [prompts/project_analysis.py:33]()

---

# Page: Entity Extraction & Project Analysis

# Entity Extraction & Project Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- schemas/asset_variant.py
- schemas/media_library.py
- scripts/backfill_scene_assets.py
- services/extraction/extractor.py
- services/extraction/handler.py
- services/project_analysis/handler.py
- services/scene_asset_backfill.py
- test/test_api/test_extraction_api.py
- test/test_controllers/test_chapter_controller.py
- test/test_services/test_extraction_handler.py
- test/test_services/test_json_output.py
- test/test_services/test_project_analysis_handler.py
- test/test_services/test_scene_asset_backfill.py
- test/test_services/test_storyboard_handler.py

</details>



This page details the backend services responsible for extracting entities (characters, scenes, items) from novel text, performing a comprehensive project analysis of the novel, and the mechanism for backfilling scene assets. These processes are crucial for transforming raw novel content into structured data that can be used for AI-driven content generation.

## 3.2.1. Entity Extraction

Entity extraction is the process of identifying and categorizing key elements from the novel's chapter text. This includes identifying characters, locations (scenes), and significant objects (items), along with their descriptions and aliases. The extracted entities are then persisted as `Asset` objects in the database.

### Implementation Details

The core logic for entity extraction resides in the `services/extraction` package.

#### Data Flow

1.  **Request Initiation**: An API call to `/api/chapter/extract/{chapter_id}` [test/test_api/test_extraction_api.py:161]() triggers the extraction process for a specific chapter.
2.  **Task Submission**: The `ChapterController` [test/test_controllers/test_chapter_controller.py:146]() submits an `AiTask` of type `AiTaskTypeEnum.extraction` to the `ai_task_executor` [test/test_controllers/test_chapter_controller.py:145]().
3.  **Task Execution**: The `ExtractionTaskHandler` [services/extraction/handler.py:43-64]() is responsible for executing the extraction task.
    *   It loads the chapter content and existing assets using `ExtractionContextLoader` [services/extraction/handler.py:58]().
    *   It builds the LLM prompt messages using `ExtractionMessageBuilder` [services/extraction/handler.py:59]().
    *   It validates the context budget using `ContextBudgetPolicy` [services/extraction/handler.py:60-63]().
    *   It calls the LLM via `AssetExtractor` [services/extraction/handler.py:63]().
    *   It prepares the extracted data using `AssetPromptPreparationService` [services/extraction/handler.py:61]().
    *   It persists the extracted entities as `Asset` objects using `AssetUpsertService` [services/extraction/handler.py:60]().
4.  **Persistence**: The extracted entities are saved as `Asset` records in the database, with their `asset_type` (e.g., `person`, `scene`, `item`), `canonical_name`, `aliases`, `description`, and `base_traits` (visual descriptions for image generation).

#### Key Classes and Functions

*   **`ExtractionTaskHandler`** (`services/extraction/handler.py`):
    *   Implements `BaseTaskHandler` [services/extraction/handler.py:29]().
    *   The `execute` method orchestrates the entire extraction process [services/extraction/handler.py:65-181]().
    *   It takes `request_params` including `chapter_id`, `novel_id`, LLM configuration (`base_url`, `api_key`, `model`), and `prompt_language`.
    *   It uses several injected collaborators:
        *   `ExtractionContextLoader`: Loads the novel, chapter, and existing assets for context [services/extraction/handler.py:58]().
        *   `ExtractionMessageBuilder`: Constructs the LLM prompt messages based on the loaded context [services/extraction/handler.py:59]().
        *   `ContextBudgetPolicy`: Validates the length of the generated messages against a maximum context character limit [services/extraction/handler.py:60-63]().
        *   `AssetExtractor`: Interfaces with the LLM to perform the actual extraction [services/extraction/handler.py:63]().
        *   `AssetPromptPreparationService`: Prepares the extracted data for persistence [services/extraction/handler.py:61]().
        *   `AssetUpsertService`: Handles the creation or updating of `Asset` records in the database [services/extraction/handler.py:60]().

*   **`AssetExtractor`** (`services/extraction/extractor.py`):
    *   A gateway for sending prepared extraction messages to an LLM [services/extraction/extractor.py:105-106]().
    *   The `extract` method [services/extraction/extractor.py:123-143]() uses `create_json_completion` [services/llm/json_output:11]() to get structured JSON output from the LLM.
    *   It defines Pydantic models for the expected LLM output: `Person` [services/extraction/extractor.py:34-68](), `Scene` [services/extraction/extractor.py:70-74](), `Item` [services/extraction/extractor.py:77-81](), and `AssetExtractionResult` [services/extraction/extractor.py:84-90]().
    *   `AssetExtractionGatewayError` [services/extraction/extractor.py:24-32]() is raised for LLM call failures.

*   **`Person`, `Scene`, `Item`** (`services/extraction/extractor.py`):
    *   Pydantic models representing the extracted entities.
    *   They include fields like `name`, `aliases`, `description`, and `base_traits` (a structured visual description for image generation).
    *   `Person` includes validation for `base_traits` to ensure they conform to `SINGLE_CHARACTER_TRAIT_LABELS` or `GROUP_PORTRAIT_TRAIT_LABELS` [services/extraction/extractor.py:50-63]().

### Entity Extraction Process Diagram

```mermaid
graph TD
    A[API Request: POST /api/chapter/extract/{chapter_id}] --> B(ChapterController.extract)
    B --> C{ai_task_executor.submit(AiTaskTypeEnum.extraction)}
    C --> D(AiTask: ExtractionTaskHandler.execute)

    subgraph ExtractionTaskHandler
        D --> D1(ExtractionContextLoader.load)
        D1 -- "Novel, Chapter, Existing Assets" --> D2(ExtractionMessageBuilder.build)
        D2 -- "LLM Messages" --> D3(ContextBudgetPolicy.validate)
        D3 -- "Validated Messages" --> D4(AssetExtractor.extract)
        D4 -- "LLM Call (AsyncOpenAI)" --> D5{LLM Response (JSON)}
        D5 -- "AssetExtractionResult" --> D6(AssetPromptPreparationService.prepare)
        D6 -- "Prepared Assets" --> D7(AssetUpsertService.save_result)
        D7 -- "Creates/Updates Asset records" --> D8(Database: Asset Table)
    end

    D8 --> E(Task Completion: AiTask Status = COMPLETED)
```
Sources:
- [test/test_api/test_extraction_api.py:161]()
- [test/test_controllers/test_chapter_controller.py:146]()
- [test/test_controllers/test_chapter_controller.py:145]()
- [services/extraction/handler.py:43-64]()
- [services/extraction/handler.py:58]()
- [services/extraction/handler.py:59]()
- [services/extraction/handler.py:60-63]()
- [services/extraction/handler.py:63]()
- [services/extraction/handler.py:61]()
- [services/extraction/handler.py:60]()
- [services/extraction/handler.py:65-181]()
- [services/extraction/extractor.py:105-106]()
- [services/extraction/extractor.py:123-143]()
- [services/llm/json_output:11]()
- [services/extraction/extractor.py:34-68]()
- [services/extraction/extractor.py:70-74]()
- [services/extraction/extractor.py:77-81]()
- [services/extraction/extractor.py:84-90]()
- [services/extraction/extractor.py:24-32]()
- [services/extraction/extractor.py:50-63]()

## 3.2.2. Project Analysis

Project analysis involves a deeper understanding of the novel's overall structure, themes, and key elements. This includes identifying book types, outlining the story, and detailing key characters with their roles and visual traits. It also generates a cover image for the novel.

### Implementation Details

The `services/project_analysis` package handles the project analysis.

#### Data Flow

1.  **Task Initiation**: A task of type `AiTaskTypeEnum.project_analysis` is submitted, typically for a `Novel` object.
2.  **Task Execution**: The `ProjectAnalysisTaskHandler` [services/project_analysis/handler.py:14]() executes the task.
    *   It constructs a material string for analysis, sampling chapters if the novel content is too long [services/project_analysis/handler.py:71-110]().
    *   It renders analysis messages for the LLM using `render_analysis_messages` [services/project_analysis/handler.py:28]().
    *   It calls the LLM to generate `BookAnalysis` [services/project_analysis/handler.py:65-69]() (book types, story outline, key characters).
    *   It generates a cover image for the novel using `generate_images` [services/image_generation:36]() and saves it via `_save_cover` [services/project_analysis/handler.py:113-164]().
    *   It synchronizes character assets by creating or updating `Asset` records for `KeyCharacter` objects [services/project_analysis/handler.py:176-185]().
    *   It updates the `Novel` record with the extracted `tags`, `story_outline`, and `cover` image URL.

#### Key Classes and Functions

*   **`ProjectAnalysisTaskHandler`** (`services/project_analysis/handler.py`):
    *   Implements `BaseTaskHandler` [services/ai_task_executor:29]().
    *   The `execute` method [services/project_analysis/handler.py:187-304]() performs the analysis.
    *   `_build_analysis_material` [services/project_analysis/handler.py:71-110]() prepares the text input for the LLM, handling long novels by sampling chapters.
    *   `BookAnalysis` [services/project_analysis/handler.py:65-69]() is the Pydantic model for the LLM's structured output, containing `book_types`, `story_outline`, and `key_characters`.
    *   `KeyCharacter` [services/project_analysis/handler.py:47-63]() defines the structure for extracted characters, including `name`, `aliases`, `role`, `description`, `base_traits`, and `chapter_numbers`. It includes a validator for `base_traits` to ensure structured visual descriptions [services/project_analysis/handler.py:55-62]().
    *   `_save_cover` [services/project_analysis/handler.py:113-164]() handles downloading and storing the generated cover image, including creating derivatives.
    *   `_sync_character_assets` [services/project_analysis/handler.py:176-185]() creates or updates `Asset` records for the identified key characters.

### Project Analysis Process Diagram

```mermaid
graph TD
    A[AiTask: ProjectAnalysisTaskHandler.execute] --> B(Load Novel and Chapters)
    B --> C{_build_analysis_material: Sample text if too long}
    C -- "Analysis Material" --> D(render_analysis_messages)
    D -- "LLM Messages" --> E{LLM Call (AsyncOpenAI)}
    E -- "BookAnalysis (JSON)" --> F(Parse BookAnalysis)

    subgraph BookAnalysis
        F --> F1(book_types)
        F --> F2(story_outline)
        F --> F3(key_characters)
    end

    F3 -- "KeyCharacter List" --> G{_sync_character_assets: Create/Update Asset records}
    G --> H(Database: Asset Table)

    F --> I(render_cover_prompt)
    I -- "Cover Prompt" --> J{generate_images}
    J -- "Image URL/Base64" --> K(_save_cover)
    K -- "Stores image, creates derivatives" --> L(OSS/Local Storage)

    F1, F2, K --> M(Update Novel record: tags, story_outline, cover)
    M --> N(Database: Novel Table)
```
Sources:
- [services/project_analysis/handler.py:14]()
- [services/ai_task_executor:29]()
- [services/project_analysis/handler.py:187-304]()
- [services/project_analysis/handler.py:71-110]()
- [services/project_analysis/handler.py:65-69]()
- [services/project_analysis/handler.py:28]()
- [services/image_generation:36]()
- [services/project_analysis/handler.py:113-164]()
- [services/project_analysis/handler.py:176-185]()
- [services/project_analysis/handler.py:47-63]()
- [services/project_analysis/handler.py:55-62]()

## 3.2.3. Scene Asset Backfill

The scene asset backfill is a utility process designed to link existing `Asset` entities to `Scene` objects based on mentions within the scene's prompt. This ensures that scenes correctly reference the characters, items, and other assets that appear in them, which is crucial for subsequent video generation steps.

### Implementation Details

The backfill logic is primarily contained within `services/scene_asset_backfill.py`.

#### Data Flow

1.  **Initiation**: The `backfill_scene_assets` function is called, typically as a one-off script [scripts/backfill_scene_assets.py:21]().
2.  **Scene Retrieval**: It iterates through all `Scene` records in the database.
3.  **Asset Identification**: For each scene, it parses the scene's prompt (`scene.prompt`) to identify mentions of assets (e.g., `@张三`).
4.  **Asset Linking**: It attempts to find corresponding `Asset` records based on the identified mentions.
5.  **Relationship Update**: If assets are found, it establishes a many-to-many relationship between the `Scene` and the `Asset` objects. This is done by updating the `scene.assets` relationship.

#### Key Functions

*   **`backfill_scene_assets`** (`services/scene_asset_backfill.py`):
    *   This asynchronous function performs the main backfill operation.
    *   It queries all `Scene` objects that do not yet have associated assets.
    *   It uses `parse_scene_prompt_references` to extract asset mentions from the scene's prompt.
    *   It then fetches the corresponding `Asset` objects and updates the `scene.assets` relationship.
    *   The process is idempotent, meaning it can be run multiple times without creating duplicate associations [scripts/backfill_scene_assets.py:6]().

### Scene Asset Backfill Diagram

```mermaid
graph TD
    A[Start: backfill_scene_assets()] --> B(Query all Scene records without linked Assets)
    B --> C{For each Scene}
    C --> D(Parse scene.prompt for asset mentions: @AssetCanonicalName)
    D -- "Mentioned Asset Names" --> E(Query Asset table by canonical_name/aliases)
    E -- "Matching Asset IDs" --> F(Link Scene to Assets: scene.assets.add(asset))
    F --> G{Update Scene record}
    G --> H(Database: Scene_Asset_M2M Table)
    H --> C
    C -- "All Scenes Processed" --> I(End)
```
Sources:
- [scripts/backfill_scene_assets.py:21]()
- [scripts/backfill_scene_assets.py:6]()

---

# Page: Storyboard Generation

# Storyboard Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/superpowers/plans/2026-09-09-creation-agent-usability.md
- prompts/project_analysis.py
- prompts/storyboard.py
- schemas/scene.py
- scripts/backfill_scene_assets.py
- services/llm/json_output.py
- services/scene_asset_backfill.py
- services/storyboard/entities.py
- services/storyboard/generator.py
- services/storyboard/handler.py
- test/test_services/test_scene_asset_backfill.py
- test/test_services/test_storyboard_handler.py
- test/test_services/test_storyboard_prompts.py

</details>



This page details the storyboard generation subsystem, focusing on the `StoryboardTaskHandler`, the underlying generator logic with narrative chunking and continuation batches, the various storyboard strategies, the `SoraScenePromptConfig` schema for structured prompts, and the process of persisting generated scenes.

## Overview

The storyboard generation process transforms a chapter's narrative content into a sequence of detailed, video-ready scene prompts. This involves several key steps:
1.  **Entity Context Building**: Extracting relevant assets (characters, scenes, items) from the chapter and its associated novel.
2.  **Narrative Chunking**: Dividing the chapter's text into manageable segments for the LLM, ensuring context limits are respected.
3.  **LLM Interaction**: Sending these narrative chunks, along with entity context and creative constraints, to a large language model (LLM) to generate structured scene prompts. This process can involve multiple batches for longer chapters, maintaining continuity between batches.
4.  **Prompt Structuring**: The LLM output adheres to the `SoraScenePromptConfig` schema, providing a rich, detailed description for each video shot.
5.  **Persistence**: Saving the generated scenes and their associated metadata, including linked assets, to the database.

## Storyboard Task Handler

The `StoryboardTaskHandler` [services/storyboard/handler.py:24-227]() is responsible for orchestrating the entire storyboard generation process for a given chapter. It extends `BaseTaskHandler` [services/ai_task_executor.py]() and implements the `execute` method.

### Execution Flow

1.  **Initialization**: The handler receives `request_params` including `chapter_id`, API credentials, model details, and generation parameters like `max_context_characters` and `prompt_language` [services/storyboard/handler.py:28-45]().
2.  **Data Retrieval**: It fetches the `Chapter` and its associated `Novel`, then retrieves all `Asset` objects linked to the novel, filtering them to include only those relevant to the current chapter [services/storyboard/handler.py:47-53]().
3.  **Entity Context**: It constructs a list of `SceneEntity` objects from the retrieved assets. These entities provide the LLM with structured information about characters, scenes, and items, including their names, aliases, and visual descriptions [services/storyboard/handler.py:55-67](). The `visual_entity_description` function [services/storyboard/entities.py:12-21]() is used to clean and combine asset descriptions.
4.  **Creative Constraints**: It retrieves creative constraints relevant to the chapter and its assets from the `creation_memory` [services/storyboard/handler.py:70]().
5.  **LLM Call**: It initializes an `AsyncOpenAI` client [services/storyboard/handler.py:75]() and calls the `generate_storyboard` function [services/storyboard/handler.py:77-88]() to interact with the LLM.
6.  **Scene Persistence**: After successful generation, it calls `_save_scenes` [services/storyboard/handler.py:94-102]() to store the generated `Storyboard` shots as `Scene` records in the database.
7.  **Result Reporting**: It returns a summary of the generated scenes, including the number of scenes created, their IDs, total shots, request duration, and token usage [services/storyboard/handler.py:106-112]().

### Persisting Scenes

The `_save_scenes` method [services/storyboard/handler.py:119-134]() is a wrapper around `_persist_scenes` [services/storyboard/handler.py:136-227]() that ensures the operation is performed within a `project_write` transaction, maintaining data consistency.

The `_persist_scenes` method iterates through each `shot` in the generated `storyboard`:
1.  **Reference Normalization**: It normalizes asset references within the shot's prompt fields using `normalized_storyboard_reference_fields` [services/storyboard/handler.py:143-146](). This ensures that plain text mentions of assets are converted into the structured `@{asset_name}` format, and links them to the corresponding `Asset` records.
2.  **Scene Creation**: It creates a new `Scene` object for each shot, populating its fields from the `SoraScenePromptConfig` [services/storyboard/handler.py:170-190]().
3.  **Metadata Storage**: It stores various metadata, including API response details, request duration, prompt language, and the chosen storyboard strategy, within the `Scene`'s `metadata` field [services/storyboard/handler.py:191-200]().
4.  **Asset Linking**: It identifies all assets referenced in the scene's prompt and establishes a many-to-many relationship between the `Scene` and these `Asset` objects [services/storyboard/handler.py:202-214](). This is crucial for features like the storyboard workspace and asset management.
5.  **Voice Track Handling**: If the chosen strategy is "narration", it extracts and stores voice track information [services/storyboard/handler.py:216-226]().

#### Scene Asset Backfill

A utility script `scripts/backfill_scene_assets.py` [scripts/backfill_scene_assets.py:1-31]() and its corresponding service `services/scene_asset_backfill.py` [services/scene_asset_backfill.py:1-76]() exist to address a historical issue where asset references in scene prompts were not always linked to `Scene.assets`. This script scans existing scenes, identifies `@{entity_name}` references, and establishes the correct relationships, ensuring data consistency.

Sources:
* `services/storyboard/handler.py`
* `services/ai_task_executor.py`
* `services/storyboard/entities.py`
* `scripts/backfill_scene_assets.py`
* `services/scene_asset_backfill.py`
* `test/test_services/test_storyboard_handler.py`
* `test/test_services/test_scene_asset_backfill.py`

### Storyboard Generation Process

```mermaid
graph TD
    A[StoryboardTaskHandler.execute] --> B{Get Chapter & Assets}
    B --> C[Build SceneEntity Context]
    C --> D{Get Creative Constraints}
    D --> E[Call generate_storyboard]
    E --> F{NarrativeChunker.split}
    F --> G{Loop through Chunks}
    G --> H{Build LLM Messages}
    H --> I[create_json_completion]
    I -- Truncated --> J{NarrativeChunker.split_for_retry}
    J --> G
    I -- Success --> K[Append Shots & Completions]
    K --> G
    G -- All Chunks Processed --> L[Aggregate Metadata]
    L --> M[StoryboardTaskHandler._save_scenes]
    M --> N[Persist Scenes to DB]
    N --> O[Link Assets to Scenes]
    O --> P[Return Results]

    subgraph LLM Interaction
        E
        F
        G
        H
        I
        J
        K
        L
    end

    subgraph Persistence
        M
        N
        O
    end
```
**Diagram: Storyboard Generation Flow**

Sources:
* `services/storyboard/handler.py`
* `services/storyboard/generator.py`

## Storyboard Generator

The `generate_storyboard` function [services/storyboard/generator.py:68-138]() is the core logic for interacting with the LLM to produce storyboards. It handles narrative chunking and continuation batches to manage context windows.

### Narrative Chunking

Long chapter texts are split into smaller, manageable `chunks` by the `NarrativeChunker` [services/storyboard/generator.py:90-94](). This is crucial for respecting the LLM's context window limits. If an LLM response is truncated (`JsonCompletionTruncatedError`), the `NarrativeChunker` can further subdivide the problematic chunk for retry [services/storyboard/generator.py:124-129]().

### Continuation Batches

For chapters that require multiple chunks, the generator processes them in batches. Each subsequent batch receives information about the `previous_shot` to maintain continuity across the generated scenes [services/storyboard/generator.py:100-108]().

### LLM Message Construction

The `build_storyboard_messages` function [prompts/storyboard.py:300-360]() constructs the messages sent to the LLM. These messages include:
*   A `system` prompt defining the task, output format, and general instructions [prompts/storyboard.py:69, 300-304]().
*   `user` messages containing the `SceneEntity` context, the narrative chunk, and the specific task instructions (initial or continuation) [prompts/storyboard.py:72-75, 305-360]().
*   Creative constraints are also incorporated into the messages [prompts/storyboard.py:349]().

### JSON Completion

The `create_json_completion` function [services/llm/json_output.py:70-144]() is used to call the LLM and ensure the output is a valid JSON object conforming to the `Storyboard` schema. It handles cases where the LLM might not natively support JSON output by injecting JSON schema instructions into the system prompt [services/llm/json_output.py:90-101](). It also manages potential truncation errors and model refusals [services/llm/json_output.py:120-144]().

Sources:
* `services/storyboard/generator.py`
* `prompts/storyboard.py`
* `services/llm/json_output.py`
* `test/test_services/test_storyboard_prompts.py`

## Storyboard Strategies

Storyboard strategies allow for different narrative approaches during generation. The `storyboard_strategy_factory` [services/storyboard/strategies.py]() resolves the chosen strategy. For example, the "narration" strategy [test/test_services/test_storyboard_prompts.py:102-111]() includes specific instructions for handling voice tracks, ensuring they don't overlap with dialogue and are not always present in every shot.

Sources:
* `services/storyboard/strategies.py`
* `test/test_services/test_storyboard_prompts.py`

## SoraScenePromptConfig Schema

The `SoraScenePromptConfig` [schemas/scene.py:64-189]() Pydantic model defines the structured output expected from the LLM for each scene. This schema is critical for generating high-quality, detailed video prompts.

Key fields include:
*   `sequence`: The order of the shot within the chapter.
*   `description`: A concise summary of the shot's main action and plot.
*   `duration`: The length of the shot (e.g., "4s").
*   `shot_size_and_camera`: Camera framing and position.
*   `visual_style`: The overall visual aesthetic.
*   `effect_restrictions`: Constraints on visual effects.
*   `time_setting`, `environment`, `spatial_relationships`: Detailed environmental and spatial context.
*   `visual_prose`: The core visual description, emphasizing `@{entity_name}` for defined entities.
*   `actions`: Time-coded actions within the shot (e.g., "0.0s-4.0s: 镜头缓慢接近 @{郊区小楼}。").
*   `format_and_look`, `lenses_and_filtration`, `lighting_and_atmosphere`, `grade_and_palette`, `camera_movement`, `sound_design`: Detailed cinematic parameters.
*   `narration`, `dialogue`: Time-coded narration and dialogue.
*   `transition`: Description of how the shot connects to the next.
*   `allowed_effects`: Permitted visual effects.
*   `segments`: Optional internal sub-shots for complex scenes.

The schema includes `field_validator` and `model_validator` to enforce constraints, such as rejecting internal numbering or shorthand descriptions that rely on context [schemas/scene.py:53-61, 188-189]().

### Asset Reference Normalization

The `prompts/storyboard.py` module contains logic for normalizing asset references within text fields. Functions like `_asset_reference_candidates` [prompts/storyboard.py:141-162]() and `_normalize_asset_reference_text` [prompts/storyboard.py:164-207]() identify and convert plain text mentions of assets and their aliases into the structured `@{canonical_name}` format. This ensures consistency and proper linking to `Asset` objects.

Sources:
* `schemas/scene.py`
* `prompts/storyboard.py`
* `test/test_services/test_storyboard_prompts.py`

## Bridging Natural Language and Code Entities

The following diagram illustrates how natural language concepts from the novel are transformed into structured code entities for storyboard generation.

```mermaid
graph TD
    NL_Novel[Novel Text (Natural Language)] --> NL_Chapter[Chapter Text]
    NL_Chapter --> Code_NarrativeChunker[services/storyboard/chunking.py::NarrativeChunker]
    NL_Chapter --> Code_Asset[models/asset.py::Asset]
    Code_Asset --> Code_SceneEntity[schemas/scene.py::SceneEntity]
    Code_SceneEntity --> Code_VisualEntityDesc[services/storyboard/entities.py::visual_entity_description]
    Code_VisualEntityDesc --> Code_BuildMessages[prompts/storyboard.py::build_storyboard_messages]
    Code_NarrativeChunker --> Code_BuildMessages
    Code_BuildMessages --> Code_LLM_API[openai.AsyncOpenAI]
    Code_LLM_API --> Code_CreateJsonCompletion[services/llm/json_output.py::create_json_completion]
    Code_CreateJsonCompletion --> Code_SoraScenePromptConfig[schemas/scene.py::SoraScenePromptConfig]
    Code_SoraScenePromptConfig --> Code_Storyboard[schemas/scene.py::Storyboard]
    Code_Storyboard --> Code_NormalizedRefFields[prompts/storyboard.py::normalized_storyboard_reference_fields]
    Code_NormalizedRefFields --> Code_Scene[models/scene.py::Scene]
    Code_Scene --> Code_SceneAssets[models/scene.py::Scene.assets]

    subgraph Natural Language Space
        NL_Novel
        NL_Chapter
    end

    subgraph Code Entity Space
        Code_NarrativeChunker
        Code_Asset
        Code_SceneEntity
        Code_VisualEntityDesc
        Code_BuildMessages
        Code_LLM_API
        Code_CreateJsonCompletion
        Code_SoraScenePromptConfig
        Code_Storyboard
        Code_NormalizedRefFields
        Code_Scene
        Code_SceneAssets
    end
```
**Diagram: Natural Language to Code Entity Mapping for Storyboard**

Sources:
* `models/asset.py`
* `models/scene.py`
* `schemas/scene.py`
* `prompts/storyboard.py`
* `services/storyboard/chunking.py`
* `services/storyboard/entities.py`
* `services/llm/json_output.py`

## Storyboard Generation with Strategies and Constraints

```mermaid
graph TD
    A[Chapter Content] --> B{NarrativeChunker}
    C[Assets (Characters, Scenes, Items)] --> D[SceneEntity List]
    E[Novel/Chapter Storyboard Strategy] --> F[storyboard_strategy_factory.resolve]
    G[Creative Constraints (from Creation Memory)] --> H[build_storyboard_messages]

    B -- Chunks --> H
    D --> H
    F -- Strategy Config --> H
    H -- LLM Messages --> I[create_json_completion]
    I -- Response --> J[Storyboard (SoraScenePromptConfig)]

    J --> K{Loop through Shots}
    K --> L[Normalize Asset References]
    L --> M[Create Scene Record]
    M --> N[Link Scene to Assets]
    N --> O[Store Metadata (Strategy, API Usage)]
    O --> P[Persisted Scenes]

    subgraph Input Preparation
        A
        B
        C
        D
        E
        F
        G
        H
    end

    subgraph LLM Interaction
        I
        J
    end

    subgraph Persistence
        K
        L
        M
        N
        O
        P
    end
```
**Diagram: Storyboard Generation with Strategies and Constraints**

Sources:
* `services/storyboard/handler.py`
* `services/storyboard/generator.py`
* `prompts/storyboard.py`
* `schemas/scene.py`
* `services/storyboard/strategies.py`
* `services/creation_agent/memory.py`
* `models/scene.py`
* `models/asset.py`

---

# Page: Asset & Image Generation

# 3.4. Asset & Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/asset.py
- controllers/asset.py
- schemas/asset.py
- services/image_generation/adapters.py
- services/image_generation/gateway.py
- services/image_inputs.py
- test/test_api/test_asset_api.py
- test/test_controllers/test_asset_controller.py
- test/test_services/test_image_generation_gateway.py
- test/test_services/test_reference_generator.py
- test/test_services/test_reference_handler.py

</details>



This page details the Asset and Image Generation subsystem, covering the `AssetController` for managing assets and their variants, the process of merging duplicate assets, and the history of image generation tasks. It also describes the `AssetReferenceHandler` and `generate_for_sora_consistency` for generating reference images, and the `image_generation` gateway with its protocol adapters for various AI image generation services (OpenAI-compatible, Ark, MiniMax, Dashscope).

## Asset Management with `AssetController`

The `AssetController` [controllers/asset.py:134-136]() is responsible for the CRUD operations and business logic related to `Asset` and `AssetVariant` models. It extends `CRUDBase` [utils/crud.py]() and provides specialized methods for listing, creating, updating, patching, and deleting assets, as well as handling asset variants and their generation history.

### Asset Data Model and Schemas

Assets are represented by the `Asset` model [models/asset.py]() and `AssetVariant` model [models/asset_variant.py]().
The `schemas/asset.py` file defines the Pydantic schemas for asset operations:
- `AssetProperties` [schemas/asset.py:48-71]() defines the basic attributes of an asset.
- `AssetFullProperties` [schemas/asset.py:74-80]() extends `AssetProperties` to include larger fields like `metadata`.
- `AssetCreate` [schemas/asset.py:84-94]() and `AssetUpdate` [schemas/asset.py:95-97]() are used for creating and fully updating assets, respectively.
- `AssetPatch` [schemas/asset.py:99-102]() is used for partial updates.
- `AssetBriefOut` [schemas/asset.py:190-191]() and `AssetOut` [schemas/asset.py:200-201]() are used for outputting asset data, with `AssetWithVariantsOut` [schemas/asset.py:202-203]() including associated variants.

Key functionalities of `AssetController` include:
- **Listing Assets**: The `list` method [controllers/asset.py:138-187]() is overridden to support filtering by `chapter_id` and prefetching `variants`. It also handles search fields and applies team-based scoping [api/asset.py:118-120]().
- **Creating Assets**: The `create` method [api/asset.py:77-85]() handles the creation of new assets, ensuring novel access permissions.
- **Updating Assets**: `update` [api/asset.py:88-96]() and `patch` [api/asset.py:99-107]() methods allow full and partial updates to asset properties.
- **Media URL Normalization**: Before saving to the database, asset image URLs are normalized from signed URLs to OSS keys using `_normalize_asset_media` [controllers/asset.py:35-57]() to prevent 403 errors due to expired signatures.
- **Image Derivative Generation**: `_ensure_asset_image_derivatives` [controllers/asset.py:80-90]() ensures that thumbnail and preview derivatives are generated for asset images.

### Asset Variants

Asset variants (`AssetVariant`) represent different forms or appearances of an asset.
- **Creation and Management**: Variants can be created [api/asset.py:300-308]() and updated [api/asset.py:311-319]() via dedicated API endpoints.
- **Chapter Assignment**: Variants can be assigned to specific chapters using `AssetVariantChapterAssignment` [schemas/asset_variant.py:30-34]().
- **Restoration**: Both assets and their variants can be restored if they were soft-deleted [api/asset.py:51-74]().

### Asset Merging

The `AssetController` provides a `merge` method [controllers/asset.py:500-679]() to combine two duplicate assets into one. This is crucial for maintaining data consistency and reducing redundancy.
The `_deep_merge` utility function [controllers/asset.py:108-118]() is used to recursively merge dictionaries, ensuring that non-empty newer values override older ones without losing data.
The merge process involves:
1. Identifying a `source_asset` and a `target_asset`.
2. Transferring `AiTask` records, `AssetVariant` records, and `Scene` associations from the source to the target.
3. Merging properties like `canonical_name`, `description`, `base_traits`, `aliases`, `source_chapters`, `last_updated_chapter`, and `metadata`.
4. Soft-deleting the `source_asset` after a successful merge.
5. The `merge_assets` API endpoint [api/asset.py:145-164]() handles the merging request.

#### Asset Merging Logic
```mermaid
graph TD
    A[Start Merge] --> B{Validate Assets};
    B -- Invalid --> C[Raise HTTPException];
    B -- Valid --> D{Determine Data Source and Image Source};
    D --> E[Merge Basic Properties];
    E --> F[Merge Aliases];
    F --> G[Merge Source Chapters];
    G --> H[Merge Metadata Recursively];
    H --> I[Transfer AI Tasks];
    I --> J[Transfer Asset Variants];
    J --> K[Update Scene Associations];
    K --> L[Soft Delete Source Asset];
    L --> M[Return Merged Asset];
    M --> N[End Merge];
```
Sources:
- `controllers/asset.py:134-187`
- `controllers/asset.py:35-57`
- `controllers/asset.py:80-90`
- `controllers/asset.py:108-118`
- `controllers/asset.py:500-679`
- `schemas/asset.py:48-71`
- `schemas/asset.py:74-80`
- `schemas/asset.py:84-94`
- `schemas/asset.py:95-97`
- `schemas/asset.py:99-102`
- `schemas/asset.py:190-191`
- `schemas/asset.py:200-201`
- `schemas/asset.py:202-203`
- `schemas/asset_variant.py:30-34`
- `api/asset.py:51-74`
- `api/asset.py:77-85`
- `api/asset.py:88-96`
- `api/asset.py:99-107`
- `api/asset.py:118-120`
- `api/asset.py:145-164`
- `api/asset.py:300-308`
- `api/asset.py:311-319`
- `models/asset.py`
- `models/asset_variant.py`
- `utils/crud.py`

## Image Generation History

The platform tracks the history of image generation tasks for each asset.
- **`AssetGenerationRecordOut`**: This schema [schemas/asset.py:141-164]() provides a sanitized summary of an image generation run, including images, status, model used, and timestamps. Sensitive information like API keys is removed [test/test_api/test_asset_api.py:158-160]().
- **Retrieval**: The `get_asset_generation_history` API endpoint [api/asset.py:190-198]() allows fetching the generation history for a specific asset.
- **Restoration**: Users can restore a previous generation result, which updates the asset's main image and metadata [api/asset.py:201-210](). This also marks the restored record as `is_current` [test/test_api/test_asset_api.py:170-177]().

Sources:
- `schemas/asset.py:141-164`
- `api/asset.py:190-198`
- `api/asset.py:201-210`
- `test/test_api/test_asset_api.py:158-160`
- `test/test_api/test_asset_api.py:170-177`

## Reference Image Generation

Reference image generation is a core feature for creating consistent visual assets.

### `AssetReferenceHandler`

The `AssetReferenceHandler` [services/reference/handler.py]() is an AI task handler responsible for executing reference image generation tasks.
- **Task Execution**: The `execute` method [services/reference/handler.py:43-44]() orchestrates the image generation process.
- **Input Processing**: It takes an asset ID, model configuration, and optional reference images as input.
- **Image Download and Persistence**: After generation, it downloads the generated images and persists them to storage, updating the asset's `main_image` [services/reference/handler.py:90-92](). It handles both URL-based and Base64-encoded image responses [services/reference/handler.py:96-114]().
- **Derivative Generation**: It ensures that image derivatives (thumbnails, previews) are created for the persisted images [services/reference/handler.py:136-138]().
- **Error Handling**: The handler ensures that the task fails if no images can be persisted [services/reference/handler.py:35-36](), or if all downloads fail [services/reference/handler.py:61-62]().

### `generate_for_sora_consistency`

This function [services/reference/generator.py:19-45]() is a key component for generating images that maintain visual consistency, especially for video generation.
- **Prompt Construction**: It takes asset properties (type, canonical name, base traits, description) and constructs a prompt suitable for image generation models.
- **Batch Generation**: For models that support only single image generation per request, it can make multiple requests to generate the desired `count` of images [services/reference/generator.py:11-16]().
- **Image-to-Image Input**: It supports image-to-image generation by resolving local reference images into Base64 data URIs and passing them as `extra_body` to the image generation gateway [services/reference/generator.py:50-59](). The `resolve_reference_images` function [services/image_inputs.py:47-55]() handles this conversion.

```mermaid
graph TD
    A[AssetReferenceHandler.execute] --> B{Prepare ImageGenerationInput};
    B --> C[Call generate_for_sora_consistency];
    C --> D{Call image_generation.gateway.generate_images};
    D -- Returns GeneratedImage list --> E{Download and Persist Images};
    E -- At least one image persisted --> F[Update Asset.main_image];
    F --> G[Generate Image Derivatives];
    G --> H[Return Success];
    E -- No images persisted --> I[Raise RuntimeError];
```
Sources:
- `services/reference/handler.py`
- `services/reference/handler.py:35-36`
- `services/reference/handler.py:43-44`
- `services/reference/handler.py:61-62`
- `services/reference/handler.py:90-92`
- `services/reference/handler.py:96-114`
- `services/reference/handler.py:136-138`
- `services/reference/generator.py:11-16`
- `services/reference/generator.py:19-45`
- `services/reference/generator.py:50-62`
- `services/image_inputs.py:47-55`

## Image Generation Gateway and Protocol Adapters

The platform uses a flexible image generation gateway to interact with various AI image generation services.

### `image_generation.gateway`

The `generate_images` function [services/image_generation/gateway.py:118-132]() in `services/image_generation/gateway.py` is the central entry point for all image generation requests.
- **Input**: It takes parameters like `base_url`, `api_key`, `model`, `prompt`, `api_protocol`, `resolution`, `aspect_ratio`, `count`, `output_format`, `quality`, and `extra_body`.
- **Protocol Adaptation**: It uses `image_protocol_adapter` [services/image_generation/gateway.py:134-145]() to select the correct adapter based on the `api_protocol`.
- **HTTP Request**: It makes an asynchronous HTTP POST request to the configured AI service endpoint.
- **Error Handling**: It includes robust error handling for network issues (`httpx.HTTPError`) [services/image_generation/gateway.py:167-174]() and provider-specific errors, extracting sanitized error messages from HTTP 4xx responses [services/image_generation/gateway.py:177-194]() or structured error envelopes within HTTP 200 responses [services/image_generation/gateway.py:78-90]().
- **Response Parsing**: It parses the response to extract generated image URLs or Base64 encoded images [services/image_generation/gateway.py:93-115]().

### Protocol Adapters

The `services/image_generation/adapters.py` file defines various `ImageProtocolAdapter` implementations for different AI image generation services. Each adapter implements a `prepare` method [services/image_generation/adapters.py:31-32]() that transforms a generic `ImageGenerationInput` [services/image_generation/adapters.py:13-23]() into a `PreparedImageRequest` [services/image_generation/adapters.py:26-29]() specific to the target API.

- **`OpenAICompatibleImageAdapter`**: [services/image_generation/adapters.py:55-69]()
    - Maps resolution aliases (e.g., "2K") to specific `size` values (e.g., "1024x1536") supported by OpenAI-compatible APIs [services/image_generation/adapters.py:35-53]().
    - Uses the `/images/generations` endpoint.
- **`OpenRouterCompatibleImageAdapter`**: [services/image_generation/adapters.py:72-91]()
    - Uses the `/images` endpoint.
    - Handles `resolution` and `aspect_ratio` parameters, prioritizing explicit `size` if provided.
- **`VolcengineArkImageAdapter`**: [services/image_generation/adapters.py:94-114]()
    - Adapts requests for Volcengine Ark's Seedream models.
    - Specifically handles the `sequential_image_generation` parameter, including it only for Seedream 3.0 and omitting it for newer versions like Seedream 5.0 to avoid API errors [services/image_generation/adapters.py:97-110]().
    - Uses the `/images/generations` endpoint.

```mermaid
graph TD
    A[ImageGenerationInput] --> B{image_protocol_adapter(protocol)};
    B -- "openai_compatible" --> C[OpenAICompatibleImageAdapter];
    B -- "openrouter_compatible" --> D[OpenRouterCompatibleImageAdapter];
    B -- "volcengine_ark" --> E[VolcengineArkImageAdapter];
    C --> F[PreparedImageRequest];
    D --> F;
    E --> F;
    F --> G[image_generation.gateway.generate_images];
    G --> H[HTTP Request to AI Service];
    H -- Response --> I[Parse GeneratedImage];
    I --> J[Return GeneratedImage List];
```
Sources:
- `services/image_generation/gateway.py:118-132`
- `services/image_generation/gateway.py:134-145`
- `services/image_generation/gateway.py:167-174`
- `services/image_generation/gateway.py:177-194`
- `services/image_generation/gateway.py:78-90`
- `services/image_generation/gateway.py:93-115`
- `services/image_generation/adapters.py`
- `services/image_generation/adapters.py:13-23`
- `services/image_generation/adapters.py:26-29`
- `services/image_generation/adapters.py:31-32`
- `services/image_generation/adapters.py:35-53`
- `services/image_generation/adapters.py:55-69`
- `services/image_generation/adapters.py:72-91`
- `services/image_generation/adapters.py:94-114`
- `services/image_generation/adapters.py:97-110`

---

# Page: Video Generation & Merging

# Video Generation & Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/video.py
- controllers/video.py
- prompts/video.py
- schemas/video.py
- services/model_config_seed.py
- services/reference/handler.py
- services/video/asset_resolver.py
- services/video/base.py
- services/video/capabilities.py
- services/video/content.py
- services/video/factory.py
- services/video/last_frame_backfill.py
- services/video/merge.py
- services/video/minimax.py
- services/video/reconciler.py
- services/video/reference_media.py
- services/video/seedance.py
- test/test_api/test_video_api.py
- test/test_controllers/test_novel_controller.py
- test/test_controllers/test_video_controller.py
- test/test_services/test_asset_resolver.py
- test/test_services/test_last_frame_backfill.py
- test/test_services/test_model_config_seed.py
- test/test_services/test_video_media_resolve.py
- test/test_services/test_video_merge.py
- test/test_services/test_video_prompts.py
- test/test_services/test_video_reconciler.py
- test/test_services/test_video_reference_media.py
- web/src/components/BillingPriceTag.vue

</details>



This page details the lifecycle of video generation and merging within NovelVids, focusing on the `VideoController` and its interactions with various video generation providers. It covers the process from submitting a video generation request to querying its status, handling reference media, ensuring continuity between scenes, and finally merging individual scene videos into a complete chapter video.

## Video Generation Lifecycle

The video generation process is orchestrated by the `VideoController` [controllers/video.py](). It handles requests to generate videos for individual scenes, manages the interaction with external AI video generation providers, and persists the results.

### `generate` Request Flow

When a user requests to generate a video for a scene, the `generate_video` endpoint [api/video.py:39-54]() is called, which in turn invokes `video_controller.generate` [controllers/video.py:200-200]().

```mermaid
graph TD
    A[Client Request] --> B(POST /api/video/generate);
    B --> C{api.video.generate_video};
    C --> D{require_scene_access};
    D --> E(video_controller.generate);
    E --> F{ai_model_config_controller.get_active};
    E --> G{capabilities_for};
    E --> H{resolve_assets};
    E --> I{select_referenced_media};
    E --> J{resolve_voice_references};
    E --> K{inject_last_frame_continuity_prompt};
    E --> L{get_generator};
    L --> M(Provider Adapter.submit);
    M --> N{Video Model API};
    N --> O(External Task ID);
    O --> P(Video Record Creation);
    P --> Q(billing_recorder.record_usage);
    Q --> R(Return VideoOut);
```
**Video Generation Request Flow**
Sources:
- [api/video.py:39-54]()
- [controllers/video.py:200-200]()

Here's a detailed breakdown of the `generate` method's responsibilities:

1.  **Access Control**: Ensures the user has access to the specified scene [api/video.py:47]().
2.  **Model Configuration**: Retrieves the active AI model configuration for video generation [controllers/video.py:202]().
3.  **Capabilities Validation**: Validates the requested video generation parameters (e.g., resolution, aspect ratio, duration) against the selected model's capabilities [controllers/video.py:203-204](). This ensures that the request adheres to the provider's limitations.
4.  **Asset Resolution**: The `asset_resolver` [services/video/asset_resolver.py]() module is used to parse the scene prompt for `@asset` mentions. It identifies relevant assets and their selected variants, collecting associated images and descriptions [controllers/video.py:205]().
    *   `normalize_selected_variant_ids` [services/video/asset_resolver.py:20-34]() converts metadata JSON keys to integer IDs.
    *   `resolve_assets` [services/video/asset_resolver.py:37-115]() extracts asset mentions from the prompt, filters them based on scene bindings, and collects images for each asset and its selected variant.
    *   `_extract_asset_mentions` [services/video/asset_resolver.py:127-174]() handles both braced `@{name}` and unbraced `@name` mentions, including variant selection with `#variant_name`.
5.  **Reference Media Handling**:
    *   User-uploaded reference images and videos (`VideoReferenceMedia`) are validated and processed.
    *   `select_referenced_media` [services/video/reference_media.py:42-58]() filters the provided reference media to include only those explicitly mentioned in the scene prompt, preventing unnecessary data transfer to the video provider.
    *   `verify_local_reference` [controllers/video.py:210]() ensures that any local reference media (e.g., last frame from a previous generation) is correctly handled.
    *   `save_reference_upload` [api/video.py:103]() handles direct uploads of reference media, performing `ffprobe` analysis and validation against model capabilities [services/video/reference_media.py:92-187]().
6.  **Voice References**: `resolve_voice_references` [controllers/video.py:211]() processes any voice references associated with the scene.
7.  **Last-Frame Continuity**: If `return_last_frame` is enabled, the system attempts to retrieve the last generated frame from the previous scene's video. This frame is then injected into the current scene's prompt to maintain visual continuity [controllers/video.py:212-213]().
    *   `inject_last_frame_continuity_prompt` [prompts/video:46-49]() modifies the prompt.
    *   `_download_last_frame` [controllers/video.py:130-160]() persists the last frame from the provider's temporary URL to local storage or OSS.
8.  **Prompt Composition**: The final prompt sent to the video generation provider is composed, incorporating the scene prompt, reference media mentions, and project-specific style suffixes [controllers/video.py:163-176]().
9.  **Provider Selection**: `get_generator` [services/video/factory.py]() dynamically selects the appropriate video generation adapter based on the `video_model_type` specified in the `AiModelConfig`.
10. **Submission to Provider**: The selected provider adapter's `submit` method is called with the prepared prompt and other parameters [controllers/video.py:220](). This sends the request to the external AI video generation service.
11. **Video Record Creation**: A `Video` record is created in the database to track the generation task. It stores the external task ID, status (pending), and relevant metadata [controllers/video.py:224-230]().
12. **Billing**: Records usage for billing purposes [controllers/video.py:231]().
13. **Scene Update**: The `current_video_id` for the scene is updated to point to the newly created video record [controllers/video.py:232]().
14. **Error Handling**: If the provider submission fails, the `Video` record is marked as `failed` with the error details [test/test_controllers/test_video_controller.py:146-167]().

Sources:
- [api/video.py:39-54]()
- [controllers/video.py:130-160]()
- [controllers/video.py:163-176]()
- [controllers/video.py:200-200]()
- [controllers/video.py:202]()
- [controllers/video.py:203-204]()
- [controllers/video.py:205]()
- [controllers/video.py:210]()
- [controllers/video.py:211]()
- [controllers/video.py:212-213]()
- [controllers/video.py:220]()
- [controllers/video.py:224-230]()
- [controllers/video.py:231]()
- [controllers/video.py:232]()
- [prompts/video:46-49]()
- [services/video/asset_resolver.py:20-34]()
- [services/video/asset_resolver.py:37-115]()
- [services/video/asset_resolver.py:127-174]()
- [services/video/factory.py]()
- [services/video/reference_media.py:42-58]()
- [services/video/reference_media.py:92-187]()
- [test/test_controllers/test_video_controller.py:146-167]()

### `query_status` Lifecycle

After a video generation request is submitted, the frontend periodically polls the `/api/video/query/{video_id}` endpoint [api/video.py:106-114]() to check the status.

```mermaid
graph TD
    A[Client Poll] --> B(GET /api/video/query/{video_id});
    B --> C{api.video.query_video};
    C --> D{require_video_access};
    D --> E(video_controller.query_status);
    E --> F(Video.get);
    E --> G{get_generator};
    G --> H(Provider Adapter.query);
    H --> I{Video Model API};
    I --> J(Provider Status/URL/Metadata);
    J --> K(Update Video Record);
    K --> L{_download_video};
    K --> M{_ensure_video_posters};
    K --> N{_download_last_frame};
    K --> O(Return VideoQueryOut);
```
**Video Query Status Flow**
Sources:
- [api/video.py:106-114]()
- [controllers/video.py:239-239]()
- [controllers/video.py:241]()
- [controllers/video.py:242]()
- [controllers/video.py:243]()
- [controllers/video.py:244]()
- [controllers/video.py:245]()
- [controllers/video.py:246]()
- [controllers/video.py:247]()
- [controllers/video.py:248]()
- [controllers/video.py:249]()
- [controllers/video.py:250]()
- [controllers/video.py:251]()
- [controllers/video.py:252]()
- [controllers/video.py:253]()
- [controllers/video.py:254]()
- [controllers/video.py:255]()
- [controllers/video.py:256]()
- [controllers/video.py:257]()
- [controllers/video.py:258]()
- [controllers/video.py:259]()
- [controllers/video.py:260]()
- [controllers/video.py:261]()
- [controllers/video.py:262]()
- [controllers/video.py:263]()
- [controllers/video.py:264]()
- [controllers/video.py:265]()
- [controllers/video.py:266]()
- [controllers/video.py:267]()
- [controllers/video.py:268]()
- [controllers/video.py:269]()
- [controllers/video.py:270]()
- [controllers/video.py:271]()
- [controllers/video.py:272]()
- [controllers/video.py:273]()
- [controllers/video.py:274]()
- [controllers/video.py:275]()
- [controllers/video.py:276]()
- [controllers/video.py:277]()
- [controllers/video.py:278]()
- [controllers/video.py:279]()
- [controllers/video.py:280]()
- [controllers/video.py:281]()
- [controllers/video.py:282]()
- [controllers/video.py:283]()
- [controllers/video.py:284]()
- [controllers/video.py:285]()
- [controllers/video.py:286]()
- [controllers/video.py:287]()
- [controllers/video.py:288]()
- [controllers/video.py:289]()
- [controllers/video.py:290]()
- [controllers/video.py:291]()
- [controllers/video.py:292]()
- [controllers/video.py:293]()
- [controllers/video.py:294]()
- [controllers/video.py:295]()
- [controllers/video.py:296]()
- [controllers/video.py:297]()
- [controllers/video.py:298]()
- [controllers/video.py:299]()
- [controllers/video.py:300]()
- [controllers/video.py:301]()
- [controllers/video.py:302]()
- [controllers/video.py:303]()
- [controllers/video.py:304]()
- [controllers/video.py:305]()
- [controllers/video.py:306]()
- [controllers/video.py:307]()
- [controllers/video.py:308]()
- [controllers/video.py:309]()
- [controllers/video.py:310]()
- [controllers/video.py:311]()
- [controllers/video.py:312]()
- [controllers/video.py:313]()
- [controllers/video.py:314]()
- [controllers/video.py:315]()
- [controllers/video.py:316]()
- [controllers/video.py:317]()
- [controllers/video.py:318]()
- [controllers/video.py:319]()
- [controllers/video.py:320]()
- [controllers/video.py:321]()
- [controllers/video.py:322]()
- [controllers/video.py:323]()
- [controllers/video.py:324]()
- [controllers/video.py:325]()
- [controllers/video.py:326]()
- [controllers/video.py:327]()
- [controllers/video.py:328]()
- [controllers/video.py:329]()
- [controllers/video.py:330]()
- [controllers/video.py:331]()
- [controllers/video.py:332]()
- [controllers/video.py:333]()
- [controllers/video.py:334]()
- [controllers/video.py:335]()
- [controllers/video.py:336]()
- [controllers/video.py:337]()
- [controllers/video.py:338]()
- [controllers/video.py:339]()
- [controllers/video.py:340]()
- [controllers/video.py:341]()
- [controllers/video.py:342]()
- [controllers/video.py:343]()
- [controllers/video.py:344]()
- [controllers/video.py:345]()
- [controllers/video.py:346]()
- [controllers/video.py:347]()
- [controllers/video.py:348]()
- [controllers/video.py:349]()
- [controllers/video.py:350]()
- [controllers/video.py:351]()
- [controllers/video.py:352]()
- [controllers/video.py:353]()
- [controllers/video.py:354]()
- [controllers/video.py:355]()
- [controllers/video.py:356]()
- [controllers/video.py:357]()
- [controllers/video.py:358]()
- [controllers/video.py:359]()
- [controllers/video.py:360]()
- [controllers/video.py:361]()
- [controllers/video.py:362]()
- [controllers/video.py:363]()
- [controllers/video.py:364]()
- [controllers/video.py:365]()
- [controllers/video.py:366]()
- [controllers/video.py:367]()
- [controllers/video.py:368]()
- [controllers/video.py:369]()
- [controllers/video.py:370]()
- [controllers/video.py:371]()
- [controllers/video.py:372]()
- [controllers/video.py:373]()
- [controllers/video.py:374]()
- [controllers/video.py:375]()
- [controllers/video.py:376]()
- [controllers/video.py:377]()
- [controllers/video.py:378]()
- [controllers/video.py:379]()
- [controllers/video.py:380]()
- [controllers/video.py:381]()
- [controllers/video.py:382]()
- [controllers/video.py:383]()
- [controllers/video.py:384]()
- [controllers/video.py:385]()
- [controllers/video.py:386]()
- [controllers/video.py:387]()
- [controllers/video.py:388]()
- [controllers/video.py:389]()
- [controllers/video.py:390]()
- [controllers/video.py:391]()
- [controllers/video.py:392]()
- [controllers/video.py:393]()
- [controllers/video.py:394]()
- [controllers/video.py:395]()
- [controllers/video.py:396]()
- [controllers/video.py:397]()
- [controllers/video.py:398]()
- [controllers/video.py:399]()
- [controllers/video.py:400]()
- [controllers/video.py:401]()
- [controllers/video.py:402]()
- [controllers/video.py:403]()
- [controllers/video.py:404]()
- [controllers/video.py:405]()
- [controllers/video.py:406]()
- [controllers/video.py:407]()
- [controllers/video.py:408]()
- [controllers/video.py:409]()
- [controllers/video.py:410]()
- [controllers/video.py:411]()
- [controllers/video.py:412]()
- [controllers/video.py:413]()
- [controllers/video.py:414]()
- [controllers/video.py:415]()
- [controllers/video.py:416]()
- [controllers/video.py:417]()
- [controllers/video.py:418]()
- [controllers/video.py:419]()
- [controllers/video.py:420]()
- [controllers/video.py:421]()
- [controllers/video.py:422]()
- [controllers/video.py:423]()
- [controllers/video.py:424]()
- [controllers/video.py:425]()
- [controllers/video.py:426]()
- [controllers/video.py:427]()
- [controllers/video.py:428]()
- [controllers/video.py:429]()
- [controllers/video.py:430]()
- [controllers/video.py:431]()
- [controllers/video.py:432]()
- [controllers/video.py:433]()
- [controllers/video.py:434]()
- [controllers/video.py:435]()
- [controllers/video.py:436]()
- [controllers/video.py:437]()
- [controllers/video.py:438]()
- [controllers/video.py:439]()
- [controllers/video.py:440]()
- [controllers/video.py:441]()
- [controllers/video.py:442]()
- [controllers/video.py:443]()
- [controllers/video.py:444]()
- [controllers/video.py:445]()
- [controllers/video.py:446]()
- [controllers/video.py:447]()
- [controllers/video.py:448]()
- [controllers/video.py:449]()
- [controllers/video.py:450]()
- [controllers/video.py:451]()
- [controllers/video.py:452]()
- [controllers/video.py:453]()
- [controllers/video.py:454]()
- [controllers/video.py:455]()
- [controllers/video.py:456]()
- [controllers/video.py:457]()
- [controllers/video.py:458]()
- [controllers/video.py:459]()
- [controllers/video.py:460]()
- [controllers/video.py:461]()
- [controllers/video.py:462]()
- [controllers/video.py:463]()
- [controllers/video.py:464]()
- [controllers/video.py:465]()
- [controllers/video.py:466]()
- [controllers/video.py:467]()
- [controllers/video.py:468]()
- [controllers/video.py:469]()
- [controllers/video.py:470]()
- [controllers/video.py:471]()
- [controllers/video.py:472]()
- [controllers/video.py:473]()
- [controllers/video.py:474]()
- [controllers/video.py:475]()
- [controllers/video.py:476]()
- [controllers/video.py:477]()
- [controllers/video.py:478]()
- [controllers/video.py:479]()
- [controllers/video.py:480]()
- [controllers/video.py:481]()
- [controllers/video.py:482]()
- [controllers/video.py:483]()
- [controllers/video.py:484]()
- [controllers/video.py:485]()
- [controllers/video.py:486]()
- [controllers/video.py:487]()
- [controllers/video.py:488]()
- [controllers/video.py:489]()
- [controllers/video.py:490]()
- [controllers/video.py:491]()
- [controllers/video.py:492]()
- [controllers/video.py:493]()
- [controllers/video.py:494]()
- [controllers/video.py:495]()
- [controllers/video.py:496]()
- [controllers/video.py:497]()
- [controllers/video.py:498]()
- [controllers/video.py:499]()
- [controllers/video.py:500]()
- [controllers/video.py:501]()
- [controllers/video.py:502]()
- [controllers/video.py:503]()
- [controllers/video.py:504]()
- [controllers/video.py:505]()
- [controllers/video.py:506]()
- [controllers/video.py:507]()
- [controllers/video.py:508]()
- [controllers/video.py:509]()
- [controllers/video.py:510]()
- [controllers/video.py:511]()
- [controllers/video.py:512]()
- [controllers/video.py:513]()
- [controllers/video.py:514]()
- [controllers/video.py:515]()
- [controllers/video.py:516]()
- [controllers/video.py:517]()
- [controllers/video.py:518]()
- [controllers/video.py:519]()
- [controllers/video.py:520]()
- [controllers/video.py:521]()
- [controllers/video.py:522]()
- [controllers/video.py:523]()
- [controllers/video.py:524]()
- [controllers/video.py:525]()
- [controllers/video.py:526]()
- [controllers/video.py:527]()
- [controllers/video.py:528]()
- [controllers/video.py:529]()
- [controllers/video.py:530]()
- [controllers/video.py:531]()
- [controllers/video.py:532]()
- [controllers/video.py:533]()
- [controllers/video.py:534]()
- [controllers/video.py:535]()
- [controllers/video.py:536]()
- [controllers/video.py:537]()
- [controllers/video.py:538]()
- [controllers/video.py:539]()
- [controllers/video.py:540]()
- [controllers/video.py:541]()
- [controllers/video.py:542]()
- [controllers/video.py:543]()
- [controllers/video.py:544]()
- [controllers/video.py:545]()
- [controllers/video.py:546]()
- [controllers/video.py:547]()
- [controllers/video.py:548]()
- [controllers/video.py:549]()
- [controllers/video.py:550]()
- [controllers/video.py:551]()
- [controllers/video.py:552]()
- [controllers/video.py:553]()
- [controllers/video.py:554]()
- [controllers/video.py:555]()
- [controllers/video.py:556]()
- [controllers/video.py:557]()
- [controllers/video.py:558]()
- [controllers/video.py:559]()
- [controllers/video.py:560]()
- [controllers/video.py:561]()
- [controllers/video.py:562]()
- [controllers/video.py:563]()
- [controllers/video.py:564]()
- [controllers/video.py:565]()
- [controllers/video.py:566]()
- [controllers/video.py:567]()
- [controllers/video.py:568]()
- [controllers/video.py:569]()
- [controllers/video.py:570]()
- [controllers/video.py:571]()
- [controllers/video.py:572]()
- [controllers/video.py:573]()
- [controllers/video.py:574]()
- [controllers/video.py:575]()
- [controllers/video.py:576]()
- [controllers/video.py:577]()
- [controllers/video.py:578]()
- [controllers/video.py:579]()
- [controllers/video.py:580]()
- [controllers/video.py:581]()
- [controllers/video.py:582]()
- [controllers/video.py:583]()
- [controllers/video.py:584]()
- [controllers/video.py:585]()
- [controllers/video.py:586]()
- [controllers/video.py:587]()
- [controllers/video.py:588]()
- [controllers/video.py:589]()
- [controllers/video.py:590]()
- [controllers/video.py:591]()
- [controllers/video.py:592]()
- [controllers/video.py:593]()
- [controllers/video.py:594]()
- [controllers/video.py:595]()
- [controllers/video.py:596]()
- [controllers/video.py:597]()
- [controllers/video.py:598]()
- [controllers/video.py:599]()
- [controllers/video.py:600]()
- [controllers/video.py:601]()
- [controllers/video.py:602]()
- [controllers/video.py:603]()
- [controllers/video.py:604]()
- [controllers/video.py:605]()
- [controllers/video.py:606]()
- [controllers/video.py:607]()
- [controllers/video.py:608]()
- [controllers/video.py:609]()
- [controllers/video.py:610]()
- [controllers/video.py:611]()
- [controllers/video.py:612]()
- [controllers/video.py:613]()
- [controllers/video.py:614]()
- [controllers/video.py:615]()
- [controllers/video.py:616]()
- [controllers/video.py:617]()
- [controllers/video.py:618]()
- [controllers/video.py:619]()
- [controllers/video.py:620]()
- [controllers/video.py:621]()
- [controllers/video.py:622]()
- [controllers/video.py:623]()
- [controllers/video.py:624]()
- [controllers/video.py:625]()
- [controllers/video.py:626]()
- [controllers/video.py:627]()
- [controllers/video.py:628]()
- [controllers/video.py:629]()
- [controllers/video.py:630]()
- [controllers/video.py:631]()
- [controllers/video.py:632]()
- [controllers/video.py:633]()
- [controllers/video.py:634]()
- [controllers/video.py:635]()
- [controllers/video.py:636]()
- [controllers/video.py:637]()
- [controllers/video.py:638]()
- [controllers/video.py:639]()
- [controllers/video.py:640]()
- [controllers/video.py:641]()
- [controllers/video.py:642]()
- [controllers/video.py:643]()
- [controllers/video.py:644]()
- [controllers/video.py:645]()
- [controllers/video.py:646]()
- [controllers/video.py:647]()
- [controllers/video.py:648]()
- [controllers/video.py:649]()
- [controllers/video.py:650]()
- [controllers/video.py:651]()
- [controllers/video.py:652]()
- [controllers/video.py:653]()
- [controllers/video.py:654]()
- [controllers/video.py:655]()
- [controllers/video.py:656]()
- [controllers/video.py:657]()
- [controllers/video.py:658]()
- [controllers/video.py:659]()
- [controllers/video.py:660]()
- [controllers/video.py:661]()
- [controllers/video.py:662]()
- [controllers/video.py:663]()
- [controllers/video.py:664]()
- [controllers/video.py:665]()
- [controllers/video.py:666]()
- [controllers/video.py:667]()
- [controllers/video.py:668]()
- [controllers/video.py:669]()
- [controllers/video.py:670]()
- [controllers/video.py:671]()
- [controllers/video.py:672]()
- [controllers/video.py:673]()
- [controllers/video.py:674]()
- [controllers/video.py:675]()
- [controllers/video.py:676]()
- [controllers/video.py:677]()
- [controllers/video.py:678]()
- [controllers/video.py:679]()
- [controllers/video.py:680]()
- [controllers/video.py:681]()
- [controllers/video.py:682]()
- [controllers/video.py:683]()
- [controllers/video.py:684]()
- [controllers/video.py:685]()
- [controllers/video.py:686]()
- [controllers/video.py:687]()
- [controllers/video.py:688]()
- [controllers/video.py:689]()
- [controllers/video.py:690]()
- [controllers/video.py:691]()
- [controllers/video.py:692]()
- [controllers/video.py:693]()
- [controllers/video.py:694]()
- [controllers/video.py:695]()
- [controllers/video.py:696]()
- [controllers/video.py:697]()
- [controllers/video.py:698]()
- [controllers/video.py:699]()
- [controllers/video.py:700]()
- [controllers/video.py:701]()
- [controllers/video.py:702]()
- [controllers/video.py:703]()
- [controllers/video.py:704]()
- [controllers/video.py:705]()
- [controllers/video.py:706]()
- [controllers/video.py:707]()
- [controllers/video.py:708]()
- [controllers/video.py:709]()
- [controllers/video.py:710]()
- [controllers/video.py:711]()
- [controllers/video.py:712]()
- [controllers/video.py:713]()
- [controllers/video.py:714]()
- [controllers/video.py:715]()
- [controllers/video.py:716]()
- [controllers/video.py:717]()
- [controllers/video.py:718]()
- [controllers/video.py:719]()
- [controllers/video.py:720]()
- [controllers/video.py:721]()
- [controllers/video.py:722]()
- [controllers/video.py:723]()
- [controllers/video.py:724]()
- [controllers/video.py:725]()
- [controllers/video.py:726]()
- [controllers/video.py:727]()
- [controllers/video.py:728]()
- [controllers/video.py:729]()
- [controllers/video.py:730]()
- [controllers/video.py:731]()
- [controllers/video.py:732]()
- [controllers/video.py:733]()
- [controllers/video.py:734]()
- [controllers/video.py:735]()
- [controllers/video.py:736]()
- [controllers/video.py:737]()
- [controllers/video.py:738]()
- [controllers/video.py:739]()
- [controllers/video.py:740]()
- [controllers/video.py:741]()
- [controllers/video.py:742]()
- [controllers/video.py:743]()
- [controllers/video.py:744]()
- [controllers/video.py:745]()
- [controllers/video.py:746]()
- [controllers/video.py:747]()
- [controllers/video.py:748]()
- [controllers/video.py:749]()
- [controllers/video.py:750]()
- [controllers/video.py:751]()
- [controllers/video.py:752]()
- [controllers/video.py:753]()
- [controllers/video.py:754]()
- [controllers/video.py:755]()
- [controllers/video.py:756]()
- [controllers/video.py:757]()
- [controllers/video.py:758]()
- [controllers/video.py:759]()
- [controllers/video.py:760]()
- [controllers/video.py:761]()
- [controllers/video.py:762]()
- [controllers/video.py:763]()
- [controllers/video.py:764]()
- [controllers/video.py:765]()
- [controllers/video.py:766]()
- [controllers/video.py:767]()
- [controllers/video.py:768]()
- [controllers/video.py:769]()
- [controllers/video.py:770]()
- [controllers/video.py:771]()
- [controllers/video.py:772]()
- [controllers/video.py:773]()
- [controllers/video.py:774]()
- [controllers/video.py:775]()
- [controllers/video.py:776]()
- [controllers/video.py:777]()
- [controllers/video.py:778]()
- [controllers/video.py:779]()
- [controllers/video.py:780]()
- [controllers/video.py:781]()
- [controllers/video.py:782]()
- [controllers/video.py:783]()
- [controllers/video.py:784]()
- [controllers/video.py:785]()
- [controllers/video.py:786]()
- [controllers/video.py:787]()
- [controllers/video.py:788]()
- [controllers/video.py:789]()
- [controllers/video.py:790]()
- [controllers/video.py:791]()
- [controllers/video.py:792]()
- [controllers/video.py:793]()
- [controllers/video.py:794]()
- [controllers/video.py:795]()
- [controllers/video.py:796]()
- [controllers/video.py:797]()
- [controllers/video.py:798]()
- [controllers/video.py:799]()
- [controllers/video.py:800]()
- [controllers/video.py:801]()
- [controllers/video.py:802]()
- [controllers/video.py:803]()
- [controllers/video.py:804]()
- [controllers/video.py:805]()
- [controllers/video.py:806]()
- [controllers/video.py:807]()
- [controllers/video.py:808]()
- [controllers/video.py:809]()
- [controllers/video.py:810]()
- [controllers/video.py:811]()
- [controllers/video.py:812]()
- [controllers/video.py:813]()
- [controllers/video.py:814]()
- [controllers/video.py:815]()
- [controllers/video.py:816]()
- [controllers/video.py:817]()
- [controllers/video.py:818]()
- [controllers/video.py:819]()
- [controllers/video.py:820]()
- [controllers/video.py:821]()
- [controllers/video.py:822]()
- [controllers/video.py:823]()
- [controllers/video.py:824]()
- [controllers/video.py:825]()
- [controllers/video.py:826]()
- [controllers/video.py:827]()
- [controllers/video.py:828]()
- [controllers/video.py:829]()
- [controllers/video.py:830]()
- [controllers/video.py:831]()
- [controllers/video.py:832]()
- [controllers/video.py:833]()
- [controllers/video.py:834]()
- [controllers/video.py:835]()
- [controllers/video.py:836]()
- [controllers/video.py:837]()
- [controllers/video.py:838]()
- [controllers/video.py:839]()
- [controllers/video.py:840]()
- [controllers/video.py:841]()
- [controllers/video.py:842]()
- [controllers/video.py:843]()
- [controllers/video.py:844]()
- [controllers/video.py:845]()
- [controllers/video.py:846]()
- [controllers/video.py:847]()
- [controllers/video.py:848]()
- [controllers/video.py:849]()
- [controllers/video.py:850]()
- [controllers/video.py:851]()
- [controllers/video.py:852]()
- [controllers/video.py:853]()
- [controllers/video.py:854]()
- [controllers/video.py:855]()
- [controllers/video.py:856]()
- [controllers/video.py:857]()
- [controllers/video.py:858]()
- [controllers/video.py:859]()
- [controllers/video.py:860]()
- [controllers/video.py:861]()
- [controllers/video.py:862]()
- [controllers/video.py:863]()
- [controllers/video.py:864]()
- [controllers/video.py:865]()
- [controllers/video.py:866]()
- [controllers/video.py:867]()
- [controllers/video.py:868]()
- [controllers/video.py:869]()
- [controllers/video.py:870]()
- [controllers/video.py:871]()
- [controllers/video.py:872]()
- [controllers/video.py:873]()
- [controllers/video.py:874]()
- [controllers/video.py:875]()
- [controllers/video.py:876]()
- [controllers/video.py:877]()
- [controllers/video.py:878]()
- [controllers/video.py:879]()
- [controllers/video.py:880]()
- [controllers/video.py:881]()
- [controllers/video.py:882]()
- [controllers/video.py:883]()
- [controllers/video.py:884]()
- [controllers/video.py:885]()
- [controllers/video.py:886]()
- [controllers/video.py:887]()
- [controllers/video.py:888]()
- [controllers/video.py:889]()
- [controllers/video.py:890]()
- [controllers/video.py:891]()
- [controllers/video.py:892]()
- [controllers/video.py:893]()
- [controllers/video.py:894]()
- [controllers/video.py:895]()
- [controllers/video.py:896]()
- [controllers/video.py:897]()
- [controllers/video.py:898]()
- [controllers/video.py:899]()
- [controllers/video.py:900]()
- [controllers/video.py:901]()
- [controllers/video.py:902]()
- [controllers/video.py:903]()
- [controllers/video.py:904]()
- [controllers/video.py:905]()
- [controllers/video.py:906]()
- [controllers/video.py:907]()
- [controllers/video.py:908]()
- [controllers/video.py:909]()
- [controllers/video.py:910]()
- [controllers/video.py:911]()
- [controllers/video.py:912]()
- [controllers/video.py:913]()
- [controllers/video.py:914]()
- [controllers/video.py:915]()
- [controllers/video.py:916]()
- [controllers/video.py:917]()
- [controllers/video.py:918]()
- [controllers/video.py:919]()
- [controllers/video.py:920]()
- [controllers/video.py:921]()
- [controllers/video.py:922]()
- [controllers/video.py:923]()
- [controllers/video.py:924]()
- [controllers/video.py:925]()
- [controllers/video.py:926]()
- [controllers/video.py:927]()
- [controllers/video.py:928]()
- [controllers/video.py:929]()
- [controllers/video.py:930]()
- [controllers/video.py:931]()
- [controllers/video.py:932]()
- [controllers/video.py:933]()
- [controllers/video.py:934]()
- [controllers/video.py:935]()
- [controllers/video.py:936]()
- [controllers/video.py:937]()
- [controllers/video.py:938]()
- [controllers/video.py:939]()
- [controllers/video.py:940]()
- [controllers/video.py:941]()
- [controllers/video.py:942]()
- [controllers/video.py:943]()
- [controllers/video.py:944]()
- [controllers/video.py:945]()
- [controllers/video.py:946]()
- [controllers/video.py:947]()
- [controllers/video.py:948]()
- [controllers/video.py:949]()
- [controllers/video.py:950]()
- [controllers/video.py:951]()
- [controllers/video.py:952]()
- [controllers/video.py:953]()
- [controllers/video.py:954]()
- [controllers/video.py:955]()
- [controllers/video.py:956]()
- [controllers/video.py:957]()
- [controllers/video.py:958]()
- [controllers/video.py:959]()
- [controllers/video.py:960]()
- [controllers/video.py:961]()
- [controllers/video.py:962]()
- [controllers/video.py:963]()
- [controllers/video.py:964]()
- [controllers/video.py:965]()
- [controllers/video.py:966]()
- [controllers/video.py:967]()
- [controllers/video.py:968]()
- [controllers/video.py:969]()
- [controllers/video.py:970]()
- [controllers/video.py:971]()
- [controllers/video.py:972]()
- [controllers/video.py:973]()
- [controllers/video.py:974]()
- [controllers/video.py:975]()
- [controllers/video.py:976]()
- [controllers/video.py:976]()

The `query_status` method [controllers/video.py:239-239]() performs the following:

1.  **Retrieve Video Record**: Fetches the `Video` record from the database using the provided `video_id` [controllers/video.py:241]().
2.  **Provider Query**: If the video is still in a pending or processing state, it calls the `query` method of the corresponding video generation adapter [controllers/video.py:242]().
3.  **Update Status**: Updates the `Video` record with the latest status, progress, and URL received from the provider [controllers/video.py:243-244]().
4.  **Media Download and Poster Generation**: If the video generation is complete and a URL is provided by the external service:
    *   `_download_video` [controllers/video.py:89-127]() downloads the generated video to local storage or uploads it to OSS, returning a local media URL or OSS key. It also triggers poster extraction.
    *   `_ensure_video_posters` [controllers/video.py:61-86]() attempts to generate thumbnail and preview posters for the video.
    *   If `return_last_frame` was requested, `_download_last_frame` [controllers/video.py:130-160]() downloads and persists the last frame image.
5.  **Metadata Resolution**: The `VideoOut` and `VideoQueryOut` schemas [schemas/video.py:99-115], [schemas/video.py:118-132]() include a `_resolve_media` validator that converts internal OSS keys or local paths within the `url` and `metadata` fields into publicly accessible URLs [schemas/video.py:92-96], [schemas/video.py:111-115], [schemas/video.py:128-131](). This ensures that the frontend receives correct URLs for display.
6.  **Return Status**: Returns a `VideoQueryOut` schema containing the video's current status, progress, and URL [controllers/video.py:245]().

Sources:
- [api/video.py:106-114]()
- [controllers/video.py:61-86]()
- [controllers/video.py:89-127]()
- [controllers/video.py:130-160]()
- [controllers/video.py:239-239]()
- [controllers/video.py:241]()
- [controllers/video.py:242]()
- [controllers/video.py:243-244]()
- [controllers/video.py:245]()
- [schemas/video.py:111-115]()
- [schemas/video.py:118-132]()
- [schemas/video.py:128-131]()
- [schemas/video.py:92-96]()
- [schemas/video.py:99-115]()

### Video Generation Provider Adapters

The system supports multiple AI video generation providers through a common `BaseVideoGenerator` interface [services/video/base.py:16-45](). Each provider has its own adapter responsible for translating NovelVids' internal representation into the provider's API requests and parsing their responses.

The `services/video/factory.py` module is responsible for instantiating the correct adapter based on the `video_model_type` configured for an `AiModelConfig`.

Currently supported providers include:

*   **Seedance**: Implemented in `services/video/seedance.py`.
    *   `SeedanceGenerator.submit` [services/video/seedance.py:59-174]() constructs the payload for the Seedance API, including prompt, subjects, duration, aspect ratio, and reference media. It handles network requests and error parsing.
    *   `SeedanceGenerator._process_prompt` [services/video/seedance.py:42-54]() processes asset mentions in the prompt.
*   **Minimax**: Implemented in `services/video/minimax.py`.
*   **Sora**: (Implied, but not explicitly shown in provided files).
*   **Vidu**: (Implied, but not explicitly shown in provided files).
*   **Veo**: (Implied, but not explicitly shown in provided files).

Each adapter handles:
*   **Prompt Engineering**: Adapting the scene prompt and asset information to the provider's specific input format.
*   **Reference Media**: Uploading or referencing images/videos as required by the provider.
*   **Parameter Mapping**: Translating NovelVids' generic parameters (e.g., `resolution`, `aspect_ratio`, `duration`) to provider-specific values.
*   **Error Handling**: Catching and re-raising provider-specific errors as `VideoProviderError` [services/video/base.py:12-13]() for consistent error reporting.

Sources:
- [services/video/base.py:12-13]()
- [services/video/base.py:16-45]()
- [services/video/factory.py]()
- [services/video/seedance.py]()
- [services/video/seedance.py:42-54]()
- [services/video/seedance.py:59-174]()

### Capabilities Validation

The `services/video/capabilities.py` module defines `VideoModelCapabilities` which describe the features and limitations of each video generation model (e.g., supported resolutions, aspect ratios, maximum duration, reference media types and sizes).

*   `capabilities_for(video_model_type)` [services/video/capabilities.py]() retrieves the capabilities for a given model type.
*   During video generation, these capabilities are used to validate the `VideoGenerateRequest` [controllers/video.py:203-204](), ensuring that the requested parameters are supported by the selected model. For example, `test_wan3_输入参考视频与输出视频总时长不能超过30秒` [test/test_controllers/test_video_controller.py:117-144]() demonstrates a validation for total video duration.
*   Reference media uploads also undergo validation against these capabilities, checking file types, dimensions, and sizes [services/video/reference_media.py:141-187]().

Sources:
- [controllers/video.py:203-204]()
- [services/video/capabilities.py]()
- [services/video/reference_media.py:141-187]()
- [test/test_controllers/test_video_controller.py:117-144]()

### Reference Media

Reference media (images and videos) can be provided by the user to guide video generation.

*   **Upload**: Users can upload reference media via `/api/video/reference/upload` [api/video.py:93-104]() or directly to OSS via `/api/video/reference/oss-finalize` [api/video.py:57-90]().
*   **Validation**: `save_reference_upload` [api/video.py:103]() uses `ffprobe` to extract metadata (dimensions, duration, etc.) and validates it against the selected model's capabilities [services/video/reference_media.py:92-187]().
*   **Mention Syntax**: Reference media is linked to the prompt using a specific mention syntax, e.g., `@{参考图片:encoded_url}` [services/video/reference_media.py:29-35]().
*   **Prompt Injection**: `render_reference_mentions` [services/video/reference_media.py:60-75]() replaces these internal mentions with a human-readable placeholder for the AI model, preventing exposure of internal URLs.
*   **Persistence**: Reference media URLs are stored in the `Video` record's `metadata` and resolved to public URLs by the `VideoOut` and `VideoQueryOut` schemas [schemas/video.py:29-35]().

Sources:
- [api/video.py:103]()
- [api/video.py:57-90]()
- [api/video.py:93-104]()
- [schemas/video.py:29-35]()
- [services/video/reference_media.py:29-35]()
- [services/video/reference_media.py:60-75]()
- [services/video/reference_media.py:92-187]()

### Last-Frame Continuity

To ensure smooth transitions between scenes, the system can capture the last frame of a generated video and use it as a reference for the next scene.

*   When `return_last_frame` is `True` in `VideoGenerateRequest` [schemas/video.py:76](), the video provider is instructed to return the last frame.
*   `_download_last_frame` [controllers/video.py:130-160]() downloads and stores this image.
*   `last_frame_service.get_last_frame_reference` [controllers/video.py:212]() retrieves the stored last frame.
*   `inject_last_frame_continuity_prompt` [prompts/video:46-49]() adds a special instruction to the next scene's prompt, referencing this image to guide the AI model in maintaining visual consistency.
*   `render_last_frame_continuity_instruction` [prompts/video:48-49]() generates the actual prompt text.

Sources:
- [controllers/video.py:130-160]()
- [controllers/video.py:212]()
- [prompts/video:46-49]()
- [prompts/video:48-49]()
- [schemas/video.py:76]()

## Chapter Video Merging

Once all scenes within a chapter have their videos generated, they can be merged into a single, continuous chapter video. This is handled by the `video_merger` service [services/video/merge.py:49-51]().

```mermaid
graph TD
    A[Client Request] --> B(POST /api/video/merge);
    B --> C{api.video.merge_chapter_videos};
    C --> D{require_chapter_access};
    D --> E(video_controller.merge_chapter_videos);
    E --> F(Chapter.get);
    E --> G(Scene.filter);
    E --> H(Video.filter);
    H --> I{Validate Video Status};
    I --> J(video_merger.merge_videos_from_storage);
    J --> K{Download Videos (if OSS)};
    J --> L(FFmpeg Concatenation);
    L --> M{Upload Merged Video (if OSS)};
    M --> N(Update Chapter Record);
    N --> O(Return VideoMergeOut);
```
**Chapter Video Merging Flow**
Sources:
- [api/video.py:174-183]()
- [controllers/video.py:910-910]()
- [controllers/video.py:911]()
- [controllers/video.py:912]()
- [controllers/video.py:913]()
- [controllers/video.py:914]()
- [controllers/video.py:915]()
- [controllers/video.py:916]()
- [controllers/video.py:917]()
- [controllers/video.py:918]()
- [controllers/video.py:919]()
- [controllers/video.py:920]()
- [controllers/video.py:921]()
- [controllers/video.py:922]()
- [controllers/video.py:923]()
- [controllers/video.py:924]()
- [controllers/video.py:925]()
- [controllers/video.py:926]()
- [controllers/video.py:927]()
- [controllers/video.py:928]()
- [controllers/video.py:929]()
- [controllers/video.py:930]()
- [controllers/video.py:931]()
- [controllers/video.py:932]()
- [controllers/video.py:933]()
- [controllers/video.py:934]()
- [controllers/video.py:935]()
- [controllers/video.py:936]()
- [controllers/video.py:937]()
- [controllers/video.py:938]()
- [controllers/video.py:939]()
- [controllers/video.py:940]()
- [controllers/video.py:941]()
- [controllers/video.py:942]()
- [controllers/video.py:943]()
- [controllers/video.py:944]()
- [controllers/video.py:945]()
- [controllers/video.py:946]()
- [controllers/video.py:947]()
- [controllers/video.py:948]()
- [controllers/video.py:949]()
- [controllers/video.py:950]()
- [controllers/video.py:951]()
- [controllers/video.py:952]()
- [controllers/video.py:953]()
- [controllers/video.py:954]()
- [controllers/video.py:955]()
- [controllers/video.py:956]()
- [controllers/video.py:957]()
- [controllers/video.py:958]()
- [controllers/video.py:959]()
- [controllers/video.py:960]()
- [controllers/video.py:961]()
- [controllers/video.py:962]()
- [controllers/video.py:963]()
- [controllers/video.py:964]()
- [controllers/video.py:965]()
- [controllers/video.py:966]()
- [controllers/video.py:967]()
- [controllers/video.py:968]()
- [controllers/video.py:969]()
- [controllers/video.py:970]()
- [controllers/video.py:971]()
- [controllers/video.py:972]()
- [controllers/video.py:973]()
- [controllers/video.py:974]()
- [controllers/video.py:975]()
- [controllers/video.py:976]()
- [controllers/video.py:976]()
- [services/video/merge.py:49-51]()

The `merge_chapter_videos` method [controllers/video.py:910-910]() in `VideoController` handles the merging process:

1.  **Retrieve Chapter Scenes**: Fetches all scenes belonging to the specified chapter, ordered by sequence [controllers/video.py:911]().
2.  **Identify Current Videos**: For each scene, it identifies the currently selected video version (if any) [controllers/video.py:912]().
3.  **Status Validation**: If `strict` mode is enabled, it verifies that all selected videos are in a `completed` state [controllers/video.py:913]().
4.  **Video Download (if OSS enabled)**: If OSS is enabled, `video_merger.merge_videos_from_storage` [services/video/merge.py:124-181]() downloads all individual scene videos from OSS to a temporary local directory [services/video/merge.py:155-162]().
5.  **FFmpeg Concatenation**: The `_merge_video_paths` method [services/video/merge.py:183-288]() uses `FFmpeg`'s concat filter to combine the individual video files into a single output file. It handles cases where videos might lack audio tracks by generating silent audio to ensure consistent output [services/video/merge.py:209-229]().
6.  **Upload Merged Video (if OSS enabled)**: If OSS is enabled, the merged video is uploaded back to OSS [services/video/merge.py:171-178]().
7.  **Update Chapter**: The `Chapter` record is updated with the URL of the merged video and its metadata (e.g., total duration, poster URLs) [controllers/video.py:914]().
8.  **Poster Generation**: `_ensure_video_posters` [controllers/video.py:61-86]() is called to generate posters for the merged chapter video.

Sources:
- [controllers/video.py:61-86]()
- [controllers/video.py:910-910]()
- [controllers/video.py:911]()
- [controllers/video.py:912]()
- [controllers/video.py:913]()
- [controllers/video.py:914]()
- [services/video/merge.py:124-181]()
- [services/video/merge.py:155-162]()
- [services/video/merge.py:171-178]()
- [services/video/merge.py:183-288]()
- [services/video/merge.py:209-229]()

### Video Reconciler

The `VideoTaskReconciler` [services/video/reconciler.py]() is a background service responsible for periodically checking the status of `pending` or `processing` video generation tasks.

*   It queries the external video providers for updates on tasks that haven't been updated recently.
*   This ensures that video statuses are eventually consistent even if frontend polling stops or fails.
*   It updates the `Video` records in the database based on the latest information from the providers.

Sources:
- [services/video/reconciler.py]()

---

# Page: Remake Pipeline (Video → Short Drama)

# Remake Pipeline (Video → Short Drama)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/remake.py
- prompts/remake.py
- services/project_config.py
- services/remake/history.py
- services/remake/projects.py
- test/test_api/test_remake_api.py
- test/test_services/test_remake_history.py
- test/test_services/test_remake_project_creation.py
- test/test_services/test_remake_prompt_render.py
- web/src/pages/RemakeWorkshopPage.spec.ts
- web/src/pages/RemakeWorkshopPage.vue

</details>



The Remake Pipeline transforms existing video content into short drama episodes. This process involves several steps: uploading the source video, detecting scenes, preparing media for AI processing, dispatching tasks through a pipeline, generating episodes, materializing the results, providing progress updates via Server-Sent Events (SSE), and maintaining a history of remade projects. The frontend component, `RemakeWorkshopPage.vue` [web/src/pages/RemakeWorkshopPage.vue:1-538](), interacts with the `/api/remake` endpoints to manage this workflow.

## Remake Workshop Frontend (`RemakeWorkshopPage.vue`)

The `RemakeWorkshopPage.vue` [web/src/pages/RemakeWorkshopPage.vue:1-538]() component provides the user interface for initiating and monitoring the remake process. It allows users to upload single videos or folders of videos, or select from historical projects.

### State Management

The page manages various reactive states using Vue's `ref` and `computed` properties [web/src/pages/RemakeWorkshopPage.vue:4-57]():
- `capabilities`: Stores the remake capabilities fetched from the backend, including supported media extensions, max file size, aspect ratios, resolutions, and styles [web/src/pages/RemakeWorkshopPage.vue:31]().
- `projectName`: The name of the new remake project [web/src/pages/RemakeWorkshopPage.vue:34]().
- `aspectRatio`, `resolution`, `styleKey`, `customStylePrompt`: Configuration options for the remake project [web/src/pages/RemakeWorkshopPage.vue:35-38]().
- `selectedFile`, `stagedUpload`: For single video uploads, stores the selected file and the backend's staged upload information [web/src/pages/RemakeWorkshopPage.vue:39-40]().
- `uploadState`: Tracks the status of the upload (`empty`, `uploading`, `ready`, `failed`) [web/src/pages/RemakeWorkshopPage.vue:41]().
- `sourceMode`: Determines whether the source is a `single_upload`, `folder_upload`, or `history` [web/src/pages/RemakeWorkshopPage.vue:46]().
- `historyProjects`, `historyEpisodes`: Lists of historical projects and their episodes available for remake [web/src/pages/RemakeWorkshopPage.vue:47-48]().
- `folderEntries`: For folder uploads, manages the state of individual video entries within the folder [web/src/pages/RemakeWorkshopPage.vue:53]().
- `canSubmit`: A computed property that determines if the remake project can be submitted based on the current state and selected options [web/src/pages/RemakeWorkshopPage.vue:82-91]().

### Core Functionality

1.  **Load Capabilities**: On component mount, `loadCapabilities()` [web/src/pages/RemakeWorkshopPage.vue:136-148]() is called to fetch the supported remake capabilities from the backend via `api.remakeCapabilities()` [web/src/pages/RemakeWorkshopPage.vue:140](). This populates dropdowns for aspect ratio, resolution, and visual styles.
2.  **File Upload (Single)**:
    *   `validateFile()` [web/src/pages/RemakeWorkshopPage.vue:150-158]() checks the selected file against backend-defined constraints (extensions, max size).
    *   `uploadFile()` [web/src/pages/RemakeWorkshopPage.vue:176-184]() handles the actual upload. It first releases any previously staged upload via `releaseCurrentUpload()` [web/src/pages/RemakeWorkshopPage.vue:160-164]() and then calls `api.uploadRemakeVideo()` to stage the new file.
3.  **Folder Upload**: The `prepareFolderBatch()` [web/src/pages/RemakeWorkshopPage.vue:24]() function (from `features/remake/folderEpisodes`) is used to process multiple video files from a folder, identifying episode numbers and preparing them for upload.
4.  **History Selection**: Users can browse `historyProjects` [web/src/pages/RemakeWorkshopPage.vue:47]() and `historyEpisodes` [web/src/pages/RemakeWorkshopPage.vue:48]() fetched via `api.remakeHistoryProjects()` and `api.remakeHistoryEpisodes()` respectively.
5.  **Project Creation**: When the user submits the form, `createProject()` [web/src/pages/RemakeWorkshopPage.vue:340-379]() is invoked. It constructs a `RemakeProjectCreate` payload and calls `api.createRemakeProject()` [web/src/pages/RemakeWorkshopPage.vue:369](). Upon successful creation, the user is redirected to the progress page.
6.  **Idempotency**: A unique `idempotencyKey` [web/src/pages/RemakeWorkshopPage.vue:45]() is generated using `createIdempotencyKey()` [web/src/pages/RemakeWorkshopPage.vue:98-107]() to ensure that project creation requests are processed only once, even if submitted multiple times.

Sources:
- [web/src/pages/RemakeWorkshopPage.vue:1-538]()
- [web/src/pages/RemakeWorkshopPage.spec.ts:1-303]()

## Remake API Endpoints (`api/remake.py`)

The `api/remake.py` [api/remake.py:1-357]() module defines the FastAPI endpoints for the remake pipeline.

### Capabilities (`/capabilities`)

The `/capabilities` endpoint [api/remake.py:68-91]() returns the supported configurations for remake projects, including:
- `media`: Allowed extensions (`mp4`, `mov`), maximum file size (`MAX_REMAKE_BYTES`), and maximum duration (`MAX_REMAKE_DURATION_SECONDS`) [api/remake.py:72-79]().
- `aspect_ratios`, `resolutions`: Retrieved from `services.project_config` [api/remake.py:81-82]().
- `styles`: A list of available visual styles for the remake, obtained from `prompts.styles.list_remake_styles()` [api/remake.py:83]().
- `episode_patterns`: Examples of episode naming patterns [api/remake.py:84]().
- `source_modes`: Indicates which source modes (single upload, folder upload, history) are enabled [api/remake.py:85-89]().

### History (`/history/projects`, `/history/projects/{novel_id}/episodes`)

- `list_history_projects()` [api/remake.py:94-107]() allows users to browse previously created short drama projects that are eligible for remake. It uses `remake_history_catalog.list_projects()` [api/remake.py:101]() to filter projects based on team ID, keyword, and pagination.
- `list_history_episodes()` [api/remake.py:111-132]() retrieves the remake availability status for individual episodes within a historical project. It checks if the `Novel`'s `workflow_kind` is "script" and uses `remake_history_catalog.list_episodes()` [api/remake.py:132]() to get episode details.

### Uploads (`/uploads/policy`, `/uploads`, `/uploads/finalize`, `/uploads/{upload_token}`)

- `get_upload_policy()` [api/remake.py:135-162]() provides a signed policy for direct OSS uploads, if enabled. This allows the frontend to upload large video files directly to cloud storage.
- `upload_video()` [api/remake.py:165-176]() handles local staging of video files for smaller uploads or when direct OSS upload is not enabled. It uses `remake_upload_service.stage_local()` [api/remake.py:171]().
- `finalize_upload()` [api/remake.py:179-193]() is called after a direct OSS upload to finalize the staged video metadata in the backend using `remake_upload_service.finalize_oss()` [api/remake.py:187]().
- `release_upload()` [api/remake.py:196-198]() allows releasing an uncommitted staged upload, preventing it from being processed further.

### Project Creation (`/projects`)

- `create_remake_project()` [api/remake.py:201-239]() is the core endpoint for initiating a remake project. It takes a `RemakeProjectCreate` schema as input and uses `remake_project_service.create()` [api/remake.py:230]() to handle the project creation logic. This includes validating the payload, preparing sources, creating `Novel`, `Chapter`, and `RemakeSource` entries, and dispatching `remake_decomposition` AI tasks.

Sources:
- [api/remake.py:1-357]()
- [test/test_api/test_remake_api.py:1-589]()

## Remake Services

The `services/remake` package contains the business logic for the remake pipeline.

### `services.remake.uploads`

This service manages the staging and promotion of remake source videos.
- It handles both local file uploads and direct OSS uploads.
- `stage_local()`: Stores the uploaded file temporarily and validates its media properties.
- `finalize_oss()`: Updates the staged upload record with metadata after a direct OSS upload.
- `promote_local()`: Moves a staged upload to its permanent location and marks it as "committed".
- `release()`: Deletes a staged upload that was not committed to a project.

Sources:
- [api/remake.py:145-151]()
- [api/remake.py:171-175]()
- [api/remake.py:187-192]()
- [services/remake/projects.py:148]()

### `services.remake.history`

The `RemakeHistoryCatalog` [services/remake/history.py:52-172]() class manages the listing and inspection of historical projects and episodes that can be used as remake sources.
- `inspect(chapter)` [services/remake/history.py:53-86]() checks a given `Chapter` for remake eligibility. It verifies that all scenes within the chapter have completed videos and that the total duration and size are within limits (`MAX_REMAKE_DURATION_SECONDS`, `MAX_REMAKE_BYTES`). It also handles fallback to the latest completed video if the active video is pending [services/remake/history.py:145-154]().
- `list_episodes(novel_id)` [services/remake/history.py:88-90]() returns a list of episodes for a given `Novel`, indicating their availability for remake.
- `list_projects()` [services/remake/history.py:92-128]() queries `Novel` entries with `workflow_kind="script"` to find eligible historical projects. It filters out projects that are themselves remakes and only includes projects with at least one available episode [services/remake/history.py:101-102]().

Sources:
- [services/remake/history.py:1-172]()
- [test/test_services/test_remake_history.py:1-220]()

### `services.remake.projects`

The `RemakeProjectService` [services/remake/projects.py:35-52]() orchestrates the creation of new remake projects.
- `_payload_hash()` [services/remake/projects.py:54-62]() generates a hash of the project creation payload for idempotency checks.
- `create()` [services/remake/projects.py:64-85]() is the main entry point for creating a remake project. It uses an `asyncio.Lock` [services/remake/projects.py:73]() to ensure idempotency and prevent concurrent creation of the same project.
- `_create_locked()` [services/remake/projects.py:87-182]() performs the actual project creation within a lock.
    - It first checks for existing projects with the same `idempotency_key` [services/remake/projects.py:95-96]().
    - It validates the project configuration (aspect ratio, resolution, style) using `validate_project_config()` [services/remake/projects.py:117]().
    - It ensures the user has sufficient balance using `self.balance_checker()` [services/remake/projects.py:129]().
    - It prepares the source videos using `_prepare_sources()` [services/remake/projects.py:130](), which involves promoting staged uploads or creating history snapshots.
    - Within a database transaction (`in_transaction()`) [services/remake/projects.py:152](), it creates a new `Novel` entry with `workflow_kind="remake"` [services/remake/projects.py:154-168](), `Chapter` entries [services/remake/projects.py:171-181](), and `RemakeSource` entries [services/remake/projects.py:182]().
    - For each `RemakeSource`, it creates an `AiTask` of type `remake_decomposition` [services/remake/projects.py:183-190]() and sets its status to `queued`.

Sources:
- [services/remake/projects.py:1-516]()
- [test/test_services/test_remake_project_creation.py:1-569]()

### `services.remake.dispatcher`

The `remake_task_dispatcher` is responsible for handling `remake_decomposition` AI tasks. When a task is queued, the dispatcher picks it up, processes the source video, and initiates the scene detection and media preparation steps.

### `services.remake.progress`

The `remake_progress_service` provides real-time updates on the progress of remake projects. This is typically implemented using Server-Sent Events (SSE) to push updates to the frontend, allowing users to monitor the status of their remake tasks.

### `services.remake.media`

This module defines constants like `ALLOWED_REMAKE_EXTENSIONS`, `MAX_REMAKE_BYTES`, and `MAX_REMAKE_DURATION_SECONDS` [services/remake/media:26-29]() and provides validation logic for remake media files.

Sources:
- [services/remake/media:26-29]()

### `services.remake.prompt_render`

This module is responsible for rendering the AI prompts used in the remake process, particularly for scene detection and asset extraction. It ensures that the prompts adhere to specific contracts and formats required by the AI models.
- `normalize_global_assets()` [test/test_services/test_remake_prompt_render.py:35]() dedupes assets and assigns stable reference layouts.
- `compact_catalog()` [test/test_services/test_remake_prompt_render.py:59]() strips reference image layout instructions from asset descriptions.
- `render_professional_prompt()` [test/test_services/test_remake_prompt_render.py:78]() formats the scene prompt for AI generation, including asset references and timeline information.

Sources:
- [services/remake/prompt_render.py]()
- [test/test_services/test_remake_prompt_render.py:1-118]()
- [prompts/remake.py:1-227]()

## Data Flow and Pipeline

The remake pipeline involves a sequence of steps, orchestrated by the backend services and initiated from the frontend.

### Remake Pipeline Overview

```mermaid
graph TD
    subgraph Frontend
        A[RemakeWorkshopPage.vue] --> B{User Action: Upload/Select History};
    end

    subgraph Backend API
        B --> C(api/remake: /uploads/policy);
        B --> D(api/remake: /uploads);
        B --> E(api/remake: /uploads/finalize);
        B --> F(api/remake: /history/projects);
        B --> G(api/remake: /history/projects/{novel_id}/episodes);
        B --> H(api/remake: /projects);
    end

    subgraph Backend Services
        H --> I(services/remake/projects.py: RemakeProjectService.create);
        I --> J(services/remake/uploads: RemakeUploadService);
        I --> K(services/remake/history_snapshot: RemakeHistorySnapshotService);
        I --> L(models: Novel, Chapter, RemakeSource);
        I --> M(models: AiTask);
        M --> N(services/ai_task_executor: ai_task_executor);
        N --> O(services/remake/dispatcher: remake_task_dispatcher);
        O --> P(AI Model: Scene Detection);
        O --> Q(AI Model: Media Preparation);
        Q --> R(services/remake/materializer);
        R --> S(models: Scene, Video);
        S --> T(services/remake/progress: remake_progress_service);
    end

    subgraph Frontend (Progress)
        T --> U(Remake Progress SSE);
    end

    C -- "OSS Policy" --> A;
    D -- "Staged Upload" --> A;
    E -- "Finalized Upload" --> A;
    F -- "History Projects" --> A;
    G -- "History Episodes" --> A;
    H -- "Project Created" --> A;
    J -- "Promote Upload" --> I;
    K -- "Create Snapshot" --> I;
    P -- "Scene Data" --> R;
    Q -- "Prepared Media" --> R;
    R -- "Persist Scenes/Videos" --> S;
    S -- "Progress Updates" --> T;
```
**Diagram 1: Remake Pipeline Data Flow**

Sources:
- [web/src/pages/RemakeWorkshopPage.vue:1-538]()
- [api/remake.py:1-357]()
- [services/remake/projects.py:1-516]()
- [services/remake/uploads.py]()
- [services/remake/history.py:1-172]()
- [models/novel.py]()
- [models/chapter.py]()
- [models/remake_source.py]()
- [models/ai_task.py]()
- [models/scene.py]()
- [models/video.py]()

### Key Steps:

1.  **Source Upload/Selection**:
    *   User uploads a video file (single or folder) or selects a historical project/episode via `RemakeWorkshopPage.vue` [web/src/pages/RemakeWorkshopPage.vue:1-538]().
    *   For new uploads, `api/remake.py` [api/remake.py:1-357]() handles staging the video using `remake_upload_service` [api/remake.py:35]().
    *   For historical projects, `remake_history_catalog` [api/remake.py:30]() provides available projects and episodes.
2.  **Project Creation**:
    *   The frontend sends a `POST /api/remake/projects` request [api/remake.py:201-239]() with `RemakeProjectCreate` payload.
    *   `RemakeProjectService.create()` [services/remake/projects.py:64-85]() is invoked.
    *   It creates a `Novel` (with `workflow_kind="remake"`) [services/remake/projects.py:154-168](), `Chapter` [services/remake/projects.py:171-181](), and `RemakeSource` [services/remake/projects.py:182]() entries in the database.
    *   A `remake_decomposition` `AiTask` [services/remake/projects.py:183-190]() is created for each source video, with its status set to `queued`.
3.  **AI Task Execution**:
    *   The `ai_task_executor` [api/remake.py:24]() picks up the `remake_decomposition` task.
    *   The `remake_task_dispatcher` [api/remake.py:32]() processes the task.
    *   This involves:
        *   **Scene Detection**: AI models analyze the source video to identify scene boundaries and extract key information.
        *   **Media Preparation**: The source video is prepared for further AI processing, potentially involving transcoding or feature extraction.
4.  **Materialization**:
    *   The results from scene detection and media preparation are used by the `services/remake/materializer` to create `Scene` and `Video` records in the database.
5.  **Progress Updates**:
    *   `remake_progress_service` pushes updates on the task status and progress to the frontend via SSE.
6.  **History**:
    *   The `remake_history_catalog` [services/remake/history.py:172]() maintains a record of remade projects and their episodes, allowing them to be reused as sources.

### Code Entity to System Name Mapping

```mermaid
graph TD
    subgraph "System Names"
        SN1["Remake Workshop Page"]
        SN2["Remake Capabilities API"]
        SN3["Remake History API"]
        SN4["Remake Upload API"]
        SN5["Remake Project Creation API"]
        SN6["Remake Project Service"]
        SN7["Remake Upload Service"]
        SN8["Remake History Catalog"]
        SN9["AI Task Executor"]
        SN10["Remake Task Dispatcher"]
        SN11["Scene Detection AI"]
        SN12["Media Preparation AI"]
        SN13["Remake Materializer"]
        SN14["Remake Progress SSE"]
        SN15["Novel Model"]
        SN16["Chapter Model"]
        SN17["RemakeSource Model"]
        SN18["AiTask Model"]
        SN19["Scene Model"]
        SN20["Video Model"]
    end

    subgraph "Code Entities"
        CE1["web/src/pages/RemakeWorkshopPage.vue"]
        CE2["api/remake.py::get_capabilities"]
        CE3["api/remake.py::list_history_projects"]
        CE4["api/remake.py::list_history_episodes"]
        CE5["api/remake.py::get_upload_policy"]
        CE6["api/remake.py::upload_video"]
        CE7["api/remake.py::finalize_upload"]
        CE8["api/remake.py::create_remake_project"]
        CE9["services/remake/projects.py::RemakeProjectService"]
        CE10["services/remake/uploads.py::RemakeUploadService"]
        CE11["services/remake/history.py::RemakeHistoryCatalog"]
        CE12["services/ai_task_executor.py::ai_task_executor"]
        CE13["services/remake/dispatcher.py::remake_task_dispatcher"]
        CE14["(External AI Service)"]
        CE15["services/remake/materializer.py"]
        CE16["services/remake/progress.py::remake_progress_service"]
        CE17["models/novel.py::Novel"]
        CE18["models/chapter.py::Chapter"]
        CE19["models/remake_source.py::RemakeSource"]
        CE20["models/ai_task.py::AiTask"]
        CE21["models/scene.py::Scene"]
        CE22["models/video.py::Video"]
    end

    SN1 --> CE1;
    SN2 --> CE2;
    SN3 --> CE3;
    SN3 --> CE4;
    SN4 --> CE5;
    SN4 --> CE6;
    SN4 --> CE7;
    SN5 --> CE8;
    SN6 --> CE9;
    SN7 --> CE10;
    SN8 --> CE11;
    SN9 --> CE12;
    SN10 --> CE13;
    SN11 --> CE14;
    SN12 --> CE14;
    SN13 --> CE15;
    SN14 --> CE16;
    SN15 --> CE17;
    SN16 --> CE18;
    SN17 --> CE19;
    SN18 --> CE20;
    SN19 --> CE21;
    SN20 --> CE22;
```
**Diagram 2: System Names to Code Entities Mapping for Remake Pipeline**

Sources:
- [web/src/pages/RemakeWorkshopPage.vue:1-538]()
- [api/remake.py:1-357]()
- [services/remake/projects.py:1-516]()
- [services/remake/uploads.py]()
- [services/remake/history.py:1-172]()
- [services/ai_task_executor.py]()
- [services/remake/dispatcher.py]()
- [services/remake/materializer.py]()
- [services/remake/progress.py]()
- [models/novel.py]()
- [models/chapter.py]()
- [models/remake_source.py]()
- [models/ai_task.py]()
- [models/scene.py]()
- [models/video.py]()

---

# Page: Creation Agent

# 3.7 Creation Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/superpowers/verification/2026-09-22-creation-agent-creation-fix.md
- models/creation_agent.py
- prompts/creation_agent.py
- schemas/creation_objects.py
- services/billing/recorder.py
- services/creation_agent/catalog.py
- services/creation_agent/changes.py
- services/creation_agent/context_budget.py
- services/creation_agent/handler.py
- services/creation_agent/history.py
- services/creation_agent/memory.py
- services/creation_agent/model_boundary.py
- services/creation_agent/operations.py
- services/creation_agent/retrieval.py
- services/creation_agent/runtime.py
- services/creation_agent/tools.py
- services/creation_objects.py
- test/test_services/test_billing_recorder.py
- test/test_services/test_creation_agent_context_budget.py
- test/test_services/test_creation_agent_creation_flow.py
- test/test_services/test_creation_agent_crud_runtime.py
- test/test_services/test_creation_agent_memory.py
- test/test_services/test_creation_agent_prompt.py
- test/test_services/test_creation_agent_real.py
- web/src/features/creation-agent/CreationAgentPanel.vue
- web/src/features/creation-agent/store.spec.ts
- web/src/features/creation-agent/store.ts
- web/src/features/creation-agent/types.ts

</details>



## Purpose and Scope

The **Creation Agent** subsystem is the runtime environment and core service for interactive AI-assisted creative editing within the NovelVids platform. It empowers users to issue natural language commands that query, retrieve, modify, and compose the creative assets of a novel production project, including storyboards, scenes, and visual settings.

This page documents the technical design and implementation of the Creation Agent's runtime, their tool integration, session and memory management, context budgeting, change tracking with concurrency control, and CRUD operations on creation objects. It also clarifies the prompt engineering and language model boundary contracts pivotal to this subsystem.

---

## 1. Overview of Creation Agent

The Creation Agent acts as an AI assistant specialized in supporting the short-drama creative workflow. It is deeply integrated with the backend data models and controls the lifecycle of creative instructions and resulting changes from natural language inputs.

- It runs within the asynchronous AI task executor framework (`services.ai_task_executor`).
- It supports conversational sessions (`AgentConversation` and `AgentMessage`) for multi-turn interactions.
- It defines **tools** used by the model for querying and mutating project assets.
- Memory and retrieval subsystems provide persistent context and rule-based constraints for user instructions.
- A context budget enforces limits on tokens and persistent data sizes to keep LLM requests feasible.
- Change tracking manages atomic creative change sets with conflict detection and undo capabilities.
- CRUD operations work on typed creation objects such as assets, variants, and scenes.
- Dedicated prompt templates and instruction fragments guide natural language understanding and response generation.

The system is implemented primarily in Python with integration to pydantic-ai for the agent and model interactions.

---

## 2. Key Runtime Components and Data Flow

### 2.1 CreationAgentDeps: Dependencies and Context Wrapper

`CreationAgentDeps` is a dataclass that packages all dependencies and runtime state passed into the agent runtime during an execution cycle.

Key fields include:

- `service`: An instance of `PromptEditService` which encapsulates schema validation and read/write operations on creation objects.
- `context`: Arbitrary context dict containing project, chapter, conversation state, and constraints loaded during the session.
- `source_message`: The user or assistant message from which the current request derives.
- `context_loader`: Callable async function to load dynamic context slices as needed (e.g., paging chapter contents).
- `observed_versions`: Dict that tracks observed object versions for concurrency control.
- `changes`: `CreationChanges` instance for change tracking and applying patch sets.
- `limits`: `AgentConfiguration` which holds usage limits and model parameters.
- `tools_enabled`: Flag to enable tool usage in the runtime.
- `enabled_capabilities`: Set of supported capabilities for the current run (e.g., create, query, update, delete).
- `read_cache`: Cache dict for speeding repeated reads.
- `creation_rules_seen`: Tracking applicable rules during generation for auditing.
- `turn_limited`: Boolean to indicate if further turns are disabled due to limits.

Defined at `services/creation_agent/runtime.py:33-46`[services/creation_agent/runtime.py:33-46]()

### 2.2 CreationAgentTaskHandler: Integration with AI Task Executor

`CreationAgentTaskHandler` subclasses `BaseTaskHandler` and adapts the creation agent logic to the platform AI task executor.

- On `execute`, it validates authorization, fetches conversation and user request state.
- Loads the prompt edit service with allowed targets and max batch limits.
- Builds context slices including project/chapter info, prior conversation summary, and constraints.
- Invokes `creation_agent.run()` (the core runtime function) with proper dependencies and usage limits.
- Handles errors gracefully with user-facing messages for common issues like context length or rate limits.
- Saves results including usage and changes from the model to database objects.

Implementation spans `services/creation_agent/handler.py:79-121`[services/creation_agent/handler.py:79-121]() for startup and core execute flow.

### 2.3 creation_agent.run: Core Agent Execution Loop

The main agent runtime function, exposed as `creation_agent.run()`:

- Accepts user natural language input and model interface.
- Wraps the model with usage-preserving layers that account for context budgets.
- Iterates calls to the model while managing tool integration and changes accumulation.
- Interfaces with the tool system (`PromptEditService`) for objects CRUD operations.
- Compacts history and manages retry logic if context limits are exceeded.
- Stops execution according to turn limits or usage limits.
- Returns a structured `CreationReply` summary of output text, changes, and usage.

This function orchestrates all runtime aspects including prompt assembly, tool calls, model message parsing, and persistence.

See `services/creation_agent/runtime.py:260-581` for the detailed runtime logic and helpers.

---

## 3. Tools Integration for CRUD and Retrieval

The agent runtime exposes specialized tools representing creation domain actions:

- `query_creation_objects`
- `read_creation_objects`
- `apply_creation_changes`
- `undo_creation_change`
- `read_creation_history`
- `patch_creation_prompts`
- `create_creation_setting`
- `get_creation_prompt_rules`

These tools enable:

- Querying object collections by type, scope, and filters.
- Reading detailed object descriptions including prompt fragments and versions.
- Applying atomic batches of changes with conflict resolution.
- Undoing recent changes respecting concurrency.
- Reading session history for context compaction.
- Applying prompt replacements and patches.
- Creating new assets or variants.
- Retrieving creative constraints and prompt rules.

The tools are dynamically filtered per run based on capabilities and change state.

The tool system is prepared dynamically inside the runtime via the `prepare_creation_tools()` coroutine and integrated with pydantic-ai’s function tools.

Sources: `services/creation_agent/runtime.py:128-157`[services/creation_agent/runtime.py:128-157]()

---

## 4. Sessions and Memory

Creation agent sessions are modeled via `AgentConversation` and `AgentMessage`:

- Conversations maintain chat metadata and summarizations.
- Messages represent user and assistant turns with content, tool call results, and usage info.
- The system archives checkpoints as context compaction happens.

Memory components capture:

- Applicable constraint rules for a novel and chapter (`creation_memory`).
- Contextual retrieval of previous conversation turns.
- Persistence of prompt standards and partial prompt fragments.

Memory and retrieval support offloading large context via archives when exceeding limits, preserving relevant constraints and references but reducing token count for LLM inputs.

---

## 5. Context Budgeting and Limits

The runtime enforces strict context budgets:

- Character limits for context input.
- Token limits for LLM usage.
- Maximum requests per run.
- Maximum tool calls.

These are configured per model and agent configuration. If limits are hit, the agent marks the turn as limited and stops further model calls.

Context and messages are compacted before sending to the model using heuristics and summaries to fit within bounds, minimizing prompt length without losing semantic context.

The context budget logic is encapsulated in the `ContextBudget` class and tested extensively for edge cases.

---

## 6. Change Tracking and Concurrency Control

The class `CreationChanges` manages all creative changes within the current AI task:

- It enforces atomic application of changes using transactions.
- Checks authorization with supplied callbacks.
- Discovers conflicts and version mismatches via object versioning.
- Supports scoped write restrictions based on user permissions.
- Tracks observed versions of objects to avoid stale writes.
- Stores change sets in durable PromptChange history records.
- Supports undo of previous changes safely.

Operations are validated and executed through `CreationOperations`, which performs deep domain-specific validations on update/create/delete operations to target correct managed models (assets, variants, scenes).

The service uses `CreationWriteScope` and `CreationPromptStandards` to ensure changes obey project policies.

Sources:  
- `services/creation_agent/changes.py:30-129`[services/creation_agent/changes.py:30-129]()  
- `services/creation_agent/operations.py:22-120`[services/creation_agent/operations.py:22-120]()

---

## 7. Prompts and Model Boundary

Prompt engineering for the creation agent is defined in the `prompts/creation_agent.py` module:

- Fixed instructions used by the agent (`agent_edit.md`, `agent_crud.md`) are rendered with localized language support.
- Utilities produce JSON-encoded payloads isolating user commands and selections.
- Turn-limit warnings, working checkpoint fragments, and preserved track merging functions are provided.
- The agent dynamically appends asset definitions extracted from entities to enrich instructions.
- Legacy prompt definition sections may be removed or updated as per model turn.
- Supports carrying over narration, dialogue, and sound design prompt fragments.

These functions serve as the interface layer between raw natural language inputs and the LLM input composition, ensuring consistent, side-effect-free formatting.

Sources: `prompts/creation_agent.py:1-124`[prompts/creation_agent.py:1-123]()

---

## 8. Creation Agent Data Flow Diagram

```mermaid
flowchart TD
  subgraph Natural_Language_Space["Natural Language Space"]
    UserInput["User Natural Language Input"]
    AgentUI["CreationAgentPanel (Vue UI)"]
  end

  subgraph CreationAgent_Runtime["Creation Agent Runtime (Python)"]
    Runtime["creation_agent.run()"]
    Tools["PromptEditService Tools"]
    Changes["CreationChanges"]
    Models["Tortoise Models"]
    Memory["creation_memory (Constraints, History)"]
    Budget["ContextBudget Enforcement"]
    Prompts["prompts/creation_agent.py"]
  end

  subgraph AI_Task_Execution["AI Task Executor"]
    TaskHandler["CreationAgentTaskHandler"]
    AiTask["AiTask Model"]
  end

  subgraph LLM_Provider["LLM Provider & Model"]
    RecordedModel["RecordedAgentModel Wrapper"]
    UsageModel["UsagePreservingChatModel"]
  end

  UserInput --> AgentUI
  AgentUI -->|API calls| TaskHandler
  TaskHandler --> Runtime
  Runtime --> Prompts
  Runtime --> Tools
  Runtime --> Changes
  Runtime --> Memory
  Runtime --> Budget

  Runtime --> RecordedModel
  RecordedModel --> UsageModel
  UsageModel --> LLM_Provider

  Changes --> Models
  Memory -->|Context & Constraints| Runtime
  TaskHandler --> AiTask

  AgentUI <-- API results --- TaskHandler
```

*Diagram illustrating the natural language user input from frontend through the Creation Agent runtime, integration with tools and memory, change tracking, prompt rendering, LLM model wrappers, and persisting results back to the database via AiTask and Tortoise Models.*

Sources:  
`services/creation_agent/runtime.py:20-157`  
`services/creation_agent/handler.py:79-121`  
`services/creation_agent/changes.py:30-129`  
`prompts/creation_agent.py:1-124`  
`web/src/features/creation-agent/CreationAgentPanel.vue:1-119`  

---

## 9. Mapping Natural Language Space to Code Entity Space

```mermaid
graph TD
  subgraph Frontend_"Natural Language Requests"
    CreationAgentPanel["CreationAgentPanel.vue"]
    Store["useCreationAgentStore"]
    API["agentApi (REST / WebSocket)"]
  end

  subgraph Backend_"Code Entity Space"
    ApiRouter["API Routers /api/creation-agent"]
    TaskHandler["CreationAgentTaskHandler (services/creation_agent/handler.py)"]
    CoreRuntime["creation_agent.run() (services/creation_agent/runtime.py)"]
    Tools["PromptEditService (services/creation_agent/tools.py)"]
    Changes["CreationChanges (services/creation_agent/changes.py)"]
    Models["AgentConversation, AgentMessage (models/creation_agent.py)"]
  end

  CreationAgentPanel --> Store --> API
  API --> ApiRouter
  ApiRouter --> TaskHandler
  TaskHandler --> CoreRuntime
  CoreRuntime --> Tools
  CoreRuntime --> Changes
  Changes --> Models

  Models -->|Update| Database[(Database)]

```

*Diagram showing flow from frontend Vue components through API calls to backend task handler, core runtime, tool and change services, and underlying data models representing conversations and changes.*

Sources:  
`web/src/features/creation-agent/CreationAgentPanel.vue:1-119`  
`web/src/features/creation-agent/store.ts:1-152`  
`services/creation_agent/handler.py:79-121`  
`services/creation_agent/runtime.py:33-157`  
`services/creation_agent/tools.py` (implicit)  
`services/creation_agent/changes.py:30-129`  
`models/creation_agent.py` (declaration)  

---

## 10. Summary Table: Important Classes and Their Roles

| Class / Module                     | Location                            | Responsibility                                                       |
|----------------------------------|-----------------------------------|--------------------------------------------------------------------|
| `CreationAgentDeps`               | `services/creation_agent/runtime.py`           | Bundles dependencies, context, state, and config for runtime execution |
| `CreationAgentTaskHandler`        | `services/creation_agent/handler.py`           | Adapts creation agent to AI task executor; authorizes and orchestrates runs |
| `creation_agent.run()`             | `services/creation_agent/runtime.py`           | Main runtime loop interacting with model, tools, usage budget, and changes |
| `PromptEditService`               | `services/creation_agent/tools.py`             | Provides CRUD tools and prompt edit interface for creation objects |
| `CreationChanges`                 | `services/creation_agent/changes.py`           | Tracks and applies atomic creative changes with version and conflict control |
| `CreationOperations`              | `services/creation_agent/operations.py`        | Implements detailed execution of creation CRUD operations          |
| `AgentConversation`, `AgentMessage` | `models/creation_agent.py`                      | Store conversation sessions and chat messages                      |
| Prompt templates and utilities   | `prompts/creation_agent.py`                      | Render instructions, edit requests, preserved tracks, and summaries for prompt engineering |
| CreationAgentPanel.vue            | `web/src/features/creation-agent/CreationAgentPanel.vue` | Frontend Vue UI component exposing the conversational editing interface |

---

## 11. Model Boundary and Prompt Handling

- The creation agent manages carefully crafted instructions, including CRUD/system instructions (`agent_crud.md`) and editing instructions (`agent_edit.md`).
- It serializes user requests and current selections as JSON payloads to isolate user intent.
- Before sending to the model, prompt definitions are dynamically attached or pruned, and preserved "voice tracks" such as narration, dialogue, and sound design are merged in.
- Turn limits instructions can be introduced dynamically if configured.
- On retries or validation failures, a compacted prompt request summary is generated to reduce length.
- The prompt engineering code avoids side effects, isolating user text from system definitions.

This ensures a robust boundary where user natural language meets AI-driven structured editing.

---

## References

- `services/creation_agent/runtime.py:33-157`  
- `services/creation_agent/handler.py:79-121`  
- `services/creation_agent/changes.py:30-129`  
- `services/creation_agent/operations.py:22-120`  
- `prompts/creation_agent.py:1-124`  
- `web/src/features/creation-agent/CreationAgentPanel.vue:1-119`  
- `web/src/features/creation-agent/store.ts:1-152`  
- `models/creation_agent.py`  

---

# End of Section 3.7 Creation Agent

---

# Page: Frontend Web Application

# Frontend Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/public/background-dark.png
- web/public/background-light.png
- web/src/App.spec.ts
- web/src/App.vue
- web/src/api.ts
- web/src/app-theme.css
- web/src/components/AppNotice.vue
- web/src/pages/ConfigPage.spec.ts
- web/src/pages/ConfigPage.vue
- web/src/pages/ShortDramaCreationBackground.test.mjs
- web/src/pages/ShortDramaPage.vue
- web/src/shared/notice.ts
- web/src/styles.css
- web/src/types.ts

</details>



The NovelVids frontend is a Single Page Application (SPA) built with Vue 3 and TypeScript. It provides a rich, interactive user interface for managing projects, creating short dramas, configuring AI models, and administering user accounts and teams. This page offers a high-level overview of the frontend's architecture, including its core components for routing, API communication, data typing, theming, internationalization, and shared utilities. Detailed explanations of specific features and workflows are provided in linked child pages.

## Architecture Overview

The frontend application is structured to provide a responsive and maintainable user experience. It leverages Vue Router for navigation, Pinia for state management, and a custom API client for interacting with the FastAPI backend. The application shell (`web/src/App.vue`[]) provides the main layout, including navigation and global components like notifications and confirmation dialogs. Theming is handled through CSS variables, supporting both light and dark modes.

```mermaid
graph TD
    A[web/src/App.vue "App Shell"] --> B(Vue Router)
    A --> C(Pinia State Management)
    A --> D(API Client)
    A --> E(Theming & i18n)
    A --> F(Shared Utilities)
    B --> G{Pages & Components}
    D --> H(Backend API)
    G --> I[Short Drama Pages]
    G --> J[Storyboard Workspace]
    G --> K[Workbench Creative Canvas]
    G --> L[Creation Agent UI]
    G --> M[Settings, Members & Profile Pages]

    subgraph Core Frontend
        A
        B
        C
        D
        E
        F
    end

    subgraph Feature Modules
        I
        J
        K
        L
        M
    end
```
**Frontend Application Structure**

Sources:
- [web/src/App.vue:1-216]()
- [web/src/api.ts:1-163]()
- [web/src/types.ts:1-119]()
- [web/src/app-theme.css:1-171]()
- [web/src/styles.css:1-72]()

### API Client & Shared Types

The frontend communicates with the backend via a centralized API client defined in `web/src/api.ts`[]. This client handles HTTP requests, authentication headers (including `Authorization` and `X-Team-Id` for team scoping), and error handling, such as redirecting to the login page on `401` errors [web/src/api.ts:63-68](). It also provides utilities for file uploads with progress tracking [web/src/api.ts:80-100](), Server-Sent Events (SSE) for streaming progress updates (e.g., remake progress [web/src/api.ts:128-163]()), and pagination helpers for fetching large datasets [web/src/api.ts:102-126]().

Shared TypeScript interfaces and enums, located in `web/src/types.ts`[], define the domain models used throughout the frontend. These types ensure consistency between frontend and backend data structures, covering entities like `Novel`, `Chapter`, `Scene`, `Asset`, `Video`, `AiTask`, and various configuration and capability objects [web/src/types.ts:28-119]().

For details, see [API Client & Shared Types](#4.1).

Sources:
- [web/src/api.ts:1-163]()
- [web/src/types.ts:1-119]()

### App Shell & Routing

The main application layout is managed by `web/src/App.vue`[]. This component includes the sidebar navigation, which dynamically adjusts based on user roles and authentication status [web/src/App.vue:34-52](). It also integrates global UI elements like the Element Plus `ElConfigProvider` for internationalization [web/src/App.vue:4]() and `AppConfirmDialog` for user confirmations [web/src/App.vue:10](). The routing is handled by Vue Router, with routes defined to manage different sections of the application, such as creation workflows, project management, and administrative settings. The application supports both light and dark themes, with the `app-shell` class dynamically updated based on the current route to apply specific workflow-related theming [web/src/App.vue:78]().

```mermaid
graph TD
    A[web/src/App.vue "App Shell"] --> B(RouterLink /)
    A --> C(RouterLink /create/short-drama)
    A --> D(RouterLink /create/remake)
    A --> E(RouterLink /projects)
    A --> F(RouterLink /assets)
    A --> G(RouterLink /billing)
    A --> H(RouterLink /settings)
    A --> I(RouterLink /members)
    A --> J(RouterLink /teams)
    A --> K(RouterLink /users)
    A --> L(RouterLink /profile)

    subgraph Navigation Items
        B("Home")
        C("Short Drama Creation")
        D("Remake Workshop")
        E("Projects")
        F("Assets")
        G("Billing")
        H("Settings")
        I("Member Management")
        J("Team Management")
        K("User Management")
        L("User Profile")
    end

    A -- "Auth Store (auth.canAccessBilling, auth.canManageMembers, etc.)" --> G
    A -- "Auth Store (auth.canAccessSettings, auth.isSuperAdmin)" --> H
    A -- "Auth Store (auth.enabled, auth.canManageMembers)" --> I
    A -- "Auth Store (auth.enabled, auth.canManageTeams)" --> J
    A -- "Auth Store (auth.enabled, auth.canManageTeams)" --> K
    A -- "Auth Store (auth.enabled, auth.isLoggedIn)" --> L
```
**Application Navigation Structure**

Sources:
- [web/src/App.vue:1-216]()
- [web/src/App.spec.ts:1-135]()

### Theming & Internationalization (i18n)

The frontend supports both light and dark themes, managed through CSS variables defined in `web/src/app-theme.css`[]. These variables control colors, backgrounds, borders, and shadows across the application. The theme can be toggled by the user via `AppThemeToggle` [web/src/App.vue:12](), and certain routes, particularly workflow canvases, can trigger specific immersive dark themes [web/src/app-theme.css:23-45](). Background images for creation pages are also theme-dependent [web/public/background-light.png:1-7](), [web/public/background-dark.png:1-7](), [web/src/pages/ShortDramaCreationBackground.test.mjs:9-13]().

Internationalization is implemented using `vue-i18n`, with translation functions like `tr()` used throughout the codebase [web/src/i18n.ts](). The `ElConfigProvider` in `App.vue` ensures that Element Plus components also respect the selected locale [web/src/App.vue:4]().

Sources:
- [web/src/app-theme.css:1-171]()
- [web/src/styles.css:1-72]()
- [web/src/App.vue:1-216]()
- [web/src/pages/ShortDramaCreationBackground.test.mjs:9-13]()

### Shared Utilities

The frontend includes a set of shared utilities to enhance development and user experience:
- **Notice System**: A global notification system (`notice` from `web/src/shared/notice.ts`[]) for displaying success, error, and info messages to the user [web/src/shared/notice.ts]().
- **Confirmation Dialogs**: A centralized `appConfirm` utility for displaying modal confirmation dialogs [web/src/shared/confirmDialog.ts]().
- **Media URL Handling**: Functions like `mediaUrl` and `persistedMediaRef` in `web/src/api.ts`[] handle the resolution and persistence of media asset URLs, accounting for different deployment configurations and direct OSS uploads [web/src/api.ts:11-23]().

Sources:
- [web/src/api.ts:11-23]()
- [web/src/shared/notice.ts]()
- [web/src/shared/confirmDialog.ts]()

## Feature Modules

The frontend is organized into several feature modules, each responsible for a specific part of the application's functionality. These modules are typically represented by top-level pages and their associated components, stores, and utilities.

### Short Drama Pages (Agent & Manual)

The `ShortDramaPage` (`web/src/pages/ShortDramaPage.vue`[]) serves as the entry point for creating short dramas. It allows users to choose between "Agent Mode" for AI-assisted creation or "Manual Mode" for more granular control [web/src/pages/ShortDramaPage.vue:29-30](). Users can upload script files (DOCX, TXT, PDF, MD) or paste text content [web/src/pages/ShortDramaPage.vue:63-65](), select visual styles [web/src/pages/ShortDramaPage.vue:59-60](), aspect ratios, and resolutions [web/src/pages/ShortDramaPage.vue:72-73](). This page orchestrates the initial project creation and directs users to subsequent workflow stages.

For details, see [Short Drama Pages (Agent & Manual)](#4.2).

Sources:
- [web/src/pages/ShortDramaPage.vue:1-179]()

### Storyboard Workspace

The Storyboard Workspace, primarily handled by `ShortDramaStoryboardPage`, is where users refine the narrative and visual elements of their short drama. This module orchestrates the loading of chapters and scenes, allows for debounced saving of scene changes, and provides asset variant pickers. It also manages the video generation process and batch queuing, ensuring task persistence across page refreshes.

For details, see [Storyboard Workspace](#4.3).

### Workbench Creative Canvas

The Workbench Creative Canvas provides a graph-based workflow editor for advanced users. It utilizes `workbenchStore` for state management and `VueFlow` for rendering the interactive canvas. This module handles persistence of the workflow graph, auto-layout, viewport controls, selection management, and the execution of asynchronous tasks defined within the workflow.

For details, see [Workbench Creative Canvas](#4.4).

### Creation Agent UI

The Creation Agent UI provides an interactive panel for AI-assisted content creation. Key components include `CreationAgentPanel`, its associated Vuex store, a composer for input, a target picker, a conversation menu, and a settings panel. It displays query results, usage information, and prompt change cards, facilitating an iterative creation process with the AI agent.

For details, see [Creation Agent UI](#4.5).

### Settings, Members & Profile Pages

This module encompasses various administrative and user-specific configuration pages. `ConfigPage` (`web/src/pages/ConfigPage.vue`[]) allows administrators to manage AI model configurations, including LLM, image, and video models, with support for different API protocols and pricing tiers [web/src/pages/ConfigPage.vue:34-38](). It distinguishes between official platform configurations and team-specific overrides [web/src/pages/ConfigPage.vue:99-102](). Other pages like `TeamsPage`, `MembersPage`, `UsersPage`, and `ProfilePage` provide interfaces for team management, user administration, and individual user profile settings.

For details, see [Settings, Members & Profile Pages](#4.6).

Sources:
- [web/src/pages/ConfigPage.vue:1-158]()
- [web/src/pages/ConfigPage.spec.ts:1-179]()

---

# Page: API Client & Shared Types

# API Client & Shared Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/file.py
- services/document.py
- web/src/api.ts
- web/src/apiAuth.test.ts
- web/src/apiMedia.test.ts
- web/src/env.d.ts
- web/src/pages/ConfigPage.spec.ts
- web/src/pages/ConfigPage.vue
- web/src/shared/mediaFallback.spec.ts
- web/src/shared/mediaFallback.ts
- web/src/types.ts

</details>



This page documents the implementation and structure of the API client request layer and domain shared types used in the NovelVids frontend application (`web/src/api.ts` and `web/src/types.ts`). It covers key concerns like authentication headers, team scoping, upload mechanisms with progress events, Server-Sent Events (SSE) streaming for progress updates, pagination helpers, and shared TypeScript interfaces and enums describing the domain models.

---

## Purpose and Scope

- **API Client (`web/src/api.ts`)**: Implements a centralized HTTP request layer encapsulating JSON REST calls, media URL handling, authentication token and active team headers injection, file upload with progress tracking, SSE streaming of remake progress, and efficient pagination fetching with concurrency control.
  
- **Shared Types (`web/src/types.ts`)**: Provides extensive TypeScript interfaces and enumerations defining the domain model for novels, chapters, scenes, assets, videos, AI tasks, enums like task statuses and asset types, and configuration objects shared between frontend UI components for type safety and code intelligibility.

This page is a leaf node in the documentation tree and focuses on a detailed technical explanation of these modules, including data flows, critical functions/classes, and their relationships.

---

## 1. API Client (`web/src/api.ts`)

The API client module facilitates all network interactions between the Vue frontend and the backend REST API. It abstracts away common concerns around URLs, auth, headers, error handling, pagination, and specialized upload and streaming flows.

### 1.1. Base URL and Media URL Handling

- The backend base API URL is derived from the environment variable `VITE_API_BASE`, trimming trailing slashes and appending `/api`.
- The function `mediaUrl(path: string | null | undefined): string` rewrites media asset URLs:
  - Converts relative `/media` paths to absolute URLs prefixed by the backend base address if set.
  - Leaves absolute URLs untouched.
  - Returns empty string on falsy input.
  
This mechanism supports deployments with separated frontend/backend hosts, ensuring media URLs resolve correctly.

### 1.2. Authentication Token & Team Scoping

- Auth token is stored in `localStorage` under the key `"novelvids_token"`.
- Active team ID, used to scope API calls by user team, is stored under `"novelvids_active_team"`.
- Token and team ID getter/setter/clear functions manage localStorage state.
- `authHeaders()` prepares an HTTP headers object containing:
  - `Authorization: Bearer <token>` if token present
  - `X-Team-Id: <teamId>` if active team ID present
- This headers object is merged into all API requests.
  
This enables secure, multi-tenant scoped requests via bearer tokens and team-specific headers.

### 1.3. General Request Function

```ts
async function request<T>(url: string, options?: RequestInit): Promise<T>
```

- Sends fetch requests with JSON content type and auth headers.
- Parses JSON response and checks for backend success status (`code === 0`).
- On 401 Unauthorized (except login URL), clears token and redirects to login page.
- Throws with localized error message if request fails.
- Returns parsed JSON payload on success.

### 1.4. Pagination Helper

```ts
async function requestAllPages<T>(urlForPage: (page: number, pageSize: number) => string, pageSize = 100): Promise<PaginationResponse<T>>
```

- Fetches all pages of a paginated API endpoint by sequential batches of 4 pages.
- Aggregates all page items into a single response object with combined pagination metadata.
- Avoids overwhelming backend with massive parallel requests.
  
### 1.5. Upload with Progress

```ts
function uploadWithProgress(url: string, body: FormData, headers: Record<string, string>, onProgress?: (percent: number) => void): Promise<{ status: number; text: string }>
```

- Uses XMLHttpRequest to support upload progress event handling.
- Accepts custom headers including `Authorization` and `X-Team-Id`.
- Calls `onProgress` callback with upload percentage on progress events.
- Handles errors and aborts, rejecting the promise accordingly.
- Resolves with HTTP status and text response on success.

The module's `upload` function uses this for local uploads or OSS direct upload.

### 1.6. SSE Streaming for Remake Progress

```ts
async function streamRemakeProgress(novelId: number, onSnapshot: (snapshot: RemakeProgressSnapshot) => void, signal: AbortSignal): Promise<void>
```

- Opens a fetch request with `Accept: text/event-stream` to backend's remake progress SSE endpoint.
- Reads stream chunks from `response.body.getReader()`.
- Decodes UTF-8 text and processes SSE message blocks separated by double newlines.
- Parses and emits JSON snapshot updates to the `onSnapshot` callback.
- Handles 401 by clearing token and redirecting.
- Supports cancellation via an AbortSignal.

This allows the frontend to receive incremental remake progress updates from backend in real-time with low overhead.

---

## 2. Shared Types (`web/src/types.ts`)

This module defines a comprehensive set of enums, interfaces, and types that model the application's main domain data and state payloads.

### 2.1. Enumerations

- `AssetTypeEnum`: Asset categories (PERSON, SCENE, ITEM, PRODUCT, STYLE).
- `TaskStatusEnum`: AI task lifecycle statuses (PENDING, PROCESSING, COMPLETED, FAILED, CANCELLED, QUEUED).

### 2.2. Core Domain Interfaces

Examples include:

- `NovelMeta` & `Novel`: Basic metadata and extended novel project info including authorship, cover images (with thumbnails and previews), tag arrays, styles, workflow kind, aspect ratio, resolution, and timestamps.

- `Chapter`: Links to novel, tracks chapter number, name, content, statuses, and timestamps.

- `Scene`: Represents storyboards scenes with prompt, status, asset references, and metadata.

- `Asset` and `AssetVariant`: Core creative asset entities with types, naming, descriptions, images, variant groups, and usage metadata.

- `Video`: Represents generated video clips tied to scenes, with URLs, statuses, progress, and metadata.

- `AiTask`: Backend AI processing tasks with type, progress, error messages, and timestamps.

- Specialized types for remake source, bootstrap data, and capability interfaces describe the UI and backend configuration objects.

These types serve as the authoritative contract for all API data shapes, facilitating rich type-checking and documentation through the frontend.

---

## 3. Data Flow Diagrams

### 3.1. Natural Language to API Client and Backend Interaction

```mermaid
flowchart TB
  subgraph User[User Interaction]
    direction TB
    UI["Vue Components"]
  end

  subgraph APIClient["API Client (web/src/api.ts)"]
    direction TB
    AuthHeaders["authHeaders()"]
    JSONRequest["request<T>()"]
    Upload["uploadWithProgress()"]
    SSEStream["streamRemakeProgress()"]
    Pagination["requestAllPages()"]
  end

  subgraph Backend["Backend (/api endpoints)"]
    direction TB
    FileUpload["POST /file/upload"]
    RemakeProgress["GET /remake/projects/{novelId}/events (SSE)"]
    PaginatedData["GET /paginated-endpoints"]
  end

  UI --> APIClient
  APIClient -->|Auth headers| AuthHeaders
  APIClient --> JSONRequest
  JSONRequest --> Backend
  APIClient --> Upload
  Upload --> Backend
  APIClient --> SSEStream
  SSEStream --> Backend
  APIClient --> Pagination
  Pagination --> Backend
```

**Explanation:**  
The user operates the Vue.js UI components, which invoke the API client. The client automatically attaches authentication headers and sends JSON requests or uploads files with progress callbacks. For real-time remix progress, it uses SSE streaming, and for paginated endpoints, it orchestrates incremental fetches. The backend responds through its REST API routes and SSE streams.

---

### 3.2. Mapping Natural Language Concepts to Code Entities and Types

```mermaid
classDiagram
    direction LR

    class ApiClient {
        +request<T>(url, options): Promise<T>
        +authHeaders(): Record<string,string>
        +uploadWithProgress(url, body, headers, onProgress)
        +streamRemakeProgress(novelId, onSnapshot, signal)
        +requestAllPages(urlForPage, pageSize)
    }

    class Types {
        <<enumeration>>
        AssetTypeEnum
        TaskStatusEnum

        <<interface>>
        NovelMeta
        Chapter
        Scene
        Asset
        AssetVariant
        Video
        AiTask
        WorkbenchCapabilities
    }

    ApiClient ..> Types : uses for typing
    ApiClient --> "Backend API" : calls REST endpoints and SSE streams

    class BackendAPI {
        "/api/file/upload"
        "/api/remake/projects/{novelId}/events"
        "/api/{...}"
    }
```

**Explanation:**  
The `ApiClient` class encapsulates HTTP logic backed by typed interfaces found in `Types`. It interacts with the `BackendAPI` endpoints. The type declarations inform both frontend data handling and backend API contracts.

---

## 4. Key Functions and Their Roles

| Function | Description | File & Lines |
| -------- | ----------- | ------------ |
| `mediaUrl(path)` | Resolves media URLs correctly for cross-origin or relative deployments by prepending backend origin if defined. | `web/src/api.ts:11-17` |
| `authHeaders()` | Constructs HTTP headers to carry Bearer token and X-Team-Id for scoping, omitting Content-Type for uploads. | `web/src/api.ts:49-57` |
| `request<T>(url, options)` | General-purpose fetch wrapper with JSON decoding, error checking, auth header injection, and 401 logout handling. | `web/src/api.ts:59-72` |
| `uploadWithProgress(url, body, headers, onProgress)` | XMLHttpRequest wrapper supporting upload progress callbacks and error handling for file uploads. | `web/src/api.ts:80-100` |
| `requestAllPages(urlForPage, pageSize)` | Fetches and combines all paginated API response pages, batching requests in groups of four. | `web/src/api.ts:102-126` |
| `streamRemakeProgress(novelId, onSnapshot, signal)` | Opens SSE connection to backend to stream remake progress updates, handling chunked messages and abort signals. | `web/src/api.ts:128-163` |

---

## 5. Authentication and Team Scoping

- Authentication token is persisted in `localStorage` under `"novelvids_token"`.
- Team scoping header (`X-Team-Id`) is added if active team is set.
- Token retrieval and storage helpers: `getAuthToken()`, `setAuthToken()`, `clearAuthToken()`
- Active team retrieval and storage: `getActiveTeamId()`, `setActiveTeamId()`
- On API 401 responses (except login), token is cleared and user redirected to login page.

This enforces secure, scoped access per user and team.

---

## 6. Upload Workflow

NovelVids supports uploading files in two modes:

- **Direct OSS Upload:**  
  - Client first requests an upload policy for a file.
  - If OSS direct upload is enabled, client uploads file directly via signed form POST (not shown in this file but orchestrated).
  - Simplifies backend load and improves upload performance.
  
- **Fallback Local Upload:**  
  - For non-direct or unsupported mode, an API endpoint `/file/upload` accepts multi-file local uploads.
  - Uploads handled using `uploadWithProgress` with progress callbacks to UI.
  - Backend asynchronously analyzes text content and chapter structure.

The API client abstracts these details and ensures uploads include auth tokens and team scoping headers.

---

## 7. Pagination Helper Design

Fetching large lists (e.g., chapters, assets) involves multiple pages:

- `requestAllPages` fetches the first page, then identifies total page count.
- Sequentially fetches remaining pages in batches of 4 via multiple concurrent calls.
- Aggregates all items into a single unified list.
- Updates pagination metadata to reflect combined items.

This provides an efficient and controlled mechanism to load large datasets seamlessly.

---

## 8. SSE Streaming for Remake Progress

- The client uses native Fetch API with `Accept: text/event-stream` header.
- Reads raw body stream with `getReader()`.
- Buffers incoming text data to split complete SSE events (terminated by blank lines).
- Parses blocks containing lines starting with `data:` to JSON and emits snapshots.
- Supports cancellation via AbortSignal.
- Handles token expiry by logging out user and redirecting.

This real-time streaming approach allows UI to display incremental progress of backend remake tasks.

---

## 9. Domain Model Key Types Summary

| Interface/Enum | Description |
| -------------- | ----------- |
| `AssetTypeEnum` | Enumerates asset types: Person, Scene, Item, Product, Style. |
| `TaskStatusEnum` | States of async tasks: Pending, Processing, Completed, Failed, Cancelled, Queued. |
| `NovelMeta` | Summary metadata of a novel including author, description, cover images, total chapters. |
| `Chapter` | Novel chapter data with content, number, name, and status fields. |
| `Scene` | Represents a storyboard scene with prompts, assets, and status. |
| `Asset` | Creative assets with type, naming, images, variants, and metadata. |
| `Video` | Generated video clip linked to a scene and its status/progress. |
| `AiTask` | Backend AI tasks with progress, error details, and timestamps. |
| `WorkbenchCapabilities` | Frontend feature flags describing enabled capabilities like uploading, generation. |

Typical usage is API responses conforming to these interfaces, enabling rich type safety.

---

## 10. Summary

`web/src/api.ts` and `web/src/types.ts` form the critical foundation for frontend-backend interaction in NovelVids:

- Provides a robust, typed, and extensible API client handling authentication, team scoping, progress-aware uploads, SSE streaming, and pagination.
- Defines a rich type system modeling the core creative and AI task domain objects, ensuring consistent data contracts.
- Enables smooth UX with reactive progress updates, authorization control, and error handling.

These modules strongly align with the backend API design and underpin the integrity of the Vue 3 SPA.

---

Sources:  
- `web/src/api.ts:1-163`  
- `web/src/types.ts:1-119`

---

# Page: Short Drama Pages (Agent & Manual)

# Short Drama Pages (Agent & Manual)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/novel.py
- controllers/novel.py
- schemas/novel.py
- test/test_api/test_novel_api.py
- test/test_services/test_prompt_language.py
- web/public/background-dark.png
- web/public/background-light.png
- web/src/app-theme.css
- web/src/components/AssetBatchGenerateDialog.spec.ts
- web/src/components/AssetBatchGenerateDialog.vue
- web/src/components/ShortDramaWorkspaceShell.spec.ts
- web/src/components/ShortDramaWorkspaceShell.vue
- web/src/pages/ShortDramaAgentChapterAssets.spec.ts
- web/src/pages/ShortDramaAgentPage.vue
- web/src/pages/ShortDramaCreationBackground.test.mjs
- web/src/pages/ShortDramaManualAssetScope.spec.ts
- web/src/pages/ShortDramaManualPage.vue
- web/src/pages/ShortDramaPage.vue
- web/src/pages/ShortDramaVideoPage.vue
- web/src/shared/pagedChapters.ts

</details>



This page details the frontend implementation of the short drama creation pages, specifically focusing on the entry point (`ShortDramaPage`), the Agent-driven creation (`ShortDramaAgentPage`), and the Manual creation (`ShortDramaManualPage`). It also covers the `ShortDramaVideoPage` for reviewing generated videos, the `ShortDramaWorkspaceShell` component, paged chapter loading, and batch dialogs for asset generation.

## Short Drama Creation Entry (`ShortDramaPage`)

The `ShortDramaPage` serves as the initial entry point for creating a new short drama project. Users can choose between "Agent" mode (AI-driven analysis and generation) or "Manual" mode (manual control over project settings and assets). It allows uploading a script file or pasting text content, and configuring initial project parameters like aspect ratio, resolution, and visual style.

### Data Flow and Components

The page manages the initial project creation state, including selected file, text content, creation mode, and visual settings. It interacts with the backend API to load available visual styles and storyboard strategies.

**Key Components:**
*   `CreationEntryShell`: Provides the overall layout and styling for the creation entry page.
*   `CreationConfigBar`: Displays and allows modification of project configuration like aspect ratio, resolution, and style.
*   `AppSelect`: Used for selecting aspect ratios, resolutions, and visual styles.
*   `AppButton`: For actions like choosing a file, removing a file, and initiating project creation.

**Project Creation Process:**
1.  **Input Selection**: User chooses between uploading a file (`fileInput`) or pasting text (`storyText`).
    *   File validation (`validateFile`): Checks file type (doc, docx, txt, pdf, md) and size (max 20MB) [web/src/pages/ShortDramaPage.vue:134-145]().
2.  **Configuration**: User sets `aspectRatio`, `resolution`, `styleId`, and `storyboardStrategy`.
    *   Visual styles are loaded from `/api/config/visual-styles` [web/src/pages/ShortDramaPage.vue:94-110]().
    *   Storyboard strategies are loaded from `/api/config/storyboard-strategies` [web/src/pages/ShortDramaPage.vue:112-124]().
3.  **Project Creation**: When `createProject()` is called, it sends a `POST` request to `/api/novel` [web/src/pages/ShortDramaPage.vue:167-179]().
    *   If `isAgentMode` is true, it checks for script content.
    *   If `styleId` is 'custom', it requires `customPrompt`.
    *   The backend `NovelController.create()` handles the project creation, including processing the uploaded script if `source_key` is provided [controllers/novel.py:60-109]().
    *   The `NovelCreate` schema defines the payload for project creation [schemas/novel.py:76-87]().
4.  **Navigation**: Upon successful creation, the user is redirected to either `ShortDramaAgentPage` or `ShortDramaManualPage` based on the chosen mode.

```mermaid
graph TD
    A[ShortDramaPage] --> B{Choose Creation Mode};
    B -- "Agent Mode" --> C[ShortDramaAgentPage];
    B -- "Manual Mode" --> D[ShortDramaManualPage];

    subgraph "ShortDramaPage Actions"
        E[Upload File / Paste Text] --> F{Validate Input};
        F -- "Valid" --> G[Configure Project Settings];
        G -- "Visual Style" --> H[Load Visual Styles from /api/config/visual-styles];
        G -- "Storyboard Strategy" --> I[Load Storyboard Strategies from /api/config/storyboard-strategies];
        G --> J[Create Project (createProject)];
        J -- "POST /api/novel" --> K[NovelController.create];
        K -- "Success" --> B;
        F -- "Invalid" --> L[Display Error Notice];
    end
Sources:
web/src/pages/ShortDramaPage.vue
controllers/novel.py
schemas/novel.py
```

Sources:
web/src/pages/ShortDramaPage.vue
controllers/novel.py
schemas/novel.py

## Short Drama Workspace Shell (`ShortDramaWorkspaceShell`)

The `ShortDramaWorkspaceShell` component provides a consistent layout and functionality for the various short drama creation pages (Agent, Manual, Storyboard, Video). It handles the project header, navigation between chapters/episodes, and provides slots for page-specific content.

### Features

*   **Project Header**: Displays project name, author, description, and cover image.
*   **Chapter Navigation**: Allows users to navigate between chapters/episodes.
*   **Immersive Mode**: A CSS class `is-immersive` can be applied to the shell, affecting the header's appearance [web/src/app-theme.css:26]().
*   **Theming**: The shell adapts to light/dark themes defined in `app-theme.css` [web/src/app-theme.css:1-171]().

Sources:
web/src/app-theme.css
web/src/components/ShortDramaWorkspaceShell.vue
web/src/components/ShortDramaWorkspaceShell.spec.ts

## Agent Mode Page (`ShortDramaAgentPage`)

The `ShortDramaAgentPage` is designed for AI-driven project creation. It displays the results of project analysis, including key characters, story outline, and chapter breakdown. Users can review and edit these AI-generated details.

### Data Flow and Features

The page loads project metadata and analysis tasks from the backend. It uses `usePagedChapters` to efficiently load chapters.

**Key Data:**
*   `project`: Stores basic project metadata [web/src/pages/ShortDramaAgentPage.vue:98]().
*   `novel`: Full novel details loaded from the API [web/src/pages/ShortDramaAgentPage.vue:99]().
*   `analysisTask`: The AI task responsible for project analysis [web/src/pages/ShortDramaAgentPage.vue:106]().
*   `chapters`: A reactive list of chapters, managed by `usePagedChapters` [web/src/pages/ShortDramaAgentPage.vue:109]().
*   `chapterDetails`: Stores detailed information for each chapter [web/src/pages/ShortDramaAgentPage.vue:117]().
*   `chapterAssets`: Stores assets associated with each chapter [web/src/pages/ShortDramaAgentPage.vue:118]().
*   `projectDraft`, `chapterDrafts`: Used for editing AI-generated content [web/src/pages/ShortDramaAgentPage.vue:123,128]().

**Core Functionality:**
1.  **Project and Analysis Loading**:
    *   Fetches `novelMeta` from `/api/novel/{projectId}/meta` [web/src/pages/ShortDramaAgentPage.vue:59-74]().
    *   Fetches `novelAnalysis` from `/api/novel/{projectId}/analysis` [web/src/pages/ShortDramaAgentPage.vue:83-96]().
    *   Loads storyboard strategies from `/api/config/storyboard-strategies` [web/src/pages/ShortDramaAgentPage.vue:75-82]().
2.  **Chapter Management**:
    *   `usePagedChapters`: A composable for loading chapters in pages, ensuring efficient data retrieval [web/src/shared/pagedChapters.ts]().
    *   `loadMoreChapters()`: Fetches additional chapters when needed [web/src/pages/ShortDramaAgentPage.vue:113]().
    *   `ensureChapter()`: Guarantees a specific chapter's details are loaded [web/src/pages/ShortDramaAgentPage.vue:115]().
3.  **AI Analysis Review and Editing**:
    *   `analysisResult`: Computed property to extract analysis data from `analysisTask` [web/src/pages/ShortDramaAgentPage.vue:132-134]().
    *   `projectView`: Creates a draft of the project analysis for display and editing [web/src/pages/ShortDramaAgentPage.vue:135-140]().
    *   Users can edit project details (name, tags, story outline, etc.) and chapter content. Changes are stored in `projectDraft` and `chapterDrafts`.
    *   `saveEdits()`: Submits changes to the backend via `api.novel.patch()` and `api.chapter.patch()` [web/src/pages/ShortDramaAgentPage.vue:500-529]().
4.  **Asset Display**: Displays assets (characters, scenes) relevant to the selected chapter, fetched via `api.assets()` [web/src/pages/ShortDramaAgentPage.vue:113-139]().
    *   `selectedEpisodeCharacters`: Computed property to show characters for the active episode [web/src/pages/ShortDramaAgentPage.vue:173-180]().

```mermaid
graph TD
    A[ShortDramaAgentPage] --> B[Load Project Meta (api.novelMeta)];
    A --> C[Load Storyboard Strategies (api.storyboardStrategies)];
    A --> D[Load Latest Analysis Task (api.novelAnalysis)];
    A --> E[Load Paged Chapters (usePagedChapters)];

    D -- "Analysis Task Completed" --> F[Extract AnalysisResult];
    F --> G[Create ProjectAnalysisDraft (projectView)];
    G --> H[Display Project Details & Characters];
    E --> I[Display Chapters];
    I -- "Select Chapter" --> J[Load Chapter Details & Assets (api.chapter, api.assets)];
    J --> K[Display Chapter Content & Assets];

    H -- "Edit Project Details" --> L[Update projectDraft];
    K -- "Edit Chapter Content" --> M[Update chapterDrafts];
    L & M -- "Save Edits" --> N[Patch Novel/Chapter (api.novel.patch, api.chapter.patch)];

    subgraph "Backend Interactions"
        api.novelMeta["GET /api/novel/{id}/meta"]
        api.novelAnalysis["GET /api/novel/{id}/analysis"]
        api.storyboardStrategies["GET /api/config/storyboard-strategies"]
        api.chaptersPage["GET /api/chapter"]
        api.chapter["GET /api/chapter/{id}"]
        api.assets["GET /api/asset"]
        api.novel.patch["PATCH /api/novel/{id}"]
        api.chapter.patch["PATCH /api/chapter/{id}"]
    end
Sources:
web/src/pages/ShortDramaAgentPage.vue
web/src/shared/pagedChapters.ts
web/src/pages/ShortDramaAgentChapterAssets.spec.ts
api/novel.py
controllers/novel.py
```

Sources:
web/src/pages/ShortDramaAgentPage.vue
web/src/shared/pagedChapters.ts
web/src/pages/ShortDramaAgentChapterAssets.spec.ts
api/novel.py
controllers/novel.py

## Manual Mode Page (`ShortDramaManualPage`)

The `ShortDramaManualPage` provides a more hands-on approach to project creation, focusing on asset management and generation. Users can view, create, edit, and batch-generate assets (characters, scenes, props) for their project.

### Data Flow and Features

This page primarily deals with `Asset` objects. It uses `api.assets()` to fetch assets and provides dialogs for creating and batch-generating them.

**Key Data:**
*   `project`: Stores basic project metadata [web/src/pages/ShortDramaManualPage.vue:70]().
*   `chapters`: List of chapters for the project [web/src/pages/ShortDramaManualPage.vue:71]().
*   `assets`: The main list of assets for the project [web/src/pages/ShortDramaManualPage.vue:73]().
*   `activeTab`: Controls which type of assets (character, scene, prop) is currently displayed [web/src/pages/ShortDramaManualPage.vue:74]().
*   `assetScope`: Toggles between "project" and "chapter" scope for assets [web/src/pages/ShortDramaManualPage.vue:75]().
*   `extractionTask`: Tracks the status of asset extraction tasks [web/src/pages/ShortDramaManualPage.vue:86]().

**Core Functionality:**
1.  **Project and Chapter Loading**:
    *   Loads project metadata using `api.novelMeta()` [web/src/pages/ShortDramaManualPage.vue:200-215]().
    *   Loads chapters using `api.chapters()` [web/src/pages/ShortDramaManualPage.vue:216-229]().
2.  **Asset Management**:
    *   `loadAssets()`: Fetches assets based on `projectId` and `assetScope` (optionally `selectedChapterId`) using `api.assets()` [web/src/pages/ShortDramaManualPage.vue:231-249]().
    *   `visibleAssets`: Computed property to filter assets by `activeTab` (e.g., `AssetTypeEnum.PERSON`, `AssetTypeEnum.SCENE`, `AssetTypeEnum.ITEM`) [web/src/pages/ShortDramaManualPage.vue:112]().
    *   **Asset Creation**: `AssetCreateDialog` is used to create new assets.
        *   `showAssetDialog`: Controls visibility of the dialog [web/src/pages/ShortDramaManualPage.vue:79]().
        *   `editingAsset`, `editingVariantId`: Used when editing an existing asset or variant [web/src/pages/ShortDramaManualPage.vue:80-81]().
    *   **Asset Batch Generation**: `AssetBatchGenerateDialog` allows generating multiple asset images.
        *   `showBatchDialog`: Controls visibility of the dialog [web/src/pages/ShortDramaManualPage.vue:84]().
        *   `batchGenerating`: Flag to indicate if batch generation is in progress [web/src/pages/ShortDramaManualPage.vue:85]().
        *   The dialog allows selecting assets, choosing an image generation model, and configuring parameters like clarity and aspect ratio [web/src/components/AssetBatchGenerateDialog.vue:1-266]().
        *   `eligibleAssets`: Computed property to filter assets that are eligible for batch generation (i.e., no `main_image` and not currently generating) [web/src/components/AssetBatchGenerateDialog.vue:47]().
        *   `estimateImageCost()`: Calculates the estimated cost for batch generation [web/src/components/AssetBatchGenerateDialog.vue:50-54]().
    *   **Asset Merging (Drag and Drop)**: Allows merging assets by dragging one onto another.
        *   `draggingAssetId`, `mergeHoverTargetId`, `mergeArmedTargetId`: State variables for drag-and-drop functionality [web/src/pages/ShortDramaManualPage.vue:91-93]().
        *   `mergeAssets()`: Handles the API call to merge assets [web/src/pages/ShortDramaManualPage.vue:600-624]().
3.  **Extraction Task**:
    *   `submitExtraction()`: Initiates an asset extraction task for the current chapter via `api.extractChapter()` [web/src/pages/ShortDramaManualPage.vue:400-419]().
    *   `extractionTaskActive`, `extractionBusy`, `extractionStatusVisible`, `extractionStatusText`, `extractionStatusMessage`: Computed properties to display the status of the extraction task [web/src/pages/ShortDramaManualPage.vue:148-173]().
    *   The page polls for the status of the extraction task using `pollExtractionTask()` [web/src/pages/ShortDramaManualPage.vue:421-460]().

```mermaid
graph TD
    A[ShortDramaManualPage] --> B[Load Project Meta (api.novelMeta)];
    A --> C[Load Chapters (api.chapters)];
    A --> D[Load Assets (api.assets)];

    D -- "Filter by Active Tab & Scope" --> E[Display Asset Cards];

    E -- "Click 'Create Asset'" --> F[Show AssetCreateDialog];
    F -- "Save New Asset" --> G[api.createAsset];

    E -- "Click 'Batch Generate'" --> H[Show AssetBatchGenerateDialog];
    H -- "Select Assets & Model" --> I[Estimate Cost];
    I -- "Generate" --> J[api.generateAsset (batch)];

    E -- "Drag Asset" --> K[Dragging State];
    K -- "Drop on Target" --> L[Merge Assets (api.mergeAssets)];

    C -- "Select Chapter" --> M[Submit Extraction (api.extractChapter)];
    M --> N[Poll Extraction Task Status (api.task)];
    N -- "Update Status" --> O[Display Extraction Status];

    subgraph "Backend Interactions"
        api.novelMeta["GET /api/novel/{id}/meta"]
        api.chapters["GET /api/chapter"]
        api.assets["GET /api/asset"]
        api.createAsset["POST /api/asset"]
        api.generateAsset["POST /api/asset/{id}/generate"]
        api.mergeAssets["POST /api/asset/{id}/merge"]
        api.extractChapter["POST /api/chapter/{id}/extract"]
        api.task["GET /api/task/{id}"]
    end
Sources:
web/src/pages/ShortDramaManualPage.vue
web/src/components/AssetBatchGenerateDialog.vue
web/src/pages/ShortDramaManualAssetScope.spec.ts
```

Sources:
web/src/pages/ShortDramaManualPage.vue
web/src/components/AssetBatchGenerateDialog.vue
web/src/pages/ShortDramaManualAssetScope.spec.ts

## Video Review Page (`ShortDramaVideoPage`)

The `ShortDramaVideoPage` allows users to review the generated videos for a specific chapter. It provides a video player, a timeline view of scenes, and controls for playback.

### Data Flow and Features

The page fetches chapter, scene, and video data to construct a playable timeline.

**Key Data:**
*   `project`: Stores basic project metadata [web/src/pages/ShortDramaVideoPage.vue:47]().
*   `chapters`: List of chapters for the project [web/src/pages/ShortDramaVideoPage.vue:48]().
*   `activeChapter`: The currently selected chapter [web/src/pages/ShortDramaVideoPage.vue:49]().
*   `scenes`: Scenes belonging to the `activeChapter` [web/src/pages/ShortDramaVideoPage.vue:50]().
*   `videos`: Video results associated with scenes [web/src/pages/ShortDramaVideoPage.vue:51]().
*   `timelineItems`: Computed property that builds a timeline of video clips from scenes and videos [web/src/pages/ShortDramaVideoPage.vue:70]().
*   `gapPlaybackClock`: Manages playback across multiple video clips in the timeline [web/src/pages/ShortDramaVideoPage.vue:91-94]().

**Core Functionality:**
1.  **Data Loading**:
    *   `load()`: Fetches project details and all chapters [web/src/pages/ShortDramaVideoPage.vue:168-171]().
    *   `loadChapter()`: Fetches scenes and video results for a specific chapter using `api.workbenchBootstrap()` [web/src/pages/ShortDramaVideoPage.vue:143-166]().
2.  **Video Playback**:
    *   Uses an HTML `<video>` element (`player`) to play individual scene videos.
    *   `gapPlaybackClock`: Orchestrates seamless playback by switching videos and managing `clipCurrentTime` [web/src/pages/ShortDramaVideoPage.vue:91-94]().
    *   `play()`, `pause()`, `advanceTimeline()`: Control video playback and navigation [web/src/pages/ShortDramaVideoPage.vue:200-209, 211-220, 222-237]().
3.  **Timeline Visualization**:
    *   `timelineItems`: Represents each scene as a segment in the timeline, indicating its state (completed, generating, failed) and video URL [web/src/pages/ShortDramaVideoPage.vue:70]().
    *   `timelinePixelsPerSecond`, `timelineContentWidth`, `timelineRulerTicks`: Computed properties to render the visual timeline [web/src/pages/ShortDramaVideoPage.vue:76-81]().
    *   `setTimelineScale()`: Allows zooming in/out of the timeline [web/src/pages/ShortDramaVideoPage.vue:125-127]().
    *   `revealPlayhead()`: Scrolls the timeline to keep the playhead visible [web/src/pages/ShortDramaVideoPage.vue:129-141]().
4.  **Video Download**: `downloadChapterVideo()` allows downloading the merged video for the chapter [web/src/pages/ShortDramaVideoPage.vue:249-260]().

```mermaid
graph TD
    A[ShortDramaVideoPage] --> B[Load Project & Chapters (api.novelMeta, api.chapters)];
    B -- "Select Chapter" --> C[Load Chapter Scenes & Videos (api.workbenchBootstrap)];

    C --> D[Build ChapterVideoTimeline (timelineItems)];
    D --> E[Render Video Player];
    D --> F[Render Timeline View];

    E -- "Play/Pause" --> G[gapPlaybackClock.play/pause];
    G -- "Clip End" --> H[Advance Timeline (gapPlaybackClock.advance)];
    H --> I[Load Next Video into Player];

    F -- "Zoom Timeline" --> J[setTimelineScale];
    F -- "Seek on Timeline" --> K[Update activeSceneId & clipCurrentTime];

    E -- "Download Chapter Video" --> L[downloadChapterVideo];

    subgraph "Backend Interactions"
        api.novelMeta["GET /api/novel/{id}/meta"]
        api.chapters["GET /api/chapter"]
        api.workbenchBootstrap["GET /api/workbench/{projectId}/{chapterId}/bootstrap"]
        api.chapterVideoDownload["GET /api/chapter/{id}/video/download"]
    end
Sources:
web/src/pages/ShortDramaVideoPage.vue
web/src/shared/chapterVideoTimeline.ts
```

Sources:
web/src/pages/ShortDramaVideoPage.vue
web/src/shared/chapterVideoTimeline.ts

---

# Page: Storyboard Workspace

# Storyboard Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- controllers/scene.py
- services/ai_task_executor.py
- test/test_services/test_ai_task_executor_boot.py
- web/src/components/ShortDramaBatchVideoDialog.spec.ts
- web/src/components/ShortDramaBatchVideoDialog.vue
- web/src/components/VideoGenerationErrorState.spec.ts
- web/src/components/VideoGenerationErrorState.vue
- web/src/pages/ShortDramaStoryboardPage.vue
- web/src/pages/ShortDramaStoryboardVoicePicker.spec.ts
- web/src/shared/manualSceneSequence.test.ts
- web/src/shared/manualSceneSequence.ts
- web/src/shared/modelPricing.test.ts
- web/src/shared/modelPricing.ts
- web/src/shared/videoGenerationError.spec.ts
- web/src/shared/videoGenerationError.ts
- web/src/shared/videoGenerationQueue.spec.ts
- web/src/shared/videoGenerationQueue.ts

</details>



The Storyboard Workspace, implemented in `web/src/pages/ShortDramaStoryboardPage.vue`(), is the central hub for users to manage and refine the scenes of their short drama projects. This page orchestrates the loading and saving of chapter and scene data, provides tools for asset selection and variant picking, facilitates video generation, and ensures task persistence across user sessions.

This is a PARENT page. For detailed information on specific components and functionalities within the Storyboard Workspace, please refer to the following child pages:
- [Scene Prompt Editor & Mentions](#4.3.1)
- [Asset Components & Dialogs](#4.3.2)

## Core Functionality

The `ShortDramaStoryboardPage`() component is responsible for:
- **Chapter and Scene Loading**: Dynamically loading chapters and their associated scenes for a given project.
- **Debounced Scene Saves**: Implementing efficient saving mechanisms for scene edits to prevent excessive API calls.
- **Asset Variant Pickers**: Providing user interfaces for selecting and managing asset variants within scenes.
- **Video Generation and Batch Queue**: Initiating single or batch video generation tasks and managing their status.
- **Task Persistence**: Ensuring that ongoing tasks, such as storyboard generation, are persisted and can be resumed across page refreshes.

## Architecture Overview

The Storyboard Workspace interacts with various backend services and frontend components to deliver its functionality.

```mermaid
graph TD
    A[ShortDramaStoryboardPage.vue] --> B{API Calls}
    B -- "GET /api/projects/{projectId}/chapters" --> C[ChapterController]
    B -- "GET /api/chapters/{chapterId}/scenes" --> D[SceneController]
    B -- "PATCH /api/scenes/{sceneId}" --> D
    B -- "POST /api/chapters/{chapterId}/storyboard/generate" --> D
    B -- "POST /api/scenes/{sceneId}/video/generate" --> E[VideoController]
    B -- "GET /api/ai_tasks/{taskId}" --> F[AiTaskExecutor]

    A --> G[ScenePromptEditor.vue]
    A --> H[SceneAssetVariantPicker.vue]
    A --> I[AssetCreateDialog.vue]
    A --> J[ShortDramaBatchVideoDialog.vue]
    A --> K[ShortDramaWorkspaceShell.vue]

    D -- "Creates AiTask" --> F
    F -- "Executes StoryboardTaskHandler" --> L[services/storyboard/strategies]
    E -- "Creates AiTask" --> F
    F -- "Executes VideoTaskHandler" --> M[services/video/providers]

    G -- "Mentions" --> N[shared/scenePromptReferences.ts]
    H -- "Asset Variants" --> O[types.ts]
    I -- "Asset Creation" --> P[AssetController]
    J -- "Batch Video Request" --> Q[shared/videoGenerationQueue.ts]
    J -- "Cost Estimation" --> R[shared/modelPricing.ts]

    subgraph Frontend (Vue.js)
        A
        G
        H
        I
        J
        K
        N
        O
        Q
        R
    end

    subgraph Backend (FastAPI)
        C
        D
        E
        F
        L
        M
        P
    end
```
**Diagram: Storyboard Workspace High-Level Interaction**

Sources:
- `web/src/pages/ShortDramaStoryboardPage.vue`()
- `controllers/scene.py`()
- `services/ai_task_executor.py`()
- `web/src/components/ShortDramaBatchVideoDialog.vue`()
- `web/src/shared/modelPricing.ts`()

## Chapter and Scene Management

The workspace loads project data, including chapters and scenes, using API calls to the backend controllers. The `projectId` is extracted from the route parameters [web/src/pages/ShortDramaStoryboardPage.vue:114](). Chapters are fetched and managed, with `activeChapterId` and `activeChapter` tracking the currently selected chapter [web/src/pages/ShortDramaStoryboardPage.vue:117-118](). Scenes are loaded and displayed, with `scenes` holding the list of `Scene` objects [web/src/pages/ShortDramaStoryboardPage.vue:120]().

Scene modifications, such as updating descriptions or prompts, are handled by `SceneController` on the backend [controllers/scene.py:72-110](). The `_normalize_scene_metadata` function [controllers/scene.py:23-36]() ensures that URLs for first/last frames and reference media are converted to OSS keys before saving to prevent expiration issues.

## Debounced Scene Saves

To optimize performance and reduce server load, scene changes are saved with a debounce mechanism. This means that updates to a scene's properties, such as its prompt or duration, are not immediately sent to the server. Instead, they are buffered, and the save operation is triggered only after a short delay, or when the user stops typing/editing. This prevents a flood of API requests during rapid editing.

## Asset Variant Pickers

The workspace integrates `SceneAssetVariantPicker` [web/src/pages/ShortDramaStoryboardPage.vue:33]() to allow users to select specific variants for assets within a scene. This component enables detailed customization of how assets appear in the generated video. For more information, see [Asset Components & Dialogs](#4.3.2).

## Video Generation and Batch Queue

Users can initiate video generation for individual scenes or multiple scenes in a batch. The `ShortDramaBatchVideoDialog` component [web/src/pages/ShortDramaStoryboardPage.vue:38]() facilitates batch video generation, allowing users to select scenes, choose video models, and configure resolution and aspect ratio.

The `estimateVideoCost` function [web/src/shared/modelPricing.ts:42]() calculates the estimated cost of video generation based on the selected model, resolution, duration, and input media. This provides users with transparency regarding potential expenses.

Errors during video generation are handled by `VideoGenerationErrorState` [web/src/components/VideoGenerationErrorState.vue:6](), which uses `formatVideoGenerationError` [web/src/shared/videoGenerationError.ts:38]() to parse and display user-friendly error messages, including suggestions for resolution.

```mermaid
graph TD
    A[User initiates Video Generation] --> B{ShortDramaBatchVideoDialog.vue}
    B -- "Selects Scenes, Model, Resolution" --> C[BatchVideoGenerationRequest]
    C -- "Calculates Cost" --> D[estimateVideoCost]
    D -- "ModelPricing" --> E[types.ts]
    B -- "Emits 'generate'" --> F[ShortDramaStoryboardPage.vue]
    F -- "Calls API: POST /api/scenes/{sceneId}/video/generate" --> G[VideoController]
    G -- "Submits AiTask" --> H[AiTaskExecutor]
    H -- "Executes VideoTaskHandler" --> I[Video Generation Providers]
    I -- "Returns VideoResult" --> G
    G -- "Updates Scene/Video Status" --> F
    F -- "Displays Errors" --> J[VideoGenerationErrorState.vue]
    J -- "Formats Error" --> K[formatVideoGenerationError]
```
**Diagram: Video Generation Workflow**

Sources:
- `web/src/pages/ShortDramaStoryboardPage.vue`()
- `web/src/components/ShortDramaBatchVideoDialog.vue`()
- `web/src/shared/modelPricing.ts`()
- `web/src/shared/videoGenerationError.ts`()
- `web/src/components/VideoGenerationErrorState.vue`()
- `controllers/scene.py`()
- `services/ai_task_executor.py`()

## Task Persistence Across Refresh

The workspace ensures that ongoing AI tasks, particularly storyboard generation, persist across page refreshes. This is achieved by storing task IDs in `sessionStorage` [web/src/pages/ShortDramaStoryboardPage.vue:151-153]() and polling their status. The `pollingStoryboardTaskIds` set [web/src/pages/ShortDramaStoryboardPage.vue:150]() tracks tasks that are actively being polled.

The backend's `AiTaskExecutor` [services/ai_task_executor.py:57]() is responsible for managing AI tasks, including cleanup of stale tasks [services/ai_task_executor.py:78-102]() and submitting new tasks [services/ai_task_executor.py:104-134](). This ensures that even if a user refreshes the page, the backend continues to process the task, and the frontend can reconnect and display the updated status.

```mermaid
graph TD
    A[User initiates Storyboard Generation] --> B[ShortDramaStoryboardPage.vue]
    B -- "Calls API: POST /api/chapters/{chapterId}/storyboard/generate" --> C[SceneController.generate]
    C -- "Submits AiTask (type: storyboard)" --> D[AiTaskExecutor.submit]
    D -- "Returns AiTask ID" --> B
    B -- "Stores Task ID in sessionStorage" --> E[Browser SessionStorage]
    B -- "Starts Polling AiTask Status" --> F[AiTaskExecutor.run]
    F -- "Executes StoryboardTaskHandler" --> G[services/storyboard/strategies]

    H[Page Refresh/Navigation] --> B
    B -- "Reads Task ID from sessionStorage" --> E
    B -- "Resumes Polling AiTask Status" --> F
    F -- "Updates UI with Task Status" --> B
```
**Diagram: Storyboard Task Persistence**

Sources:
- `web/src/pages/ShortDramaStoryboardPage.vue`()
- `controllers/scene.py`()
- `services/ai_task_executor.py`()

---

# Page: Scene Prompt Editor & Mentions

# Scene Prompt Editor & Mentions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/components/ScenePromptEditor.spec.ts
- web/src/components/ScenePromptEditor.vue
- web/src/components/ScenePromptFocusDialog.spec.ts
- web/src/components/ScenePromptFocusDialog.vue
- web/src/components/SceneReferenceMediaBar.spec.ts
- web/src/components/SceneReferenceMediaBar.vue
- web/src/shared/scenePromptReferences.spec.ts
- web/src/shared/scenePromptReferences.ts

</details>



This page details the implementation of the `ScenePromptEditor` rich-text editor, its support for various mention kinds and a mention picker, the `ScenePromptFocusDialog` for an expanded editing experience, and the parsing logic for `scenePromptReferences` to order video input references.

## Scene Prompt Editor (`ScenePromptEditor.vue`)

The `ScenePromptEditor` component provides a rich-text editing experience for scene prompts, allowing users to embed interactive "mentions" for various entities like characters, scenes, items, images, videos, audio, and duration. It's built as a `contenteditable` div, where mentions are rendered as custom `<span>` elements.

### Mention Kinds and Data Structure

Mentions are represented by the `ScenePromptMentionOption` interface [web/src/components/ScenePromptEditor.vue:12-24](), which defines properties such as `id`, `kind`, `label`, `syntax`, `group`, and optional `previewUrl`, `audioUrl`, `thumbnailUrl`, `fallbackUrl`, and `description`. The `kind` property [web/src/components/ScenePromptEditor.vue:10]() can be one of `'person'`, `'scene'`, `'item'`, `'image'`, `'video'`, `'audio'`, or `'duration'`.

The `iconFor` function [web/src/components/ScenePromptEditor.vue:89-96]() maps each `kind` to an appropriate Lucide icon for visual representation within the editor.

### Rendering Mentions

When a mention is inserted or the editor content is initialized, the `createMentionNode` function [web/src/components/ScenePromptEditor.vue:107-162]() is responsible for creating the interactive `<span>` element. This element has `contentEditable='false'` to prevent direct editing of the mention token itself. It also includes `data-mentionId`, `data-mentionKind`, and `data-syntax` attributes for programmatic identification and manipulation.

For specific mention kinds:
*   **Duration**: An icon (`Clock3`) is rendered inside the mention [web/src/components/ScenePromptEditor.vue:124-130]().
*   **Audio**: An icon (`Volume2` or `Pause`) is rendered, and the mention can be toggled to play/pause audio [web/src/components/ScenePromptEditor.vue:131-137]().
*   **Image/Video**: If `thumbnailUrl` or `previewUrl` is available, an `<img>` or `<video>` element is embedded within the mention [web/src/components/ScenePromptEditor.vue:139-156](). The `fallbackImage` utility [web/src/components/ScenePromptEditor.vue:153]() is used to handle broken image links.

### Mention Picker

The editor supports a mention picker that appears when the user types `@`.
*   `menuOpen` [web/src/components/ScenePromptEditor.vue:43]() controls the visibility of the picker.
*   `query` [web/src/components/ScenePromptEditor.vue:44]() stores the text typed after `@` to filter options.
*   `filteredOptions` [web/src/components/ScenePromptEditor.vue:62-67]() and `groupedOptions` [web/src/components/ScenePromptEditor.vue:69-77]() compute the available options based on the current query.
*   Navigation within the picker is handled by keyboard events (ArrowUp, ArrowDown, Enter) [web/src/components/ScenePromptEditor.vue:400-419]().
*   When an option is selected, `insertMention` [web/src/components/ScenePromptEditor.vue:421-434]() replaces the `@query` text with the corresponding mention node.

### Hover Previews

In `focusMode`, the editor provides hover previews for image and video mentions.
*   `hoverPreviewOption` [web/src/components/ScenePromptEditor.vue:50]() and `hoverPreviewPosition` [web/src/components/ScenePromptEditor.vue:51]() manage the state and position of the preview.
*   The `handleMentionPointerOver` and `handleMentionPointerOut` functions [web/src/components/ScenePromptEditor.vue:500-527]() trigger the display and hiding of the preview.
*   The `ScenePromptEditor.spec.ts` [web/src/components/ScenePromptEditor.spec.ts:86-162]() includes tests for hover preview behavior, including positioning logic.

### Duration Editor

A special mention kind is `duration`. When a duration mention is clicked, a small input field appears to allow the user to modify the duration value.
*   `durationEditorOpen` [web/src/components/ScenePromptEditor.vue:54]() and `durationValue` [web/src/components/ScenePromptEditor.vue:55]() manage the state of this editor.
*   The `DURATION_MENTION_PATTERN` regex [web/src/components/ScenePromptEditor.vue:60]() is used to parse and update duration values within the prompt string.
*   `updateDurationMention` [web/src/components/ScenePromptEditor.vue:600-619]() handles the logic for updating the mention's syntax.

### Audio Playback

Audio mentions can be played directly within the editor.
*   `playingAudioMentionId` [web/src/components/ScenePromptEditor.vue:57]() tracks the currently playing audio.
*   `toggleAudioMention` [web/src/components/ScenePromptEditor.vue:530-556]() handles playing and pausing audio, updating the mention's icon accordingly.

### Data Flow

The `ScenePromptEditor` is a controlled component, receiving `modelValue` as its content and emitting `update:modelValue` for changes. The internal `contenteditable` div's `input` event is debounced to update the `modelValue` [web/src/components/ScenePromptEditor.vue:360-363]().

```mermaid
graph TD
    A[Parent Component] -->|modelValue| B(ScenePromptEditor.vue)
    B -->|@input event (debounced)| C{updateContent}
    C -->|update:modelValue| A
    B -->|User types '@'| D{showMentionPicker}
    D --> E[filteredOptions]
    E --> F[groupedOptions]
    F --> G[Mention Picker UI]
    G -->|Select Option| H{insertMention}
    H --> C
    B -->|User clicks mention| I{handleMentionClick}
    I --> J{Open Lightbox / Play Audio / Open Duration Editor}
    J --> K[Lightbox / Audio Player / Duration Editor UI]
    K -->|User interaction| C
```
**Diagram 1: Scene Prompt Editor Data Flow**
Sources:
* [web/src/components/ScenePromptEditor.vue:38-40]()
* [web/src/components/ScenePromptEditor.vue:62-77]()
* [web/src/components/ScenePromptEditor.vue:360-363]()
* [web/src/components/ScenePromptEditor.vue:400-419]()
* [web/src/components/ScenePromptEditor.vue:421-434]()
* [web/src/components/ScenePromptEditor.vue:500-527]()
* [web/src/components/ScenePromptEditor.vue:530-556]()
* [web/src/components/ScenePromptEditor.vue:600-619]()

## Scene Prompt Focus Dialog (`ScenePromptFocusDialog.vue`)

The `ScenePromptFocusDialog` provides an enlarged, focused editing experience for a single scene prompt. It wraps the `ScenePromptEditor` component.

### Purpose and Accessibility

This dialog is designed to offer a distraction-free environment for editing lengthy prompts. It implements standard accessibility practices for modal dialogs:
*   `aria-modal="true"` [web/src/components/ScenePromptFocusDialog.vue:146]() and `role="dialog"` [web/src/components/ScenePromptFocusDialog.vue:146]().
*   Traps keyboard focus within the dialog using `focusableElements` [web/src/components/ScenePromptFocusDialog.vue:34-44]() and `handleKeydown` [web/src/components/ScenePromptFocusDialog.vue:73-96]() for Tab navigation.
*   Restores focus to the element that triggered the dialog upon closing [web/src/components/ScenePromptFocusDialog.vue:127]().
*   Prevents body scrolling when open by setting `document.body.style.overflow = 'hidden'` [web/src/components/ScenePromptFocusDialog.vue:119]().

### Closing Behavior

The dialog can be closed by:
*   Clicking the close button (`X` icon) [web/src/components/ScenePromptFocusDialog.vue:160]().
*   Pressing the `Escape` key. The `closeFromEscape` function [web/src/components/ScenePromptFocusDialog.vue:51-57]() handles this, including edge cases where Chrome might consume the keydown event [web/src/components/ScenePromptFocusDialog.spec.ts:97-113]().
*   Clicking outside the dialog on the backdrop [web/src/components/ScenePromptFocusDialog.vue:141]().
*   Losing focus from the dialog to an element outside of it, unless it's a pointer interaction within the dialog [web/src/components/ScenePromptFocusDialog.vue:63-71]().

### Integration with `ScenePromptEditor`

The `ScenePromptFocusDialog` renders an instance of `ScenePromptEditor` [web/src/components/ScenePromptFocusDialog.vue:164-170]() with the `focus-mode` prop enabled. This enables additional features in the editor, such as hover previews for mentions.

```mermaid
graph TD
    A[Storyboard Page] -->|open, modelValue, options| B(ScenePromptFocusDialog.vue)
    B --> C(ScenePromptEditor.vue)
    C -->|update:modelValue| B
    B -->|close event| A
    subgraph ScenePromptFocusDialog
        B -- "Traps focus, disables scroll" --> D[Document Body]
        B -- "Handles Esc key" --> E[Keyboard Events]
        B -- "Restores focus on close" --> F[Previous Active Element]
    end
```
**Diagram 2: Scene Prompt Focus Dialog Interaction**
Sources:
* [web/src/components/ScenePromptFocusDialog.vue:113-129]()
* [web/src/components/ScenePromptFocusDialog.vue:34-44]()
* [web/src/components/ScenePromptFocusDialog.vue:73-96]()
* [web/src/components/ScenePromptFocusDialog.vue:51-57]()
* [web/src/components/ScenePromptFocusDialog.vue:63-71]()
* [web/src/components/ScenePromptFocusDialog.vue:164-170]()

## Scene Prompt References Parsing and Video Input Reference Ordering

The `web/src/shared/scenePromptReferences.ts` utility file is crucial for extracting and ordering references from a scene prompt, particularly for video generation. It defines how mentions are parsed and how image and video references are prepared for the video generation API.

### Mention Syntax

The primary pattern for parsing mentions is `BRACED_ASSET_MENTION_PATTERN` [web/src/shared/scenePromptReferences.ts:5](), which matches `@{[anything]}`. This allows for flexible mention syntax.

For video reference media, `videoReferenceMentionSyntax` [web/src/shared/scenePromptReferences.ts:14-17]() generates the specific syntax `@{label:encoded_url}`. This ensures that even if the actual URL changes (e.g., signed OSS URLs), the stable `mention_url` can be used for identification.

### Referenced Video Media

The `referencedVideoMedia` function [web/src/shared/scenePromptReferences.ts:19-26]() identifies which `VideoReferenceMedia` items (uploaded images or videos) are explicitly mentioned in the prompt. It uses the `videoReferenceMentionSyntax` to check for inclusion in the prompt string. This is important for ensuring only relevant uploaded media are sent to the video generation service.

### Building Video Input Image References

The `buildVideoInputImageReferences` function [web/src/shared/scenePromptReferences.ts:33-106]() is responsible for creating an ordered list of image references (`VideoInputImageReference[]`) that will be sent to the video generation provider. The ordering is critical for providers that expect references in a specific sequence.

The process involves:
1.  **Collecting Asset Mentions**: It first identifies all asset mentions (e.g., characters, items) from the `assets` array, mapping their `mentionNames` to `VideoInputAssetImageSource` objects [web/src/shared/scenePromptReferences.ts:38-41]().
2.  **Finding Occurrences in Prompt**: It then scans the `prompt` for both braced mentions (`@{...}`) and legacy unbraced mentions (`@name`) to find their first occurrences [web/src/shared/scenePromptReferences.ts:45-64]().
3.  **Ordering Assets**: The identified asset sources are then ordered based on their first appearance in the prompt [web/src/shared/scenePromptReferences.ts:65-70]().
4.  **Constructing References**: For each ordered asset, its `imageUrls` are added to the `references` array. Each image gets a `number` (1-indexed), `url`, `label`, `source` ('asset'), `assetId`, and `assetImageIndex` [web/src/shared/scenePromptReferences.ts:72-86]().
5.  **Adding Uploaded Images**: Finally, explicitly referenced uploaded images (filtered by `referencedVideoMedia`) are appended to the `references` array, also with a `number`, `url`, `label`, `source` ('upload'), and `mediaIndex` [web/src/shared/scenePromptReferences.ts:88-103]().

This ensures that asset images mentioned first in the prompt are prioritized, followed by explicitly referenced uploaded images.

```mermaid
graph TD
    A[Scene Prompt String] -->|BRACED_ASSET_MENTION_PATTERN| B{Parse Mentions}
    B --> C[Asset Mentions (e.g., @{Character})]
    B --> D[Uploaded Media Mentions (e.g., @{视频:encoded_url})]

    E[Available Assets (VideoInputAssetImageSource[])] --> F{Map mentionNames to Assets}
    G[Uploaded Media (VideoReferenceMedia[])] --> H{Filter referencedVideoMedia}

    C & F --> I{Order Assets by first appearance in Prompt}
    D & H --> J{Append explicitly referenced Uploaded Images}

    I & J --> K[VideoInputImageReference[] (Ordered for API)]
```
**Diagram 3: Scene Prompt Reference Parsing and Ordering**
Sources:
* [web/src/shared/scenePromptReferences.ts:5]()
* [web/src/shared/scenePromptReferences.ts:14-17]()
* [web/src/shared/scenePromptReferences.ts:19-26]()
* [web/src/shared/scenePromptReferences.ts:33-106]()
* [web/src/shared/scenePromptReferences.spec.ts:26-39]()

### Scene Reference Media Bar (`SceneReferenceMediaBar.vue`)

The `SceneReferenceMediaBar` component [web/src/components/SceneReferenceMediaBar.vue]() displays and manages uploaded reference media (images and videos) for a scene. It shows counts of images and videos against model capabilities and allows users to upload new media or remove existing ones.

*   It uses `VideoGenerationModel` capabilities to determine allowed file types and maximum counts/durations [web/src/components/SceneReferenceMediaBar.vue:32-37]().
*   `assetImageCount` [web/src/components/SceneReferenceMediaBar.vue:117]() is passed in to account for images derived from project assets, which also count towards the total image limit.
*   Uploaded media are displayed with thumbnails, and images can be previewed in a lightbox [web/src/components/SceneReferenceMediaBar.vue:58-60]().
*   The component emits `upload` and `remove` events for parent components to handle media management [web/src/components/SceneReferenceMediaBar.vue:20-21]().
*   It highlights media that might have caused an error during generation using `highlightedMediaIndex` [web/src/components/SceneReferenceMediaBar.vue:108-118]().

Sources:
* [web/src/components/ScenePromptEditor.vue]()
* [web/src/components/ScenePromptFocusDialog.vue]()
* [web/src/components/ScenePromptFocusDialog.spec.ts]()
* [web/src/components/ScenePromptEditor.spec.ts]()
* [web/src/shared/scenePromptReferences.ts]()
* [web/src/shared/scenePromptReferences.spec.ts]()
* [web/src/components/SceneReferenceMediaBar.vue]()
* [web/src/components/SceneReferenceMediaBar.spec.ts]()

---

# Page: Asset Components & Dialogs

# Asset Components & Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- deploy/demo/README.md
- design-qa.md
- docs/superpowers/plans/2026-08-07-manual-asset-generation-consistency.md
- docs/superpowers/specs/2026-08-07-manual-asset-generation-consistency-design.md
- scripts/create_demo_snapshot.py
- services/extraction/persistence.py
- test/test_scripts/test_create_demo_snapshot.py
- test/test_services/test_extraction_persistence.py
- web/src/components/AssetCreateDialog.spec.ts
- web/src/components/AssetCreateDialog.vue
- web/src/components/AssetVariantStrip.spec.ts
- web/src/components/AssetVariantStrip.vue
- web/src/components/SceneAssetVariantPicker.spec.ts
- web/src/components/SceneAssetVariantPicker.vue
- web/src/features/workbench/nodes/WatermarkNode.vue
- web/src/pages/ShortDramaManualGenerationState.test.mjs
- web/src/pages/WorkflowPage.vue

</details>



This page details the frontend components and dialogs related to asset management within the NovelVids application. It covers the creation, selection, and editing of assets and their variants, focusing on the `AssetCreateDialog`, `AssetVariantStrip`, `SceneAssetVariantPicker`, batch generation dialogs, and annotation editing. These components are crucial for users to define and refine the visual and auditory elements of their short dramas.

## AssetCreateDialog

The `AssetCreateDialog` component (`web/src/components/AssetCreateDialog.vue`[]) is a versatile dialog used for creating and editing assets (characters, scenes, props). It supports three primary modes: AI generation, selection from a library, and direct upload.

### Modes of Operation

The dialog operates in one of three modes, determined by the `CreateMode` type: `'ai'`, `'library'`, or `'upload'` [web/src/components/AssetCreateDialog.vue:41-41]().

*   **AI Mode (`'ai'`)**: In this mode, users can generate asset images using AI models.
    *   Users provide a `canonical_name`, `description`, and `base_traits` for the asset [web/src/components/AssetCreateDialog.vue:105-107]().
    *   For character assets, `gender`, `age`, and `voice` can also be specified [web/src/components/AssetCreateDialog.vue:108-110]().
    *   Image generation parameters like `clarity`, `aspectRatio`, `outputFormat`, and `generationCount` are configurable [web/src/components/AssetCreateDialog.vue:112-112]().
    *   The `generateAsset` API endpoint is called to initiate the AI generation process [web/src/components/AssetCreateDialog.vue:1000-1000]().
    *   The dialog polls the `api.task` endpoint to monitor the generation status [web/src/components/AssetCreateDialog.vue:1001-1001]().
    *   Cost estimation for image generation is displayed using `estimateImageCost` [web/src/components/AssetCreateDialog.vue:35-35]().
*   **Library Mode (`'library'`)**: Users can select existing assets from a public or project-specific library.
    *   The `api.assetLibrary` endpoint is used to fetch available library items [web/src/components/AssetCreateDialog.vue:118-118, 121-121]().
    *   `LibraryItem` objects can represent either an `Asset` or a `DigitalHuman` [web/src/components/AssetCreateDialog.vue:42-42]().
    *   Users can search and filter library items [web/src/components/AssetCreateDialog.vue:120-120]().
*   **Upload Mode (`'upload'`)**: Allows users to upload an image directly to be used as the asset's main image.
    *   The `api.upload` endpoint handles file uploads [web/src/components/AssetCreateDialog.vue:1210-1210]().
    *   Uploaded images are previewed before saving [web/src/components/AssetCreateDialog.vue:122-123]().

### Data Flow and State Management

The dialog uses `ref` and `computed` properties for managing its internal state, such as `mode`, `name`, `description`, `prompt`, `gender`, `age`, `voice`, `imageParameters`, `referenceImages`, `pendingReferenceImages`, `generationHistory`, and `selectedVariant` [web/src/components/AssetCreateDialog.vue:104-150]().

The `AssetCreateDialog` interacts with the backend API through the `api` service [web/src/components/AssetCreateDialog.vue:33-33](). Key API calls include:
*   `api.imageGenerationModels()`: Fetches available AI image generation models [web/src/components/AssetCreateDialog.vue:400-400]().
*   `api.digitalHumans()`: Retrieves digital human assets for character creation [web/src/components/AssetCreateDialog.vue:401-401]().
*   `api.assetLibrary()`: Loads assets from the library [web/src/components/AssetCreateDialog.vue:402-402]().
*   `api.asset()`: Fetches details of an existing asset for editing [web/src/components/AssetCreateDialog.vue:403-403]().
*   `api.assetGenerationHistory()`: Retrieves the generation history for an asset [web/src/components/AssetCreateDialog.vue:404-404]().
*   `api.generateAsset()`: Initiates AI image generation [web/src/components/AssetCreateDialog.vue:1000-1000]().
*   `api.createAsset()` / `api.updateAsset()`: Saves new or updated asset information [web/src/components/AssetCreateDialog.vue:1060-1060, 1070-1070]().
*   `api.createAssetVariant()` / `api.updateAssetVariant()`: Manages asset variants [web/src/components/AssetCreateDialog.vue:1061-1061, 1071-1071]().
*   `api.upload()`: Handles file uploads for images [web/src/components/AssetCreateDialog.vue:1210-1210]().
*   `api.recordAssetImageEdit()`: Records image annotation edits [web/src/components/AssetCreateDialog.vue:1300-1300]().

### Asset Editing and Variants

When editing an existing asset, the dialog pre-populates fields with the asset's data [web/src/components/AssetCreateDialog.vue:500-500](). It also displays a `AssetVariantStrip` component to manage different versions or states of the asset.

#### AssetCreateDialog Workflow
```mermaid
graph TD
    A[User opens AssetCreateDialog] --> B{Mode Selection};
    B -- "AI Mode" --> C[Input Asset Details & Prompt];
    C --> D[Configure Image Generation Parameters];
    D --> E[Initiate AI Generation (api.generateAsset)];
    E --> F{Poll Task Status (api.task)};
    F -- "Completed" --> G[Display Generated Image];
    F -- "Failed" --> H[Display Error];
    B -- "Library Mode" --> I[Search & Select from Library (api.assetLibrary)];
    I --> J[Load Selected Asset Details];
    B -- "Upload Mode" --> K[Upload Image (api.upload)];
    K --> L[Preview Uploaded Image];
    G --> M[Save Asset (api.createAsset/updateAsset)];
    J --> M;
    L --> M;
    M --> N[Asset Created/Updated];
    N --> O[Close Dialog];
    subgraph "Variant Management"
        G --> P[Select/Edit Variant];
        P --> Q[Update Variant (api.updateAssetVariant)];
        Q --> N;
    end
```
Sources:
* `web/src/components/AssetCreateDialog.vue`
* `web/src/components/AssetCreateDialog.spec.ts`

## AssetVariantStrip

The `AssetVariantStrip` component (`web/src/components/AssetVariantStrip.vue`[]) displays and manages different variants of an asset. This is particularly useful for characters or scenes that might have multiple appearances or states (e.g., "injured Eren" or "night scene").

### Functionality

*   **Display Variants**: Shows a horizontal strip of thumbnails for the base asset and all its variants [web/src/components/AssetVariantStrip.vue:159-178]().
*   **Selection**: Users can select the base asset or any variant. The selected item is highlighted [web/src/components/AssetVariantStrip.vue:162-162, 171-171]().
*   **Creation/Editing**: Provides options to create a new variant (`beginCreate` [web/src/components/AssetVariantStrip.vue:88-95]()) or edit an existing one (`beginEdit` [web/src/components/AssetVariantStrip.vue:97-103]()).
*   **Chapter Applicability**: Indicates which variant is currently active for the given `chapterNumber` [web/src/components/AssetVariantStrip.vue:27-27, 176-176]().
*   **Deletion**: Allows deletion of variants after confirmation [web/src/components/AssetVariantStrip.vue:116-132]().
*   **Draft Management**: Emits `draft` events to the parent component (`AssetCreateDialog`) when a variant is being edited, allowing the parent to manage the draft state [web/src/components/AssetVariantStrip.vue:61-63, 95-95, 103-103, 154-154]().

### Data Flow

The component receives an `asset` object and an optional `draft` from its parent. It loads variants using `api.assetVariants(props.asset.id)` [web/src/components/AssetVariantStrip.vue:78-78](). Changes to variants (creation, update, deletion) are handled via `api.createAssetVariant`, `api.updateAssetVariant`, and `api.deleteAssetVariant` respectively.

```mermaid
graph TD
    A[AssetCreateDialog] -->|props.asset, props.draft| B[AssetVariantStrip];
    B -->|select event| A;
    B -->|draft event| A;
    B -- "Load Variants" --> C[api.assetVariants];
    B -- "Create Variant" --> D[api.createAssetVariant];
    B -- "Update Variant" --> E[api.updateAssetVariant];
    B -- "Delete Variant" --> F[api.deleteAssetVariant];
    C --> B;
    D --> B;
    E --> B;
    F --> B;
```
Sources:
* `web/src/components/AssetVariantStrip.vue`
* `web/src/components/AssetVariantStrip.spec.ts`

## SceneAssetVariantPicker

The `SceneAssetVariantPicker` component (`web/src/components/SceneAssetVariantPicker.vue`[]) is used within the storyboard workspace to select assets and their specific variants for a scene.

### Functionality

*   **Asset Listing**: Displays a list of available assets, optionally filtered by a search query [web/src/components/SceneAssetVariantPicker.vue:45-54]().
*   **Variant Listing**: For a selected asset, it shows all its available variants, including the base form [web/src/components/SceneAssetVariantPicker.vue:61-70]().
*   **Selection**: Users can select an asset and a specific variant. The selection can be in "add" or "replace" mode [web/src/components/SceneAssetVariantPicker.vue:28-28, 137-147]().
*   **Thumbnail Display**: Shows thumbnails for assets and variants, falling back to the original image if a thumbnail is unavailable [web/src/components/SceneAssetVariantPicker.vue:90-104, 113-114]().
*   **Dynamic Positioning**: The picker dynamically positions itself relative to an anchor element, ensuring it stays within the viewport [web/src/components/SceneAssetVariantPicker.vue:150-175]().
*   **Search**: Allows searching assets by `canonical_name`, `aliases`, and variant names [web/src/components/SceneAssetVariantPicker.vue:45-54]().

### Data Flow

The picker receives `assets`, `selectedAssetIds`, and `selectedVariantIds` as props. When a user makes a selection, it emits a `select` event with a `SceneAssetVariantSelection` object containing the `assetId`, `variantId`, and `selected` status [web/src/components/SceneAssetVariantPicker.vue:34-35, 137-147]().

```mermaid
graph TD
    A[Storyboard Workspace] -->|props.assets, selectedAssetIds, selectedVariantIds| B[SceneAssetVariantPicker];
    B -->|select event (SceneAssetVariantSelection)| A;
    B -->|close event| A;
```
Sources:
* `web/src/components/SceneAssetVariantPicker.vue`
* `web/src/components/SceneAssetVariantPicker.spec.ts`

## Batch Generate Dialog

While not a distinct component named "Batch Generate Dialog", the functionality for batch generation of assets is present in `WorkflowPage.vue`. This page allows users to manage assets for a chapter, including extracting them from text and generating their main images.

### WorkflowPage Steps

The `WorkflowPage` (`web/src/pages/WorkflowPage.vue`[]) guides users through three steps:
1.  **Content Understanding**: Extracts characters and scenes from the chapter text [web/src/pages/WorkflowPage.vue:17-17, 20-21]().
2.  **Visual Assets**: Manages the visual assets (characters, scenes, props) [web/src/pages/WorkflowPage.vue:17-17](). This is where batch generation occurs.
3.  **Creative Canvas**: For storyboard and video generation [web/src/pages/WorkflowPage.vue:17-17]().

### Batch Generation

On the "Visual Assets" step, users can initiate a batch generation process for all assets that do not yet have a main image [web/src/pages/WorkflowPage.vue:23-23]().
*   The `batchGenerate` function identifies `pending` assets (those without `main_image`) [web/src/pages/WorkflowPage.vue:23-23]().
*   It then iterates through these pending assets, calling the `generate(asset)` function for each [web/src/pages/WorkflowPage.vue:23-23]().
*   The `generate` function calls `api.generateAsset(asset.id)` and polls the task status until completion or failure [web/src/pages/WorkflowPage.vue:22-22]().
*   Progress is indicated by `batchGenerating` and `processing` flags [web/src/pages/WorkflowPage.vue:16-16, 23-23]().

```mermaid
graph TD
    A[WorkflowPage - Visual Assets Step] --> B{Identify Pending Assets};
    B --> C{For each pending asset};
    C --> D[Call api.generateAsset(asset.id)];
    D --> E{Poll Task Status (api.task)};
    E -- "Completed" --> F[Update Asset (load)];
    E -- "Failed" --> G[Display Error];
    C -- "All assets processed" --> H[Batch Generation Complete];
```
Sources:
* `web/src/pages/WorkflowPage.vue`
* `web/src/pages/ShortDramaManualGenerationState.test.mjs`

## Annotation Editing

Image annotation editing is integrated into the asset creation/editing workflow, specifically within the `AssetCreateDialog`. The `ImageAnnotationEditor` component (`web/src/components/ImageAnnotationEditor.vue`[]) is used for this purpose.

### Functionality

*   **Launch Editor**: The annotation editor is opened from the `AssetCreateDialog` when a user wants to modify an asset's image [web/src/components/AssetCreateDialog.vue:149-149, 1280-1280]().
*   **Drawing Tools**: Provides a suite of drawing tools (move, rectangle, ellipse, grid, arrow, freehand, brush width, color, zoom, undo, clear) [design-qa.md:43-43]().
*   **New Image Version**: Saving annotations creates a *new* image version rather than overwriting the original source asset [design-qa.md:45-45](). This is crucial for maintaining generation history.
*   **API Interaction**: When an annotated image is saved, `api.recordAssetImageEdit()` is called to persist the changes and create a new generation history record [web/src/components/AssetCreateDialog.vue:1300-1300, design-qa.md:46-46]().

### Data Flow

The `AssetCreateDialog` passes the image to be annotated to the `ImageAnnotationEditor`. Upon saving, the editor returns the annotated image data, which the dialog then uploads via `api.upload()` and records the edit using `api.recordAssetImageEdit()`.

```mermaid
graph TD
    A[AssetCreateDialog] --> B[Open ImageAnnotationEditor];
    B --> C[User Annotates Image];
    C --> D[Save Annotated Image];
    D --> E[Upload Image (api.upload)];
    E --> F[Record Edit (api.recordAssetImageEdit)];
    F --> G[Update Asset (AssetCreateDialog)];
```
Sources:
* `web/src/components/AssetCreateDialog.vue`
* `web/src/components/ImageAnnotationEditor.vue`
* `design-qa.md`

---

# Page: Workbench Creative Canvas

# Workbench Creative Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/features/workbench/components/WorkbenchNodeFrame.vue
- web/src/features/workbench/execution/workbenchAsync.test.ts
- web/src/features/workbench/execution/workbenchAsync.ts
- web/src/features/workbench/execution/workbenchCapabilities.test.ts
- web/src/features/workbench/execution/workbenchCapabilities.ts
- web/src/features/workbench/interaction/workbenchSelection.test.ts
- web/src/features/workbench/interaction/workbenchSelection.ts
- web/src/features/workbench/layout/workbenchAutoLayout.test.ts
- web/src/features/workbench/layout/workbenchAutoLayout.ts
- web/src/features/workbench/pages/CreativeCanvas.vue
- web/src/features/workbench/runtime/workbenchFlowBinding.test.ts
- web/src/features/workbench/runtime/workbenchFlowRuntime.test.ts
- web/src/features/workbench/runtime/workbenchFlowRuntime.ts
- web/src/features/workbench/store/workbenchConcurrency.test.ts
- web/src/features/workbench/store/workbenchMediaUpload.test.ts
- web/src/features/workbench/store/workbenchPersistence.ts
- web/src/features/workbench/store/workbenchStore.test.ts
- web/src/features/workbench/store/workbenchStore.ts
- web/src/features/workbench/styles/workbench.css
- web/src/features/workbench/types/workbenchTypes.ts
- web/src/features/workbench/viewport/workbenchCoordinates.test.ts
- web/src/features/workbench/viewport/workbenchCoordinates.ts
- web/src/features/workbench/viewport/workbenchViewportPersistence.test.ts
- web/vitest.config.ts

</details>



The Workbench Creative Canvas is a graph-based workflow editor within NovelVids, designed to facilitate the creation and management of short-drama content. It provides a visual interface for users to define and connect various nodes representing assets, video shots, and other creative elements, enabling a flexible and powerful content production pipeline. This page provides a high-level overview of its core components and functionalities.

For detailed information on specific node types, refer to [Workbench Node Types](#4.4.1). For details on the toolbar, pickers, and panels, see [Workbench Toolbar, Pickers & Panels](#4.4.2).

## Core State Management: `workbenchStore`

The central hub for the Workbench's state and actions is the `useWorkbenchStore` Pinia store [web/src/features/workbench/store/workbenchStore.ts:46-46](). This store manages all aspects of the canvas, including:

*   **Nodes and Edges**: It holds the `nodes` and `edges` arrays, which represent the visual elements and their connections on the canvas [web/src/features/workbench/store/workbenchStore.ts:60-61]().
*   **Project Configuration**: `projectConfig` stores global settings for the current project, such as aspect ratio and resolution [web/src/features/workbench/store/workbenchStore.ts:51-51]().
*   **Assets, Scenes, and Videos**: It maintains lists of `assets`, `scenes`, and `videos` associated with the current chapter [web/src/features/workbench/store/workbenchStore.ts:54-56]().
*   **Selection and History**: The store tracks `selectedNodeKeys`, `selectedEdgeKeys` [web/src/features/workbench/store/workbenchStore.ts:63-64](), and provides `undo`/`redo` capabilities through `history` snapshots [web/src/features/workbench/store/workbenchStore.ts:66-67]().
*   **Asynchronous Operations**: It manages `pendingControllers` for ongoing API requests and `pollingVideoIds` for tracking video generation progress [web/src/features/workbench/store/workbenchStore.ts:75-76]().

The `workbenchStore` also defines actions for manipulating the canvas, such as `addNote` [web/src/features/workbench/store/workbenchStore.test.ts:90-90](), `addShot` [web/src/features/workbench/store/workbenchStore.test.ts:82-82](), `deleteNodeKeys` [web/src/features/workbench/store/workbenchStore.test.ts:94-94](), `copySelection` [web/src/features/workbench/store/workbenchStore.test.ts:112-112](), and `paste` [web/src/features/workbench/store/workbenchStore.test.ts:114-114](). It handles persistence of manual nodes and edges to local storage [web/src/features/workbench/store/workbenchStore.ts:104-104]().

Sources:
- [web/src/features/workbench/store/workbenchStore.ts]()
- [web/src/features/workbench/store/workbenchStore.test.ts]()

## CreativeCanvas: The VueFlow Integration

The `CreativeCanvas.vue` component [web/src/features/workbench/pages/CreativeCanvas.vue:1-755]() is the primary interface for the Workbench. It leverages the `VueFlow` library to render the graph-based editor.

### Node and Edge Types

The canvas supports a variety of node types, each represented by a specific Vue component:

```typescript
const nodeTypes: NodeTypesObject = {
  chapter: markRaw(ChapterNode),
  source_video: markRaw(RemakeSourceNode),
  ai_decomposition: markRaw(RemakeAnalysisNode),
  asset: markRaw(AssetNode),
  audio_reference: markRaw(AudioReferenceNode),
  digital_human: markRaw(DigitalHumanNode),
  image_media: markRaw(ImageMediaNode),
  video_media: markRaw(VideoMediaNode),
  audio_media: markRaw(AudioMediaNode),
  shot: markRaw(ShotNode),
  video_result: markRaw(VideoResultNode),
  watermark: markRaw(WatermarkNode),
  video_composer: markRaw(VideoComposerNode),
  section: markRaw(SectionNode),
  note: markRaw(NoteNode)
}
```
[web/src/features/workbench/pages/CreativeCanvas.vue:101-101]()

Similarly, different edge types are defined to represent various connections:

```typescript
const edgeTypes = {
  asset_reference: markRaw(AssetReferenceEdge),
  shot_sequence: markRaw(ShotSequenceEdge),
  output_binding: markRaw(OutputBindingEdge)
}
```
[web/src/features/workbench/pages/CreativeCanvas.vue:102-102]()

For a detailed breakdown of each node type, see [Workbench Node Types](#4.4.1).

### Persistence and Layout

The Workbench automatically saves and loads the canvas layout, including node positions, sizes, and viewport settings. This is handled by `workbenchPersistence.ts` [web/src/features/workbench/store/workbenchPersistence.ts:1-68](), which serializes and parses the workbench state to and from local storage.

```mermaid
graph TD
    A["User Action (e.g., drag node)"] --> B{{"workbenchStore.updateNodeLayout()"}}
    B --> C{{"workbenchStore.flushLayout()"}}
    C --> D{{"serializeWorkbenchState()"}}
    D --> E["localStorage (novelvids:canvas:chapterId:layout:v2)"]
    F["Page Load"] --> G{{"parseWorkbenchState()"}}
    G --> H{{"workbenchStore.restore()"}}
    H --> I["VueFlow Render"]
```
**Diagram: Workbench Layout Persistence Flow**

Sources:
- [web/src/features/workbench/pages/CreativeCanvas.vue]()
- [web/src/features/workbench/store/workbenchPersistence.ts]()
- [web/src/features/workbench/store/workbenchStore.ts]()

### Auto-Layout

The `buildWorkbenchGroupedAutoLayout` function [web/src/features/workbench/layout/workbenchAutoLayout.ts:105-109]() in `workbenchAutoLayout.ts` [web/src/features/workbench/layout/workbenchAutoLayout.ts:1-557]() is responsible for automatically arranging nodes on the canvas. It considers node families (`asset`, `operation`, `result`, `shot`) [web/src/features/workbench/layout/workbenchAutoLayout.ts:68-75]() and relationship rules to create an organized layout, preventing overlaps [web/src/features/workbench/layout/workbenchAutoLayout.test.ts:50-63]().

```mermaid
graph TD
    A["Nodes & Edges"] --> B{{"buildWorkbenchGroupedAutoLayout()"}}
    B --> C["Layout Units (Sections & ungrouped nodes)"]
    C --> D{{"buildWorkbenchAutoLayout()"}}
    D --> E["Calculated Positions for Units"]
    E --> F["Apply Offset to Section Members"]
    F --> G["Final Node Positions"]
```
**Diagram: Auto-Layout Process**

Sources:
- [web/src/features/workbench/layout/workbenchAutoLayout.ts]()
- [web/src/features/workbench/layout/workbenchAutoLayout.test.ts]()

### Viewport Management

The `CreativeCanvas` manages the viewport (pan and zoom) using `useWorkbenchFlow` [web/src/features/workbench/pages/CreativeCanvas.vue:100-100](). The viewport state is also persisted to local storage via `saveWorkbenchViewport` and `loadWorkbenchViewport` [web/src/features/workbench/viewport/workbenchViewportPersistence.test.ts:1-10]().

Sources:
- [web/src/features/workbench/pages/CreativeCanvas.vue]()
- [web/src/features/workbench/viewport/workbenchViewportPersistence.test.ts]()

### Selection and Interaction

The canvas supports node and edge selection, including additive selection [web/src/features/workbench/interaction/workbenchSelection.ts:25-25]() and handling interactive targets [web/src/features/workbench/interaction/workbenchSelection.ts:26-26](). The `workbenchSelection.ts` [web/src/features/workbench/interaction/workbenchSelection.ts:1-54]() module defines functions like `applyNodeSelectionChanges` [web/src/features/workbench/interaction/workbenchSelection.ts:24-24]() and `selectionAfterNodeClick` [web/src/features/workbench/interaction/workbenchSelection.ts:27-27]() to manage selection states.

Sources:
- [web/src/features/workbench/interaction/workbenchSelection.ts]()
- [web/src/features/workbench/interaction/workbenchSelection.test.ts]()

## Capabilities and Async Execution

The Workbench dynamically adjusts its functionality based on the `WorkbenchCapabilities` provided by the backend [web/src/features/workbench/pages/CreativeCanvas.vue:67-78](). These capabilities determine whether actions like media uploads, asset generation, video generation, watermarking, and video composition are enabled [web/src/features/workbench/execution/workbenchCapabilities.ts:3-11]().

The `selectedRunState` function [web/src/features/workbench/execution/workbenchCapabilities.ts:13-54]() in `workbenchCapabilities.ts` [web/src/features/workbench/execution/workbenchCapabilities.ts:1-54]() evaluates the current selection and available capabilities to determine if a "run" action is possible, providing a label and reason for its state.

```mermaid
graph TD
    A["User Selects Nodes"] --> B{{"selectedRunState(nodes, capabilities)"}}
    B --> C{Node.kind == "asset"?}
    C -- Yes --> D{{"capabilities.generate_asset"}}
    D -- No --> E["Disabled: '当前服务不支持资产生成'"]
    C -- No --> F{Node.kind == "shot"?}
    F -- Yes --> G{{"capabilities.generate_video"}}
    G -- No --> H["Disabled: '当前服务不支持视频生成'"]
    F -- No --> I{Node.data.capability_key == "apply_watermark"?}
    I -- Yes --> J{{"capabilities.apply_watermark"}}
    J -- No --> K["Disabled: '当前服务未启用水印执行'"]
    I -- No --> L{Node.data.capability_key == "compose_video"?}
    L -- Yes --> M{{"capabilities.compose_video"}}
    M -- No --> N["Disabled: '当前服务未启用视频合成'"]
    L -- No --> O["Disabled: '不是可执行节点'"]
    D -- Yes --> P["Enabled: '运行所选配置'"]
    G -- Yes --> P
    J -- Yes --> P
    M -- Yes --> P
```
**Diagram: Run State Evaluation based on Capabilities**

Asynchronous execution of tasks (like video generation) is managed by `workbenchAsync.ts` [web/src/features/workbench/execution/workbenchAsync.ts:1-56]() and `workbenchConcurrency.test.ts` [web/src/features/workbench/store/workbenchConcurrency.test.ts:1-83](). The `workbenchStore` tracks `pollingVideoIds` [web/src/features/workbench/store/workbenchStore.ts:76-76]() and `pendingControllers` [web/src/features/workbench/store/workbenchStore.ts:75-75]() to handle ongoing operations and allow for cancellation [web/src/features/workbench/store/workbenchStore.ts:93-103]().

Sources:
- [web/src/features/workbench/pages/CreativeCanvas.vue]()
- [web/src/features/workbench/execution/workbenchCapabilities.ts]()
- [web/src/features/workbench/execution/workbenchCapabilities.test.ts]()
- [web/src/features/workbench/execution/workbenchAsync.ts]()
- [web/src/features/workbench/store/workbenchConcurrency.test.ts]()
- [web/src/features/workbench/store/workbenchStore.ts]()

---

# Page: Workbench Node Types

# Workbench Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/features/workbench/annotation/imageAnnotations.test.ts
- web/src/features/workbench/annotation/imageAnnotations.ts
- web/src/features/workbench/components/AssetDefaultImage.vue
- web/src/features/workbench/components/ImageAnnotationDialog.spec.ts
- web/src/features/workbench/components/ImageAnnotationDialog.vue
- web/src/features/workbench/components/WatermarkSettingsDialog.spec.ts
- web/src/features/workbench/components/WatermarkSettingsDialog.vue
- web/src/features/workbench/components/WorkbenchPromptEditorPanel.vue
- web/src/features/workbench/config/assetConfig.test.ts
- web/src/features/workbench/config/assetConfig.ts
- web/src/features/workbench/config/composerConfig.test.ts
- web/src/features/workbench/config/composerConfig.ts
- web/src/features/workbench/config/watermarkConfig.test.ts
- web/src/features/workbench/config/watermarkConfig.ts
- web/src/features/workbench/nodes/AssetNode.spec.ts
- web/src/features/workbench/nodes/AssetNode.vue
- web/src/features/workbench/nodes/AudioMediaNode.vue
- web/src/features/workbench/nodes/ImageMediaNode.vue
- web/src/features/workbench/nodes/ShotNode.vue
- web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts
- web/src/features/workbench/nodes/VideoComposerNode.spec.ts
- web/src/features/workbench/nodes/VideoComposerNode.vue
- web/src/features/workbench/nodes/VideoMediaNode.vue
- web/src/features/workbench/nodes/WatermarkNode.spec.ts
- web/src/features/workbench/prompt/promptActionRegistry.ts
- web/src/features/workbench/store/workbenchComposer.test.ts
- web/src/features/workbench/styles/shengshimedia-workbench.css

</details>



This page details the various node types available within the NovelVids Workbench creative canvas. The Workbench is a graph-based workflow editor [web/src/features/workbench/WorkbenchCreativeCanvas.vue]() that allows users to visually construct and manage their short drama production pipelines. Each node type represents a specific function or data entity within this pipeline, with its own configuration, inputs, outputs, and associated UI components.

## AssetNode

The `AssetNode` represents an `Asset` entity within the Workbench. Assets can be characters, items, scenes, products, or styles [web/src/features/workbench/config/assetConfig.ts:42-48](). This node allows users to manage the visual and descriptive properties of an asset, including its images, generation parameters, and associated metadata.

### Implementation Details

The `AssetNode` is implemented in `web/src/features/workbench/nodes/AssetNode.vue` [web/src/features/workbench/nodes/AssetNode.vue:1-910](). It uses Vue's reactivity system to manage its state and computed properties.

*   **Props**: It receives `NodeProps` from `@vue-flow/core` [web/src/features/workbench/nodes/AssetNode.vue:4](), which includes `data` containing the `Asset` object, `imageModelOptions`, and `project_defaults` [web/src/features/workbench/nodes/AssetNode.vue:47-48,55]().
*   **State Management**: The node's configuration (`config`) is managed using a `ref` and normalized via `normalizeAssetConfig` [web/src/features/workbench/nodes/AssetNode.vue:54](). Changes to the asset or project defaults trigger updates to this configuration [web/src/features/workbench/nodes/AssetNode.vue:78-98]().
*   **Image Handling**:
    *   `assetImageMediaMetadata` [web/src/features/workbench/nodes/AssetNode.vue:109]() extracts metadata related to the asset's main image, including source, filename, dimensions, and annotations.
    *   `assetImageCandidates` [web/src/features/workbench/nodes/AssetNode.vue:111]() and `assetSelectedImageCandidates` [web/src/features/workbench/nodes/AssetNode.vue:112]() provide lists of available and selected images for the asset.
    *   The node supports uploading new images, generating images using AI models, and selecting digital human assets [web/src/features/workbench/nodes/AssetNode.vue:59-71]().
    *   Image annotations are managed through `ImageAnnotationDialog` [web/src/features/workbench/nodes/AssetNode.vue:16]().
*   **Prompt Editor Integration**: The node integrates with a `WorkbenchPromptEditorPanel` [web/src/features/workbench/nodes/AssetNode.vue:21]() for editing the asset's prompt (`base_traits`) [web/src/features/workbench/nodes/AssetNode.vue:84](). Actions related to prompt editing are registered via `registerWorkbenchPromptAction` [web/src/features/workbench/nodes/AssetNode.vue:38]().
*   **Configuration Registry**: The `AssetWorkbenchConfig` interface defines the structure for asset-specific workbench settings, including `modelConfigId`, `generationCount`, `resolution`, `aspectRatio`, and `digitalHumanAssetId` [web/src/features/workbench/config/assetConfig.ts:7-18](). `normalizeAssetConfig` [web/src/features/workbench/config/assetConfig.ts:119-146]() and `patchAssetWorkbenchConfig` [web/src/features/workbench/config/assetConfig.ts:149-164]() handle reading and writing these settings to the asset's `metadata`.

### Data Flow

```mermaid
graph TD
    A[Asset Data (props.data.asset)] --> B{normalizeAssetConfig};
    P[Project Defaults (props.data.project_defaults)] --> B;
    B --> C[config (AssetWorkbenchConfig)];
    C --> D[UI Controls (e.g., Model Selector, Resolution Picker)];
    D -- User Input --> C;
    C -- saveConfig --> E[patchAssetWorkbenchConfig];
    E --> F[Asset Metadata (store.updateNodeData)];
    F --> G[Asset Image Candidates];
    F --> H[Asset Image Media Metadata];
    G --> I[Image Gallery];
    H --> J[Image Annotation Dialog];
    K[Prompt Editor Panel] -- prompt changes --> L[prompt (ref)];
    L -- watch --> M[store.updateNodeDraft];
    N[Image Generation Models] --> O[imageModelOptions];
    O --> D;
```

Sources:
* [web/src/features/workbench/nodes/AssetNode.vue:1-910]()
* [web/src/features/workbench/config/assetConfig.ts:7-18]()
* [web/src/features/workbench/config/assetConfig.ts:42-48]()
* [web/src/features/workbench/config/assetConfig.ts:119-146]()
* [web/src/features/workbench/config/assetConfig.ts:149-164]()
* [web/src/features/workbench/nodes/AssetNode.vue:4]()
* [web/src/features/workbench/nodes/AssetNode.vue:16]()
* [web/src/features/workbench/nodes/AssetNode.vue:21]()
* [web/src/features/workbench/nodes/AssetNode.vue:38]()
* [web/src/features/workbench/nodes/AssetNode.vue:47-48]()
* [web/src/features/workbench/nodes/AssetNode.vue:54]()
* [web/src/features/workbench/nodes/AssetNode.vue:55]()
* [web/src/features/workbench/nodes/AssetNode.vue:59-71]()
* [web/src/features/workbench/nodes/AssetNode.vue:78-98]()
* [web/src/features/workbench/nodes/AssetNode.vue:84]()
* [web/src/features/workbench/nodes/AssetNode.vue:109]()
* [web/src/features/workbench/nodes/AssetNode.vue:111]()
* [web/src/features/workbench/nodes/AssetNode.vue:112]()

## ShotNode

The `ShotNode` represents a `Scene` entity, which is a fundamental unit for video generation. This node allows users to configure parameters for video generation, manage associated assets, and view generated video results.

### Implementation Details

The `ShotNode` is implemented in `web/src/features/workbench/nodes/ShotNode.vue` [web/src/features/workbench/nodes/ShotNode.vue:1-400]().

*   **Props**: It receives `NodeProps` including the `Scene` object, `Video` objects, `VideoGenerationModel` options, and `project_defaults` [web/src/features/workbench/nodes/ShotNode.vue:35-42]().
*   **State Management**: The node's configuration (`config`) is normalized using `normalizeShotConfig` [web/src/features/workbench/nodes/ShotNode.vue:45](). Changes to the scene or project defaults update this configuration [web/src/features/workbench/nodes/ShotNode.vue:49-53]().
*   **Video Generation**:
    *   It displays available `VideoGenerationModel` options [web/src/features/workbench/nodes/ShotNode.vue:38]().
    *   `canGenerate` computed property determines if video generation is possible based on backend capabilities, selected model, and keyframe readiness [web/src/features/workbench/nodes/ShotNode.vue:67-71]().
    *   The node registers a run action via `registerWorkbenchNodeRun` [web/src/features/workbench/nodes/ShotNode.vue:24]() to trigger video generation.
*   **Video Display**: It displays the active video and its metadata (aspect ratio, resolution, pixel size) [web/src/features/workbench/nodes/ShotNode.vue:76-96]().
*   **Prompt Editor Integration**: Similar to `AssetNode`, it integrates with `WorkbenchPromptEditorPanel` [web/src/features/workbench/nodes/ShotNode.vue:13]() for editing the scene's prompt [web/src/features/workbench/nodes/ShotNode.vue:62-63]().
*   **Configuration Registry**: The `ShotWorkbenchConfig` interface defines settings like `modelType`, `aspectRatio`, `resolution`, and `useLastFrame` [web/src/features/workbench/config/shotConfig.ts:17-26](). `normalizeShotConfig` [web/src/features/workbench/config/shotConfig.ts:30-57]() and `patchShotWorkbenchConfig` [web/src/features/workbench/config/shotConfig.ts:60-70]() handle persistence.

### Data Flow

```mermaid
graph TD
    A[Scene Data (props.data.scene)] --> B{normalizeShotConfig};
    P[Project Defaults (props.data.project_defaults)] --> B;
    B --> C[config (ShotWorkbenchConfig)];
    C --> D[UI Controls (e.g., Video Parameters, Model Selector)];
    D -- User Input --> C;
    C -- saveConfig --> E[patchShotWorkbenchConfig];
    E --> F[Scene Metadata (store.updateNodeData)];
    G[Video Data (props.data.videos)] --> H[Active Video Display];
    I[Video Generation Models] --> J[videoModelOptions];
    J --> D;
    K[Prompt Editor Panel] -- prompt changes --> L[prompt (ref)];
    L -- watch --> M[store.updateNodeDraft];
    N[Run Button] -- click --> O[registerWorkbenchNodeRun];
    O --> P_GEN[Video Generation Task];
```

Sources:
* [web/src/features/workbench/nodes/ShotNode.vue:1-400]()
* [web/src/features/workbench/nodes/ShotNode.vue:13]()
* [web/src/features/workbench/nodes/ShotNode.vue:24]()
* [web/src/features/workbench/nodes/ShotNode.vue:35-42]()
* [web/src/features/workbench/nodes/ShotNode.vue:38]()
* [web/src/features/workbench/nodes/ShotNode.vue:45]()
* [web/src/features/workbench/nodes/ShotNode.vue:49-53]()
* [web/src/features/workbench/nodes/ShotNode.vue:62-63]()
* [web/src/features/workbench/nodes/ShotNode.vue:67-71]()
* [web/src/features/workbench/nodes/ShotNode.vue:76-96]()
* [web/src/features/workbench/config/shotConfig.ts:17-26]()
* [web/src/features/workbench/config/shotConfig.ts:30-57]()
* [web/src/features/workbench/config/shotConfig.ts:60-70]()

## VideoResultNode

The `VideoResultNode` is a specialized node that displays the output of a video generation process, typically from a `ShotNode`. It provides a preview of the generated video and its associated metadata.

### Implementation Details

While a dedicated `VideoResultNode.vue` file is not explicitly shown, the functionality to display video results is integrated within the `ShotNode` itself, specifically through the `activeVideo` and `displayedVideoRatio` computed properties [web/src/features/workbench/nodes/ShotNode.vue:76-96](). The `WorkbenchVideoMedia` component is likely used for rendering the video [web/src/features/workbench/nodes/ShotNode.vue:14]().

Sources:
* [web/src/features/workbench/nodes/ShotNode.vue:14]()
* [web/src/features/workbench/nodes/ShotNode.vue:76-96]()

## VideoComposerNode

The `VideoComposerNode` is responsible for merging multiple video inputs (from `ShotNode`s or other media nodes) into a single final video. It allows users to define the output resolution, aspect ratio, and the order of the input videos.

### Implementation Details

The `VideoComposerNode` is implemented in `web/src/features/workbench/nodes/VideoComposerNode.vue` [web/src/features/workbench/nodes/VideoComposerNode.vue:1-101]().

*   **Props**: It receives `NodeProps` containing its `config` and `result` (if a merge has been completed) [web/src/features/workbench/nodes/VideoComposerNode.vue:27,33]().
*   **Input Management**: `orderedComposerInputs` [web/src/features/workbench/nodes/VideoComposerNode.vue:15]() determines the sequence of videos to be merged based on connected edges. Users can reorder these inputs using up/down buttons [web/src/features/workbench/nodes/VideoComposerNode.vue:73-75]().
*   **Configuration**: The `ComposerConfig` interface defines settings like `name`, `resolution`, and `aspectRatio` [web/src/features/workbench/config/composerConfig.ts:10-14](). `normalizeComposerConfig` [web/src/features/workbench/config/composerConfig.ts:16-26]() handles default values and `saveVideoComposerConfig` [web/src/features/workbench/nodes/VideoComposerNode.vue:44]() persists changes.
*   **Composition Logic**:
    *   `chapterComposerDisabledReason` [web/src/features/workbench/nodes/VideoComposerNode.vue:17]() checks if composition is possible.
    *   The `compose` function [web/src/features/workbench/nodes/VideoComposerNode.vue:47-49]() triggers the video merging process via `store.composeChapter`.
    *   A run action is registered using `registerWorkbenchNodeRun` [web/src/features/workbench/nodes/VideoComposerNode.vue:52]() to enable execution.
*   **Result Display**: If a `VideoMergeResult` is available, it displays a `DeferredVideoPlayer` for preview and a download link [web/src/features/workbench/nodes/VideoComposerNode.vue:94-96]().

### Data Flow

```mermaid
graph TD
    A[Node Data (props.data.config, props.data.result)] --> B{normalizeComposerConfig};
    B --> C[draft (ComposerConfig)];
    C --> D[UI Controls (e.g., Resolution, Aspect Ratio, Name)];
    D -- User Input --> C;
    C -- saveConfig --> E[store.saveVideoComposerConfig];
    F[Connected Input Nodes (store.nodes, store.edges)] --> G{orderedComposerInputs};
    G --> H[Input List (UI)];
    H -- Reorder --> I[store.moveComposerInput];
    J[Compose Button] -- click --> K[compose function];
    K -- check disabledReason --> L[store.composeChapter];
    L --> M[VideoMergeResult (props.data.result)];
    M --> N[DeferredVideoPlayer, Download Link];
```

Sources:
* [web/src/features/workbench/nodes/VideoComposerNode.vue:1-101]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:15]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:17]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:27,33]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:44]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:47-49]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:52]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:73-75]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:94-96]()
* [web/src/features/workbench/config/composerConfig.ts:10-14]()
* [web/src/features/workbench/config/composerConfig.ts:16-26]()

## Media Nodes (ImageMediaNode, VideoMediaNode, AudioMediaNode)

These nodes represent uploaded media files within the Workbench. They allow users to preview the media, view its metadata, and replace the uploaded file.

### ImageMediaNode

*   **Purpose**: Displays an uploaded image, its dimensions, and allows for replacement and annotation.
*   **Implementation**: `web/src/features/workbench/nodes/ImageMediaNode.vue` [web/src/features/workbench/nodes/ImageMediaNode.vue:1-71]().
    *   Displays the image URL, title, and dimensions [web/src/features/workbench/nodes/ImageMediaNode.vue:17-24]().
    *   Allows replacing the image via a file input, with specific `accept` types (`image/png,image/jpeg,image/webp`) [web/src/features/workbench/nodes/ImageMediaNode.vue:61]().
    *   Supports image annotation through `ImageAnnotationDialog` [web/src/features/workbench/nodes/ImageMediaNode.vue:69]().
    *   `captureDimensions` [web/src/features/workbench/nodes/ImageMediaNode.vue:41]() updates metadata with natural width and height.

### VideoMediaNode

*   **Purpose**: Displays an uploaded video, its duration, and allows for replacement.
*   **Implementation**: `web/src/features/workbench/nodes/VideoMediaNode.vue` [web/src/features/workbench/nodes/VideoMediaNode.vue:1-60]().
    *   Uses `DeferredVideoPlayer` to display the video [web/src/features/workbench/nodes/VideoMediaNode.vue:51]().
    *   Shows video duration [web/src/features/workbench/nodes/VideoMediaNode.vue:17-20]().
    *   Allows replacing the video via a file input, with `accept` types (`video/mp4,video/webm,video/quicktime`) [web/src/features/workbench/nodes/VideoMediaNode.vue:56]().
    *   `captureMetadata` [web/src/features/workbench/nodes/VideoMediaNode.vue:37]() updates metadata with video width, height, and duration.

### AudioMediaNode

*   **Purpose**: Displays an uploaded audio file, its duration, and allows for replacement.
*   **Implementation**: `web/src/features/workbench/nodes/AudioMediaNode.vue` (not fully shown, but referenced in `UploadedMediaNodes.spec.ts` [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:5]()).
    *   Similar to `VideoMediaNode`, it would likely use a dedicated audio player component.
    *   Supports `accept` types (`audio/mpeg,audio/wav,audio/mp4,audio/webm`) for replacement [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:68]().

### Data Flow (Common for Media Nodes)

```mermaid
graph TD
    A[File Input (User Upload)] --> B[replace function];
    B -- Upload File --> C[store.replaceUploadedMedia];
    C --> D[Node Data (url, originalFilename, etc.)];
    D --> E[Media Player/Preview (e.g., img, video, audio)];
    E -- loadedmetadata/load event --> F[captureMetadata/captureDimensions];
    F --> G[store.updateUploadedMediaMetadata];
    G --> D;
```

Sources:
* [web/src/features/workbench/nodes/ImageMediaNode.vue:1-71]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:17-24]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:37]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:41]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:61]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:69]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:1-60]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:17-20]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:37]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:51]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:56]()
* [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:5]()
* [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:68]()

## NoteNode

(Information not provided in the given files. This node type is inferred from common graph editor patterns.)

A `NoteNode` would typically allow users to add free-form text notes or comments directly onto the canvas. This is useful for documentation, reminders, or communicating design decisions within the workflow. It would likely have a simple text area for input and display.

## SectionNode

(Information not provided in the given files. This node type is inferred from common graph editor patterns.)

A `SectionNode` (or Group Node) would allow users to visually group related nodes together on the canvas. This helps in organizing complex workflows, improving readability, and potentially enabling operations on entire sections (e.g., collapsing, moving). It would likely act as a container for other nodes.

## WatermarkNode

The `WatermarkNode` allows users to apply a watermark image to a video input. It provides controls for positioning, scaling, and previewing the watermark.

### Implementation Details

The `WatermarkNode` is implemented in `web/src/features/workbench/nodes/WatermarkNode.vue` (not fully shown, but its tests are in `web/src/features/workbench/nodes/WatermarkNode.spec.ts` [web/src/features/workbench/nodes/WatermarkNode.spec.ts:1-114]()).

*   **Configuration**: The `WatermarkConfig` interface defines properties like `resourceUrl`, `x`, `y`, and `scale` [web/src/features/workbench/config/watermarkConfig.ts:7-12]().
*   **Input**: It takes a video input (e.g., from a `VideoMediaNode`) to which the watermark will be applied [web/src/features/workbench/nodes/WatermarkNode.spec.ts:60-68]().
*   **Preview**: It allows previewing the connected video with the watermark applied [web/src/features/workbench/nodes/WatermarkNode.spec.ts:89-91]().
*   **Settings**: A `WatermarkSettingsDialog` [web/src/features/workbench/components/WatermarkSettingsDialog.vue]() is used to configure the watermark's position and scale [web/src/features/workbench/nodes/WatermarkNode.spec.ts:110-112]().
*   **Application**: It has an "Apply Watermark" action, which is enabled if `apply_capability` is true [web/src/features/workbench/nodes/WatermarkNode.spec.ts:83]().

### Data Flow

```mermaid
graph TD
    A[Video Input Node] --> B[WatermarkNode (targetHandle: video-input)];
    C[Watermark Image (config.resourceUrl)] --> B;
    B --> D[WatermarkSettingsDialog (config.x, config.y, config.scale)];
    D -- User Input --> E[store.saveWatermarkConfig];
    E --> C;
    B -- Preview --> F[Video Player with Watermark Overlay];
    B -- Apply Watermark (if apply_capability) --> G[store.applyWatermark];
```

Sources:
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:1-114]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:60-68]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:83]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:89-91]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:110-112]()
* [web/src/features/workbench/config/watermarkConfig.ts:7-12]()
* [web/src/features/workbench/components/WatermarkSettingsDialog.vue]()

## Configuration Registries

Several configuration registries and utility functions are used across these node types to manage their specific settings and interactions.

### `AssetWorkbenchConfig`

*   **Definition**: `web/src/features/workbench/config/assetConfig.ts:7-18`
*   **Purpose**: Defines the structure for asset-specific settings within the Workbench, including model selection, generation count, resolution, aspect ratio, and digital human integration.
*   **Key Functions**:
    *   `normalizeAssetConfig`: [web/src/features/workbench/config/assetConfig.ts:119-146]() Ensures that an asset's workbench configuration is complete and uses default values where settings are missing or malformed.
    *   `patchAssetWorkbenchConfig`: [web/src/features/workbench/config/assetConfig.ts:149-164]() Updates an asset's metadata with the new workbench configuration, preserving unrelated metadata.

### `ShotWorkbenchConfig`

*   **Definition**: `web/src/features/workbench/config/shotConfig.ts:17-26`
*   **Purpose**: Defines the structure for shot (scene) specific settings, such as video model type, aspect ratio, resolution, and whether to use the last frame for continuity.
*   **Key Functions**:
    *   `normalizeShotConfig`: [web/src/features/workbench/config/shotConfig.ts:30-57]() Standardizes the shot configuration, applying project defaults if necessary.
    *   `patchShotWorkbenchConfig`: [web/src/features/workbench/config/shotConfig.ts:60-70]() Persists changes to the shot's workbench configuration within its metadata.

### `ComposerConfig`

*   **Definition**: `web/src/features/workbench/config/composerConfig.ts:10-14`
*   **Purpose**: Defines the configuration for the `VideoComposerNode`, including the output video's name, resolution, and aspect ratio.
*   **Key Functions**:
    *   `normalizeComposerConfig`: [web/src/features/workbench/config/composerConfig.ts:16-26]() Ensures the composer configuration is valid and complete.
    *   `orderedComposerInputs`: [web/src/features/workbench/config/composerConfig.ts:28-40]() Determines the ordered list of inputs for the video composer based on connected edges.
    *   `chapterComposerDisabledReason`: [web/src/features/workbench/config/composerConfig.ts:42-50]() Provides a reason if the composer cannot execute.

### `WatermarkConfig`

*   **Definition**: `web/src/features/workbench/config/watermarkConfig.ts:7-12`
*   **Purpose**: Defines the configuration for the `WatermarkNode`, including the watermark image URL, and its position and scale.

### `WorkbenchPromptActionRegistry`

*   **Definition**: `web/src/features/workbench/prompt/promptActionRegistry.ts:31-34`
*   **Purpose**: A registry for actions that can be performed within the `WorkbenchPromptEditorPanel`. This allows nodes to expose context-sensitive actions (e.g., "Generate Image" for an AssetNode) directly within the prompt editor.
*   **Key Functions**:
    *   `createWorkbenchPromptActionRegistry`: [web/src/features/workbench/prompt/promptActionRegistry.ts:39-55]() Initializes the registry.
    *   `registerWorkbenchPromptAction`: [web/src/features/workbench/prompt/promptActionRegistry.ts:57-62]() Allows a node to register an action with the registry, which is then displayed in the prompt editor panel. Actions include properties like `enabled`, `busy`, `progress`, `cost`, and a `run` function [web/src/features/workbench/prompt/promptActionRegistry.ts:17-29]().

Sources:
* [web/src/features/workbench/config/assetConfig.ts:7-18]()
* [web/src/features/workbench/config/assetConfig.ts:119-146]()
* [web/src/features/workbench/config/assetConfig.ts:149-164]()
* [web/src/features/workbench/config/composerConfig.ts:10-14]()
* [web/src/features/workbench/config/composerConfig.ts:16-26]()
* [web/src/features/workbench/config/composerConfig.ts:28-40]()
* [web/src/features/workbench/config/composerConfig.ts:42-50]()
* [web/src/features/workbench/config/shotConfig.ts:17-26]()
* [web/src/features/workbench/config/shotConfig.ts:30-57]()
* [web/src/features/workbench/config/shotConfig.ts:60-70]()
* [web/src/features/workbench/config/watermarkConfig.ts:7-12]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:17-29]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:31-34]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:39-55]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:57-62]()

---

# Page: Workbench Toolbar, Pickers & Panels

# Workbench Toolbar, Pickers & Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md
- docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md
- docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md
- web/src/features/workbench/components/MediaLibraryPicker.spec.ts
- web/src/features/workbench/components/MediaLibraryPicker.vue
- web/src/features/workbench/components/WorkbenchMediaResultState.vue
- web/src/features/workbench/components/WorkbenchNodeFrame.spec.ts
- web/src/features/workbench/components/WorkbenchSelect.vue
- web/src/features/workbench/components/WorkbenchToolbar.spec.ts
- web/src/features/workbench/components/WorkbenchToolbar.vue
- web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts
- web/src/features/workbench/components/assetTypePresentation.ts
- web/src/features/workbench/config/nodeCapabilities.test.ts
- web/src/features/workbench/config/nodeCapabilities.ts
- web/src/features/workbench/interaction/selectionAutoPan.ts
- web/src/features/workbench/nodes/NoteNode.vue
- web/src/features/workbench/nodes/SectionNode.vue
- web/src/features/workbench/nodes/VideoResultNode.vue
- web/src/features/workbench/store/workbenchPersistence.test.ts

</details>



This page details the implementation of the Workbench's interactive elements, including the main toolbar, media library pickers, the prompt editor panel, and various UI components like the node frame and custom select dropdowns. It covers their functionality, data flow, and integration within the Vue Flow-based creative canvas.

## Workbench Toolbar

The `WorkbenchToolbar.vue` component [web/src/features/workbench/components/WorkbenchToolbar.vue:1-224]() provides a central control panel for common actions within the creative canvas. It includes buttons for adding various node types, uploading media, and performing canvas-level operations like undo/redo, copy/paste, and auto-arrangement.

### Add Node Menu

The "Add Node" menu, triggered by a `Plus` icon, allows users to create new nodes on the canvas. The available node types include:
- **Assets**: `addAsset` [web/src/features/workbench/components/WorkbenchToolbar.vue:100]()
- **Shots (Video)**: `addShot` [web/src/features/workbench/components/WorkbenchToolbar.vue:101]()
- **Notes**: `addNote` [web/src/features/workbench/components/WorkbenchToolbar.vue:102]()
- **Watermarks**: `addWatermark` [web/src/features/workbench/components/WorkbenchToolbar.vue:103]() (conditionally enabled by `watermarkEnabled` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:35]())
- **Video Composers**: `addComposer` [web/src/features/workbench/components/WorkbenchToolbar.vue:104]() (conditionally enabled by `composerEnabled` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:36]())

The menu also provides direct upload options for images, videos, and audio files. These use hidden `<input type="file">` elements [web/src/features/workbench/components/WorkbenchToolbar.vue:184-186]() to handle file selection and emit `uploadImage`, `uploadVideo`, or `uploadAudio` events [web/src/features/workbench/components/WorkbenchToolbar.vue:117-120]() with the selected files.

The menu's open/close state is managed by `addMenuOpen` [web/src/features/workbench/components/WorkbenchToolbar.vue:63]() and controlled by `toggleAddMenu` [web/src/features/workbench/components/WorkbenchToolbar.vue:70](). It includes accessibility features like `aria-haspopup`, `aria-expanded`, and focus management [web/src/features/workbench/components/WorkbenchToolbar.vue:72-74]().

### Canvas Operations

The toolbar includes buttons for:
- **Undo/Redo**: `canUndo` [web/src/features/workbench/components/WorkbenchToolbar.vue:28]() and `canRedo` [web/src/features/workbench/components/WorkbenchToolbar.vue:29]() props control their enabled state.
- **Copy/Paste**: `canCopy` [web/src/features/workbench/components/WorkbenchToolbar.vue:31]() and `canPaste` [web/src/features/workbench/components/WorkbenchToolbar.vue:32]() props.
- **Delete Selection**: `hasSelection` [web/src/features/workbench/components/WorkbenchToolbar.vue:30]() prop.
- **Auto-Arrange Layout**: Emits an `auto-arrange` event [web/src/features/workbench/components/WorkbenchToolbar.vue:56]().
- **Run Selected Configuration**: The main action button, whose text and enabled state are determined by the `runState` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:34]() and `workbenchCapabilities` [web/src/features/workbench/execution/workbenchCapabilities.ts]().

The toolbar's behavior and appearance are designed to align with the reference implementation, including button sizes, tooltips, and disabled states [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:204-207]().

### Toolbar State Management

The `WorkbenchToolbar` component receives various props to control the enabled/disabled state of its buttons, reflecting the current state of the canvas and user selection. For example, `canUndo`, `canRedo`, `hasSelection`, `canCopy`, `canPaste`, and `canCreateSection` directly influence button interactivity [web/src/features/workbench/components/WorkbenchToolbar.vue:28-33](). The `runState` prop [web/src/features/workbench/components/WorkbenchToolbar.vue:34]() is crucial for determining the primary "Run" button's text and availability, based on the selected nodes and their execution capabilities [web/src/features/workbench/execution/workbenchCapabilities.ts]().

The `WorkbenchToolbar.spec.ts` file [web/src/features/workbench/components/WorkbenchToolbar.spec.ts:1-85]() contains tests verifying the correct rendering of menu items, file input behavior, and emission of actions like `auto-arrange`.

#### Toolbar Actions Diagram

```mermaid
graph TD
    A[User Interaction] --> B{WorkbenchToolbar.vue}
    B -- "addAsset, addShot, addNote, addWatermark, addComposer" --> C[emit Add Node Event]
    B -- "uploadImage, uploadVideo, uploadAudio" --> D[emit Upload File Event]
    B -- "undo, redo, copy, paste, deleteSelection, auto-arrange, runSelected" --> E[emit Canvas Action Event]

    subgraph "Add Node Menu"
        F[Plus Button Click] --> G{toggleAddMenu()}
        G -- "addMenuOpen = true" --> H[Show Menu]
        H -- "Select '资产'" --> I[addNode('addAsset')]
        H -- "Select '上传图片'" --> J[chooseFiles(imageInput)]
        J --> K[Hidden Input Change] --> L[emitFiles('image', event)]
    end

    subgraph "Canvas Actions"
        M[Undo Button Click] --> N[emit('undo')]
        O[Run Button Click] --> P[emit('runSelected')]
        P -- "runState prop" --> Q{workbenchCapabilities.ts}
        Q -- "Determines button text/enabled" --> P
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [web/src/features/workbench/components/WorkbenchToolbar.vue:1-224]()
- [web/src/features/workbench/components/WorkbenchToolbar.spec.ts:1-85]()
- [web/src/features/workbench/execution/workbenchCapabilities.ts]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:204-207]()

## Media Library Picker

The `MediaLibraryPicker.vue` component [web/src/features/workbench/components/MediaLibraryPicker.vue:1-73]() provides a modal interface for selecting existing media assets, specifically audio references and digital humans.

It is a generic picker that can operate in two `kind` modes: `'audio'` or `'digital-human'` [web/src/features/workbench/components/MediaLibraryPicker.vue:10]().
- When `kind` is `'audio'`, it fetches audio references using `api.audioReferences` [web/src/features/workbench/components/MediaLibraryPicker.vue:34]().
- When `kind` is `'digital-human'`, it fetches digital humans using `api.digitalHumans` [web/src/features/workbench/components/MediaLibraryPicker.vue:34]().

The picker supports:
- **Search**: Users can search by nickname, gender, occupation, or asset ID [web/src/features/workbench/components/MediaLibraryPicker.vue:60](). The `search` model [web/src/features/workbench/components/MediaLibraryPicker.vue:15]() is used to filter results.
- **Pagination**: Results are loaded in pages, and users can load more items [web/src/features/workbench/components/MediaLibraryPicker.vue:45, 69]().
- **Selection**: Clicking an item emits a `choose` event [web/src/features/workbench/components/MediaLibraryPicker.vue:63]() with the selected `LibraryItem`.
- **Loading State**: Displays a loading spinner when fetching data [web/src/features/workbench/components/MediaLibraryPicker.vue:67]().
- **Error Handling**: Shows an error message if loading fails [web/src/features/workbench/components/MediaLibraryPicker.vue:39, 61]().

The `load` function [web/src/features/workbench/components/MediaLibraryPicker.vue:26]() handles fetching data from the API, managing `loading` and `error` states, and ensuring that only the latest request's results are processed using `requestId` [web/src/features/workbench/components/MediaLibraryPicker.vue:28, 36]().

### Media Library Picker Data Flow

```mermaid
graph TD
    A[User opens MediaLibraryPicker] --> B{props.open = true}
    B --> C[watch(props.open)]
    C -- "immediate: true" --> D[load(true) - reset = true]

    subgraph "load() function"
        D --> E[Increment requestId]
        E --> F[Set loading = true, error = '']
        F --> G{props.kind == 'audio'?}
        G -- Yes --> H[api.audioReferences(page, search)]
        G -- No --> I[api.digitalHumans(page, search)]
        H --> J{Response received}
        I --> J
        J -- "currentRequestId == requestId" --> K[Update items.value, pages.value]
        J -- "currentRequestId != requestId" --> L[Discard old response]
        K --> M[Set loading = false]
        M --> N[Render items in grid]
        N -- "User clicks 'Load More'" --> O[loadMore()]
        O --> P[Increment page.value]
        P --> Q[load()]
        N -- "User types in search" --> R[search.value updated]
        R -- "User clicks 'Search'" --> S[submitSearch()]
        S --> T[load(true)]
    end

    N -- "User clicks an item" --> U[emit('choose', item)]
    N -- "User clicks 'Close'" --> V[emit('close')]
```
Sources:
- [web/src/features/workbench/components/MediaLibraryPicker.vue:1-73]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:10]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:34]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:26]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:28]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:36]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:60]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:15]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:45]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:69]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:67]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:39]()
- [web/src/features/workbench/components/MediaLibraryPicker.vue:61]()
- [web/src/features/workbench/components/MediaLibraryPicker.spec.ts]()

## Prompt Editor Panel & Action Registry

The `WorkbenchPromptEditorPanel.vue` component [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:8]() provides a rich-text editor for node prompts, supporting mentions and integrating with an action registry for node-specific operations.

### Prompt Editor Panel

The panel is a dialog (`role="dialog"`) that appears anchored to a specific node on the canvas [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-32](). It displays a `label`, `placeholder`, and `hint` based on its `config` prop [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:10-21]().

Key features include:
- **Positioning**: It dynamically adjusts its position to stay anchored below the associated node, even when the canvas pans [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-52]().
- **Mentions**: While not explicitly shown in the provided snippets, the `mentions` prop [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:42]() suggests support for rich-text mentions within the prompt.
- **Action Bar**: The panel includes an extensible bottom action bar where node-specific actions and controls can be rendered [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:54-106]().

### Prompt Action Registry

The `workbenchPromptActionRegistry` [web/src/features/workbench/prompt/promptActionRegistry.ts]() is a mechanism to dynamically register and retrieve actions associated with specific nodes. This allows for context-sensitive controls within the prompt editor panel.

- **Registration**: Actions are registered using `registry.register('node-key', actionConfig)` [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:64](). An action configuration includes an `id`, `label`, `enabled` and `busy` states, `progress`, and an array of `controls`.
- **Controls**: Controls can be custom Vue components, such as `MediaGenerationModelSelector` or `ImageGenerationParameterPanel` [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:71, 84](), allowing for highly customizable UI elements within the action bar. Each control has a `modelValue` and an `updateModelValue` function for two-way data binding.
- **Execution**: An action can have a `run` function [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:105]() that is invoked when the action button is clicked.

This registry pattern allows for a flexible and extensible prompt editing experience, where the available actions and controls adapt to the type and state of the node being edited.

#### Prompt Editor Panel & Action Registry Diagram

```mermaid
graph TD
    A[User selects Node on Canvas] --> B{WorkbenchPromptEditorPanel.vue}
    B -- "nodeKey, config, modelValue, materials, mentions" --> C[Render Prompt Editor]

    subgraph "Prompt Editor Panel"
        C --> D[Textarea for Prompt Input]
        C --> E[Action Bar]
        E -- "Uses workbenchPromptActionRegistry" --> F[Registered Actions & Controls]
        F -- "e.g., MediaGenerationModelSelector" --> G[Model Selection UI]
        F -- "e.g., ImageGenerationParameterPanel" --> H[Parameter Settings UI]
        F -- "run() method" --> I[Execute Node-Specific Action]
    end

    subgraph "workbenchPromptActionRegistry"
        J[createWorkbenchPromptActionRegistry()] --> K[Registry Instance]
        K -- "register(nodeKey, actionConfig)" --> L[Store Actions for Node]
        L -- "actionConfig: id, label, enabled, busy, progress, controls[], run()" --> K
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:8]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-32]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:10-21]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:23-52]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:42]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:54-106]()
- [web/src/features/workbench/prompt/promptActionRegistry.ts]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:64]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:71]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:84]()
- [web/src/features/workbench/components/__tests__/WorkbenchPromptEditorPanel.test.ts:105]()

## Workbench Node Frame

The `WorkbenchNodeFrame.vue` component [web/src/features/workbench/components/WorkbenchNodeFrame.vue]() serves as a generic wrapper for all node types on the creative canvas. It provides a consistent visual structure and common functionalities such as selection indication, a header, and a toolbar for node-specific actions.

Nodes like `VideoResultNode.vue` [web/src/features/workbench/nodes/VideoResultNode.vue:57](), `NoteNode.vue` [web/src/features/workbench/nodes/NoteNode.vue:86](), and `SectionNode.vue` [web/src/features/workbench/nodes/SectionNode.vue:89]() utilize this frame to maintain a unified look and feel.

Key aspects of `WorkbenchNodeFrame`:
- **Selection State**: It visually indicates when a node is selected, often by applying a specific CSS class.
- **Header**: Provides a consistent header area for displaying node titles and status information.
- **Meta Information**: Allows for displaying additional metadata, such as media size in `VideoResultNode` [web/src/features/workbench/nodes/VideoResultNode.vue:61-63]().
- **Toolbar Actions**: Offers a slot (`#toolbar-actions`) for node-specific buttons or controls, like the download button in `VideoResultNode` [web/src/features/workbench/nodes/VideoResultNode.vue:64-75]().
- **Content Area**: A main slot for the node's unique content.

The `docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:247-252]() document specifies that `WorkbenchNodeFrame.vue` should unify the selected state toolbar, including node information, color, pinning, etc.

### Example: VideoResultNode using WorkbenchNodeFrame

The `VideoResultNode.vue` component [web/src/features/workbench/nodes/VideoResultNode.vue:1-93]() wraps its content within `WorkbenchNodeFrame` [web/src/features/workbench/nodes/VideoResultNode.vue:57-60]().
- It passes `data` props to the frame, including `kind`, `title`, `status`, and styling flags like `body_flush`, `floating_header`, and `borderless_media`.
- It uses the `#meta` slot to display `mediaSizeLabel` [web/src/features/workbench/nodes/VideoResultNode.vue:61-63]().
- It uses the `#toolbar-actions` slot to provide a download button for the video result [web/src/features/workbench/nodes/VideoResultNode.vue:64-75]().

This modular approach ensures consistency across different node types while allowing for specialized functionality within each node.

Sources:
- [web/src/features/workbench/components/WorkbenchNodeFrame.vue]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:57]()
- [web/src/features/workbench/nodes/NoteNode.vue:86]()
- [web/src/features/workbench/nodes/SectionNode.vue:89]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:247-252]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:1-93]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:57-60]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:61-63]()
- [web/src/features/workbench/nodes/VideoResultNode.vue:64-75]()
- [web/src/features/workbench/components/WorkbenchNodeFrame.spec.ts]()

## Select Components

The `WorkbenchSelect.vue` component [web/src/features/workbench/components/WorkbenchSelect.vue:1-159]() provides a custom dropdown select input for use within the workbench. It is designed to be accessible and to handle positioning within the Vue Flow canvas environment.

Key features:
- **Custom Styling**: Allows for custom styling and icon integration for each option [web/src/features/workbench/components/WorkbenchSelect.vue:140-142]().
- **Keyboard Navigation**: Supports keyboard navigation (up/down arrows, Home/End, Escape) for accessibility [web/src/features/workbench/components/WorkbenchSelect.vue:114-116, 133-137]().
- **Dynamic Placement**: The dropdown menu can open either below or above the trigger button, depending on available space, to ensure it remains visible within the canvas or panel boundaries [web/src/features/workbench/components/WorkbenchSelect.vue:26-38](). This is handled by `updatePlacement` [web/src/features/workbench/components/WorkbenchSelect.vue:26]().
- **Exclusive Popover**: Uses `claimExclusivePopover` [web/src/features/workbench/components/WorkbenchSelect.vue:42]() to ensure only one select dropdown is open at a time, preventing overlapping UI elements.
- **Props**: Takes `modelValue`, `options` (an array of `{ label, value, disabled, icon }`), `label`, `placeholder`, `iconOnly`, and `fallbackIcon` [web/src/features/workbench/components/WorkbenchSelect.vue:9-16]().

This component is used in various places where a custom selection input is needed, such as for selecting asset types or model configurations. For example, `assetTypePresentationOptions` [web/src/features/workbench/components/assetTypePresentation.ts:13]() defines the options for asset type selection, including their labels and icons.

Sources:
- [web/src/features/workbench/components/WorkbenchSelect.vue:1-159]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:140-142]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:114-116]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:133-137]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:26-38]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:26]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:42]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:9-16]()
- [web/src/features/workbench/components/assetTypePresentation.ts:13]()

## Workbench CSS

The styling for the workbench components is primarily defined in `web/src/features/workbench/styles/workbench.css`. This file is responsible for matching dimensions, new node/dialog styles, and responsive behavior [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:61]().

Specific examples of CSS application can be seen in components like:
- `WorkbenchToolbar.vue`: The main toolbar has a `workbench-toolbar` class [web/src/features/workbench/components/WorkbenchToolbar.vue:125]() that applies styles for its layout and interaction.
- `NoteNode.vue`: Uses `workbench-note` class [web/src/features/workbench/nodes/NoteNode.vue:86]() for its overall styling and `noteStyle` computed property [web/src/features/workbench/nodes/NoteNode.vue:19]() to apply dynamic background colors.
- `SectionNode.vue`: Uses `workbench-section` class [web/src/features/workbench/nodes/SectionNode.vue:89]() and `backgroundStyle` computed property [web/src/features/workbench/nodes/SectionNode.vue:21]() for its visual presentation, including dynamic colors and borders.
- `WorkbenchSelect.vue`: Uses `workbench-select` class [web/src/features/workbench/components/WorkbenchSelect.vue:99]() for its custom dropdown styling, with additional classes like `is-open` and `is-above` [web/src/features/workbench/components/WorkbenchSelect.vue:100]() for state-dependent visual changes.

The `nodrag` and `nowheel` classes are frequently applied to elements within nodes and toolbars [web/src/features/workbench/components/WorkbenchToolbar.vue:125](), [web/src/features/workbench/nodes/NoteNode.vue:87](), [web/src/features/workbench/nodes/NoteNode.vue:102](), [web/src/features/workbench/nodes/SectionNode.vue:90](), [web/src/features/workbench/nodes/SectionNode.vue:113](), [web/src/features/workbench/components/WorkbenchSelect.vue:99](), [web/src/features/workbench/components/WorkbenchSelect.vue:108]() to prevent Vue Flow from interpreting interactions with these elements as canvas dragging or zooming.

Sources:
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:61]()
- [web/src/features/workbench/components/WorkbenchToolbar.vue:125]()
- [web/src/features/workbench/nodes/NoteNode.vue:86]()
- [web/src/features/workbench/nodes/NoteNode.vue:19]()
- [web/src/features/workbench/nodes/SectionNode.vue:89]()
- [web/src/features/workbench/nodes/SectionNode.vue:21]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:99]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:100]()
- [web/src/features/workbench/components/WorkbenchToolbar.vue:125]()
- [web/src/features/workbench/nodes/NoteNode.vue:87]()
- [web/src/features/workbench/nodes/NoteNode.vue:102]()
- [web/src/features/workbench/nodes/SectionNode.vue:90]()
- [web/src/features/workbench/nodes/SectionNode.vue:113]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:99]()
- [web/src/features/workbench/components/WorkbenchSelect.vue:108]()

---

# Page: Creation Agent UI

# 4.5. Creation Agent UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- controllers/creation_agent.py
- schemas/creation_agent.py
- services/creation_agent/object_state.py
- services/creation_agent/sessions.py
- test/test_auth/test_creation_agent_scoping.py
- test/test_services/test_creation_agent_crud.py
- test/test_services/test_creation_agent_defaults.py
- test/test_services/test_creation_agent_handler.py
- web/src/components/AppSettingsCard.vue
- web/src/features/creation-agent/AgentComposer.vue
- web/src/features/creation-agent/AgentConversationMenu.vue
- web/src/features/creation-agent/AgentQueryResults.vue
- web/src/features/creation-agent/AgentSettingsPanel.spec.ts
- web/src/features/creation-agent/AgentSettingsPanel.vue
- web/src/features/creation-agent/AgentTargetPicker.spec.ts
- web/src/features/creation-agent/AgentTargetPicker.vue
- web/src/features/creation-agent/AgentUsageDetails.vue
- web/src/features/creation-agent/CreationAgentPanel.spec.ts
- web/src/features/creation-agent/PromptChangeCard.vue
- web/src/features/creation-agent/workspace.ts

</details>



The Creation Agent UI provides an interactive interface for users to leverage AI for modifying and generating content within their projects. This page details the key components of the Creation Agent UI, including the `CreationAgentPanel`, its associated Vuex store, the `AgentComposer`, `AgentTargetPicker`, `AgentConversationMenu`, `AgentSettingsPanel`, `AgentQueryResults`, and `PromptChangeCard` components.

## CreationAgentPanel

The `CreationAgentPanel.vue` component serves as the main container for the Creation Agent's user interface. It orchestrates the display of conversation history, the message composer, target selection, and various settings.

The panel initializes by fetching agent capabilities and conversation history. It uses a Pinia store, `useCreationAgentStore`, to manage its state, including messages, current run status, and selected targets.

Key functionalities include:
*   **Message Display**: Shows user prompts and assistant responses, grouped by conversation turns.
*   **Composer Integration**: Embeds the `AgentComposer` for user input.
*   **Target Selection**: Integrates `AgentTargetPicker` for specifying objects the agent should modify.
*   **Conversation Management**: Provides a menu for switching between and creating new conversations.
*   **Settings Access**: Links to the `AgentSettingsPanel` for configuring agent behavior.
*   **Activity Indicators**: Displays status messages and progress during agent runs.

The panel handles user interactions such as sending messages, stopping ongoing runs, and managing conversation history. It also displays `PromptChangeCard` components to visualize changes made by the agent and `AgentQueryResults` for tool outputs.

Sources:
*   [web/src/features/creation-agent/CreationAgentPanel.spec.ts:5-6]()

## Creation Agent Store

The `useCreationAgentStore` (defined in `web/src/features/creation-agent/store.ts`) is a Pinia store that manages the state and logic for the Creation Agent. It centralizes data related to conversations, messages, agent capabilities, and ongoing tasks.

Key responsibilities of the store include:
*   **Conversation Management**: Stores the list of `AgentConversationOut` objects, the currently active conversation, and handles creating new conversations and loading messages for a selected conversation.
*   **Message History**: Maintains an array of `AgentMessageOut` objects representing the chat history.
*   **Agent Capabilities**: Stores `AgentCapabilities` such as available models and maximum target limits, fetched from the backend.
*   **Task State**: Tracks the `currentRun` (an `AgentRunOut` object) and its status, including `statusText` and `progress`.
*   **User Input**: Manages the `composerText` and `selectedModelId` for the `AgentComposer`.
*   **Target Selection**: Stores `selectedTargets` (a list of `AgentTargetOption`) and `writeScope` for agent operations.
*   **API Interactions**: Orchestrates calls to `agentApi` for fetching data, sending messages, and managing tasks.
*   **SSE Subscription**: Manages a Server-Sent Events (SSE) subscription (`runSubscription`) to receive real-time updates on agent task progress and results.

The store provides actions like `send` (to submit a user message), `stop` (to cancel an ongoing task), `newConversation`, `loadConversation`, and `loadMessages`. It also includes getters for computed properties like `canSend` and `isBusy`.

Sources:
*   [web/src/features/creation-agent/CreationAgentPanel.spec.ts:8-9]()
*   [web/src/features/creation-agent/workspace.ts:15-16]()

## AgentComposer

The `AgentComposer.vue` component provides the input interface for users to send messages to the Creation Agent. It's built around the `XSender` component from `vue-element-plus-x`.

Key features:
*   **Rich Text Input**: Allows users to type their creative requests.
*   **Model Selection**: Provides a dropdown to select the AI model to be used for the agent's response, based on available `AgentCapabilities['models']`.
*   **Send/Stop Actions**: A button to send the message or stop an ongoing agent run.
*   **State Management**: Binds `modelValue` for the message content and `modelId` for the selected model.
*   **Disabled State**: Disables input and actions when the agent is busy or submitting.
*   **Accessibility**: Sets `aria-label` and `role` attributes for improved accessibility.

The component uses a `MutationObserver` to ensure the underlying `XSender` editor is properly initialized and accessible.

Sources:
*   [web/src/features/creation-agent/AgentComposer.vue:1-124]()
*   [web/src/features/creation-agent/CreationAgentPanel.spec.ts:19-23]()

## AgentTargetPicker

The `AgentTargetPicker.vue` component allows users to select specific "targets" (assets, asset variants, or scenes) that the Creation Agent should focus on. It's implemented as an `ElPopover` containing a search and filter interface.

Key functionalities:
*   **Target Listing**: Displays a list of available `AgentTargetOption` objects, which include `AgentTarget` (kind and ID), label, and asset type.
*   **Filtering**: Users can filter targets by category (e.g., 'character', 'setting', 'prop', 'scene', 'all', 'selected') and by search query.
*   **Selection**: Checkboxes allow users to select multiple targets, up to a defined `limit`.
*   **Pending Constraints**: Shows any `pending_constraints` associated with a target, indicating rules that need to be addressed.
*   **Loading/More**: Displays loading indicators and a "Load more" button if `hasMore` targets are available.
*   **Accessibility**: Uses `aria-label` and `role` attributes for better accessibility.

The `targetKey` utility function (`workspace.ts:13`) is used to create a unique string identifier for each target, combining its `kind` and `id`.

Sources:
*   [web/src/features/creation-agent/AgentTargetPicker.vue:1-88]()
*   [web/src/features/creation-agent/AgentTargetPicker.spec.ts:4-15]()
*   [web/src/features/creation-agent/workspace.ts:13]()

## AgentConversationMenu

The `AgentConversationMenu.vue` component (not fully provided, but referenced in `CreationAgentPanel.spec.ts`) is responsible for managing and displaying the user's conversation history with the Creation Agent. It typically includes:
*   A list of past conversations, allowing users to switch between them.
*   An option to start a new conversation.
*   Functionality to delete or restore conversations.

It interacts with the `useCreationAgentStore` to load and manage conversation data.

Sources:
*   [web/src/features/creation-agent/CreationAgentPanel.spec.ts:83-87]()

## AgentSettingsPanel

The `AgentSettingsPanel.vue` component provides a user interface for configuring the Creation Agent's behavior and resource limits. It's presented as an `AppSettingsCard`.

Configuration options are grouped into "对话用量" (Conversation Usage) and "记忆与上下文" (Memory and Context). These settings correspond to the fields in the `AgentConfiguration` schema.

Key configurable parameters include:
*   `enabled`: A switch to enable or disable the Creation Agent.
*   `max_targets`: Maximum number of objects the agent can modify per turn.
*   `request_limit`: Maximum model calls per turn.
*   `tool_calls_limit`: Maximum tool calls per turn.
*   `timeout_seconds`: Agent run timeout.
*   `max_output_tokens`: Maximum output tokens for a single response.
*   `total_tokens_limit`: Total token usage limit per turn.
*   `working_input_tokens`: Budget for working context.
*   `max_context_characters`: Maximum characters for context.
*   `compaction_trigger_ratio`: Ratio at which context compaction is triggered.
*   `compaction_target_ratio`: Target ratio after context compaction.
*   `history_runs`: Number of recent conversation turns to remember.
*   `context_page_characters`: Length of each page read from context.
*   `summary_output_tokens`: Output token limit for summaries.
*   `summary_timeout_seconds`: Timeout for summary generation.

The panel fetches the current configuration using `agentApi.configuration()` and allows users to update it via `agentApi.updateConfiguration()`. Changes are saved to the backend, which uses the `AgentSettings` model to persist these configurations. The `AgentConfiguration` Pydantic schema defines the structure and validation rules for these settings, including a `model_validator` to ensure `compaction_target_ratio` is less than `compaction_trigger_ratio`. The `stored_agent_configuration` function handles upgrading legacy configurations.

### Agent Configuration Data Flow

```mermaid
graph TD
    User[User Interface] -->|Modifies settings| AgentSettingsPanel.vue
    AgentSettingsPanel.vue -->|Calls updateConfiguration| agentApi.updateConfiguration()
    agentApi.updateConfiguration() -->|HTTP POST /api/agent/configuration| controllers.creation_agent.update_configuration()
    controllers.creation_agent.update_configuration() -->|Updates AgentSettings model| services.creation_agent.sessions.update_agent_configuration()
    services.creation_agent.sessions.update_agent_configuration() --> AgentSettings[AgentSettings Model]
    AgentSettings -->|Persists to DB| Database[(Database)]

    Database -->|Loads AgentSettings| services.creation_agent.sessions.agent_configuration()
    services.creation_agent.sessions.agent_configuration() -->|Returns AgentConfiguration schema| controllers.creation_agent.get_configuration()
    controllers.creation_agent.get_configuration() -->|HTTP GET /api/agent/configuration| agentApi.configuration()
    agentApi.configuration() -->|Populates form| AgentSettingsPanel.vue
```
Sources:
*   [web/src/features/creation-agent/AgentSettingsPanel.vue:1-113]()
*   [schemas/creation_agent.py:33-62]()
*   [schemas/creation_agent.py:64-70]()
*   [test/test_services/test_creation_agent_defaults.py:7-21]()
*   [test/test_services/test_creation_agent_defaults.py:31-39]()
*   [web/src/features/creation-agent/AgentSettingsPanel.spec.ts:8-12]()
*   [web/src/features/creation-agent/AgentSettingsPanel.spec.ts:20-27]()
*   [web/src/features/creation-agent/AgentSettingsPanel.spec.ts:29-48]()
*   [web/src/components/AppSettingsCard.vue:1-34]()

## AgentQueryResults

The `AgentQueryResults.vue` component (not fully provided, but referenced in `schemas/creation_agent.py`) is responsible for displaying the results of queries performed by the Creation Agent. When the agent uses tools to retrieve information about project entities (like assets, variants, scenes, or chapters), these results are presented here.

The data structure for these results is defined by `CreationQueryResultOut` and `CreationQueryItemOut`.

Sources:
*   [schemas/creation_agent.py:149-161]()

## Usage and Prompt Change Cards

### PromptChangeCard

The `PromptChangeCard.vue` component (not fully provided, but referenced in `schemas/creation_agent.py`) visualizes the specific changes made by the Creation Agent to project entities. Each card represents a set of modifications resulting from an agent's action.

The data for these cards is structured by `PromptChangeOut` and `PromptChangeItemOut`. Each `PromptChangeItemOut` details:
*   `kind`: The type of entity changed (asset, variant, scene).
*   `operation`: The action performed ('create', 'update', 'delete').
*   `target_id`: The ID of the modified entity.
*   `before`: The state of the entity before the change.
*   `after`: The state of the entity after the change.
*   `recovery`: Data needed to revert the change.
*   `constraint_ids`: IDs of any constraints related to this change.

This component allows users to understand what the agent has altered and potentially revert those changes.

### AgentUsageDetails

The `AgentUsageDetails.vue` component (not fully provided, but referenced in `schemas/creation_agent.py`) displays the resource consumption of an agent run. This includes details like:
*   Token usage (input, output, total).
*   Number of model calls.
*   Tool calls.
*   Any errors or warnings related to usage.

The `usage` field within `AgentRunOut` and `AgentMessageOut` provides the raw data for this component.

### Agent Run Data Flow and Change Tracking

```mermaid
graph TD
    UserMessage[User Message] --> AgentComposer[AgentComposer.vue]
    AgentComposer -->|AgentRunRequest| services.creation_agent.sessions.submit()
    services.creation_agent.sessions.submit() --> AiTaskExecutor[ai_task_executor]
    AiTaskExecutor --> CreationAgentTaskHandler[CreationAgentTaskHandler]
    CreationAgentTaskHandler -->|Calls LLM with tools| LLM[LLM (e.g., DeepSeek)]
    LLM -->|Tool calls (e.g., update_storyboard_prompt)| services.creation_agent.object_state.apply_changes()
    services.creation_agent.object_state.apply_changes() --> PromptChange[PromptChange Model]
    PromptChange --> Database[(Database)]
    CreationAgentTaskHandler -->|Generates response| AgentMessage[AgentMessage Model]
    AgentMessage --> Database

    Database -->|Fetches changes and usage| CreationAgentPanel.vue
    CreationAgentPanel.vue --> PromptChangeCard[PromptChangeCard.vue]
    CreationAgentPanel.vue --> AgentUsageDetails[AgentUsageDetails.vue]
    CreationAgentPanel.vue --> AgentQueryResults[AgentQueryResults.vue]
```
Sources:
*   [schemas/creation_agent.py:126-139]()
*   [schemas/creation_agent.py:141-147]()
*   [schemas/creation_agent.py:163-173]()
*   [schemas/creation_agent.py:175-185]()
*   [services/creation_agent/sessions.py:89-122]()
*   [test/test_services/test_creation_agent_handler.py:36-91]()

---

# Page: Settings, Members & Profile Pages

# Settings, Members & Profile Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/team.py
- controllers/team.py
- test/test_auth/test_team_management.py
- web/src/api.ts
- web/src/pages/ConfigPage.spec.ts
- web/src/pages/ConfigPage.vue
- web/src/pages/MembersPage.spec.ts
- web/src/pages/MembersPage.vue
- web/src/pages/ProfilePage.vue
- web/src/pages/TeamsPage.vue
- web/src/pages/UsersPage.vue
- web/src/types.ts

</details>



This page details the implementation of the frontend UI for managing AI model configurations, general application settings, and user/team administration. It covers the `ConfigPage` for AI model and general settings, `MembersPage` for team member management, `TeamsPage` for super-admin team oversight, and `ProfilePage` for individual user settings.

## AI Model Configuration (`ConfigPage`)

The `ConfigPage.vue` component [web/src/pages/ConfigPage.vue:1-889]() provides an interface for managing AI model configurations. This includes LLM, image generation, and video generation models. Users with appropriate roles (team admins or super admins) can create, edit, and delete model configurations, specifying their capabilities, pricing, and API endpoints.

### Model Categories and Task Types

The page categorizes AI models into 'llm', 'image', and 'video' based on their primary function [web/src/pages/ConfigPage.vue:38-75](). Each category is associated with specific `AiTaskTypeEnum` values, which define the tasks the model can perform. For example, LLM models handle tasks like content understanding, character extraction, and storyboard generation.

| Category ID | Label (English) | Description (English) | Associated `AiTaskTypeEnum` values | Icon |
| :---------- | :-------------- | :-------------------- | :--------------------------------- | :--- |
| `llm`       | LLM Large Model | Responsible for script understanding, character extraction, storyboard text generation, and source video breakdown. | 1 (Content Understanding & Character Extraction), 3 (Storyboard Planning & Prompt), 5 (Project Analysis), 6 (Remake), 7 (Creative Assistant) | `Bot` |
| `image`     | Image Generation Model | Responsible for character design, scene concept art, and consistent reference image generation. | 2 (Character & Scene Reference Images) | `Image` |
| `video`     | Video Model | Responsible for scene clip generation, dynamic shots, and final video synthesis. | 4 (Video Clip Generation) | `Video` |

Sources:
* [web/src/pages/ConfigPage.vue:38-75]()
* [web/src/pages/ConfigPage.vue:113-123]()

### Configuration Management

The `ConfigPage` allows users to:
*   **View Configurations**: Filter and display AI model configurations based on their category (`selectedCategoryId`) [web/src/pages/ConfigPage.vue:119]().
*   **Create New Configurations**: A dialog (`showCreate`) allows input for `task_types`, `name`, `base_url`, `api_key`, `model`, `api_protocol`, `image_model_type`, `video_model_type`, `concurrency`, and various capability flags like `supports_json_output` and `supports_tool_calls` [web/src/pages/ConfigPage.vue:106-111]().
*   **Edit Existing Configurations**: The `editingConfigId` reactive variable tracks which configuration is being edited [web/src/pages/ConfigPage.vue:108]().
*   **Delete Configurations**: Users can remove configurations.
*   **Manage Pricing**: Model pricing details, including input/output costs, tier prices, and video reference prices, can be configured [web/src/pages/ConfigPage.vue:126-155]().
*   **Scope**: Configurations can be `official` (platform-wide) or `team`-scoped. Team administrators can only manage `team`-scoped configurations [web/src/pages/ConfigPage.vue:99-102](). Super administrators can manage both [web/src/pages/ConfigPage.spec.ts:89-120]().

### Data Flow for AI Model Configuration

The `ConfigPage` interacts with the backend API via `web/src/api.ts` to perform CRUD operations on `AiModelConfig` objects.

```mermaid
graph TD
    subgraph Frontend (web/src/pages/ConfigPage.vue)
        A[User Interaction] --> B{Selected Category}
        B -- "Filter configs" --> C[Display Config List]
        C -- "Edit/Create Config" --> D[Config Form]
        D -- "Submit Form" --> E[Call API]
    end

    subgraph Backend (API Endpoints)
        E -- "api.configs()" --> F[GET /api/configs]
        E -- "api.createConfig()" --> G[POST /api/configs]
        E -- "api.updateConfig()" --> H[PATCH /api/configs/{id}]
        E -- "api.deleteConfig()" --> I[DELETE /api/configs/{id}]
        E -- "api.enums()" --> J[GET /api/enums]
        E -- "api.generationCapabilities()" --> K[GET /api/ai/capabilities]
    end

    subgraph Data Storage
        F -- "Read AiModelConfig" --> L[Database]
        G -- "Create AiModelConfig" --> L
        H -- "Update AiModelConfig" --> L
        I -- "Delete AiModelConfig" --> L
        J -- "Read Enum Values" --> L
        K -- "Read Capabilities" --> L
    end

    L -- "Return Data" --> C
    L -- "Return Data" --> D
```

Sources:
* [web/src/pages/ConfigPage.vue:29]()
* [web/src/api.ts:3]()
* [web/src/pages/ConfigPage.vue:119]()
* [web/src/pages/ConfigPage.vue:106-111]()
* [web/src/pages/ConfigPage.vue:108]()
* [web/src/pages/ConfigPage.vue:126-155]()
* [web/src/pages/ConfigPage.vue:99-102]()
* [web/src/pages/ConfigPage.spec.ts:89-120]()

## General Configuration (`ConfigPage`)

The `ConfigPage` also includes a section for general application settings [web/src/pages/ConfigPage.vue:78](). This typically involves settings that are not specific to AI models but affect the overall application behavior, such as the default prompt language.

### General Settings Management

The `generalConfig` reactive variable holds the current general settings [web/src/pages/ConfigPage.vue:91](). The `savingGeneral` flag manages the loading state during updates [web/src/pages/ConfigPage.vue:96]().

Sources:
* [web/src/pages/ConfigPage.vue:78]()
* [web/src/pages/ConfigPage.vue:91]()
* [web/src/pages/ConfigPage.vue:96]()

## Team and Member Management (`MembersPage`, `TeamsPage`)

The platform supports multi-tenancy with teams and role-based access control (RBAC). `MembersPage.vue` and `TeamsPage.vue` provide the administrative interfaces for managing these aspects.

### `MembersPage` (Team Member Management)

The `MembersPage.vue` component [web/src/pages/MembersPage.vue:1-279]() allows team administrators to manage members within their team. Super administrators can manage members across all teams.

#### Key Features:
*   **Member Listing**: Displays a paginated list of team members, including their username, nickname, role, status, total cost, and cost limit [web/src/pages/MembersPage.vue:200-202]().
*   **Invite Members**: Team administrators can generate invitation links with a specified role (`creator`, `viewer`, `admin`) [web/src/pages/MembersPage.vue:181-194](). These links are valid for 24 hours and allow new users to register and join the team, or existing users to join.
*   **Change Role**: Administrators can update a member's role within the team [web/src/pages/MembersPage.vue:101-109]().
*   **Toggle Status**: Members can be enabled or disabled (e.g., suspended) [web/src/pages/MembersPage.vue:111-119]().
*   **Set Cost Limit**: Administrators can set a cumulative spending limit for individual members [web/src/pages/MembersPage.vue:121-135]().
*   **Remove Member**: Members can be removed from the team [web/src/pages/MembersPage.vue:137-147]().
*   **Reset Password**: Administrators can reset a member's password [web/src/pages/MembersPage.vue:149-158]().
*   **Self-Management Restrictions**: Users cannot modify their own role, status, cost limit, or remove themselves from the team [web/src/pages/MembersPage.spec.ts:140-162](), [controllers/team.py:105-106](), [controllers/team.py:126-127](), [controllers/team.py:139-140]().

#### Data Flow for Member Management

```mermaid
graph TD
    subgraph Frontend (web/src/pages/MembersPage.vue)
        A[User Interaction] --> B{Admin Actions}
        B -- "Load Members" --> C[api.teamMembers()]
        B -- "Create Invite" --> D[api.createTeamInvite()]
        B -- "Update Role/Status" --> E[api.updateTeamMember()]
        B -- "Set Limit" --> F[api.setTeamMemberLimit()]
        B -- "Remove Member" --> G[api.removeTeamMember()]
        B -- "Reset Password" --> H[api.resetTeamMemberPassword()]
    end

    subgraph Backend (api/team.py)
        C --> I[GET /api/team/members]
        D --> J[POST /api/team/invites]
        E --> K[PATCH /api/team/members/{user_id}]
        F --> L[PUT /api/team/members/{user_id}/limit]
        G --> M[DELETE /api/team/members/{user_id}]
        H --> N[POST /api/team/members/{user_id}/reset-password]
    end

    subgraph Controller (controllers/team.py)
        I --> I_C[team_controller.members()]
        J --> J_C[team_controller.create_invite()]
        K --> K_C[team_controller.update_member()]
        L --> L_C[team_controller.set_member_limit()]
        M --> M_C[team_controller.remove_member()]
        N --> N_C[team_controller.reset_member_password()]
    end

    subgraph Data Models (auth/models.py)
        I_C --> O[TeamMember, User]
        J_C --> P[Invite]
        K_C --> O
        L_C --> O
        M_C --> O
        N_C --> O
    end

    O -- "Return Data" --> C
    P -- "Return Data" --> D
    O -- "Return Data" --> E
    O -- "Return Data" --> F
    O -- "Return Data" --> G
    O -- "Return Data" --> H
```

Sources:
* [web/src/pages/MembersPage.vue:1-279]()
* [web/src/pages/MembersPage.vue:200-202]()
* [web/src/pages/MembersPage.vue:181-194]()
* [web/src/pages/MembersPage.vue:101-109]()
* [web/src/pages/MembersPage.vue:111-119]()
* [web/src/pages/MembersPage.vue:121-135]()
* [web/src/pages/MembersPage.vue:137-147]()
* [web/src/pages/MembersPage.vue:149-158]()
* [web/src/pages/MembersPage.spec.ts:140-162]()
* [controllers/team.py:105-106]()
* [controllers/team.py:126-127]()
* [controllers/team.py:139-140]()
* [api/team.py:151-165]()
* [api/team.py:168-178]()
* [api/team.py:191-205]()
* [api/team.py:208-222]()
* [api/team.py:225-239]()
* [api/team.py:105-119]()

### `TeamsPage` (Super Administrator Team Management)

The `TeamsPage.vue` component [web/src/pages/TeamsPage.vue:1-252]() is accessible only to super administrators and provides a global view and management capabilities for all teams.

#### Key Features:
*   **Team Listing**: Displays a paginated list of all teams, including their name, owner, member count, member limit, balance, and status [web/src/pages/TeamsPage.vue:163-165]().
*   **Create Team**: Super administrators can create new teams, specifying a name, an owner user, and an optional member limit [web/src/pages/TeamsPage.vue:75-97]().
*   **Top Up Balance**: Super administrators can add funds to a team's balance [web/src/pages/TeamsPage.vue:99-110]().
*   **Toggle Status**: Teams can be enabled or disabled (e.g., suspended) [web/src/pages/TeamsPage.vue:112-120]().
*   **Rename Team**: Teams can be renamed [web/src/pages/TeamsPage.vue:122-131]().
*   **Set Member Limit**: The maximum number of members allowed in a team can be configured [web/src/pages/TeamsPage.vue:133-148]().
*   **Navigate to Members Page**: A link is provided to view and manage members of a specific team [web/src/pages/TeamsPage.vue:177]().

Sources:
* [web/src/pages/TeamsPage.vue:1-252]()
* [web/src/pages/TeamsPage.vue:163-165]()
* [web/src/pages/TeamsPage.vue:75-97]()
* [web/src/pages/TeamsPage.vue:99-110]()
* [web/src/pages/TeamsPage.vue:112-120]()
* [web/src/pages/TeamsPage.vue:122-131]()
* [web/src/pages/TeamsPage.vue:133-148]()
* [web/src/pages/TeamsPage.vue:177]()

## User Profile (`ProfilePage`)

The `ProfilePage.vue` component [web/src/pages/ProfilePage.vue:1-150]() allows individual users to view and manage their personal information and settings.

### Key Features:
*   **User Information**: Displays the user's display name, username, and registration date [web/src/pages/ProfilePage.vue:60-63]().
*   **Cost History**: Shows the user's total accumulated spending [web/src/pages/ProfilePage.vue:71-73]().
*   **Team Memberships**: Lists all teams the user is a member of, their role in each team, total cost within that team, and join date [web/src/pages/ProfilePage.vue:85-96]().
*   **Change Password**: Users can update their password by providing their old password and a new one [web/src/pages/ProfilePage.vue:101-114]().
*   **Logout**: Provides a button to log out of the application [web/src/pages/ProfilePage.vue:119]().
*   **Super Admin Indicator**: If the user is a super administrator, this is indicated on the profile page [web/src/pages/ProfilePage.vue:63]().

Sources:
* [web/src/pages/ProfilePage.vue:1-150]()
* [web/src/pages/ProfilePage.vue:60-63]()
* [web/src/pages/ProfilePage.vue:71-73]()
* [web/src/pages/ProfilePage.vue:85-96]()
* [web/src/pages/ProfilePage.vue:101-114]()
* [web/src/pages/ProfilePage.vue:119]()
* [web/src/pages/ProfilePage.vue:63]()

## User Management (`UsersPage`)

The `UsersPage.vue` component [web/src/pages/UsersPage.vue:1-232]() is exclusively for super administrators to manage all users on the platform.

### Key Features:
*   **Platform Statistics**: Displays overall statistics such as total user count, total user spending, total team count, and total unspent team balance [web/src/pages/UsersPage.vue:110-125]().
*   **User Listing**: Provides a paginated list of all users, including their username, nickname, type (super admin/normal), login status, registration time, total accumulated spending, and number of teams they belong to [web/src/pages/UsersPage.vue:131-152]().
*   **Create User**: Super administrators can manually create new user accounts with a username, nickname, and initial password [web/src/pages/UsersPage.vue:47-65]().
*   **Toggle Status**: Users can be enabled or disabled, affecting their ability to log in [web/src/pages/UsersPage.vue:67-75]().
*   **Remove User**: Users can be permanently deleted from the system, which also removes their team memberships and sessions [web/src/pages/UsersPage.vue:77-85]().
*   **Super Admin Protection**: Super administrator accounts cannot be disabled or removed through this interface [web/src/pages/UsersPage.vue:154-161]().

Sources:
* [web/src/pages/UsersPage.vue:1-232]()
* [web/src/pages/UsersPage.vue:110-125]()
* [web/src/pages/UsersPage.vue:131-152]()
* [web/src/pages/UsersPage.vue:47-65]()
* [web/src/pages/UsersPage.vue:67-75]()
* [web/src/pages/UsersPage.vue:77-85]()
* [web/src/pages/UsersPage.vue:154-161]()

## Frontend API Client (`api.ts`)

The `web/src/api.ts` file [web/src/api.ts:1-424]() serves as the central API client for the frontend. It defines functions for making HTTP requests to the backend, handling authentication, team scoping, and response parsing.

### Key Functions and Concepts:
*   `API_BASE`: Base URL for API requests, configurable via `VITE_API_BASE` environment variable [web/src/api.ts:7]().
*   `mediaUrl`: Helper to resolve media URLs, prepending the API base if necessary [web/src/api.ts:11-16]().
*   `getAuthToken`, `setAuthToken`, `clearAuthToken`: Manage the authentication token stored in `localStorage` [web/src/api.ts:27-35]().
*   `getActiveTeamId`, `setActiveTeamId`: Manage the active team ID for team-scoped requests [web/src/api.ts:39-47]().
*   `authHeaders`: Constructs request headers including `Authorization` (Bearer token) and `X-Team-Id` for team scoping [web/src/api.ts:50-56]().
*   `request`: A generic asynchronous function for making API calls, handling JSON content type, authentication, and error responses (including redirecting to login on 401 errors) [web/src/api.ts:59-72]().
*   `qs`: Utility for building query strings [web/src/api.ts:73-78]().
*   `uploadWithProgress`: Handles file uploads with progress tracking using `XMLHttpRequest` [web/src/api.ts:80-99]().
*   `requestAllPages`: Fetches all pages of a paginated API endpoint [web/src/api.ts:102-126]().
*   `streamRemakeProgress`: Establishes an SSE connection to stream remake progress updates [web/src/api.ts:128-163]().

Sources:
* [web/src/api.ts:1-424]()
* [web/src/api.ts:7]()
* [web/src/api.ts:11-16]()
* [web/src/api.ts:27-35]()
* [web/src/api.ts:39-47]()
* [web/src/api.ts:50-56]()
* [web/src/api.ts:59-72]()
* [web/src/api.ts:73-78]()
* [web/src/api.ts:80-99]()
* [web/src/api.ts:102-126]()
* [web/src/api.ts:128-163]()

## Frontend Type Definitions (`types.ts`)

The `web/src/types.ts` file [web/src/types.ts:1-461]() defines the TypeScript interfaces and enums used across the frontend application, ensuring type safety and consistency.

### Relevant Types for Settings, Members & Profile Pages:
*   `AiModelConfig`: Interface for AI model configuration objects, including `task_types`, `name`, `base_url`, `api_key`, `model`, `api_protocol`, `concurrency`, `scope`, and pricing details.
*   `GeneralConfig`: Interface for general application settings.
*   `TeamItem`: Represents a team, including `id`, `name`, `balance`, `member_limit`, `owner_user_id`, and `status`.
*   `MemberItem`: Represents a team member, including `user_id`, `username`, `nickname`, `role`, `status`, `total_cost`, and `cost_limit`.
*   `UserItem`: Represents a user, including `id`, `username`, `nickname`, `is_super_admin`, `status`, `total_cost`, and `team_count`.
*   `UserStats`: Aggregated statistics about users and teams.
*   `TeamRole`: Enum for team member roles (`admin`, `creator`, `viewer`).
*   `TaskStatusEnum`: Enum for the status of various asynchronous tasks.

Sources:
* [web/src/types.ts:1-461]()
* [web/src/types.ts:34]()
* [web/src/types.ts:34]()
* [web/src/types.ts:3]()
* [web/src/types.ts:3]()
* [web/src/types.ts:3]()
* [web/src/types.ts:3]()
* [web/src/types.ts:3]()
* [web/src/types.ts:2]()

---

# Page: Platform Services

# Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- api/billing.py
- api/config.py
- config.py
- controllers/billing.py
- controllers/config.py
- docs/superpowers/verification/2026-09-22-billing-conversation-view.md
- docs/team-auth-deployment.md
- services/billing/__init__.py
- services/billing/aggregation.py
- services/billing/pricing.py
- services/billing/record_view.py
- services/oss/__init__.py
- services/oss/aliyun.py
- services/oss/base.py
- services/reference/generator.py
- test/test_api/test_billing_api.py
- test/test_auth/test_rbac_matrix.py
- test/test_controllers/test_config_pricing_validation.py
- test/test_services/test_billing_conversation_records.py
- test/test_services/test_billing_pricing.py
- test/test_services/test_oss.py
- web/src/features/billing/BillingRecordDetails.spec.ts

</details>



This page provides a high-level overview of the cross-cutting backend services that support the NovelVids platform. These services handle fundamental aspects like media storage, AI model management, billing, authentication, and security. For detailed information on each topic, please refer to the linked child pages.

## Media Storage & File Uploads

The platform utilizes an abstraction layer for media storage, allowing for flexible integration with different storage providers. By default, the system uses local disk storage. However, it can be configured to use cloud-based object storage services like Aliyun OSS for improved scalability and performance. This setup enables direct uploads from the frontend, bypassing the backend server for large files, and uses internal endpoints for backend read/write operations to optimize traffic. Media URLs are resolved and normalized to ensure consistent access across the application.

For details, see [Media Storage & File Uploads](#5.1).

```mermaid
graph TD
    subgraph Frontend
        FE["Frontend Application"]
    end

    subgraph Backend
        API["API Endpoints (e.g., /api/file)"]
        OSS_SVC["services.oss.oss (OSSProvider)"]
        ALIYUN_PROV["AliyunProvider"]
        LOCAL_PROV["LocalProvider"]
    end

    subgraph Storage
        OSS_BUCKET["Aliyun OSS Bucket"]
        LOCAL_DISK["Local Disk (./media)"]
    end

    FE -- "Request Signed Policy" --> API
    API -- "make_upload_key()" --> OSS_SVC
    OSS_SVC -- "sign_form_upload()" --> ALIYUN_PROV
    ALIYUN_PROV -- "Returns Policy & Signature" --> API
    API -- "Returns Policy to Frontend" --> FE
    FE -- "Direct Upload (POST)" --> OSS_BUCKET
    
    FE -- "Request Media URL" --> API
    API -- "resolve_media_url()" --> OSS_SVC
    OSS_SVC -- "public_url()" --> ALIYUN_PROV
    ALIYUN_PROV -- "Returns Public URL" --> API
    API -- "Returns Public URL" --> FE
    FE -- "Access Media" --> OSS_BUCKET

    OSS_SVC -- "put_bytes(), get_bytes()" --> ALIYUN_PROV
    ALIYUN_PROV -- "Internal Endpoint" --> OSS_BUCKET

    OSS_SVC -- "Fallback" --> LOCAL_PROV
    LOCAL_PROV -- "Local File Operations" --> LOCAL_DISK

    style ALIYUN_PROV fill:#fff,stroke:#333,stroke-width:2px
    style LOCAL_PROV fill:#fff,stroke:#333,stroke-width:2px
    style OSS_SVC fill:#fff,stroke:#333,stroke-width:2px
    style OSS_BUCKET fill:#fff,stroke:#333,stroke-width:2px
    style LOCAL_DISK fill:#fff,stroke:#333,stroke-width:2px
    style API fill:#fff,stroke:#333,stroke-width:2px
    style FE fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [services/oss/base.py:24-109](), [services/oss/aliyun.py:22-56](), [test/test_services/test_oss.py:132-135](), [test/test_services/test_oss.py:143-155]()

The `OSSProvider` [services/oss/base.py:24-109]() interface defines the contract for object storage operations, including `sign_form_upload` [services/oss/base.py:33-37]() for frontend direct uploads, `public_url` [services/oss/base.py:39-40]() for public access, and `get_bytes`/`put_bytes` [services/oss/base.py:42-54]() for backend read/write. The `AliyunProvider` [services/oss/aliyun.py:22-56]() implements this for Aliyun OSS, handling policy generation and HMAC-SHA1 signing [services/oss/aliyun.py:119-119](). The `LocalProvider` [services/oss/base.py:111-115]() serves as the default when OSS is not enabled, storing files locally [config.py:95-95](). The `make_upload_key` [services/oss/base.py:17-21]() function generates unique keys for uploaded objects.

Sources: [services/oss/base.py:17-109](), [services/oss/aliyun.py:22-56](), [test/test_services/test_oss.py:132-135](), [test/test_services/test_oss.py:143-155]()

## AI Model Configuration & Capabilities

The platform manages AI model configurations through the `AiModelConfig` [controllers/config.py:5-6]() model, allowing for CRUD operations and scoping (official vs. team-specific). This system defines the capabilities of various AI models, such as image clarity and video resolutions, and validates pricing configurations against these capabilities. Model configurations can be seeded during application startup [config.py:91-91]().

For details, see [AI Model Configuration & Capabilities](#5.2).

```mermaid
graph TD
    subgraph Backend
        API_CONFIG["api.config (API Endpoints)"]
        AI_MODEL_CONFIG_CTRL["controllers.config.AiModelConfigController"]
        AI_MODEL_CONFIG["models.config.AiModelConfig"]
        IMAGE_CAPS["services.image_generation.capabilities"]
        VIDEO_CAPS["services.video.capabilities"]
        MODEL_RESOLUTION["services.model_resolution"]
        BILLING_CATALOG["services.billing.catalog"]
    end

    subgraph Database
        DB_AIMODELCONFIG["AiModelConfig Table"]
    end

    API_CONFIG -- "Create/Update AiModelConfig" --> AI_MODEL_CONFIG_CTRL
    AI_MODEL_CONFIG_CTRL -- "Validate Pricing & Capabilities" --> IMAGE_CAPS
    AI_MODEL_CONFIG_CTRL -- "Validate Pricing & Capabilities" --> VIDEO_CAPS
    AI_MODEL_CONFIG_CTRL -- "Validate Pricing & Capabilities" --> BILLING_CATALOG
    AI_MODEL_CONFIG_CTRL -- "CRUD Operations" --> AI_MODEL_CONFIG
    AI_MODEL_CONFIG -- "Persists" --> DB_AIMODELCONFIG

    API_CONFIG -- "Get Model Capabilities" --> AI_MODEL_CONFIG_CTRL
    AI_MODEL_CONFIG_CTRL -- "List Active Models" --> MODEL_RESOLUTION
    MODEL_RESOLUTION -- "Resolves Scoped Configs" --> AI_MODEL_CONFIG
    AI_MODEL_CONFIG -- "Reads" --> DB_AIMODELCONFIG
    AI_MODEL_CONFIG_CTRL -- "Returns Capabilities" --> API_CONFIG

    style API_CONFIG fill:#fff,stroke:#333,stroke-width:2px
    style AI_MODEL_CONFIG_CTRL fill:#fff,stroke:#333,stroke-width:2px
    style AI_MODEL_CONFIG fill:#fff,stroke:#333,stroke-width:2px
    style IMAGE_CAPS fill:#fff,stroke:#333,stroke-width:2px
    style VIDEO_CAPS fill:#fff,stroke:#333,stroke-width:2px
    style MODEL_RESOLUTION fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_CATALOG fill:#fff,stroke:#333,stroke-width:2px
    style DB_AIMODELCONFIG fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [controllers/config.py:5-6](), [controllers/config.py:8-16](), [controllers/config.py:22-87](), [api/config.py:127-135](), [config.py:91-91]()

## Billing & Usage Metering

The billing system tracks and aggregates usage of AI models and other platform resources. It includes a `ModelUsageRecord` [models/usage_record.py:7-7]() model to store detailed usage data, a pricing catalog (`VIDEO_PRICING` [services/billing/catalog.py:10-10]()) to determine costs, and aggregation logic for generating summaries and project-specific cost breakdowns. The system supports different billing units (e.g., tokens, seconds) and applies discounts. Balance consumption is managed, and an API (`/api/billing`) [test/test_api/test_billing_api.py:28-33]() is exposed for querying billing information, which is then displayed in the `BillingPage` UI.

For details, see [Billing & Usage Metering](#5.3).

```mermaid
graph TD
    subgraph Frontend
        BILLING_PAGE["BillingPage (UI)"]
    end

    subgraph Backend
        API_BILLING["api.billing (API Endpoints)"]
        BILLING_CTRL["controllers.billing"]
        BILLING_AGG["services.billing.aggregation"]
        BILLING_PRICING["services.billing.pricing"]
        BILLING_RECORD_VIEW["services.billing.record_view"]
        MODEL_USAGE_RECORD["models.usage_record.ModelUsageRecord"]
        AI_MODEL_CONFIG["models.config.AiModelConfig"]
    end

    subgraph Database
        DB_USAGE_RECORD["ModelUsageRecord Table"]
        DB_AIMODELCONFIG["AiModelConfig Table"]
    end

    BILLING_PAGE -- "Request Billing Summary/Records" --> API_BILLING
    API_BILLING -- "Calls" --> BILLING_CTRL
    BILLING_CTRL -- "Calls" --> BILLING_AGG
    BILLING_AGG -- "Queries" --> MODEL_USAGE_RECORD
    MODEL_USAGE_RECORD -- "Reads" --> DB_USAGE_RECORD
    BILLING_AGG -- "Aggregates Data" --> API_BILLING
    API_BILLING -- "Returns Data" --> BILLING_PAGE

    AI_TASK_EXEC["AI Task Executor"] -- "Records Usage" --> BILLING_PRICING
    BILLING_PRICING -- "Calculates Cost" --> MODEL_USAGE_RECORD
    MODEL_USAGE_RECORD -- "Writes" --> DB_USAGE_RECORD
    AI_MODEL_CONFIG -- "Provides Pricing" --> BILLING_PRICING
    AI_MODEL_CONFIG -- "Reads" --> DB_AIMODELCONFIG

    BILLING_AGG -- "Uses" --> BILLING_RECORD_VIEW

    style API_BILLING fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_CTRL fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_AGG fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_PRICING fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_RECORD_VIEW fill:#fff,stroke:#333,stroke-width:2px
    style MODEL_USAGE_RECORD fill:#fff,stroke:#333,stroke-width:2px
    style AI_MODEL_CONFIG fill:#fff,stroke:#333,stroke-width:2px
    style DB_USAGE_RECORD fill:#fff,stroke:#333,stroke-width:2px
    style DB_AIMODELCONFIG fill:#fff,stroke:#333,stroke-width:2px
    style AI_TASK_EXEC fill:#fff,stroke:#333,stroke-width:2px
    style BILLING_PAGE fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [services/billing/aggregation.py:27-68](), [services/billing/pricing.py:51-73](), [services/billing/pricing.py:76-82](), [services/billing/pricing.py:109-139](), [test/test_api/test_billing_api.py:28-33](), [models/usage_record.py:7-7]()

## Authentication, Teams & RBAC

The platform incorporates a robust authentication and authorization system, managed primarily within the `auth/` package. This includes an `AuthProvider` [docs/team-auth-deployment.md:198-201]() interface, security utilities, dependency injection for authentication context, and services for user and team management. When `AUTH_ENABLED` [config.py:103-103]() is true, the system enforces mandatory login and enables team functionalities, including user invitations, team-scoping of data, and Role-Based Access Control (RBAC). Security headers are also configurable to enhance protection.

For details, see [Authentication, Teams & RBAC](#5.4).

```mermaid
graph TD
    subgraph Frontend
        LOGIN_UI["Login/Registration UI"]
        TEAM_SWITCHER["Team Switcher"]
        ADMIN_UI["Admin/Settings UI"]
    end

    subgraph Backend
        API_AUTH["api.auth (Auth Endpoints)"]
        AUTH_DEPS["auth.deps (AuthContext, require_roles)"]
        AUTH_SERVICE["auth.service (User/Team Management)"]
        AUTH_PROVIDER["auth.provider (AuthProvider Interface)"]
        SECURITY_HEADERS["Security Headers Middleware"]
        USER_MODEL["models.user.User"]
        TEAM_MODEL["models.team.Team"]
        TEAM_MEMBER_MODEL["models.team.TeamMember"]
        USER_SESSION_MODEL["models.user_session.UserSession"]
    end

    subgraph Database
        DB_USERS["users Table"]
        DB_TEAMS["teams Table"]
        DB_TEAM_MEMBERS["team_members Table"]
        DB_USER_SESSIONS["user_sessions Table"]
    end

    LOGIN_UI -- "Login Request" --> API_AUTH
    API_AUTH -- "Authenticates" --> AUTH_SERVICE
    AUTH_SERVICE -- "Uses" --> AUTH_PROVIDER
    AUTH_SERVICE -- "Manages" --> USER_MODEL
    AUTH_SERVICE -- "Manages" --> TEAM_MODEL
    AUTH_SERVICE -- "Manages" --> TEAM_MEMBER_MODEL
    AUTH_SERVICE -- "Manages" --> USER_SESSION_MODEL
    USER_MODEL -- "Persists" --> DB_USERS
    TEAM_MODEL -- "Persists" --> DB_TEAMS
    TEAM_MEMBER_MODEL -- "Persists" --> DB_TEAM_MEMBERS
    USER_SESSION_MODEL -- "Persists" --> DB_USER_SESSIONS

    API_AUTH -- "Injects AuthContext" --> AUTH_DEPS
    AUTH_DEPS -- "Enforces RBAC" --> API_AUTH
    API_AUTH -- "Applies" --> SECURITY_HEADERS

    TEAM_SWITCHER -- "Sets X-Team-Id" --> API_AUTH
    API_AUTH -- "Scopes Data" --> AUTH_SERVICE

    ADMIN_UI -- "Manages Teams/Users" --> API_AUTH

    style API_AUTH fill:#fff,stroke:#333,stroke-width:2px
    style AUTH_DEPS fill:#fff,stroke:#333,stroke-width:2px
    style AUTH_SERVICE fill:#fff,stroke:#333,stroke-width:2px
    style AUTH_PROVIDER fill:#fff,stroke:#333,stroke-width:2px
    style SECURITY_HEADERS fill:#fff,stroke:#333,stroke-width:2px
    style USER_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style TEAM_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style TEAM_MEMBER_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style USER_SESSION_MODEL fill:#fff,stroke:#333,stroke-width:2px
    style DB_USERS fill:#fff,stroke:#333,stroke-width:2px
    style DB_TEAMS fill:#fff,stroke:#333,stroke-width:2px
    style DB_TEAM_MEMBERS fill:#fff,stroke:#333,stroke-width:2px
    style DB_USER_SESSIONS fill:#fff,stroke:#333,stroke-width:2px
    style LOGIN_UI fill:#fff,stroke:#333,stroke-width:2px
    style TEAM_SWITCHER fill:#fff,stroke:#333,stroke-width:2px
    style ADMIN_UI fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/team-auth-deployment.md:1-26](), [docs/team-auth-deployment.md:132-146](), [config.py:103-103]()

---

# Page: Media Storage & File Uploads

# Media Storage & File Uploads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- api/file.py
- config.py
- docs/team-auth-deployment.md
- services/cover_derivatives.py
- services/document.py
- services/oss/__init__.py
- services/oss/aliyun.py
- services/oss/base.py
- services/security/headers.py
- test/test_security_configuration.py
- test/test_services/test_cover_derivatives.py
- test/test_services/test_oss.py
- web/nginx.demo.conf
- web/src/apiAuth.test.ts

</details>



This page details how NovelVids handles media storage and file uploads. It covers the `OSSProvider` abstraction, its concrete implementations for Aliyun OSS and local storage, the process of generating upload keys and signed policies for direct uploads, how media URLs are resolved and normalized, the API endpoints for file operations, and the handling of media types and cover derivatives.

## OSSProvider Abstraction

The `OSSProvider` is an abstract base class that defines the interface for interacting with object storage services [services/oss/base.py:24-109](). This abstraction allows the application to seamlessly switch between different storage backends without modifying core logic.

The `OSSProvider` interface includes methods for:
*   `enabled`: Checks if the provider is enabled [services/oss/base.py:30-31]().
*   `sign_form_upload`: Generates a signed policy for direct browser uploads [services/oss/base.py:34-37]().
*   `public_url`: Constructs a publicly accessible URL for a given object key [services/oss/base.py:39-40]().
*   `get_bytes`: Retrieves object content as bytes (server-side) [services/oss/base.py:42-45]().
*   `put_bytes`: Uploads bytes to storage (server-side) [services/oss/base.py:47-53]().
*   `download_to_file`: Downloads an object to a local file [services/oss/base.py:55-65]().
*   `put_file`: Uploads a local file to storage [services/oss/base.py:67-74]().
*   `delete`: Deletes an object [services/oss/base.py:76-78]().
*   `resolve_url`: Resolves a stored media reference (key or URL) into a publicly accessible URL [services/oss/base.py:80-94]().
*   `normalize_media_ref`: Normalizes a media URL or key for storage in the database [services/oss/base.py:96-105]().

### LocalProvider

The `LocalProvider` is the default implementation of `OSSProvider` [services/oss/base.py:111-116](). When `OSS_PROVIDER` is set to `local` in `config.py` [config.py:113](), this provider is used. It does not enable direct uploads and all storage operations continue to use the local disk. In this mode, `resolve_media_url` simply returns the local relative path as is [test/test_services/test_oss.py:132-136]().

### AliyunProvider

The `AliyunProvider` implements the `OSSProvider` interface for Alibaba Cloud Object Storage Service (OSS) [services/oss/aliyun.py:22-259](). It supports:
*   **Frontend Direct Uploads**: Uses POST form policies with HMAC-SHA1 signatures [services/oss/aliyun.py:98-131]().
*   **Server-Side Read/Write**: Utilizes Authorization headers (V1) and defaults to internal endpoints for cost efficiency [services/oss/aliyun.py:133-201]().
*   **Public Access**: Assumes the bucket is publicly readable and constructs public URLs without query string signatures [services/oss/aliyun.py:52-55]().

The `AliyunProvider` is configured via environment variables such as `OSS_BUCKET`, `OSS_ENDPOINT`, `OSS_INTERNAL_ENDPOINT`, `OSS_PUBLIC_BASE`, `OSS_ACCESS_KEY_ID`, and `OSS_ACCESS_KEY_SECRET` [config.py:114-123]().

#### Aliyun OSS Configuration

To enable Aliyun OSS, the following environment variables must be set:
*   `OSS_PROVIDER=aliyun` [docs/team-auth-deployment.md:156]()
*   `OSS_BUCKET`: The name of your OSS bucket [docs/team-auth-deployment.md:157]()
*   `OSS_ENDPOINT`: The public endpoint for your bucket (e.g., `oss-cn-guangzhou.aliyuncs.com`) [docs/team-auth-deployment.md:159]()
*   `OSS_INTERNAL_ENDPOINT`: The internal endpoint for server-side operations (e.g., `oss-cn-guangzhou-internal.aliyuncs.com`). If left empty, the public endpoint is used [docs/team-auth-deployment.md:160](), [services/oss/base.py:124-128]().
*   `OSS_ACCESS_KEY_ID`: Your Aliyun Access Key ID [docs/team-auth-deployment.md:161]()
*   `OSS_ACCESS_KEY_SECRET`: Your Aliyun Access Key Secret [docs/team-auth-deployment.md:162]()
*   `OSS_PUBLIC_BASE`: (Optional) A custom CDN or CNAME domain prefix for public read access. If empty, `https://{bucket}.{endpoint}` is used [docs/team-auth-deployment.md:164]().

The OSS bucket must be configured for public read access [docs/team-auth-deployment.md:167](). CORS settings are also required to allow frontend direct uploads [docs/team-auth-deployment.md:180-190]().

Sources:
*   [services/oss/base.py:24-109]()
*   [services/oss/base.py:30-31]()
*   [services/oss/base.py:34-37]()
*   [services/oss/base.py:39-40]()
*   [services/oss/base.py:42-45]()
*   [services/oss/base.py:47-53]()
*   [services/oss/base.py:55-65]()
*   [services/oss/base.py:67-74]()
*   [services/oss/base.py:76-78]()
*   [services/oss/base.py:80-94]()
*   [services/oss/base.py:96-105]()
*   [services/oss/base.py:111-116]()
*   [services/oss/base.py:124-128]()
*   [services/oss/aliyun.py:22-259]()
*   [services/oss/aliyun.py:52-55]()
*   [services/oss/aliyun.py:98-131]()
*   [services/oss/aliyun.py:133-201]()
*   [config.py:113]()
*   [config.py:114-123]()
*   [docs/team-auth-deployment.md:156]()
*   [docs/team-auth-deployment.md:157]()
*   [docs/team-auth-deployment.md:159]()
*   [docs/team-auth-deployment.md:160]()
*   [docs/team-auth-deployment.md:161]()
*   [docs/team-auth-deployment.md:162]()
*   [docs/team-auth-deployment.md:164]()
*   [docs/team-auth-deployment.md:167]()
*   [docs/team-auth-deployment.md:180-190]()
*   [test/test_services/test_oss.py:132-136]()

## Upload Keys and Signed Policies

### Upload Key Generation

Object keys for uploads are generated using the `make_upload_key` function [services/oss/base.py:17-21](). This function creates a unique key in the format `uploads/{team_id or 0}/{YYYYMMDD}/{uuid}-{safe_filename}`. The `team_id` is included for multi-tenancy, and the filename is sanitized to prevent issues.

### Signed Policies for Direct Uploads

When Aliyun OSS is enabled, the frontend can perform direct uploads to the OSS bucket, bypassing the backend server for large files. This is achieved by requesting a signed policy from the backend via the `/api/file/upload-policy` endpoint [api/file.py:35-64]().

The `AliyunProvider.sign_form_upload` method generates this policy [services/oss/aliyun.py:98-131](). The policy includes:
*   `url`: The direct upload URL to the OSS bucket (e.g., `https://{bucket}.{endpoint}`) [services/oss/aliyun.py:123]().
*   `fields`: A dictionary containing `OSSAccessKeyId`, `policy` (base64 encoded), `signature`, `key`, and `Content-Type` [services/oss/aliyun.py:124-130](). These fields are used by the frontend to construct the POST request to OSS.

The policy ensures that the upload adheres to specified conditions, such as bucket name, key prefix, content type, and maximum file size [services/oss/aliyun.py:107-114](). The maximum direct upload size is set to 200MB [api/file.py:26]().

### Server-Side Operations

For server-side read/write operations, the `AliyunProvider` uses an internal endpoint and generates an `Authorization` header using the OSS V1 signature scheme [services/oss/aliyun.py:135-141](). This helps reduce data transfer costs by utilizing the internal network within Alibaba Cloud.

Sources:
*   [services/oss/base.py:17-21]()
*   [services/oss/aliyun.py:98-131]()
*   [services/oss/aliyun.py:107-114]()
*   [services/oss/aliyun.py:123]()
*   [services/oss/aliyun.py:124-130]()
*   [services/oss/aliyun.py:135-141]()
*   [api/file.py:26]()
*   [api/file.py:35-64]()

## Media URL Resolution and Normalization

NovelVids handles media URLs in two main ways:
*   **Resolution (`resolve_media_url`)**: Converts a stored media reference (which could be an OSS key or a local path) into a publicly accessible URL for display or use by clients [services/oss/base.py:135-138]().
*   **Normalization (`normalize_media_url`)**: Transforms an incoming media URL (which might be a full URL with signatures or an external URL) into a standardized format for storage in the database, typically an OSS key if OSS is enabled, or a local relative path otherwise [services/oss/base.py:140-145]().

### Data Flow for Media URLs

```mermaid
graph TD
    subgraph "Frontend"
        FE_Upload["User Uploads File"] --> FE_GetPolicy["GET /api/file/upload-policy"]
        FE_GetPolicy --> FE_DirectUpload["POST to OSS (Direct Upload)"]
        FE_DirectUpload --> FE_DisplayURL["Display Public URL"]
        FE_DisplayURL --> FE_SaveRef["Save Media Reference (e.g., OSS Key)"]
    end

    subgraph "Backend"
        BE_GetPolicy["GET /api/file/upload-policy"] --> OSS_SignForm["oss.sign_form_upload()"]
        OSS_SignForm --> BE_ReturnPolicy["Return {url, fields, key, public_url}"]

        BE_SaveRef["API Endpoint (e.g., /api/assets)"] --> OSS_Normalize["oss.normalize_media_ref()"]
        OSS_Normalize --> DB_Store["Store Normalized Reference (OSS Key or Local Path)"]

        DB_Store --> BE_RetrieveRef["Retrieve Media Reference from DB"]
        BE_RetrieveRef --> OSS_Resolve["oss.resolve_url()"]
        OSS_Resolve --> BE_ReturnURL["Return Public URL to Frontend"]

        BE_LocalUpload["POST /api/file/upload (Local Upload)"] --> BE_SaveLocal["Save to MEDIA_PATH"]
        BE_SaveLocal --> DB_StoreLocal["Store Local Path"]
    end

    subgraph "Object Storage Service (OSS)"
        OSS_Bucket["OSS Bucket"]
    end

    subgraph "Local File System"
        Local_Media["./media directory"]
    end

    FE_DirectUpload -- "Uploads file data" --> OSS_Bucket
    OSS_SignForm -- "Generates policy" --> FE_GetPolicy
    OSS_Normalize -- "Converts URL to key" --> DB_Store
    OSS_Resolve -- "Converts key to public URL" --> BE_ReturnURL
    BE_SaveLocal -- "Writes file" --> Local_Media
    DB_StoreLocal -- "Stores /media/..." --> Local_Media

    style FE_Upload fill:#f9f,stroke:#333,stroke-width:2px
    style FE_GetPolicy fill:#f9f,stroke:#333,stroke-width:2px
    style FE_DirectUpload fill:#f9f,stroke:#333,stroke-width:2px
    style FE_DisplayURL fill:#f9f,stroke:#333,stroke-width:2px
    style FE_SaveRef fill:#f9f,stroke:#333,stroke-width:2px

    style BE_GetPolicy fill:#ccf,stroke:#333,stroke-width:2px
    style OSS_SignForm fill:#ccf,stroke:#333,stroke-width:2px
    style BE_ReturnPolicy fill:#ccf,stroke:#333,stroke-width:2px
    style BE_SaveRef fill:#ccf,stroke:#333,stroke-width:2px
    style OSS_Normalize fill:#ccf,stroke:#333,stroke-width:2px
    style DB_Store fill:#ccf,stroke:#333,stroke-width:2px
    style BE_RetrieveRef fill:#ccf,stroke:#333,stroke-width:2px
    style OSS_Resolve fill:#ccf,stroke:#333,stroke-width:2px
    style BE_ReturnURL fill:#ccf,stroke:#333,stroke-width:2px
    style BE_LocalUpload fill:#ccf,stroke:#333,stroke-width:2px
    style BE_SaveLocal fill:#ccf,stroke:#333,stroke-width:2px
    style DB_StoreLocal fill:#ccf,stroke:#333,stroke-width:2px

    style OSS_Bucket fill:#cfc,stroke:#333,stroke-width:2px
    style Local_Media fill:#cfc,stroke:#333,stroke-width:2px
```
Title: Media Upload and Resolution Data Flow

When OSS is enabled:
*   `resolve_media_url` converts an OSS key (e.g., `uploads/1/x.png`) into a public URL (e.g., `https://cdn.example.com/uploads/1/x.png`) [test/test_services/test_oss.py:143-154](). Existing full URLs or external URLs are returned as-is [test/test_services/test_oss.py:157-175]().
*   `normalize_media_url` converts a full URL pointing to the configured OSS bucket (potentially with signatures) back into its object key (e.g., `uploads/0/20260819/x.png`) for storage [test/test_services/test_oss.py:188-202](). External URLs or local paths are returned as-is.

When OSS is disabled (local mode):
*   Both `resolve_media_url` and `normalize_media_url` return the input path/URL unchanged [test/test_services/test_oss.py:132-136](), [test/test_services/test_oss.py:177-185]().

Sources:
*   [services/oss/base.py:135-138]()
*   [services/oss/base.py:140-145]()
*   [test/test_services/test_oss.py:132-136]()
*   [test/test_services/test_oss.py:143-154]()
*   [test/test_services/test_oss.py:157-175]()
*   [test/test_services/test_oss.py:177-185]()
*   [test/test_services/test_oss.py:188-202]()

## API Endpoints

The `api/file.py` router handles file-related operations.

### `GET /api/file/upload-policy`

This endpoint is used by the frontend to obtain a signed policy for direct uploads to OSS [api/file.py:35-64]().
*   **Input**: `filename` (string), `content_type` (string), `novel_id` (optional integer).
*   **Output**:
    *   If OSS is disabled: `{"direct": False}` [api/file.py:42]().
    *   If OSS is enabled: `{"direct": True, "provider": "aliyun", "key": "...", "upload_url": "...", "fields": {...}, "public_url": "...", "filename": "..."}` [api/file.py:56-63]().
*   **Authentication**: Requires `admin` or `creator` roles [api/file.py:39](). If `novel_id` is provided, access to the novel is also checked [api/file.py:45]().

### `POST /api/file/oss-finalize`

This endpoint is called after a successful direct upload to OSS. It instructs the backend to process the uploaded file, typically for document analysis [api/file.py:67-86]().
*   **Input**: `OssFinalizeIn` schema containing `key` (OSS object key) and `original_filename` [api/file.py:29-31]().
*   **Process**:
    1.  Checks if OSS is enabled [api/file.py:73]().
    2.  Calls `analyze_oss_document` to download the file from OSS (via internal endpoint) and extract its text content and perform chapter validation [api/file.py:76](), [services/document.py:81-89]().
*   **Output**: `{"filename": "...", "url": "...", "key": "...", "text_content": "...", "chapter_validation": {...}, "message": "文件上传成功"}` [api/file.py:79-85]().
*   **Authentication**: Requires `admin` or `creator` roles [api/file.py:70]().

### `POST /api/file/upload`

This endpoint handles traditional multi-file uploads directly to the backend server, primarily used when OSS is not enabled [api/file.py:89-142]().
*   **Input**: `files` (list of `UploadFile` objects) [api/file.py:91]().
*   **Process**:
    1.  Iterates through each uploaded file [api/file.py:99]().
    2.  Generates a unique filename and saves the file to the `MEDIA_PATH` configured in `settings` [api/file.py:101-113]().
    3.  Calls `analyze_document` to extract text content and perform chapter validation [api/file.py:119-123](), [services/document.py:54-78]().
*   **Output**: `{"total": ..., "files": [...]}` where each file entry includes `filename`, `original_filename`, `content_type`, `file_path`, `text_content`, `chapter_validation`, and `message` [api/file.py:128-137]().
*   **Authentication**: Requires `admin` or `creator` roles [api/file.py:92]().

Sources:
*   [api/file.py:29-31]()
*   [api/file.py:35-64]()
*   [api/file.py:39]()
*   [api/file.py:42]()
*   [api/file.py:45]()
*   [api/file.py:56-63]()
*   [api/file.py:67-86]()
*   [api/file.py:70]()
*   [api/file.py:73]()
*   [api/file.py:76]()
*   [api/file.py:79-85]()
*   [api/file.py:89-142]()
*   [api/file.py:91]()
*   [api/file.py:92]()
*   [api/file.py:99]()
*   [api/file.py:101-113]()
*   [api/file.py:119-123]()
*   [services/document.py:54-78]()
*   [services/document.py:81-89]()

## Media Types and Cover Derivatives

The system handles various media types, including images and videos. For images, especially covers and thumbnails, derivative images are generated and cached.

### Cover Derivatives

Cover derivatives, such as thumbnails, are generated and stored. When using OSS, these derivatives are also stored in the bucket. The `put_bytes` method of the `OSSProvider` allows specifying `Cache-Control` headers for these derivatives, ensuring efficient caching by browsers and CDNs [services/oss/aliyun.py:173-179](). For example, cover thumbnails are set with `public, max-age=31536000, immutable` cache control [test/test_services/test_oss.py:98-99]().

Nginx configurations are set up to handle caching for these derivative images, specifically for paths matching `/media/.*/(?:derivatives|posters)/[^/]+\.webp$` [web/nginx.demo.conf:82-91]().

Sources:
*   [services/oss/aliyun.py:173-179]()
*   [test/test_services/test_oss.py:98-99]()
*   [web/nginx.demo.conf:82-91]()

---

# Page: AI Model Configuration & Capabilities

# AI Model Configuration & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/config.py
- auth/schemas.py
- auth/service.py
- controllers/config.py
- models/usage_record.py
- schemas/team.py
- services/billing/__init__.py
- services/billing/pricing.py
- services/invites.py
- services/model_config_seed.py
- services/model_resolution.py
- services/reference/generator.py
- services/video/capabilities.py
- services/video/content.py
- services/video/factory.py
- services/video/minimax.py
- test/test_auth/test_auth_api.py
- test/test_auth/test_balance.py
- test/test_auth/test_invites_and_limits.py
- test/test_auth/test_model_config_scoping.py
- test/test_controllers/test_config_pricing_validation.py
- test/test_services/test_billing_pricing.py
- test/test_services/test_model_config_seed.py
- test/test_services/test_video_generation_capabilities.py
- test/test_utils/test_response_format.py
- utils/response_format.py
- web/src/components/BillingPriceTag.vue

</details>



This page details the management and utilization of AI model configurations within NovelVids. It covers the CRUD operations for `AiModelConfig` objects, how these configurations are scoped (official vs. team-specific), the resolution of active models, the definition and validation of model capabilities for image and video generation, the seeding of initial model configurations, and the validation of pricing structures.

## AI Model Configuration (`AiModelConfig`) CRUD

The `AiModelConfig` model [models/config.py:5-5]() represents a single AI model configuration, storing details such as its name, API endpoint, API key, associated task types, and pricing information. The `AiModelConfigController` [controllers/config.py:89-91]() provides the core CRUD (Create, Read, Update, Delete) functionality for these configurations.

### Creation
When creating an `AiModelConfig`, the `AiModelConfigController.create` method [api/config.py:130-134]() is invoked. This method handles the initial validation and persistence of the configuration.
A key aspect of creation is the scoping of the configuration:
- Super administrators (`is_super_admin=True`) can create "official" configurations by setting `team_id=None` and `scope="official"` [api/config.py:130-134]().
- Team administrators create "team" configurations, which are associated with their specific `team_id` and have `scope="team"` [api/config.py:130-134]().

Before saving, the payload undergoes normalization via `_normalize_payload` [controllers/config.py:98-108]() to ensure `task_types` are correctly formatted and `task_type` (for backward compatibility) is set. Pricing information is also validated at this stage (see "Pricing Validation" section).

### Reading (Listing and Detail)
The API endpoint `/api/config` [api/config.py:139-156]() allows listing `AiModelConfig` instances.
- For super administrators, all configurations (official and team-specific) are visible.
- For team administrators, only configurations belonging to their team (`team_id=ctx.team_id`) are visible [api/config.py:146-148](). Official configurations are not visible to team admins in the list view [test/test_auth/test_model_config_scoping.py:98-113]().
- API keys for official configurations are masked for team administrators [api/config.py:58-62]().

Retrieving a single `AiModelConfig` by ID also adheres to these ownership rules, with `_check_config_read_access` [api/config.py:50-55]() enforcing access control.

### Updating and Deleting
Updates to `AiModelConfig` are handled by the `AiModelConfigController.update` method [api/config.py:210-214](). Similar to creation, updates are subject to ownership checks via `_check_config_ownership` [api/config.py:42-47](). This prevents team administrators from modifying or deleting official configurations [test/test_auth/test_model_config_scoping.py:122-143]().

### Model Configuration Scoping and Resolution

AI model configurations are scoped to either "official" (platform-wide) or "team" (specific to a team). This allows for flexible management of AI resources, where the platform can provide default models, and teams can customize or add their own.

#### Scoping Rules
- **Official Scope**: Configurations created by super administrators, not associated with any specific `team_id` [test/test_auth/test_model_config_scoping.py:75-83](). These serve as default or platform-provided models.
- **Team Scope**: Configurations created by team administrators, linked to their `team_id` [test/test_auth/test_model_config_scoping.py:86-93](). These allow teams to use their own API keys or custom models.

#### Model Resolution
The `resolve_scope_configs` function [services/model_resolution.py:13-49]() is central to determining which `AiModelConfig` instances are available for a given task type and team.

**Resolution Logic**:
1.  **Fetch Official Configurations**: All active official configurations (`is_active=True`, `team_id=None`) matching the `task_type` are retrieved [services/model_resolution.py:22-25]().
2.  **Team-Specific Logic**:
    *   If `team_id` is `None` (e.g., for super administrators or when authentication is disabled), only the official configurations are returned [services/model_resolution.py:29-30]().
    *   If a `team_id` is provided, the system checks the team's `model_config_source` setting [services/model_resolution.py:35-38]():
        *   If `model_config_source` is "official", only the official configurations are returned, ignoring any team-specific configurations [services/model_resolution.py:37-38](). This allows teams to opt-in to using only platform-provided models.
        *   If `model_config_source` is "custom" (the default behavior), active team-specific configurations (`is_active=True`, `team_id=team_id`) matching the `task_type` are retrieved [services/model_resolution.py:40-45](). If no team-specific configurations are found for the task type, the official configurations are used as a fallback [services/model_resolution.py:48]().

The `_task_capabilities` helper function [services/model_resolution.py:51-56]() ensures backward compatibility by checking both `task_types` (a list) and `task_type` (a single value) fields on the `AiModelConfig` model.

```mermaid
graph TD
    A[Request for AI Model Configs] --> B{Is team_id provided?};
    B -- No --> C[Fetch active official configs];
    B -- Yes --> D{Get Team.model_config_source};
    D -- "official" --> C;
    D -- "custom" --> E[Fetch active team-specific configs];
    E -- Found team configs --> F[Return team configs];
    E -- No team configs --> C;
    C --> G[Filter by task_type and capability_filter];
    F --> H[Return filtered configs];
    G --> H;
```
**Title: AI Model Configuration Resolution Flow**
Sources: [services/model_resolution.py:13-49]()

## Model Capabilities for Image and Video Generation

The system defines and validates capabilities for both image and video generation models. These capabilities dictate what parameters a model supports (e.g., resolutions, aspect ratios, maximum durations, reference media limits).

### Image Generation Capabilities
The `image_capabilities_for` function [controllers/config.py:9-9]() (from `services.image_generation.capabilities`) retrieves the capabilities for a given `ImageModelTypeEnum`. These capabilities include supported clarities (resolutions).
- When creating or updating an `AiModelConfig` for image generation, `_validate_image_payload` [controllers/config.py:111-124]() ensures that the configured `image_model_type` and `api_protocol` are valid and that any specified pricing tiers (`prices` in the `pricing` dictionary) correspond to supported clarities [controllers/config.py:38-40]().

### Video Generation Capabilities
Similarly, `video_capabilities_for` [controllers/config.py:14-14]() (from `services.video.capabilities`) provides capabilities for a `VideoGenerationModelTypeEnum`. These include supported resolutions, aspect ratios, maximum durations, and limits on reference images/videos [test/test_services/test_video_generation_capabilities.py:31-36]().
- `_validate_video_payload` [controllers/config.py:127-135]() performs validation for video model configurations, checking the `video_model_type` and `api_protocol`.
- Pricing validation for video models also checks that specified resolution tiers match the model's supported resolutions [controllers/config.py:63-65]().
- The `validate_selection` function [services/video/capabilities.py:11-11]() (tested in [test/test_services/test_video_generation_capabilities.py:37-115]()) is used to validate a specific set of generation parameters against a model's capabilities, raising an `HTTPException` if an unsupported parameter is selected.

The API exposes these capabilities via `/api/config/image-generation/models` [api/config.py:87-95]() and `/api/config/video-generation/models` [api/config.py:98-106](), returning a list of available models along with their parameters. A general endpoint `/api/config/generation/capabilities` [api/config.py:110-115]() provides a consolidated view of clarity/resolution tiers across model types.

```mermaid
graph TD
    A[AiModelConfig] --> B{task_type};
    B -- AiTaskTypeEnum.reference_image --> C[image_model_type];
    B -- AiTaskTypeEnum.video --> D[video_model_type];

    C --> C1[image_capabilities_for(image_model_type)];
    D --> D1[video_capabilities_for(video_model_type)];

    C1 --> C2{Supported Clarities};
    D1 --> D2{Supported Resolutions, Aspect Ratios, Durations, etc.};

    C2 --> E[Validate Image Pricing Tiers];
    D2 --> F[Validate Video Pricing Tiers];

    E --> G[AiModelConfigController._validate_image_payload];
    F --> H[AiModelConfigController._validate_video_payload];

    G --> I[Pricing Validation];
    H --> I;

    I --> J[HTTPException if invalid];
    I --> K[Configuration Saved];

    subgraph API Endpoints
        L["GET /api/config/image-generation/models"] --> C1;
        M["GET /api/config/video-generation/models"] --> D1;
        N["GET /api/config/generation/capabilities"] --> C1 & D1;
    end
```
**Title: AI Model Capabilities and Validation Flow**
Sources: [controllers/config.py:9-16](), [controllers/config.py:31-87](), [controllers/config.py:111-135](), [api/config.py:87-115](), [test/test_services/test_video_generation_capabilities.py:31-115]()

## Model Configuration Seeding

The system supports seeding initial `AiModelConfig` instances, which is crucial for setting up default or recommended models upon deployment. This is handled by the `seed_ai_model_configs` function [services/model_config_seed.py:11-11]().

**Seeding Process**:
1.  **Check for Existing Configs**: The function first checks if any `AiModelConfig` instances already exist in the database [services/model_config_seed.py:13-14](). If configurations are already present, the seeding process is skipped to prevent overwriting or duplicating existing data.
2.  **Load Seed Data**: If no configurations exist, it loads seed data from a JSON file (`ai_model_configs.json`) [services/model_config_seed.py:16-18](). This file contains a list of `AiModelConfigCreate` schemas.
3.  **Create Configurations**: For each item in the seed data, an `AiModelConfig` is created using the `ai_model_config_controller.create` method [services/model_config_seed.py:20-22](). These seeded configurations are typically marked as `is_active=True` and `scope="official"`, making them available globally.

This seeding mechanism ensures that a fresh installation of NovelVids has a baseline set of AI models ready for use.

Sources: [services/model_config_seed.py:11-22]()

## Pricing Validation

Pricing validation is a critical part of `AiModelConfig` management, ensuring that billing information is correctly structured and aligns with the model's capabilities. This validation occurs during the creation and update of `AiModelConfig` instances within the `AiModelConfigController`.

The validation logic is implemented in several private methods within `AiModelConfigController`:

-   `_validate_text_pricing(pricing: dict) -> None` [controllers/config.py:22-29]():
    *   Ensures the `pricing` dictionary has `type: "text"`.
    *   Verifies the presence and non-negative numeric values for `input_price_per_1m` and `output_price_per_1m`.

-   `_validate_image_pricing(pricing: dict, model_type) -> None` [controllers/config.py:31-43]():
    *   Ensures `pricing` has `type: "image"`.
    *   Checks that `prices` is a dictionary.
    *   Validates that all clarity tiers specified in `prices` are supported by the `model_type` (using `image_capabilities_for`).
    *   Ensures price values for each tier are non-negative numbers.
    *   Calls `_validate_input_image_pricing` for input image costs.

-   `_validate_input_image_pricing(pricing: dict, label: str) -> None` [controllers/config.py:46-55]():
    *   Validates the optional `input_image` field within the `pricing` dictionary.
    *   Checks for `first_free` and `price_per_image` to be non-negative numbers. This is used for models where initial input images are free, and subsequent ones are charged [services/billing/pricing.py:86-95]().

-   `_validate_video_pricing(pricing: dict, model_type) -> None` [controllers/config.py:58-86]():
    *   Ensures `pricing` has `type: "video"`.
    *   Checks that `prices` is a dictionary.
    *   Validates that all resolution tiers in `prices` are supported by the `model_type` (using `video_capabilities_for`).
    *   Ensures price values for each tier are non-negative numbers.
    *   Validates `video_reference_prices` if present, applying similar resolution checks.
    *   Validates the `billing_unit` (must be "token" or "second") and ensures it matches the expected unit for the specific `model_type` (e.g., MiniMax H3 requires "second" billing) [test/test_controllers/test_config_pricing_validation.py:164-180]().
    *   Calls `_validate_input_image_pricing` for input image costs.

These validation functions raise `HTTPException` with localized messages if any pricing rule is violated [controllers/config.py:24-28]().

The actual cost calculation based on these pricing configurations is handled by functions in `services/billing/pricing.py`:
-   `compute_text_cost` [services/billing/pricing.py:51-73]()
-   `compute_image_cost` [services/billing/pricing.py:76-82]()
-   `compute_input_image_cost` [services/billing/pricing.py:85-95]()
-   `compute_video_cost` [services/billing/pricing.py:109-153]()

These functions take usage data and the `pricing` dictionary from an `AiModelConfig` to calculate the final cost. They also apply any `discount` specified in the pricing [services/billing/pricing.py:27-32]().

Sources: [controllers/config.py:22-86](), [services/billing/pricing.py:51-153](), [test/test_controllers/test_config_pricing_validation.py:10-180]()

## General Configuration

Beyond AI model-specific settings, the system also manages general application configurations through the `GeneralConfig` model [models/config.py:6-6](). The `general_config_controller` [controllers/config.py:6-6]() provides methods to retrieve and update these settings.

-   **Retrieval**: The `/api/config/general` endpoint [api/config.py:165-172]() allows administrators to fetch the current general configuration.
-   **Update**: The `/api/config/general` endpoint (PUT method) [api/config.py:175-182]() allows administrators to update the general configuration.

These general configurations might include settings that affect the overall application behavior, independent of specific AI models.

Sources: [api/config.py:165-182]()

---

# Page: Billing & Usage Metering

# Billing & Usage Metering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/billing.py
- controllers/billing.py
- docs/superpowers/verification/2026-09-22-billing-conversation-view.md
- schemas/billing.py
- schemas/creation_objects.py
- scripts/seed_model_pricing.py
- services/billing/aggregation.py
- services/billing/catalog.py
- services/billing/record_view.py
- services/billing/recorder.py
- services/creation_agent/changes.py
- services/creation_agent/context_budget.py
- services/creation_agent/history.py
- services/creation_agent/model_boundary.py
- services/creation_agent/operations.py
- services/creation_agent/retrieval.py
- test/test_api/test_billing_api.py
- test/test_auth/test_rbac_matrix.py
- test/test_services/test_billing_catalog.py
- test/test_services/test_billing_conversation_records.py
- test/test_services/test_billing_recorder.py
- web/src/features/billing/BillingRecordDetails.spec.ts
- web/src/features/billing/BillingRecordDetails.vue
- web/src/features/billing/recordDisplay.ts
- web/src/pages/BillingPage.spec.ts
- web/src/pages/BillingPage.vue

</details>



This page details the billing and usage metering system in NovelVids. Its purpose is to track the consumption of AI model resources, calculate costs based on a dynamic pricing catalog, and provide a transparent view of usage to users. This includes the backend services for recording, aggregating, and querying billing data, as well as the frontend UI for displaying this information.

## Data Models

The core of the billing system revolves around the `ModelUsageRecord` model, which stores individual usage events.

```mermaid
erDiagram
    AiModelConfig {
        int id PK
        string name
        json pricing
        string scope
        int task_type
        string model
        string image_model_type
        string video_model_type
    }
    ModelUsageRecord {
        int id PK
        int novel_id FK
        int task_type
        string billing_type
        uuid ai_task_id FK
        int video_id FK
        int model_config_id FK
        string model_name
        string model
        string model_type
        json pricing_snapshot
        json usage
        float cost
        string currency
        int status
        float duration_seconds
        string cost_source
        int team_id FK
        int user_id FK
        datetime created_at
        datetime updated_at
    }
    Novel {
        int id PK
        string name
    }
    AiTask {
        uuid id PK
        int task_type
        int status
    }
    Video {
        int id PK
    }
    Team {
        int id PK
        string name
    }
User {
        int id PK
        string username
    }

    ModelUsageRecord }|--|| AiModelConfig : "records_config"
    ModelUsageRecord }|--|| Novel : "records_novel"
    ModelUsageRecord }|--o| AiTask : "records_ai_task"
    ModelUsageRecord }|--o| Video : "records_video"
    ModelUsageRecord }|--o| Team : "records_team"
    ModelUsageRecord }|--o| User : "records_user"
```
**Diagram: Billing Data Model**

Sources: [models/usage_record.py:1-45](), [models/config.py:1-30](), [models/novel.py:1-18](), [models/ai_task.py:1-28](), [models/video.py:1-20](), [auth/models.py:1-10]()

The `ModelUsageRecord` [models/usage_record.py:1-45]() captures details about each AI model invocation, including:
*   `novel_id`, `ai_task_id`, `video_id`: Links to the associated project, AI task, or video.
*   `task_type`: The type of AI task (e.g., extraction, video generation) [utils/enums.py:1-10]().
*   `billing_type`: Categorization for billing (e.g., "text", "image", "video").
*   `model_config_id`, `model_name`, `model`, `model_type`: Identifiers for the AI model used.
*   `pricing_snapshot`: A JSON snapshot of the `AiModelConfig`'s pricing at the time of the record, ensuring historical accuracy [models/usage_record.py:27]().
*   `usage`: A JSON field detailing the specific usage metrics (e.g., `input_tokens`, `output_tokens` for text; `image_count`, `clarity` for images; `seconds`, `resolution` for video) [models/usage_record.py:28]().
*   `cost`, `currency`: The calculated cost and currency.
*   `status`: The status of the task (e.g., `completed`, `failed`) [utils/enums.py:1-10]().
*   `duration_seconds`: The execution duration of the task.
*   `cost_source`: Indicates if the cost was covered by a team's own API key (`team_key`) or platform balance (`balance`) [services/billing/recorder.py:48-52]().
*   `team_id`, `user_id`: For multi-tenancy and user-specific tracking.

The `AiModelConfig` [models/config.py:1-30]() model stores the configuration and pricing details for various AI models. This pricing information is snapshotted into `ModelUsageRecord` when a usage event occurs.

## Billing Recorder

The `BillingRecorder` class [services/billing/recorder.py:21-365]() is responsible for creating `ModelUsageRecord` entries. It takes usage details, retrieves the relevant `AiModelConfig` to snapshot its pricing, calculates the cost, and persists the record.

```mermaid
classDiagram
    class BillingRecorder {
        +record_text(...) ModelUsageRecord
        +record_image(...) ModelUsageRecord
        +record_video(...) ModelUsageRecord
        -_config(model_config_id) AiModelConfig
        -_create(...) ModelUsageRecord
    }
    class AiModelConfig {
        +id: int
        +pricing: dict
        +scope: str
        +name: str
        +model: str
        +image_model_type: str
        +video_model_type: str
    }
    class ModelUsageRecord {
        +novel_id: int
        +task_type: int
        +billing_type: str
        +model_config_id: int
        +model_name: str
        +model: str
        +pricing_snapshot: dict
        +usage: dict
        +cost: float
        +status: int
        +duration_seconds: float
        +team_id: int
        +user_id: int
        +cost_source: str
    }
    class TaskStatusEnum {
        +completed: int
        +failed: int
    }
    class AiTaskTypeEnum {
        +extraction: int
        +reference_image: int
        +video: int
        +creation_agent: int
    }

    BillingRecorder ..> AiModelConfig
    BillingRecorder ..> ModelUsageRecord
    BillingRecorder ..> TaskStatusEnum
    BillingRecorder ..> AiTaskTypeEnum
    ModelUsageRecord ..> AiModelConfig : pricing_snapshot
```
**Diagram: Billing Recorder Class Structure**

Sources: [services/billing/recorder.py:21-365](), [models/config.py:1-30](), [models/usage_record.py:1-45](), [utils/enums.py:1-10]()

Key methods in `BillingRecorder`:
*   `_config(model_config_id)`: Fetches the `AiModelConfig` for a given ID [services/billing/recorder.py:23-26]().
*   `_create(...)`: The internal method that constructs and saves a `ModelUsageRecord` [services/billing/recorder.py:28-79](). It determines the `cost_source` based on the model configuration's scope (e.g., "team_key" if `config.scope == "team"`, otherwise "balance") [services/billing/recorder.py:48-52]().
*   `record_text(...)`: Records usage for text-based AI tasks. It normalizes token usage and computes cost using `compute_text_cost` [services/billing/recorder.py:81-117]().
*   `record_image(...)`: Records usage for image generation tasks. It computes cost using `compute_image_cost` and `compute_input_image_cost` [services/billing/recorder.py:119-158]().
*   `record_video(...)`: Records usage for video generation tasks. It computes cost using `compute_video_cost` [services/billing/recorder.py:160-200]().

The pricing logic is encapsulated in `services/billing/pricing.py`, which includes functions like `compute_text_cost`, `compute_image_cost`, and `compute_video_cost` [services/billing/recorder.py:10-14](). These functions use the `pricing_snapshot` from the `AiModelConfig` to calculate the cost based on the specific usage metrics.

## Billing Aggregation and API

The `services/billing/aggregation.py` module provides functions to summarize and aggregate billing data for various views.

```mermaid
graph TD
    subgraph Frontend
        BillingPage[BillingPage.vue]
    end

    subgraph Backend API
        router[api/billing.py]
        controller[controllers/billing.py]
        aggregation[services/billing/aggregation.py]
        record_view[services/billing/record_view.py]
        ModelUsageRecord[models/usage_record.py]
        Novel[models/novel.py]
    end

    BillingPage -- Calls --> router
    router -- Calls --> controller
    controller -- Calls --> aggregation
    controller -- Calls --> record_view

    aggregation -- Queries --> ModelUsageRecord
    aggregation -- Queries --> Novel
    record_view -- Queries --> ModelUsageRecord

    router -- Returns Pydantic Schemas --> BillingPage

    subgraph Pydantic Schemas
        BillingSummaryOut[schemas/billing.py::BillingSummaryOut]
        BillingProjectOut[schemas/billing.py::BillingProjectOut]
        BillingProjectDetailOut[schemas/billing.py::BillingProjectDetailOut]
        ModelUsageRecordOut[schemas/billing.py::ModelUsageRecordOut]
    end

    router --> BillingSummaryOut
    router --> BillingProjectOut
    router --> BillingProjectDetailOut
    router --> ModelUsageRecordOut
```
**Diagram: Billing Data Flow from Backend to Frontend**

Sources: [api/billing.py:1-97](), [controllers/billing.py:1-40](), [services/billing/aggregation.py:1-157](), [services/billing/record_view.py:1-99](), [schemas/billing.py:1-61](), [web/src/pages/BillingPage.vue:1-122]()

The `api/billing.py` defines the API endpoints for accessing billing information:
*   `GET /api/billing/summary`: Provides an overall summary of costs, broken down by billing type, task type, model, and daily trend [api/billing.py:31-39](). This uses `aggregation.summary` [services/billing/aggregation.py:23-68]().
*   `GET /api/billing/projects`: Lists billing costs per project, including total cost and record count [api/billing.py:43-56](). This uses `aggregation.project_costs` [services/billing/aggregation.py:71-113]().
*   `GET /api/billing/projects/{novel_id}`: Provides detailed cost breakdown for a specific project [api/billing.py:60-72](). This uses `aggregation.project_detail` [services/billing/aggregation.py:116-141]().
*   `GET /api/billing/records`: Retrieves a paginated list of individual `ModelUsageRecord` entries [api/billing.py:76-87](). This uses `aggregation.list_records` [services/billing/aggregation.py:144-157]() which in turn uses `BillingRecordView` [services/billing/record_view.py:1-99]().
*   `GET /api/billing/records/{record_id}/details`: Fetches the original records for a grouped conversation record [api/billing.py:90-97](). This is particularly useful for agent conversations where multiple underlying model calls are grouped into a single `agent_conversation` record kind [schemas/billing.py:33]().

Access to these endpoints is controlled by RBAC, requiring "admin" or "creator" roles [api/billing.py:19](). Creators can only view their own usage, while admins can view team-wide usage [api/billing.py:22-28]().

The `schemas/billing.py` module defines the Pydantic schemas for the API responses, such as `BillingSummaryOut`, `BillingProjectOut`, and `ModelUsageRecordOut` [schemas/billing.py:11-61]().

## Frontend UI (`BillingPage.vue`)

The `BillingPage.vue` component [web/src/pages/BillingPage.vue:1-311]() provides the user interface for viewing billing information.

```mermaid
flowchart TD
    BillingPage[web/src/pages/BillingPage.vue] --> AppSelect[AppSelect.vue]
    BillingPage --> BillingRecordDetails[BillingRecordDetails.vue]
    BillingPage -- uses --> api[api.ts]
    BillingPage -- uses --> authStore[authStore.ts]
    BillingPage -- uses --> recordDisplay[recordDisplay.ts]

    subgraph Data Loading
        onMounted(onMounted) --> load()
        load() -- calls --> api.billingSummary()
        load() -- calls --> api.billingProjects()
        load() -- calls --> api.billingRecords()
        selectProject(selectProject) -- calls --> load()
        changePage(changePage) -- calls --> loadRecords()
        changePageSize(changePageSize) -- calls --> loadRecords()
        loadRecords() -- calls --> api.billingRecords()
    end

    subgraph Data Display
        summary[summary ref]
        projects[projects ref]
        records[records ref]
        totalRecords[totalRecords ref]
        selectedProjectId[selectedProjectId ref]
        expandedRecordId[expandedRecordId ref]

        summary -- displayed in --> SummaryGrid[Summary Grid]
        projects -- displayed in --> ProjectFilter[Project Filter]
        records -- displayed in --> DataTable[Data Table]
        expandedRecordId -- controls --> BillingRecordDetails
    end

    SummaryGrid -- shows --> total_cost[Total Cost]
    SummaryGrid -- shows --> total_records[Total Records]
    SummaryGrid -- shows --> billingBreakdown[Cost by Type]

    DataTable -- shows --> record_kind[Record Kind]
    DataTable -- shows --> model[Model]
    DataTable -- shows --> cost[Cost]
    DataTable -- shows --> usage[Usage]
    DataTable -- shows --> status[Status]
    DataTable -- shows --> created_at[Created At]
    DataTable -- shows --> duration_seconds[Duration]
    DataTable -- shows --> cost_source[Cost Source]
```
**Diagram: Billing Page UI Data Flow**

Sources: [web/src/pages/BillingPage.vue:1-311](), [web/src/api.ts:1-200](), [web/src/features/auth/authStore.ts:1-50](), [web/src/features/billing/recordDisplay.ts:1-47]()

The `BillingPage` component:
*   Fetches billing summary, project list, and usage records on mount using `api.billingSummary`, `api.billingProjects`, and `api.billingRecords` [web/src/pages/BillingPage.vue:75-79]().
*   Allows filtering records by project using an `AppSelect` component [web/src/pages/BillingPage.vue:132-138]().
*   Displays a summary grid with total cost, total records, and cost breakdown by billing type (text, image, video) [web/src/pages/BillingPage.vue:143-165]().
*   Presents a paginated table of `ModelUsageRecord` entries [web/src/pages/BillingPage.vue:168-290]().
*   Handles pagination and page size changes, triggering `loadRecords` [web/src/pages/BillingPage.vue:111-119]().
*   For `agent_conversation` records, it allows expanding to view detailed underlying calls using `BillingRecordDetails` [web/src/pages/BillingPage.vue:270-272](). This functionality is tested in `test_agent_records_endpoint_groups_conversation_and_exposes_paged_details` [test/test_api/test_billing_api.py:83-99]().
*   Uses helper functions from `web/src/features/billing/recordDisplay.ts` for formatting costs, statuses, and usage labels [web/src/pages/BillingPage.vue:9]().

The `BillingRecordDetails.vue` component [web/src/features/billing/BillingRecordDetails.vue:1-68]() is a sub-component that displays the individual `ModelUsageRecord` entries that make up a grouped `agent_conversation` record. It fetches these details via `api.billingRecordDetails` [web/src/features/billing/BillingRecordDetails.vue:30]().

## Balance Consumption

While the `ModelUsageRecord` tracks costs, the actual consumption of a user's or team's balance is handled elsewhere. The `cost_source` field in `ModelUsageRecord` [models/usage_record.py:30]() indicates whether the cost was covered by a `team_key` (meaning the team used their own API key directly with the provider, so no platform balance deduction) or `balance` (meaning the platform's balance was used and needs to be deducted). The deduction logic itself is not directly part of the billing recorder but would typically occur as part of the AI task execution flow, referencing the costs recorded here.

Sources:
*   [web/src/pages/BillingPage.vue:1-311]()
*   [services/billing/recorder.py:1-365]()
*   [models/usage_record.py:1-45]()
*   [models/config.py:1-30]()
*   [api/billing.py:1-97]()
*   [controllers/billing.py:1-40]()
*   [services/billing/aggregation.py:1-157]()
*   [services/billing/record_view.py:1-99]()
*   [schemas/billing.py:1-61]()
*   [utils/enums.py:1-10]()
*   [test/test_api/test_billing_api.py:1-99]()
*   [test/test_services/test_billing_recorder.py:1-235]()
*   [test/test_auth/test_rbac_matrix.py:1-286]()
*   [web/src/api.ts:1-200]()
*   [web/src/features/auth/authStore.ts:1-50]()
*   [web/src/features/billing/recordDisplay.ts:1-47]()
*   [web/src/features/billing/BillingRecordDetails.vue:1-68]()

---

# Page: Authentication, Teams & RBAC

# Authentication, Teams & RBAC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/team.py
- auth/schemas.py
- auth/service.py
- controllers/team.py
- models/usage_record.py
- schemas/team.py
- services/cover_derivatives.py
- services/invites.py
- services/model_resolution.py
- services/security/headers.py
- test/test_auth/test_auth_api.py
- test/test_auth/test_balance.py
- test/test_auth/test_invites_and_limits.py
- test/test_auth/test_model_config_scoping.py
- test/test_auth/test_team_management.py
- test/test_security_configuration.py
- test/test_services/test_cover_derivatives.py
- test/test_services/test_video_generation_capabilities.py
- test/test_utils/test_response_format.py
- utils/response_format.py
- web/nginx.demo.conf
- web/src/pages/MembersPage.spec.ts
- web/src/pages/MembersPage.vue
- web/src/pages/TeamsPage.vue

</details>



This page details the authentication, team management, and Role-Based Access Control (RBAC) mechanisms implemented in the NovelVids backend. It covers the `auth/` package, including its providers, security utilities, dependencies, bootstrap processes, and services. It also explains the team and user controllers, invite system, team-scoping of data, the RBAC matrix, and security headers.

## Authentication Core

The core authentication system handles user login, registration, session management, and password changes. It relies on `User` and `UserSession` models for persistence.

### User Authentication Flow

The authentication flow involves user login, session creation, and token-based access.

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant AuthService
    participant UserDB
    participant SessionDB

    User->>Frontend: Enters username and password
    Frontend->>Backend: POST /api/auth/login (LoginIn)
    Backend->>AuthService: login(username, password)
    AuthService->>UserDB: Retrieve User by username
    UserDB-->>AuthService: User record
    AuthService->>AuthService: verify_password(password, user.password_hash)
    alt Password Valid
        AuthService->>AuthService: new_session_token()
        AuthService->>SessionDB: Create UserSession (token_hash, user_id, expires_at)
        SessionDB-->>AuthService: Session created
        AuthService-->>Backend: LoginOut (token, user)
        Backend-->>Frontend: LoginOut (token, user)
        Frontend->>User: Displays success, stores token
    else Password Invalid or User Disabled
        AuthService-->>Backend: HTTPException (401/403)
        Backend-->>Frontend: Error response
        Frontend->>User: Displays error
    end
```
Sources: [auth/service.py:29-41](), [auth/schemas.py:24-27](), [auth/models.py](), [auth/security.py:10-14]()

### Session Management

User sessions are managed through `UserSession` records, which store a hashed token and an expiration timestamp. When a user logs in, a new session token is generated and stored. Subsequent requests use this token for authentication. Sessions expire after a configurable duration (`settings.SESSION_TTL_HOURS`).

- **Login**: A new `UserSession` is created with a unique token hash and an expiration time [auth/service.py:35-40]().
- **Logout**: The corresponding `UserSession` is deleted, invalidating the token [auth/service.py:90-91]().
- **Session Expiration**: Expired sessions are automatically rejected and deleted when accessed [test/test_auth/test_auth_api.py:159-168]().

### Password Management

- **Hashing**: Passwords are hashed using `hash_password` before storage [auth/security.py:10]().
- **Verification**: `verify_password` is used to check provided passwords against stored hashes [auth/security.py:13]().
- **Change Password**: Users can change their password via `/api/auth/change-password`. The old password must be verified, and all existing sessions for that user are invalidated [auth/service.py:93-99]().

Sources: [auth/service.py:26-102](), [auth/schemas.py:29-33]()

### Super Admin Bootstrap

The system includes a bootstrap mechanism (`ensure_super_admin`) to create an initial super administrator if none exists. This is typically run during application startup.

Sources: [auth/bootstrap.py]()

## Team Management

The platform supports multi-tenancy through teams. Each user can belong to one or more teams, and data is scoped to the active team.

### Team and TeamMember Models

- `Team`: Represents a team with properties like `name`, `balance`, `member_limit`, and `model_config_source`.
- `TeamMember`: A many-to-many relationship between `User` and `Team`, defining a user's `role` within a specific team, their `status`, `total_cost`, and `cost_limit`.

Sources: [auth/models.py]()

### Team Controllers and API

The `api/team.py` router exposes endpoints for managing teams and their members.

```mermaid
graph TD
    subgraph "API Endpoints (api/team.py)"
        A["GET /api/team/balance"] --> B(team_controller.balance)
        C["POST /api/team/balance/topup"] --> D(team_controller.top_up)
        E["GET /api/team/balance/transactions"] --> F(team_controller.transactions)
        G["POST /api/team/invites"] --> H(team_controller.create_invite)
        I["GET /api/team/invites/{token}"] --> J(team_controller.invite_info)
        K["POST /api/team/invites/{token}/join"] --> L(team_controller.join_invite)
        M["GET /api/team/members"] --> N(team_controller.members)
        O["PATCH /api/team/members/{user_id}"] --> P(team_controller.update_member)
        Q["PUT /api/team/members/{user_id}/limit"] --> R(team_controller.set_member_limit)
        S["POST /api/team/members/{user_id}/reset-password"] --> T(team_controller.reset_member_password)
        U["DELETE /api/team/members/{user_id}"] --> V(team_controller.remove_member)
        W["GET /api/teams"] --> X(team_controller.teams)
        Y["POST /api/teams"] --> Z(team_controller.create_team)
        AA["PATCH /api/teams/{team_id}"] --> BB(team_controller.update_team)
        CC["DELETE /api/teams/{team_id}"] --> DD(team_controller.delete_team)
    end

    subgraph "TeamController (controllers/team.py)"
        B & D & F --> BalanceService[services/balance]
        H & J & L --> InvitesService[services/invites]
        N & P & R & T & V & X & Z & AA & BB & CC --> TeamModel[auth/models.py::Team, TeamMember]
    end
```
Sources: [api/team.py:53-299](), [controllers/team.py:47-259]()

### Invites System

Users join teams exclusively through invite links.
- **Creation**: Team administrators can generate invite links with a specific role (`creator`, `viewer`, `admin`) [api/team.py:105-118](). These links are valid for 24 hours [web/src/pages/MembersPage.vue:82]().
- **Registration**: New users can register using an invite token, automatically joining the team with the specified role [auth/schemas.py:37-43](), [auth/service.py:44-57]().
- **Joining**: Existing users can join a team by logging in and then using an invite link [api/team.py:131-145]().

Sources: [services/invites.py](), [test/test_auth/test_team_management.py:89-117]()

### Team Scoping of Data

Many data models, such as `AiModelConfig` and `ModelUsageRecord`, include a `team_id` field to ensure data isolation and multi-tenancy.

- **AI Model Configuration**: `AiModelConfig` instances can be scoped to a specific team (`team_id`) or be "official" (global, `team_id` is `None`) [test/test_auth/test_model_config_scoping.py:81-82](), [test/test_auth/test_model_config_scoping.py:92-93]().
- **Model Resolution**: When resolving AI model configurations, the system prioritizes team-specific configurations if the team's `model_config_source` is "custom". Otherwise, it falls back to official configurations [services/model_resolution.py:32-48](). Super administrators can always see and manage all configurations, regardless of scope [test/test_auth/test_model_config_scoping.py:115-118]().
- **Usage Records**: `ModelUsageRecord` also includes `team_id` and `user_id` to track usage per team and per user [models/usage_record.py:33-41]().

Sources: [models/usage_record.py:9-45](), [services/model_resolution.py:1-48](), [test/test_auth/test_model_config_scoping.py:74-178]()

## Role-Based Access Control (RBAC)

The system implements RBAC to control user permissions based on their role within a team or their global super-admin status.

### Roles

The `TeamRoleEnum` defines the available roles:
- `admin`: Team administrator.
- `creator`: Can create content.
- `viewer`: Can view content.

Additionally, there is a `super_admin` role for platform-level administration.

Sources: [utils/enums.py]()

### RBAC Matrix

| Feature / Action          | Super Admin | Team Admin | Creator | Viewer |
| :------------------------ | :---------- | :--------- | :------ | :----- |
| **Team Management**       |             |            |         |        |
| List all teams            | ✅          | ❌         | ❌      | ❌     |
| Create/Update/Delete team | ✅          | ❌         | ❌      | ❌     |
| View team balance         | ✅          | ✅         | ❌      | ❌     |
| Top-up team balance       | ✅          | ❌         | ❌      | ❌     |
| View balance transactions | ✅          | ✅         | ❌      | ❌     |
| **Member Management**     |             |            |         |        |
| List team members         | ✅          | ✅         | ❌      | ❌     |
| Create invite link        | ✅          | ✅         | ❌      | ❌     |
| Update member role        | ✅          | ✅         | ❌      | ❌     |
| Set member cost limit     | ✅          | ✅         | ❌      | ❌     |
| Reset member password     | ✅          | ✅         | ❌      | ❌     |
| Remove member             | ✅          | ✅         | ❌      | ❌     |
| **AI Model Configuration**|             |            |         |        |
| Create official config    | ✅          | ❌         | ❌      | ❌     |
| Create team config        | ✅          | ✅         | ❌      | ❌     |
| Mutate official config    | ✅          | ❌         | ❌      | ❌     |
| See other team config     | ✅          | ❌         | ❌      | ❌     |

Sources: [api/team.py:33-35](), [auth/deps.py](), [test/test_auth/test_team_management.py:81-85](), [test/test_auth/test_team_management.py:183-198](), [test/test_auth/test_model_config_scoping.py:74-178]()

### Implementation Details

- **`AuthContext`**: A dependency injection object (`AuthContext`) is used to pass the current user's authentication and team context throughout the request lifecycle [auth/deps.py]().
- **`require_roles` / `require_super_admin`**: FastAPI dependencies (`_ADMIN`, `_SUPER`) enforce role-based access for API endpoints [api/team.py:33-34]().
- **Self-Modification Prevention**: Users cannot modify their own role, status, cost limit, or remove themselves from a team [controllers/team.py:105-106](), [controllers/team.py:126-127](), [controllers/team.py:139-140]().

Sources: [auth/deps.py](), [api/team.py:33-35](), [controllers/team.py:105-106](), [controllers/team.py:126-127](), [controllers/team.py:139-140]()

## Security Headers

The application configures various HTTP security headers to enhance protection against common web vulnerabilities. These are typically set at the Nginx level in production deployments.

```nginx
# web/nginx.demo.conf
add_header X-Frame-Options "DENY";
add_header X-Content-Type-Options "nosniff";
add_header X-XSS-Protection "1; mode=block";
add_header Referrer-Policy "no-referrer-when-downgrade";
add_header Content-Security-Policy "default-src 'self' data:; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' ws: wss:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none';";
```
Sources: [web/nginx.demo.conf]()

These headers include:
- `X-Frame-Options: DENY`: Prevents clickjacking by disallowing embedding the page in iframes.
- `X-Content-Type-Options: nosniff`: Prevents browsers from MIME-sniffing a response away from the declared `Content-Type`.
- `X-XSS-Protection: 1; mode=block`: Enables the browser's XSS filter.
- `Referrer-Policy: no-referrer-when-downgrade`: Controls how much referrer information is sent with requests.
- `Content-Security-Policy`: A comprehensive policy to mitigate various attacks, specifying allowed sources for different types of content (scripts, styles, images, etc.).

Sources: [web/nginx.demo.conf:10-15]()

---

# Page: Testing, Tooling & Deployment

# Testing, Tooling & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/deploy-star-history.yml
- .gitignore
- auth/api.py
- deploy/demo/Dockerfile.backend
- deploy/demo/Dockerfile.frontend
- deploy/demo/Dockerfile.frontend-runtime
- deploy/demo/certbot-reload-nginx.sh
- deploy/demo/docker-compose.yml
- deploy/star-history-worker/README.md
- deploy/star-history-worker/scripts/update-readme.mjs
- deploy/star-history-worker/src/index.mjs
- deploy/star-history-worker/test/index.test.mjs
- deploy/star-history-worker/wrangler.jsonc
- test/conftest.py
- test/test_models/test_usage_record.py
- web/src/pages/ShortDramaStoryboardManualScene.spec.ts
- web/src/test/setup.ts

</details>



This page provides a high-level overview of the testing strategies, development tooling, deployment mechanisms, and operational aspects of the NovelVids platform. It covers how code quality is maintained through various test suites, how the application is packaged and deployed, and the continuous integration workflows that automate these processes. For detailed information on each topic, please refer to the linked child pages.

## Backend Test Suite

The backend codebase utilizes `pytest` for its comprehensive test suite. Tests are organized into a `test/` directory, mirroring the application's structure (e.g., `test_api`, `test_auth`, `test_controllers`, `test_services`, `test_models`). This organization ensures that tests are easily discoverable and maintainable, corresponding directly to the modules they validate. The `conftest.py` file plays a crucial role by defining shared fixtures, such as an in-memory SQLite database for isolated testing and patterns for stubbing external providers to control test environments.

For details, see [Backend Test Suite](#6.1).

Sources:
- [test/conftest.py:1-262]()
- [test/test_models/test_usage_record.py:1-36]()

## Frontend Test Setup

The frontend application employs `Vitest` for its unit and component testing. The configuration for `Vitest` is set up to integrate with `@testing-library/jest-dom` for enhanced DOM assertions. A key part of the frontend test setup is `web/src/test/setup.ts`, which includes global setup logic like enabling auto-unmount for Vue test utilities, mocking browser APIs such as `localStorage` and `IntersectionObserver`, and setting the default locale for internationalization tests. Component specifications follow conventions that involve mocking the API client (`api.ts`) to ensure tests are focused on component logic rather than backend interactions.

For details, see [Frontend Test Setup](#6.2).

Sources:
- [web/src/test/setup.ts:1-50]()
- [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:1-146]()

## Deployment, Scripts & Ops

Deployment of NovelVids is primarily managed through `Docker` and `docker-compose`, facilitating both local development and production-like demo environments. The `deploy/demo` directory contains `docker-compose.yml` and various `Dockerfile`s (`Dockerfile.backend`, `Dockerfile.frontend`, `Dockerfile.frontend-runtime`) that define how the application services are built and run. `Nginx` configurations are included for serving the frontend and proxying backend requests, often integrated with `Certbot` for SSL certificate management.

A notable operational component is the `star-history` worker, a Cloudflare Worker that fetches GitHub star history and renders it as an SVG card. This worker is deployed via GitHub Actions, demonstrating an example of automated deployment for auxiliary services. The `scripts/` directory houses various utility scripts for tasks like creating demo snapshots, seeding databases, and performing backfills. `GitHub Actions` workflows automate testing, building, and deployment processes across the repository.

For details, see [Deployment, Scripts & Ops](#6.3).

### Deployment Architecture Overview

```mermaid
graph TD
    subgraph "Development/Demo Environment"
        User[("Developer/User")] -->|Accesses| NginxFrontend(Nginx Frontend)
        NginxFrontend -->|Serves Static Files| DockerFrontend(Docker: Frontend)
        NginxFrontend -->|Proxies API Requests| DockerBackend(Docker: Backend)
        DockerBackend -->|Interacts With| SQLiteDB(SQLite Database)
    end

    subgraph "Auxiliary Services"
        GitHubActions(GitHub Actions) -->|Deploys| CloudflareWorker(Cloudflare Worker: Star History)
        CloudflareWorker -->|Fetches Data From| GitHubAPI(GitHub API)
        CloudflareWorker -->|Renders SVG| SVGCard(SVG Star History Card)
        GitHubActions -->|Updates| README(README.md)
    end

    subgraph "Scripts & Automation"
        ScriptsDir(scripts/ directory)
        ScriptsDir -->|Manages| DemoSnapshot(Demo Snapshot)
        ScriptsDir -->|Manages| Seeds(Database Seeds)
        ScriptsDir -->|Manages| Backfills(Data Backfills)
        GitHubActions -->|Runs Tests & Builds| DockerBackend
        GitHubActions -->|Runs Tests & Builds| DockerFrontend
    end

    style User fill:#fff,stroke:#333,stroke-width:2px
    style NginxFrontend fill:#f9f,stroke:#333,stroke-width:2px
    style DockerFrontend fill:#ccf,stroke:#333,stroke-width:2px
    style DockerBackend fill:#ccf,stroke:#333,stroke-width:2px
    style SQLiteDB fill:#cfc,stroke:#333,stroke-width:2px
    style GitHubActions fill:#fcc,stroke:#333,stroke-width:2px
    style CloudflareWorker fill:#ffc,stroke:#333,stroke-width:2px
    style GitHubAPI fill:#eee,stroke:#333,stroke-width:2px
    style SVGCard fill:#eee,stroke:#333,stroke-width:2px
    style README fill:#eee,stroke:#333,stroke-width:2px
    style ScriptsDir fill:#eef,stroke:#333,stroke-width:2px
    style DemoSnapshot fill:#eef,stroke:#333,stroke-width:2px
    style Seeds fill:#eef,stroke:#333,stroke-width:2px
    style Backfills fill:#eef,stroke:#333,stroke-width:2px
```
Sources:
- [deploy/demo/docker-compose.yml]()
- [deploy/demo/Dockerfile.backend]()
- [deploy/demo/Dockerfile.frontend]()
- [deploy/demo/Dockerfile.frontend-runtime]()
- [deploy/demo/certbot-reload-nginx.sh]()
- [deploy/star-history-worker/src/index.mjs:1-160]()
- [deploy/star-history-worker/test/index.test.mjs:1-97]()
- [deploy/star-history-worker/wrangler.jsonc:1-16]()
- [deploy/star-history-worker/README.md:1-26]()
- [deploy/star-history-worker/scripts/update-readme.mjs:1-33]()
- [.github/workflows/deploy-star-history.yml:1-57]()

### Star History Worker Workflow

```mermaid
graph TD
    A[Push to main branch or workflow_dispatch] --> B{Changes in deploy/star-history-worker/ or .github/workflows/deploy-star-history.yml?}
    B -- Yes --> C[Run GitHub Action: Deploy Star Growth Card]
    C --> D[Checkout Repository]
    D --> E[Test card renderer (node --test test/index.test.mjs)]
    E --> F[Deploy card Worker to Cloudflare (wrangler-action)]
    F --> G{Deployment URL generated?}
    G -- Yes --> H[Update README.md with new URL (update-readme.mjs)]
    H --> I[Commit README.md changes]
    I --> J[Push changes to main branch]
    B -- No --> K[Skip workflow]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#fcc,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#eee,stroke:#333,stroke-width:2px
```
Sources:
- [.github/workflows/deploy-star-history.yml:1-57]()
- [deploy/star-history-worker/test/index.test.mjs:1-97]()
- [deploy/star-history-worker/scripts/update-readme.mjs:1-33]()

## Design Docs & Superpowers Workflow

The development process for new features often follows a structured "Superpowers Workflow" documented within the `docs/superpowers` directory. This workflow emphasizes a clear progression from initial plans and specifications to verification. Each feature typically has dedicated design documents that outline its purpose, technical implementation, and testing strategy. Additionally, a `design-qa.md` document serves as a checklist or guide for quality assurance during the design and implementation phases, ensuring that new features meet defined standards and requirements.

For details, see [Design Docs & Superpowers Workflow](#6.4).

Sources:
- [docs/superpowers/README.md]()
- [docs/design-qa.md]()

---

# Page: Backend Test Suite

# Backend Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- auth/api.py
- deploy/demo/Dockerfile.backend
- deploy/demo/Dockerfile.frontend
- deploy/demo/Dockerfile.frontend-runtime
- deploy/demo/certbot-reload-nginx.sh
- deploy/demo/docker-compose.yml
- test/conftest.py
- test/test_models/test_usage_record.py
- test/test_services/test_creation_agent_history.py
- test/test_services/test_scene_media_resolve.py
- test/test_services/test_schema_compat_legacy.py

</details>



This page details the backend test suite for the NovelVids project. It covers the directory structure of tests, the use of `conftest.py` for fixtures, the in-memory database setup, and patterns for stubbing external providers. The goal is to ensure the reliability and correctness of the backend services, controllers, and API endpoints.

## Test Structure

The backend tests are organized under the `test/` directory, mirroring the main application's structure. This organization helps in locating tests relevant to specific parts of the codebase.

```mermaid
graph TD
    A[test/] --> B[test_api/];
    A --> C[test_auth/];
    A --> D[test_controllers/];
    A --> E[test_services/];
    A --> F[test_models/];
    A --> G[conftest.py];
    B --> B1[test_auth_api.py];
    C --> C1[test_auth_service.py];
    D --> D1[test_novel_controller.py];
    E --> E1[test_creation_agent_history.py];
    E --> E2[test_schema_compat_legacy.py];
    E --> E3[test_scene_media_resolve.py];
    F --> F1[test_usage_record.py];
```
**Diagram 6.1.1: Backend Test Directory Structure**

Sources:
- [test/test_services/test_creation_agent_history.py]()
- [test/test_services/test_schema_compat_legacy.py]()
- [test/conftest.py]()
- [test/test_services/test_scene_media_resolve.py]()
- [test/test_models/test_usage_record.py]()
- [auth/api.py]()

### `test_api/`

Contains tests for the API endpoints, focusing on request/response cycles, authentication, and authorization. For example, `auth/api.py` defines authentication-related endpoints, and `test_api/test_auth_api.py` would contain tests for these.

Sources:
- [auth/api.py:16-19]()

### `test_auth/`

Houses tests specifically for the authentication and authorization logic, including user management, token handling, and permission checks.

### `test_controllers/`

Tests the business logic implemented in the controllers, ensuring that data manipulation and interactions with services are correct.

### `test_services/`

Focuses on the core business logic and utility functions within the `services/` layer. This includes tests for complex operations like `prepare_history` in the creation agent [test/test_services/test_creation_agent_history.py:39](), and schema compatibility migrations like `ensure_shared_team_columns` [test/test_services/test_schema_compat_legacy.py:42]().

Sources:
- [test/test_services/test_creation_agent_history.py:39]()
- [test/test_services/test_schema_compat_legacy.py:42]()

### `test_models/`

Verifies the behavior of Tortoise ORM models, including their fields, relationships, and default values. An example is `test_usage_record_creates_and_defaults` [test/test_models/test_usage_record.py:8]() which checks the creation and default values of `ModelUsageRecord`.

Sources:
- [test/test_models/test_usage_record.py:8]()

## `conftest.py` Fixtures

The `test/conftest.py` file is crucial for setting up the testing environment. It defines pytest fixtures that provide common resources and setup/teardown logic for tests.

```mermaid
graph TD
    A[conftest.py] --> B[test_env];
    A --> C[initialize_db];
    A --> D[clear_db];
    A --> E[client];
    A --> F[sql_profiler];

    C -- "Initializes Tortoise ORM" --> C1[Tortoise.init];
    C -- "Generates DB schema" --> C2[Tortoise.generate_schemas];
    C1 -- "Uses in-memory SQLite" --> C3["sqlite://:memory:"];
    C1 -- "Discovers models" --> C4[models.__all__];
    C1 -- "Conditionally adds auth.models" --> C5[AUTH_ENABLED];

    D -- "Deletes all data" --> D1[Model.all().delete()];
    D -- "Resets login throttle" --> D2[login_throttle.reset()];

    E -- "Provides FastAPI test client" --> E1[httpx.AsyncClient];
    E1 -- "Connects to main.app" --> E2[ASGITransport(app=app)];

    F -- "Captures SQL queries" --> F1[SQLQueryRecorder];
    F1 -- "Logs from tortoise.db_client" --> F2[logging.getLogger("tortoise.db_client")];
```
**Diagram 6.1.2: `conftest.py` Fixtures and Their Roles**

Sources:
- [test/conftest.py:69-72]()
- [test/conftest.py:77-103]()
- [test/conftest.py:105-160]()
- [test/conftest.py:162-165]()
- [test/conftest.py:167-201]()
- [test/conftest.py:81-93]()
- [test/conftest.py:95-99]()
- [test/conftest.py:124-125]()
- [test/conftest.py:163]()
- [test/conftest.py:163]()
- [test/conftest.py:168-190]()

### `test_env` Fixture

The `test_env` fixture [test/conftest.py:69-72]() loads environment variables from a `.test.env` file located in the `test/` directory. This allows for test-specific configurations, such as API keys for external services, without affecting the development or production environments.

Sources:
- [test/conftest.py:69-72]()
- [test/conftest.py:52-64]()

### In-Memory Database (`initialize_db` and `clear_db`)

The `initialize_db` fixture [test/conftest.py:77-103]() sets up an in-memory SQLite database for each test session. This ensures that tests run against a clean, isolated database instance, preventing side effects between test runs. It initializes Tortoise ORM, discovers application models, and generates the database schema. If `AUTH_ENABLED` is true, it also registers authentication models [test/conftest.py:91-93]().

The `clear_db` fixture [test/conftest.py:105-160]() runs before each test function (`scope="function"`) and clears all data from the database, effectively resetting the state for every test. This is achieved by deleting all records from key models like `Novel`, `Chapter`, `AiTask`, etc. [test/conftest.py:127-141](). It also resets the `login_throttle` [test/conftest.py:124-125]() to ensure rate limiting doesn't interfere with tests.

Sources:
- [test/conftest.py:77-103]()
- [test/conftest.py:105-160]()
- [test/conftest.py:81-93]()
- [test/conftest.py:95-99]()
- [test/conftest.py:127-141]()
- [test/conftest.py:124-125]()

### `client` Fixture

The `client` fixture [test/conftest.py:162-165]() provides an `httpx.AsyncClient` instance configured to interact with the FastAPI application (`main.app`) directly. This allows for making HTTP requests to the API endpoints within tests without needing to run a separate server.

Sources:
- [test/conftest.py:162-165]()
- [test/conftest.py:163]()

### `sql_profiler` Fixture

The `sql_profiler` fixture [test/conftest.py:193-201]() is a context manager that captures SQL queries executed by Tortoise ORM during a test. It uses a custom `SQLQueryRecorder` logging handler [test/conftest.py:168-190]() to intercept log messages from `tortoise.db_client` and store the executed SQL statements. This is useful for performance testing and identifying N+1 query issues.

Sources:
- [test/conftest.py:193-201]()
- [test/conftest.py:168-190]()

## Provider Stubbing Patterns

Stubbing external providers is essential for isolating tests from external dependencies and ensuring consistent, fast test execution.

### `monkeypatch` for Service Stubbing

Pytest's `monkeypatch` fixture is extensively used to replace external service calls or utility functions with mock implementations.

**Example: Stubbing Media URL Resolution**

In `test_scene_media_resolve.py`, the `resolve_media_url` function, which would normally interact with an external storage provider to generate signed URLs, is replaced with a simple mock that prefixes the URL with "signed://" [test/test_services/test_scene_media_resolve.py:26-28](). This allows testing the `SceneOut` schema's media resolution logic without actual network calls.

```python
# test/test_services/test_scene_media_resolve.py
def test_scene_out_resolves_first_last_frame(monkeypatch):
    calls: list[str] = []
    monkeypatch.setattr(
        "schemas.scene.resolve_media_url",
        lambda raw: calls.append(raw) or f"signed://{raw}",
    )
    # ... test logic ...
```

Similarly, `_normalize_scene_metadata`'s dependency on `normalize_media_url` is stubbed to control its behavior during tests [test/test_services/test_scene_media_resolve.py:57-60]().

Sources:
- [test/test_services/test_scene_media_resolve.py:26-28]()
- [test/test_services/test_scene_media_resolve.py:57-60]()

**Example: Stubbing AI Model Responses**

In `test_creation_agent_history.py`, the `FunctionModel` is used to provide a mock `model` function [test/test_services/test_creation_agent_history.py:35-36]() that simulates an AI model's response. This allows testing the `prepare_history` logic without making actual calls to an LLM.

```python
# test/test_services/test_creation_agent_history.py
    def model(messages, info):
        calls.append(messages)
        return ModelResponse(parts=[TextPart('已调整前两轮光线，保留人物设定。')])
    limits = AgentConfiguration(history_runs=2, max_context_characters=12000)
    history = await prepare_history(conversation, current, limits, FunctionModel(model))
```

Sources:
- [test/test_services/test_creation_agent_history.py:35-36]()
- [test/test_services/test_creation_agent_history.py:39]()

### `AUTH_ENABLED` Environment Variable

The `AUTH_ENABLED` environment variable [deploy/demo/docker-compose.yml:12]() is used to conditionally enable or disable authentication-related features. In tests, this can be set via the `.test.env` file or directly in `conftest.py` to test both authenticated and unauthenticated scenarios. The `initialize_db` fixture uses this to conditionally register `auth.models` [test/conftest.py:91-93]().

Sources:
- [deploy/demo/docker-compose.yml:12]()
- [test/conftest.py:91-93]()

## Schema Compatibility Regression Tests

The `test_schema_compat_legacy.py` file [test/test_services/test_schema_compat_legacy.py]() contains regression tests for database schema migrations. These tests simulate scenarios where the database schema might be older than the application's model definitions (e.g., missing columns) and verify that the `schema_compat` services correctly apply necessary migrations without data loss or errors.

**Example: `test_shared_team_columns_restore_legacy_schema`**

This test [test/test_services/test_schema_compat_legacy.py:26]() explicitly drops columns like `scope` from `ai_model_configs` and `created_by` from `novels` to simulate a legacy database. It then calls `ensure_shared_team_columns()` [test/test_services/test_schema_compat_legacy.py:42]() and asserts that the columns are restored and new data can be inserted correctly.

```python
# test/test_services/test_schema_compat_legacy.py
@pytest.mark.asyncio
async def test_shared_team_columns_restore_legacy_schema():
    connection = Tortoise.get_connection("default")
    await connection.execute_script("ALTER TABLE ai_model_configs DROP COLUMN scope;")
    await connection.execute_script("ALTER TABLE novels DROP COLUMN created_by;")
    # ... assertions ...
    await ensure_shared_team_columns()
    # ... more assertions and data insertion ...
```

Sources:
- [test/test_services/test_schema_compat_legacy.py:26]()
- [test/test_services/test_schema_compat_legacy.py:42]()
- [test/test_services/test_schema_compat_legacy.py:31-32]()

This approach ensures that the application can gracefully handle schema evolution and maintain backward compatibility during updates.

---

# Page: Frontend Test Setup

# Frontend Test Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/lib/helpers.ts
- web/lib/utils.ts
- web/package-lock.json
- web/src/features/workbench/interaction/workbenchSelection.test.ts
- web/src/features/workbench/interaction/workbenchSelection.ts
- web/src/features/workbench/runtime/workbenchFlowBinding.test.ts
- web/src/features/workbench/runtime/workbenchFlowRuntime.test.ts
- web/src/features/workbench/runtime/workbenchFlowRuntime.ts
- web/src/pages/ShortDramaStoryboardManualScene.spec.ts
- web/src/test/setup.ts
- web/vitest.config.ts

</details>



This page details the setup for frontend testing in the NovelVids project, focusing on the Vitest configuration, the global test setup file (`web/src/test/setup.ts`)(), component testing conventions, and the mocking of the API client.

## Vitest Configuration

The frontend tests are configured using Vitest. The primary configuration is located in `web/vitest.config.ts`().

The key aspects of the configuration include:
*   **Plugins**: The `@vitejs/plugin-vue` plugin is used to enable testing of Vue components [web/vitest.config.ts:6]().
*   **Path Aliases**: The `@` alias is configured to point to the `web/src` directory, simplifying imports within tests [web/vitest.config.ts:8-10]().
*   **Test Environment**: Tests run in a `jsdom` environment, which simulates a browser environment for DOM manipulation [web/vitest.config.ts:13]().
*   **Setup Files**: The `web/src/test/setup.ts` file is executed before each test suite to set up the testing environment [web/vitest.config.ts:14]().
*   **Mock Restoration**: `restoreMocks: true` ensures that mocks are reset after each test, preventing test pollution [web/vitest.config.ts:15]().

Sources:
*   `web/vitest.config.ts`

## Global Test Setup (`web/src/test/setup.ts`)

The `web/src/test/setup.ts` file provides global setup for the Vitest environment.

### Auto Unmount
The `enableAutoUnmount(afterEach)` function from `@vue/test-utils` is called to automatically unmount Vue components after each test, preventing memory leaks and ensuring a clean state for subsequent tests [web/src/test/setup.ts:1,6]().

### Jest DOM Matchers
The `@testing-library/jest-dom/vitest` import provides custom Jest matchers for DOM assertions, enhancing the readability and expressiveness of tests [web/src/test/setup.ts:2]().

### Local Storage Mock
A `createMemoryStorage` function is defined to create an in-memory implementation of the `Storage` interface [web/src/test/setup.ts:8-17](). This mock is then used to replace `window.localStorage` and `globalThis.localStorage` if they are not already defined or are not functions, ensuring that tests do not interact with actual browser storage [web/src/test/setup.ts:20-24]().

### `HTMLElement.prototype.scrollIntoView` Mock
The `scrollIntoView` method of `HTMLElement.prototype` is mocked to an empty function [web/src/test/setup.ts:26-29](). This prevents errors or unexpected behavior in tests that might trigger this method, as `jsdom` does not fully implement layout and rendering.

### `IntersectionObserver` Stub
An `IntersectionObserverStub` class is provided to mock the `IntersectionObserver` API [web/src/test/setup.ts:31-41](). This stub replaces the global `IntersectionObserver` if it's undefined, allowing components that rely on this API to be tested without a full browser environment [web/src/test/setup.ts:44-46]().

### Internationalization (i18n) Setup
The `setLocale` function from `@/i18n` is used to set the default locale to Chinese (`'zh'`) for all tests [web/src/test/setup.ts:49](). Additionally, `beforeEach(() => setLocale('zh'))` ensures that the locale is reset to Chinese before every test, maintaining consistency [web/src/test/setup.ts:50]().

Sources:
*   `web/src/test/setup.ts`

## Component Spec Conventions

Frontend component tests follow a consistent structure and leverage Vitest, `@vue/test-utils`, and `@testing-library/vue`.

### Example Test Structure
A typical component test, such as `web/src/pages/ShortDramaStoryboardManualScene.spec.ts`(), demonstrates these conventions:

1.  **Imports**: Necessary functions from `vitest`, `@vue/test-utils`, `pinia`, `vue-router`, and the component under test are imported [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:1-7]().
2.  **API Client Mocking**: The `api` client is extensively mocked using `vi.mock` to control its behavior during tests. This is crucial for isolating component logic from backend dependencies [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:9-32]().
3.  **`beforeEach` Hook**: The `beforeEach` hook is used to set up a clean state before each test. This includes:
    *   Activating a new Pinia store [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:59]().
    *   Clearing all mocks [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:60]().
    *   Clearing `sessionStorage` [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:61]().
    *   Mocking specific API client methods with desired resolved values [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:62-78]().
4.  **`mountPage` Helper**: A helper function `mountPage` is often used to encapsulate the common setup for mounting the component, including router and Pinia plugin registration [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:46-55]().
5.  **Assertions**: Tests use `expect` with matchers from `@testing-library/jest-dom/vitest` to assert on component behavior, DOM structure, and API calls [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:84-88]().
6.  **`flushPromises`**: `flushPromises()` is frequently used to wait for all pending promises to resolve, which is essential when testing asynchronous operations like API calls [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:83,86]().

Sources:
*   `web/src/pages/ShortDramaStoryboardManualScene.spec.ts`

## Mocking the API Client

The frontend's interaction with the backend API is handled by the `api` client defined in `web/src/api.ts`. For testing purposes, this client is mocked to ensure tests are fast, deterministic, and isolated.

### `vi.mock` Usage
The primary method for mocking the API client is `vi.mock('@/api', ...)` [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:9-32](). This allows replacing the actual `api` object with a mock object where specific methods can be controlled.

```mermaid
graph TD
    A["Test File (e.g., ShortDramaStoryboardManualScene.spec.ts)"] --> B["`vi.mock('@/api')`"];
    B --> C["Original `api` module"];
    B --> D["Mocked `api` object"];
    D -- "Overrides specific methods" --> E["`vi.fn()` for each API method"];
    E -- "Configured in `beforeEach`" --> F["`mockResolvedValue()` or `mockRejectedValue()`"];
    F --> G["Component under test"];
    G -- "Calls `api.someMethod()`" --> E;
    E -- "Returns mocked data/error" --> G;
    G -- "Renders based on data" --> H["Assertions on DOM/behavior"];
    E -- "Assertions on calls" --> I["`expect(api.someMethod).toHaveBeenCalledWith(...)`"];
```
**Diagram: API Client Mocking Flow**

### Mocking Specific Methods
Within the `vi.mock` callback, the `actual.api` object is spread, and individual API methods are replaced with `vi.fn()` [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:15-31](). This creates mock functions that can be spied upon and configured.

### Configuring Mock Behavior
In the `beforeEach` hook, these mock functions are configured using `mockResolvedValue()` or `mockRejectedValue()` to simulate successful API responses or errors, respectively [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:62-78](). This allows tests to precisely control the data returned by the API.

### Asserting API Calls
Tests can then assert that specific API methods were called with the expected arguments using `expect(api.someMethod).toHaveBeenCalledWith(...)` [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:87-88]().

Sources:
*   `web/src/pages/ShortDramaStoryboardManualScene.spec.ts`

---

# Page: Deployment, Scripts & Ops

# Deployment, Scripts & Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/deploy-star-history.yml
- .gitignore
- deploy/demo/README.md
- deploy/star-history-worker/README.md
- deploy/star-history-worker/scripts/update-readme.mjs
- deploy/star-history-worker/src/index.mjs
- deploy/star-history-worker/test/index.test.mjs
- deploy/star-history-worker/wrangler.jsonc
- scripts/create_demo_snapshot.py
- scripts/seed_model_pricing.py
- services/billing/catalog.py
- services/cover_derivatives.py
- services/security/headers.py
- test/test_scripts/test_create_demo_snapshot.py
- test/test_security_configuration.py
- test/test_services/test_billing_catalog.py
- test/test_services/test_cover_derivatives.py
- web/nginx.demo.conf
- web/src/components/SceneAssetVariantPicker.spec.ts
- web/src/components/SceneAssetVariantPicker.vue

</details>



This page details the deployment strategies, operational scripts, and continuous integration workflows used in the NovelVids project. It covers the Docker-based deployment for demo environments, Nginx configurations, Certbot for SSL, the GitHub star history worker, various utility scripts for data management, and GitHub Actions for automation.

## Demo Deployment with Docker Compose

The project provides a dedicated demo deployment setup using Docker Compose, designed for a public, isolated demonstration environment. This setup enforces existing Role-Based Access Control (RBAC), ensuring that public accounts are restricted to a `viewer` role with read-only access.

### Security Boundaries

The demo environment is configured with several security measures:
*   **Database Isolation**: The demo database only retains explicitly whitelisted project IDs. All user accounts, sessions, invitations, billing records, vendor task IDs, actual model configurations, and non-display AI tasks are removed. The snapshot rebuilds a catalog of supported models without keys or callable addresses, allowing viewers to browse model capabilities without enabling generation. [deploy/demo/README.md:7-10]()
*   **AI Task Data**: For each selected project, only the latest completed project analysis results are retained for display. Request parameters for these tasks are stripped down to `novel_id`, with all other AI tasks, errors, and execution stages removed. [deploy/demo/README.md:10-12]()
*   **Media Handling**: Only media files explicitly referenced by retained projects are copied. Remote HTTPS media can be localized during export, and the runtime is fixed to `OSS_PROVIDER=local`. [deploy/demo/README.md:13-14]()
*   **Backend and Frontend Isolation**: The backend runs as a single worker, non-root, with a read-only root filesystem. The frontend is published only to the host's `127.0.0.1:18080`. [deploy/demo/README.md:15-16]()
*   **API Documentation**: API documentation is enabled only in the demo environment. For production, `API_DOCS_ENABLED=false` should be set. [deploy/demo/README.md:16-17]()
*   **Rate Limiting**: Both the application and Nginx provide layered login rate limiting. Container ports are not directly exposed to the public internet. [deploy/demo/README.md:17-18]()
*   **No Sensitive Data in Containers**: Containers do not contain `.env` files, model keys, or OSS credentials. The database does not contain HTTP/OSS media references. [deploy/demo/README.md:79]()

### Golden Snapshot Creation

A "golden snapshot" is created from a local SQLite database, ensuring a consistent, recoverable, read-only demo state. This process involves:
1.  **Explicit Project Selection**: The script only accepts explicit project IDs. [deploy/demo/README.md:20]()
2.  **SQLite Backup API**: Uses SQLite's backup API to obtain a consistent copy of the database. [scripts/create_demo_snapshot.py:12]()
3.  **Data Sanitization**: Removes sensitive information such as accounts, sessions, billing, real model configurations, and unselected projects. [scripts/create_demo_snapshot.py:12-13]()
4.  **Model Catalog Reconstruction**: Rebuilds a catalog of model capabilities without keys, making them non-callable. [scripts/create_demo_snapshot.py:13-14]()
5.  **Media Copying**: Only local files actually referenced by the retained data are copied to the media directory. [scripts/create_demo_snapshot.py:14]()
6.  **Cover Derivatives**: Generates list thumbnails and detail preview images for project covers. [deploy/demo/README.md:35]()

The `create_snapshot` function in `scripts/create_demo_snapshot.py` performs these operations. It takes the source database path, source media path, output directory, a list of project IDs to retain, a demo username, password, and team name as arguments. [scripts/create_demo_snapshot.py:760-768]()

```bash
uv run python -m scripts.create_demo_snapshot \
  --source-db data/novelvids.db \
  --source-media media \
  --output-dir demo_seed \
  --project-id 1 \
  --project-id 2 \
  --username demo \
  --password '<公开演示密码>' \
  --team-name '在线演示团队' \
  --vendor-remote
```
Sources:
* [deploy/demo/README.md:1-35]()
* [scripts/create_demo_snapshot.py:1-795]()
* [test/test_scripts/test_create_demo_snapshot.py:1-299]()

### Build and Upload

The frontend is built in a trusted local environment and then `web/dist` is uploaded.
```bash
cd web
npm ci
npm run test
npm run typecheck
npm run build
```
The backend image uses `deploy/demo/Dockerfile.backend` and `uv.lock`. The frontend runtime image uses `Dockerfile.frontend-runtime` to encapsulate the local `dist` directory. Both are tagged as `novelvids-demo-*:current`, and Docker Compose does not implicitly build or upgrade dependencies at startup. [deploy/demo/README.md:38-49]()

### Daily Reset

A systemd timer (`novelvids-demo-reset.timer`) is configured to reset the demo environment daily at `00:00` Beijing time.
1.  Creates a complete new runtime copy from `golden/`.
2.  Stops the two demo containers and atomically swaps `runtime/`.
3.  Waits for health checks; automatically restores `previous/` if health checks fail. [deploy/demo/README.md:63-68]()

The first deployment also involves running `/srv/novelvids-demo/reset-demo.sh` directly. [deploy/demo/README.md:70]()

### Deployment Architecture

The demo deployment uses Nginx as a reverse proxy for the FastAPI backend and Vue frontend. Certbot is used for SSL certificate management.

Title: "Demo Deployment Architecture"
```mermaid
graph TD
    A[User] -->|HTTPS| B(Nginx)
    B -->|HTTP| C(FastAPI Backend)
    B -->|HTTP| D(Vue Frontend)
    C --> E(PostgreSQL/SQLite DB)
    C --> F(Object Storage)
    subgraph Docker Compose
        C
        D
        E
        F
    end
    subgraph Host Machine
        B
        Certbot
        ResetScript(reset-demo.sh)
        GoldenData(golden/ DB & Media)
        RuntimeData(runtime/ DB & Media)
        PreviousData(previous/ DB & Media)
    end
    ResetScript --> GoldenData
    ResetScript --> RuntimeData
    ResetScript --> PreviousData
    Nginx -- "SSL Certs" --> Certbot
```
Sources:
* [deploy/demo/README.md:1-80]()
* [web/nginx.demo.conf]()

## Scripts

The `scripts/` directory contains various utility scripts for managing the application's data and state.

### `create_demo_snapshot.py`

This script is crucial for generating the demo environment's "golden snapshot". It sanitizes a local SQLite database and media directory to create a secure, read-only demo version.

Key functionalities:
*   **Password Hashing**: `_hash_password` [scripts/create_demo_snapshot.py:69-75]() generates a PBKDF2_HMAC-SHA256 hash for the demo user's password.
*   **Table Operations**: `_tables` [scripts/create_demo_snapshot.py:78-81]() retrieves existing table names, and `_delete_all` [scripts/create_demo_snapshot.py:84-90]() deletes all records from specified tables.
*   **Demo Model Configuration**: `_insert_demo_supported_models` [scripts/create_demo_snapshot.py:93-175]() reconstructs a read-only catalog of AI model configurations (`ai_model_configs`) with disabled base URLs (`DEMO_MODEL_BASE_URL`) and empty API keys. This allows the frontend to display available models without enabling actual generation.
*   **Project Analysis Task Retention**: `_retain_project_analysis_tasks` [scripts/create_demo_snapshot.py:178-250]() keeps only the latest completed project analysis tasks for selected projects, stripping sensitive request parameters.
*   **Sensitive Data Removal**: `_remove_sensitive_data` [scripts/create_demo_snapshot.py:253-300]() removes user sessions, team invites, model usage records, and balance transactions. It also sanitizes user and team data, setting balances and limits to zero.
*   **Media Reference Rewriting**: `_rewrite_remote_references` [scripts/create_demo_snapshot.py:303-400]() converts remote media URLs to local paths and copies the corresponding files.
*   **Video Poster Generation**: `_generate_video_posters` [scripts/create_demo_snapshot.py:403-440]() generates video posters for local video files.
*   **Main Snapshot Function**: `create_snapshot` [scripts/create_demo_snapshot.py:443-768]() orchestrates the entire process, including database backup, data sanitization, media copying, and user/team setup for the demo.

Sources:
* [scripts/create_demo_snapshot.py:1-795]()
* [test/test_scripts/test_create_demo_snapshot.py:1-299]()

### `seed_model_pricing.py`

This script is used to seed or update the pricing information for AI models in the database. It leverages the `services.billing.catalog` module to get default pricing for various AI models.

The `pricing_for` function in `services/billing/catalog.py` determines the official default pricing for a given `AiModelConfig`. It checks for image, video, and LLM models and returns a dictionary containing pricing details (type, currency, prices, input image costs, etc.). [services/billing/catalog.py:77-87]()

Sources:
* [services/billing/catalog.py:1-87]()
* [scripts/seed_model_pricing.py]()
* [test/test_services/test_billing_catalog.py:1-85]()

## GitHub Actions

GitHub Actions are used for continuous integration and deployment.

### `deploy-star-history.yml`

This workflow is responsible for deploying the Star Growth Card Cloudflare Worker.

**Trigger**:
*   `workflow_dispatch`: Manual trigger. [.github/workflows/deploy-star-history.yml:4]()
*   `push` to `main` branch: Triggered when changes occur in `deploy/star-history-worker/**` or `.github/workflows/deploy-star-history.yml`. [.github/workflows/deploy-star-history.yml:5-9]()

**Permissions**: Requires `contents: write` to update the `README.md` with the deployment URL. [.github/workflows/deploy-star-history.yml:13]()

**Jobs**:
*   `deploy`:
    *   `Check out repository`: Checks out the codebase. [.github/workflows/deploy-star-history.yml:24-25]()
    *   `Test card renderer`: Runs tests for the Cloudflare Worker. [.github/workflows/deploy-star-history.yml:27-29]()
    *   `Deploy card Worker`: Uses `cloudflare/wrangler-action@v4` to deploy the worker. It uses `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, and `STAR_HISTORY_GITHUB_TOKEN` secrets. [.github/workflows/deploy-star-history.yml:31-42]()
    *   `Put deployment URL in README`: Executes a Node.js script (`update-readme.mjs`) to embed the deployed worker's URL into the `README.md`. [.github/workflows/deploy-star-history.yml:44-46]()
    *   `Commit README card URL`: Commits the updated `README.md` if changes were made. [.github/workflows/deploy-star-history.yml:48-55]()

Sources:
* [.github/workflows/deploy-star-history.yml:1-55]()
* [deploy/star-history-worker/README.md:1-26]()

## Star History Worker

The `deploy/star-history-worker` directory contains a Cloudflare Worker that fetches GitHub repository star history and renders it as an SVG card.

### Functionality

*   **GitHub API Interaction**: `fetchRepositoryHistory` [deploy/star-history-worker/src/index.mjs:47-91]() fetches repository metadata and star history from the GitHub API. It handles pagination and requires a `GITHUB_TOKEN`.
*   **Data Normalization**: `normalizeHistory` [deploy/star-history-worker/test/index.test.mjs:12-21]() converts weekly star data into chronological daily totals.
*   **Cumulative Points Calculation**: `buildCumulativePoints` [deploy/star-history-worker/test/index.test.mjs:23-32]() calculates cumulative star counts over time.
*   **SVG Rendering**: `renderStarHistoryCard` [deploy/star-history-worker/src/index.mjs:102-160]() generates an accessible, responsive-theme SVG card based on the star history data.
*   **Caching**: The worker caches the generated SVG card for 6 hours to reduce GitHub API calls and improve performance. [deploy/star-history-worker/src/index.mjs:18-22]()
*   **Error Handling**: Provides a fallback error card if data fetching or rendering fails. [deploy/star-history-worker/src/index.mjs:37-43]()

### Deployment and Configuration

The worker is deployed to Cloudflare Workers using the GitHub Actions workflow described above. It requires the following secrets:
*   `CLOUDFLARE_API_TOKEN`: For deploying the worker.
*   `CLOUDFLARE_ACCOUNT_ID`: Cloudflare account identifier.
*   `STAR_HISTORY_GITHUB_TOKEN`: A fine-grained GitHub Token with `Metadata: Read` permission for the target repository.

The worker exposes two endpoints:
*   `/card.svg`: Renders the star growth card.
*   `/health`: A health check endpoint.

Sources:
* [deploy/star-history-worker/src/index.mjs:1-313]()
* [deploy/star-history-worker/test/index.test.mjs:1-97]()
* [deploy/star-history-worker/README.md:1-26]()

## Nginx Configuration

The `web/nginx.demo.conf` file provides the Nginx configuration for the demo environment. It acts as a reverse proxy, handling incoming HTTP/HTTPS requests and forwarding them to the appropriate backend or frontend services.

Key aspects:
*   **SSL Termination**: Configured to handle SSL certificates, likely managed by Certbot.
*   **Proxying**: Directs API requests (e.g., `/api/`) to the FastAPI backend and serves static frontend assets.
*   **Rate Limiting**: Implements rate limiting to protect against abuse.
*   **Security Headers**: Adds various security headers to enhance protection.

Sources:
* [web/nginx.demo.conf]()
* [services/security/headers.py]()
* [test/test_security_configuration.py]()

## Certbot

Certbot is used for automating the process of obtaining and renewing SSL/TLS certificates from Let's Encrypt. While not explicitly detailed in a dedicated file, its integration is implied by the Nginx configuration for SSL termination in the demo environment.

Sources:
* [web/nginx.demo.conf]() (implied)

---

# Page: Design Docs & Superpowers Workflow

# Design Docs & Superpowers Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- controllers/_creation.py
- design-qa.md
- docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md
- docs/superpowers/plans/2026-09-04-creation-agent-phased-plan.md
- docs/superpowers/plans/2026-09-10-creation-agent-crud.md
- docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md
- docs/superpowers/specs/2026-09-04-creation-agent-design.md
- docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md
- docs/superpowers/verification/2026-09-22-creation-agent-context.md
- web/src/components/AssetVariantStrip.spec.ts
- web/src/components/AssetVariantStrip.vue

</details>



This page outlines the conventions and processes used for feature development within the NovelVids codebase, specifically focusing on design documentation, specification writing, and verification. It details the structure and purpose of `docs/superpowers` for planning, specifying, and verifying new features, and introduces `design-qa.md` as a template for quality assurance. The goal is to ensure a structured approach to feature implementation, from initial design to final verification, with a strong emphasis on clear communication and testability.

## Design Documentation (`docs/superpowers/specs`)

The `docs/superpowers/specs` directory contains detailed design documents for significant features. These documents serve as the primary source of truth for a feature's intended behavior, architecture, and scope. They are typically written in Markdown and follow a structured format to ensure all critical aspects are covered.

For example, the `2026-07-25-wireless-canvas-parity-design.md` document details the design for achieving parity between the local wireless canvas and a reference implementation.

### Structure of a Design Document

A typical design document includes the following sections:

1.  **Background & Goals**: Explains the problem being solved, the current state, and the ultimate objectives of the feature. It often highlights existing issues or discrepancies that the new feature aims to address.
    *   Example: The "Wireless Canvas Parity" design document identifies issues like incorrect `useVueFlow()` usage, selection synchronization problems, and suboptimal auto-layout behavior [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:11-20]().
2.  **Design Principles**: Lays out the core philosophies guiding the implementation. These principles ensure consistency and maintainability across the codebase.
    *   Example: Principles like "single source of truth," "infrastructure first," and "real capabilities, real feedback" are defined for the canvas parity project [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:24-30]().
3.  **Scope**: Clearly defines what is included and, equally important, what is explicitly excluded from the current development effort. This helps manage expectations and prevent scope creep.
    *   Example: The canvas parity document explicitly lists included features like canvas instance management, selection synchronization, and new node types, while excluding redoing other pages or bypassing billing [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:33-52]().
4.  **Confirmed Reference Behavior**: For features aiming for parity with an existing system, this section details the expected behavior of the reference system and how the local implementation will align.
    *   Example: A table compares reference behavior, local status, and alignment results for various UI elements like selection, zoom, and node creation [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:54-70]().
5.  **Overall Architecture**: Describes the high-level technical approach, including key components, data flow, and interactions.
    *   Example: The canvas parity design specifies using a named Vue Flow instance, a selection state adapter, and a bounded multi-column auto-layout [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:73-164]().
6.  **Interface & Interaction Design**: Details the user interface elements, their appearance, and how users will interact with them.
    *   Example: This section covers the top area, toolbar button states, and the "add new" menu for the canvas [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:198-246]().

### Example: Wireless Canvas Parity Design

The "Wireless Canvas Parity" design document [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md]() provides a comprehensive plan for aligning the `CreativeCanvas.vue` component with a reference implementation.

#### Key Architectural Decisions

*   **Named Vue Flow Instance**: To address issues with `useVueFlow()` creating uninitialized instances, a constant `WORKBENCH_FLOW_ID` (`'novel-workbench'`) is defined and consistently used for both the `<VueFlow>` component and `useVueFlow()` calls [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:74-80](). This ensures that all Vue Flow methods operate on the correct canvas instance.
*   **Selection State Adapter**: A centralized adapter is introduced to synchronize selection states between Vue Flow and Pinia. This adapter standardizes node and edge keys, ensuring that UI elements like toolbars and run buttons accurately reflect the selected state [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:94-117]().

    ```mermaid
    graph TD
        A[User Interaction: Click/Drag] --> B("Vue Flow Selection Change Event")
        B --> C{Standardize Node/Edge Keys}
        C --> D("Pinia Store: selectedNodeKeys / selectedEdgeKeys")
        D --> E[UI Components: Toolbar, Node Panel, Run Button]
        E -- Derived State --> F{Enable/Disable UI Elements}
        F -- Update --> D
        D -- Update --> B
    ```
    Diagram: Selection State Synchronization
    Sources: [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:94-117]()

*   **Viewport and New Node Placement**: Viewport state is persisted per `chapterId` and new node positions are calculated using `screenToFlowCoordinate()` from the actual Vue Flow instance, avoiding manual coordinate calculations [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:119-130]().
*   **Bounded Multi-Column Auto-Layout**: The `workbenchAutoLayout.ts` module is enhanced to support bounded multi-column layouts, preventing excessively tall single columns for many nodes and ensuring readability [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:132-143]().
*   **History and Clipboard**: Comprehensive history snapshots cover node properties, configurations, connections, and viewport. Backend operations are handled separately, with local canvas state reverting on API failures [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:145-164]().
*   **Node Data Model**: The `WorkbenchNodeKind` enum is extended to include new node types like `image_media`, `video_media`, `audio_media`, `watermark`, and `video_composer`. Manual node data uses discriminable configuration types for better structure [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:166-196]().

    ```mermaid
    graph TD
        subgraph "Frontend Node Kinds (web/src/features/workbench/types/workbenchTypes.ts)"
            WK_CHAPTER["'chapter'"]
            WK_ASSET["'asset'"]
            WK_AUDIO_REF["'audio_reference'"]
            WK_DIGITAL_HUMAN["'digital_human'"]
            WK_SHOT["'shot'"]
            WK_VIDEO_RESULT["'video_result'"]
            WK_IMAGE_MEDIA["'image_media'"]
            WK_VIDEO_MEDIA["'video_media'"]
            WK_AUDIO_MEDIA["'audio_media'"]
            WK_WATERMARK["'watermark'"]
            WK_VIDEO_COMPOSER["'video_composer'"]
            WK_SECTION["'section'"]
            WK_NOTE["'note'"]
            WK_UNSUPPORTED["'unsupported'"]
        end

        subgraph "Node Configuration"
            NC_MEDIA[Media: "resource_id, url, name, mime, dimensions, upload_status, annotation_data"]
            NC_WATERMARK[Watermark: "resource_source, preset_positions, x/y, scale, target_video_connection"]
            NC_COMPOSER[Composer: "ordered_video_items, output_ratio, resolution, execution_status, result_reference"]
            NC_ASSET_UI[Asset UI: "asset_type, nickname, generation_count, dimensions, format, candidate_versions, main_version"]
            NC_SHOT_UI[Shot UI: "duration, ratio, resolution, last_frame, asset_injection_strategy, used_version, current_video_version"]
        end

        WK_IMAGE_MEDIA --> NC_MEDIA
        WK_VIDEO_MEDIA --> NC_MEDIA
        WK_AUDIO_MEDIA --> NC_MEDIA
        WK_WATERMARK --> NC_WATERMARK
        WK_VIDEO_COMPOSER --> NC_COMPOSER
        WK_ASSET --> NC_ASSET_UI
        WK_SHOT --> NC_SHOT_UI
    ```
    Diagram: Workbench Node Kinds and Configuration
    Sources: [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:166-196]()

Sources:
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:11-20]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:24-30]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:33-52]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:54-70]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:73-164]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:74-80]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:94-117]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:119-130]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:132-143]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:145-164]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:166-196]()
- [docs/superpowers/specs/2026-07-25-wireless-canvas-parity-design.md:198-246]()

## Implementation Plans (`docs/superpowers/plans`)

The `docs/superpowers/plans` directory contains detailed implementation plans that break down design documents into actionable tasks. These plans often use a checklist format (`- [ ]`) for tracking progress and specify global constraints, file structure changes, and individual steps for each task.

### Example: Wireless Canvas Parity Implementation Plan

The `2026-07-25-wireless-canvas-parity.md` document provides a detailed plan for implementing the wireless canvas parity design [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md]().

#### Key Sections of an Implementation Plan

*   **Goal**: A concise statement of the plan's objective.
*   **Architecture**: A summary of the technical approach.
*   **Tech Stack**: Lists the technologies involved.
*   **Global Constraints**: Rules and requirements that apply across all tasks, such as specific IDs, UI dimensions, supported ratios, and testing protocols [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:11-22]().
*   **File Structure**: Details new and modified files, providing a clear overview of code changes.
    *   **New Frontend Files**: Lists new Vue components, TypeScript modules, and test files [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:28-46]().
    *   **Modified Frontend Files**: Lists existing files that will be updated [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:48-63]().
    *   **New Backend Files**: Lists new schema definitions, API routes, and tests [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:65-68]().
    *   **Modified Backend Files**: Lists existing backend files that will be updated [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:70-74]().
*   **Tasks**: Each task is broken down into steps, specifying affected files, interfaces, and commands to execute.
    *   Example: Task 1, "Install the Frontend Test Harness and Flow Runtime Contract," details adding test dependencies, configuring Vitest, and creating runtime helpers [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:78-129]().

### Example: Creation Agent Phased Development Plan

The `2026-09-04-creation-agent-phased-plan.md` document outlines a phased development plan for the Creation Agent, detailing milestones (P0-P5) and common delivery requirements for each phase [docs/superpowers/plans/2026-09-04-creation-agent-phased-plan.md](). This plan emphasizes a structured approach, moving from compatibility verification to prompt tools, real agent implementation, multi-chapter consistency, UI integration, and finally, regression and cost validation.

#### Phased Development Workflow

```mermaid
graph TD
    P0[P0: Contract & Compatibility Verification] --> P1[P1: Prompt Tools & Data Foundation]
    P1 --> P2[P2: Real Agent Single-Target Loop]
    P2 --> P3[P3: Multi-Chapter & Batch Consistency]
    P3 --> P4[P4: Workbench UI Integration]
    P4 --> P5[P5: Regression, Quality & Cost Validation]

    P0 -- "Reuse Audit, Interface Contracts, Dependency Combo" --> P1
    P1 -- "Two Testable Modification Services, History Compatibility" --> P2
    P2 -- "Autonomous Tool Calls, Streaming Results, Usage Collection" --> P3
    P3 -- "Scoped Creative Memory, Cross-Chapter Recovery, Conflict Handling" --> P4
    P4 -- "Consistent UI, Diff & Undo Available" --> P5
    P5 -- "Fault Cases, Model Evaluation, Deployment/Rollback" --> Done
```
Diagram: Creation Agent Phased Development Workflow
Sources: [docs/superpowers/plans/2026-09-04-creation-agent-phased-plan.md:10-19]()

Sources:
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md]()
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:11-22]()
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:28-46]()
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:48-63]()
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:65-68]()
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:70-74]()
- [docs/superpowers/plans/2026-07-25-wireless-canvas-parity.md:78-129]()
- [docs/superpowers/plans/2026-09-04-creation-agent-phased-plan.md]()
- [docs/superpowers/plans/2026-09-04-creation-agent-phased-plan.md:10-19]()

## Verification (`docs/superpowers/verification`)

The `docs/superpowers/verification` directory contains detailed verification records for implemented features. These documents confirm that the feature meets its design specifications and passes various tests, including automated tests and manual browser checks.

### Example: Wireless Canvas Parity Verification

The `2026-07-25-wireless-canvas-parity.md` document provides a verification record for the wireless canvas parity implementation [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md]().

#### Key Sections of a Verification Document

*   **Final Result**: A summary statement of the verification outcome.
*   **Automated Verification**: Lists automated tests run (e.g., frontend unit/component tests, type checks, backend tests) and their results [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md:15-26]().
*   **Grouped Comparison**: A detailed table comparing the reference behavior with the local implementation for various functional groups [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md:28-43]().
*   **Browser & Visual Evidence**: Describes manual browser checks and visual comparisons, often including screenshots.
*   **Known Boundaries**: Documents any limitations or unaddressed aspects of the implementation.
*   **Implementation Commits**: Lists key Git commits related to the feature's implementation [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md:60-62]().

### Example: Creation Agent Context & Memory Acceptance

The `2026-09-22-creation-agent-context.md` document details the verification for the Creation Agent's context and memory management [docs/superpowers/verification/2026-09-22-creation-agent-context.md](). It covers implementation details like Pydantic AI usage, token budget management, and historical compression, followed by verification steps including extensive testing and real model observations.

#### Key Implementation Details

*   **Pydantic AI 1.66.0**: Used for agent implementation, with separate storage for recent history and long-term project constraints [docs/superpowers/verification/2026-09-22-creation-agent-context.md:4-5]().
*   **Work Budget**: A default work budget of 12,000 estimated input tokens is enforced, with mechanisms for compression and explicit failure if essential context cannot fit [docs/superpowers/verification/2026-09-22-creation-agent-context.md:6-7]().
*   **History Management**: Old rounds are compressed to retain recent intent, task excerpts, constraints, operation receipts, and original references. Summarization is triggered only for bounded historical blocks [docs/superpowers/verification/2026-09-22-creation-agent-context.md:8-9]().
*   **Context Loading**: Chapter text and full object directories are not read by default. Details can be selected by fields, and prompts/chapters/original messages are paginated [docs/superpowers/verification/2026-09-22-creation-agent-context.md:10-11]().
*   **Persistent Constraints**: Explicit requirements for auto-saving long-term constraints with sources and scopes are implemented [docs/superpowers/verification/2026-09-22-creation-agent-context.md:11-12]().
*   **Checkpoint Table**: A new checkpoint table is created using existing secure table creation mechanisms, ensuring data retention across restarts [docs/superpowers/verification/2026-09-22-creation-agent-context.md:12-13]().

#### Verification Process

The verification process includes:

*   **Extensive Testing**: Non-real model tests (965 items), authenticated creation agent isolation tests (7 items), and backend regressions covering history recovery, 100-round requests, concurrency, and billing [docs/superpowers/verification/2026-09-22-creation-agent-context.md:18-19]().
*   **Frontend Tests**: 56 frontend tests, type checks, and production builds passed [docs/superpowers/verification/2026-09-22-creation-agent-context.md:20-21]().
*   **Real Model Observations**: Data from actual model calls, including input/output tokens and estimated costs, are recorded to validate budget and billing mechanisms [docs/superpowers/verification/2026-09-22-creation-agent-context.md:26-31]().

Sources:
- [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md]()
- [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md:15-26]()
- [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md:28-43]()
- [docs/superpowers/verification/2026-07-25-wireless-canvas-parity.md:60-62]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:4-5]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:6-7]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:8-9]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:10-11]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:11-12]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:12-13]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:18-19]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:20-21]()
- [docs/superpowers/verification/2026-09-22-creation-agent-context.md:26-31]()

## Design QA (`design-qa.md`)

The `design-qa.md` file serves as a template for conducting quality assurance on specific UI components or interactions. It focuses on verifying fidelity to design, interaction behavior, and regression checks.

### Structure of a Design QA Document

A typical design QA document includes:

*   **Source Implementation**: Path to the relevant code file.
*   **Source Visual Truth**: Reference image or design mock-up.
*   **Implementation Screenshot**: Screenshot of the implemented feature.
*   **Route**: URL to access the feature.
*   **Viewport and Density**: Screen dimensions and device pixel ratio.
*   **State**: Description of the UI state during QA.
*   **UX Evidence**: Observations about the user experience and design fidelity.
*   **Interaction and Regression Checks**: Details of manual interaction tests and automated test coverage.
*   **Findings**: Any issues or discrepancies found.
*   **Final Result**: Overall pass/fail status.

### Example: Episode Applicability Picker QA

This section details the QA for the `EpisodeApplicabilityPicker` component, which replaces a free-form text input for episode selection with a more structured picker [design-qa.md:1-30]().

#### Key Findings

*   The picker combines shortcuts, direct episode jumps, range addition, and segment/individual toggles.
*   It efficiently renders large projects (e.g., 511 episodes) by mounting only the active segment.
*   Shift-click range selection and dismissal are supported.
*   Selections are compressed into readable ranges (e.g., "第 1 集、第 511 集 · 2 集") when closed.
*   All frontend tests, type checks, and production builds passed.

### Example: Asset Image Annotation Editor QA

This section covers the QA for the `ReferenceImageAnnotationDialog.vue` component, which provides an image annotation editor [design-qa.md:33-59]().

#### Key Findings

*   The editor reproduces a comprehensive toolset (move, rectangle, ellipse, grid, arrow, freehand, brush, color, zoom, undo, clear).
*   Saving uploads an annotated PNG, atomically updates the asset image, and creates a generation history record.
*   Backend asset API tests, frontend annotation geometry tests, and focused integration tests all passed.

### Example: Video Version Hover Boundary QA

This section focuses on a specific UI detail: the hover behavior of video version thumbnails [design-qa.md:63-87]().

#### Key Findings

*   A P2 issue where `translateY(-1px)` caused the hovered thumbnail to visually cover the top border was resolved.
*   Hover now preserves the thumbnail's top coordinate, ensuring it remains within the control boundaries.
*   Hover feedback is limited to border color and a compact shadow.

### Example: Video Version Thumbnail Rail QA

This section details the QA for the `Video Version Thumbnail Rail`, which replaces a previous "generation record" header with a compact, centered thumbnail rail below the player [design-qa.md:90-123]().

#### Key Findings

*   The rail is visually subordinate to the player and does not increase panel height.
*   Current, failed, and successful non-current versions are clearly distinguished with appropriate badges and styling.
*   Clicking a successful version switches the active video, while clicking a failed version opens a detailed error dialog.

The `AssetVariantStrip.vue` component [web/src/components/AssetVariantStrip.vue]() is an example of a component that manages different versions (variants) of an asset, similar to how video versions are handled. It displays a strip of asset variants, allowing users to select a base image or a derived variant. The component uses `AssetVariant` and `AssetVariantDraft` types [web/src/components/AssetVariantStrip.vue:10]() and interacts with the API via `api.assetVariants` [web/src/components/AssetVariantStrip.vue:78](). The `AssetVariantStrip.spec.ts` file [web/src/components/AssetVariantStrip.spec.ts]() contains tests for this component, verifying its rendering, interaction, and event emission behavior.

Sources:
- [design-qa.md:1-30]()
- [design-qa.md:33-59]()
- [design-qa.md:63-87]()
- [design-qa.md:90-123]()
- [web/src/components/AssetVariantStrip.vue]()
- [web/src/components/AssetVariantStrip.vue:10]()
- [web/src/components/AssetVariantStrip.vue:78]()
- [web/src/components/AssetVariantStrip.spec.ts]()

## Transactional Writes (`creation_write`)

The `controllers/_creation.py` module defines the `creation_write` asynchronous context manager [controllers/_creation.py:10-16](). This utility is crucial for ensuring transactional integrity when performing operations that modify workbench objects, such as novels, chapters, or scenes.

```python
@asynccontextmanager
async def creation_write(novel_id: int):
    try:
        async with project_write(novel_id) as connection:
            yield connection
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from None
```
The `creation_write` context manager wraps the `project_write` function from `services.creation_objects`, providing a consistent way to handle database transactions for a given `novel_id`. If a `ValueError` occurs during the transaction, it is caught and re-raised as an `HTTPException` with a 409 status code, indicating a conflict. This ensures that partial updates are prevented and data consistency is maintained.

Sources:
- [controllers/_creation.py:10-16]()

## Creation Agent CRUD Plan

The `2026-09-10-creation-agent-crud.md` document outlines an expanded scope for the Creation Agent, moving beyond just prompt editing to full CRUD operations for settings and scenes [docs/superpowers/plans/2026-09-10-creation-agent-crud.md](). This plan emphasizes the agent's ability to understand natural language requests and perform operations like creating, modifying, or deleting objects without requiring manual ID input or complex selection.

### Key Principles

*   **Natural Language Interaction**: The agent should be able to locate objects and perform operations based on natural language commands (e.g., "add an empty shot after the second shot") [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:9-11]().
*   **Scope and Permissions**: Operations are constrained by default scopes (e.g., current chapter for new scenes) and explicit user intent. The agent cannot bypass existing access controls or modify project/team settings [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:15-30]().
*   **Reuse Existing Architecture**: The plan explicitly states continued use of Pydantic AI, AG-UI, FastAPI, Tortoise ORM, Pinia, and Element Plus X, avoiding new dependencies or task systems [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:32-34]().
*   **Tool Organization**: Tools are organized by domain (e.g., `manage_setting`, `manage_scene`) and use Pydantic discriminable unions for create/update/delete operations [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:48-50]().
*   **Context and Prompts**: The agent dynamically loads necessary context and constraints, avoiding loading entire projects into memory. Prompts for internal shots within a scene are numbered from 1, and references are fully expanded for self-containment [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:58-66]().
*   **Recoverable Deletion**: A critical aspect is the design for recoverable deletion, which requires human review. Objects are hidden from the normal workspace but retained in history with recovery options, preventing silent cascading deletions or loss of media [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:69-89]().

Sources:
- [docs/superpowers/plans/2026-09-10-creation-agent-crud.md]()
- [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:9-11]()
- [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:15-30]()
- [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:32-34]()
- [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:48-50]()
- [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:58-66]()
- [docs/superpowers/plans/2026-09-10-creation-agent-crud.md:69-89]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- api/scene.py
- api/workbench.py
- docs/images/screenshots/creation-agent-settings.png
- docs/images/screenshots/creation-agent.png
- main.py
- models/config.py
- models/novel.py
- models/scene.py
- prompts/storyboard.py
- schemas/config.py
- schemas/scene.py
- schemas/workbench.py
- services/llm/json_output.py
- services/media_types.py
- services/schema_compat.py
- services/storyboard/generator.py
- services/storyboard/handler.py
- test/test_api/test_config_api.py
- test/test_api/test_workbench_api.py
- test/test_main_schema_startup.py
- test/test_services/test_media_types.py
- test/test_services/test_schema_compat.py
- test/test_services/test_storyboard_prompts.py
- utils/enums.py
- web/src/api.test.ts
- web/src/api.ts
- web/src/pages/ConfigPage.spec.ts
- web/src/pages/ConfigPage.vue
- web/src/types.ts

</details>



This page provides definitions for key domain terms and code symbols used throughout the NovelVids codebase. It aims to clarify the purpose and implementation of various components, from high-level concepts like "Novel" to specific technical details like `schema_compat` migrations.

## Novel

A `Novel` represents the overarching project in NovelVids, typically originating from a text manuscript or an existing video series. It encapsulates all related content, settings, and generated media for a short drama production. Each `Novel` has a unique ID, name, and various metadata such as author, description, cover images, and project-level configurations like aspect ratio, resolution, and visual style [web/src/types.ts:52-52]().

In the database, the `Novel` model stores these project-level details [models/novel.py](). It also includes fields related to the workflow kind (`script` or `remake`), storyboard strategy, and associated AI model configurations.

Sources:
* [web/src/types.ts:52-52]()
* [models/novel.py]()

## Chapter

A `Chapter` is a subdivision of a `Novel`, representing a logical segment of the story. For text-based novels, chapters are typically derived from the original manuscript. For video remakes, a chapter might correspond to an episode. Each `Chapter` has a `novel_id` linking it to its parent `Novel`, a sequential `number`, a `name`, and its `content` (the text of the chapter). It also tracks its `status` (e.g., `PENDING`, `PROCESSING`, `COMPLETED`) and `workflow_status` [web/src/types.ts:53-53]().

Sources:
* [web/src/types.ts:53-53]()

## Scene/Shot

A `Scene` (also referred to as a `Shot` in the context of video generation) is the fundamental unit of video content. It represents a single, continuous segment of video with a specific visual description, duration, camera work, and sound design. `Scene` objects are generated from chapter content by the storyboard generation process. Each `Scene` is linked to a `Chapter` via `chapter_id` and has a `sequence` number within that chapter [web/src/types.ts:61-61]().

The core of a `Scene`'s definition is its `prompt` field, which stores the structured `SoraScenePromptConfig` JSON, detailing all parameters required for video generation. It also includes `asset_ids` to link to relevant `Asset`s [web/src/types.ts:61-61]().

Sources:
* [web/src/types.ts:61-61]()

## Asset

An `Asset` represents a key entity within a `Novel`, such as a `PERSON`, `SCENE` (location), or `ITEM` [web/src/types.ts:1-1]() [web/src/types.ts:56-56](). Assets are extracted from the novel text or identified during video analysis. Each `Asset` has a `canonical_name`, optional `aliases`, a `description`, and can have associated images (`main_image`, `angle_image_1`, `angle_image_2`) [web/src/types.ts:56-56](). Assets are crucial for maintaining visual and narrative consistency across scenes and chapters. They can be global or scoped to specific chapters.

Sources:
* [web/src/types.ts:1-1]()
* [web/src/types.ts:56-56]()

## AssetVariant

An `AssetVariant` represents a specific variation or derivative form of an `Asset`. For example, a character `Asset` might have variants like "young," "old," or "in disguise." Each `AssetVariant` has a `name`, `description`, and a list of `images` associated with that specific variant [web/src/types.ts:54-54](). Variants allow for dynamic changes to assets within the narrative without creating entirely new assets.

Sources:
* [web/src/types.ts:54-54]()

## DigitalHuman

The term `DigitalHuman` is mentioned in the context of AI model configuration, specifically for video generation models [schemas/config.py:30-32](). While not explicitly defined as a separate model in the provided `web/src/types.ts` or `schemas/scene.py`, it implies the capability of certain video generation models to produce or integrate digital human characters.

Sources:
* [schemas/config.py:30-32]()

## AudioReference

An `AudioReference` represents an audio clip used within the platform, primarily for character voices or narration. These can be system-provided or user-uploaded `mp3`/`wav` files. `AudioReference` objects store the `source` (e.g., 'system' or 'upload'), `duration`, and can be associated with assets or used for narration [test/test_services/test_schema_compat.py:129-133](). The `narrator_audio_reference_id` in the `Novel` model links to the audio reference used for narration [services/schema_compat.py:134-134]().

Sources:
* [test/test_services/test_schema_compat.py:129-133]()
* [services/schema_compat.py:134-134]()

## Storyboard

A `Storyboard` is a collection of `Scene`s that outline the visual and auditory plan for a chapter's video production. It's the output of the storyboard generation process, which takes chapter text and extracted entities as input and produces detailed `SoraScenePromptConfig` objects for each shot. The `Storyboard` is a conceptual grouping of `Scene`s, often represented as a list of `SoraScenePromptConfig` objects in the code [schemas/scene.py:64-64]().

Sources:
* [schemas/scene.py:64-64]()

## SoraScenePromptConfig

`SoraScenePromptConfig` is a Pydantic model that defines the structured content of a professional video storyboard prompt [schemas/scene.py:64-64](). It includes highly detailed fields for generating a video shot, such as `sequence`, `description`, `duration`, `shot_size_and_camera`, `visual_style`, `actions` (with timestamps), `camera_movement`, `sound_design`, `narration`, `dialogue`, and `transition` [schemas/scene.py:80-187](). This schema ensures that the AI video generation models receive precise and comprehensive instructions.

Sources:
* [schemas/scene.py:64-64]()
* [schemas/scene.py:80-187]()

## AiTask/AiTaskTypeEnum

An `AiTask` represents an asynchronous operation performed by an AI model within the platform. This could include tasks like entity extraction, asset generation, storyboard generation, or video generation. Each `AiTask` has a unique `id`, a `task_type` (defined by `AiTaskTypeEnum`), a `status`, and stores `request_params` and `response_data` [web/src/types.ts:103-115]().

`AiTaskTypeEnum` is an enumeration that categorizes the different types of AI tasks. Examples include `CONTENT_UNDERSTANDING_AND_EXTRACTION` (1), `ASSET_REFERENCE_IMAGE_GENERATION` (2), `STORYBOARD_GENERATION` (3), `VIDEO_GENERATION` (4), `PROJECT_ANALYSIS` (5), `REMAKE` (6), and `CREATION_AGENT` (7) [utils/enums.py]().

Sources:
* [web/src/types.ts:103-115]()
* [utils/enums.py]()

## TaskStatusEnum

`TaskStatusEnum` is an enumeration that defines the possible states of an `AiTask` or other workflow-related items like `Chapter`s. The states include `PENDING` (1), `PROCESSING` (2), `COMPLETED` (3), `FAILED` (4), `CANCELLED` (5), and `QUEUED` (6) [web/src/types.ts:2-2](). This enum is used to track the progress and outcome of asynchronous operations.

Sources:
* [web/src/types.ts:2-2]()

## ai_task_executor

The `ai_task_executor` is a core service responsible for scheduling, managing, and executing `AiTask`s. It maintains a registry of handlers for different `AiTaskTypeEnum`s, manages concurrency using semaphores, handles timeouts, and cleans up stale tasks on application startup [main.py:25-25](). The executor provides a robust mechanism for running AI-driven workflows asynchronously.

Sources:
* [main.py:25-25]()

## creation_write

`creation_write` is an asynchronous context manager used to ensure transactional integrity and proper locking during write operations related to creative content (e.g., `Novel`, `Chapter`, `Scene`, `Asset`). It's typically used to prevent race conditions and ensure data consistency when multiple parts of the system might be modifying the same creative project. For example, `StoryboardTaskHandler` uses `project_write` (which is an alias for `creation_write` for novel-scoped operations) to save generated scenes [services/storyboard/handler.py:131-132]().

Sources:
* [services/storyboard/handler.py:131-132]()

## CreationObjects

`CreationObjects` is a utility class that provides an interface for interacting with and managing various creative entities within a `Novel` (e.g., `Asset`, `Scene`, `Chapter`). It's instantiated with a `novel_id` and allows for CRUD operations on these objects, often used in conjunction with the `Creation Agent` to track changes and apply modifications.

Sources:
* [services/storyboard/handler.py:137-137]()

## Creation Agent

The `Creation Agent` is an AI-powered assistant that allows users to interact with the platform using natural language to manage creative assets and storyboards. It uses LLMs with tool-calling capabilities to interpret user requests and perform actions like creating, modifying, or deleting characters, scenes, or prompts [README.md:46-49](). The agent operates within a defined context budget, maintains memory of conversations, and tracks changes, providing a conversational interface for content creation [README.md:151-159]().

**Creation Agent Workflow**
```mermaid
graph TD
    User[User Input (Natural Language)] --> AgentUI[Creation Agent UI]
    AgentUI --> AgentService[Creation Agent Service]
    AgentService -- "Tool Calls" --> CreationObjects[CreationObjects (CRUD on Assets, Scenes)]
    CreationObjects -- "Data Persistence" --> Database[Database]
    AgentService -- "LLM Interaction" --> LLM[LLM (e.g., DeepSeek)]
    LLM -- "Structured Output" --> AgentService
    AgentService -- "Operation Records" --> AgentUI
    AgentUI -- "Display Changes" --> User
```
Sources:
* [README.md:46-49]()
* [README.md:151-159]()

## Workbench/CreativeCanvas node kinds

The `Workbench` (also known as `CreativeCanvas`) is a graph-based workflow editor in the frontend, built with Vue Flow. It allows users to visually arrange and connect different "nodes" to define a creative pipeline. These nodes represent various elements or operations in the video production process.

Examples of `Workbench` node kinds include:
*   `AssetNode`: Represents an `Asset` (character, scene, item).
*   `ShotNode`: Represents a `Scene`/`Shot` for video generation.
*   `VideoResultNode`: Displays the result of a video generation task.
*   `VideoComposerNode`: For composing multiple video segments.
*   `Media nodes`: Generic nodes for images, videos, or audio.
*   `NoteNode`: For adding textual notes.
*   `SectionNode`: For organizing parts of the workflow.
*   `WatermarkNode`: For applying watermarks.

Each node kind has specific configurations and capabilities, which are managed by the `workbenchStore` and rendered within the `CreativeCanvas` [web/src/types.ts:10-22]().

Sources:
* [web/src/types.ts:10-22]()

## Remake

`Remake` refers to the process of transforming an existing video into a short drama project within NovelVids. This involves uploading a source video, performing scene detection and video understanding, generating professional storyboard prompts, and then materializing new episodes based on the analysis [README.md:43-44](). The `Remake` pipeline is asynchronous and provides progress updates via SSE [README.md:91-93]().

Sources:
* [README.md:43-44]()
* [README.md:91-93]()

## remake_source

A `remake_source` represents an uploaded or historically available video that serves as the input for a `Remake` project. It stores metadata about the source video, such as `episode_number`, `media_url`, `original_filename`, `duration_seconds`, `width`, `height`, and its `media_status` (e.g., `ready`, `processing`, `completed`, `failed`) [web/src/types.ts:80-93](). This object is crucial for tracking the source material and its processing status within the remake workflow.

Sources:
* [web/src/types.ts:80-93]()

## mention syntax

The `mention syntax` refers to the special `@` notation used within prompts and descriptions to explicitly reference `Asset`s. There are two primary forms:
*   `@{Asset Name}`: The preferred and normalized syntax, where `Asset Name` is the canonical name of an asset. This form is used to ensure unambiguous referencing, especially after asset merging or alias resolution [prompts/storyboard.py:109-110]().
*   `@Asset Name`: A legacy or shorthand syntax, where `Asset Name` is the canonical name or an alias. The system automatically normalizes this to the braced form `@{Asset Name}` during prompt processing to avoid ambiguity [prompts/storyboard.py:189-195]().

This syntax helps AI models correctly identify and incorporate specific assets into generated content.

Sources:
* [prompts/storyboard.py:109-110]()
* [prompts/storyboard.py:189-195]()

## OSSProvider

`OSSProvider` is an abstraction layer for Object Storage Service (OSS) providers, handling media storage and file uploads. It allows the system to support different storage backends (e.g., Aliyun OSS, local file system) interchangeably. The `OSSProvider` manages upload keys, signed policies, and the resolution/normalization of media URLs [services/oss.py](). This abstraction is critical for flexible and scalable media management.

Sources:
* [services/oss.py]()

## AiModelConfig

`AiModelConfig` is a configuration object that defines the parameters and capabilities of an AI model integrated into the platform. It includes details such as the `task_type` (or `task_types` for multi-purpose models), `name`, `base_url`, `api_key`, `model` identifier, `api_protocol` (e.g., `openai_compatible`, `volcengine_ark`), `concurrency` limits, and whether it `supports_json_output` or `supports_tool_calls` [schemas/config.py:12-40](). `AiModelConfig` also specifies `pricing` information and its `scope` (e.g., `official` or `team`) [schemas/config.py:54-65](). These configurations are managed via the `ConfigPage` in the frontend [web/src/pages/ConfigPage.vue:90-90]().

Sources:
* [schemas/config.py:12-40]()
* [schemas/config.py:54-65]()
* [web/src/pages/ConfigPage.vue:90-90]()

## capabilities

`capabilities` refers to the specific functionalities and limitations of an AI model, as defined within its `AiModelConfig`. These capabilities are crucial for the platform to dynamically adapt its behavior and UI based on the selected model. For image generation models, `capabilities` might include supported `clarities`, `aspect_ratios`, `output_formats`, and `generation_counts` [web/src/types.ts:118-119](). For video generation models, it's much more extensive, covering `resolutions`, `aspect_ratios`, `generation_modes`, `duration_min/max`, support for audio, and limits on reference media [schemas/config.py:137-168](). The frontend uses these capabilities to validate user inputs and enable/disable features [web/src/pages/ConfigPage.vue:125-135]().

Sources:
* [web/src/types.ts:118-119]()
* [schemas/config.py:137-168]()
* [web/src/pages/ConfigPage.vue:125-135]()

## billing record

A `billing record` (represented by the `BillingRecord` interface in the frontend) is an entry that tracks the usage and cost associated with an AI model invocation. Each record includes details like the model used, the amount of tokens/images/seconds consumed, the pricing snapshot at the time of use, any discounts applied, and the final cost. These records are aggregated to provide usage metering and cost tracking for users and teams [web/src/api.ts:3-3]().

Sources:
* [web/src/api.ts:3-3]()

## team scoping

`team scoping` refers to the mechanism by which data and resources within the NovelVids platform are isolated and managed per team. When `AUTH_ENABLED` is true, most data models (e.g., `Novel`, `Asset`, `AiModelConfig`) include a `team_id` field, ensuring that users only access resources belonging to their active team. The frontend sends an `X-Team-Id` header with API requests to enforce this scoping [web/src/api.ts:55-56](). This enables multi-tenancy and role-based access control (RBAC) within the application.

Sources:
* [web/src/api.ts:55-56]()

## schema_compat

`schema_compat` is a module (`services/schema_compat.py`) responsible for lightweight database schema migrations and compatibility updates, particularly for existing installations that might not use a full-fledged migration framework. It contains functions like `ensure_creation_agent_schema`, `ensure_ai_model_config_schema`, `ensure_novel_analysis_schema`, `ensure_remake_schema`, `ensure_usage_record_schema`, and `ensure_voice_reference_schema` [main.py:40-48](). These functions add missing columns or tables incrementally and idempotently, ensuring that older database schemas can be updated to match newer code requirements without data loss or breaking changes. This is crucial for maintaining bootability across different deployment environments and versions [main.py:76-77]().

**Schema Compatibility Process**
```mermaid
graph TD
    A[Application Startup] --> B{Check DB Schema Version}
    B -- "Old Schema Detected" --> C[Run schema_compat functions]
    C --> C1[ensure_remake_schema]
    C --> C2[ensure_voice_reference_schema]
    C --> C3[ensure_creation_agent_schema]
    C --> C4[ensure_ai_model_config_schema]
    C --> C5[ensure_novel_analysis_schema]
    C --> C6[ensure_usage_record_schema]
    C --> C7[ensure_shared_team_columns]
    C -- "Updates Applied" --> D[Tortoise.generate_schemas (safe=True)]
    D --> E[Database Ready]
    B -- "Current Schema" --> E
```
Sources:
* [main.py:40-48]()
* [main.py:76-77]()
* [services/schema_compat.py]()
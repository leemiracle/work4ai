<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · page 1 Overview · fetched 2026-11-12 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo 869413421/ai-moive-studio · page 1 AICON Platform Overview · fetched 2026-11-12 -->

# AICON Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.production.example
- README.md
- backend/Dockerfile
- backend/src/core/config.py
- docker-compose.prod.yml
- docker-compose.yml
- docs/build-and-publish.md
- frontend/.gitignore
- frontend/Dockerfile
- frontend/package.json
- frontend/src/App.vue
- frontend/src/assets/styles/main.css
- frontend/src/components/project/ProjectCard.vue
- frontend/src/components/project/ProjectCreator.vue
- frontend/src/components/project/ProjectDetail.vue
- frontend/src/components/project/ProjectGridView.vue
- frontend/src/components/project/ProjectList.vue
- frontend/src/components/project/ProjectTableView.vue
- frontend/src/router/index.js
- frontend/src/services/projects.js
- frontend/src/stores/projects.js
- frontend/src/views/Dashboard.vue
- frontend/src/views/Projects.vue
- frontend/src/views/Settings.vue
- frontend/vite.config.js
- specs/001-aicg-platform/checklists/requirements.md
- specs/001-aicg-platform/contracts/api-contracts.md
- specs/001-aicg-platform/data-model.md
- specs/001-aicg-platform/plan.md
- specs/001-aicg-platform/quickstart.md
- specs/001-aicg-platform/research.md
- specs/001-aicg-platform/spec.md

</details>



AICON is a full-stack AI content creation workbench designed to streamline the transition from natural language scripts to visual media [README.md:9-11](). It provides a unified workflow for text understanding, prompt engineering, asset generation (image/audio/video), and automated content distribution [README.md:44-51]().

## System Purpose

The platform serves as a technical bridge between creative writing and automated media production. It is optimized for scenarios such as AI-generated movies, picture narration (slideshow videos), and non-linear creative workflows [README.md:96-100]().

### Core Workflows
*   **Movie Studio**: A structured pipeline that decomposes long-form text into characters, scenes, and shots to produce cinematic video content [README.md:39]().
*   **Picture Narration**: A high-throughput workflow for converting chapters into narrated slideshows with synchronized subtitles and AI-generated imagery [README.md:40]().
*   **Infinite Canvas**: A node-based visual workspace where users can organize prompts, reference images, and generation tasks using an AI Agent assistant [README.md:41, 72-86]().
*   **Distribution**: Automated publishing of finished assets to platforms like Bilibili [README.md:42, 87-93]().

## High-Level Architecture

AICON utilizes a modern distributed architecture to handle long-running media generation tasks.

### Logical Component Relationship
The following diagram illustrates how high-level system concepts map to the underlying code entities.

**AICON System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel/Script (TXT/DOCX)"] --> B["Chapter Parsing"]
        B --> C["Character/Scene Extraction"]
    end

    subgraph "Code Entity Space"
        C --> D["SQLAlchemy Models"]
        D --> D1["Project [backend/src/models/project.py]"]
        D --> D2["Chapter [backend/src/models/chapter.py]"]
        D --> D3["Sentence [backend/src/models/sentence.py]"]
        
        E["FastAPI Routers"] --> D
        E1["ProjectRouter [backend/src/api/v1/endpoints/projects.py]"]
        
        F["Celery Workers [backend/src/tasks/app.py]"] --> G["AI Providers"]
        G --> G1["BaseLLMProvider [backend/src/services/provider/base.py]"]
    end

    subgraph "Infrastructure"
        H["PostgreSQL"] --- D
        I["Redis"] --- F
        J["MinIO"] --- K["StorageClient [backend/src/services/storage.py]"]
    end
```
Sources: [README.md:15](), [backend/src/core/config.py:13-104](), [frontend/src/services/projects.js:10-120]()

## Key Modules

### 1. Backend Infrastructure
The backend is built with **FastAPI**, utilizing **PostgreSQL** for relational data, **Redis** as a task broker, and **MinIO** for object storage [README.md:15](). It employs an asynchronous task architecture via **Celery** to manage long-link generation and media processing tasks [README.md:48]().
*   **Details**: See [Backend Architecture](#2) (and child pages).

### 2. AI Provider Layer
AICON abstracts AI capabilities through a provider factory pattern, supporting multiple LLM, image, and video generation backends (e.g., OpenAI, DeepSeek, SiliconFlow) [README.md:47, 186-190]().
*   **Details**: See [AI Provider System](#3).

### 3. Production Studios
The platform offers specialized interfaces for different production styles:
*   **Director Engine**: Sentence-level control for picture narration [frontend/src/router/index.js:100]().
*   **Movie Studio**: Multi-step pipeline for cinematic consistency [frontend/src/router/index.js:106]().
*   **Infinite Canvas**: Node-based non-linear workflow [frontend/src/router/index.js:127]().

### 4. Frontend Application
The frontend is a **Vue 3** application using **Element Plus** for the UI components [README.md:5, 15](). It manages state through **Pinia** [frontend/src/stores/projects.js:12]().

**Frontend Component to Route Mapping**
```mermaid
graph LR
    subgraph "User Interface"
        UI1["DashboardView [frontend/src/views/Dashboard.vue]"]
        UI2["ProjectDetail [frontend/src/components/project/ProjectDetail.vue]"]
        UI3["CanvasEditor [frontend/src/views/canvas/CanvasEditor.vue]"]
    end

    subgraph "API Integration"
        S1["projectsService [frontend/src/services/projects.js]"]
        ST1["useProjectsStore [frontend/src/stores/projects.js]"]
    end

    UI1 --> ST1
    UI2 --> ST1
    ST1 --> S1
    S1 --> API["/api/v1/projects/"]
```
Sources: [frontend/src/router/index.js:22-223](), [frontend/src/stores/projects.js:12-114]()

## Project Lifecycle
Projects move through a state machine from initial upload to final media completion.

| Status | Description | Code Constant |
| :--- | :--- | :--- |
| **Uploaded** | File received and stored in MinIO | `uploaded` |
| **Parsing** | LLM extracting chapters and sentences | `parsing` |
| **Parsed** | Structure ready for generation | `parsed` |
| **Generating** | AI tasks (image/video/audio) in progress | `generating` |
| **Completed** | Final video rendered and ready | `completed` |
| **Failed** | Error encountered during task execution | `failed` |

Sources: [frontend/src/services/projects.js:131-142](), [frontend/src/components/project/ProjectDetail.vue:24-33]()

---

## Child Sections
- **[Getting Started & Deployment](#1.1)**: Environment setup and Docker configuration.
- **[Project & Content Management](#1.2)**: Managing the project lifecycle and document parsing.

---


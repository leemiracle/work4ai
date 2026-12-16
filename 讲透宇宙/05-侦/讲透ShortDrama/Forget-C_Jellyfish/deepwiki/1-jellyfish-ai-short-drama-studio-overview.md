<!-- source: DeepWiki mcp.deepwiki.com · repo Forget-C/Jellyfish · page 1 Jellyfish AI Short Drama Studio — Overview · fetched 2026-11-12 -->

# Jellyfish AI Short Drama Studio — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/.env.example
- backend/README.md
- backend/pyproject.toml
- backend/uv.lock
- docs/README.en.md
- docs/img/logo.svg
- docs/img/project.png
- front/.prettierrc
- front/GETTING_STARTED.md
- front/PROJECT_SUMMARY.md
- front/index.html
- front/logo.svg

</details>



Jellyfish is an end-to-end production platform designed for creating AI-generated short dramas, specifically optimized for vertical/micro-drama formats [README.md:1-13](). It streamlines the workflow from initial script ingestion to final video export, focusing on maintaining character and scene consistency across multiple AI-generated segments [docs/README.en.md:12-26]().

## Key Capabilities

The platform provides a suite of tools to manage the entire lifecycle of a digital production:

*   **Industrialized Workflow**: Automated transitions from raw scripts to structured storyboards and shot lists [README.md:21-26]().
*   **Consistency Management**: Utilizes global seeds, unified style enforcement, and a centralized asset library to prevent "character drift" [README.md:23-23]().
*   **Asset Reuse**: Dedicated systems for managing Actors, Scenes, Props, and Costumes across different chapters and projects [README.md:36-36]().
*   **Fine-Grained Control**: A visual storyboard editor allowing control over shot angles, camera movement, emotions, and lip-sync [README.md:33-35]().
*   **AI Orchestration**: Integration with multiple LLM and media generation providers (OpenAI, Claude, Tongyi, etc.) via a unified management interface [README.md:40-41]().

**Sources:** [README.md:1-42](), [docs/README.en.md:1-42]()

---

## High-Level Architecture

Jellyfish is built as a monorepo consisting of a high-performance Python backend and a modern React frontend.

### System Context Diagram
The following diagram illustrates how the core system components interact with external AI providers and the local development environment.

**System Context: Code to Service Mapping**
```mermaid
graph TD
    subgraph "Client Space"
        User["User Browser"]
        CLI["Developer CLI (pnpm/uv)"]
    end

    subgraph "Jellyfish Platform"
        FE["React Frontend (front/src/)"]
        BE["FastAPI Backend (backend/app/)"]
        DB[("SQLAlchemy / SQLite (jellyfish.db)")]
        S3["Object Storage (S3/Local)"]
    end

    subgraph "AI Provider Space"
        LLM["LLM Providers (OpenAI/Claude)"]
        Gen["Media Gen (Video/Image)"]
    end

    User -->|"HTTP/HTTPS"| FE
    FE -->|"OpenAPI Client (services/generated/)"| BE
    BE -->|"Async Engine"| DB
    BE -->|"Boto3"| S3
    BE -->|"LangChain / HTTPX"| LLM
    BE -->|"Async Tasks"| Gen
    CLI -->|"uv run uvicorn"| BE
    CLI -->|"pnpm run dev"| FE
```
**Sources:** [backend/README.md:4-11](), [front/PROJECT_SUMMARY.md:7-21](), [backend/pyproject.toml:7-23](), [backend/.env.example:11-46]()

---

## Core Subsystems

### Backend (FastAPI)
The backend serves as the orchestration layer, managing data persistence via **SQLAlchemy** and AI logic via **LangChain** [backend/README.md:8-11](). It provides a RESTful API structured around the `/api/v1` prefix [backend/.env.example:9-9]().
*   **Studio API**: Manages the relational data for projects, chapters, and shots.
*   **Film API**: Handles the heavy lifting of AI extraction and generation tasks [backend/README.md:101-109]().
*   **LLM & Task Management**: An asynchronous pipeline for polling status and managing model configurations.

### Frontend (React)
A **Vite**-powered React 18 application using **Ant Design** for UI components and **Tailwind CSS** for styling [front/PROJECT_SUMMARY.md:7-21](). It uses a generated OpenAPI client to ensure type-safe communication with the backend [front/GETTING_STARTED.md:84-97]().

### AI Skill Pipeline
The "Skills" system translates natural language scripts into structured film data. This involves two primary processes:
1.  **Entity Extraction**: Identifying characters, props, and scenes from text [backend/README.md:106-106]().
2.  **Shotlist Generation**: Converting narrative descriptions into technical camera instructions [backend/README.md:107-107]().

**Subsystem Interaction: Script to Video Pipeline**
```mermaid
sequenceDiagram
    participant UI as "React ChapterStudio"
    participant API as "FastAPI routes/film.py"
    participant SK as "SkillRegistry / Agent"
    participant TM as "TaskManager"
    participant LLM as "LLM (GPT-4o/etc)"

    UI->>API: POST /extract/shotlist (script_text)
    API->>SK: invoke(FilmShotlistStoryboarder)
    SK->>LLM: PromptTemplate + script
    LLM-->>SK: JSON Shotlist
    SK-->>API: FilmShotlistResult
    API-->>UI: Structured Shots

    UI->>API: POST /generate/video (shot_id)
    API->>TM: submit_task(VideoGenTask)
    TM-->>API: task_id
    API-->>UI: 202 Accepted (task_id)
    
    loop Polling
        UI->>API: GET /tasks/{task_id}
        API->>TM: get_status()
        TM-->>UI: Status (Pending/Success)
    end
```
**Sources:** [backend/README.md:101-109](), [backend/app/api/v1/routes/](), [backend/pyproject.toml:10-12]()

---

## Child Pages

For detailed technical information on specific areas of the codebase, please refer to the following sections:

*   **[Getting Started](#1.1)**: Step-by-step setup guide for the monorepo, including `uv` for backend and `pnpm` for frontend.
*   **[Repository Structure](#1.2)**: A breakdown of the file organization, including the `backend/`, `front/`, and `docs/` directories.

**Sources:** [backend/README.md:39-90](), [front/GETTING_STARTED.md:1-20](), [backend/README.md:13-37]()

---


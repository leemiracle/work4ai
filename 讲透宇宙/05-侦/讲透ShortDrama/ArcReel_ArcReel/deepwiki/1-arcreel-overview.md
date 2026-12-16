<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 1 ArcReel Overview · fetched 2026-11-12 -->

# ArcReel Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- CLAUDE.md
- CONTEXT.md
- README.en.md
- README.md
- docs/adr/0070-prompt-forms-and-single-rendering-exit.md
- docs/adr/0077-whole-prompt-templates-with-named-variant-partials.md
- docs/adr/0083-generation-queue-stays-in-house-for-now.md
- docs/assets/sponsors/fluxion-ai.png
- docs/assets/sponsors/metaso.png
- docs/readme-assets.md
- frontend/src/api.test.ts
- frontend/src/api.ts
- frontend/src/i18n/en/dashboard.ts
- frontend/src/i18n/vi/dashboard.ts
- frontend/src/i18n/zh/dashboard.ts
- lib/i18n/en/errors.py
- lib/i18n/vi/errors.py
- lib/i18n/zh/errors.py
- server/app.py
- server/routers/projects.py
- server/routers/reference_videos.py
- tests/unit/lib/i18n/test_i18n_consistency.py
- website/.gitignore
- website/.node-version
- website/docs/dev/_category_.json
- website/docs/dev/architecture.md
- website/docs/guide/_category_.json
- website/docs/guide/getting-started.md
- website/docs/ops/_category_.json
- website/i18n/en/docusaurus-plugin-content-docs/current/dev/architecture.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/getting-started.md
- website/i18n/en/docusaurus-plugin-content-docs/current/guide/workflows.md
- website/i18n/translation.lock.json

</details>



ArcReel is an open-source, self-hosted AI video creation platform designed to transform novels, scripts, or product briefs into short videos [README.md:13-16](). It provides an end-to-end production pipeline—covering content analysis, asset management, script planning, media generation, billing tracking, and project export—managed through a unified web interface [README.md:76-81]().

For installation, prerequisites, and first-run configuration, see [Getting Started](#1.1). For details on layering and the on-disk layout, see [System Architecture](#1.2). For design decisions, consult [Architecture Decision Records](#1.3).

## Core Purpose and Workflow

The primary objective of ArcReel is to bridge the gap between raw textual narratives and cinematic output by orchestrating specialized AI models across structured creative workflows [README.md:74-81]().

### High-Level Workflow
1.  **Analysis & Planning**: AI agents analyze source text or product briefs to produce structured episode scripts and project overviews [README.md:87-89]().
2.  **Asset Generation**: Creation of consistent characters, scenes, props, and product reference images [README.md:88]().
3.  **Scripting & Prompts**: Detailed storyboard segmentation or reference-video unit generation with review gates [README.md:89-90]().
4.  **Media Generation**: Asynchronous task execution for images, grid storyboards, video clips, and narration audio [README.md:91-92]().
5.  **Composition & Export**: Final presentation read models, composition via `ffmpeg`, or export to professional NLEs like Jianying/CapCut [README.md:81](), [server/routers/projects.py:75-78]().

Sources: [README.md:74-82](), [server/routers/projects.py:75-78]()

## Three-Tier Architecture

ArcReel implements a strict three-tier architecture separating delivery, domain logic, and frontend interaction [AGENTS.md:3]().

### 1. Frontend (`frontend/`)
A React 19 single-page application (SPA) providing the Studio workspace and agent copilot UI [README.md:3](), [frontend/src/api.ts:1-6](). It communicates with the backend via REST endpoints and real-time Server-Sent Events (SSE) streams [frontend/src/api.ts:110-120]().

### 2. Backend (`server/`)
A FastAPI server managing request routing, authentication, project events, and hosting the Claude Agent SDK integration within `server/agent_runtime/` [AGENTS.md:3](), [server/app.py:48-80]().

### 3. Core Domain (`lib/`)
The foundational engine containing project management (`lib/project/`), the asynchronous generation queue (`lib/generation/`), media backends (`lib/backends/`), and script generation logic (`lib/script/`) [AGENTS.md:3]().

### System Mapping: Natural Language to Code Entities

**Code Entity Bridge: Core Services**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["Project Storage"]
        B["AI Agent Brain"]
        C["Task Scheduling"]
        D["Media Generation"]
    end

    subgraph "Code-Entity-Space"
        A1["ProjectManager"]
        B1["AssistantService"]
        C1["GenerationQueue"]
        D1["MediaGenerator"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"manages"| PJSON["project.json"]
    B1 -->|"drives"| SDK["Claude-Agent-SDK"]
    C1 -->|"schedules"| TBL["Task-Table-SQLAlchemy"]
    D1 -->|"dispatches"| BKD["Text/Image/Video/Audio Backends"]
```
Sources: [server/app.py:48-85](), [server/agent_runtime/service.py:1-20]()

**Code Entity Bridge: Generation Flow**
```mermaid
graph LR
    subgraph "Request-Flow"
        R["POST /api/v1/generate/..."] --> S["generate.py"]
        S --> Q["GenerationQueue.enqueue()"]
    end

    subgraph "Worker-Execution"
        W["GenerationWorker"] -->|"claims"| T["TaskItem"]
        T --> MG["execute_generation_task()"]
        MG --> B["backend_assembly"]
    end
```
Sources: [server/routers/generate.py:1-30](), [server/services/tasks/generation_tasks.py:1-35]()

## Key Capabilities

*   **Multi-Content Modes**: Supports Narration (说书), Drama (剧集), and Ad/Short Video (广告) content modes with tailored workflows [CONTRIBUTING.md:1-20](), [frontend/src/i18n/zh/dashboard.ts:29-36]().
*   **Agnostic Multi-Vendor Backends**: Pluggable support for Gemini, Volcengine (Ark), Grok, OpenAI, and custom ComfyUI or declarative HTTP endpoints [README.md:141-167](), [lib/i18n/en/errors.py:58-85]().
*   **Lease-Based Task Queue**: Asynchronous background workers with concurrency lanes, automatic restart recovery, and provider job tracking [lib/i18n/en/errors.py:58-74]().
*   **Visual Consistency**: Automatic reference image injection into prompts to maintain character and scene fidelity [README.md:126-127]().
*   **Cost Accounting & Billing**: Detailed tracking of API calls (`ApiCall`) and declarative model pricing across multiple currencies [lib/i18n/en/errors.py:1-76]().

Sources: [README.md:76-82](), [frontend/src/i18n/zh/dashboard.ts:29-36](), [lib/i18n/en/errors.py:58-85]()

## Subsystem Navigation

For detailed technical documentation, refer to the child pages:

*   **[Getting Started](#1.1)** — Setup, environment configuration, Docker Compose, and dev commands.
*   **[System Architecture](#1.2)** — Layering rules, REST+SSE communication, and project layout.
*   **[Architecture Decision Records](#1.3)** — Guide to `docs/adr/` key architectural decisions.

Additional major subsystem documentation sections:
*   **[Project Management](#2)** — Data models, asset library, and import/export.
*   **[Script and Prompt Pipeline](#3)** — Script generation, quarantine, prompt templates, and reference video units.
*   **[AI Asset Generation Pipeline](#4)** — Generation queue, execution services, media backends, and billing.
*   **[AI Agent Runtime](#5)** — Session manager, assistant SSE streaming, SDK tools, and agent profiles.
*   **[Providers, Endpoints, and Configuration](#6)** — Registry resolver, custom providers, declarative endpoints, and ComfyUI.
*   **[Database Layer](#7)** — SQLAlchemy ORM repositories and Alembic migrations.
*   **[Authentication, Files, and Security](#8)** — JWT, API keys, file serving, and security defenses.
*   **[Frontend Architecture](#9)** — Routing, studio canvas, Zustand stores, and internationalization.
*   **[Infrastructure and DevOps](#10)** — Docker deployment, CI/CD pipelines, and testing infrastructure.
*   **[Agentic Development Workflows](#11)** — AI-assisted engineering tools and review loops.
*   **[Glossary](#12)** — Domain terminology and code pointers.

Sources: [README.md:118-132](), [AGENTS.md:1-25]()

---


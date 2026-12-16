<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 1 DramaClaw Overview · fetched 2026-11-12 -->

# DramaClaw Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docker-compose.release.yml
- docker-compose.selfhosted.release.yml
- docs/releasing.md
- frontend/public/locales/en/translation.json
- frontend/public/locales/zh/translation.json
- frontend/src/routes/_app/projects.$project/ingest.tsx
- pyproject.toml
- readme/README_zh.md
- src/novelvideo/release-notes.md
- tests/test_release_feed.py
- uv.lock

</details>



DramaClaw (internally referred to as `supertale-ce` [pyproject.toml:6]()) is an industrialized, source-available drama production pipeline. It automates the end-to-end transformation of raw literary manuscripts into finished video content, encompassing character extraction, script generation, storyboard rendering, voice-over synthesis, and final composition [README.md:134-138]().

The system is designed to empower individual creators and indie studios by providing a "drama factory" that runs on private infrastructure, eliminating reliance on opaque cloud black-boxes [README.md:136-140]().

## Core Value Proposition

*   **Industrialized Productivity:** Moves beyond "AI toys" to a professional production line used daily by internal teams [README.md:25-30]().
*   **Identity Consistency:** Centralized management of characters, scenes, and props to ensure visual stability across multiple episodes [README.md:149]().
*   **Hybrid Workflow:** Combines a structured, linear production pipeline with an "Infinite Canvas" (Freezone) for non-linear creative exploration [README.md:155-156]().
*   **Low Local Overhead:** Offloads heavy model inference to remote OpenAI-compatible gateways, allowing the core system to run on modest hardware (2 vCPU / 4GB RAM) [README.md:178-182]().

## System Architecture

DramaClaw follows a Ports & Adapters (Hexagonal) architecture pattern. The Community Edition (CE) is optimized for single-user, local-first environments, utilizing SQLite for persistence and an in-process task execution model [README.md:188]().

### Service Topology
The standard deployment consists of two primary containers:
1.  **`api` (Backend):** A FastAPI-based service [pyproject.toml:38]() handling business logic, task orchestration, and data persistence. It exposes a REST API on port `8780` [docker-compose.release.yml:35]().
2.  **`web` (Frontend):** A React SPA served by Nginx [docker-compose.release.yml:39-44](), providing the workbench UI on port `8080` [docker-compose.release.yml:50]().

### High-Level Component Interaction
The following diagram illustrates how the major subsystems bridge the gap between human creative intent and automated code execution.

**Diagram: System Component Map**
```mermaid
graph TD
    subgraph "Frontend (React SPA)"
        UI["App Shell / Header"]
        Workbench["Episode Workbench"]
        Canvas["Freezone (Infinite Canvas)"]
        HermesUI["SuperChat Panel (Hermes)"]
    end

    subgraph "Backend (FastAPI - novelvideo)"
        API["API Routes"]
        TaskRunner["In-Process Task Backend"]
        AgentLayer["AI Agents (PydanticAI)"]
        Gateway["NewAPI / Model Gateway"]
    end

    subgraph "Persistence & Storage"
        DB[("SQLite (novelvideo.db)")]
        FS["Local File System (ce-data)"]
    end

    UI --> API
    Workbench --> TaskRunner
    Canvas --> TaskRunner
    HermesUI --> AgentLayer
    TaskRunner --> AgentLayer
    AgentLayer --> Gateway
    TaskRunner --> DB
    TaskRunner --> FS
    API --> DB
```
Sources: [README.md:180-190](), [docker-compose.release.yml:9-55](), [pyproject.toml:24,38]().

## Major Subsystems

### 1. Production Pipeline
The core "Mainline" workflow that guides a project from ingest to delivery.
*   **Ingest:** Parses manuscripts using the `cognee` knowledge graph [pyproject.toml:41]().
*   **Planning:** Agents segment stories into episodes and beats [README.md:148-151]().
*   **Asset Library:** Manages character identities and scene plates [README.md:149]().
*   **Beat Workbench:** The primary interface for generating sketches, renders, audio, and video for individual story beats [README.md:152-154]().

For details, see [Production Pipeline](#3).

### 2. Freezone (Infinite Canvas)
A non-linear creative environment based on ReactFlow. It allows users to experiment with image/video generation outside the rigid pipeline and "commit" successful results back into the project mainline [README.md:155-156]().

For details, see [Freezone (Infinite Canvas)](#4).

### 3. Task Backend
DramaClaw uses an asynchronous execution model for long-running AI jobs. In the CE edition, these tasks run in-process but are managed via a centralized `Task Center` (internally called "Xia Tiao" / 虾条) [README.md:162]().

For details, see [Task Backend and Async Execution](#5).

### 4. Director World (3D Scene System)
A subsystem for spatial consistency. It uses 3D Gaussian Splatting (3GS) and voxel-based environments to ensure that characters and cameras maintain spatial logic across different shots [README.md:157-158]().

For details, see [Director World (3D Scene System)](#6).

### 5. Hermes AI Assistant
An integrated AI agent (internally "Xia Dao" / 虾导) that acts as a conversational production assistant. It can query project state, trigger tasks, and guide the user through the pipeline [README.md:159-160]().

For details, see [Hermes AI Assistant (SuperChat)](#8).

## Technical Implementation Map

The following diagram maps the logical system names to their specific code implementations.

**Diagram: Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        Ingest["Story Ingest"]
        Agents["AI Agents"]
        Tasks["Async Tasks"]
        Gateway["Model Gateway"]
        UI["User Interface"]
    end

    subgraph "Code Space"
        IngestPath["src/novelvideo/cognee/"]
        AgentPath["src/novelvideo/agents/"]
        TaskPath["src/novelvideo/task_backend/"]
        GatewayPath["src/novelvideo/api/routes/newapi.py"]
        FEPath["frontend/src/routes/"]
    end

    Ingest --- IngestPath
    Agents --- AgentPath
    Tasks --- TaskPath
    Gateway --- GatewayPath
    UI --- FEPath
```
Sources: [pyproject.toml:58](), [src/novelvideo/release-notes.md:1-22](), [frontend/public/locales/en/translation.json:1-50]().

## Next Steps

*   [Getting Started](#1.1) — Run DramaClaw CE locally using Docker.
*   [System Architecture and Ports & Adapters](#1.2) — Deep dive into the codebase structure and design patterns.

---


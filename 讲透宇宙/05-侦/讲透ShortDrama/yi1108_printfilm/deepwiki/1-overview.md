<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- docs/PLACEHOLDER_BACKLOG.md
- docs/PRINTFILM_UI_DESIGN_PROMPTS.md
- docs/PRINTFILM_UI_ROADMAP.md
- docs/README.md
- docs/images/image-20260910-admin.png
- docs/images/image-20260910-history.png
- docs/images/image-20260910-home.png
- docs/images/image-20260910-preview.png
- docs/images/image-20260910-studio.png
- frontend/src/i18n/locales/en/shell.ts
- frontend/src/i18n/locales/zh/shell.ts
- frontend/src/styles/printfilm.css

</details>



PRINTFILM is a template-driven AI comic-drama and short-video generation SaaS platform designed to transform narrative scripts, outlines, or marketing topics into fully produced, broadcast-ready video productions `[README.md:6-8]()`. The platform integrates two primary product lines—serialized AI comic dramas (`AI 漫剧`) and automated AI short videos (`AI 短视频`)—under a unified backend generation engine `[README.md:74-76]()`.

---

## Core Architecture & Product Lines

The system architecture bridges high-level natural language creative inputs to concrete code entities, execution pipelines, and media asset storage modules `[README.md:64-70]()`.

### Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    NL1[""Natural Language Brief / Topic""] -->|Ingested by| BE1[""backend/services/ (Project & Script Services)""]
    NL2[""Storyboard & Shot Prompts""] -->|Processed via| BE2[""backend/gateway/logical_model_router.py""]
    NL3[""Asset & Video Generation Tasks""] -->|Managed by| BE3[""backend/runtime/task_service.py""]
    NL4[""Per-Shot Media & Final Muxing""] -->|Composed by| BE4[""backend/services/ffmpeg_service.py""]
```
Sources: `[README.md:64-70]`, `[README.md:74-76]()`

---

## Monorepo Layout & System Structure

The PRINTFILM codebase is structured as a monorepo separating the FastAPI backend, React user-facing frontend, operator admin console, deployment artifacts, and technical specifications `[README.md:221-230]`, `[docs/README.md:1-16]()`.

### Diagram: High-Level Monorepo Topology & Data Flow

```mermaid
graph LR
    FE[""frontend/ (React 19 Studio Workspace)""] -->|REST / SSE| API[""backend/main.py (FastAPI Application)""]
    AD[""admin/ (Operator Admin Console)""] -->|Admin APIs| API
    API -->|In-Process Dispatch| RT[""backend/runtime/executor.py (Task Runtime)""]
    RT -->|Upstream Requests| GW[""backend/gateway/ark_gateway.py (AI Gateway)""]
    API -->|Persistence Layer| DB[""PostgreSQL & SQLAlchemy Models""]
```
Sources: `[README.md:84-90]`, `[README.md:221-230]()`

---

## Subsystem Navigation & Child Pages

This overview page serves as the parent entrypoint for the PRINTFILM documentation. For comprehensive technical details, refer to the child pages listed below:

- **Getting Started & Configuration** (`#1.1`) — Local dev setup, environment variables, `Settings` model, overlays, and runtime reload `[README.md:91-160]()`.
- **Deployment & Docker** (`#1.2`) — Docker Compose stacks, deployment environment examples, Nginx configurations, Dockerfiles, and deployment scripts `[README.md:115-160]`, `[docs/README.md:15-16]()`.
- **Repository Layout & Standards** (`#1.3`) — Directory maps, coding standards documentation, `docs/` folder contents, and roadmaps `[README.md:221-230]`, `[docs/README.md:1-16]()`.

Sources: `[README.md:91-230]`, `[docs/README.md:1-16]()`

---


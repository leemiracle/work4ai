<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 5 Drama (AI 漫剧) Subsystem · fetched 2026-11-12 -->

# Drama (AI 漫剧) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/drama/episodes.py
- backend/app/services/drama/access.py
- backend/app/services/drama/jobs.py
- frontend/src/components/drama/DramaGenTaskDetail.tsx
- frontend/src/lib/dramaGenError.ts

</details>



The Drama subsystem handles serialized AI comic-drama and multi-episode narrative video generation within the `printfilm` platform. It bridges high-level creative scripts with low-level visual asset generation, fragment planning, task scheduling, and interactive editor interfaces. 

This page serves as a high-level architectural parent overview. For deep technical details, consult the child pages linked below:
- [Episodes, Fragments & Jobs](#5.1) — Episode API, fragment planning, job dispatch/polling, access layer, compose episode.
- [Drama Generation & Assets](#5.2) — `generation.py`, seedance body building, asset seeding/images/videos, agents & skills, LLM JSON helpers.
- [Drama Editor UI](#5.3) — `EpisodeEditPage` and panels, prompt editor, asset picker, gen queues, model pickers, output settings.
- [Free Canvas Node Editor](#5.4) — React Flow canvas store, asset nodes, node selectors, add menu, gen option bars, canvas types/styles.

---

## Architectural Overview: Natural Language to Code Entities

The drama workflow transforms raw natural language outlines and creative briefs into structured database entities, background execution jobs, and upstream AI API calls.

```mermaid
graph TD
    UserPrompt[""Creative Brief / Script Outline""] --> Agents[""Agent Scripts & Prompt Builders (app/services/drama/agents.py)""]
    Agents --> EpisodeAPI[""Episode & Fragment Endpoints (backend/app/api/drama/episodes.py)""]
    EpisodeAPI --> AccessLayer[""Ownership & Fragment Ref Access (backend/app/services/drama/access.py)""]
    AccessLayer --> JobPlatform[""In-Process Job Dispatcher (backend/app/services/drama/jobs.py)""]
```

**Sources:**
- `backend/app/services/drama/jobs.py:1-208`
- `backend/app/api/drama/episodes.py:1-189`
- `backend/app/services/drama/access.py:1-208`

---

## 5.1. Episodes, Fragments & Jobs

Serialized drama projects are partitioned into episodes (`DramaEpisode`) and chronological story fragments (`DramaEpisodeFragment`). The backend exposes REST APIs for planning, saving, and composing episodes, while leveraging the task platform for asynchronous generation jobs.

For detailed information on the episode API, fragment planning rules, database access controls, and job dispatching mechanisms, see [Episodes, Fragments & Jobs](#5.1).

**Sources:**
- `backend/app/api/drama/episodes.py:1-116`
- `backend/app/services/drama/access.py:21-75`

---

## 5.2. Drama Generation & Assets

Visual and auditory assets (characters, scenes, props, and voices) are seeded automatically from episode scripts or managed via dedicated asset generation pipelines. The generation subsystem coordinates image synthesis (`generate_asset_image`), video generation (`generate_asset_video`), and multi-modal prompt building.

For deep technical documentation on `generation.py`, asset seeding routines, agentic skills, and LLM JSON parsing helpers, see [Drama Generation & Assets](#5.2).

**Sources:**
- `backend/app/services/drama/jobs.py:44-53`

---

## 5.3. Drama Editor UI

The user-facing drama editing suite revolves around the `EpisodeEditPage` and modular panels. It provides operators with granular control over prompt editing, asset binding, generation queues, model selection, and output configurations.

For interface components, state management, and panel layouts, see [Drama Editor UI](#5.3).

---

## 5.4. Free Canvas Node Editor

To support non-linear visual design and character relationship mapping, the subsystem includes a React Flow-based free canvas node editor. It manages canvas state stores, specialized asset nodes, context-aware add menus, and generation option bars.

For architecture specifics regarding canvas styles, node selectors, and store implementations, see [Free Canvas Node Editor](#5.4).

---

## Error Handling and Task Visibility Architecture

When generation jobs fail or encounter upstream constraints (such as image sensitivity checks, account balances, or input limits), the frontend error-parsing pipeline maps raw error strings to readable views.

```mermaid
graph TD
    TaskError[""Upstream API Error / Exception""] --> ErrorParser[""Error Normalizer & Root Cause Finder (frontend/src/lib/dramaGenError.ts)""]
    ErrorParser --> TaskDetailUI[""Task Detail & Diagnostics Drawer (frontend/src/components/drama/DramaGenTaskDetail.tsx)""]
    TaskDetailUI --> TaskRunModel[""Task Platform Logs (app/models_tasks.py)""]
```

**Sources:**
- `frontend/src/lib/dramaGenError.ts:1-223`
- `frontend/src/components/drama/DramaGenTaskDetail.tsx:1-208`

---


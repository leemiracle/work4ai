<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 2 Project Management · fetched 2026-11-12 -->

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/api.test.ts
- frontend/src/api.ts
- frontend/src/components/canvas/OverviewCanvas.test.tsx
- frontend/src/components/canvas/OverviewCanvas.tsx
- frontend/src/components/layout/GlobalHeader.test.tsx
- frontend/src/components/layout/GlobalHeader.tsx
- frontend/src/components/pages/AssetLibraryPage.tsx
- frontend/src/components/pages/ProjectsPage.test.tsx
- frontend/src/components/pages/ProjectsPage.tsx
- frontend/src/i18n/en/dashboard.ts
- frontend/src/i18n/vi/auth.ts
- frontend/src/i18n/vi/dashboard.ts
- frontend/src/i18n/zh/dashboard.ts
- lib/i18n/en/errors.py
- lib/i18n/vi/errors.py
- lib/i18n/zh/errors.py
- server/app.py
- server/routers/projects.py
- server/routers/reference_videos.py

</details>



Project Management in ArcReel organizes creative works from source ingestion to final video production using a filesystem-first approach where each project resides in a dedicated directory synchronized with the database layer.

## Overview of Project Organization

Projects are governed by core domain components that handle on-disk resource layouts, atomic updates, and metadata serialization [server/routers/projects.py:4-5](). The system decouples the user-facing **Project Title** from the filesystem-safe **Project Name** (`slug`) [frontend/src/i18n/en/dashboard.ts:7-8]().

### Project Lifecycle and Entity Mapping

Title: "ProjectEntityAndServiceMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserProject"]
        B["NovelText"]
        C["LoreAndCharacters"]
        D["VideoEpisodes"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        E["ProjectManager"]
        F["ProjectArchiveService"]
        G["WorkflowStateService"]
        H["ScriptBatchEditor"]
        I["server/routers/projects.py"]
    end

    A <--> E
    B --> F
    C <--> H
    D <--> G
    
    I --> E
    I --> F
    I --> G
    
    E -- "manages" --> J["project.json"]
    H -- "edits" --> K["episode_scripts"]
```
Sources: [server/routers/projects.py:50-53](), [frontend/src/i18n/en/dashboard.ts:7-16]()

---

## Child Pages & Subsystem Links

This parent page delegates technical details to the following specialized child pages:

### [ProjectManager and Data Model](#2.1)
Deep dive into `lib/project/`: covers `ProjectManager`, `project_schema`, `resource_paths`, the atomic update pattern using file locking, `DataValidator`, `project_change_hints` for SSE notifications, and `source_revision` tracking [server/routers/projects.py:50-53]().

For details, see [ProjectManager and Data Model](#2.1).

### [Content Modes and Generation Modes](#2.2)
Explains content modes (`narration` 说书, `drama` 剧集, `ad` 广告) and generation modes (`storyboard` vs `reference_video`), detailing how script skeletons (`segments`/`scenes`/`shots`/`video_units`) drive the media asset pipeline [frontend/src/i18n/en/dashboard.ts:28-36]().

For details, see [Content Modes and Generation Modes](#2.2).

### [Assets, Derivatives, and the Lorebook](#2.3)
Covers the asset domain including characters, base looks, derivatives, scenes, props, and products, along with asset inventory management, fingerprints, the global asset library, and the lorebook card UI [frontend/src/i18n/en/dashboard.ts:44-75]().

For details, see [Assets, Derivatives, and the Lorebook](#2.3).

### [Project Import, Export, and Migrations](#2.4)
Covers `ProjectArchiveService` ZIP export/import, manifests, conflict resolution policies, automatic import repair, Jianying/CapCut draft exports, and the `lib/project/project_migrations` upgrade framework [server/routers/projects.py:75-78]().

For details, see [Project Import, Export, and Migrations](#2.4).

### [Projects API and Frontend](#2.5)
Documents project CRUD endpoints in `server/routers/projects.py`, the TypeScript API client in `frontend/src/api.ts`, the UI components (`ProjectsPage`, `CreateProjectModal`, `ProjectSettingsPage`), and the real-time SSE project events stream [server/routers/projects.py:4-5](), [frontend/src/api.ts:1-10]().

For details, see [Projects API and Frontend](#2.5).

---

## Filesystem and Architecture Seam

Title: "FilesystemAndApiInteraction"
```mermaid
graph LR
    subgraph "StorageOnDisk"
        DIR["projects/{slug}/"]
        META["project.json"]
        SCR["scripts/*.json"]
    end

    subgraph "ServerFastAPI"
        PM["ProjectManager"]
        PR["server/routers/projects.py"]
    end

    subgraph "FrontendReact"
        STORE["ProjectsPage"]
        API_C["API.request"]
    end

    PR -- "calls" --> PM
    PM -- "reads/writes" --> DIR
    PM -- "locks" --> META
    
    API_C -- "GET /api/v1/projects" --> PR
    API_C -- "updates" --> STORE
```
Sources: [server/routers/projects.py:4-5](), [frontend/src/components/pages/ProjectsPage.tsx:16-18]()

---


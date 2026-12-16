<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · page 4 Frontend · fetched 2026-11-12 -->

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/app/globals.css
- frontend/src/app/layout.tsx
- frontend/src/app/page.tsx
- frontend/src/components/layout/TauriDragBar.tsx
- frontend/src/components/library/AssetInspector.tsx
- frontend/src/components/library/AssetLibraryPage.tsx
- frontend/src/components/library/NewLibraryAssetDialog.tsx
- frontend/src/components/modules/ScriptEditor/hooks/usePasteHandler.ts
- frontend/src/components/project/ProjectCard.tsx
- frontend/src/components/settings/SettingsPage.tsx
- frontend/src/lib/characterImage.ts

</details>



This page describes the top-level architecture of the LumenX Studio frontend: its technology stack, directory structure, application routing, global navigation, state management, API communication layer, internationalization, theming, and the feature modules. For details on individual workflow step components, see [Project Workspace and Pipeline Steps](#4.3). For the API client reference, see [State Management and API Client](#4.2). For the Zustand stores, see [State Management and API Client](#4.2).

---

## Technology Stack

The frontend is a **Next.js 14** single-page application using a static export strategy. It runs embedded inside the backend's static file server in production, and against a separate Next.js dev server in development.

| Technology | Role |
|---|---|
| Next.js 14 (`output: export`) | Framework; static HTML/JS export |
| React 18 | Component model |
| TypeScript | Type safety across the UI |
| Tailwind CSS | Utility-first styling |
| Zustand | Global state management |
| framer-motion | Sidebar and component animations |
| Axios | HTTP requests to the FastAPI backend |
| lucide-react | Icon set used throughout the UI |

Sources: [frontend/yarn.lock:676-684](), [frontend/src/app/layout.tsx:1-21]()

---

## Directory Structure

```
frontend/src/
├── app/
│   ├── layout.tsx          # Root layout; mounts EnvConfigChecker
│   ├── page.tsx            # Home screen; hash-based routing
│   └── globals.css         # Tailwind base + glassmorphism utilities
├── components/
│   ├── layout/
│   │   ├── AppShell.tsx            # Main application layout
│   │   ├── GlobalSidebar.tsx       # Global navigation
│   │   ├── PipelineSidebar.tsx     # Project-specific step navigation
│   │   └── TauriDragBar.tsx        # Desktop app drag area
│   ├── project/
│   │   ├── ProjectCard.tsx         # Displays project overview
│   │   ├── ProjectClient.tsx       # Dynamic project editor wrapper
│   │   ├── CreateProjectDialog.tsx # Dialog for new projects
│   │   └── EnvConfigDialog.tsx     # Dialog for environment configuration
│   ├── canvas/
│   │   └── CreativeCanvas.tsx      # Animated background
│   └── EnvConfigChecker.tsx        # Startup API key check
├── lib/
│   ├── api.ts              # All backend API calls
│   ├── modelCatalog.ts     # Frontend model catalog definitions
│   ├── transport.ts        # API transport logic
│   └── utils.ts            # getAssetUrl, cn helpers
└── store/
    ├── projectStore.ts     # Zustand store for project data
    ├── editorStore.ts      # Zustand store for script editor
    ├── settingsStore.ts    # Zustand store for user settings
    └── toastStore.ts       # Zustand store for toast notifications
```

Sources: [frontend/src/app/page.tsx:1-15](), [frontend/src/app/layout.tsx:1-21](), [frontend/src/lib/api.ts:1-27](), [frontend/src/store/projectStore.ts:1-10](), [frontend/src/store/editorStore.ts:1-10](), [frontend/src/store/settingsStore.ts:1-10](), [frontend/src/store/toastStore.ts:1-10]()

---

## Application Shell and Routing

The frontend uses **hash-based routing** rather than Next.js file-system routing. This allows the statically exported build to be served from the backend's `/static` path without a separate routing server. The main application shell is orchestrated by `AppShell` [frontend/src/components/layout/AppShell.tsx]() which integrates global navigation and the main content area.

The `frontend/src/app/page.tsx` file acts as the primary router, dynamically loading different feature pages based on the URL hash.

**Routing logic in `page.tsx`:**
- On mount and on `hashchange`, the `Home` component inspects `window.location.hash`.
- It maps specific hash patterns to different components:
    - `#/project/{id}`: Renders `ProjectClient` [frontend/src/app/page.tsx:24]() for project-specific workflows.
    - `#/series/{id}`: Renders `SeriesDetailPage` [frontend/src/app/page.tsx:25]() for series management.
    - `#/library`: Renders `AssetLibraryPage` [frontend/src/app/page.tsx:28]() for global asset management.
    - `#/settings`: Renders `SettingsPage` [frontend/src/app/page.tsx:27]() for user and application settings.
    - `#/playground`: Renders `PlaygroundPage` [frontend/src/app/page.tsx:29]() for freeform generation.
    - `#/editor/{id}`: Renders `ScriptEditorShell` [frontend/src/app/page.tsx:30]() for script editing.
- If no specific hash matches, it renders the project home grid.

This means navigating to a specific feature is as simple as setting `window.location.hash`.

For details on the application shell, global sidebar, and theming, see [Application Shell, Routing and Theming](#4.1).

Sources: [frontend/src/app/page.tsx:1-30]()

**Application entry flow diagram:**

```mermaid
flowchart TD
    L["layout.tsx\n(RootLayout)"] --> P["page.tsx\n(Home Router)"]
    L --> TD["TauriDragBar"]
    L --> ECC["EnvConfigChecker"]
    P --> AS["AppShell"]
    AS --> GS["GlobalSidebar"]
    AS --> MainContent["Main Content Area"]

    MainContent -- "hash #/project/:id" --> PC["ProjectClient"]
    MainContent -- "hash #/series/:id" --> SD["SeriesDetailPage"]
    MainContent -- "hash #/library" --> AL["AssetLibraryPage"]
    MainContent -- "hash #/settings" --> SP["SettingsPage"]
    MainContent -- "hash #/playground" --> PP["PlaygroundPage"]
    MainContent -- "hash #/editor/:id" --> SES["ScriptEditorShell"]
    MainContent -- "default" --> HG["Home Grid\n(ProjectCard list)"]

    PC --> PSB["PipelineSidebar"]
    PC --> WM["Workflow Module Components"]

    HG --> CPD["CreateProjectDialog"]
    HG --> CSD["CreateSeriesDialog"]
    HG --> ECD["EnvConfigDialog"]
```

Sources: [frontend/src/app/page.tsx:1-30](), [frontend/src/app/layout.tsx:1-39](), [frontend/src/components/layout/TauriDragBar.tsx:1-28](), [frontend/src/components/EnvConfigChecker.tsx:1-49]()

---

## Global Sidebar Navigation

The `GlobalSidebar` [frontend/src/components/layout/GlobalSidebar.tsx]() provides top-level navigation to different sections of the application, such as Home, Library, Playground, and Settings. It is a persistent element of the `AppShell`.

For details, see [Application Shell, Routing and Theming](#4.1).

---

## State Management

LumenX Studio uses **Zustand** for global state management. Key stores include:
- `useProjectStore` [frontend/src/store/projectStore.ts]() for managing project data, series, and episodes.
- `editorStore` [frontend/src/store/editorStore.ts]() for the script editor's state.
- `useSettingsStore` [frontend/src/store/settingsStore.ts]() for user preferences like theme, language, and API keys.
- `desktopStore` [frontend/src/store/desktopStore.ts]() for desktop-specific application state.
- `toastStore` [frontend/src/store/toastStore.ts]() for displaying transient notifications.
- `usePlaygroundStore` [frontend/src/store/playgroundStore.ts]() for the Playground module's state.

State is persisted to browser `localStorage` via Zustand's `persist` middleware, ensuring that user preferences and project lists survive page reloads. The backend is treated as the authoritative source; `syncProjects()` in `page.tsx` fetches from the backend and calls `setProjects()` on mount.

For a full reference of all store properties and actions, see [State Management and API Client](#4.2).

Sources: [frontend/src/app/page.tsx:9](), [frontend/src/store/projectStore.ts:1-10](), [frontend/src/store/settingsStore.ts:1-10](), [frontend/src/store/toastStore.ts:1-10]()

---

## API Client and Transport

All HTTP communication with the FastAPI backend flows through [frontend/src/lib/api.ts](). There are two exported objects:

### `api` Object

Handles all non-CRUD operations: project management, asset generation, video tasks, audio, style, export, and environment config.

### `crudApi` Object

Handles fine-grained CRUD for entities managed within a project: characters, scenes, props, and storyboard frames.

### `API_URL` Resolution

The API base URL is resolved at runtime by `getApiUrl()` [frontend/src/lib/transport.ts:1-28]():

| Context | Detection | API URL |
|---|---|---|
| Development | `window.location.port === '3000'` or `'3001'` | `http://localhost:17177` |
| Production / packaged | Any other port | Same origin as the page |
| SSR (server-side, not used) | `typeof window === 'undefined'` | `http://localhost:17177` |
| Tauri | `isTauri()` [frontend/src/lib/transport.ts:1-28]() | `http://127.0.0.1:17177` |

For details on the API client, transport, and polling patterns, see [State Management and API Client](#4.2).

Sources: [frontend/src/lib/api.ts:6](), [frontend/src/lib/transport.ts:1-28]()

**API surface diagram:**

```mermaid
flowchart TD
    FE["Frontend Components"] -->|"import"| APITS["api.ts"]
    APITS --> APIURL["API_URL\n(getApiUrl from transport.ts)"]
    APIURL -->|"dev port 3000/3001"| DEV["http://hostname:17177"]
    APIURL -->|"production"| PROD["same origin"]
    APIURL -->|"Tauri"| TAURI["http://127.0.0.1:17177"]

    APITS --> APIOBJ["api object"]
    APITS --> CRUDOBJ["crudApi object"]

    APIOBJ --> PM["Project Management\ncreateProject, getProject,\ndeleteProject, reparseProject"]
    APIOBJ --> AM["Asset Management\ngenerateAsset, uploadAsset,\nselectAssetVariant, toggleAssetLock"]
    APIOBJ --> VT["Video Tasks\ncreateVideoTask, getTaskStatus"]
    APIOBJ --> SB["Storyboard\nanalyzeToStoryboard, renderFrame,\nrefineFramePrompt"]
    APIOBJ --> AU["Audio\ngenerateAudio, generateLineAudio,\nbindVoice, getVoices"]
    APIOBJ --> EX["Export\nexportProject, mergeVideos"]
    APIOBJ --> CF["Config\ngetEnvConfig, saveEnvConfig"]
    APIOBJ --> LL["Library\nlistLibraryAssets, createLibraryAsset, uploadLibraryImage"]

    CRUDOBJ --> CC["createCharacter / deleteCharacter"]
    CRUDOBJ --> CS["createScene / deleteScene"]
    CRUDOBJ --> CP["createProp / deleteProp"]
    CRUDOBJ --> CF2["createFrame / deleteFrame\ncopyFrame / reorderFrames"]
```

Sources: [frontend/src/lib/api.ts:49-586](), [frontend/src/lib/transport.ts:1-28]()

---

## Internationalization (i18n)

The frontend supports internationalization using `next-intl`. Messages are defined in JSON files (e.g., `en.json`, `zh.json`) and accessed via the `useTranslations` hook. The `SettingsPage` [frontend/src/components/settings/SettingsPage.tsx:5]() allows users to select their preferred language.

For details, see [Settings, Configuration UI and i18n](#4.7).

Sources: [frontend/src/components/settings/SettingsPage.tsx:5](), [frontend/src/app/page.tsx:21]()

---

## Theming

The UI uses a dark glassmorphism theme defined in [frontend/src/app/globals.css](). Five theme presets are available, including `atelier-dark` (default), `bridge-dark`, `brand-dark`, `atelier-light`, and `brand-light`. These themes are managed by CSS variables and applied via classes on the `<html>` element.

The `SettingsPage` [frontend/src/components/settings/SettingsPage.tsx:136-142]() allows users to select their preferred theme.

For details, see [Application Shell, Routing and Theming](#4.1).

Sources: [frontend/src/app/globals.css:1-160](), [frontend/src/components/settings/SettingsPage.tsx:136-142]()

---

## Feature Modules

The frontend is composed of several feature modules, each responsible for a specific part of the application's functionality. These modules are dynamically loaded by `page.tsx` based on the current hash route.

- **Project Workspace and Pipeline Steps**: Manages the core project workflow, including script editing, asset management, and video generation. For details, see [Project Workspace and Pipeline Steps](#4.3).
- **Script Editor**: A Tiptap-based editor for screenplays. For details, see [Script Editor](#4.4).
- **Playground (Freeform Studio)**: A studio for freeform AI content generation. For details, see [Playground (Freeform Studio)](#4.5).
- **Series, Projects and Asset Library**: Manages series-level settings, project creation, and the global asset library. For details, see [Series, Projects and Asset Library](#4.6).
- **Settings, Configuration UI and i18n**: Provides UI for application settings, API keys, model configuration, and language selection. For details, see [Settings, Configuration UI and i18n](#4.7).
- **Shared UI Components**: Reusable UI elements used across the application. For details, see [Shared UI Components](#4.8).

---

## Environment Configuration Check

On every page load, `EnvConfigChecker` [frontend/src/components/EnvConfigChecker.tsx:1-49]() calls `api.getEnvConfig()` to check whether critical API keys (e.g., `DASHSCOPE_API_KEY`, `ALIBABA_CLOUD_ACCESS_KEY_ID`, `ALIBABA_CLOUD_ACCESS_KEY_SECRET`) are set. If any are missing, it opens the `EnvConfigDialog` in required mode, blocking the user until credentials are saved.

Sources: [frontend/src/components/EnvConfigChecker.tsx:20-42]()

---

## Module Interaction Overview

The diagram below maps frontend source files and key code entities to their roles in the overall system.

```mermaid
flowchart LR
    subgraph "Entry & Shell"
        LT["layout.tsx\nRootLayout"]
        P["page.tsx\nHome Router"]
        AS["AppShell.tsx"]
        GS["GlobalSidebar.tsx"]
        TD["TauriDragBar.tsx"]
        ECC["EnvConfigChecker.tsx"]
    end

    subgraph "State Management"
        PS["projectStore.ts\nuseProjectStore"]
        ES["editorStore.ts\neditorStore"]
        SS["settingsStore.ts\nuseSettingsStore"]
        DS["desktopStore.ts\ndesktopStore"]
        TS["toastStore.ts\ntoastStore"]
        PGS["playgroundStore.ts\nusePlaygroundStore"]
    end

    subgraph "API & Utils"
        APITS["api.ts\napi, crudApi"]
        TR["transport.ts\ngetApiUrl, isTauri"]
        UT["utils.ts\ngetAssetUrl"]
        MC["modelCatalog.ts\nmodel definitions"]
    end

    subgraph "Feature Modules"
        PC["ProjectClient.tsx\n(Project Workspace)"]
        SD["SeriesDetailPage.tsx\n(Series Management)"]
        AL["AssetLibraryPage.tsx\n(Asset Library)"]
        SP["SettingsPage.tsx\n(Settings UI)"]
        PP["PlaygroundPage.tsx\n(Freeform Studio)"]
        SES["ScriptEditorShell.tsx\n(Script Editor)"]
        SC["Shared UI Components"]
    end

    subgraph "Backend"
        BE["FastAPI Backend"]
    end

    LT --> P
    LT --> TD
    LT --> ECC
    P --> AS
    AS --> GS
    AS --> PC
    AS --> SD
    AS --> AL
    AS --> SP
    AS --> PP
    AS --> SES
    AS --> SC

    PC --> PS
    PC --> APITS
    PC --> SS
    SD --> PS
    SD --> APITS
    AL --> PS
    AL --> APITS
    SP --> SS
    SP --> APITS
    PP --> PGS
    PP --> APITS
    SES --> ES
    SES --> APITS

    APITS --> TR
    APITS --> UT
    APITS --> MC
    APITS --> BE

    ECC --> APITS
    GS --> P
    SC --> PS
    SC --> SS
    SC --> APITS
```

Sources: [frontend/src/app/page.tsx:1-30](), [frontend/src/app/layout.tsx:1-39](), [frontend/src/components/layout/TauriDragBar.tsx:1-28](), [frontend/src/components/EnvConfigChecker.tsx:1-49](), [frontend/src/lib/api.ts:1-586](), [frontend/src/lib/transport.ts:1-28](), [frontend/src/lib/utils.ts:1-25](), [frontend/src/lib/modelCatalog.ts:1-10](), [frontend/src/store/projectStore.ts:1-10](), [frontend/src/store/editorStore.ts:1-10](), [frontend/src/store/settingsStore.ts:1-10](), [frontend/src/store/desktopStore.ts:1-10](), [frontend/src/store/toastStore.ts:1-10](), [frontend/src/store/playgroundStore.ts:1-10]()

---


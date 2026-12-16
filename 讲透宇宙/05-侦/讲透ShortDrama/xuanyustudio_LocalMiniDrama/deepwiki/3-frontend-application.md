<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 3 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontweb/src/App.vue
- frontweb/src/components/EpisodeBatchImportDialog.vue
- frontweb/src/composables/useTheme.js
- frontweb/src/main.js
- frontweb/src/router/index.js
- frontweb/src/stores/film.js
- frontweb/src/styles/theme.css
- frontweb/src/views/DramaDetail.vue
- frontweb/src/views/FilmList.vue

</details>



The LocalMiniDrama frontend is a modern Single Page Application (SPA) built with **Vue 3**, **Element Plus**, and **Pinia**. It serves as the orchestration layer for the AI production pipeline, providing users with a visual interface to manage drama projects, generate scripts, and oversee the multi-stage image and video generation processes.

### Core Architecture

The application follows a standard Vue 3 composition API pattern. It is initialized in `main.js`, where global plugins like the router, Pinia store, and Element Plus are registered [frontweb/src/main.js:14-39]().

#### Routing and Views
The frontend navigation is managed by `vue-router` with a flat structure that mirrors the production workflow:
*   **Project Dashboard (`/`)**: The entry point for project management [frontweb/src/router/index.js:7-11]().
*   **Drama Detail (`/drama/:id`)**: The management hub for a specific drama's episodes and assets [frontweb/src/router/index.js:13-17]().
*   **Film Create (`/film/:id`)**: The "Production Studio" where actual AI generation occurs [frontweb/src/router/index.js:19-23]().
*   **Utility Views**: Includes standalone generation (`/free-create`), media browsing (`/media-library`), and global settings (`/ai-config`) [frontweb/src/router/index.js:25-41]().

#### State Management
Global state is handled by the `useFilmStore` Pinia store. It synchronizes the currently active drama, episode metadata, and generation progress across different views [frontweb/src/stores/film.js:4-74]().

### Theme and Styling System

The application features a dual-theme system (Dark/Light) controlled by a custom composable. Themes are defined via CSS variables in `theme.css` [frontweb/src/styles/theme.css:4-36]().

*   **Logic**: The `useTheme` composable toggles an `.html.dark` or `.html.light` class on the root element and persists the preference in `localStorage` [frontweb/src/composables/useTheme.js:4-15]().
*   **Implementation**: Views like `FilmList.vue` and `DramaDetail.vue` provide a toggle button that calls this service [frontweb/src/views/FilmList.vue:33-36](), [frontweb/src/views/DramaDetail.vue:15-18]().

### System Entity Mapping

The following diagram illustrates how the logical production concepts map to specific Vue components and state entities.

**Frontend View-to-Code Mapping**
```mermaid
graph TD
    subgraph "Navigation Space"
        R["router/index.js"]
    end

    subgraph "View Layer (Code Entities)"
        V1["FilmList.vue (Dashboard)"]
        V2["DramaDetail.vue (Project Hub)"]
        V3["FilmCreate.vue (Studio)"]
    end

    subgraph "State & Services"
        S1["useFilmStore (Pinia)"]
        T1["useTheme (Composable)"]
    end

    R -->|path: '/'| V1
    R -->|path: '/drama/:id'| V2
    R -->|path: '/film/:id'| V3

    V1 -.->|sets drama| S1
    V2 -.->|sets currentEpisode| S1
    V3 -.->|reads/updates| S1
    
    V1 & V2 & V3 --- T1
```
Sources: [frontweb/src/router/index.js:5-42](), [frontweb/src/stores/film.js:4-11](), [frontweb/src/composables/useTheme.js:22-27]()

### Component Communication Patterns

The frontend uses a mix of props/emits and Pinia for data flow. For example, the `EpisodeBatchImportDialog` uses a local state to parse TXT files but emits the final result to the parent `DramaDetail.vue` to trigger the backend save [frontweb/src/components/EpisodeBatchImportDialog.vue:108-121]().

**Data Flow: Script Import Example**
```mermaid
graph LR
    subgraph "User Interaction"
        TXT["Local .txt File"]
    end

    subgraph "Frontend Component: EpisodeBatchImportDialog.vue"
        FR["FileReader"]
        RGX["splitNovelChapters()"]
        EP["buildEpisodesFromChapters()"]
    end

    subgraph "Parent View: DramaDetail.vue"
        MI["onBatchImportEpisodes()"]
    end

    TXT --> FR
    FR --> RGX
    RGX --> EP
    EP -->|emit 'import'| MI
```
Sources: [frontweb/src/components/EpisodeBatchImportDialog.vue:145-160](), [frontweb/src/components/EpisodeBatchImportDialog.vue:172-191](), [frontweb/src/views/DramaDetail.vue:110]()

---

### Major View Modules

The application is divided into three primary functional areas:

#### 1. Project Dashboard and Drama Detail
The **FilmList** view provides the high-level project grid, allowing users to import/export ZIP projects and manage global asset libraries [frontweb/src/views/FilmList.vue:53-111](). The **DramaDetail** view handles episode-specific management, including script editing and drama-scoped character/scene/prop libraries [frontweb/src/views/DramaDetail.vue:106-150]().
*   For details, see [Project Dashboard and Drama Detail Views](#3.1).

#### 2. Film Create (Production Studio)
The **FilmCreate** view is the core generation engine. It manages the state machine for the one-click pipeline, handles storyboard editing, and coordinates the batch generation of images and videos using the `useFilmStore` to track progress [frontweb/src/stores/film.js:59-60]().
*   For details, see [Film Create View (Production Studio)](#3.2).

#### 3. Free Create and Media Library
These views provide utility functions outside the drama context. **FreeCreate** allows for ad-hoc generation of single images or videos, while **MediaLibrary** acts as a browser for all generated assets stored in the system.
*   For details, see [Free Create and Media Library Views](#3.3).

Sources: [frontweb/src/router/index.js:31-41](), [frontweb/src/views/FilmList.vue:24-29]()

---


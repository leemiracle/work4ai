<!-- source: DeepWiki mcp.deepwiki.com · repo UllrAI/CineGen-ShortDrama · page 2 Application Architecture · fetched 2026-11-12 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- index.html
- index.tsx

</details>



CineGen AI Director is a frontend-only Single Page Application (SPA) built with **React 19** and **TypeScript**. The architecture is designed for privacy and performance, utilizing local browser storage for project persistence and direct integration with Google Gemini APIs for generative tasks.

The application follows a linear production pipeline, where the central state is managed by a top-level orchestrator that coordinates between different production stages: Script, Assets, Director, and Export.

## System Overview

The system is hosted as a client-side application without a traditional backend. It relies on `IndexedDB` for data persistence and `localStorage` for authentication tokens. The entry point of the application is `index.tsx` [index.tsx:1-15](), which mounts the `App` component to the DOM [index.html:55-56]().

### Core Architecture Diagram
This diagram illustrates how the `App` component acts as the central hub, managing state and routing between different production stages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / Script"]
        B["AI Generation Phases"]
        C["Local Project Data"]
    end

    subgraph "Code Entity Space"
        App["App.tsx (Orchestrator)"]
        State["ProjectState (types.ts)"]
        Store["storageService.ts (IndexedDB)"]
        Stage1["StageScript.tsx"]
        Stage2["StageAssets.tsx"]
        Stage3["StageDirector.tsx"]
        Stage4["StageExport.tsx"]
        Gemini["geminiService.ts"]
    end

    A --> Stage1
    Stage1 --> App
    App -- "updateProject()" --> State
    App -- "saveProjectToDB()" --> Store
    State -- "project.stage" --> App
    App -- "renderStage()" --> Stage2
    App -- "renderStage()" --> Stage3
    App -- "renderStage()" --> Stage4
    Stage2 & Stage3 & Stage4 -- "API Calls" --> Gemini
```
**Sources:** [App.tsx:35-124](), [types.ts:1-120](), [services/storageService.ts:1-80]()

---

## State Orchestration

The `App` component serves as the primary controller for the application's lifecycle. It manages three critical pieces of information:
1.  **Authentication**: The Google Gemini API key, stored in `localStorage` [App.tsx:45-51]().
2.  **Project State**: The active `ProjectState` object containing all script, character, and shot data [App.tsx:36]().
3.  **Persistence Status**: A `saveStatus` indicator tracking the state of the auto-save mechanism [App.tsx:39]().

### The updateProject Pattern
Communication from child components (stages) back to the central state is handled via the `updateProject` function [App.tsx:89-92](). This function accepts partial updates to the `ProjectState` and triggers a re-render and a subsequent auto-save.

For details on the data structures, see [Data Models (types.ts)](#2.1).
For details on the save lifecycle, see [State Management and Auto-Save](#2.2).

**Sources:** [App.tsx:35-42](), [App.tsx:89-96]()

---

## Stage-Based Routing

CineGen does not use a URL-based router (like React Router). Instead, it uses a **Stage-Based Routing** pattern where the UI is rendered conditionally based on the `project.stage` property [App.tsx:110-124]().

| Stage | Component | Responsibility |
| :--- | :--- | :--- |
| `script` | `StageScript` | Script ingestion, breakdown, and shot list generation. |
| `assets` | `StageAssets` | Character design, wardrobe management, and concept art. |
| `director` | `StageDirector` | Keyframe generation and video synthesis. |
| `export` | `StageExport` | Sequence assembly and final file exports. |

Navigation between these stages is controlled by the `Sidebar` component [App.tsx:197-202](), which provides the interface for switching the `project.stage` value.

For details on the UI layout, see [Navigation and UI Shell](#2.4).

**Sources:** [App.tsx:110-124](), [components/Sidebar.tsx:1-50]()

---

## Data Persistence & Privacy

CineGen follows a "Privacy-First" architecture. No project data is ever sent to a CineGen server.
*   **IndexedDB**: The `storageService.ts` module manages a local database named `CineGenDB` [services/storageService.ts:1-10]().
*   **Auto-Save**: The application implements a 1000ms debounced auto-save mechanism in `App.tsx` [App.tsx:54-73](). Whenever the `project` state changes, a timer is started to persist the state to `IndexedDB`.

### Data Flow Diagram
This diagram shows the relationship between the runtime React state and the local storage layer.

```mermaid
sequenceDiagram
    participant UI as "Stage Components"
    participant App as "App.tsx (State)"
    participant DB as "IndexedDB (CineGenDB)"

    UI->>App: updateProject(updates)
    App->>App: setProject(newState)
    Note over App: Wait 1000ms (Debounce)
    App->>DB: saveProjectToDB(project)
    DB-->>App: Success
    App->>UI: setSaveStatus('saved')
```

For details on the storage implementation, see [Local Persistence (IndexedDB / storageService)](#2.3).

**Sources:** [App.tsx:54-73](), [services/storageService.ts:1-80]()

---

## Authentication and Security

The application requires a Google Gemini API key to function. 
*   **Storage**: The key is stored in the browser's `localStorage` under the key `cinegen_api_key` [App.tsx:46-51]().
*   **Global Access**: Upon loading or entry, the key is passed to `setGlobalApiKey` in the `geminiService` [App.tsx:78](), which configures all subsequent AI requests.
*   **UI Lock**: If no API key is present, the application renders a dedicated "Authentication Required" screen, blocking access to the dashboard and production tools [App.tsx:127-181]().

**Sources:** [App.tsx:127-181](), [services/geminiService.ts:1-20]()

---


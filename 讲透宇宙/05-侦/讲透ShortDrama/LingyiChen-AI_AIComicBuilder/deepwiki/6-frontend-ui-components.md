<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 6 Frontend UI Components · fetched 2026-11-12 -->

# Frontend UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drizzle/0001_add_user_id.sql
- [src/app/[locale]/(dashboard)/page.tsx](src/app/[locale]/(dashboard)/page.tsx)
- src/components/create-project-dialog.tsx
- src/components/project-card.tsx

</details>



The AI Comic Builder frontend is built using **React** and **Next.js (App Router)**, leveraging **Tailwind CSS** for styling and **Lucide React** for iconography. The UI is designed as a multi-stage editor that guides users through the comic creation pipeline: from project management to scriptwriting, character design, storyboard editing, and final video generation.

This page provides a high-level overview of the component library and the primary editor interfaces.

## UI Architecture Overview

The frontend is organized into functional domains, each corresponding to a stage in the production pipeline. Shared UI elements (buttons, dialogs, inputs) are located in `src/components/ui/`, while domain-specific logic is encapsulated in feature components.

### Component Relationship Map
The following diagram illustrates how core UI entities relate to the underlying code structures and API routes.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Project Dashboard"
        "Episode List"
        "Storyboard Editor"
        "Model Settings"
    end

    subgraph "Code Entity Space"
        "DashboardPage"["DashboardPage [src/app/[locale]/(dashboard)/page.tsx]"]
        "ProjectCard"["ProjectCard [src/components/project-card.tsx]"]
        "EpisodeStore"["useEpisodeStore [src/store/use-episode-store.ts]"]
        "StoryboardUI"["EpisodeStoryboardPage [src/app/[locale]/project/[id]/storyboard/page.tsx]"]
        "ModelStore"["useModelStore [src/store/use-model-store.ts]"]
    end

    "Project Dashboard" --> "DashboardPage"
    "DashboardPage" --> "ProjectCard"
    "Episode List" --> "EpisodeStore"
    "Storyboard Editor" --> "StoryboardUI"
    "Model Settings" --> "ModelStore"
    
    "ProjectCard" -- "DELETE /api/projects/[id]" --> "ProjectsAPI"["/api/projects"]
```
Sources: [src/app/[locale]/(dashboard)/page.tsx:10-77](), [src/components/project-card.tsx:46-148](), [src/components/create-project-dialog.tsx:20-88]()

## Key Editor Modules

The application is split into four primary functional areas, each documented in detail in its respective child page.

### 1. Dashboard & Project Management
The entry point of the application. It handles the creation and deletion of projects. The system uses a fingerprint-based identification system (`ai_comic_uid` cookie) to filter projects by user.
*   **Key Components:** `ProjectCard`, `CreateProjectDialog`.
*   **Workflow:** Projects transition through statuses: `draft` → `processing` → `completed`.
*   **For details, see [Dashboard & Project Management](#6.1).**

### 2. Episode Management
Allows users to split a large project into manageable episodes. This module handles the logical grouping of scenes and shots.
*   **Key Components:** `EpisodeCard`, `EpisodeDialog`.
*   **State:** Managed via `useEpisodeStore` for reordering and CRUD operations.
*   **For details, see [Episode Management](#6.2).**

### 3. Storyboard Editor
The core creative interface where users interact with AI to generate visual assets. It supports both list and Kanban views for managing shots.
*   **Key Components:** `ShotCard`, `ShotDrawer`, `ShotKanban`, `VersionCompare`.
*   **Features:** Batch generation, character anchor injection, and non-destructive asset versioning.
*   **For details, see [Storyboard Editor](#6.3).**

### 4. Settings & Model Configuration
The configuration hub for AI providers (OpenAI, Gemini, Kling, etc.). It allows users to bind specific models or external agents to different pipeline tasks.
*   **Key Components:** `ProviderForm`, `ModelSelector`, `AgentSection`.
*   **Logic:** Uses `useModelGuard` to ensure required models are configured before generation begins.
*   **For details, see [Settings & Model Configuration](#6.4).**

## Component Interaction Flow

The frontend components interact with the backend primarily through a task-based orchestration system. UI components dispatch actions that enqueue background tasks, and the UI polls for status updates.

**Component to Task Flow**
```mermaid
sequenceDiagram
    participant UI as "React Component (e.g., ShotCard)"
    participant Store as "Zustand Store"
    participant API as "Next.js API Route (/api/projects/[id]/generate)"
    participant DB as "SQLite (Tasks Table)"

    UI->>API: User clicks "Generate" (action: "frame-generate")
    API->>DB: "enqueueTask()" with payload
    API-->>UI: Returns 202 Accepted (Task ID)
    loop Polling
        UI->>API: GET /api/tasks/[id]
        DB-->>API: Task Status (pending/processing/completed)
        API-->>UI: Status Update
    end
    UI->>Store: Update local state with new Asset URL
```
Sources: [src/components/project-card.tsx:56-67](), [src/components/create-project-dialog.tsx:28-43](), [src/app/[locale]/(dashboard)/page.tsx:13-21]()

## Shared UI Components
The project utilizes a set of primitive components built on top of Radix UI primitives:
| Component | File Path | Purpose |
| :--- | :--- | :--- |
| `Button` | `src/components/ui/button.tsx` | Standardized buttons with primary/destructive/outline variants. |
| `Dialog` | `src/components/ui/dialog.tsx` | Modal overlays for creation and confirmation (e.g., `CreateProjectDialog`). |
| `Input` | `src/components/ui/input.tsx` | Styled text inputs for project titles and prompt overrides. |
| `Label` | `src/components/ui/label.tsx` | Accessible form labels. |

Sources: [src/components/create-project-dialog.tsx:4-18](), [src/components/project-card.tsx:10-19]()

---


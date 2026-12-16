<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 6 Frontend Guide · fetched 2026-11-12 -->

# Frontend Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/App.tsx
- frontend/src/pages/ProjectDetail.tsx
- frontend/src/pages/WritingStyles.tsx
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Overview

This document provides a comprehensive overview of the MuMuAINovel React frontend application. The frontend is a single-page application (SPA) built with React 18, TypeScript, and Ant Design 5.x, communicating with the FastAPI backend via REST APIs and Server-Sent Events (SSE) for streaming AI generation.

**Key Architectural Characteristics:**

- **Component-Based Architecture:** Modular React components organized by feature [frontend/src/App.tsx:2-26]().
- **Type-Safe Development:** Full TypeScript coverage with shared interfaces matching backend schemas [frontend/src/types/index.ts:1-300]().
- **Lightweight State Management:** Zustand for global state management with minimal boilerplate [frontend/src/store/index.ts]().
- **Real-Time Streaming:** Custom SSE client integration for live AI generation progress [frontend/src/services/api.ts:3]().
- **Protected Routing:** React Router with authentication guards [frontend/src/components/ProtectedRoute.tsx]().
- **Modular API Layer:** Service objects for clean backend integration using Axios [frontend/src/services/api.ts:152-250]().

For detailed information on specific subsystems, see:

- **[Routing and Navigation](#6.1)** - React Router configuration and protected routes.
- **[API Client Layer](#6.2)** - Axios-based API services and error handling.
- **[State Management](#6.3)** - Zustand stores and synchronization hooks.
- **[Wizard and Inspiration Interfaces](#6.4)** - Project creation workflows.
- **[Chapter Interface](#6.5)** - Chapter writing and generation UI.
- **[Outline Interface](#6.6)** - Outline management and expansion UI.
- **[Expansion Plan Editor](#6.7)** - Chapter planning interface.
- **[Settings Interface](#6.8)** - AI provider and API key configuration UI.

**Sources:** [frontend/src/App.tsx:1-80](), [frontend/src/services/api.ts:1-150](), [frontend/src/types/index.ts:1-250]()

## Technology Stack

The frontend is built with the following core technologies:

| Technology | Version | Purpose | Key Files |
|------------|---------|---------|-----------|
| **React** | 18.x | UI component library | [frontend/src/App.tsx]() |
| **TypeScript** | 5.x | Type-safe JavaScript | [frontend/src/types/index.ts]() |
| **Ant Design** | 5.x | UI component framework | [frontend/src/App.tsx:3-23]() |
| **React Router** | 6.x | Client-side routing | [frontend/src/App.tsx:1]() |
| **Zustand** | 4.x | State management | [frontend/src/store/index.ts]() |
| **Axios** | 1.x | HTTP client | [frontend/src/services/api.ts:1-75]() |

**Sources:** [frontend/src/App.tsx:1-30](), [frontend/src/services/api.ts:68-75]()

## Directory Structure

The frontend follows a feature-organized structure with clear separation of concerns:

```
frontend/
├── src/
│   ├── App.tsx                     # Root component with BrowserRouter
│   ├── pages/                      # Page-level route components
│   │   ├── Login.tsx               # Auth entry [frontend/src/pages/Login.tsx]()
│   │   ├── ProjectList.tsx         # Dashboard [frontend/src/pages/ProjectList.tsx]()
│   │   ├── ProjectWizardNew.tsx    # Guided creation [frontend/src/pages/ProjectWizardNew.tsx]()
│   │   ├── Inspiration.tsx         # Conversational mode [frontend/src/pages/Inspiration.tsx]()
│   │   ├── ProjectDetail.tsx       # Layout for project routes [frontend/src/pages/ProjectDetail.tsx]()
│   │   ├── Chapters.tsx            # Chapter management [frontend/src/pages/Chapters.tsx]()
│   │   └── WritingStyles.tsx       # Style management [frontend/src/pages/WritingStyles.tsx]()
│   ├── components/                 # Reusable UI components
│   │   ├── ProtectedRoute.tsx      # Auth guard [frontend/src/components/ProtectedRoute.tsx]()
│   │   └── SpringFestival.tsx      # Seasonal UI [frontend/src/components/SpringFestival.tsx]()
│   ├── services/                   # API client layer
│   │   └── api.ts                  # Central API definitions [frontend/src/services/api.ts]()
│   ├── store/                      # Zustand state management
│   │   ├── index.ts                # Main store [frontend/src/store/index.ts]()
│   │   └── hooks.ts                # Sync hooks [frontend/src/store/hooks.ts]()
│   └── types/                      # TS definitions [frontend/src/types/index.ts]()
```

**Sources:** [frontend/src/App.tsx:2-30](), [frontend/src/pages/ProjectDetail.tsx:115-188]()

## Frontend Architecture Diagram

### System Entity Mapping

This diagram bridges the Natural Language concepts to the specific Code Entities used in the frontend implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Writer"]
        Project["Novel Project"]
        Chapter["Story Chapter"]
        AI["AI Assistant"]
    end

    subgraph "Code Entity Space (Frontend)"
        Auth["authApi / ProtectedRoute"]
        P_Store["useStore / currentProject"]
        C_Page["Chapters.tsx / ChapterReader.tsx"]
        SSE["ssePost / SSEClientOptions"]
        API["api (AxiosInstance)"]
    end

    User --> Auth
    Project --> P_Store
    Chapter --> C_Page
    AI --> SSE
    SSE --> API
    API --> Auth
```

**Sources:** [frontend/src/services/api.ts:68-150](), [frontend/src/App.tsx:43-73](), [frontend/src/store/index.ts]()

### Navigation and Data Flow

```mermaid
graph TB
    subgraph Browser["Browser Environment"]
        LocalStorage["localStorage<br/>- sidebarCollapsed"]
    end
    
    subgraph ReactApp["React Application (App.tsx)"]
        Routes["Routes"]
        
        subgraph Public["Public"]
            Login["Login.tsx"]
        end
        
        subgraph Protected["Protected (ProtectedRoute)"]
            Dashboard["ProjectList.tsx"]
            Wizard["ProjectWizardNew.tsx"]
            Detail["ProjectDetail.tsx (Parent)"]
            
            subgraph Nested["Project Sub-pages"]
                World["WorldSetting.tsx"]
                Outline["Outline.tsx"]
                Chars["Characters.tsx"]
                Chaps["Chapters.tsx"]
                Styles["WritingStyles.tsx"]
            end
        end
    end
    
    subgraph Services["Services & State"]
        Store["useStore (Zustand)"]
        SyncHooks["useCharacterSync / useOutlineSync"]
        APILayer["api.ts (Axios)"]
    end

    Login --> LocalStorage
    Dashboard --> Store
    Detail --> SyncHooks
    SyncHooks --> APILayer
    APILayer --> Store
    Detail --> Nested
```

**Sources:** [frontend/src/App.tsx:43-73](), [frontend/src/pages/ProjectDetail.tsx:78-110](), [frontend/src/services/api.ts:152-230]()

## Routing Overview

The application uses React Router v6 with nested routes and authentication protection. The configuration is defined in `App.tsx` [frontend/src/App.tsx:43-73]().

### Key Routes

| Path | Component | Description |
|------|-----------|-------------|
| `/login` | `Login` | Auth entry point [frontend/src/App.tsx:44]() |
| `/projects` | `ProjectList` | Main dashboard [frontend/src/App.tsx:48]() |
| `/wizard` | `ProjectWizardNew` | Guided project setup [frontend/src/App.tsx:49]() |
| `/project/:projectId` | `ProjectDetail` | Parent layout for project content [frontend/src/App.tsx:56]() |
| `.../chapters` | `Chapters` | Chapter management sub-page [frontend/src/App.tsx:65]() |
| `.../writing-styles`| `WritingStyles` | Style management sub-page [frontend/src/App.tsx:68]() |

For details on navigation flow and guards, see **[Routing and Navigation](#6.1)**.

**Sources:** [frontend/src/App.tsx:43-73]()

## State Management and Data Sync

The frontend utilizes **Zustand** for global state and custom hooks for synchronizing data with the backend.

- **`useStore`**: Central store for projects, current project context, and loading states [frontend/src/store/index.ts]().
- **Synchronization Hooks**: Specialized hooks like `useCharacterSync`, `useOutlineSync`, and `useChapterSync` handle the fetching and store updates for specific project domains [frontend/src/pages/ProjectDetail.tsx:78-81]().
- **Initialization**: `ProjectDetail` orchestrates the initial data load when a project is selected, calling `refreshOutlines`, `refreshCharacters`, and `refreshChapters` in parallel [frontend/src/pages/ProjectDetail.tsx:83-106]().

For details, see **[State Management](#6.3)**.

**Sources:** [frontend/src/pages/ProjectDetail.tsx:66-110](), [frontend/src/store/index.ts]()

## API and Communication

The API layer is built on **Axios** with interceptors for global error handling and authentication status monitoring [frontend/src/services/api.ts:86-151]().

- **Auth Interceptor**: Detects `401 Unauthorized` responses, checks if the user is unauthenticated, and redirects to `/login` if necessary [frontend/src/services/api.ts:102-118]().
- **Streaming (SSE)**: Uses `ssePost` for real-time AI content generation, such as world building and chapter writing [frontend/src/services/api.ts:3]().
- **Service Objects**: Grouped API calls (e.g., `authApi`, `userApi`, `settingsApi`, `writingStyleApi`) provide a clean interface for components [frontend/src/services/api.ts:153-230]().

For details, see **[API Client Layer](#6.2)**.

**Sources:** [frontend/src/services/api.ts:1-151]()

## Core Feature Interfaces

The frontend is divided into several specialized interfaces:

- **Creation Interfaces**: `ProjectWizardNew` and `Inspiration` provide structured and conversational paths to start new projects. For details, see **[Wizard and Inspiration Interfaces](#6.4)**.
- **Content Management**: `Chapters` and `Outline` manage the core story structure. `Chapters` supports batch generation and analysis [frontend/src/pages/Chapters.tsx](). For details, see **[Chapter Interface](#6.5)** and **[Outline Interface](#6.6)**.
- **Writing Tools**: `WritingStyles` allows users to define custom AI prompts for specific prose styles [frontend/src/pages/WritingStyles.tsx:88-105](). It supports setting a default style for a project [frontend/src/pages/WritingStyles.tsx:142-155](). For details, see **[Settings Interface](#6.8)**.

**Sources:** [frontend/src/pages/ProjectDetail.tsx:115-188](), [frontend/src/pages/WritingStyles.tsx:32-60]()

---


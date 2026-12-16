<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 7 Frontend Application · fetched 2026-11-13 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/components.json](skyvern-frontend/components.json)
- [skyvern-frontend/package-lock.json](skyvern-frontend/package-lock.json)
- [skyvern-frontend/package.json](skyvern-frontend/package.json)
- [skyvern-frontend/postcss.config.js](skyvern-frontend/postcss.config.js)
- [skyvern-frontend/src/App.tsx](skyvern-frontend/src/App.tsx)
- [skyvern-frontend/src/components/PushTotpCodeForm.test.ts](skyvern-frontend/src/components/PushTotpCodeForm.test.ts)
- [skyvern-frontend/src/components/PushTotpCodeForm.tsx](skyvern-frontend/src/components/PushTotpCodeForm.tsx)
- [skyvern-frontend/src/components/ThemeProvider.tsx](skyvern-frontend/src/components/ThemeProvider.tsx)
- [skyvern-frontend/src/components/icons/MakeIcon.tsx](skyvern-frontend/src/components/icons/MakeIcon.tsx)
- [skyvern-frontend/src/components/icons/N8nIcon.test.tsx](skyvern-frontend/src/components/icons/N8nIcon.test.tsx)
- [skyvern-frontend/src/components/icons/N8nIcon.tsx](skyvern-frontend/src/components/icons/N8nIcon.tsx)
- [skyvern-frontend/src/components/icons/WorkatoIcon.tsx](skyvern-frontend/src/components/icons/WorkatoIcon.tsx)
- [skyvern-frontend/src/components/icons/ZapierIcon.tsx](skyvern-frontend/src/components/icons/ZapierIcon.tsx)
- [skyvern-frontend/src/components/themeProviderContext.ts](skyvern-frontend/src/components/themeProviderContext.ts)
- [skyvern-frontend/src/components/useTheme.ts](skyvern-frontend/src/components/useTheme.ts)
- [skyvern-frontend/src/hooks/useUser.ts](skyvern-frontend/src/hooks/useUser.ts)
- [skyvern-frontend/src/router.tsx](skyvern-frontend/src/router.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsPage.test.tsx](skyvern-frontend/src/routes/credentials/CredentialsPage.test.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.test.tsx](skyvern-frontend/src/routes/credentials/CredentialsTotpTab.test.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx](skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx)
- [skyvern-frontend/src/routes/root/SideNav.test.tsx](skyvern-frontend/src/routes/root/SideNav.test.tsx)
- [skyvern-frontend/src/routes/root/SideNav.tsx](skyvern-frontend/src/routes/root/SideNav.tsx)
- [skyvern-frontend/src/routes/root/Sidebar.tsx](skyvern-frontend/src/routes/root/Sidebar.tsx)
- [skyvern-frontend/src/routes/schedules/ScheduleDetailRoute.tsx](skyvern-frontend/src/routes/schedules/ScheduleDetailRoute.tsx)
- [skyvern-frontend/src/routes/schedules/SchedulesRoute.tsx](skyvern-frontend/src/routes/schedules/SchedulesRoute.tsx)
- [skyvern-frontend/src/store/UserContext.ts](skyvern-frontend/src/store/UserContext.ts)
- [skyvern-frontend/src/util/httpUrl.test.ts](skyvern-frontend/src/util/httpUrl.test.ts)
- [skyvern-frontend/src/util/httpUrl.ts](skyvern-frontend/src/util/httpUrl.ts)
- [skyvern-ts/client/pnpm-lock.yaml](skyvern-ts/client/pnpm-lock.yaml)
- [tests/sdk/typescript_sdk/package-lock.json](tests/sdk/typescript_sdk/package-lock.json)

</details>



## Purpose and Scope

This document provides an overview of Skyvern's React-based frontend application, which enables users to create, edit, and monitor browser automation workflows and tasks through a visual interface. The frontend communicates with the backend via REST API endpoints and provides real-time monitoring of workflow executions.

For detailed information about specific subsystems:
- Visual workflow design and block editing: see [Workflow Editor Architecture](#7.1)
- Graph layout algorithms and node/edge management: see [Graph Rendering and Layout](#7.2)
- Parameter input and workflow settings: see [Parameter and Settings Management](#7.3)
- Monitoring workflow runs and viewing results: see [Workflow Execution and Monitoring](#7.4)
- Creating and managing standalone tasks: see [Task Creation and Management](#7.5)
- React Query, Zustand, and data fetching patterns: see [State Management and Data Flow](#7.6)

## Technology Stack

The frontend is a modern single-page application (SPA) built with the following core technologies:

| Technology | Purpose |
|------------|---------|
| **React 18** | UI component framework [skyvern-frontend/package.json:77]() |
| **TypeScript** | Type-safe development [skyvern-frontend/package.json:113]() |
| **Vite** | Build tool and dev server [skyvern-frontend/package.json:114]() |
| **React Router** | Client-side routing [skyvern-frontend/package.json:82]() |
| **ReactFlow (@xyflow/react)** | Visual workflow graph editor [skyvern-frontend/package.json:58]() |
| **React Query** | Server state management and caching [skyvern-frontend/package.json:54]() |
| **Zustand** | Client-side state management [skyvern-frontend/package.json:90]() |
| **React Hook Form** | Form state and validation [skyvern-frontend/package.json:81]() |
| **Zod** | Schema validation [skyvern-frontend/package.json:89]() |
| **Axios** | HTTP client [skyvern-frontend/package.json:59]() |
| **Tailwind CSS** | Styling [skyvern-frontend/package.json:112]() |
| **Radix UI** | Accessible UI primitives [skyvern-frontend/package.json:34-53]() |

Sources: [skyvern-frontend/package.json]()

## Application Architecture

The application is structured around a centralized router and a global layout that provides navigation and shared context.

### Routing and Layout
The `router.tsx` file defines the primary entry points for the application, including routes for Workflows, Tasks, Browser Sessions, and Credentials [skyvern-frontend/src/router.tsx:114-220](). The `RootLayout` component provides the persistent `Sidebar` and `Header` while rendering route-specific content via the `Outlet` [skyvern-frontend/src/router.tsx:131-134]().

```mermaid
graph TD
    subgraph "Navigation & Layout"
        RootLayout["RootLayout.tsx"]
        SideNav["SideNav.tsx"]
        Sidebar["Sidebar.tsx"]
    end

    subgraph "Main Feature Routes"
        Discover["/discover (DiscoverPage)"]
        Runs["/runs (HistoryPage)"]
        Tasks["/tasks (TasksPage)"]
        Workflows["/agents (Workflows)"]
        Sessions["/browser-sessions (BrowserSessions)"]
        Credentials["/credentials (CredentialsPage)"]
    end

    RootLayout --> Sidebar
    Sidebar --> SideNav
    RootLayout --> Discover
    RootLayout --> Runs
    RootLayout --> Tasks
    RootLayout --> Workflows
    RootLayout --> Sessions
    RootLayout --> Credentials

    subgraph "Data Entities"
        AxiosClient["AxiosClient.ts"]
        QueryClient["QueryClient.ts"]
        ZustandStores["Zustand Stores"]
    end

    Discover -.-> AxiosClient
    Runs -.-> QueryClient
    Workflows -.-> ZustandStores
```
Sources: [skyvern-frontend/src/router.tsx](), [skyvern-frontend/src/routes/root/SideNav.tsx](), [skyvern-frontend/src/routes/root/Sidebar.tsx]()

### Data Fetching and Authentication
API interaction is centralized in `AxiosClient.ts`, which manages instances to handle different backend API versions. The `AxiosClient` is used by `QueryClient` for server state management [skyvern-frontend/src/App.tsx:5-33]().

Authentication is integrated via Clerk for user management [skyvern-frontend/package.json:22]() and `useCredentialGetter` for API token injection.

Sources: [skyvern-frontend/src/App.tsx](), [skyvern-frontend/src/api/AxiosClient.ts](), [skyvern-frontend/src/hooks/useCredentialGetter.ts]()

## Core Feature Modules

### Workflow Management
Workflows (Agents) are the primary automation unit. Users can create new workflows from the `SideNav` [skyvern-frontend/src/routes/root/SideNav.tsx:92-100](). 

- **Workflow Editor**: A visual workspace for building multi-step automations using `ReactFlow` (`@xyflow/react`) [skyvern-frontend/package.json:58]().
- **Workflow Execution**: Interface for triggering runs and monitoring progress in real-time.
- **Workflow Templates**: Pre-built automation recipes for Healthcare, Insurance, and Logistics available in the sidebar [skyvern-frontend/src/routes/root/SideNav.tsx:127-186]().

### Task Management
Tasks represent single-goal automations driven by natural language prompts.
- **Task Creation**: `CreateNewTaskFormPage` allows for quick execution of autonomous agent goals [skyvern-frontend/src/router.tsx:185]().
- **Task History**: The `TasksPage` lists previous task executions and their results [skyvern-frontend/src/router.tsx:177]().

### Browser and Credential Management
The frontend provides dedicated interfaces for managing persistent automation state:
- **Browser Sessions**: View and manage active or recorded browser sessions via `BrowserSessions` [skyvern-frontend/src/router.tsx:165]().
- **Browser Profiles**: Manage cookies and authentication state across runs via `BrowserProfilesPage` [skyvern-frontend/src/router.tsx:39]().
- **Credentials**: Secure storage and selection for passwords and credit cards [skyvern-frontend/src/routes/credentials/CredentialsPage.tsx]().
- **TOTP and Magic Links**: Specialized handling for 2FA codes and magic links via `CredentialsTotpTab` [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx:86-191]().

```mermaid
graph LR
    subgraph "Credential Space"
        CredentialsPage["CredentialsPage.tsx"]
        TotpTab["CredentialsTotpTab.tsx"]
        PushForm["PushTotpCodeForm.tsx"]
    end

    subgraph "API Entities"
        SendTotpReq["SendTotpCodeRequest"]
        OtpType["OtpType (Enum)"]
    end

    PushForm -- "calls" --> SendTotpReq
    TotpTab -- "renders" --> PushForm
    PushForm -- "uses" --> OtpType
    CredentialsPage -- "contains" --> TotpTab
```
Sources: [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx](), [skyvern-frontend/src/components/PushTotpCodeForm.tsx]()

## User Experience and Notifications

### Real-time Alerts
The application includes specialized handling for interactive automation steps. The `PushTotpCodeForm` allows users to manually provide verification content when Skyvern requires a code [skyvern-frontend/src/components/PushTotpCodeForm.tsx:143-164]().

### Theme and Styling
Skyvern uses a themeable interface (defaulting to dark mode) managed by `ThemeProvider` [skyvern-frontend/src/App.tsx:34](). Styling is implemented using Tailwind CSS [skyvern-frontend/package.json:112](), with component primitives provided by Radix UI.

Sources: [skyvern-frontend/src/App.tsx](), [skyvern-frontend/src/components/ThemeProvider.tsx]()

## Development and Build Tools

The frontend project is managed via `npm` and `vite`:
- **Development**: `npm run dev` starts the Vite development server [skyvern-frontend/package.json:7]().
- **Testing**: Vitest is used for unit and component testing [skyvern-frontend/package.json:18]().
- **Artifact Server**: A local node-based server (`artifactServer.js`) is used during development to serve local artifacts [skyvern-frontend/package.json:14]().

Sources: [skyvern-frontend/package.json]()

---


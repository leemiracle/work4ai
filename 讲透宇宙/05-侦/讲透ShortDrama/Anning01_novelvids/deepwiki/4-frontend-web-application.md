<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · page 4 Frontend Web Application · fetched 2026-11-12 -->

# Frontend Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/public/background-dark.png
- web/public/background-light.png
- web/src/App.spec.ts
- web/src/App.vue
- web/src/api.ts
- web/src/app-theme.css
- web/src/components/AppNotice.vue
- web/src/pages/ConfigPage.spec.ts
- web/src/pages/ConfigPage.vue
- web/src/pages/ShortDramaCreationBackground.test.mjs
- web/src/pages/ShortDramaPage.vue
- web/src/shared/notice.ts
- web/src/styles.css
- web/src/types.ts

</details>



The NovelVids frontend is a Single Page Application (SPA) built with Vue 3 and TypeScript. It provides a rich, interactive user interface for managing projects, creating short dramas, configuring AI models, and administering user accounts and teams. This page offers a high-level overview of the frontend's architecture, including its core components for routing, API communication, data typing, theming, internationalization, and shared utilities. Detailed explanations of specific features and workflows are provided in linked child pages.

## Architecture Overview

The frontend application is structured to provide a responsive and maintainable user experience. It leverages Vue Router for navigation, Pinia for state management, and a custom API client for interacting with the FastAPI backend. The application shell (`web/src/App.vue`[]) provides the main layout, including navigation and global components like notifications and confirmation dialogs. Theming is handled through CSS variables, supporting both light and dark modes.

```mermaid
graph TD
    A[web/src/App.vue "App Shell"] --> B(Vue Router)
    A --> C(Pinia State Management)
    A --> D(API Client)
    A --> E(Theming & i18n)
    A --> F(Shared Utilities)
    B --> G{Pages & Components}
    D --> H(Backend API)
    G --> I[Short Drama Pages]
    G --> J[Storyboard Workspace]
    G --> K[Workbench Creative Canvas]
    G --> L[Creation Agent UI]
    G --> M[Settings, Members & Profile Pages]

    subgraph Core Frontend
        A
        B
        C
        D
        E
        F
    end

    subgraph Feature Modules
        I
        J
        K
        L
        M
    end
```
**Frontend Application Structure**

Sources:
- [web/src/App.vue:1-216]()
- [web/src/api.ts:1-163]()
- [web/src/types.ts:1-119]()
- [web/src/app-theme.css:1-171]()
- [web/src/styles.css:1-72]()

### API Client & Shared Types

The frontend communicates with the backend via a centralized API client defined in `web/src/api.ts`[]. This client handles HTTP requests, authentication headers (including `Authorization` and `X-Team-Id` for team scoping), and error handling, such as redirecting to the login page on `401` errors [web/src/api.ts:63-68](). It also provides utilities for file uploads with progress tracking [web/src/api.ts:80-100](), Server-Sent Events (SSE) for streaming progress updates (e.g., remake progress [web/src/api.ts:128-163]()), and pagination helpers for fetching large datasets [web/src/api.ts:102-126]().

Shared TypeScript interfaces and enums, located in `web/src/types.ts`[], define the domain models used throughout the frontend. These types ensure consistency between frontend and backend data structures, covering entities like `Novel`, `Chapter`, `Scene`, `Asset`, `Video`, `AiTask`, and various configuration and capability objects [web/src/types.ts:28-119]().

For details, see [API Client & Shared Types](#4.1).

Sources:
- [web/src/api.ts:1-163]()
- [web/src/types.ts:1-119]()

### App Shell & Routing

The main application layout is managed by `web/src/App.vue`[]. This component includes the sidebar navigation, which dynamically adjusts based on user roles and authentication status [web/src/App.vue:34-52](). It also integrates global UI elements like the Element Plus `ElConfigProvider` for internationalization [web/src/App.vue:4]() and `AppConfirmDialog` for user confirmations [web/src/App.vue:10](). The routing is handled by Vue Router, with routes defined to manage different sections of the application, such as creation workflows, project management, and administrative settings. The application supports both light and dark themes, with the `app-shell` class dynamically updated based on the current route to apply specific workflow-related theming [web/src/App.vue:78]().

```mermaid
graph TD
    A[web/src/App.vue "App Shell"] --> B(RouterLink /)
    A --> C(RouterLink /create/short-drama)
    A --> D(RouterLink /create/remake)
    A --> E(RouterLink /projects)
    A --> F(RouterLink /assets)
    A --> G(RouterLink /billing)
    A --> H(RouterLink /settings)
    A --> I(RouterLink /members)
    A --> J(RouterLink /teams)
    A --> K(RouterLink /users)
    A --> L(RouterLink /profile)

    subgraph Navigation Items
        B("Home")
        C("Short Drama Creation")
        D("Remake Workshop")
        E("Projects")
        F("Assets")
        G("Billing")
        H("Settings")
        I("Member Management")
        J("Team Management")
        K("User Management")
        L("User Profile")
    end

    A -- "Auth Store (auth.canAccessBilling, auth.canManageMembers, etc.)" --> G
    A -- "Auth Store (auth.canAccessSettings, auth.isSuperAdmin)" --> H
    A -- "Auth Store (auth.enabled, auth.canManageMembers)" --> I
    A -- "Auth Store (auth.enabled, auth.canManageTeams)" --> J
    A -- "Auth Store (auth.enabled, auth.canManageTeams)" --> K
    A -- "Auth Store (auth.enabled, auth.isLoggedIn)" --> L
```
**Application Navigation Structure**

Sources:
- [web/src/App.vue:1-216]()
- [web/src/App.spec.ts:1-135]()

### Theming & Internationalization (i18n)

The frontend supports both light and dark themes, managed through CSS variables defined in `web/src/app-theme.css`[]. These variables control colors, backgrounds, borders, and shadows across the application. The theme can be toggled by the user via `AppThemeToggle` [web/src/App.vue:12](), and certain routes, particularly workflow canvases, can trigger specific immersive dark themes [web/src/app-theme.css:23-45](). Background images for creation pages are also theme-dependent [web/public/background-light.png:1-7](), [web/public/background-dark.png:1-7](), [web/src/pages/ShortDramaCreationBackground.test.mjs:9-13]().

Internationalization is implemented using `vue-i18n`, with translation functions like `tr()` used throughout the codebase [web/src/i18n.ts](). The `ElConfigProvider` in `App.vue` ensures that Element Plus components also respect the selected locale [web/src/App.vue:4]().

Sources:
- [web/src/app-theme.css:1-171]()
- [web/src/styles.css:1-72]()
- [web/src/App.vue:1-216]()
- [web/src/pages/ShortDramaCreationBackground.test.mjs:9-13]()

### Shared Utilities

The frontend includes a set of shared utilities to enhance development and user experience:
- **Notice System**: A global notification system (`notice` from `web/src/shared/notice.ts`[]) for displaying success, error, and info messages to the user [web/src/shared/notice.ts]().
- **Confirmation Dialogs**: A centralized `appConfirm` utility for displaying modal confirmation dialogs [web/src/shared/confirmDialog.ts]().
- **Media URL Handling**: Functions like `mediaUrl` and `persistedMediaRef` in `web/src/api.ts`[] handle the resolution and persistence of media asset URLs, accounting for different deployment configurations and direct OSS uploads [web/src/api.ts:11-23]().

Sources:
- [web/src/api.ts:11-23]()
- [web/src/shared/notice.ts]()
- [web/src/shared/confirmDialog.ts]()

## Feature Modules

The frontend is organized into several feature modules, each responsible for a specific part of the application's functionality. These modules are typically represented by top-level pages and their associated components, stores, and utilities.

### Short Drama Pages (Agent & Manual)

The `ShortDramaPage` (`web/src/pages/ShortDramaPage.vue`[]) serves as the entry point for creating short dramas. It allows users to choose between "Agent Mode" for AI-assisted creation or "Manual Mode" for more granular control [web/src/pages/ShortDramaPage.vue:29-30](). Users can upload script files (DOCX, TXT, PDF, MD) or paste text content [web/src/pages/ShortDramaPage.vue:63-65](), select visual styles [web/src/pages/ShortDramaPage.vue:59-60](), aspect ratios, and resolutions [web/src/pages/ShortDramaPage.vue:72-73](). This page orchestrates the initial project creation and directs users to subsequent workflow stages.

For details, see [Short Drama Pages (Agent & Manual)](#4.2).

Sources:
- [web/src/pages/ShortDramaPage.vue:1-179]()

### Storyboard Workspace

The Storyboard Workspace, primarily handled by `ShortDramaStoryboardPage`, is where users refine the narrative and visual elements of their short drama. This module orchestrates the loading of chapters and scenes, allows for debounced saving of scene changes, and provides asset variant pickers. It also manages the video generation process and batch queuing, ensuring task persistence across page refreshes.

For details, see [Storyboard Workspace](#4.3).

### Workbench Creative Canvas

The Workbench Creative Canvas provides a graph-based workflow editor for advanced users. It utilizes `workbenchStore` for state management and `VueFlow` for rendering the interactive canvas. This module handles persistence of the workflow graph, auto-layout, viewport controls, selection management, and the execution of asynchronous tasks defined within the workflow.

For details, see [Workbench Creative Canvas](#4.4).

### Creation Agent UI

The Creation Agent UI provides an interactive panel for AI-assisted content creation. Key components include `CreationAgentPanel`, its associated Vuex store, a composer for input, a target picker, a conversation menu, and a settings panel. It displays query results, usage information, and prompt change cards, facilitating an iterative creation process with the AI agent.

For details, see [Creation Agent UI](#4.5).

### Settings, Members & Profile Pages

This module encompasses various administrative and user-specific configuration pages. `ConfigPage` (`web/src/pages/ConfigPage.vue`[]) allows administrators to manage AI model configurations, including LLM, image, and video models, with support for different API protocols and pricing tiers [web/src/pages/ConfigPage.vue:34-38](). It distinguishes between official platform configurations and team-specific overrides [web/src/pages/ConfigPage.vue:99-102](). Other pages like `TeamsPage`, `MembersPage`, `UsersPage`, and `ProfilePage` provide interfaces for team management, user administration, and individual user profile settings.

For details, see [Settings, Members & Profile Pages](#4.6).

Sources:
- [web/src/pages/ConfigPage.vue:1-158]()
- [web/src/pages/ConfigPage.spec.ts:1-179]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 11 Frontend Application Architecture · fetched 2026-11-19 -->

# Frontend Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.test.tsx)
- [src/components/features/canvas-extensions/canvas-extensions-runtime.tsx](src/components/features/canvas-extensions/canvas-extensions-runtime.tsx)
- [src/hooks/use-app-title.test.tsx](src/hooks/use-app-title.test.tsx)
- [src/hooks/use-app-title.ts](src/hooks/use-app-title.ts)
- [src/routes/canvas-extension-page.tsx](src/routes/canvas-extension-page.tsx)
- [src/routes/root-layout.tsx](src/routes/root-layout.tsx)

</details>



The OpenHands frontend, known as **Agent Canvas**, is a React-based single-page application (SPA) built with **Vite** and **React Router 7** [src/routes/root-layout.tsx:1-7](). It serves as the primary interface for interacting with AI agents, managing workspaces, and orchestrating automated workflows. The application is designed to be highly portable, functioning as a standalone web app, an Electron desktop application, or an embedded library via the `@openhands/agent-canvas` package.

For details on the backend services the frontend communicates with, see [Conversation System](#7).

Sources: [src/routes/root-layout.tsx:1-7](), [src/routes.ts:1-50]()

---

## Architecture Overview

Agent Canvas acts as a thin client that translates user intent into actions executed by the **agent-server** and **automation backend**. It is responsible for UI rendering, event streaming visualization, and state management, but it does not execute agents or host LLM credentials directly.

### System Boundaries and Service Stack
The application operates within a three-service stack, often orchestrated via an **Ingress Proxy** that routes traffic based on path prefixes:
*   `/api/automation/*` → Automation Backend
*   `/api/*` → Agent Server (OpenHands or ACP)
*   `/*` → Frontend Static Assets

### Client Entry and Architecture Code Entity Mapping
This diagram bridges system entry points and runtime container components to their underlying code entities.

```mermaid
graph TD
    subgraph "Client Entry & Initialization"
        EC["src/entry.client.tsx"]
        PRV["AgentServerUIProviders [src/components/providers/agent-server-ui-providers.tsx]"]
        ROT["AgentServerUIRoot [src/components/providers/agent-server-ui-root.tsx]"]
    end

    subgraph "Layout & Routing Core"
        RL["MainAppContent [src/routes/root-layout.tsx]"]
        RR["HydratedRouter [src/routes.ts]"]
    end

    EC --> PRV
    PRV --> ROT
    ROT --> RR
    RR --> RL
```

Sources: [src/entry.client.tsx:1-53](), [src/components/providers/agent-server-ui-providers.tsx:62-145](), [src/components/providers/agent-server-ui-root.tsx:21-59](), [src/routes/root-layout.tsx:117-123](), [src/routes.ts:1-50]()

---

## Application Structure and Routing

The application uses file-based routing defined via React Router 7 (`src/routes.ts`), mapping paths to components such as home views, conversation panels, settings pages, and automations. Client entry is initialized in `src/entry.client.tsx`, which wraps the application in `AgentServerUIProviders` to supply global query clients, internationalization instances, and active backend contexts. Root layouts and boundaries are managed centrally in `src/routes/root-layout.tsx`.

For a comprehensive explanation of route structures, root guards in `root-layout.tsx`, layouts, and entry-point providers, see [Application Structure and Routing](#11.1).

Sources: [src/routes.ts:1-50](), [src/entry.client.tsx:1-53](), [src/routes/root-layout.tsx:84-115]()

---

## State Management

Agent Canvas employs a dual-state strategy separating server-side data from client-side UI state. Server state is managed via TanStack Query with pre-fetching capabilities, while client-side UI states, panel preferences, error messages, and active conversation models are maintained through Zustand stores (such as `useConversationStateStore`). Persistence patterns ensure layout choices and configurations survive session reloads.

For detailed documentation on Zustand stores, TanStack Query configuration, query keys, and persistence strategies, see [State Management](#11.2).

Sources: [src/hooks/use-app-title.test.tsx:7-8](), [src/stores/conversation-state-store.ts:1-41]()

---

## Sidebar and Navigation

The navigation infrastructure accommodates both desktop rail views and mobile drawer layouts through components like `Sidebar` and `SidebarMobileMenuBar`. It integrates onboarding checklists, command menus via `CommandMenu`, and dynamic settings navigation items that adapt to backend capabilities.

### Navigation and Shell Code Entity Mapping
This diagram maps high-level navigation features to their precise code implementations in the sidebar and shell layout.

```mermaid
graph LR
    subgraph "Shell & Sidebar Components"
        SB["Sidebar [src/components/features/sidebar/sidebar.tsx]"]
        MB["SidebarMobileMenuBar [src/components/features/sidebar/sidebar-mobile-menu-bar.tsx]"]
        RL["MainAppContent [src/routes/root-layout.tsx]"]
    end

    subgraph "Navigation Extensions"
        CM["CommandMenu [src/components/features/command-menu/command-menu.tsx]"]
        ER["CanvasExtensionPage [src/routes/canvas-extension-page.tsx]"]
    end

    RL --> SB
    RL --> MB
    SB --> CM
    ER --> CM
```

For full details on the sidebar structure, mobile drawers, onboarding checklists, and the `CommandMenu`, see [Sidebar and Navigation](#11.3).

Sources: [src/routes/root-layout.tsx:130-193](), [src/routes/canvas-extension-page.tsx:11-101]()

---

## Internationalization

Internationalization is powered by `i18next`, supporting multi-language bundles, translation key types (`I18nKey`), and available language definitions. Continuous integration workflows enforce translation completeness via automated validation scripts. Language synchronization is actively handled by hooks like `useSyncDocumentLanguage` inside the application root layout.

For details on i18next integration, translation structure, and CI validation rules, see [Internationalization](#11.4).

Sources: [src/routes/root-layout.tsx:8-10](), [src/routes/root-layout.tsx:147-152]()

---

## Theming and Styling

Styling is built on Tailwind CSS alongside HeroUI integrations, configurable color themes in `src/themes`, and scoped styles via `agent-server-ui-style-scope` for embedded deployments. Global styles and variable overrides are anchored by `AgentServerUIRoot`.

### Theming Code Entity Mapping
This diagram links styling configurations and root elements to their supporting code files.

```mermaid
graph TD
    subgraph "Provider & Styling Scope"
        ASU["AgentServerUIProviders [src/components/providers/agent-server-ui-providers.tsx]"]
        ASR["AgentServerUIRoot [src/components/providers/agent-server-ui-root.tsx]"]
        STS["AgentServerUIStyleScope [src/styles/agent-server-ui-style-scope.ts]"]
    end

    subgraph "Theme Definitions"
        CT["COLOR_THEMES [src/themes/color-themes.ts]"]
        UCT["useColorTheme [src/hooks/use-color-theme.ts]"]
    end

    ASU --> ASR
    ASR --> UCT
    UCT --> CT
    ASR --> STS
```

For details on Tailwind configuration, theme colors, HeroUI integration, and styling lint rules, see [Theming and Styling](#11.5).

Sources: [src/components/providers/agent-server-ui-providers.tsx:62-145](), [src/components/providers/agent-server-ui-root.tsx:21-59]()

---


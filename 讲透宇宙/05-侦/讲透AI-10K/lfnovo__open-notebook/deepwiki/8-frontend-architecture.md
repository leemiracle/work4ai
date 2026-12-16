<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 8 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md](docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md)
- [docs/assets/asset_list.png](docs/assets/asset_list.png)
- [docs/assets/hero.svg](docs/assets/hero.svg)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/vitest.config.ts](frontend/vitest.config.ts)

</details>



## Purpose and Scope

This page serves as a high-level overview of the Next.js 16 frontend architecture for Open Notebook. The frontend provides a responsive browser-based user interface built with React 19, Tailwind CSS, and TanStack Query, interacting directly with the FastAPI backend. 

As a parent page, this document summarizes core architectural layers and routes readers to detailed child pages for specific subsystems:
- For Next.js App Router structure, layouts, and proxying, see [Application Structure & Routing](#8.1)
- For Radix UI primitives, design tokens, and Markdown rendering, see [UI Components & Design System](#8.2)
- For multilingual localization, `i18next`, and date formatting, see [Internationalization System](#8.3)
- For TanStack Query caching and Zustand client stores, see [State Management & Data Fetching](#8.4)
- For real-time SSE streaming chat and scoped search, see [Chat & Search Interface](#8.5)
- For notebook organization, file uploads, and source management, see [Source & Notebook Management UI](#8.6)
- For Axios configuration, interceptors, and error handling, see [API Client Architecture](#8.7)
- For settings forms, credential dialogs, and transformation editors, see [Settings & Transformations UI](#8.8)

Sources: [frontend/package.json:15-62](), [frontend/AGENTS.md:1-36]()

---

## Technology Stack & Core Layers

The frontend stack leverages modern React 19 concurrent features and type-safe utilities. All styling complies with a strict design token contract defined in global CSS [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]().

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Next.js** | 16.3.8 | Framework with App Router and standalone Node server output |
| **React** | 19.3.0 | Component rendering engine |
| **TanStack Query** | 5.103.3 | Server state synchronization, caching, and cache invalidation |
| **Zustand** | 5.0.15 | Client state management (auth, theme) |
| **Axios** | 1.20.0 | HTTP client for REST requests (`apiClient`) |
| **Tailwind CSS** | 4.x | Utility-first styling via semantic tokens |
| **i18next** | 25.7.3 | Internationalization and multi-language support |

Sources: [frontend/package.json:15-62](), [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]()

---

## Architecture Overview

### Natural Language to Code Entity Mapping

The diagram below bridges natural language concepts of the frontend architecture to concrete code entities and file paths within the repository.

```mermaid
graph TB
    subgraph "Natural Language Space"
        LayoutSystem["App Layout & Navigation"]
        StateEngine["Server & Client State"]
        APIClient["HTTP Request Interceptor"]
        DesignTokens["Design Token System"]
    end

    subgraph "Code Entity Space"
        AppShell["src/components/layout/AppShell.tsx"]
        AppSidebar["src/components/layout/AppSidebar.tsx"]
        QueryHooks["src/lib/hooks/"]
        ZustandStores["src/lib/stores/"]
        AxiosClient["src/lib/api/client.ts"]
        GlobalCSS["src/app/globals.css"]
    end

    LayoutSystem --> AppShell
    LayoutSystem --> AppSidebar
    StateEngine --> QueryHooks
    StateEngine --> ZustandStores
    APIClient --> AxiosClient
    DesignTokens --> GlobalCSS
```

Sources: [frontend/AGENTS.md:1-36](), [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-20]()

---

## Subsystem Overviews and Child Pages

### 1. Application Structure & Routing
The application utilizes the Next.js App Router convention, separating routes into authentication groups `(auth)` and protected dashboard groups `(dashboard)`. Custom runtime configuration handles dynamic backend URL discovery, and `next.config.ts` rewrites proxy API requests to the FastAPI backend.
- For details, see [Application Structure & Routing](#8.1)

Sources: [frontend/AGENTS.md:1-36]()

### 2. UI Components & Design System
The UI relies on accessible Radix UI primitives styled via Tailwind CSS. Visual identity is strictly enforced through semantic tokens defined in `globals.css` [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-15](), ensuring consistent theming across light and dark modes without manual color twins.
- For details, see [UI Components & Design System](#8.2)

Sources: [docs/7-DEVELOPMENT/decisions/ADR-011-design-token-system.md:1-33]()

### 3. Internationalization System
Open Notebook supports extensive localization (14 locales) through `i18next`. Every user-facing string is routed through the translation function `t('section.key')`, backed by parity checks and integration with `date-fns` for locale-aware formatting.
- For details, see [Internationalization System](#8.3)

Sources: [frontend/AGENTS.md:14-14]()

### 4. State Management & Data Fetching
Server state is managed through TanStack Query hooks in `src/lib/hooks/`, featuring automatic cache invalidation and mutation toasts via Sonner. Client-side state (such as authentication and themes) is handled by persisted Zustand stores with strict SSR hydration guards.
- For details, see [State Management & Data Fetching](#8.4)

Sources: [frontend/AGENTS.md:16-28]()

### 5. Chat & Search Interface
Interactive chat panels utilize Server-Sent Events (SSE) for real-time token streaming (`useAsk`). Advanced buffering ensures safe parsing of JSON fragments, markdown rendering, and math typesetting via KaTeX.
- For details, see [Chat & Search Interface](#8.5)

Sources: [frontend/AGENTS.md:25-25]()

### 6. Source & Notebook Management UI
This subsystem manages hierarchical notes, source document ingestion wizards, file uploads with multipart boundary handling, and real-time status polling via hooks like `useSourceStatus`.
- For details, see [Source & Notebook Management UI](#8.6)

Sources: [frontend/AGENTS.md:18-26]()

### 7. API Client Architecture
All HTTP traffic flows through a single centralized Axios instance (`apiClient`), which automatically injects Bearer tokens retrieved from local storage and handles multipart serialization.
- For details, see [API Client Architecture](#8.7)

Sources: [frontend/AGENTS.md:16-18]()

### 8. Settings & Transformations UI
Provides user-facing configuration screens for provider credentials, model discovery, and prompt template playgrounds for custom AI transformations.
- For details, see [Settings & Transformations UI](#8.8)

Sources: [frontend/AGENTS.md:1-36]()

---

## Data Flow & Request Lifecycle

The following diagram illustrates how user interactions trigger data fetching and state updates across the client-server boundary.

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Component as "React Component"
    participant Hook as "TanStack Query Hook"
    participant Client as "apiClient (Axios)"
    participant API as "FastAPI Backend"

    User->>Component: "Trigger Action (e.g. Create Notebook)"
    Component->>Hook: "Invoke Mutation / Query"
    Hook->>Client: "HTTP POST /api/notebooks"
    Client->>API: "Send Request with Bearer Token"
    API-->>Client: "JSON Response"
    Client-->>Hook: "Return Typed Data"
    Hook->>Component: "Invalidate Cache & Update UI"
```

Sources: [frontend/AGENTS.md:16-17]()

---


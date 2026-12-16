<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 9 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-python/docs/make.bat](client-python/docs/make.bat)
- [client-python/pycti/__init__.py](client-python/pycti/__init__.py)
- [client-python/pycti/entities/opencti_audit.py](client-python/pycti/entities/opencti_audit.py)
- [client-python/pycti/entities/opencti_log.py](client-python/pycti/entities/opencti_log.py)
- [opencti-platform/opencti-front/package.json](opencti-platform/opencti-front/package.json)
- [opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json](opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json)
- [opencti-platform/opencti-front/src/app.tsx](opencti-platform/opencti-front/src/app.tsx)
- [opencti-platform/opencti-front/src/appRouterTransitions.test.tsx](opencti-platform/opencti-front/src/appRouterTransitions.test.tsx)
- [opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx](opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts)
- [opencti-platform/opencti-front/yarn.lock](opencti-platform/opencti-front/yarn.lock)
- [opencti-platform/opencti-graphql/package.json](opencti-platform/opencti-graphql/package.json)
- [opencti-platform/opencti-graphql/src/python/requirements.txt](opencti-platform/opencti-graphql/src/python/requirements.txt)
- [opencti-platform/opencti-graphql/yarn.lock](opencti-platform/opencti-graphql/yarn.lock)
- [opencti-worker/config.yml.sample](opencti-worker/config.yml.sample)
- [opencti-worker/requirements.txt](opencti-worker/requirements.txt)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a high-level overview of the OpenCTI frontend architecture. It covers the React-based client implementation, Relay GraphQL integration, UI component system, state management, and the design system migration. The frontend is responsible for rendering the user interface, managing client-side state, and interacting securely and efficiently with the backend GraphQL API.

For detailed technical insights into individual parts, this page links to child pages covering application structure and Relay [Application Structure and Relay](#9.1), the UI component system [UI Component System](#9.2), filtering and search [Filtering and Search](#9.3), AI features [AI Features and Integrations](#9.4), entity views and knowledge navigation [Entity Views and Knowledge Navigation](#9.5), graph visualization [Graph Visualization and Investigations](#9.6), dashboards and widgets [Dashboards and Widgets](#9.7), and the design system migration [Design System Migration (FDS) and Dynamic Forms](#9.8).

Sources: [opencti-platform/opencti-front/package.json:1-35]()

---

## Technology Stack and Application Structure

The OpenCTI frontend is organized as a modern Single Page Application (SPA) built with React. It employs Vite as the build and development server for fast iteration and efficient bundling. Relay is integrated as the core GraphQL client for declarative data fetching, enabling complex queries and cache consistency. Material-UI (MUI) and the Filigran Design System (FDS) are used extensively as the UI library, providing theming, layout, and accessible components, while React Router handles client-side routing.

Key architectural highlights include:
- **React** for component-based UI construction, lifecycle management, and declarative rendering [opencti-platform/opencti-front/package.json:99-105]().
- **Relay** environment providing a normalized GraphQL store, query/mutation handling, and subscription support [opencti-platform/opencti-front/package.json:116-125]().
- **Vite** build tool configured for environment variables, backend proxying, and plugin support including React and Relay [opencti-platform/opencti-front/vite.config.ts:1-91]().
- **Material-UI & Filigran Design System** themes with custom light and dark appearances, integrating a design system for consistent visual language [opencti-platform/opencti-front/package.json:44-56]().
- **Routing setup** in `App.tsx` manages authentication boundaries, navigation bars, and lazy-loaded routes for entity pages, dashboards, search, and settings [opencti-platform/opencti-front/src/app.tsx:1-38]().

Sources: [opencti-platform/opencti-front/package.json:39-136](), [opencti-platform/opencti-front/src/app.tsx:1-38]()

---

## Relay GraphQL Client Architecture

The frontend uses Relay for GraphQL data management, enabling declarative queries, normalized cache, and efficient updates.

### Relay Environment Overview

```mermaid
graph TB
    subgraph "React Application Layer"
        Frontend["front.tsx"] --> RelayProv["RelayEnvironmentProvider"]
    end

    subgraph "Relay Core"
        RelayProv --> RelayEnv["Relay Environment (environment.ts)"]
        RelayEnv --> Store["Normalized GraphQL Store"]
        RelayEnv --> Network["Network Layer"]
    end

    subgraph "Transport Layer"
        Network --> Fetch["GraphQL Fetch (Queries & Mutations)"]
        Network --> Subs["Subscriptions (aiBus / SSE)"]
    end

    Fetch --> BackendAPI["/graphql API"]
    Subs --> EventStream["/stream SSE"]
```

For details on the Relay environment and app routing, see [Application Structure and Relay](#9.1).

Sources: [opencti-platform/opencti-front/src/front.tsx:1-40](), [opencti-platform/opencti-front/src/app.tsx:1-38]()

---

## UI Component System and Theming

The UI is composed of a rich component library built on Material-UI and the Filigran Design System, with two primary themes: `ThemeLight` and `ThemeDark`. These themes define standardized colors, typography, spacing, and critical severity colors used throughout the app for consistent risk visualization.

For detailed component system documentation, see [UI Component System](#9.2). For details on migrating components to FDS, see [Design System Migration (FDS) and Dynamic Forms](#9.8).

Sources: [opencti-platform/opencti-front/package.json:44-56]()

---

## Frontend State Management and URL Synchronization

State management in OpenCTI's frontend primarily leverages React hooks combined with Relay's data store and local storage for UI parameters persistence. The utility modules handle converting complex UI state (like filters, pagination, sorting) into URL search parameters for shareable views and persistent browser local storage.

Sources: [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-40]()

---

## Filtering, Search, and AI Features

OpenCTI implements an advanced filtering engine centered around `FilterGroup` syntax, allowing composable, nested filters on entity properties. The search components integrate directly with Relay to efficiently refetch data on filter or text input changes, complemented by Natural Language Query (NLQ) search and the Ask Ariane AI subsystem.

For comprehensive coverage of filtering, search syntax, and AI-powered search, see [Filtering and Search](#9.3) and [AI Features and Integrations](#9.4).

Sources: [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-40]()

---

## Bridging Natural Language Concepts to Code Entities

### Diagram: Frontend Concept to Code Implementation Mapping

```mermaid
graph LR
    subgraph "Navigation & Layout"
        Nav["Navigation Bar"] --- LeftBar["src/private/components/nav/LeftBar.jsx"]
        Header["Top Bar & Search"] --- IndexRoot["src/private/Index.tsx"]
        SearchComp["Search Components"] --- Search["src/private/components/Search.tsx"]
    end

    subgraph "Theming & Styling"
        ThemeProvider["AppThemeProvider"] --- ThemeLight["ThemeLight.ts"]
        ThemeProvider --- ThemeDark["ThemeDark.ts"]
        ThemeProvider --- designSystem["designSystem Palette"]
    end

    subgraph "State Management & Routing"
        ListParams["ListParameters Utilities"] --- ListParamsFile["src/utils/ListParameters.js"]
        Routing["React Router"] --- AppTsx["src/app.tsx"]
    end

    subgraph "GraphQL & Data"
        RelayEnv["Relay Environment"] --- environmentTs["src/relay/environment.ts"]
        Queries["GraphQL Queries & Fragments"] --- SearchFragment["Search.tsx Fragments & Queries"]
    end

    subgraph "AI Features"
        AskAriane["Ask Ariane Chatbot"] --- AskBtn["AskArianeButton.tsx"]
        AskPanel["AskArianePanel.tsx"] --- AiBus["aiBus GraphQL Streams"]
        TextFieldAI["TextFieldAskAI"] --- TextFieldAskAIFile["TextFieldAskAI.tsx"]
        ResponseDialog["ResponseDialog.tsx"]
    end

    subgraph "Build & Dev Tools"
        ViteConfig["vite.config.ts"] --- FrontTsx["front.tsx"]
    end
```

Sources: [opencti-platform/opencti-front/src/app.tsx:1-38](), [opencti-platform/opencti-front/vite.config.ts:1-91]()

---

## Links to Child Pages

| Child Page | Description |
|------------|-------------|
| [Application Structure and Relay](#9.1) | React app setup, routing, Relay environment, i18n pipeline |
| [UI Component System](#9.2) | Component library, theming, navigation bars, data tables, drawers |
| [Filtering and Search](#9.3) | Filter syntax, search hooks, filter chips, stix-testers, NLQ search |
| [AI Features and Integrations](#9.4) | Ask Ariane chatbot, AI text field actions, streaming, backend integration |
| [Entity Views and Knowledge Navigation](#9.5) | Per-entity root/tab structures, overview/edit forms, panels |
| [Graph Visualization and Investigations](#9.6) | Graph components, parsers, toolbars, attack pattern matrices |
| [Dashboards and Widgets](#9.7) | Custom dashboards, widget configuration, public dashboards |
| [Design System Migration (FDS) and Dynamic Forms](#9.8) | FDS migration tooling, conformity checks, and dynamic form builder |

Sources: [opencti-platform/opencti-front/package.json:1-35]()

---


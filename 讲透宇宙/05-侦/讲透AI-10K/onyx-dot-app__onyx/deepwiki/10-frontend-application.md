<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 10 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/dhi-base-images/action.yml](.github/actions/dhi-base-images/action.yml)
- [.github/workflows/release-opal.yml](.github/workflows/release-opal.yml)
- [backend/Dockerfile](backend/Dockerfile)
- [backend/Dockerfile.model_server](backend/Dockerfile.model_server)
- [backend/onyx/server/features/build/sandbox/image/Dockerfile](backend/onyx/server/features/build/sandbox/image/Dockerfile)
- [backend/tests/integration/mock_services/mock_connector_server/Dockerfile](backend/tests/integration/mock_services/mock_connector_server/Dockerfile)
- [tools/loadtest/mock_llm/Dockerfile](tools/loadtest/mock_llm/Dockerfile)
- [web/Dockerfile](web/Dockerfile)
- [web/bun.lock](web/bun.lock)
- [web/jest.config.js](web/jest.config.js)
- [web/lib/opal/README.md](web/lib/opal/README.md)
- [web/lib/opal/package.json](web/lib/opal/package.json)
- [web/lib/opal/src/components/text/InlineMarkdown.test.ts](web/lib/opal/src/components/text/InlineMarkdown.test.ts)
- [web/lib/opal/src/components/text/InlineMarkdown.tsx](web/lib/opal/src/components/text/InlineMarkdown.tsx)
- [web/lib/opal/tsconfig.build.json](web/lib/opal/tsconfig.build.json)
- [web/lib/opal/tsdown.config.ts](web/lib/opal/tsdown.config.ts)
- [web/next.config.js](web/next.config.js)
- [web/package.json](web/package.json)
- [web/sentry.edge.config.ts](web/sentry.edge.config.ts)
- [web/sentry.server.config.ts](web/sentry.server.config.ts)
- [web/src/app/global-error.tsx](web/src/app/global-error.tsx)
- [web/src/instrumentation-client.ts](web/src/instrumentation-client.ts)

</details>



## Purpose and Scope

This page documents the Next.js frontend application that serves as Onyx's user interface. The frontend is a standalone React application built with Next.js 16 [web/package.json:74](), providing chat interfaces, administrative dashboards, and search functionality. For information about the backend API that this frontend communicates with, see [Backend Core Systems](#8). For deployment configuration including Docker Compose setup, see [Docker Compose Deployment](#2.1).

The frontend application is located in the `web/` directory and includes:
- Next.js application with React 19 and TypeScript [web/package.json:80, 133]().
- Server-Side Rendering (SSR) and static site generation capabilities.
- Custom theming system built on Tailwind CSS v4 [web/package.json:111, 132]().
- Real-time streaming via Server-Sent Events (SSE).
- Comprehensive monitoring via Sentry and PostHog [web/package.json:54, 79]().

---

## Application Structure and Configuration

The application uses Next.js 16.4.1 [web/package.json:74]() with several key configurations defined in `web/next.config.js` [web/next.config.js:1-110](). It uses the `standalone` output mode to generate a minimal production bundle suitable for containerized environments [web/next.config.js:13](). 

For a deep dive into scripts, workspaces, Sentry integration, analytics proxying, and layouts, see [Application Structure and Configuration](#10.1).

Title: "Application Configuration Architecture"
```mermaid
graph TB
    subgraph "Code Entities"
        NextConfig["next.config.js<br/>web/next.config.js"]
        PackageJson["package.json<br/>web/package.json"]
        SentryConfig["withSentryConfig<br/>web/next.config.js"]
        Rewrites["async rewrites()<br/>web/next.config.js"]
    end
    
    subgraph "System Names"
        StandaloneBuild["Standalone Production Bundle"]
        AnalyticsProxy["PostHog & API Proxying"]
        WorkspaceMonorepo["Workspace Monorepo Structure"]
    end
    
    PackageJson --> NextConfig
    NextConfig --> StandaloneBuild
    NextConfig --> SentryConfig
    Rewrites --> AnalyticsProxy
    PackageJson --> WorkspaceMonorepo
```

Sources: [web/next.config.js:1-110](), [web/package.json:1-141]()

---

## Styling and Theme System

Onyx utilizes a design-token-driven styling system built on Tailwind CSS v4 [web/package.json:111, 132]() and the internal `@onyx-ai/opal` component library [web/package.json:38](). The styling infrastructure provides consistent components, CSS variables, and layout primitives.

For details on `globals.css`, Tailwind configuration, design tokens, sidebar/layout CSS, and the Opal component library structure, see [Styling and Theme System](#10.2).

Title: "Styling and Component System Architecture"
```mermaid
graph TB
    subgraph "Code Entities"
        OpalPkg["@onyx-ai/opal<br/>web/lib/opal/package.json"]
        TailwindPreset["tailwind-preset.cjs<br/>web/lib/opal/tailwind-preset.cjs"]
        TsdownConfig["tsdown.config.ts<br/>web/lib/opal/tsdown.config.ts"]
    end
    
    subgraph "System Names"
        DesignTokens["Design Tokens & CSS Variables"]
        ComponentLibrary["Opal Component Library"]
        TailwindIntegration["Tailwind v4 Integration"]
    end
    
    OpalPkg --> ComponentLibrary
    TailwindPreset --> TailwindIntegration
    TsdownConfig --> DesignTokens
```

Sources: [web/lib/opal/package.json:1-125](), [web/lib/opal/tsdown.config.ts:1-1]()

---

## State Management

The application leverages `SWR` for server-side state synchronization and `Zustand` for client-side state management [web/package.json:97, 103](). Data fetching is organized around a centralized key registry.

For documentation on SWR hooks, `swr-keys`, context providers, `useFilters`, localStorage-backed preferences, and the LLM manager hierarchy, see [State Management](#10.3).

Sources: [web/package.json:97-103]()

---

## Type System and Data Models

The frontend maintains a robust TypeScript type system that mirrors backend domain models for safety and consistency [web/package.json:133](). 

For full reference of TypeScript interfaces covering users, permissions, connectors, credentials, chat messages, personas, and streaming models, see [Type System and Data Models](#10.4).

Sources: [web/package.json:133]()

---

## Internationalization

Onyx supports multi-language interfaces using `next-intl` [web/package.json:75](), enabling seamless translation across locales.

For details on the `next-intl` setup, locale catalogs (including English, Spanish, French, German, Portuguese, Japanese, Chinese, Korean, and Arabic), key parity tooling, and language switching mechanisms, see [Internationalization](#10.5).

Sources: [web/package.json:75](), [web/next.config.js:4-7]()

---

## Admin Console UI

The admin console provides administrative interfaces for configuring system settings, managing users, and monitoring platform usage.

For details on admin routes and sidebars, index settings, language models configuration, billing, SSO providers, query history, and usage analytics views, see [Admin Console UI](#10.6).

Sources: [web/next.config.js:140-195]()

---


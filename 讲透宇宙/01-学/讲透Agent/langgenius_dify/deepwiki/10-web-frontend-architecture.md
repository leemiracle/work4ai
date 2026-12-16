<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 10 Web Frontend Architecture · fetched 2026-11-13 -->

# Web Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/.env.example](web/.env.example)
- [web/__tests__/env.spec.ts](web/__tests__/env.spec.ts)
- [web/app/(commonLayout)/layout.tsx](web/app/(commonLayout)/layout.tsx)
- [web/app/account/(commonLayout)/layout.tsx](web/app/account/(commonLayout)/layout.tsx)
- [web/app/components/base/markdown-blocks/__tests__/form-default-name-characters.spec.tsx](web/app/components/base/markdown-blocks/__tests__/form-default-name-characters.spec.tsx)
- [web/app/components/base/markdown-blocks/__tests__/form-field-name-max-length.spec.tsx](web/app/components/base/markdown-blocks/__tests__/form-field-name-max-length.spec.tsx)
- [web/app/components/base/markdown-blocks/__tests__/form.spec.tsx](web/app/components/base/markdown-blocks/__tests__/form.spec.tsx)
- [web/app/components/base/markdown-blocks/form.tsx](web/app/components/base/markdown-blocks/form.tsx)
- [web/app/components/base/markdown/__tests__/streamdown-wrapper-form.spec.tsx](web/app/components/base/markdown/__tests__/streamdown-wrapper-form.spec.tsx)
- [web/app/components/base/markdown/streamdown-wrapper.tsx](web/app/components/base/markdown/streamdown-wrapper.tsx)
- [web/app/layout.tsx](web/app/layout.tsx)
- [web/config/index.ts](web/config/index.ts)
- [web/docker/entrypoint.sh](web/docker/entrypoint.sh)
- [web/env.ts](web/env.ts)

</details>



## Purpose and Scope

This page gives a high-level view of the Dify web frontend: its application shell, runtime configuration, and major UI areas. It is a parent page; detailed implementation guides are linked below. The root application layout composes shared providers around page content, while Docker startup exports frontend runtime settings before starting the web server. [web/app/layout.tsx:58-102](), [web/docker/entrypoint.sh:13-62]()

Sources: [web/app/layout.tsx:58-102](), [web/docker/entrypoint.sh:13-62]()

---

## Build System and Configuration Overview

The frontend’s standard container startup runs the Next.js web server; when `EXPERIMENTAL_ENABLE_VINEXT=true`, the entrypoint instead starts the Vinext server [web/docker/entrypoint.sh:58-62](). Public environment variables are declared and validated in `web/env.ts` using `@t3-oss/env-nextjs` [web/env.ts:2-8](), while `web/config/index.ts` exposes application-level constants such as `API_PREFIX`, `PUBLIC_API_PREFIX`, and `SOCKET_URL` [web/config/index.ts:14-28](). For build tooling, workspaces, testing, linting, and `dify-ui`, see [Frontend Build System and Configuration](#10.1).

**Natural-language concepts mapped to code entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Build["Frontend build and startup"]
        Config["Environment validation and configuration"]
    end
    subgraph "Code Entity Space"
        Entrypoint["web/docker/entrypoint.sh"]
        NextServer["/app/targets/next/web/server.js"]
        VinextServer["/app/targets/vinext/server.js"]
        EnvModule["web/env.ts createEnv clientSchema"]
        ConfigModule["web/config/index.ts API_PREFIX PUBLIC_API_PREFIX SOCKET_URL"]
    end
    Build --> Entrypoint
    Entrypoint --> NextServer
    Entrypoint --> VinextServer
    Config --> EnvModule
    Config --> ConfigModule
```

Sources: [web/docker/entrypoint.sh:58-62](), [web/env.ts:2-8](), [web/config/index.ts:14-28]()

---

## Application Shell and Core Runtime Providers

`RootLayout` sets document language and direction, configures theme handling, and nests providers for Jotai, URL state, query state and caching, i18n, notifications, system-feature bootstrapping, tooltips, and app access boundaries [web/app/layout.tsx:58-102](). The common console layout adds `ConsoleRuntimeProviders`, `ConsoleContextProviders`, `MainNavLayout`, and global mounts around its page content [web/app/(commonLayout)/layout.tsx:7-27]().

| Layer | Code entities | Role |
|---|---|---|
| Root shell | `RootLayout`, `JotaiProvider`, `ThemeProvider` | Establishes document-level and state-provider context. [web/app/layout.tsx:58-84]() |
| Query and localization | `QueryStateProvider`, `TanStackQueryProvider`, `HydrationBoundary`, `I18nServerProvider` | Wraps query state, hydrated data, and i18n context. [web/app/layout.tsx:88-101]() |
| Console layout | `ConsoleRuntimeProviders`, `ConsoleContextProviders`, `MainNavLayout` | Wraps common console pages and mounts shared console UI. [web/app/(commonLayout)/layout.tsx:14-24]() |

**Natural-language concepts mapped to code entities**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Shell["Application shell"]
        Console["Console page layout"]
        Notices["Global notifications and access boundaries"]
    end
    subgraph "Code Entity Space"
        Root["RootLayout web/app/layout.tsx"]
        State["JotaiProvider QueryStateProvider TanStackQueryProvider"]
        Locale["I18nServerProvider"]
        Common["Layout web/app/(commonLayout)/layout.tsx"]
        Nav["MainNavLayout CommonLayoutGlobalMounts"]
        Toast["AppToaster AppAccessBoundary"]
    end
    Shell --> Root
    Root --> State
    Root --> Locale
    Console --> Common
    Common --> Nav
    Notices --> Toast
```

Sources: [web/app/layout.tsx:58-102](), [web/app/(commonLayout)/layout.tsx:7-27]()

---

## Environment Variables and Runtime Configuration

`web/.env.example` documents frontend endpoints and runtime options, including console and public API prefixes, socket URL, and feature gates [web/env.ts:8-16](). `web/env.ts` defines a Zod-backed client schema, and the root layout applies `getDatasetMap()` to the HTML element so runtime settings can be made available through document attributes [web/app/layout.tsx:58-78](). The Docker entrypoint maps deployment variables to `NEXT_PUBLIC_*` values before starting the server [web/docker/entrypoint.sh:15-23]().

| Configuration concern | Example code symbols |
|---|---|
| Console and public API origins | `NEXT_PUBLIC_API_PREFIX`, `NEXT_PUBLIC_PUBLIC_API_PREFIX`, `API_PREFIX`, `PUBLIC_API_PREFIX`. [web/.env.example:5-15](), [web/config/index.ts:14-21]() |
| Runtime feature gates | `NEXT_PUBLIC_ENABLE_AGENT_V2`, `NEXT_PUBLIC_ENABLE_HITL_IM`. [web/.env.example:107-120]() |
| Browser runtime attributes | `getDatasetMap()`, `datasetMap` on `<html>`. [web/app/layout.tsx:58-78]() |
| Container-time mapping | `CONSOLE_API_URL`, `APP_API_URL`, and exported public prefixes. [web/docker/entrypoint.sh:15-23]() |

For the full environment mapping and build configuration, see [Frontend Build System and Configuration](#10.1). [web/env.ts:8-16](), [web/docker/entrypoint.sh:15-23]()

Sources: [web/.env.example:1-27](), [web/env.ts:8-16](), [web/app/layout.tsx:58-78](), [web/docker/entrypoint.sh:15-23]()

---

## Core Functional Subsystems

The frontend brings together user-facing application experiences and shared runtime infrastructure. Chat rendering, including streamed Markdown and interactive Markdown forms, is one example of a UI component using shared chat context and `dify-ui` controls [web/app/components/base/markdown/streamdown-wrapper.tsx:38-48](), [web/app/components/base/markdown-blocks/form.tsx:1-19](). The workflow editor, app console, Agent V2, deployments, and data services are separate areas whose implementation details are covered by the child pages.

| Subsystem | Scope |
|---|---|
| Chat interface | Chat components, embedded chat, message interactions, and rendering. See [Chat Interface and Message Interactions](#10.2). [web/app/components/base/markdown/streamdown-wrapper.tsx:38-48]() |
| Workflow canvas | Workflow editing and node UI. See [Workflow Canvas and Node UI Components](#10.3). |
| Internationalization | Locale structure and translation synchronization. See [Internationalization (i18n) and Content Sync](#10.4). |
| Agent V2 | Roster, composer, and detail views. See [Agent V2 Frontend — Roster, Composer, and Detail Views](#10.5). |
| Deployments | Releases, environments, and access control. See [Deployments Feature — Releases, Environments, and Access Control](#10.6). |
| App console | App lists, configuration, logs, and navigation. See [App Console UI — Lists, Configuration, Logs and Navigation](#10.7). |
| Frontend data layer | Fetching, SSE, shared hooks, and web-app context. See [Frontend Data Layer — Services, Fetching and Shared Hooks](#10.8). |

Sources: [web/app/components/base/markdown/streamdown-wrapper.tsx:38-48](), [web/app/components/base/markdown-blocks/form.tsx:1-19]()

---

## Markdown Rendering as a UI Example

`StreamdownWrapper` configures Markdown rendering and dynamically loads `MarkdownForm` and `CodeBlock` without server-side rendering [web/app/components/base/markdown/streamdown-wrapper.tsx:38-48](). Its sanitization schema explicitly allows selected form-related tags and attributes; `MarkdownForm` uses chat context and `dify-ui` controls to render interactive fields [web/app/components/base/markdown/streamdown-wrapper.tsx:62-79](), [web/app/components/base/markdown-blocks/form.tsx:1-19](). This is a focused example of how rendering, safety constraints, shared UI primitives, and chat behavior meet in the frontend.

For chat and message interaction details, see [Chat Interface and Message Interactions](#10.2). [web/app/components/base/markdown/streamdown-wrapper.tsx:38-48](), [web/app/components/base/markdown-blocks/form.tsx:185-203]()

Sources: [web/app/components/base/markdown/streamdown-wrapper.tsx:38-79](), [web/app/components/base/markdown/streamdown-wrapper.tsx:100-161](), [web/app/components/base/markdown-blocks/form.tsx:1-19](), [web/app/components/base/markdown-blocks/form.tsx:185-203]()

---

## Child Pages

Use the child pages for detailed implementation and subsystem-specific behavior. [web/app/layout.tsx:58-102]()

- [Frontend Build System and Configuration](#10.1) — Next.js/Vite configuration, pnpm workspaces, Vitest setup, environment mapping, lint pipeline, and `dify-ui`.
- [Chat Interface and Message Interactions](#10.2) — Chat UI, embedded chatbot, input, Markdown/Mermaid rendering, feedback, and audio.
- [Workflow Canvas and Node UI Components](#10.3) — Canvas interactions, node panels, variable pickers, validation, and collaboration.
- [Internationalization (i18n) and Content Sync](#10.4) — Locale organization, key parity, and translation synchronization.
- [Agent V2 Frontend — Roster, Composer, and Detail Views](#10.5) — Agent roster, composer, detail sections, and draft/published state.
- [Deployments Feature — Releases, Environments, and Access Control](#10.6) — Releases, deployments, access channels, and permission policies.
- [App Console UI — Lists, Configuration, Logs and Navigation](#10.7) — App lists, configuration, logs, navigation, and command palette.
- [Frontend Data Layer — Services, Fetching and Shared Hooks](#10.8) — Fetch wrapper, SSE, query hooks, context/auth, upload hooks, and embed scripts.

Sources: [web/app/layout.tsx:58-102]()

---


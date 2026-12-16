<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · page 4 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin/app/entry.client.tsx](apps/admin/app/entry.client.tsx)
- [apps/live/src/services/api.service.ts](apps/live/src/services/api.service.ts)
- [apps/space/app/entry.client.tsx](apps/space/app/entry.client.tsx)
- [apps/web/app/entry.client.tsx](apps/web/app/entry.client.tsx)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/app/provider.tsx](apps/web/app/provider.tsx)
- [apps/web/app/root.tsx](apps/web/app/root.tsx)
- [packages/services/src/api.service.ts](packages/services/src/api.service.ts)
- [packages/services/src/helpers/index.ts](packages/services/src/helpers/index.ts)
- [packages/services/src/helpers/url.test.ts](packages/services/src/helpers/url.test.ts)
- [packages/services/src/helpers/url.ts](packages/services/src/helpers/url.ts)
- [packages/services/src/index.ts](packages/services/src/index.ts)

</details>



This document provides a high-level overview of Plane's frontend architecture, covering the three main frontend applications (`web`, `admin`, `space`), their bootstrapping mechanisms, shared API services, and the overarching design patterns. The architecture follows a monorepo structure built on React Router 7, Vite, and modular TypeScript packages.

For detailed information, refer to the child pages:
- Technology Stack: See [Technology Stack](#4.1)
- Application Structure: See [Application Structure](#4.2)
- Common UI Components: See [Common UI Components](#4.3)
- Issue Management UI: See [Issue Management UI](#4.4)
- Project and Workspace UI: See [Project and Workspace UI](#4.5)
- Cycles and Modules UI: See [Cycles and Modules UI](#4.6)
- Admin (God Mode) Console: See [Admin (God Mode) Console](#4.7)

---

## Application Bootstrapping and Layout Architecture

The frontend applications (`web`, `admin`, and `space`) use React Router 7 for routing and client-side hydration. The root entry point `apps/web/app/root.tsx` defines the document skeleton, SEO metadata, theme handling via `ThemeProvider`, and fallback states (`HydrateFallback`, `ErrorBoundary`) [apps/web/app/root.tsx:56-138](). 

Beneath the root level, pathless layout routes such as `AppShellLayout` in `apps/web/app/layout.tsx` inject global middleware (e.g., canonical trailing slash enforcement) and mount the `AppProvider` container [apps/web/app/layout.tsx:15-37]().

**Diagram: Application Initialization Flow (Natural Language Space to Code Entity Space)**

```mermaid
graph TD
    RootRoute[""Root Layout"<br/>apps/web/app/root.tsx"] --> ClientEntry[""Client Entry"<br/>apps/web/app/entry.client.tsx"]
    ClientEntry --> InitI18n[""i18n Initialization"<br/>initPromise"]
    InitI18n --> Hydrate[""Hydrate Router"<br/>hydrateRoot"]
    Hydrate --> AppShell[""App Shell Layout"<br/>apps/web/app/layout.tsx"]
    AppShell --> Middleware[""Trailing Slash Middleware"<br/>trailingSlashRedirectMiddleware"]
    Middleware --> Provider[""App Provider"<br/>apps/web/app/provider.tsx"]
    Provider --> Store[""Store Provider"<br/>StoreProvider"]
    Provider --> Translation[""Translation Provider"<br/>TranslationProvider"]
    Provider --> Instances[""Instance Wrapper"<br/>InstanceWrapper"]
```

**Sources:** [apps/web/app/root.tsx:56-138](), [apps/web/app/layout.tsx:15-37](), [apps/web/app/provider.tsx:33-56](), [apps/web/app/entry.client.tsx:7-50]()

---

## State Management and Service Architecture

Frontend applications communicate with the Django backend through shared service abstractions located in `@plane/services`. The foundational base class `APIService` (defined in `packages/services/src/api.service.ts`) configures axios instances with credentials and automatic URL sanitization [packages/services/src/api.service.ts:15-42](). 

Request URLs pass through normalization helpers (`normalizeAPIRequestURL` and `ensureAPITrailingSlash` in `packages/services/src/helpers/url.ts`) to ensure compatibility with Django's trailing-slash routing expectations while preserving signed object storage URLs [packages/services/src/helpers/url.ts:22-53]().

**Diagram: API Service and Request Pipeline**

```mermaid
graph LR
    ClientCode[""API Client Class"<br/>APIService"] --> Axios[""Axios Instance"<br/>axiosInstance"]
    Axios --> Interceptor[""Request Interceptor"<br/>axiosInstance.interceptors.request"]
    Interceptor --> Normalizer[""URL Normalizer"<br/>normalizeAPIRequestURL"]
    Normalizer --> Slasher[""Trailing Slash Helper"<br/>ensureAPITrailingSlash"]
    Slasher --> Backend[""Django Backend API Endpoint""]
```

**Sources:** [packages/services/src/api.service.ts:15-42](), [packages/services/src/helpers/url.ts:22-53]()

---

## Frontend Applications Overview

Plane's frontend codebase partitions user experiences across three distinct applications:
1. **Web Application (`apps/web`)**: The primary project management workspace. It features full work item tracking, cycles, modules, intake workflows, views, and integrated rich-text collaboration. For details on its internal routing and layouts, see [Application Structure](#4.2); for issue-specific UI components, see [Issue Management UI](#4.4).
2. **Admin Application (`apps/admin`)**: A dedicated interface for system administrators ("God Mode") managing instance configuration, authentication providers, and workspace settings. For details, see [Admin (God Mode) Console](#4.7).
3. **Space Application (`apps/space`)**: A lightweight, public-facing viewer for project documentation and read-only issue boards.

For deep dives into the underlying technologies such as React 19, React Router 7, Vite, and MobX, consult [Technology Stack](#4.1).

**Sources:** [apps/web/app/layout.tsx:28-38](), [apps/web/app/provider.tsx:33-56]()

---


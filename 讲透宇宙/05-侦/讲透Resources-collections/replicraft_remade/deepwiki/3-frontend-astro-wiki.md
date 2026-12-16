<!-- source: DeepWiki mcp.deepwiki.com · repo replicraft/remade · page 3 Frontend (Astro Wiki) · fetched 2026-11-16 -->

# Frontend (Astro Wiki)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx](apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx)
- [apps/frontend/remade-wiki/src/layouts/Layout.astro](apps/frontend/remade-wiki/src/layouts/Layout.astro)
- [apps/frontend/remade-wiki/src/pages/index.astro](apps/frontend/remade-wiki/src/pages/index.astro)
- [apps/frontend/remade-wiki/src/pages/software/[slug].astro](apps/frontend/remade-wiki/src/pages/software/[slug].astro)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/PROJECT_REQUESTS.md](docs/PROJECT_REQUESTS.md)

</details>



## Purpose and Scope

The Remade frontend (`apps/frontend/remade-wiki`) is a statically generated site built with [Astro](https://astro.build/) that serves the community-curated software reimplementation catalog. It combines static HTML generation for optimal performance and SEO with selective client-side React islands for interactive features such as directory searching, filtering, authentication state management, and request activity tracking. Styling is managed via Tailwind utility classes governed by strict brand tokens defined in `docs/DESIGN.md`. 

This page provides a high-level overview of the Astro frontend architecture. For comprehensive details, refer to the respective child pages linked below.

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77`](), [`docs/DESIGN.md:1-32`](), [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`]()

---

### Frontend Architecture Overview

```mermaid
graph TD
    sub-topic-root["Frontend Architecture"]
    layout["Layout.astro"]
    header["Header.tsx"]
    auth-menu["AuthMenu.tsx"]
    pages["Astro Pages (index.astro, [slug].astro)"]
    comp-pages["React Page Components (HomePage.tsx, SoftwarePage.tsx)"]
    store["Request Activity Store (request-activity-store.ts)"]

    sub-topic-root --> layout
    layout --> header
    header --> auth-menu
    sub-topic-root --> pages
    pages --> comp-pages
    comp-pages --> store
```
*Figure 3.1: High-level relationship between Astro layout wrappers, server-rendered routes, static content loading, and client-side React components.*

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77`](), [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`](), [`apps/frontend/remade-wiki/src/pages/software/[slug].astro:1-34`]()

---

## 3.1 Pages, Routing and Layout

Astro handles static routing and document generation. The core document shell is encapsulated in `Layout.astro`, establishing metadata, open graph tags, responsive viewports, skip links, and global stylesheet imports. The application maps routes like `/`, `/explore`, `/software/[slug]`, `/projects`, `/tools`, `/suites`, `/authors`, `/vendor`, and `/requests` directly from the file system. Client-side enhancements such as Pagefind search integration and keyboard shortcuts (e.g., `Cmd+K` or `Ctrl+K`) are injected into the global layout script block.

For detailed routing maps, layout configurations, and search setups, see [Pages, Routing and Layout](#3.1).

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:1-97`](), [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`](), [`apps/frontend/remade-wiki/src/pages/software/[slug].astro:1-34`]()

---

## 3.2 Catalog UI Components

The catalog UI is partitioned into specialized page wrappers (`ProjectPage`, `ToolPage`, `SuitePage`, `SoftwarePage`, `AuthorPage`, and `VendorPage`) and modular UI building blocks (`EntryCard`, `RequestCard`, `DirectoryCard`). Components adhere to strict design specifications regarding typography, summaries, layout spacing, screenshots, status badges, and pagination controls. Unbounded directory lists leverage progressive enhancement to render full static content without JavaScript while hydrating interactive paginated views dynamically.

For detailed component breakdown, layout rules, and card specifications, see [Catalog UI Components](#3.2).

Sources: [`docs/DESIGN.md:29-55`](), [`docs/PROJECT_REQUESTS.md:1-40`]()

---

## 3.3 Directory, Search and Filtering

Directory building logic (`directory.ts`, `explore.ts`, `browse.ts`) normalizes raw YAML catalog records into searchable, filterable items. Visitors can filter records by category, programming language, platform, or search queries. Pagination defaults to 24 items per page. The search system supports instant client-side querying and query parameter synchronization. Additionally, request draft storage and validation utilities manage unfulfilled software proposals.

For full exploration logic, normalization rules, and filtering options, see [Directory, Search and Filtering](#3.3).

Sources: [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`](), [`docs/PROJECT_REQUESTS.md:13-17`]()

---

## 3.4 Request Activity and Auth UI

Client-side authentication is managed through a lightweight reactive store working alongside components like `AuthMenu`, `AuthProvider`, and `UserDropdown`. Visitors can upvote software requests or toggle builder engagement indicators (`I’m building this`). Request activity relies on bulk fetching endpoints (`/api/v1/requests/activity`) with fallback retries, ensuring that anonymous or failed requests degrade gracefully without breaking static site functionality.

For comprehensive auth flows, store state implementation, and engagement contracts, see [Request Activity and Auth UI](#3.4).

Sources: [`docs/DESIGN.md:33-35`](), [`docs/PROJECT_REQUESTS.md:39-50`](), [`apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx:1-100`]()

---

## 3.5 Legal Pages and Disclaimers

Legal publication validation (`legal.ts`) governs dynamic route generation for terms of service, privacy policies, and project disclaimers via `[legal].astro` routes. Development-only legal previews use the `AgreementPreview` component to render compliance texts and disclaimers safely during local iterations.

For complete schema requirements, content specifications, and validation rules, see [Legal Pages and Disclaimers](#3.5).

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:75`]()

---


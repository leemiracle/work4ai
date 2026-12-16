<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 8 Web Dashboard · fetched 2026-11-22 -->

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js](src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js)
- [src/app/(dashboard)/dashboard/profile/page.js](src/app/(dashboard)/dashboard/profile/page.js)
- [src/app/api/auth/login/route.js](src/app/api/auth/login/route.js)
- [src/app/api/settings/route.js](src/app/api/settings/route.js)
- [src/app/api/usage/providers/route.js](src/app/api/usage/providers/route.js)
- [src/app/api/usage/request-details/route.js](src/app/api/usage/request-details/route.js)
- [src/app/login/page.js](src/app/login/page.js)
- [src/lib/localDb.js](src/lib/localDb.js)
- [src/lib/requestDetailsDb.js](src/lib/requestDetailsDb.js)
- [src/shared/components/Header.js](src/shared/components/Header.js)
- [src/shared/components/Sidebar.js](src/shared/components/Sidebar.js)

</details>



## Purpose and Scope

The 9Router web dashboard is a browser-based interface for navigating management pages, configuring settings, and viewing system status. The provided code shows shared navigation in `Sidebar` and `Header`, page-specific controls in `EndpointPageClient` and `ProfilePage`, and API routes that read or update settings and usage data. [src/shared/components/Sidebar.js:20-42](), [src/shared/components/Header.js:18-20](), [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js:22-44](), [src/app/(dashboard)/dashboard/profile/page.js:22-45](), [src/app/api/settings/route.js:17-38](), [src/app/api/usage/request-details/route.js:8-21]()

This is a parent page: it outlines how dashboard areas fit together and links to child pages for implementation details. The compatibility module `src/lib/localDb.js` re-exports database operations, including settings, provider connections, combos, aliases, and database import/export. [src/lib/localDb.js:1-21]()

Sources: [src/shared/components/Sidebar.js:20-42](), [src/shared/components/Header.js:18-20](), [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js:22-44](), [src/app/(dashboard)/dashboard/profile/page.js:22-45](), [src/app/api/settings/route.js:17-38](), [src/app/api/usage/request-details/route.js:8-21](), [src/lib/localDb.js:1-21]()

## Dashboard Architecture & Layout

The dashboard’s shared navigation is centered on `Sidebar` and `Header`. The sidebar links to endpoint/key configuration, providers, combos, usage, quota, token saver, CLI tools, developer tools, proxy pools, skills, and media-provider pages. `Header` derives page titles and breadcrumbs from the current pathname, including provider and media-provider details. [src/shared/components/Sidebar.js:15-42](), [src/shared/components/Header.js:18-79]()

Dashboard pages use different interfaces for their tasks: `EndpointPageClient` manages API-key and tunnel-related UI state, while `ProfilePage` loads settings and presents preference and configuration controls. The settings API provides the shared persistence boundary for settings reads and updates. [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js:22-44](), [src/app/(dashboard)/dashboard/profile/page.js:22-45](), [src/app/api/settings/route.js:17-38]()

**Diagram: Dashboard Navigation and Settings Code Map**

```mermaid
graph TD
    User["Dashboard user"] --> Sidebar["Sidebar"]
    User --> Header["Header"]
    Sidebar --> Endpoint["Endpoint and key page"]
    Sidebar --> Providers["Providers page"]
    Sidebar --> Combos["Combos page"]
    Sidebar --> Usage["Usage page"]
    Sidebar --> Settings["Profile settings page"]
    Endpoint --> EndpointClient["EndpointPageClient"]
    Settings --> ProfilePage["ProfilePage"]
    ProfilePage --> SettingsApi["GET and PATCH /api/settings"]
    SettingsApi --> LocalDb["src/lib/localDb.js"]
    LocalDb --> DbIndex["src/lib/db/index.js"]
    Header --> PageInfo["getPageInfo"]

    subgraph NaturalLanguageSpace["Natural language space"]
        Manage["Navigate dashboard and manage settings"]
    end

    subgraph CodeEntitySpace["Code entity space"]
        Sidebar
        Header
        EndpointClient
        ProfilePage
        SettingsApi
        LocalDb
        DbIndex
        PageInfo
    end

    Manage --> Sidebar
    Manage --> Header
    Manage --> EndpointClient
    Manage --> ProfilePage
    Sidebar -.->|"src/shared/components/Sidebar.js"| Sidebar
    Header -.->|"src/shared/components/Header.js"| Header
    EndpointClient -.->|"src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js"| EndpointClient
    ProfilePage -.->|"src/app/(dashboard)/dashboard/profile/page.js"| ProfilePage
    SettingsApi -.->|"src/app/api/settings/route.js"| SettingsApi
    LocalDb -.->|"src/lib/localDb.js"| LocalDb
```

Sources: [src/shared/components/Sidebar.js:15-42](), [src/shared/components/Header.js:18-20](), [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js:22-44](), [src/app/(dashboard)/dashboard/profile/page.js:22-45](), [src/app/api/settings/route.js:17-38](), [src/lib/localDb.js:1-21]()

## Core Management Workflows

Dashboard sections divide management work by task. Provider connections and model/combo configuration have dedicated navigation entries; usage and quota have separate entries; and system-oriented pages include proxy pools and skills. Refer to the child pages below for details about each area. [src/shared/components/Sidebar.js:20-40]()

Settings and endpoint controls connect browser workflows to API routes. `ProfilePage` fetches `/api/settings` and submits updates with `PATCH`; `EndpointPageClient` initializes its data and settings on load. Usage request details are fetched through `/api/usage/request-details`, which accepts paging and filters and redacts conversation payload fields from the returned details. [src/app/(dashboard)/dashboard/profile/page.js:90-131](), [src/app/(dashboard)/dashboard/profile/page.js:133-161](), [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js:102-105](), [src/app/api/usage/request-details/route.js:8-21](), [src/app/api/usage/request-details/route.js:49-66]()

**Diagram: Dashboard Task Areas and Supporting Code**

```mermaid
graph LR
    User["Dashboard user"] --> ProviderTask["Manage provider connections"]
    User --> ModelTask["Manage models and combos"]
    User --> UsageTask["Review usage and request details"]
    User --> SettingsTask["Configure settings"]
    User --> EndpointTask["Manage endpoint and access keys"]
    ProviderTask --> ProviderNav["Sidebar Providers item"]
    ModelTask --> ComboNav["Sidebar Combo item"]
    UsageTask --> UsageNav["Sidebar Usage item"]
    UsageTask --> DetailsApi["GET /api/usage/request-details"]
    SettingsTask --> ProfilePage["ProfilePage"]
    ProfilePage --> SettingsApi["GET and PATCH /api/settings"]
    EndpointTask --> EndpointClient["EndpointPageClient"]

    subgraph NaturalLanguageSpace["Natural language space"]
        Tasks["Manage providers, models, usage, settings, and endpoint access"]
    end

    subgraph CodeEntitySpace["Code entity space"]
        ProviderNav
        ComboNav
        UsageNav
        DetailsApi
        ProfilePage
        SettingsApi
        EndpointClient
    end

    Tasks --> ProviderNav
    Tasks --> ComboNav
    Tasks --> UsageNav
    Tasks --> DetailsApi
    Tasks --> ProfilePage
    Tasks --> EndpointClient
    ProviderNav -.->|"src/shared/components/Sidebar.js"| ProviderNav
    ComboNav -.->|"src/shared/components/Sidebar.js"| ComboNav
    UsageNav -.->|"src/shared/components/Sidebar.js"| UsageNav
    DetailsApi -.->|"src/app/api/usage/request-details/route.js"| DetailsApi
    ProfilePage -.->|"src/app/(dashboard)/dashboard/profile/page.js"| ProfilePage
    SettingsApi -.->|"src/app/api/settings/route.js"| SettingsApi
    EndpointClient -.->|"src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js"| EndpointClient
```

Sources: [src/shared/components/Sidebar.js:20-40](), [src/app/(dashboard)/dashboard/profile/page.js:90-161](), [src/app/(dashboard)/dashboard/endpoint/EndpointPageClient.js:102-105](), [src/app/api/settings/route.js:17-38](), [src/app/api/usage/request-details/route.js:8-21](), [src/app/api/usage/request-details/route.js:49-66]()

## Child Pages

- **[Dashboard Overview](#8.1)** — Dashboard navigation, layout, shared components, and stores. `Sidebar` defines the primary navigation entries, while `Header` maps paths to page titles and breadcrumbs. [src/shared/components/Sidebar.js:15-42](), [src/shared/components/Header.js:18-79]()
- **[Provider Management](#8.2)** — Provider connections, CRUD workflows, bulk import, priorities, and proxy binding.
- **[Connection Testing & Validation](#8.3)** — Individual and batch connection testing and status indicators.
- **[Model & Combo Management](#8.4)** — Model aliases, custom models, combos/fusion, and passthrough handling. The database shim re-exports combo and model-alias operations. [src/lib/localDb.js:14-17]()
- **[Usage Statistics & Monitoring](#8.5)** — Usage views, quota tables, topology, live updates, charts, and export. The request-details route supports paging and filters and redacts request and response payloads. [src/app/api/usage/request-details/route.js:5-21](), [src/app/api/usage/request-details/route.js:49-66]()
- **[Settings & Configuration](#8.6)** — Settings page, fallback strategies, proxy configuration, and database import/export. `ProfilePage` exposes settings and proxy-related state; `/api/settings` handles settings reads and updates. [src/app/(dashboard)/dashboard/profile/page.js:22-45](), [src/app/api/settings/route.js:17-38]()
- **[MITM Proxy Control](#8.7)** — MITM server management, certificate trust, and per-tool DNS configuration.
- **[Agent Skills](#8.8)** — Skills dashboard, `SKILL.md` system, and capability skills. The sidebar links to `/dashboard/skills`. [src/shared/components/Sidebar.js:37-40]()
- **[CLI Tools Configuration](#8.9)** — Per-tool configuration cards, endpoint presets, API-key selection, and settings-writing routes. The sidebar links to `/dashboard/cli-tools`. [src/shared/components/Sidebar.js:20-30]()
- **[Proxy Pools](#8.10)** — Named proxy pools, connection binding, rotation, `strictProxy`, and relay-worker deployment. The sidebar links to `/dashboard/proxy-pools`. [src/shared/components/Sidebar.js:37-40]()
- **[Developer Tools](#8.11)** — Translator Debug, Console Log viewer, and built-in chat interface. The sidebar includes Console Log and Translator navigation entries. [src/shared/components/Sidebar.js:32-35]()
- **[Token Saver & PXPipe Dashboard](#8.12)** — Token Saver dashboard, Headroom process APIs, and PXPipe stats. The sidebar includes Token Saver navigation. [src/shared/components/Sidebar.js:20-30]()
- **[Media Providers Dashboard](#8.13)** — Per-kind media-provider pages, connection/model cards, and examples. The sidebar defines visible media kinds and combines web search and fetch under one navigation item. [src/shared/components/Sidebar.js:15-18]()

Sources: [src/shared/components/Sidebar.js:15-42](), [src/shared/components/Header.js:18-79](), [src/lib/localDb.js:14-17](), [src/app/(dashboard)/dashboard/profile/page.js:22-45](), [src/app/api/settings/route.js:17-38](), [src/app/api/usage/request-details/route.js:5-21](), [src/app/api/usage/request-details/route.js:49-66]()

---


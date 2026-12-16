<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 8 Web Application · fetched 2026-11-13 -->

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/OrganizationDropdownMenu/OrganizationDropdownMenu.stories.tsx](web/src/components/OrganizationDropdownMenu/OrganizationDropdownMenu.stories.tsx)
- [web/src/components/OrganizationDropdownMenu/OrganizationDropdownMenu.tsx](web/src/components/OrganizationDropdownMenu/OrganizationDropdownMenu.tsx)
- [web/src/components/ProjectDropdownMenu/ProjectDropdownMenu.stories.tsx](web/src/components/ProjectDropdownMenu/ProjectDropdownMenu.stories.tsx)
- [web/src/components/ProjectDropdownMenu/ProjectDropdownMenu.tsx](web/src/components/ProjectDropdownMenu/ProjectDropdownMenu.tsx)
- [web/src/components/design-system/ControlledDropdownMenu/ControlledDropdownMenu.tsx](web/src/components/design-system/ControlledDropdownMenu/ControlledDropdownMenu.tsx)
- [web/src/components/layouts/app-layout/hooks/useFilteredNavigation.ts](web/src/components/layouts/app-layout/hooks/useFilteredNavigation.ts)
- [web/src/components/layouts/app-layout/utils/navigationFilters.clienttest.ts](web/src/components/layouts/app-layout/utils/navigationFilters.clienttest.ts)
- [web/src/components/layouts/app-layout/utils/navigationFilters.ts](web/src/components/layouts/app-layout/utils/navigationFilters.ts)
- [web/src/components/layouts/app-layout/utils/navigationFilters.types.ts](web/src/components/layouts/app-layout/utils/navigationFilters.types.ts)
- [web/src/components/layouts/app-layout/variants/AuthenticatedLayout.tsx](web/src/components/layouts/app-layout/variants/AuthenticatedLayout.tsx)
- [web/src/components/layouts/breadcrumb.tsx](web/src/components/layouts/breadcrumb.tsx)
- [web/src/components/layouts/routes.tsx](web/src/components/layouts/routes.tsx)
- [web/src/components/nav/AppSidebar/AppSidebar.tsx](web/src/components/nav/AppSidebar/AppSidebar.tsx)
- [web/src/components/nav/NavMain.tsx](web/src/components/nav/NavMain.tsx)
- [web/src/components/useShareMenuItems.ts](web/src/components/useShareMenuItems.ts)
- [web/src/features/events/components/V4SidebarToggle.tsx](web/src/features/events/components/V4SidebarToggle.tsx)
- [web/src/features/events/hooks/useV4PreviewToggle.ts](web/src/features/events/hooks/useV4PreviewToggle.ts)
- [web/src/features/events/lib/v4PreviewLabel.ts](web/src/features/events/lib/v4PreviewLabel.ts)
- [web/src/features/traces/components/DeleteTraceDialogController.tsx](web/src/features/traces/components/DeleteTraceDialogController.tsx)
- [web/src/features/traces/components/TraceDetailActions.tsx](web/src/features/traces/components/TraceDetailActions.tsx)

</details>



## Purpose and Scope

Langfuse’s web application is built as a Next.js Pages Router application, initializing application-wide providers, global styles, and client-side integrations within its central entry point (`[web/src/pages/_app.tsx:7-27]()`). This parent page outlines the high-level architecture of the web client, its layout systems, dynamic routing logic, and navigational filtering subsystems, linking down to specialized child pages for detailed implementation topics.

Sources: [web/src/pages/_app.tsx:7-27]()

---

## System Architecture & Layouts

The browser-facing application centers around `MyApp` (`[web/src/pages/_app.tsx:148-154]()`), which integrates type-safe tRPC API clients (`[web/src/utils/api]()`), global stylesheets (`[web/src/styles/globals.css:1-24]()`), and layout wrappers like `AuthenticatedLayout` (`[web/src/components/layouts/app-layout/variants/AuthenticatedLayout.tsx:126-132]()`). The sidebar navigation (`AppSidebar`) and breadcrumb components (`BreadcrumbComponent`) dynamically adapt based on organization and project context [web/src/components/nav/AppSidebar/AppSidebar.tsx:182-199](), [web/src/components/layouts/breadcrumb.tsx:32-42]().

### Diagram: Web Application Entry Point & Layout Structure

```mermaid
graph TD
    Browser[""Browser""]
    MyApp[""MyApp in _app.tsx""]
    AuthLayout[""AuthenticatedLayout""]
    AppSidebar[""AppSidebar navigation""]
    Breadcrumb[""BreadcrumbComponent""]
    PageComponent[""Next.js Page Component""]
    ApiClient[""api client from src/utils/api""]

    Browser --> MyApp
    MyApp --> AuthLayout
    AuthLayout --> AppSidebar
    AuthLayout --> Breadcrumb
    AuthLayout --> PageComponent
    PageComponent --> ApiClient
```

Sources: [web/src/pages/_app.tsx:7-27](), [web/src/components/layouts/app-layout/variants/AuthenticatedLayout.tsx:126-132](), [web/src/components/nav/AppSidebar/AppSidebar.tsx:182-199](), [web/src/components/layouts/breadcrumb.tsx:32-42]()

---

## Navigation & Filtering System

Navigation items are statically defined as a comprehensive `ROUTES` configuration (`[web/src/components/layouts/routes.tsx:108-115]()`) and dynamically processed by `useFilteredNavigation` (`[web/src/components/layouts/app-layout/hooks/useFilteredNavigation.ts:96-99]()`). The application evaluates route visibility using composable filter functions (`[web/src/components/layouts/app-layout/utils/navigationFilters.ts:36-180]`) operating on a `NavigationFilterContext` (`[web/src/components/layouts/app-layout/utils/navigationFilters.types.ts:12-34]()`), enforcing project/organization scopes, RBAC permissions, plan entitlements, feature flags, and UI customization modules.

### Diagram: Natural Language Space to Code Entity Space - Navigation Filtering

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserNav[""User navigates to application sections""]
        ContextFilter[""Filter options based on project/org context and RBAC""]
    end

    subgraph "Code Entity Space"
        Routes[""ROUTES defined in routes.tsx""]
        FilteredNav[""useFilteredNavigation hook""]
        NavFilters[""applyNavigationFilters in navigationFilters.ts""]
        Sidebar[""AppSidebar component""]
    end

    UserNav --> Sidebar
    Sidebar --> FilteredNav
    FilteredNav --> NavFilters
    NavFilters --> Routes
```

Sources: [web/src/components/layouts/routes.tsx:108-115](), [web/src/components/layouts/app-layout/hooks/useFilteredNavigation.ts:96-99](), [web/src/components/layouts/app-layout/utils/navigationFilters.ts:36-180](), [web/src/components/layouts/app-layout/utils/navigationFilters.types.ts:12-34](), [web/src/components/nav/AppSidebar/AppSidebar.tsx:182-199]()

---

## Architectural Subsystems

The web application codebase is partitioned into distinct feature areas, detailed across the following child pages:

- [Application Structure](#8.1) — Describe Next.js routing, layouts, navigation and sidebar, page organization, feature flags/previews, command-k menu, settings pages, and design system
- [Table Components System](#8.2) — Document reusable table components (TracesTable, ObservationsTable, EventsTable), shared DataTable component, toolbar/column visibility, and column definitions
- [UI State Management](#8.3) — Explain custom hooks (usePaginationState, useOrderByState, useSidebarFilterState), URL persistence, column visibility/order, localStorage integration, and PostHog client capture
- [Trace & Session Views](#8.4) — Document trace detail page, tree/timeline visualization, trace graph view, log view, session detail page and conversational session timeline, and V4 Beta trace viewer components
- [Rendering & Performance](#8.5) — Explain virtualization, Markdown/JSON viewers, media rendering, code editors, comments, dialogs, lazy loading, and performance optimizations for large payloads
- [Filter & View System](#8.6) — Document PopoverFilterBuilder, filter operators, table definitions/mappings, saved views (TableViewPresets), and system presets
- [Batch Actions & Selection](#8.7) — Cover useSelectAll hook, batch operations (delete, annotate, add to dataset), and select-all with filters
- [Search Bar & Natural Language Filters](#8.8) — Document the search bar composer, completions and field registry, filter-state-to-query conversion, and the AI/natural-language filter generation routers

### Diagram: Natural Language Space to Code Entity Space - Core Subsystems

```mermaid
graph LR
    subgraph "Natural Language Space"
        InspectTraces[""Inspect traces and tables""]
        ManageState[""Persist UI state and filters""]
        ExecuteBatch[""Run batch operations across items""]
    end

    subgraph "Code Entity Space"
        TracesTable[""TracesTable and DataTable components""]
        Hooks[""usePaginationState and useOrderByState""]
        SelectAll[""useSelectAll hook and batch dialogs""]
    end

    InspectTraces --> TracesTable
    ManageState --> Hooks
    ExecuteBatch --> SelectAll
```

Sources: [web/src/pages/_app.tsx:7-27](), [web/src/components/nav/AppSidebar/AppSidebar.tsx:182-199](), [web/src/components/layouts/app-layout/utils/navigationFilters.ts:36-180]()

---


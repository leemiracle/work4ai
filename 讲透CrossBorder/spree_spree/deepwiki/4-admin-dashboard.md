<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 4 Admin Dashboard · fetched 2026-11-17 -->

# Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/dashboard-getting-started-widget.md](.changeset/dashboard-getting-started-widget.md)
- [docs/developer/dashboard/concepts.mdx](docs/developer/dashboard/concepts.mdx)
- [docs/developer/dashboard/customization/backend.mdx](docs/developer/dashboard/customization/backend.mdx)
- [docs/developer/dashboard/customization/navigation.mdx](docs/developer/dashboard/customization/navigation.mdx)
- [docs/developer/dashboard/customization/quickstart.mdx](docs/developer/dashboard/customization/quickstart.mdx)
- [docs/developer/dashboard/customization/routes.mdx](docs/developer/dashboard/customization/routes.mdx)
- [docs/developer/dashboard/overview.mdx](docs/developer/dashboard/overview.mdx)
- [docs/developer/dashboard/plugins/distributing.mdx](docs/developer/dashboard/plugins/distributing.mdx)
- [docs/developer/dashboard/plugins/publishing.mdx](docs/developer/dashboard/plugins/publishing.mdx)
- [docs/developer/dashboard/public-api.mdx](docs/developer/dashboard/public-api.mdx)
- [docs/developer/dashboard/recipes/attribute-end-to-end.mdx](docs/developer/dashboard/recipes/attribute-end-to-end.mdx)
- [docs/developer/dashboard/recipes/custom-form-field.mdx](docs/developer/dashboard/recipes/custom-form-field.mdx)
- [docs/developer/dashboard/recipes/page-action-button.mdx](docs/developer/dashboard/recipes/page-action-button.mdx)
- [docs/developer/dashboard/recipes/sidebar-widget.mdx](docs/developer/dashboard/recipes/sidebar-widget.mdx)
- [docs/developer/dashboard/slots-catalog.mdx](docs/developer/dashboard/slots-catalog.mdx)
- [packages/dashboard-core/src/components/app-shell.tsx](packages/dashboard-core/src/components/app-shell.tsx)
- [packages/dashboard-core/src/components/app-sidebar.tsx](packages/dashboard-core/src/components/app-sidebar.tsx)
- [packages/dashboard-core/src/components/nav-main.tsx](packages/dashboard-core/src/components/nav-main.tsx)
- [packages/dashboard-core/src/lib/nav-registry.ts](packages/dashboard-core/src/lib/nav-registry.ts)
- [packages/dashboard-core/src/lib/route-registry.ts](packages/dashboard-core/src/lib/route-registry.ts)
- [packages/dashboard-core/src/plugin.ts](packages/dashboard-core/src/plugin.ts)
- [packages/dashboard-core/tests/plugin-nav.test.ts](packages/dashboard-core/tests/plugin-nav.test.ts)
- [packages/dashboard-core/tests/route-registry.test.ts](packages/dashboard-core/tests/route-registry.test.ts)
- [packages/dashboard-ui/src/spree/step-icon.tsx](packages/dashboard-ui/src/spree/step-icon.tsx)
- [packages/dashboard-ui/src/ui/field.tsx](packages/dashboard-ui/src/ui/field.tsx)
- [packages/dashboard/e2e/getting-started.spec.ts](packages/dashboard/e2e/getting-started.spec.ts)
- [packages/dashboard/e2e/profile.spec.ts](packages/dashboard/e2e/profile.spec.ts)
- [packages/dashboard/src/components/spree/getting-started-widget.tsx](packages/dashboard/src/components/spree/getting-started-widget.tsx)
- [packages/dashboard/src/components/spree/setup-tasks/types.ts](packages/dashboard/src/components/spree/setup-tasks/types.ts)
- [packages/dashboard/src/components/spree/storefront-connect-sheet.tsx](packages/dashboard/src/components/spree/storefront-connect-sheet.tsx)
- [packages/dashboard/src/nav/default.ts](packages/dashboard/src/nav/default.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId.tsx](packages/dashboard/src/routes/_authenticated/$storeId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/$.tsx](packages/dashboard/src/routes/_authenticated/$storeId/$.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/getting-started.tsx](packages/dashboard/src/routes/_authenticated/$storeId/getting-started.tsx)
- [packages/seller-dashboard/src/pages/onboarding.tsx](packages/seller-dashboard/src/pages/onboarding.tsx)

</details>



The Admin Dashboard is a React single-page application (SPA) communicating with the Spree Admin API [docs/developer/dashboard/overview.mdx:7](). Built on modern frontend architecture, it utilizes **Vite**, **TanStack Router**, **TanStack Query**, and **Tailwind CSS v4**, replacing legacy Rails-based admin views with a type-safe, component-driven framework [docs/developer/dashboard/overview.mdx:7-21]().

## Package Ecosystem and Layout

The dashboard is structured into three primary npm packages, alongside starter applications and plugin structures [docs/developer/dashboard/overview.mdx:22-35]().

| Package | Purpose & Contents | Primary Consumption |
| :--- | :--- | :--- |
| `@spree/dashboard-ui` | Design system: shadcn-style primitives, headless composed components, design tokens [docs/developer/dashboard/overview.mdx:28](). | Building custom UI and primitives [docs/developer/dashboard/overview.mdx:28](). |
| `@spree/dashboard-core` | Framework layer: navigation, route, slot, and settings registries, providers (`AuthProvider`, `PermissionProvider`, `StoreProvider`), admin SDK client, and mutation hooks [docs/developer/dashboard/overview.mdx:29](). | Extending the admin dashboard and writing plugins [docs/developer/dashboard/overview.mdx:29](). |
| `@spree/dashboard` | Deployable SPA container: built-in routes, resource hooks, schemas, locale bundles, and application shell [docs/developer/dashboard/overview.mdx:30](). | Deploying or restyling the main admin interface [docs/developer/dashboard/overview.mdx:30](). |

Starters and host applications integrate the dashboard by importing `<Dashboard />` from `@spree/dashboard` or scaffolding via the Spree CLI [docs/developer/dashboard/overview.mdx:40-45]().

### Dashboard Architecture Diagram

```mermaid
graph TB
    subgraph "Browser Runtime"
        Browser["Browser"] --> SPA["DashboardSPA<br/>@spree/dashboard"]
    end

    subgraph "Application Packages"
        SPA --> Core["DashboardCore<br/>@spree/dashboard-core"]
        Core --> UI["DashboardUI<br/>@spree/dashboard-ui"]
    end

    subgraph "Framework Registries & State"
        Core --> NavRegistry["nav<br/>packages/dashboard-core/src/lib/nav-registry.ts"]
        Core --> RouteRegistry["pluginRoutes<br/>packages/dashboard-core/src/lib/route-registry.ts"]
        Core --> SlotRegistry["registerSlot<br/>packages/dashboard-core/src/lib/slot-registry.ts"]
        Core --> TableRegistry["tables<br/>packages/dashboard-core/src/lib/table-registry.ts"]
    end

    subgraph "Backend API"
        Core --> AdminSDK["adminClient<br/>@spree/admin-sdk"]
        AdminSDK --> AdminAPI["Spree Admin API<br/>/api/v3/admin"]
    end
```
Sources: [docs/developer/dashboard/overview.mdx:22-35](), [packages/dashboard-core/src/plugin.ts:34-48](), [docs/developer/dashboard/public-api.mdx:122-128]()

## Customization and Plugin Architecture

Customizations and extensions are managed through module singletons and the declarative `defineDashboardPlugin` API [packages/dashboard-core/src/plugin.ts:3-6,147-156](). Developers can modify the dashboard either by in-app registration [docs/developer/dashboard/overview.mdx:51-67]() or by publishing redistributable npm plugins [docs/developer/dashboard/overview.mdx:70-87]().

### Plugin Extension Workflow Diagram

```mermaid
graph LR
    Plugin["Plugin Entry Module"] --> Define["defineDashboardPlugin"]
    Define --> NavMutations["nav.add / addChildren"]
    Define --> RouteReg["pluginRoutes / file routes"]
    Define --> SlotReg["registerSlot"]
    Define --> TableMut["tables (add/remove/update)"]
    
    NavMutations --> AppShell["AppSidebar / AppShell"]
    RouteReg --> Router["TanStack Router Tree"]
    SlotReg --> SlotComponent["Slot Injection Points"]
    TableMut --> ResourceTable["ResourceTable Render Layer"]
```
Sources: [docs/developer/dashboard/overview.mdx:51-87](), [packages/dashboard-core/src/plugin.ts:50-145]()

## Seller Panel Overview

In addition to the administrator dashboard, the system provides a specialized **seller-dashboard** application [docs/developer/dashboard/slots-catalog.mdx:40]() powered by `@spree/seller-sdk` [packages/seller-dashboard/src/pages/onboarding.tsx:37](). The seller panel provides onboarding requirement checklists [packages/seller-dashboard/src/pages/onboarding.tsx:47-58](), product management, order and fulfillment tracking, delivery methods, team memberships, and profile administration.

## Child Pages

For detailed documentation on specific dashboard subsystems, refer to the following child pages:
- [Dashboard Architecture and Routing](#4.1) — TanStack Router route tree, Vite plugin and route discovery, navigation registries, app shell, API-client setup, and i18n dictionaries.
- [Product and Catalog Admin Screens](#4.2) — Product/variant forms, bulk editors, media library, categories, collections, and custom field editing.
- [Order, Fulfillment and Customer Admin Screens](#4.3) — Order detail views, fulfillments, returns, claims, payment/line-item dialogs, and customer store credits.
- [UI Components, Tables and Filters](#4.4) — `@spree/dashboard-ui` primitives, data grid, table toolbar, and generated filter types.
- [Dashboard Plugins and Customization](#4.5) — Plugin API, slots catalog, form field recipes, plugin scaffolding, and distribution.
- [Seller Panel](#4.6) — Seller onboarding, product and order management, profile, team pages, and `@spree/seller-sdk`.

---


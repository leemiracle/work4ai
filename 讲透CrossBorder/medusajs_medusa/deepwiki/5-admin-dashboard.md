<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · page 5 Admin Dashboard · fetched 2026-11-17 -->

# Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration-tests/http/__tests__/search/search.spec.ts](integration-tests/http/__tests__/search/search.spec.ts)
- [packages/admin/dashboard/src/hooks/api/search-indexes.tsx](packages/admin/dashboard/src/hooks/api/search-indexes.tsx)
- [packages/admin/dashboard/src/i18n/translations/$schema.json](packages/admin/dashboard/src/i18n/translations/$schema.json)
- [packages/admin/dashboard/src/i18n/translations/en.json](packages/admin/dashboard/src/i18n/translations/en.json)
- [packages/admin/dashboard/src/routes/orders/order-create-shipment/components/order-create-shipment-form/order-create-shipment-form.tsx](packages/admin/dashboard/src/routes/orders/order-create-shipment/components/order-create-shipment-form/order-create-shipment-form.tsx)
- [packages/admin/dashboard/src/routes/orders/order-create-shipment/order-create-shipment.tsx](packages/admin/dashboard/src/routes/orders/order-create-shipment/order-create-shipment.tsx)
- [packages/admin/dashboard/src/routes/orders/order-detail/components/order-activity-section/order-activity-section.tsx](packages/admin/dashboard/src/routes/orders/order-detail/components/order-activity-section/order-activity-section.tsx)
- [packages/admin/dashboard/src/routes/orders/order-detail/components/order-fulfillment-section/order-fulfillment-section.tsx](packages/admin/dashboard/src/routes/orders/order-detail/components/order-fulfillment-section/order-fulfillment-section.tsx)
- [packages/admin/dashboard/src/routes/orders/order-detail/components/order-summary-section/order-summary-section.tsx](packages/admin/dashboard/src/routes/orders/order-detail/components/order-summary-section/order-summary-section.tsx)
- [packages/admin/dashboard/src/routes/orders/order-detail/constants.ts](packages/admin/dashboard/src/routes/orders/order-detail/constants.ts)
- [packages/admin/dashboard/src/routes/orders/order-detail/order-detail.tsx](packages/admin/dashboard/src/routes/orders/order-detail/order-detail.tsx)
- [packages/admin/dashboard/src/routes/search-indexes/search-index-list/search-index-list.tsx](packages/admin/dashboard/src/routes/search-indexes/search-index-list/search-index-list.tsx)
- [packages/core/core-flows/src/search/steps/index.ts](packages/core/core-flows/src/search/steps/index.ts)
- [packages/core/core-flows/src/search/steps/reindex-search-indexes.ts](packages/core/core-flows/src/search/steps/reindex-search-indexes.ts)
- [packages/core/core-flows/src/search/workflows/index.ts](packages/core/core-flows/src/search/workflows/index.ts)
- [packages/core/core-flows/src/search/workflows/reindex-search-indexes.ts](packages/core/core-flows/src/search/workflows/reindex-search-indexes.ts)
- [packages/core/js-sdk/src/admin/search.ts](packages/core/js-sdk/src/admin/search.ts)
- [packages/core/types/src/http/search/admin/responses.ts](packages/core/types/src/http/search/admin/responses.ts)
- [packages/core/types/src/search/service.ts](packages/core/types/src/search/service.ts)
- [packages/medusa/src/api/admin/search-indexes/[id]/reindex/route.ts](packages/medusa/src/api/admin/search-indexes/[id]/reindex/route.ts)
- [packages/medusa/src/api/admin/search-indexes/middlewares.ts](packages/medusa/src/api/admin/search-indexes/middlewares.ts)
- [packages/modules/link-modules/src/definitions/order-promotion.ts](packages/modules/link-modules/src/definitions/order-promotion.ts)

</details>



This page provides an overview of the Medusa Admin dashboard: what it is, how it is organized, and how its subsystems fit together. For detailed topics, see the child pages:

- Build system and Vite configuration: [Dashboard Architecture and Build System](#5.1)
- UI components and the design system: [UI Components and Design System](#5.2)
- Translation files and language support: [Internationalization System](#5.3)
- Adding custom routes, widgets, and menu items: [Extending the Admin Dashboard](#5.4)

---

## Overview

The Admin Dashboard is a React single-page application built with TypeScript and distributed as the `@medusajs/dashboard` package. It is located at [packages/admin/dashboard/](). The dashboard communicates exclusively with the Medusa backend's `/admin` HTTP API routes and has no direct database access.

The dashboard is compiled using Vite and served in two modes:
- **Development**: The `@medusajs/admin-bundler` package runs a Vite development server with hot module replacement [packages/admin/dashboard/package.json:7]().
- **Production**: Pre-compiled static assets are bundled into the package and served by the Medusa HTTP server [packages/admin/dashboard/package.json:16-31]().

The dashboard is architecturally independent from storefronts and relies solely on the Admin REST API for all commerce operations.

Sources: [packages/admin/dashboard/package.json:1-104](), [packages/medusa/package.json:61]()

---

## Package Architecture

**Package dependency graph:**

```mermaid
graph TD
    Dashboard["@medusajs/dashboard<br/>packages/admin/dashboard/"]
    AdminBundler["@medusajs/admin-bundler<br/>packages/admin/admin-bundler/"]
    AdminVitePlugin["@medusajs/admin-vite-plugin<br/>packages/admin/admin-vite-plugin/"]
    AdminShared["@medusajs/admin-shared<br/>packages/admin/admin-shared/"]
    UI["@medusajs/ui<br/>packages/design-system/ui/"]
    Icons["@medusajs/icons<br/>packages/design-system/icons/"]
    JSSDK["@medusajs/js-sdk<br/>packages/core/js-sdk/"]
    
    Dashboard --> UI
    Dashboard --> Icons
    Dashboard --> JSSDK
    Dashboard --> AdminShared
    
    AdminBundler --> Dashboard
    AdminBundler --> AdminVitePlugin
    AdminBundler --> AdminShared
    
    UI --> Icons
```

| Package | Purpose | Entry Points |
|---------|---------|--------------|
| `@medusajs/dashboard` | React SPA source, routes, components | `dist/app.js`, `dist/app.mjs` [packages/admin/dashboard/package.json:16-17]() |
| `@medusajs/admin-bundler` | Vite development server, production build orchestration | `dist/index.js` [packages/admin/admin-bundler/package.json:5]() |
| `@medusajs/admin-vite-plugin` | Vite plugin for customization injection | `dist/index.mjs` [packages/admin/admin-vite-plugin/package.json:5]() |
| `@medusajs/ui` | Design system, primitive components | `dist/cjs/index.js` [packages/design-system/ui/package.json:14]() |
| `@medusajs/icons` | Icon library | `dist/index.js` [packages/design-system/icons/package.json:5]() |
| `@medusajs/js-sdk` | Type-safe HTTP client for Admin API | `dist/index.js` [packages/admin/dashboard/package.json:65]() |

Sources: [packages/admin/dashboard/package.json:1-104](), [packages/admin/admin-bundler/package.json:1-20](), [packages/admin/admin-vite-plugin/package.json:1-20](), [packages/design-system/ui/package.json:14-28]()

---

## Source Directory Structure

The dashboard source code at [packages/admin/dashboard/src/]() follows a domain-driven organization:

| Directory | Purpose | Key Files/Patterns |
|-----------|---------|-------------------|
| `routes/` | Route components organized by commerce domain | `orders/`, `promotions/`, `translations/` |
| `components/` | Shared UI components | `common/form/`, `modals/`, `common/action-menu` |
| `hooks//` | React Query hooks wrapping `@medusajs/js-sdk` | `useCreatePromotion()`, `useUpdateOrder()` |
| `i18n/` | Internationalization configuration | `translations/en.json`, `translations/$schema.json` |
| `lib/` | Pure utility functions | `currencies.ts`, `format-currency.ts` |

**Build outputs:**

- `dist/app.js` — CommonJS bundle [packages/admin/dashboard/package.json:16]()
- `dist/app.mjs` — ESM bundle [packages/admin/dashboard/package.json:17]()
- `dist/app.css` — Compiled Tailwind CSS [packages/admin/dashboard/package.json:35-38]()
- `dist/index.d.ts` — TypeScript declarations [packages/admin/dashboard/package.json:18]()

Sources: [packages/admin/dashboard/package.json:15-41]()

---

## Routing and Navigation

The dashboard uses React Router v6 for client-side routing [packages/admin/dashboard/package.json:93](). Routes are organized by commerce domain under [packages/admin/dashboard/src/routes/]().

**Route structure example:**

```mermaid
graph TD
    routes["src/routes/"]
    
    routes --> orders["orders/"]
    routes --> promotions["promotions/"]
    routes --> translations["translations/"]
    routes --> search_indexes["search-indexes/"]
    
    orders --> order_detail["order-detail/"]
    orders --> order_create_shipment["order-create-shipment/"]
    
    promotions --> promo_create["promotion-create/"]
    promotions --> promo_edit["promotion-edit-details/"]
    
    translations --> trans_list["translation-list/"]

    search_indexes --> search_index_list["search-index-list/"]
```

Each route component follows the pattern:
- Fetch data using hooks from `hooks/` (e.g., `usePromotion` [packages/admin/dashboard/src/routes/promotions/promotion-detail/components/promotion-general-section/promotion-general-section.tsx:14](), `useSearchIndexes` [packages/admin/dashboard/src/hooks/api/search-indexes.tsx:17]())
- Render layout using components like `RouteDrawer` or `RouteFocusModal` [packages/admin/dashboard/src/routes/orders/order-create-shipment/components/order-create-shipment-form/order-create-shipment-form.tsx:11-12]().
- Display domain entities using `@medusajs/ui` primitives [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:11-25]().

Sources: [packages/admin/dashboard/package.json:93](), [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:1-230](), [packages/admin/dashboard/src/routes/promotions/promotion-detail/components/promotion-general-section/promotion-general-section.tsx:1-50](), [packages/admin/dashboard/src/hooks/api/search-indexes.tsx:17](), [packages/admin/dashboard/src/routes/orders/order-create-shipment/components/order-create-shipment-form/order-create-shipment-form.tsx:11-12]()

---

## UI Component Stack

The dashboard is built on a layered component architecture:

**Component dependency layers:**

```mermaid
graph TD
    Routes["Route Components<br/>(src/routes/*)"]
    SharedComponents["Shared Components<br/>(src/components/*)"]
    MedusaUI["@medusajs/ui<br/>Design System"]
    MedusaIcons["@medusajs/icons<br/>Icon Library"]
    RadixUI["Radix UI<br/>Headless Primitives"]
    TanStackTable["@tanstack/react-table<br/>Table Primitives"]
    ReactHookForm["react-hook-form<br/>Form State"]
    
    Routes --> SharedComponents
    Routes --> MedusaUI
    SharedComponents --> MedusaUI
    SharedComponents --> MedusaIcons
    
    MedusaUI --> MedusaIcons
    MedusaUI --> RadixUI
    MedusaUI --> TanStackTable
    MedusaUI --> ReactHookForm
```

### Design System Components

All primitive UI components are imported from `@medusajs/ui` [packages/admin/dashboard/package.json:66]():

| Component Category | Examples |
|-------------------|----------|
| Layout | `Container`, `Heading`, `Text` |
| Form Controls | `Input`, `Select`, `Switch`, `CurrencyInput` |
| Data Display | `Badge`, `StatusBadge`, `Table` |
| Feedback | `Alert`, `Toast`, `Tooltip` |

Icons are imported from `@medusajs/icons` (e.g., `<PencilSquare />`, `<TriangleDownMini />` [packages/admin/dashboard/src/routes/orders/order-summary-section/order-summary-section.tsx:12-14]()).

Sources: [packages/admin/dashboard/package.json:64-66](), [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:11-25](), [packages/admin/dashboard/src/routes/orders/order-summary-section/order-summary-section.tsx:12-14]()

### Form Pattern

Forms use `react-hook-form` with Zod validation via `@hookform/resolvers` [packages/admin/dashboard/package.json:62,90]().

**Form implementation example:**

```mermaid
graph TD
    ZodSchema["Zod Schema<br/>(form-schema.ts)"]
    useFormHook["useForm()<br/>react-hook-form"]
    FormWrapper["Form<br/>(src/components/common/form)"]
    
    ZodSchema -->|"zodResolver"| useFormHook
    useFormHook --> FormWrapper
```

Sources: [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:86-94](), [packages/admin/dashboard/package.json:90,94]()

---

## Internationalization

The dashboard uses `i18next` [packages/admin/dashboard/package.json:76]() for all user-facing text. Translation files are located at [packages/admin/dashboard/src/i18n/translations/]() with one JSON file per language (e.g., `en.json` [packages/admin/dashboard/src/i18n/translations/en.json:1-200](), `es.json`, `de.json`).

**Translation structure:**

All translation files conform to a JSON schema defined in `$schema.json` [packages/admin/dashboard/src/i18n/translations/$schema.json:1-292](). Components access translations via the `useTranslation()` hook from `react-i18next` [packages/admin/dashboard/package.json:91]().

```typescript
const { t } = useTranslation()
return <Button>{t("actions.save")}</Button> // "Save"
```

For details on translation file structure and pluralization rules, see [Internationalization System](#5.3).

Sources: [packages/admin/dashboard/package.json:76,91](), [packages/admin/dashboard/src/i18n/translations/en.json:1-200](), [packages/admin/dashboard/src/i18n/translations/$schema.json:1-292]()

---

## State Management Strategy

The dashboard uses a layered state management approach:

| State Type | Technology | Scope |
|------------|-----------|-------|
| Server state | TanStack React Query v5 [packages/admin/dashboard/package.json:69]() | API data (Products, Orders, Promotions, Search Indexes) |
| Form state | React Hook Form [packages/admin/dashboard/package.json:90]() | Form validation and submission |
| Local state | `useState` / `useReducer` | Component-specific UI toggles |

React Query hooks handle mutations and automatic cache invalidation on the server state, often triggered by the `useMutation` hook. For example, `useReindexSearchIndex` invalidates `searchIndexesQueryKeys.lists()` on success [packages/admin/dashboard/src/hooks/api/search-indexes.tsx:48-50]().

Sources: [packages/admin/dashboard/package.json:69,90](), [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:37](), [packages/admin/dashboard/src/hooks/api/search-indexes.tsx:48-50]()

---

## Relationship to the Backend

The dashboard is a pure client. Every operation goes through the Medusa Admin REST API. For example, creating a promotion in the UI [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:149]() triggers a call to the backend. Similarly, managing search indexes involves calls to `/admin/search-indexes` [packages/core/js-sdk/src/admin/search.ts:70](), `/admin/search-indexes/:id` [packages/core/js-sdk/src/admin/search.ts:98](), and `/admin/search-indexes/:id/reindex` [packages/core/js-sdk/src/admin/search.ts:130](). These routes are protected by authentication middleware [packages/medusa/src/api/admin/search-indexes/middlewares.ts:10-23]().

**Dashboard to backend data flow:**

```mermaid
sequenceDiagram
    participant UI as "Dashboard Form"
    participant Hook as "useCreatePromotion"
    participant SDK as "@medusajs/js-sdk"
    participant API as "Admin API"

    UI->>Hook: mutateAsync(payload)
    Hook->>SDK: sdk.admin.promotions.create(...)
    SDK->>API: POST /admin/promotions
    API-->>SDK: 201 Created
    SDK-->>Hook: Success
    Hook-->>UI: toast.success()
```

**Admin Search Index Management Flow:**

```mermaid
sequenceDiagram
    participant AdminUI as "Admin Dashboard UI"
    participant SearchIndexesHook as "useSearchIndexes/useReindexSearchIndex"
    participant AdminSDK as "@medusajs/js-sdk (Search)"
    participant AdminAPI as "Medusa Admin API"
    participant SearchModule as "Search Module Service"
    participant SearchFlows as "Search Workflows"

    AdminUI->>SearchIndexesHook: "View Search Indexes"
    SearchIndexesHook->>AdminSDK: listIndexes()
    AdminSDK->>AdminAPI: GET /admin/search-indexes
    AdminAPI->>SearchModule: listIndexes()
    SearchModule-->>AdminAPI: SearchIndexListResponse
    AdminAPI-->>AdminSDK: SearchIndexListResponse
    AdminSDK-->>SearchIndexesHook: SearchIndexListResponse
    SearchIndexesHook-->>AdminUI: Display indexes and statuses

    AdminUI->>SearchIndexesHook: "Reindex 'product' index"
    SearchIndexesHook->>AdminSDK: reindex("product", body)
    AdminSDK->>AdminAPI: POST /admin/search-indexes/product/reindex
    AdminAPI->>SearchModule: reindex("product", body)
    SearchModule->>SearchFlows: reindexSearchIndexesWorkflow.run()
    SearchFlows-->>SearchModule: job_id
    SearchModule-->>AdminAPI: SearchIndexReindexResponse
    AdminAPI-->>AdminSDK: SearchIndexReindexResponse
    AdminSDK-->>SearchIndexesHook: SearchIndexReindexResponse
    SearchIndexesHook-->>AdminUI: Display success toast, invalidate cache
```

Sources: [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:92](), [packages/admin/dashboard/src/routes/promotions/promotion-create/components/create-promotion-form/create-promotion-form.tsx:149](), [packages/medusa/package.json:65](), [packages/core/js-sdk/src/admin/search.ts:70](), [packages/core/js-sdk/src/admin/search.ts:98](), [packages/core/js-sdk/src/admin/search.ts:130](), [packages/medusa/src/api/admin/search-indexes/middlewares.ts:10-23](), [packages/admin/dashboard/src/hooks/api/search-indexes.tsx:48-50](), [packages/core/core-flows/src/search/workflows/reindex-search-indexes.ts](), [packages/medusa/src/api/admin/search-indexes/[id]/reindex/route.ts]()

---


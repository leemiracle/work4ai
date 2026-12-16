<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 6 Admin UI · fetched 2026-11-17 -->

# Admin UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui/i18n-coverage.json](packages/admin-ui/i18n-coverage.json)
- [packages/admin-ui/src/lib/core/src/common/component-registry-types.ts](packages/admin-ui/src/lib/core/src/common/component-registry-types.ts)
- [packages/admin-ui/src/lib/core/src/data/utils/get-server-location.ts](packages/admin-ui/src/lib/core/src/data/utils/get-server-location.ts)
- [packages/admin-ui/src/lib/core/src/providers/health-check/health-check.service.ts](packages/admin-ui/src/lib/core/src/providers/health-check/health-check.service.ts)
- [packages/admin-ui/src/lib/core/src/public_api.ts](packages/admin-ui/src/lib/core/src/public_api.ts)
- [packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.html](packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.html)
- [packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.scss](packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.scss)
- [packages/admin-ui/src/lib/core/src/shared/shared.module.ts](packages/admin-ui/src/lib/core/src/shared/shared.module.ts)
- [packages/admin-ui/src/lib/customer/src/customer.module.ts](packages/admin-ui/src/lib/customer/src/customer.module.ts)
- [packages/admin-ui/src/lib/marketing/src/marketing.module.ts](packages/admin-ui/src/lib/marketing/src/marketing.module.ts)
- [packages/admin-ui/src/lib/order/src/common/modify-order-types.ts](packages/admin-ui/src/lib/order/src/common/modify-order-types.ts)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.html](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.scss](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.scss)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.ts](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.html](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.scss](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.scss)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.ts](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.css](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.css)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.html](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.ts](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-state-select-dialog/order-state-select-dialog.component.html](packages/admin-ui/src/lib/order/src/components/order-state-select-dialog/order-state-select-dialog.component.html)
- [packages/admin-ui/src/lib/order/src/components/payment-for-refund-selector/payment-for-refund-selector.component.scss](packages/admin-ui/src/lib/order/src/components/payment-for-refund-selector/payment-for-refund-selector.component.scss)
- [packages/admin-ui/src/lib/order/src/order.module.ts](packages/admin-ui/src/lib/order/src/order.module.ts)
- [packages/admin-ui/src/lib/order/src/order.routes.ts](packages/admin-ui/src/lib/order/src/order.routes.ts)
- [packages/admin-ui/src/lib/order/src/public_api.ts](packages/admin-ui/src/lib/order/src/public_api.ts)
- [packages/admin-ui/src/lib/settings/src/components/test-order-builder/test-order-builder.component.scss](packages/admin-ui/src/lib/settings/src/components/test-order-builder/test-order-builder.component.scss)
- [packages/admin-ui/src/lib/settings/src/public_api.ts](packages/admin-ui/src/lib/settings/src/public_api.ts)
- [packages/admin-ui/src/lib/settings/src/settings.module.ts](packages/admin-ui/src/lib/settings/src/settings.module.ts)
- [packages/admin-ui/src/lib/settings/src/settings.routes.ts](packages/admin-ui/src/lib/settings/src/settings.routes.ts)
- [packages/admin-ui/src/lib/static/i18n-messages/cs.json](packages/admin-ui/src/lib/static/i18n-messages/cs.json)
- [packages/admin-ui/src/lib/static/i18n-messages/de.json](packages/admin-ui/src/lib/static/i18n-messages/de.json)
- [packages/admin-ui/src/lib/static/i18n-messages/en.json](packages/admin-ui/src/lib/static/i18n-messages/en.json)
- [packages/admin-ui/src/lib/static/i18n-messages/es.json](packages/admin-ui/src/lib/static/i18n-messages/es.json)
- [packages/admin-ui/src/lib/static/i18n-messages/fr.json](packages/admin-ui/src/lib/static/i18n-messages/fr.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pl.json](packages/admin-ui/src/lib/static/i18n-messages/pl.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json](packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json)
- [packages/admin-ui/src/lib/static/i18n-messages/ru.json](packages/admin-ui/src/lib/static/i18n-messages/ru.json)
- [packages/admin-ui/src/lib/static/i18n-messages/uk.json](packages/admin-ui/src/lib/static/i18n-messages/uk.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json)
- [packages/admin-ui/src/lib/system/src/system.module.ts](packages/admin-ui/src/lib/system/src/system.module.ts)
- [packages/admin-ui/src/lib/system/src/system.routes.ts](packages/admin-ui/src/lib/system/src/system.routes.ts)

</details>



This document covers the administrative user interfaces for managing Vendure. Vendure provides two admin interfaces: a legacy Angular-based Admin UI and a modern React-based Dashboard. Both interfaces communicate with the backend via the Admin GraphQL API (documented in [Admin API](#3.2)) and are served by the `@vendure/admin-ui-plugin`.

For information about extending these UIs with custom functionality, see [UI Devkit](#6.3). For backend configuration that affects the admin interfaces, see [Configuration System](#2.1).

---

## Architecture Overview

Vendure supports two parallel admin interface implementations that can be used independently or together. Both are served through a unified plugin system and communicate with the same GraphQL backend.

### Admin UI System Architecture

```mermaid
graph TB
    subgraph "Admin Interfaces"
        LegacyUI["@vendure/admin-ui<br/>(Angular 19)"]
        ModernUI["@vendure/dashboard<br/>(React 19)"]
    end
    
    subgraph "Serving Layer"
        Plugin["@vendure/admin-ui-plugin<br/>AdminUiPlugin"]
        Express["Express Static Server"]
        RateLimit["express-rate-limit"]
    end
    
    subgraph "Extension System"
        UIDevkit["@vendure/ui-devkit<br/>Compiler & Runtime"]
        ExtensionAPI["Extension API<br/>routes, nav, forms"]
    end
    
    subgraph "Backend"
        AdminAPI["Admin GraphQL API<br/>Port 3000"]
        CoreServer["@vendure/core"]
    end
    
    LegacyUI -->|"ng build"| AngularDist["dist/<br/>Compiled App"]
    ModernUI -->|"vite build"| ReactDist["dist/<br/>Compiled App"]
    
    AngularDist --> Plugin
    ReactDist --> Plugin
    
    Plugin --> Express
    Express --> RateLimit
    
    UIDevkit --> LegacyUI
    UIDevkit --> ModernUI
    ExtensionAPI --> UIDevkit
    
    Express -->|"HTTP Requests"| AdminAPI
    AdminAPI --> CoreServer
    
    LegacyUI -.->|"Apollo Client"| AdminAPI
    ModernUI -.->|"gql.tada + fetch"| AdminAPI
```

**Sources:** [packages/admin-ui/package.json:1-122](), [packages/admin-ui-plugin/package.json:1-40](), [packages/ui-devkit/package.json:1-64]()

---

## Legacy Admin UI (Angular)

The legacy admin interface is built with Angular 19 and the Clarity Design System. It resides in `packages/admin-ui`.

### Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Framework | Angular | 19.2.4 |
| UI Library | Clarity Design System | @clr/angular 17.3.1 |
| GraphQL Client | Apollo Angular | 10.0.3 |
| State Management | RxJS | 7.8.1 |
| Forms | Angular Forms | 19.2.4 |
| i18n | ngx-translate | 16.0.4 |
| Rich Text | ProseMirror | 1.4.3 |
| Build Tool | Angular CLI | 19.2.5 |

**Sources:** [packages/admin-ui/package.json:35-83]()

### Build Process

The admin UI has two build targets:

1. **Application Build** (`build:app`): Compiles the standalone Angular application for development/testing.
2. **Library Build** (`build`): Compiles as an Angular library for distribution via npm.

```mermaid
graph LR
    Source["src/<br/>TypeScript + Templates"]
    VersionScript["scripts/set-version.js"]
    BuildAPI["scripts/build-public-api.js"]
    NGBuild["ng build vendure-admin-lib"]
    CompileStyles["scripts/compile-styles.js"]
    PackageOutput["package/<br/>npm distribution"]
    
    Source --> VersionScript
    VersionScript --> BuildAPI
    BuildAPI --> NGBuild
    NGBuild --> CompileStyles
    CompileStyles --> PackageOutput
    
    PackageOutput -->|"exports"| ESM2022["esm2022/<br/>vendure-admin-ui.mjs"]
    PackageOutput -->|"exports"| FESM2022["fesm2022/<br/>vendure-admin-ui.mjs"]
    PackageOutput -->|"types"| TypeDefs["index.d.ts"]
```

The build process is orchestrated via npm scripts:
- `build:app`: [packages/admin-ui/package.json:12]()
- `build`: [packages/admin-ui/package.json:13]()

**Sources:** [packages/admin-ui/package.json:9-18](), [packages/admin-ui/package.json:27-33]()

### Directory Structure

The core functionality is organized into feature modules under `packages/admin-ui/src/lib/`.

| Path | Purpose |
|------|---------|
| `core/` | Core module, services, and navigation builders [packages/admin-ui/src/lib/core/src/public_api.ts:1-130]() |
| `catalog/` | Product, Variant, and Collection management |
| `customer/` | Customer and Customer Group management |
| `order/` | Order processing and modification [packages/admin-ui/src/lib/order/src/order.module.ts:1-10]() |
| `marketing/` | Promotions and Facet management |
| `settings/` | Global settings, Channels, and Shipping [packages/admin-ui/src/lib/settings/src/settings.module.ts:1-10]() |
| `static/i18n-messages/` | Translation files for 25 languages |

**Sources:** [packages/admin-ui/src/lib/core/src/public_api.ts:1-130](), [packages/admin-ui/src/lib/order/src/order.module.ts:1-10](), [packages/admin-ui/src/lib/settings/src/settings.module.ts:1-10]()

### Internationalization System

The Admin UI supports 23+ languages with high coverage. The i18n system uses `ngx-translate` with ICU MessageFormat for pluralization and variables.

#### Translation Coverage

As of the latest commit, the system tracks translation status for 23 locales.

| Language | Code | Tokens | Coverage |
|----------|------|--------|----------|
| English | en | 797 | 100% |
| Spanish | es | 797 | 100% |
| German | de | 797 | 100% |
| French | fr | 797 | 100% |
| Chinese (Simplified) | zh_Hans | 797 | 100% |
| Russian | ru | 797 | 100% |
| Polish | pl | 797 | 100% |
| Czech | cs | 797 | 100% |

**Sources:** [packages/admin-ui/i18n-coverage.json:1-121]()

#### Translation File Structure
Translations are stored in JSON files using a nested structure corresponding to UI sections (e.g., `admin`, `asset`, `catalog`, `common`).

```json
{
  "asset": {
    "add-asset": "Add asset",
    "notify-create-assets-success": "Created {count, plural, one {new Asset} other {{count} new Assets}}"
  },
  "catalog": {
    "assign-to-named-channel": "Assign to { channelCode }"
  }
}
```

**Sources:** [packages/admin-ui/src/lib/static/i18n-messages/en.json:5-12](), [packages/admin-ui/src/lib/static/i18n-messages/en.json:72]()

---

## Modern Dashboard (React)

The modern dashboard is a React 19 application built with Radix UI and Tailwind CSS. It is designed for high performance and modern developer experience.

For details, see [Modern Dashboard (React)](#6.2).

### Technology Stack Highlights
- **Framework**: React 19
- **Data Fetching**: Tanstack Query for robust server-state management.
- **Routing**: Tanstack Router for type-safe navigation.
- **Type Safety**: `gql.tada` for zero-codegen, type-safe GraphQL queries.

---

## UI Devkit

The UI Devkit is the library used to build and customize the Vendure admin interfaces. It provides the `compileUiExtensions` function which orchestrates the build of the Angular or React applications along with any custom extensions.

For details, see [UI Devkit](#6.3).

### Extension Points
Extension authors can register several types of UI enhancements:
- **Custom Detail Components**: Replace or extend entity edit screens [packages/admin-ui/src/lib/core/src/public_api.ts:102-103]().
- **Nav Menu Items**: Add links to the sidebar [packages/admin-ui/src/lib/core/src/public_api.ts:80]().
- **Bulk Actions**: Add operations to data table selections [packages/admin-ui/src/lib/core/src/public_api.ts:85]().
- **Dashboard Widgets**: Add custom cards to the overview screen [packages/admin-ui/src/lib/core/src/public_api.ts:87]().

**Sources:** [packages/admin-ui/src/lib/core/src/public_api.ts:78-93]()

---

## Admin UI Plugin

The `@vendure/admin-ui-plugin` is the bridge between the backend and the frontend applications. It is responsible for:
1. Serving the static files for the Admin UI and Dashboard.
2. Proxying requests to the Admin API.
3. Orchestrating the compilation of UI extensions during the build process.

### Admin UI Plugin Code Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        serving["Static File Serving"]
        extensions["UI Extensions"]
        auth["Authentication Guard"]
    end

    subgraph "Code Entity Space"
        Plugin["AdminUiPlugin"]
        CompileFn["compileUiExtensions()"]
        AuthGuard["AuthGuard"]
        DataService["DataService"]
    end

    serving --- Plugin
    extensions --- CompileFn
    auth --- AuthGuard
    DataService --- AdminAPI["Admin API Fetching"]
```

**Sources:** [packages/admin-ui/src/lib/core/src/public_api.ts:114](), [packages/admin-ui/src/lib/core/src/public_api.ts:62]()

---


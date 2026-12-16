<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Dashboard Architecture · fetched 2026-11-17 -->

# Dashboard Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx](docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx)
- [docs/docs/reference/dashboard/extensions-api/toolbar.mdx](docs/docs/reference/dashboard/extensions-api/toolbar.mdx)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/dashboard/.storybook/providers.tsx](packages/dashboard/.storybook/providers.tsx)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts)
- [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts](packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts](packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts)
- [packages/dashboard/src/lib/framework/registry/registry-types.ts](packages/dashboard/src/lib/framework/registry/registry-types.ts)
- [packages/dashboard/src/lib/graphql/graphql-env.d.ts](packages/dashboard/src/lib/graphql/graphql-env.d.ts)
- [packages/dashboard/vercel.json](packages/dashboard/vercel.json)
- [packages/dashboard/vite.config.mts](packages/dashboard/vite.config.mts)
- [packages/dashboard/vite/utils/ast-utils.spec.ts](packages/dashboard/vite/utils/ast-utils.spec.ts)
- [packages/dashboard/vite/utils/ast-utils.ts](packages/dashboard/vite/utils/ast-utils.ts)
- [packages/dashboard/vite/utils/schema-generator.ts](packages/dashboard/vite/utils/schema-generator.ts)
- [packages/dashboard/vite/utils/ui-config.ts](packages/dashboard/vite/utils/ui-config.ts)
- [packages/dashboard/vite/vite-plugin-admin-api-schema.ts](packages/dashboard/vite/vite-plugin-admin-api-schema.ts)
- [packages/dashboard/vite/vite-plugin-config-loader.ts](packages/dashboard/vite/vite-plugin-config-loader.ts)
- [packages/dashboard/vite/vite-plugin-dashboard-metadata.ts](packages/dashboard/vite/vite-plugin-dashboard-metadata.ts)
- [packages/dashboard/vite/vite-plugin-gql-tada.ts](packages/dashboard/vite/vite-plugin-gql-tada.ts)
- [packages/dashboard/vite/vite-plugin-transform-index.ts](packages/dashboard/vite/vite-plugin-transform-index.ts)
- [packages/dashboard/vite/vite-plugin-ui-config.ts](packages/dashboard/vite/vite-plugin-ui-config.ts)
- [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts](packages/dashboard/vite/vite-plugin-vendure-dashboard.ts)
- [packages/dev-server/graphql/graphql-env.d.ts](packages/dev-server/graphql/graphql-env.d.ts)
- [packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx](packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx)
- [packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts](packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts)
- [packages/dev-server/test-plugins/reviews/dashboard/index.tsx](packages/dev-server/test-plugins/reviews/dashboard/index.tsx)
- [packages/dev-server/vite.config.mts](packages/dev-server/vite.config.mts)
- [packages/graphiql-plugin/package.json](packages/graphiql-plugin/package.json)

</details>



## Purpose and Scope

This document describes the technical architecture of the modern React-based Dashboard in Vendure. It covers the core technology stack, build system, data fetching patterns, routing infrastructure, and UI component libraries. The Dashboard represents a next-generation administrative interface built with React 19, Vite 7, and modern React patterns.

For information about extending the Dashboard with custom functionality, see [Dashboard Extension API](#6.2.2). For details about the legacy Angular-based Admin UI, see [Legacy Admin UI (Angular)](#6.1). For the UI extension authoring library, see [UI Devkit](#6.3).

---

## Technology Stack Overview

The Dashboard is built on a modern React technology stack that emphasizes type safety, performance, and developer experience. The core technologies work together to provide a robust foundation for building complex administrative interfaces.

```mermaid
graph TB
    subgraph "Runtime Layer"
        React["React 19.2.4<br/>UI Rendering"]
        ReactDOM["react-dom 19.2.4<br/>DOM Integration"]
    end
    
    subgraph "Build System"
        Vite["Vite 7.3.1<br/>Build Tool & Dev Server"]
        ViteReact["@vitejs/plugin-react 5.2.0<br/>Fast Refresh"]
        ViteDTS["vite-plugin-dts 4.5.4<br/>Type Definitions"]
        TanstackRouterPlugin["@tanstack/router-plugin 1.166.0<br/>Route Generation"]
    end
    
    subgraph "Data Fetching"
        TanstackQuery["@tanstack/react-query 5.91.0<br/>Server State Management"]
        QueryDevtools["@tanstack/react-query-devtools 5.91.0<br/>Query Inspector"]
        GraphQLClient["awesome-graphql-client 3.0.0<br/>GraphQL Client"]
        GQLTada["gql.tada 1.8.13<br/>Type-safe GraphQL"]
    end
    
    subgraph "Routing & Navigation"
        TanstackRouter["@tanstack/react-router 1.166.0<br/>Type-safe Routing"]
        RouterDevtools["@tanstack/router-devtools 1.166.0<br/>Router Inspector"]
    end
    
    subgraph "UI Components"
        RadixUI["@vendure-io/ui 1.0.5<br/>Design System Components"]
        Tailwind["tailwindcss 4.2.2<br/>Utility-first CSS"]
        TailwindVite["@tailwindcss/vite 4.2.2<br/>Vite Integration"]
        LucideReact["lucide-react 0.475.0<br/>Icon System"]
        Motion["motion 12.38.0<br/>Animation Library"]
    end
    
    subgraph "Internationalization"
        Lingui["@lingui/react 5.9.3<br/>i18n Framework"]
        LinguiCLI["@lingui/cli 5.9.3<br/>Message Extraction"]
        LinguiVite["@lingui/vite-plugin 5.9.3<br/>Build Integration"]
    end
    
    subgraph "Forms & Validation"
        ReactHookForm["react-hook-form 7.71.0<br/>Form Management"]
        Zod["zod 3.25.0<br/>Schema Validation"]
        HookformResolvers["@hookform/resolvers 5.0.0<br/>Zod Integration"]
    end
    
    React --> Vite
    ReactDOM --> Vite
    TanstackQuery --> React
    TanstackRouter --> React
    RadixUI --> React
    Lingui --> React
    ReactHookForm --> React
    
    Vite --> ViteReact
    Vite --> ViteDTS
    Vite --> TanstackRouterPlugin
    Vite --> LinguiVite
    Vite --> TailwindVite
    
    TanstackQuery --> GraphQLClient
    GraphQLClient --> GQLTada
```

**Sources:** [packages/dashboard/package.json:63-131]()

---

## Build Architecture and Integration Modes

The Dashboard supports multiple build targets, managed through Vite and TypeScript configurations. This architecture enables the Dashboard to be used as a standalone application or integrated into a Vendure server via a specialized plugin.

### Build Targets and Commands

The Dashboard build process is split into several specific tasks defined in the `package.json` scripts:

| Target | Command | Purpose |
|--------|---------|---------|
| **Standalone** | `npm run build:standalone` | Generates a production build of the Dashboard as a standalone web application using Vite [packages/dashboard/package.json:18](). |
| **Vite Plugin** | `npm run build:vite` | Compiles the Vite-specific integration logic used by developers to host the Dashboard during development [packages/dashboard/package.json:19](). |
| **Server Plugin** | `npm run build:plugin` | Compiles the Express middleware and NestJS plugin code that allows Vendure to serve the Dashboard in production [packages/dashboard/package.json:20](). |

### Package Exports

The Dashboard package uses modern Node.js exports to provide clear entry points for different consumers:

```json
"exports": {
    ".": {
        "types": "./src/lib/index.d.ts",
        "import": "./src/lib/index.ts",
        "require": "./src/lib/index.ts"
    },
    "./plugin": {
        "types": "./dist/plugin/index.d.ts",
        "import": "./dist/plugin/index.js",
        "require": "./dist/plugin/index.js"
    },
    "./vite": {
        "types": "./dist/vite/index.d.ts",
        "import": "./dist/vite/index.js",
        "require": "./dist/vite/index.js"
    }
}
```

**Sources:** [packages/dashboard/package.json:39-55]()

---

## Type-Safe GraphQL with gql.tada

The Dashboard uses `gql.tada` for type-safe GraphQL operations. This library provides TypeScript types directly from GraphQL strings without a separate code generation step for every query change.

### The gql.tada Pipeline

The `vendureDashboardPlugin` includes a `gqlTadaPlugin` which configures the environment for type-safe GraphQL [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:14]().

1. **Schema Introspection**: The `adminApiSchemaPlugin` fetches the current Admin API schema [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:10]().
2. **Type Generation**: The `codegen:gql-tada` script generates the initial `introspection_types` used by the editor [package.json:23]().
3. **Environment Setup**: A `graphql-env.d.ts` file is maintained containing the full introspection result of the Admin API [packages/dashboard/src/lib/graphql/graphql-env.d.ts:4-17]().

### Developer Experience

By using `gql.tada`, developers get:
- **Autocomplete**: IDE support for GraphQL fields based on the actual server schema.
- **Type Inference**: Variables and result sets are automatically typed in React components.
- **Validation**: GraphQL syntax and schema errors are caught at compile time.

**Sources:** [packages/dashboard/package.json:109](), [package.json:47](), [packages/dashboard/vite/vite-plugin-gql-tada.ts:1-10]()

---

## Data Fetching and Routing

The Dashboard architecture relies on the Tanstack ecosystem for its core infrastructure, specifically Tanstack Query for data and Tanstack Router for navigation.

### Tanstack Query (Server State)

Tanstack Query manages all asynchronous state. It handles caching, background refetching, and state synchronization with the Vendure Admin API.
- **Version**: 5.91.0 [packages/dashboard/package.json:81]().
- **Integration**: Works alongside `awesome-graphql-client` to execute type-safe queries [packages/dashboard/package.json:103]().

### Tanstack Router (Navigation)

Tanstack Router provides a type-safe routing solution where routes are defined as objects and the route tree is generated automatically.
- **Plugin**: The `@tanstack/router-plugin/vite` is integrated into the Dashboard's Vite pipeline to handle route generation [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:3]().
- **Type Safety**: Ensures that links and navigation calls use valid paths and parameters [packages/dashboard/package.json:83]().

**Sources:** [packages/dashboard/package.json:81-86](), [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:181-185]()

---

## Dashboard Extension System

A key architectural feature is the ability for Vendure plugins to inject custom UI into the Dashboard. This is handled via the `defineDashboardExtension` function.

### Extension Registration Flow

The `globalRegistry` acts as a central store for all registered extensions [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:2]().

```mermaid
graph TD
    subgraph "Extension Definition"
        Define["defineDashboardExtension(config)"]
    end

    subgraph "Global Registry"
        Registry["globalRegistry"]
        NavMod["navMenuModifiers"]
        Callbacks["registerDashboardExtensionCallbacks"]
    end

    subgraph "Execution Phase"
        Execute["executeDashboardExtensionCallbacks()"]
        Phase1["Phase 1: Register Components"]
        Phase2["Phase 2: Apply Nav Modifiers"]
    end

    Define -->|Add Callback| Callbacks
    Execute --> Phase1
    Phase1 -->|Iterate| Callbacks
    Phase1 -->|Register| NavMod
    Phase1 -->|Register| Layout["ActionBar / PageBlocks"]
    Phase2 -->|Apply| NavMod
    Phase2 -->|Output| FinalNav["Final NavMenuConfig"]
```

### Extension Capabilities

The `DashboardExtension` interface allows developers to customize:
- **Routes**: Custom pages and views [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:42]().
- **Nav Sections**: Adding or reordering items in the sidebar [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:74]().
- **Page Blocks**: Injecting components into existing detail pages [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:79]().
- **Action Bar**: Adding buttons to the top action area [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:84]().
- **Custom Forms**: Registering custom field components [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:100]().

**Sources:** [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:89-132](), [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:37-131]()

---

## Build Pipeline and Vite Integration

The Dashboard uses a highly customized Vite configuration to bridge the gap between the Dashboard source and the Vendure server configuration.

### vendureDashboardPlugin

The `vendureDashboardPlugin` is the primary entry point for the Dashboard's build and dev logic [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:168](). It orchestrates several sub-plugins:

- **configLoaderPlugin**: Introspects the `vendureConfigPath` to understand the server's setup (custom fields, plugins, etc.) [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:11]().
- **adminApiSchemaPlugin**: Generates or fetches the GraphQL schema required for `gql.tada` [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:10]().
- **dashboardMetadataPlugin**: Scans for installed Vendure plugins that contain Dashboard extensions [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:13]().
- **uiConfigPlugin**: Passes UI-specific configuration from the server to the Dashboard frontend [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:21]().

**Sources:** [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:168-200](), [packages/dashboard/vite.config.mts:37-43]()

---


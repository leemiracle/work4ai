<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 7 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js_modules/.gitignore](js_modules/.gitignore)
- [js_modules/.yarn/plugins/@yarnpkg/plugin-engines.cjs](js_modules/.yarn/plugins/@yarnpkg/plugin-engines.cjs)
- [js_modules/app-oss/build.sh](js_modules/app-oss/build.sh)
- [js_modules/app-oss/next.config.js](js_modules/app-oss/next.config.js)
- [js_modules/app-oss/package.json](js_modules/app-oss/package.json)
- [js_modules/app-oss/typings.d.ts](js_modules/app-oss/typings.d.ts)
- [js_modules/dg-docs-components/package.json](js_modules/dg-docs-components/package.json)
- [js_modules/package.json](js_modules/package.json)
- [js_modules/ui-components/.storybook/main.mjs](js_modules/ui-components/.storybook/main.mjs)
- [js_modules/ui-components/.storybook/preview.tsx](js_modules/ui-components/.storybook/preview.tsx)
- [js_modules/ui-components/package.json](js_modules/ui-components/package.json)
- [js_modules/ui-components/src/components/Popover.tsx](js_modules/ui-components/src/components/Popover.tsx)
- [js_modules/ui-components/src/components/ProductTour.tsx](js_modules/ui-components/src/components/ProductTour.tsx)
- [js_modules/ui-components/src/components/__stories__/Box.stories.tsx](js_modules/ui-components/src/components/__stories__/Box.stories.tsx)
- [js_modules/ui-components/src/components/__stories__/Menu.stories.tsx](js_modules/ui-components/src/components/__stories__/Menu.stories.tsx)
- [js_modules/ui-components/src/components/__stories__/TagSelector.stories.tsx](js_modules/ui-components/src/components/__stories__/TagSelector.stories.tsx)
- [js_modules/ui-components/src/components/__stories__/TokenizingField.stories.tsx](js_modules/ui-components/src/components/__stories__/TokenizingField.stories.tsx)
- [js_modules/ui-components/src/components/__stories__/css/MiddleTruncate.module.css](js_modules/ui-components/src/components/__stories__/css/MiddleTruncate.module.css)
- [js_modules/ui-components/src/components/css/ProductTour.module.css](js_modules/ui-components/src/components/css/ProductTour.module.css)
- [js_modules/ui-components/typings.d.ts](js_modules/ui-components/typings.d.ts)
- [js_modules/ui-core/.storybook/preview.tsx](js_modules/ui-core/.storybook/preview.tsx)
- [js_modules/ui-core/package.json](js_modules/ui-core/package.json)
- [js_modules/ui-core/src/asset-graph/AssetEdges.tsx](js_modules/ui-core/src/asset-graph/AssetEdges.tsx)
- [js_modules/ui-core/src/code-location/component-form/index.tsx](js_modules/ui-core/src/code-location/component-form/index.tsx)
- [js_modules/ui-core/src/code-location/component-form/validate.ts](js_modules/ui-core/src/code-location/component-form/validate.ts)
- [js_modules/ui-core/src/code-location/component-form/widgets.tsx](js_modules/ui-core/src/code-location/component-form/widgets.tsx)
- [js_modules/ui-core/src/code-location/css/CodeLocationComponentInstancesSubtab.module.css](js_modules/ui-core/src/code-location/css/CodeLocationComponentInstancesSubtab.module.css)
- [js_modules/ui-core/src/graph/ExternalConnectionNode.tsx](js_modules/ui-core/src/graph/ExternalConnectionNode.tsx)
- [js_modules/ui-core/src/instance/InstanceConfig.tsx](js_modules/ui-core/src/instance/InstanceConfig.tsx)
- [js_modules/ui-core/tsconfig.workers.json](js_modules/ui-core/tsconfig.workers.json)
- [js_modules/ui-core/typings.d.ts](js_modules/ui-core/typings.d.ts)
- [js_modules/ui-core/worker-typings.d.ts](js_modules/ui-core/worker-typings.d.ts)
- [js_modules/yarn.lock](js_modules/yarn.lock)

</details>



## Purpose and Scope

This document describes the Dagster UI system, which provides a web-based interface for interacting with Dagster deployments. The UI is a React application that communicates with the Dagster backend through a GraphQL API layer. This page covers the overall architecture, key components, and data flow patterns.

For detailed information about specific aspects of the UI:
- **Frontend Architecture**: Explain the React application structure, package organization (`ui-core`, `ui-components`, `app-oss`), and build system. See [Frontend Architecture](#7.1).
- **Component Library and Design System**: Document the `@dagster-io/ui-components` library and shared design patterns. See [Component Library and Design System](#7.2).
- **GraphQL Client and State Management**: Explain Apollo Client integration, GraphQL code generation, and frontend state management. See [GraphQL Client and State Management](#7.3).
- **Asset and Run Visualization**: Document how the UI visualizes asset graphs, run execution, and lineage. See [Asset and Run Visualization](#7.4).

For the GraphQL API implementation details, see [GraphQL API](#6).

## System Overview

The Dagster UI is a multi-layered system that separates presentation logic (React frontend) from business logic (Python backend) through a GraphQL API boundary. The architecture follows a client-server pattern where the UI queries and mutates data through GraphQL operations.

### UI Package Organization

The frontend codebase is managed as a monorepo using Yarn workspaces [js_modules/package.json:1-15](). It is divided into several specialized packages:

| Package | Role | Key Technology |
|---------|------|----------------|
| `@dagster-io/ui-core` | Core application logic, views, and state management | React, Apollo, Recoil |
| `@dagster-io/ui-components` | Shared design system and UI primitive library | React, BlueprintJS, Radix UI |
| `@dagster-io/app-oss` | The Open Source (OSS) distribution shell | Next.js |
| `@dagster-io/dg-docs-components` | Components used for documentation rendering | React |

Sources: `js_modules/ui-core/package.json:1-6`(), `js_modules/ui-components/package.json:1-5`(), `js_modules/app-oss/package.json:1-6`()

### UI System Architecture

```mermaid
graph TB
    subgraph "Browser"
        ["app-oss (Next.js Shell)"]
        ["ui-core (Application Logic)"]
        ["ui-components (Design System)"]
        ["Apollo Client (State/GraphQL)"]
    end
    
    subgraph "Build System"
        ["Yarn Workspaces"]
        ["TypeScript (tsc)"]
        ["Webpack / Next Build"]
    end
    
    subgraph "Backend Services (Python)"
        ["dagster-graphql (API)"]
        ["DagsterInstance (Storage)"]
        ["User Code Locations"]
    end
    
    ["app-oss (Next.js Shell)"] --> ["ui-core (Application Logic)"]
    ["ui-core (Application Logic)"] --> ["ui-components (Design System)"]
    ["ui-core (Application Logic)"] --> ["Apollo Client (State/GraphQL)"]
    ["Apollo Client (State/GraphQL)"] -- "GraphQL Operations" --> ["dagster-graphql (API)"]
    ["dagster-graphql (API)"] --> ["DagsterInstance (Storage)"]
    ["dagster-graphql (API)"] --> ["User Code Locations"]
```

Sources: `js_modules/app-oss/package.json:7-15`(), `js_modules/ui-core/package.json:31-43`(), `js_modules/app-oss/next.config.js:13-17`()

## Core Frontend Infrastructure

### Design System and Primitives
The UI relies on a centralized design system in `@dagster-io/ui-components`. This package wraps third-party libraries like BlueprintJS and Radix UI to provide a consistent look and feel [js_modules/ui-components/package.json:26-40](). It includes foundational components like `Box`, `Button`, `Colors`, and `Typography` [js_modules/ui-core/src/code-location/component-form/widgets.tsx:1-9]().

### GraphQL Integration
The UI uses Apollo Client for data fetching [js_modules/ui-core/package.json:32](). Type safety is maintained through code generation, where `.graphql` files are compiled into TypeScript types [js_modules/ui-core/package.json:18-26](). The application handles various asset-related and run-related queries to populate its views.

### Configuration Forms
A significant feature is the dynamic generation of forms based on JSON schemas, primarily used for managing components in code locations. This uses `react-jsonschema-form` (RJSF) [js_modules/ui-core/src/code-location/component-form/index.tsx:1-4]().
- **Custom Widgets**: Dagster provides custom templates like `FieldTemplate` and `ObjectFieldTemplate` to integrate RJSF with the internal design system [js_modules/ui-core/src/code-location/component-form/widgets.tsx:150-224]().
- **Validation**: Due to Content Security Policy (CSP) restrictions on `unsafe-eval`, Dagster implements a lightweight custom validator `isFormDataValid` to bypass Ajv's JIT compilation [js_modules/ui-core/src/code-location/component-form/validate.ts:1-14]().

## Visualization Components

### Asset Graph and Edges
The UI visualizes complex asset relationships using SVG-based graphing. To maintain performance with large graphs, the `AssetEdges` component uses a Web Worker via `useWorker` to calculate which edges are visible within the current viewport [js_modules/ui-core/src/asset-graph/AssetEdges.tsx:151-177]().

```mermaid
graph TD
    ["AssetEdges Component"] -- "Viewport Data" --> ["getEdgesToShow (Worker)"]
    ["getEdgesToShow (Worker)"] -- "Filtering Logic" --> ["Visible Edges Set"]
    ["Visible Edges Set"] -- "Render" --> ["SVG Path Elements"]
    
    subgraph "Worker Logic (getEdgesToShow)"
        ["doesViewportContainEdge"]
        ["isOverlapping1D"]
        ["MAX_EDGES (200) limit"]
    end
```

Sources: `js_modules/ui-core/src/asset-graph/AssetEdges.tsx:9-106`()

### Code Location Management
The UI provides specialized views for managing code locations and their component instances. This includes CSS-module based layouts for subtabs and reload overlays [js_modules/ui-core/src/code-location/css/CodeLocationComponentInstancesSubtab.module.css:1-49]().

## Build and Development Workflow

The UI build process is orchestrated through Yarn and Next.js:
- **Development**: `yarn start` in `app-oss` launches a Next.js development server with API rewrites to a backend origin [js_modules/app-oss/next.config.js:63-85]().
- **Production**: The `build.sh` script in `app-oss` generates a static export [js_modules/app-oss/package.json:59](), [js_modules/app-oss/next.config.js:10]().
- **Static Assets**: Support for various file types (SVG, PNG, MP4) is configured via Webpack loaders and TypeScript declarations [js_modules/ui-core/typings.d.ts:9-91](), [js_modules/app-oss/next.config.js:29-42]().

Sources: `js_modules/app-oss/package.json:57-67`(), `js_modules/yarn.lock:1-15`()

---


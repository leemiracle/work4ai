<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 11 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/feedback/FeedbackValue.tsx](ui/app/components/feedback/FeedbackValue.tsx)
- [ui/app/components/feedback/FeedbackValueItem.tsx](ui/app/components/feedback/FeedbackValueItem.tsx)
- [ui/app/components/icons/Icons.tsx](ui/app/components/icons/Icons.tsx)
- [ui/app/components/layout/ActionBar.tsx](ui/app/components/layout/ActionBar.tsx)
- [ui/app/components/layout/BasicInfoLayout.tsx](ui/app/components/layout/BasicInfoLayout.tsx)
- [ui/app/components/layout/ContentLayout.tsx](ui/app/components/layout/ContentLayout.tsx)
- [ui/app/components/layout/TensorZeroStatusIndicator.tsx](ui/app/components/layout/TensorZeroStatusIndicator.tsx)
- [ui/app/components/layout/app.sidebar.tsx](ui/app/components/layout/app.sidebar.tsx)
- [ui/app/components/ui/breadcrumb.tsx](ui/app/components/ui/breadcrumb.tsx)
- [ui/app/components/ui/checkbox.tsx](ui/app/components/ui/checkbox.tsx)
- [ui/app/components/ui/error/ErrorAppShell.tsx](ui/app/components/ui/error/ErrorAppShell.tsx)
- [ui/app/components/ui/error/ErrorContent.tsx](ui/app/components/ui/error/ErrorContent.tsx)
- [ui/app/components/ui/error/ErrorContentPrimitives.tsx](ui/app/components/ui/error/ErrorContentPrimitives.tsx)
- [ui/app/components/ui/error/ErrorDialog.stories.tsx](ui/app/components/ui/error/ErrorDialog.stories.tsx)
- [ui/app/components/ui/sidebar.tsx](ui/app/components/ui/sidebar.tsx)
- [ui/app/components/ui/tooltip.tsx](ui/app/components/ui/tooltip.tsx)
- [ui/app/providers/app-providers.tsx](ui/app/providers/app-providers.tsx)
- [ui/app/root.tsx](ui/app/root.tsx)
- [ui/app/routes.ts](ui/app/routes.ts)
- [ui/app/routes/api/curated_inferences/count.route.ts](ui/app/routes/api/curated_inferences/count.route.ts)
- [ui/app/routes/api/tensorzero/status.ts](ui/app/routes/api/tensorzero/status.ts)
- [ui/app/routes/autopilot/layout.tsx](ui/app/routes/autopilot/layout.tsx)
- [ui/app/routes/index.tsx](ui/app/routes/index.tsx)
- [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx](ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx)
- [ui/app/tailwind.css](ui/app/tailwind.css)
- [ui/app/utils/api-key-override.server.test.ts](ui/app/utils/api-key-override.server.test.ts)
- [ui/app/utils/api-key-override.server.ts](ui/app/utils/api-key-override.server.ts)
- [ui/app/utils/get-tensorzero-client.server.ts](ui/app/utils/get-tensorzero-client.server.ts)
- [ui/app/utils/icon.tsx](ui/app/utils/icon.tsx)
- [ui/app/utils/tensorzero/errors.test.ts](ui/app/utils/tensorzero/errors.test.ts)
- [ui/app/utils/tensorzero/errors.ts](ui/app/utils/tensorzero/errors.ts)
- [ui/e2e_tests/error-boundaries.spec.ts](ui/e2e_tests/error-boundaries.spec.ts)

</details>



The TensorZero User Interface is a React-based web application that provides visualization, monitoring, and management capabilities for the TensorZero Gateway. It enables users to explore inference results, manage evaluations, curate datasets, and monitor model performance through an interactive dashboard.

For information about the Gateway API endpoints that power the UI, see [Gateway Service](#3). For details on the underlying data storage, see [Data Management](#8).

## Purpose and Scope

The UI serves as the primary visual interface for:
- **Observability**: Viewing and analyzing inference requests, model usage, and latency metrics.
- **Evaluation Management**: Running evaluations, viewing results, and providing human feedback.
- **Dataset Curation**: Creating, editing, and managing training datasets.
- **Configuration & Autopilot**: Live editing of `tensorzero.toml` and interacting with the Autopilot autonomous agent.

This document covers the UI application architecture, routing structure, key components, and integration with the Gateway's internal API endpoints.

## Architecture Overview

The UI is a React application (using React Router 7) that communicates with the TensorZero Gateway. It leverages `tensorzero-node` bindings for certain server-side operations and uses a custom `TensorZeroClient` for API interactions.

### Code-to-System Mapping: Client Layer

```mermaid
graph TB
    subgraph "Browser / Frontend"
        UI_Comp["React Components<br/>(ui/app/components/*)"]
        Routes["Route Handlers<br/>(ui/app/routes/*)"]
    end

    subgraph "Data Access Layer"
        TZ_Client["getTensorZeroClient()<br/>[ui/app/utils/tensorzero.server.ts]"]
        Node_Bindings["tensorzero-node<br/>[crates/tensorzero-node]"]
    end

    subgraph "External Services"
        Gateway["TensorZero Gateway API<br/>(:4000)"]
        ClickHouse["ClickHouse DB<br/>(Observability)"]
    end

    UI_Comp --> Routes
    Routes --> TZ_Client
    TZ_Client --> Gateway
    Routes --> Node_Bindings
    Node_Bindings --> ClickHouse
```

**Sources**: [ui/app/utils/tensorzero.server.ts:1-10](), [ui/app/root.tsx:17-40](), [ui/app/routes/index.tsx:129-145]()

## Technology Stack

- **Framework**: React 19 with React Router 7. [ui/package.json:1-30]()
- **Styling**: Tailwind CSS 4 for utility-first styling and theme configuration. [ui/app/tailwind.css:1-188]()
- **State & Data**: Zod for schema validation, React Query for data fetching. [ui/app/utils/tensorzero/errors.ts:3-45](), [ui/app/providers/app-providers.tsx:35-40]()
- **Build System**: Multi-stage Docker build process. [ui/Dockerfile:1-111]()
- **Icons**: Custom SVG wrappers and Lucide React. [ui/app/components/icons/Icons.tsx:1-85]()

## Application Structure and Routing

The UI follows a file-based routing convention managed by `ui/app/routes.ts`.

### Code-to-System Mapping: Route Architecture

```mermaid
graph TD
    Root["index.tsx<br/>(Dashboard)"]
    
    subgraph "Observability"
        Inferences["observability/inferences/$inference_id<br/>[ui/app/routes/observability/inferences/$inference_id/route.tsx]"]
        Functions["observability/functions/$function_name<br/>[ui/app/routes/observability/functions/$function_name/route.tsx]"]
        Episodes["observability/episodes/$episode_id<br/>[ui/app/routes/observability/episodes/$episode_id/route.tsx]"]
    end

    subgraph "Resources"
        Datasets["datasets/$dataset_name<br/>[ui/app/routes/datasets/$dataset_name/route.tsx]"]
        Config["config<br/>[ui/app/routes/config/route.tsx]"]
        Autopilot["autopilot/sessions/$session_id<br/>[ui/app/routes/autopilot/sessions/$session_id/route.tsx]"]
    end

    Root --> Inferences
    Root --> Functions
    Root --> Datasets
    Root --> Config
    Root --> Autopilot
```

**Sources**: [ui/app/routes.ts:8-205](), [ui/app/components/layout/app.sidebar.tsx:51-122]()

### Key Child Pages

- **[UI Application Structure](#11.1)**: Documents the React Router architecture, the `tensorzero-node` bindings, and the Docker multi-stage build process.
- **[Dashboard and Navigation](#11.2)**: Describes the navigation layout, environment variable configuration, and the primary `AppSidebar`.
- **[Observability Views](#11.3)**: Focuses on inference details, model usage, and feedback visualization.
- **[Evaluation and Dataset Views](#11.4)**: Documents the interfaces for managing datasets, creating datapoints, and launching evaluation runs.
- **[Config Editor and Autopilot UI](#11.5)**: Details the in-browser TOML editor and the Autopilot agent interaction interface.

## Error Handling and Infrastructure Monitoring

The UI includes robust error boundaries and infrastructure monitoring to detect issues with the Gateway or ClickHouse.

- **InfraErrorType**: Categorizes failures like `GATEWAY_UNAVAILABLE` or `CLICKHOUSE_UNAVAILABLE`. [ui/app/utils/tensorzero/errors.ts:15-21]()
- **TensorZeroStatusIndicator**: A sidebar component that monitors Gateway connectivity and version parity between the UI and server. [ui/app/components/layout/TensorZeroStatusIndicator.tsx:12-41]()
- **ErrorDialog**: A global modal that displays infrastructure errors while allowing limited UI interaction. [ui/app/root.tsx:200-209]()

**Sources**: [ui/app/utils/tensorzero/errors.ts:109-170](), [ui/app/components/layout/TensorZeroStatusIndicator.tsx:28-41]()

## Key Layout Components

- **AppSidebar**: The primary navigation component, providing access to Observability, Evaluations, Optimization, and Resources. [ui/app/components/layout/app.sidebar.tsx:124-210]()
- **ContentLayout**: Manages the main viewport, including dynamic page titles based on breadcrumbs. [ui/app/components/layout/ContentLayout.tsx:3-19]()
- **BasicInfo**: A standardized component for displaying metadata for inferences, episodes, and functions. [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx:69-181]()

**Sources**: [ui/app/components/layout/app.sidebar.tsx:51-122](), [ui/app/components/layout/ContentLayout.tsx:3-9]()

---


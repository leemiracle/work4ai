<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 7 Frontend System · fetched 2026-11-19 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-frontend/package-lock.json](apps/opik-frontend/package-lock.json)
- [apps/opik-frontend/package.json](apps/opik-frontend/package.json)
- [apps/opik-frontend/src/constants/filters.test.ts](apps/opik-frontend/src/constants/filters.test.ts)
- [apps/opik-frontend/src/lib/traces.test.ts](apps/opik-frontend/src/lib/traces.test.ts)
- [apps/opik-frontend/src/lib/traces.ts](apps/opik-frontend/src/lib/traces.ts)
- [apps/opik-frontend/src/lib/utils.test.ts](apps/opik-frontend/src/lib/utils.test.ts)
- [apps/opik-frontend/src/lib/utils.ts](apps/opik-frontend/src/lib/utils.ts)
- [apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/detector.test.ts](apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/detector.test.ts)
- [apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/detector.ts](apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/detector.ts)
- [apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/mapper.test.ts](apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/mapper.test.ts)
- [apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/mapper.ts](apps/opik-frontend/src/shared/PrettyLLMMessage/llmMessages/providers/openai/mapper.ts)
- [apps/opik-frontend/src/shared/SyntaxHighlighter/quickFilterPaths.test.ts](apps/opik-frontend/src/shared/SyntaxHighlighter/quickFilterPaths.test.ts)
- [apps/opik-frontend/src/shared/SyntaxHighlighter/quickFilterPaths.ts](apps/opik-frontend/src/shared/SyntaxHighlighter/quickFilterPaths.ts)
- [apps/opik-frontend/src/v2/pages-shared/dashboards/widgets/shared/ProjectWidgetFiltersSection/ProjectWidgetFiltersSection.tsx](apps/opik-frontend/src/v2/pages-shared/dashboards/widgets/shared/ProjectWidgetFiltersSection/ProjectWidgetFiltersSection.tsx)
- [apps/opik-frontend/src/v2/pages-shared/traces/TraceDetailsPanel/TraceTreeViewer/helpers.test.ts](apps/opik-frontend/src/v2/pages-shared/traces/TraceDetailsPanel/TraceTreeViewer/helpers.test.ts)
- [apps/opik-frontend/src/v2/pages-shared/traces/TraceDetailsPanel/TraceTreeViewer/helpers.ts](apps/opik-frontend/src/v2/pages-shared/traces/TraceDetailsPanel/TraceTreeViewer/helpers.ts)

</details>



The frontend is a React/TypeScript single-page application (SPA) for the Opik LLM observability platform. Located at `apps/opik-frontend/`, it provides the user interface for viewing traces, managing datasets, running experiments, configuring agents, and interacting with the Ollie AI assistant. The system is built using modern web technologies, prioritizing type safety with TypeScript, high performance through virtualization, and state management via Zustand and TanStack Query.

For details on specific subsystems, see the child pages below:
- [Application Architecture and Feature Toggles](#7.1)
- [Data Table and Logs/Experiments Pages](#7.2)
- [LLM Provider and Playground](#7.3)
- [Trace Visualization and Message Rendering](#7.4)
- [Agent Configuration and Onboarding UI](#7.5)
- [Ollie AI Assistant](#7.6)
- [Alerts, Dashboards and Signals UI](#7.7)

Sources: [apps/opik-frontend/package.json:1-30]()

## Technology Stack and Build System

The frontend utilizes a toolchain centered around Vite for fast development and optimized production builds, alongside TanStack Router for type-safe routing and TanStack Table for headless data grids.

| Category | Library | Role |
| :--- | :--- | :--- |
| **Framework** | `react` (v18.3.1) | Component-based UI rendering [apps/opik-frontend/package.json:78]() |
| **Routing** | `@tanstack/react-router` | Type-safe, file-based routing [apps/opik-frontend/package.json:44]() |
| **Data Fetching** | `@tanstack/react-query` | Server state management and caching [apps/opik-frontend/package.json:43]() |
| **State** | `zustand` | Lightweight global store for app-wide state [apps/opik-frontend/package.json:113]() |
| **Tables** | `@tanstack/react-table` | Headless logic for complex data grids [apps/opik-frontend/package.json:45]() |
| **Styling** | `tailwindcss` | Utility-first CSS framework [apps/opik-frontend/package.json:153]() |
| **Build Tool** | `vite` | Next-generation frontend tooling [apps/opik-frontend/package.json:155]() |

Sources: [apps/opik-frontend/package.json:28-132]()

## Architectural Overview

The application follows a modular architecture separating routing, state management, layout rendering, and feature modules. 

Title: Frontend System Architecture Overview
```mermaid
graph TD
    subgraph "RoutingAndWorkspace"
        Root["rootRoute"]
        WSGuard["WorkspaceGuard"]
        Router["TanStackRouter"]
    end

    subgraph "StateManagement"
        Query["TanStackQueryServerState"]
        Zustand["ZustandAppStore"]
        URL["QueryParamsState"]
    end

    subgraph "FeatureModules"
        Traces["LogsAndExperimentsPages"]
        Playground["LLMProviderAndPlayground"]
        TraceVis["TraceVisualizationAndMessages"]
        Agents["AgentConfigurationAndRunner"]
        Ollie["OllieAIAssistant"]
        Alerts["AlertsAndDashboards"]
    end

    Root --> WSGuard
    WSGuard --> Router
    Router --> Query
    Router --> Zustand
    Router --> URL
    Router --> Traces
    Router --> Playground
    Router --> TraceVis
    Router --> Agents
    Router --> Ollie
    Router --> Alerts
```

Sources: [apps/opik-frontend/package.json:1-178](), [apps/opik-frontend/src/lib/utils.ts:1-55]()

## Major Feature Areas

### 7.1 Application Architecture and Feature Toggles
Covers the Vite build system, React architecture, feature toggles provider (`feature-toggles-provider`), API client integration, v1/v2 router configuration, workspace gating, Comet plugins, permission handling, and analytics.
For details, see [Application Architecture and Feature Toggles](#7.1).

### 7.2 Data Table and Logs/Experiments Pages
Details the reusable `DataTable` component, `ColumnData`, `COLUMN_TYPE`, filter chips, and specific page views including `TracesSpansTab`, `ThreadsTab`, and Experiments/Datasets/Compare pages.
For details, see [Data Table and Logs/Experiments Pages](#7.2).

### 7.3 LLM Provider and Playground
Explores `PROVIDER_TYPE`/`PROVIDER_MODEL_TYPE`, model selection and capabilities, `PromptModelSettings` configurations, `PlaygroundStore`, and Playground page streaming.
For details, see [LLM Provider and Playground](#7.3).

### 7.4 Trace Visualization and Message Rendering
Examines `TraceMessages` rendering, `prettifyMessage` provider detection (`prettifyMessage`), media and attachment rendering, `TraceTreeViewer`, and `ThreadDetailsPanel`.
For details, see [Trace Visualization and Message Rendering](#7.4).

### 7.5 Agent Configuration and Onboarding UI
Covers `AgentConfigurationPage`, `AgentRunnerPage`, the `AgentOnboarding` quickstart flow, `BlueprintDiffDialog`, and pairing states.
For details, see [Agent Configuration and Onboarding UI](#7.5).

### 7.6 Ollie AI Assistant
Details `AssistantSidebar`, `OlliePage`, `useAssistantBackend`, `assistantBridge`, the `opik connect` pairing flow, and Ollie-powered widgets.
For details, see [Ollie AI Assistant](#7.6).

### 7.7 Alerts, Dashboards and Signals UI
Covers `AlertsPage`, `AddEditAlertPage` form schemas, webhook configuration UI, dashboards, saved queries, and `SignalsPage` agent insights.
For details, see [Alerts, Dashboards and Signals UI](#7.7).

Sources: [apps/opik-frontend/src/lib/traces.ts:1-50](), [apps/opik-frontend/src/lib/utils.ts:1-36]()

---


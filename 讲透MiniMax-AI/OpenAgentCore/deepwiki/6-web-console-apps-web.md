<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 6 Web Console (apps/web) · fetched 2026-12-14 -->

# Web Console (apps/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/DESIGN.md](apps/web/DESIGN.md)
- [apps/web/PRODUCT.md](apps/web/PRODUCT.md)
- [apps/web/README.md](apps/web/README.md)
- [apps/web/e2e/console.ts](apps/web/e2e/console.ts)
- [apps/web/e2e/fixture-console.mjs](apps/web/e2e/fixture-console.mjs)
- [apps/web/e2e/nodes.spec.ts](apps/web/e2e/nodes.spec.ts)
- [apps/web/e2e/overview-readiness.spec.ts](apps/web/e2e/overview-readiness.spec.ts)
- [apps/web/e2e/public-url.spec.ts](apps/web/e2e/public-url.spec.ts)
- [apps/web/src/ConsoleApp.tsx](apps/web/src/ConsoleApp.tsx)
- [apps/web/src/components/ConsoleSidebar.tsx](apps/web/src/components/ConsoleSidebar.tsx)
- [apps/web/src/components/Modal.tsx](apps/web/src/components/Modal.tsx)
- [apps/web/src/features/sandbox/NodeEditDialog.tsx](apps/web/src/features/sandbox/NodeEditDialog.tsx)
- [apps/web/src/features/sandbox/NodeEnrollment.tsx](apps/web/src/features/sandbox/NodeEnrollment.tsx)
- [apps/web/src/features/sandbox/SandboxManagerView.css](apps/web/src/features/sandbox/SandboxManagerView.css)
- [apps/web/src/features/sandbox/SandboxManagerView.tsx](apps/web/src/features/sandbox/SandboxManagerView.tsx)
- [apps/web/src/features/sandbox/SandboxSetupWizard.tsx](apps/web/src/features/sandbox/SandboxSetupWizard.tsx)
- [apps/web/src/features/sandbox/sandbox-wizard.css](apps/web/src/features/sandbox/sandbox-wizard.css)
- [apps/web/src/i18n/locales/en/navigation.ts](apps/web/src/i18n/locales/en/navigation.ts)
- [apps/web/src/i18n/locales/zh-CN/navigation.ts](apps/web/src/i18n/locales/zh-CN/navigation.ts)
- [apps/web/src/i18n/resources.ts](apps/web/src/i18n/resources.ts)
- [apps/web/src/lib/console-routes.ts](apps/web/src/lib/console-routes.ts)

</details>



The OpenAgentCore Web Console, located in `apps/web` [apps/web/README.md](), is a React-based administrative interface designed for managing a single OpenAgentCore deployment. Its primary purpose is to provide administrators with a comprehensive view of the service's health, sandbox capacity, project usage, and operational failures. It also facilitates the creation of projects, issuance of API keys, enrollment of execution nodes, and management of project assets.

This page provides a high-level overview of the console's product scope, design system, routing, internationalization (i18n), and key feature areas. Detailed technical information for each area is covered in dedicated child pages.

## Product Scope and User Experience

The console is built for administrators who have deployed OpenAgentCore. It offers a management tool akin to what a hosted API provider would use internally, focusing on service and project administration rather than acting as a development playground [apps/web/PRODUCT.md:11-21](). Key functionalities include monitoring service health, managing sandbox nodes, inspecting project resources (Agents, Environment templates, Skills, Files, Vaults, Session history), and administering projects and API keys [apps/web/PRODUCT.md:17-18]().

The console operates as a paired application (`services/web`) that connects to the Core service using the deployment's Core key for authentication [apps/web/PRODUCT.md:25](). It supports both Chinese and English UI, light and dark themes, and respects reduced motion settings [apps/web/PRODUCT.md:28]().

### Information Architecture

The console's information architecture is organized into three main groups: **Monitor**, **Resources**, and **Platform** [apps/web/PRODUCT.md:30-34]().

-   **Monitor**: Provides insights into the service's operational status, including an Overview (service status, running Sessions, sandbox slots, needs attention count, Session activity), Core metrics (execution slots, Turn queue, database latency), Agent metrics (requests, errors, duration, tokens), Sandbox metrics (hosted Runtimes, CPU/memory charts), and Request/Session logs [apps/web/PRODUCT.md:32]().
-   **Resources**: Manages various project-specific assets such as Agents, Environment templates, Skills, Files, and Vaults. Each resource list can be filtered by project and shows the creating API key. Detail pages allow inspection and deletion of resources [apps/web/PRODUCT.md:33]().
-   **Platform**: Handles core infrastructure management, including Projects and keys (project assets, usage, named keys), Nodes (node list, capacity, host figures, enrollment, editing, removal), and Settings (sandbox and scheduling, workspace storage, models and credentials, service and deployment configuration) [apps/web/PRODUCT.md:34]().

Sources:
- apps/web/PRODUCT.md:11-34
- apps/web/PRODUCT.md:17-18
- apps/web/PRODUCT.md:25
- apps/web/PRODUCT.md:28
- apps/web/PRODUCT.md:30-34
- apps/web/PRODUCT.md:32
- apps/web/PRODUCT.md:33
- apps/web/PRODUCT.md:34

## Design System and Styling

The console utilizes a well-defined design system to ensure a consistent and accessible user experience. This system specifies colors, typography, rounded corners, spacing, and component styles [apps/web/DESIGN.md:4-196]().

### Typography

The console defines various typographic styles for different elements, including `metric`, `display`, `headline`, `title`, `body`, `label`, and `mono`. These styles specify font families (primarily "IBM Plex Sans" and "Geist Mono Variable"), font sizes, weights, line heights, and letter spacing [apps/web/DESIGN.md:36-77]().

### Component Styling

Common UI components like cards, buttons (primary, outline, danger, ghost), input fields, selects, segmented controls, navigation items, and metric tiles have predefined styles. These styles leverage the color palette, typography, and spacing definitions to maintain visual harmony [apps/web/DESIGN.md:94-196]().

Sources:
- apps/web/DESIGN.md:4-196
- apps/web/DESIGN.md:36-77
- apps/web/DESIGN.md:94-196

## Console Routing and Internationalization

The console's navigation and content are managed through a routing system and support internationalization for English and Simplified Chinese.

### Routing

The console uses client-side routing to navigate between different views and feature areas. The `useConsoleNavigation` hook [apps/web/src/lib/console-navigation]() provides programmatic navigation capabilities. Routes are defined to map URLs to specific components, such as `/overview`, `/nodes`, `/sessions`, and various settings pages [apps/web/src/lib/console-routes.ts]().

### Internationalization (i18n)

The console supports multiple languages, with English and Simplified Chinese being the primary ones [apps/web/PRODUCT.md:28](). The `react-i18next` library is used for translation. Translation resources are organized by feature and language, for example, `apps/web/src/i18n/locales/en/navigation.ts` [apps/web/src/i18n/locales/en/navigation.ts]() and `apps/web/src/i18n/locales/zh-CN/navigation.ts` [apps/web/src/i18n/locales/zh-CN/navigation.ts](). The `useTranslation` hook [apps/web/src/features/sandbox/SandboxManagerView.tsx:5]() is used within components to retrieve translated strings.

Sources:
- apps/web/PRODUCT.md:28
- apps/web/src/features/sandbox/SandboxManagerView.tsx:5
- apps/web/src/i18n/locales/en/navigation.ts
- apps/web/src/i18n/locales/zh-CN/navigation.ts
- apps/web/src/lib/console-navigation
- apps/web/src/lib/console-routes.ts

## Feature Areas

The Web Console is divided into several key feature areas, each addressing specific administrative tasks.

### Sandbox Management UI

The Sandbox Management UI, primarily handled by the `SandboxManagerView` component [apps/web/src/features/sandbox/SandboxManagerView.tsx:26](), provides tools for managing sandbox nodes and deployments. This includes:

-   **Node Enrollment Wizard**: Guides administrators through adding new nodes, specifying capacity limits, and generating one-time enrollment commands [apps/web/src/features/sandbox/NodeEnrollment.tsx:61](). It checks host requirements and provides commands for installation and troubleshooting [apps/web/e2e/nodes.spec.ts:18-41]().
-   **Deployment Settings**: Configures the sandbox deployment, including the choice of backend (e.g., `microsandbox`, Docker, E2B), sandbox resource specifications (CPU, memory, disk), and runtime releases [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:100-115]().
-   **Rollout Summary**: Displays the status of node rollouts, indicating nodes that are ready, preparing, or have failed [apps/web/e2e/fixture-console.mjs:78-83]().
-   **Reset Controls**: Allows for resetting the sandbox deployment, which can involve retiring nodes and advancing generations [apps/web/e2e/fixture-console.mjs:63-67]().
-   **Node List/Detail**: Presents a list of enrolled nodes with their status, capacity, and host figures. Detailed views provide more information and options for editing or removing nodes [apps/web/src/features/sandbox/SandboxManagerView.tsx:18]().

For details, see [Sandbox Management UI](#6.1).

Sources:
- apps/web/e2e/fixture-console.mjs:63-67
- apps/web/e2e/fixture-console.mjs:78-83
- apps/web/e2e/nodes.spec.ts:18-41
- apps/web/src/features/sandbox/NodeEnrollment.tsx:61
- apps/web/src/features/sandbox/SandboxManagerView.tsx:18
- apps/web/src/features/sandbox/SandboxManagerView.tsx:26
- apps/web/src/features/sandbox/SandboxSetupWizard.tsx:100-115

### Overview, Metrics, and Monitoring Pages

These pages provide a high-level view of the system's health and performance.

-   **OverviewPage**: Presents a dashboard with service status, running sessions, sandbox slots, and a "Needs attention" count. It also includes a getting-started checklist for new deployments [apps/web/PRODUCT.md:32]().
-   **Core/Sandbox/Agent Metrics Pages**: Offer detailed metrics on Core's execution, sandbox usage, and agent performance, including requests, errors, duration, and token usage [apps/web/PRODUCT.md:32]().
-   **Fleet and Runtime History**: Provides historical data and trends for the overall fleet and individual runtime instances.

For details, see [Overview, Metrics, and Monitoring Pages](#6.2).

Sources:
- apps/web/PRODUCT.md:32

### Sessions, Resources, and Settings Views

This area covers the management of ongoing sessions, various system resources, and global console settings.

-   **Session Pages/Logs**: Displays a read-only log of all sessions, including their status and reasons for failure. Individual session pages provide detailed history and executor credentials for self-hosted sessions [apps/web/PRODUCT.md:32]().
-   **Executor Connection and Credentials Panels**: Manages connections and credentials for executors.
-   **Projects/API Keys**: Allows administrators to create and manage projects, issue API keys, and inspect project assets and usage [apps/web/PRODUCT.md:34]().
-   **Agents, Skills, Vaults, Templates**: Provides interfaces for managing these core resources, including viewing details and deleting assets [apps/web/PRODUCT.md:33]().
-   **System & Settings Pages**: Configures platform-wide settings, such as sandbox and scheduling policies, workspace storage, model and credential configurations, and service deployment parameters [apps/web/PRODUCT.md:34](). This includes displaying startup settings and installation details [apps/web/e2e/public-url.spec.ts:46-59]().

For details, see [Sessions, Resources, and Settings Views](#6.3).

Sources:
- apps/web/PRODUCT.md:32
- apps/web/PRODUCT.md:33
- apps/web/PRODUCT.md:34
- apps/web/e2e/public-url.spec.ts:46-59

### Console Frontend Infrastructure and Testing

This section describes the underlying technical architecture and testing methodologies for the console.

-   **Styling System**: The console uses a CSS-in-JS approach or similar, leveraging variables and predefined styles for consistency, as seen in `apps/web/DESIGN.md` [apps/web/DESIGN.md:4-196]() and `apps/web/src/features/sandbox/SandboxManagerView.css` [apps/web/src/features/sandbox/SandboxManagerView.css:1-98]().
-   **i18n Resources**: Internationalization is handled using `react-i18next`, with translation files located in `apps/web/src/i18n/locales` [apps/web/src/i18n/locales/zh-CN/navigation.ts]().
-   **Console Routes**: The application's navigation is managed by a routing system, with route definitions in `apps/web/src/lib/console-routes.ts` [apps/web/src/lib/console-routes.ts]().
-   **Query Layer**: Data fetching and state management are handled by a query layer, likely using a library like React Query, as indicated by `useQuery` and `useQueryClient` hooks [apps/web/src/features/sandbox/SandboxManagerView.tsx:3]().
-   **Playwright E2E with fixture-console**: End-to-end testing is performed using Playwright, with a custom `fixture-console.mjs` [apps/web/e2e/fixture-console.mjs:1-103]() that simulates the console server and Core API responses for deterministic testing [apps/web/e2e/console.ts:1-88]().
-   **Console Server (services/web)**: The console frontend is served by a backend component (`services/web`) that acts as a proxy, forwarding API requests to the Core service and handling authentication with the Core key [apps/web/PRODUCT.md:25]().

For details, see [Console Frontend Infrastructure and Testing](#6.4).

Sources:
- apps/web/DESIGN.md:4-196
- apps/web/PRODUCT.md:25
- apps/web/e2e/console.ts:1-88
- apps/web/e2e/fixture-console.mjs:1-103
- apps/web/src/features/sandbox/SandboxManagerView.css:1-99
- apps/web/src/features/sandbox/SandboxManagerView.tsx:3
- apps/web/src/i18n/locales/zh-CN/navigation.ts
- apps/web/src/lib/console-routes.ts

### Console Architecture Overview

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        A[React Frontend] --> B(Routing: console-routes.ts)
        B --> C{Feature Areas}
        C --> C1(Sandbox Management UI)
        C --> C2(Overview, Metrics, Monitoring)
        C --> C3(Sessions, Resources, Settings)
        C1 -- "SandboxManagerView" --> C1a[Node Enrollment Wizard]
        C1a -- "NodeEnrollment.tsx" --> C1b[Deployment Settings]
        C1b -- "SandboxSetupWizard.tsx" --> C1c[Node List/Detail]
        C1c -- "NodeList.tsx, NodeDetail.tsx" --> C1d[Rollout Summary]
        C1d -- "deployment.rollout" --> C1e[Reset Controls]
        C2 -- "OverviewPage.tsx" --> C2a[Getting Started Checklist]
        C2 --> C2b[Core Metrics]
        C2 --> C2c[Sandbox Metrics]
        C2 --> C2d[Agent Metrics]
        C3 --> C3a[Session Log]
        C3 --> C3b[Projects & API Keys]
        C3 --> C3c[Agents, Skills, Vaults, Templates]
        C3 --> C3d[System & Settings]
        A -- "Styling System" --> D[DESIGN.md, CSS Modules]
        A -- "i18n" --> E[locales/en, locales/zh-CN]
        A -- "Data Fetching" --> F[Query Layer (React Query)]
    end

    subgraph "Backend Services"
        F --> G(Console Server: services/web)
        G -- "Core Key Auth" --> H(Core Service: services/core)
    end

    subgraph "Testing"
        I[Playwright E2E Tests] --> J(fixture-console.mjs)
        J -- "Simulates Core API" --> G
    end

    H -- "Admin API" --> G
    H -- "Sandbox Admin API" --> G

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style C1a fill:#ace,stroke:#333,stroke-width:2px
    style C1b fill:#ace,stroke:#333,stroke-width:2px
    style C1c fill:#ace,stroke:#333,stroke-width:2px
    style C1d fill:#ace,stroke:#333,stroke-width:2px
    style C1e fill:#ace,stroke:#333,stroke-width:2px
    style C2 fill:#ace,stroke:#333,stroke-width:2px
    style C2a fill:#ace,stroke:#333,stroke-width:2px
    style C2b fill:#ace,stroke:#333,stroke-width:2px
    style C2c fill:#ace,stroke:#333,stroke-width:2px
    style C2d fill:#ace,stroke:#333,stroke-width:2px
    style C3 fill:#ace,stroke:#333,stroke-width:2px
    style C3a fill:#ace,stroke:#333,stroke-width:2px
    style C3b fill:#ace,stroke:#333,stroke-width:2px
    style C3c fill:#ace,stroke:#333,stroke-width:2px
    style C3d fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#fcc,stroke:#333,stroke-width:2px
    style J fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- apps/web/DESIGN.md
- apps/web/e2e/console.ts
- apps/web/e2e/fixture-console.mjs
- apps/web/src/features/sandbox/NodeEnrollment.tsx
- apps/web/src/features/sandbox/SandboxManagerView.css
- apps/web/src/features/sandbox/SandboxManagerView.tsx
- apps/web/src/features/sandbox/SandboxSetupWizard.tsx
- apps/web/src/i18n/locales/en/navigation.ts
- apps/web/src/i18n/locales/zh-CN/navigation.ts
- apps/web/src/lib/console-routes.ts

### Sandbox Node Enrollment Flow

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        A[User clicks "Add node"] --> B{NodeEnrollment.tsx}
        B -- "Initial state" --> C{NodeCapacityFields.tsx: Default limits}
        C -- "User input: max_active, max_retained" --> D{Generate Command Button}
        D -- "POST /core/v1/sandbox/enrollment-tokens" --> E(Core Service)
        E -- "Returns SandboxEnrollment token" --> F{CommandBlock.tsx: Display Enrollment Command}
        F -- "User copies command" --> G[Host executes command]
        G -- "Node registers with Core" --> H{NodeEnrollment.tsx: Polls for node status}
        H -- "Node appears in SandboxNode[]" --> I{NodeList.tsx: Update Node Status}
        I -- "Node connected/ready" --> J[Enrollment complete]
        H -- "Problem detected (e.g., Not connected yet)" --> K[Display diagnostic message & log hint]
        K -- "nodeLogCommand()" --> L[Suggest `sudo journalctl -u oac-node-*.service`]
    end

    subgraph "Core Service (services/core)"
        E -- "Generates enrollment token" --> E
        E -- "Receives node registration" --> E
    end

    subgraph "Node Host"
        G -- "Downloads node-install.pyz" --> M(Core's Public URL)
        G -- "Installs oac-node service" --> N(oac-node service)
        N -- "Connects to Core" --> E
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#afa,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#fcc,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
    style N fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- apps/web/e2e/nodes.spec.ts:18-41
- apps/web/src/features/sandbox/NodeEnrollment.tsx
- apps/web/src/features/sandbox/SandboxManagerView.tsx

---


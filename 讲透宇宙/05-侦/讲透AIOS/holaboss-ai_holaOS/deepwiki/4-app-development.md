<!-- source: DeepWiki mcp.deepwiki.com · repo holaboss-ai/holaOS · page 4 App Development · fetched 2026-11-16 -->

# App Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASING.md](RELEASING.md)
- [runtime/api-server/src/app-lifecycle-worker.test.ts](runtime/api-server/src/app-lifecycle-worker.test.ts)
- [runtime/api-server/src/app-lifecycle-worker.ts](runtime/api-server/src/app-lifecycle-worker.ts)
- [runtime/api-server/src/workspace-apps.ts](runtime/api-server/src/workspace-apps.ts)
- [runtime/api-server/src/workspace-runtime-plan.test.ts](runtime/api-server/src/workspace-runtime-plan.test.ts)
- [runtime/api-server/src/workspace-runtime-plan.ts](runtime/api-server/src/workspace-runtime-plan.ts)
- [sdk/app-sdk/README.md](sdk/app-sdk/README.md)
- [sdk/app-sdk/package.json](sdk/app-sdk/package.json)
- [sdk/bridge/src/index.ts](sdk/bridge/src/index.ts)
- [sdk/bridge/src/types.ts](sdk/bridge/src/types.ts)
- [sdk/bridge/src/workspace-outputs.ts](sdk/bridge/src/workspace-outputs.ts)
- [sdk/runtime-client/src/request.ts](sdk/runtime-client/src/request.ts)
- [website/docs/content/docs/build/apps/troubleshooting.mdx](website/docs/content/docs/build/apps/troubleshooting.mdx)
- [website/docs/content/docs/contribute/start-developing/from-source.mdx](website/docs/content/docs/contribute/start-developing/from-source.mdx)
- [website/docs/content/docs/getting-started/quick-start.mdx](website/docs/content/docs/getting-started/quick-start.mdx)

</details>



App development on holaOS focuses on **Environment Engineering**: creating specialized, agent-ready workspaces where AI models can interact with tools, persistent state, and custom UIs. Apps in holaOS are not just web views; they are lifecycle-managed processes that extend the agent's capabilities via the **Model Context Protocol (MCP)**.

### The App Model

An app in holaOS is defined by its directory structure and a mandatory manifest file. Apps can be "Built-in" (shipped with the OS), "Marketplace" (installed from the catalog), or "Local" (developed directly inside a workspace).

#### Core Components
*   **`app.runtime.yaml`**: The source of truth for the app's identity, lifecycle commands, health checks, and MCP tool definitions. It defines how the runtime should `setup`, `start`, and `stop` the application [runtime/api-server/src/workspace-runtime-plan.ts:97-103]().
*   **MCP Server**: A sidecar process (or integrated route) that exposes tools to the Agent Harness. The runtime manages these via `workspace-mcp-sidecar.ts` and `workspace-mcp-host.ts`.
*   **App Surface**: An embedded UI (typically a web app) rendered within the Desktop's `AppSurfacePane`.

### Development Workflow

The high-level loop for building an app involves:
1.  **Manifesting**: Defining the `app_id` and lifecycle in `app.runtime.yaml` [runtime/api-server/src/workspace-apps.ts:215-219]().
2.  **Registration**: Adding the app to the `applications` list in the `workspace.yaml` [runtime/api-server/src/workspace-runtime-plan.test.ts:143-145]().
3.  **Implementation**: Building an MCP server and/or a frontend using the Bridge and App SDKs.
4.  **Verification**: Using the Runtime API to `install-archive` or manually trigger `setup` and `start`, ensuring health probes pass [website/docs/content/docs/build/apps/troubleshooting.mdx:102-109]().

### System Architecture: App to Runtime

The following diagram illustrates how an App's code entities interact with the holaOS Runtime and Desktop layers, bridging the gap between the local filesystem and the agent's toolset.

**App Connectivity Bridge**
```mermaid
graph TD
    subgraph "AppSpace [Local Filesystem]"
        Manifest["app.runtime.yaml"]
        BridgeSDK["@holaboss/bridge"]
        AppUI["App Frontend (Web/Iframe)"]
        MCPServer["MCP Server (Process)"]
    end

    subgraph "RuntimeSpace [api-server]"
        LifecycleWorker["app-lifecycle-worker.ts"]
        PlanCompiler["workspace-runtime-plan.ts"]
        SetupEnv["app-setup-env.ts"]
        RuntimeStatus["/api/v1/runtime/status"]
    end

    subgraph "DesktopSpace"
        SurfacePane["AppSurfacePane.tsx"]
        Gallery["AppsGallery.tsx"]
    end

    Manifest -- "parsed by" --> PlanCompiler
    PlanCompiler -- "orchestrates" --> LifecycleWorker
    LifecycleWorker -- "executes in" --> SetupEnv
    SetupEnv -- "spawns" --> MCPServer
    BridgeSDK -- "calls" --> RuntimeStatus
    SurfacePane -- "renders" --> AppUI
```
Sources: [website/docs/content/docs/build/apps/troubleshooting.mdx:99-111](), [runtime/api-server/src/app-lifecycle-worker.ts:39-50](), [sdk/app-sdk/README.md:3-5]()

---

### Subsystems & SDKs

#### 1. App Manifest (`app.runtime.yaml`)
The manifest dictates how the runtime manages the app's process. It includes `lifecycle` scripts (setup/start), `healthchecks` for both the web surface and the MCP endpoint, and the `env_contract` which specifies required environment variables [runtime/api-server/src/workspace-runtime-plan.ts:82-104]().
*   **For details, see [app.runtime.yaml Manifest](#4.1)**

#### 2. Bridge SDK (`@holaboss/bridge`)
The Bridge SDK is a Node.js-compatible library used by the app's backend/MCP server. It provides helpers to:
*   **Proxy Integrations**: Call external APIs using `createIntegrationClient` without handling raw credentials.
*   **Publish Outputs**: Create durable records in the workspace via `createAppOutput` or `updateAppOutput`.
*   **Context Recovery**: Extract session and workspace IDs from incoming MCP headers using `resolveHolabossTurnContext`.
*   **For details, see [Bridge SDK (@holaboss/bridge)](#4.2)**

#### 3. App SDK (`@holaboss/app-sdk`)
The App SDK is primarily used by the app's frontend. It contains a type-safe OpenAPI client generated via **Kubb**, allowing the UI to interact with the holaOS Runtime API (e.g., reading marketplace templates or managing workspace files) [sdk/app-sdk/README.md:3-6](). It exports subpaths for `core`, `react` (TanStack Query hooks), and `zod` schemas [sdk/app-sdk/package.json:9-60]().
*   **For details, see [App SDK (@holaboss/app-sdk)](#4.3)**

#### 4. App Builder SDK & UI Libraries (Experimental)
The experimental next-generation surface for rapid app development. It provides high-level primitives like `connection`, `resource`, and `action` to auto-derive MCP servers [sdk/app-builder-sdk](). It is paired with `@holaboss/ui` for shared component primitives and `@holaboss/editor` for rich-text editing.
*   **For details, see [App Builder SDK & UI Libraries (Experimental)](#4.4)**

### Tooling & Runtime Interaction

When an app starts, the runtime reconciles the tools defined in the manifest. The `AppLifecycleExecutor` (implemented in `app-lifecycle-worker.ts`) ensures the process is healthy before the agent harness attempts to call any associated MCP tools [runtime/api-server/src/app-lifecycle-worker.ts:57-65]().

**Lifecycle and SDK Interaction**
```mermaid
sequenceDiagram
    participant App as App Process
    participant RW as app-lifecycle-worker.ts
    participant SDK as @holaboss/app-sdk
    participant API as Runtime API Server

    RW->>App: spawn(start_command)
    RW->>App: poll isAppHealthy(HTTP/MCP)
    App-->>RW: 200 OK
    Note over App, SDK: App UI loads in Desktop
    SDK->>API: createAppClient()
    SDK->>API: listMarketplaceTemplates()
    API-->>SDK: MarketplaceTemplate[]
```
Sources: [runtime/api-server/src/app-lifecycle-worker.test.ts:44-84](), [sdk/app-sdk/README.md:33-44](), [sdk/runtime-client/src/request.ts:209-213]()

### Distribution

Apps can be shared via the **Marketplace**. The `AppsGallery` component in the desktop allows users to browse and install apps. Installation typically involves the runtime downloading an archive, extracting it to the `apps/` directory, and executing the `setup` lifecycle command [website/docs/content/docs/build/apps/troubleshooting.mdx:102-104](). The `app-sdk` provides the `useListMarketplaceTemplates` hook to facilitate browsing these apps within the UI [sdk/app-sdk/README.md:59-67]().

---


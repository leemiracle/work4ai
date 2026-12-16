<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 2 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/settings/models/server/ui.py](src/prefect/settings/models/server/ui.py)
- [tests/server/test_app.py](tests/server/test_app.py)
- [ui-v2/biome.json](ui-v2/biome.json)
- [ui-v2/eslint.config.js](ui-v2/eslint.config.js)
- [ui-v2/package-lock.json](ui-v2/package-lock.json)
- [ui-v2/package.json](ui-v2/package.json)
- [ui-v2/src/components/schemas/__snapshots__/schema-form.snapshot.test.tsx.snap](ui-v2/src/components/schemas/__snapshots__/schema-form.snapshot.test.tsx.snap)
- [ui-v2/src/components/ui/lazy-markdown.tsx](ui-v2/src/components/ui/lazy-markdown.tsx)
- [ui-v2/src/components/ui/mermaid-diagram.test.tsx](ui-v2/src/components/ui/mermaid-diagram.test.tsx)
- [ui-v2/src/components/ui/mermaid-diagram.tsx](ui-v2/src/components/ui/mermaid-diagram.tsx)
- [ui-v2/src/hooks/use-local-storage.test.ts](ui-v2/src/hooks/use-local-storage.test.ts)
- [ui-v2/src/hooks/use-local-storage.ts](ui-v2/src/hooks/use-local-storage.ts)
- [ui-v2/src/utils/utils.test.ts](ui-v2/src/utils/utils.test.ts)
- [ui-v2/src/utils/utils.ts](ui-v2/src/utils/utils.ts)
- [ui-v2/tests/setup.ts](ui-v2/tests/setup.ts)
- [ui-v2/vite.config.ts](ui-v2/vite.config.ts)
- [ui/.nvmrc](ui/.nvmrc)
- [ui/.vscode/settings.json](ui/.vscode/settings.json)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/public/decorative_iso-pixel-grid_dark.svg](ui/public/decorative_iso-pixel-grid_dark.svg)
- [ui/public/decorative_iso-pixel-grid_light.svg](ui/public/decorative_iso-pixel-grid_light.svg)
- [ui/src/components/ContextSidebar.vue](ui/src/components/ContextSidebar.vue)
- [ui/src/components/FlowRunGraphs.vue](ui/src/components/FlowRunGraphs.vue)
- [ui/src/components/FlowStats.vue](ui/src/components/FlowStats.vue)
- [ui/src/maps/featureFlag.ts](ui/src/maps/featureFlag.ts)
- [ui/src/pages/Artifact.vue](ui/src/pages/Artifact.vue)
- [ui/src/pages/ConcurrencyLimits.vue](ui/src/pages/ConcurrencyLimits.vue)
- [ui/src/pages/Dashboard.vue](ui/src/pages/Dashboard.vue)
- [ui/src/pages/DeploymentDuplicate.vue](ui/src/pages/DeploymentDuplicate.vue)
- [ui/src/pages/DeploymentEdit.vue](ui/src/pages/DeploymentEdit.vue)
- [ui/src/pages/Event.vue](ui/src/pages/Event.vue)
- [ui/src/pages/Events.vue](ui/src/pages/Events.vue)
- [ui/src/pages/FlowRun.vue](ui/src/pages/FlowRun.vue)
- [ui/src/pages/FlowRunCreate.vue](ui/src/pages/FlowRunCreate.vue)
- [ui/src/pages/Flows.vue](ui/src/pages/Flows.vue)
- [ui/src/router/index.ts](ui/src/router/index.ts)
- [ui/src/types/flagResponse.ts](ui/src/types/flagResponse.ts)
- [ui/src/utilities/permissions.ts](ui/src/utilities/permissions.ts)
- [ui/tailwind.config.ts](ui/tailwind.config.ts)

</details>



Prefect provides two web-based user interfaces for interacting with the orchestration platform: **UI v1** (Vue.js 3) and **UI v2** (React with TanStack). Both interfaces communicate with the same backend API server but offer different implementations and feature sets. UI v1 is the mature, stable interface, while UI v2 represents the next-generation application utilizing modern React patterns and the TanStack ecosystem.

For detailed information about each interface, see:
- [Vue.js Dashboard (UI v1)](#2.1) - The current production UI built with Vue.js 3.
- [React UI v2](#2.2) - The next-generation UI built with React and TanStack.

For information about the server-side API that powers these UIs, see page 6. For CLI interfaces, see page 5.

## Dual UI Architecture

Prefect maintains two separate UI implementations that coexist in the codebase. Both are built using Vite but target different frameworks and dependency trees. The server can serve both, often defaulting to v1 while offering a toggle to v2.

**Diagram: Dual UI Architecture**
```mermaid
graph TB
    subgraph "UI v1 (ui/)"
        UIv1App["main.ts<br/>Vue Application Entry"]
        UIv1Router["router/index.ts<br/>Vue Router"]
        UIv1Pages["pages/*.vue<br/>Page Components"]
        UIv1Build["Vite Build<br/>→ ui/dist/"]
    end
    
    subgraph "UI v2 (ui-v2/)"
        UIv2App["main.tsx<br/>React Application Entry"]
        UIv2Router["router.tsx<br/>TanStack Router"]
        UIv2Routes["routes/**/*.tsx<br/>Route Components"]
        UIv2Build["Vite Build<br/>→ ui-v2/dist/"]
    end
    
    subgraph "Server Integration"
        FastAPIServer["FastAPI Server<br/>src/prefect/server/api/server.py"]
        UISettings["GET /ui-settings<br/>Configuration Endpoint"]
        StaticFiles["Static File Serving"]
    end
    
    subgraph "Backend API"
        APIEndpoints["REST API<br/>/api/*"]
        WebSocket["WebSocket<br/>Real-time Updates"]
    end
    
    UIv1Build --> StaticFiles
    UIv2Build --> StaticFiles
    UIv1App -->|HTTP/WS| APIEndpoints
    UIv1App -->|HTTP| UISettings
    UIv2App -->|HTTP/WS| APIEndpoints
    UIv2App -->|HTTP| UISettings
    
    FastAPIServer --> UISettings
    FastAPIServer --> StaticFiles
    FastAPIServer --> APIEndpoints
```
Sources: [ui/package.json:1-36](), [ui-v2/package.json:1-163](), [tests/server/test_app.py:42-71]()

### Technology Stack Comparison

| Aspect | UI v1 (Vue.js) | UI v2 (React) |
|--------|----------------|---------------|
| **Framework** | Vue 3.5.24 | React 19.2.8 |
| **Routing** | Vue Router 4.5.0 | TanStack Router 1.170.18 |
| **State Management** | Vue Compositions | TanStack Query 5.101.4 |
| **Data Tables** | Custom Components | TanStack Table 8.21.3 |
| **Build Tool** | Vite 8.0.16 | Vite 8.1.5 |
| **Styling** | Tailwind CSS 3.4.16 | Tailwind CSS 4.0.8 |
| **HTTP Client** | Axios 1.18.1 | openapi-fetch 0.17.0 |
| **Testing** | Vitest | Vitest + Playwright |
| **Type Safety** | TypeScript 5.9.2 | TypeScript 6.0.3 |
| **Location** | `ui/` directory | `ui-v2/` directory |

Sources: [ui/package.json:12-34](), [ui-v2/package.json:28-154]()

## UI Settings Configuration

Both UI implementations retrieve runtime configuration from the `/ui-settings` endpoint exposed by the FastAPI server via `create_app` [tests/server/test_app.py:9](). This endpoint provides critical information needed for the UI to establish its connection to the backend.

**Diagram: UI Settings Flow**
```mermaid
graph LR
    subgraph "UI Application Startup"
        UIv1["UI v1<br/>Vue App"]
        UIv2["UI v2<br/>React App"]
    end
    
    subgraph "Server API"
        UISettingsEndpoint["GET /ui-settings<br/>prefect.server.api.server:create_app"]
    end
    
    subgraph "Configuration Response"
        APIUrl["api_url<br/>PREFECT_UI_API_URL"]
        CSRFEnabled["csrf_enabled<br/>PREFECT_SERVER_CSRF_PROTECTION_ENABLED"]
        AuthMode["auth<br/>PREFECT_SERVER_API_AUTH_STRING"]
        FeatureFlags["flags<br/>Feature Toggles"]
    end
    
    UIv1 -->|HTTP GET| UISettingsEndpoint
    UIv2 -->|HTTP GET| UISettingsEndpoint
    UISettingsEndpoint --> APIUrl
    UISettingsEndpoint --> CSRFEnabled
    UISettingsEndpoint --> AuthMode
    UISettingsEndpoint --> FeatureFlags
```
Sources: [tests/server/test_app.py:42-71](), [ui/src/pages/Dashboard.vue:90-103]()

The server returns a JSON object containing:
- `api_url`: The base URL for the Prefect API.
- `csrf_enabled`: Boolean indicating if CSRF protection is active.
- `auth`: "BASIC" if an auth string is configured, otherwise `null`.
- `flags`: A list of enabled feature flags (e.g., `workers`, `artifacts`).
- `available_uis`: A list of UIs the server is configured to serve (e.g., `["v1", "v2"]`).

Sources: [tests/server/test_app.py:62-71](), [ui/src/maps/featureFlag.ts:6-18](), [ui/src/types/flagResponse.ts:1-4]()

## API Communication Patterns

Both UI implementations communicate with the Prefect server API using HTTP REST. While they use different HTTP clients, they both consume the same OpenAPI-defined schemas.

### UI v1 API Integration
UI v1 utilizes the `@prefecthq/prefect-ui-library` which provides a workspace API abstraction and a subscription pattern for reactive data fetching.

```typescript
// Example from ui/src/pages/Dashboard.vue
const api = useWorkspaceApi()
const flowRunsCountAllSubscription = useSubscription(api.flowRuns.getFlowRunsCount, [{}])
```
Sources: [ui/src/pages/Dashboard.vue:98-120]()

### UI v2 API Integration
UI v2 uses `openapi-fetch` [ui-v2/package.json:69]() to provide type-safe API clients generated directly from the server's OpenAPI schema. This is combined with `@tanstack/react-query` [ui-v2/package.json:63]() for caching and state management. The `service-sync` script is used to keep the frontend types in sync with the backend.

```json
// ui-v2/package.json
"service-sync": "uv run ../scripts/generate_oss_openapi_schema.py && npx openapi-typescript oss_schema.json -o src/api/prefect.ts && rm oss_schema.json"
```
Sources: [ui-v2/package.json:23](), [ui-v2/package.json:63](), [ui-v2/package.json:87]()

## Navigation and Routing Structure

Both UIs provide a sidebar-based navigation system to manage core Prefect entities like Flows, Deployments, and Work Pools.

### UI v1 Navigation (Vue Router)
The sidebar in UI v1 is defined in `ContextSidebar.vue` [ui/src/components/ContextSidebar.vue:1-40](). It uses `useCan` [ui/src/components/ContextSidebar.vue:49]() for permission-based rendering and `usePrefectApi` [ui/src/components/ContextSidebar.vue:50]() to fetch server settings for promotional content toggles.

```vue
<!-- ui/src/components/ContextSidebar.vue -->
<p-context-nav-item title="Dashboard" :to="routes.dashboard()" />
<p-context-nav-item title="Runs" :to="routes.runs()" />
<p-context-nav-item v-if="canSeeWorkPools" title="Work Pools" :to="routes.workPools()" />
```
Sources: [ui/src/components/ContextSidebar.vue:8-18](), [ui/src/pages/FlowRun.vue:108-110]()

### UI v2 Navigation (TanStack Router)
UI v2 uses TanStack Router [ui-v2/package.json:65]() with file-based routing. The build process utilizes the `@tanstack/router-plugin` [ui-v2/package.json:101]() to manage route generation, which is reflected in the generated `routeTree.gen.ts` [ui-v2/biome.json:18]().

Sources: [ui-v2/package.json:65](), [ui-v2/package.json:101](), [ui-v2/biome.json:18]()

## Build System and Development

The UI development environment is managed via Vite. Both projects include linting with ESLint and type checking with `vue-tsc` (for v1) or `tsc` (for v2). UI v2 additionally uses `biome` [ui-v2/biome.json:1-67]() for formatting and linting.

| Script | Command (v1) | Command (v2) | Purpose |
|--------|--------------|--------------|---------|
| `dev` / `serve` | `vite --host` | `vite` | Start local dev server |
| `build` | `vite build` | `tsc -b && vite build` | Compile for production |
| `validate:types` | `vue-tsc --noEmit` | `tsc -b --noEmit` | Run type checker |
| `test` | `vitest` | `vitest` | Run unit/component tests |
| `test:e2e` | N/A | `playwright test` | Run end-to-end tests |

Sources: [ui/package.json:5-11](), [ui-v2/package.json:9-27](), [ui-v2/biome.json:1-67]()

---


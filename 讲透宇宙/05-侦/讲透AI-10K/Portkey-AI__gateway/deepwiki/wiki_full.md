# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.cn.md](.github/CONTRIBUTING.cn.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/README.cn.md](.github/README.cn.md)
- [.github/README.jp.md](.github/README.jp.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [README.md](README.md)
- [docs/images/cookbook-header.png](docs/images/cookbook-header.png)
- [docs/images/cookbooks/101-configs-1.png](docs/images/cookbooks/101-configs-1.png)
- [docs/images/cookbooks/101-configs-2.png](docs/images/cookbooks/101-configs-2.png)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [rollup.config.js](rollup.config.js)
- [src/apm/index.ts](src/apm/index.ts)
- [src/globals.ts](src/globals.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/iointelligence/api.ts](src/providers/iointelligence/api.ts)
- [src/providers/iointelligence/index.ts](src/providers/iointelligence/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/utils/env.ts](src/utils/env.ts)
- [wrangler.toml](wrangler.toml)

</details>



The **Portkey AI Gateway** is a lightweight, high-performance open-source solution designed to route requests to over 250+ Large Language Models (LLMs) through a single, unified OpenAI-compliant API [[package.json:2-4]](), [[README.md:16-17]](). It is built on the [Hono](https://hono.dev/) framework, ensuring a tiny footprint (~122kb) and ultra-low latency (<1ms) [[README.md:37]]().

The gateway acts as a central control plane for your AI infrastructure, providing enterprise-grade reliability through automatic retries, fallbacks, load balancing, and semantic caching [[README.md:43-48]]().

## Key Capabilities

*   **Unified API**: Connect to providers like OpenAI, Anthropic, Mistral, and Bedrock using a single interface [[src/globals.ts:117-192]]().
*   **Reliability**: Prevent downtime through automatic retries and cross-provider fallbacks [[README.md:45]](), [[src/globals.ts:38-39]]().
*   **Routing Strategies**: Scale AI apps with load balancing, fallback, and conditional routing defined in the `configSchema` [[src/middlewares/requestValidator/schema/config.ts:14-27]]().
*   **Guardrails**: Protect deployments by intercepting requests and responses to enforce data privacy or validate output structures via `input_guardrails` and `output_guardrails` [[README.md:47]](), [[src/middlewares/requestValidator/schema/config.ts:103-118]]().
*   **Observability**: Real-time log streaming and a built-in Gateway Console UI for monitoring local logs [[README.md:123-125]]().

## System Architecture

The gateway is organized into several major subsystems that process a request from the initial entry point to the final provider execution.

### Request Flow & Middleware Pipeline
Every request enters through the application entry point and passes through a stack of Hono middlewares. The `requestValidator` ensures the configuration and headers (like `x-portkey-config` or `x-portkey-provider`) are correct [[src/middlewares/requestValidator/index.ts:85-146]](). It validates the gateway configuration against a Zod-based `configSchema` [[src/middlewares/requestValidator/schema/config.ts:12-191]]().

### Provider Abstraction Layer
The gateway maps internal request structures to provider-specific formats using a registry of providers. Each provider (e.g., OpenAI, Anthropic, MonsterAPI) defines its own API configuration, parameter mapping, and response transformations [[src/providers/index.ts:78-151]](). For example, `MonsterAPIConfig` encapsulates the API endpoints, chat completion parameters, and response transforms for that specific provider [[src/providers/monsterapi/index.ts:8-14]]().

### Deployment & Runtime
The gateway is designed to run in multiple environments. It uses `@hono/node-server` for Node.js environments [[package.json:46]]() and is compatible with Cloudflare Workers via `wrangler` [[wrangler.toml:1-4]]().

## Code Entity Map: Request Handling

The following diagram maps high-level gateway operations to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Entry_Point [src/index.ts]"
        App["Hono App Instance"] --> Val["requestValidator [src/middlewares/requestValidator/index.ts]"]
        Val --> Schema["configSchema [src/middlewares/requestValidator/schema/config.ts]"]
        Schema --> MidStack["Middleware Pipeline (Cache, Hooks, Logs)"]
    end

    subgraph "Handlers [src/handlers/]"
        MidStack --> ChatH["chatCompletionsHandler"]
        MidStack --> EmbedH["embeddingsHandler"]
        MidStack --> ProxyH["proxyHandler"]
    end

    subgraph "Provider_Logic [src/providers/]"
        ChatH --> PRegistry["Providers Registry [src/providers/index.ts]"]
        PRegistry --> MAPI["MonsterAPIConfig [src/providers/monsterapi/index.ts]"]
        MAPI --> MAPI_Param["MonsterAPIChatCompleteConfig [src/providers/monsterapi/chatComplete.ts]"]
    end

    subgraph "Server_Logic [src/start-server.ts]"
        NodeS["serve (@hono/node-server)"] --> App
        App --> Console["Gateway Console (/public)"]
    end
```
**Sources:** [[src/middlewares/requestValidator/index.ts:85-185]](), [[src/providers/index.ts:78-151]](), [[src/providers/monsterapi/index.ts:8-14]](), [[package.json:46-54]]()

## Code Entity Map: Provider Integration Pattern

The gateway uses a standardized interface for adding new LLM providers. Most providers follow a pattern where configurations are separated by functionality.

| Component | Code Entity / File | Purpose |
| :--- | :--- | :--- |
| **API Config** | `api.ts` | Defines base URLs and headers (e.g., `MonsterAPIApiConfig`) [[src/providers/monsterapi/api.ts]](). |
| **Param Map** | `chatComplete.ts` | Maps OpenAI-standard params to provider-specific keys [[src/providers/monsterapi/chatComplete.ts:13-58]](). |
| **Transform** | `ResponseTransform` | Normalizes provider errors and successful responses [[src/providers/monsterapi/chatComplete.ts:68-92]](). |
| **Registry** | `Providers` | The central map in `src/providers/index.ts` that exports all implementations [[src/providers/index.ts:78-151]](). |

```mermaid
graph LR
    subgraph "Provider_Implementation (e.g., MonsterAPI)"
        Config["MonsterAPIConfig [src/providers/monsterapi/index.ts]"]
        Config --> API["MonsterAPIApiConfig [src/providers/monsterapi/api.ts]"]
        Config --> Params["MonsterAPIChatCompleteConfig [src/providers/monsterapi/chatComplete.ts]"]
        Config --> Transform["MonsterAPIChatCompleteResponseTransform"]
    end

    Config --> |Exported_in| Registry["Providers Registry [src/providers/index.ts]"]
    Registry --> |Validated_by| Val["VALID_PROVIDERS [src/globals.ts]"]
```
**Sources:** [[src/providers/monsterapi/index.ts:8-14]](), [[src/providers/index.ts:78-151]](), [[src/globals.ts:117-192]]()

## Explore the Wiki

For deeper technical details, please refer to the following sections:

*   **[Getting Started & Deployment](#1.1)**: Instructions for running the gateway via Node.js, Docker, or Cloudflare Workers. Covers CLI flags and environment variables like `PORT` and `TRUSTED_CUSTOM_HOSTS` [[src/utils/env.ts:43-135]]().
*   **[Configuration Reference](#1.2)**: Comprehensive guide to the Gateway Config object, including `strategy` (loadbalance, fallback), `retry` logic, and `cache` modes [[src/middlewares/requestValidator/schema/config.ts:12-81]]().
*   **Core Architecture**: (Section 2) Deep dives into routing, transformation, and the streaming response pipeline.
*   **Provider Integrations**: (Section 3) Details on how specific providers like OpenAI, Anthropic, and 45+ others are implemented [[src/providers/index.ts:1-76]]().
*   **Guardrails & Plugins**: (Section 4) How to use and write custom plugins for request/response manipulation via `before_request_hooks` and `after_request_hooks` [[src/middlewares/requestValidator/schema/config.ts:97-102]]().
*   **Observability & APM**: (Section 5) Configuring telemetry and log streaming.

**Sources:** [[README.md:64-85]](), [[src/middlewares/requestValidator/schema/config.ts:12-127]](), [[src/utils/env.ts:41-136]]()

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Dockerfile](Dockerfile)
- [conf.example.json](conf.example.json)
- [conf.json](conf.json)
- [docs/installation-deployments.md](docs/installation-deployments.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [rollup.config.js](rollup.config.js)
- [src/apm/index.ts](src/apm/index.ts)
- [src/middlewares/adminAuth/index.ts](src/middlewares/adminAuth/index.ts)
- [src/middlewares/log/index.ts](src/middlewares/log/index.ts)
- [src/public/index.html](src/public/index.html)
- [src/start-server.ts](src/start-server.ts)
- [wrangler.toml](wrangler.toml)

</details>



The Portkey AI Gateway is a high-performance interface designed to sit between your application and various Large Language Model (LLM) providers. This page provides technical details on installing, configuring, and deploying the gateway across different environments, including Node.js, Docker, and Cloudflare Workers.

## Deployment Environments

The gateway is built on the [Hono](https://hono.dev/) framework, allowing it to run on any standard JavaScript runtime [package.json:54]().

### 1. Node.js Deployment
For local development or server-based production environments, the gateway can be run as a standard Node.js application.

*   **Quick Start:** Use `npx @portkey-ai/gateway` to run the latest version without manual cloning [docs/installation-deployments.md:33]().
*   **Manual Setup:**
    1.  Clone the repository [docs/installation-deployments.md:54]().
    2.  Install dependencies: `npm i` [docs/installation-deployments.md:61]().
    3.  Build the project: `npm run build`. This uses Rollup to compile TypeScript into the `build/` directory [package.json:31](), [rollup.config.js:7-11]().
    4.  Start the server: `node build/start-server.js` [docs/installation-deployments.md:68]().

### 2. Docker Deployment
The gateway includes a multi-stage `Dockerfile` based on `node:20-alpine` [Dockerfile:1-2]().

*   **Build Stage:** Installs dependencies (including patches via `patch-package`) and runs the build script [Dockerfile:8-24](), [package.json:41]().
*   **Runtime Stage:** Copies only the `build/` directory, production `node_modules`, and necessary patches to minimize image size [Dockerfile:41-44]().
*   **Execution:** The container exposes port `8787` [Dockerfile:47]() and executes `npm run start:node` [Dockerfile:50]().

### 3. Cloudflare Workers (Workerd)
The gateway is optimized for edge deployment using Cloudflare Workers.
*   **Configuration:** The `wrangler.toml` file defines the entry point as `src/index.ts` [wrangler.toml:3]().
*   **Compatibility:** It requires the `nodejs_compat` flag to support specific Node.js APIs at the edge [wrangler.toml:4]().
*   **Deployment:** Use `npm run deploy` which triggers `wrangler deploy --minify src/index.ts` [package.json:29]().

Sources: [package.json:25-34](), [docs/installation-deployments.md:15-70](), [Dockerfile:1-51](), [wrangler.toml:1-5]().

---

## Configuration

The gateway behavior is controlled via environment variables, CLI flags, and a `conf.json` file.

### CLI Flags (Node.js)
When running via `src/start-server.ts`, the following flags are supported:
*   `--port=N`: Sets the listening port (defaults to `8787`) [src/start-server.ts:19-22]().
*   `--headless`: Disables the static file serving for the Dashboard UI [src/start-server.ts:24]().

### Environment Variables & Settings
Key variables defined in `wrangler.toml` or passed to the process:
*   `ENVIRONMENT`: Set to `production`, `staging`, or `dev` [wrangler.toml:7, 29]().
*   `CUSTOM_HEADERS_TO_IGNORE`: A list of headers that the gateway should strip before forwarding requests [wrangler.toml:8]().

### conf.json
The `conf.json` file is used to configure core gateway features and local credentials.
*   **Admin Authentication:** The `admin_token` key is required to access the local gateway UI [src/start-server.ts:25-28](), [src/middlewares/adminAuth/index.ts:8-20]().
*   **Plugin Management:** The `plugins_enabled` array determines which guardrail and transformer plugins are active [conf.json:2-14]().
*   **Integrations:** Defines provider credentials, rate limits, and model statuses for local deployments [conf.example.json:21-48]().

Sources: [src/start-server.ts:18-28](), [wrangler.toml:6-31](), [conf.json:1-21](), [src/middlewares/adminAuth/index.ts:8-20](), [conf.example.json:21-48]().

---

## Dashboard UI & Log Streaming

The gateway includes a built-in Dashboard UI for real-time monitoring, located in `src/public/index.html` [src/public/index.html:1]().

### Data Flow: Log Streaming
The gateway implements a Server-Sent Events (SSE) pipeline to stream request/response metadata to the UI.

1.  **Middleware Capture:** The `logHandler` middleware intercepts the request lifecycle and sets `addLogClient` and `removeLogClient` in the Hono context [src/middlewares/log/index.ts:150-152]().
2.  **Processing:** Upon response completion, `processLog` extracts metadata including duration, status code, and truncated response bodies (capped at 100,000 characters by `MAX_RESPONSE_LENGTH`) [src/middlewares/log/index.ts:5, 112-147]().
3.  **Broadcasting:** The `broadcastLog` function iterates through the `logClients` map and sends the log payload in parallel using `client.sendLog` [src/middlewares/log/index.ts:8, 80-110]().
4.  **SSE Endpoint:** The `/log/stream` route in `start-server.ts` manages client connections via `streamSSE`, heartbeats (every 10 seconds), and automatic cleanup of dead clients [src/start-server.ts:89-152]().

Title: "Gateway Deployment and UI Architecture"
```mermaid
graph TD
    subgraph "EntryPoints"
        NodeServer["src/start-server.ts"]
        WorkerEntry["src/index.ts"]
    end

    subgraph "CoreServer_Hono"
        App["app (Hono Instance)"]
        LogHandler["logHandler (Middleware)"]
    end

    subgraph "LogStreamingSystem"
        LogStreamRoute["/log/stream"]
        LogClientsMap["logClients (Map)"]
        BroadcastLog["broadcastLog()"]
        ProcessLog["processLog()"]
    end

    subgraph "Frontend"
        DashboardUI["src/public/index.html"]
    end

    NodeServer --> App
    WorkerEntry --> App
    App --> LogHandler
    LogHandler --> ProcessLog
    ProcessLog --> BroadcastLog
    BroadcastLog --> LogClientsMap
    LogStreamRoute --> LogClientsMap
    DashboardUI -- "SSE Connection" --> LogStreamRoute

    NodeServer -- "serves via serveIndex" --> DashboardUI
```
Sources: [src/start-server.ts:5, 49-62, 89](), [src/middlewares/log/index.ts:8, 80, 112, 149](), [rollup.config.js:18-20]().

---

## Initialization Logic

When starting in a Node.js environment, the gateway performs several setup steps before accepting connections.

### Server Startup Sequence
1.  **Argument Parsing:** Extracts port and headless mode [src/start-server.ts:20-24]().
2.  **Static Assets:** If not in headless mode and not in production, it maps `/public/` routes to the local `index.html` using `setupStaticServing` [src/start-server.ts:31-71](). This requires an `admin_token` in `conf.json` [src/start-server.ts:50-54]().
3.  **WebSocket Injection:** Upgrades the Hono app to support WebSockets via `@hono/node-ws` for the Realtime API [src/start-server.ts:155-161]().
4.  **Server Listen:** Starts the `@hono/node-server` and shows a loading animation [src/start-server.ts:163-194]().

Title: "Node.js Startup Flow"
```mermaid
sequenceDiagram
    participant CLI as "process.argv"
    participant Server as "src/start-server.ts"
    participant Hono as "src/index.ts"
    participant WS as "@hono/node-ws"
    participant Auth as "src/middlewares/adminAuth"

    CLI->>Server: "Run with --port=8787"
    Server->>Server: "setupStaticServing()"
    Server->>Auth: "adminAuthLoginHandler / adminAuthMiddleware"
    Server->>Hono: "Import App Instance"
    Server->>WS: "createNodeWebSocket({ app })"
    Server->>Hono: "GET /v1/realtime (upgradeWebSocket)"
    Server->>Server: "serve({ fetch: app.fetch })"
    Server->>WS: "injectWebSocket(server)"
    Server->>Server: "showLoadingAnimation()"
```
Sources: [src/start-server.ts:20, 38, 155, 163, 173](), [src/middlewares/adminAuth/index.ts:80, 123]().

---

## Deployment Summary Table

| Environment | Command / Tool | Entry Point | Key Files |
| :--- | :--- | :--- | :--- |
| **Local (Node)** | `npm run dev:node` | `src/start-server.ts` | `package.json` [package.json:27]() |
| **Production (Node)** | `node build/start-server.js` | `build/start-server.js` | `rollup.config.js` [package.json:34]() |
| **Docker** | `docker build .` | `Dockerfile` ENTRYPOINT | `Dockerfile`, `package.json` [Dockerfile:49-50]() |
| **Cloudflare** | `wrangler deploy` | `src/index.ts` | `wrangler.toml` [package.json:29]() |

Sources: [package.json:25-34](), [Dockerfile:49-50](), [wrangler.toml:1-5]().

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/globals.ts](src/globals.ts)
- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/services/conditionalRouter.ts](src/services/conditionalRouter.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



The Portkey AI Gateway is configured primarily through a JSON `Config` object, which can be passed via the `x-portkey-config` request header or defined in a `conf.json` file for self-hosted deployments [src/globals.ts:18](), [src/middlewares/requestValidator/index.ts:164-166](). This page provides a technical reference for the configuration schema, routing strategies, request headers, and security mechanisms like SSRF protection.

## Config Schema & Validation

The gateway uses `zod` to perform strict validation of the configuration object through the `configSchema` defined in `src/middlewares/requestValidator/schema/config.ts`. This schema is recursive, allowing for nested targets and complex routing trees [src/middlewares/requestValidator/schema/config.ts:79]().

### Key Configuration Properties

| Property | Type | Description |
| :--- | :--- | :--- |
| `provider` | `string` | The ID of the AI provider (e.g., `openai`, `anthropic`). Must be a value from `VALID_PROVIDERS` [src/globals.ts:117-192](). |
| `api_key` | `string` | The API key for the specified provider. |
| `strategy` | `object` | Defines how to route requests among multiple targets (fallback, loadbalance, etc.) [src/middlewares/requestValidator/schema/config.ts:14-39](). |
| `targets` | `array` | A list of `Config` objects used by the routing strategy [src/middlewares/requestValidator/schema/config.ts:79](). |
| `retry` | `object` | Configuration for automatic retries, including attempt count and status codes [src/middlewares/requestValidator/schema/config.ts:67-76](). |
| `cache` | `object` | Configuration for response caching (mode and max_age) [src/middlewares/requestValidator/schema/config.ts:53-66](). |
| `custom_host` | `string` | A custom URL to route requests to, subject to SSRF validation [src/middlewares/requestValidator/schema/config.ts:81](). |
| `forward_headers` | `string[]` | List of headers from the incoming request to pass to the provider [src/middlewares/requestValidator/schema/config.ts:82-93](). |
| `strict_open_ai_compliance` | `boolean` | If true, removes extra non-OpenAI compliant fields from the response [src/middlewares/requestValidator/schema/config.ts:126](). |

### Validation Logic
The `configSchema` ensures that a configuration contains at least one actionable component: a provider with an API key, a strategy with targets, or a middleware feature like `cache` or `retry`. It also handles provider-specific requirements, such as mandatory `vertex_region` and either `vertex_project_id` or `vertex_service_account_json` for Google Vertex AI [src/middlewares/requestValidator/schema/config.ts:180-191]().

**Sources:** [src/middlewares/requestValidator/schema/config.ts:12-191](), [src/globals.ts:13-28]()

---

## Routing Strategies

The `strategy` object determines the execution flow when multiple `targets` are provided.

### Strategy Modes
Defined in `StrategyModes` enum [src/types/requestBody.ts:22-27]() and validated in `configSchema` [src/middlewares/requestValidator/schema/config.ts:14-27]():
1.  **`single`**: Routes to a single target (default behavior).
2.  **`loadbalance`**: Distributes traffic across targets based on an optional `weight` property [src/middlewares/requestValidator/schema/config.ts:77]().
3.  **`fallback`**: Attempts targets sequentially if the previous one fails with specific status codes defined in `on_status_codes` [src/middlewares/requestValidator/schema/config.ts:28]().
4.  **`conditional`**: Routes based on request parameters using `conditions` and `query` matches [src/middlewares/requestValidator/schema/config.ts:29-37]().

### Strategy Entity Mapping
The following diagram maps configuration strategy concepts to the validation logic and recursive structure.

**Strategy Configuration to Code Mapping**
```mermaid
graph TD
    subgraph "configSchema (src/middlewares/requestValidator/schema/config.ts)"
        STR["strategy"]
        TGT["targets (Recursive configSchema)"]
        WGT["weight (number)"]
    end

    subgraph "Strategy Properties (src/types/requestBody.ts)"
        MODE["mode: StrategyModes"]
        OSC["on_status_codes: number[]"]
        COND["conditions: { query: object, then: string }[]"]
    end

    STR --> MODE
    STR --> OSC
    STR --> COND
    TGT --> STR
    TGT --> WGT
```
**Sources:** [src/middlewares/requestValidator/schema/config.ts:14-39](), [src/middlewares/requestValidator/schema/config.ts:79](), [src/types/requestBody.ts:22-39]()

---

## Request Headers (`x-portkey-*`)

The gateway is controlled at runtime via custom HTTP headers. These are defined as constants in `HEADER_KEYS` [src/globals.ts:13-28]().

| Header Key | Constant Name | Purpose |
| :--- | :--- | :--- |
| `x-portkey-config` | `CONFIG` | The full JSON configuration object [src/globals.ts:18](). |
| `x-portkey-provider` | `PROVIDER` | Override or set the provider for the request [src/globals.ts:17](). |
| `x-portkey-api-key` | `API_KEY` | Portkey API key or provider-specific API key [src/globals.ts:14](). |
| `x-portkey-retry-count` | `RETRIES` | Number of retries to attempt [src/globals.ts:16](). |
| `x-portkey-cache` | `CACHE` | Enable/disable or configure caching for the request [src/globals.ts:20](). |
| `x-portkey-custom-host` | `CUSTOM_HOST` | The base URL for a custom provider endpoint [src/globals.ts:23](). |
| `x-portkey-forward-headers` | `FORWARD_HEADERS` | Comma-separated list of headers to forward [src/globals.ts:22](). |
| `x-portkey-mode` | `MODE` | Sets the gateway mode [src/globals.ts:15](). |
| `x-portkey-virtual-key` | `VIRTUAL_KEY` | Use a stored virtual key instead of a raw API key [src/globals.ts:27](). |

**Sources:** [src/globals.ts:13-28]()

---

## SSRF Protection & `custom_host`

When a `custom_host` is provided via header or config, the gateway performs strict Server-Side Request Forgery (SSRF) protection via the `isValidCustomHost` utility [src/middlewares/requestValidator/index.ts:149-162]().

### Validation Workflow
1.  **Scheme Check**: Disallows schemes like `file://`, `data:`, `gopher:`, `ftp://`, and `ftps://` [src/middlewares/requestValidator/index.ts:26]().
2.  **Blocked Hosts**: Prevents access to cloud metadata endpoints (e.g., `169.254.169.254`, `metadata.google.internal`) and internal Kubernetes metadata DNS [src/middlewares/requestValidator/index.ts:29-36]().
3.  **TLD Filtering**: Blocks internal TLDs such as `.local`, `.localdomain`, `.internal`, `.lan`, and `.onion` [src/middlewares/requestValidator/index.ts:39-51]().
4.  **Trusted Hosts**: Only allows hosts defined in the `TRUSTED_CUSTOM_HOSTS` environment variable via `Environment(c)` [src/utils/env.ts:133-135](). By default, it includes `localhost`, `127.0.0.1`, `::1`, and `host.docker.internal` [src/middlewares/requestValidator/index.ts:55-67]().

**Sources:** [src/middlewares/requestValidator/index.ts:12-83](), [src/middlewares/requestValidator/schema/config.ts:168-178](), [src/utils/env.ts:133-135]()

---

## Caching & Retries

### Retry Logic
The gateway implements a sophisticated retry mechanism in `retryHandler.ts` that handles exponential backoff and provider-specific limits.
-   **Max Retries**: Default is 5 [src/globals.ts:39]().
-   **Retry Status Codes**: Typically `429`, `500`, `502`, `503`, `504` [src/globals.ts:38]().
-   **Max Delay**: Enforcement of `MAX_RETRY_LIMIT_MS` (60 seconds) [src/globals.ts:5]().
-   **Header Compliance**: The `retryRequest` function checks for `retry-after`, `retry-after-ms`, and `x-ms-retry-after-ms` to respect provider-side rate limits [src/globals.ts:7-11](), [src/handlers/retryHandler.ts:108-126]().

### Cache Configuration
The `cache` object supports two modes in the schema:
-   **`simple`**: Standard caching based on request parameters [src/middlewares/requestValidator/schema/config.ts:57]().
-   **`semantic`**: Vector-similarity based caching [src/middlewares/requestValidator/schema/config.ts:57]().

**Retry Execution Flow**
```mermaid
graph TD
    subgraph "retryHandler.ts"
        RR["retryRequest()"]
        FWT["fetchWithTimeout()"]
    end

    subgraph "Logic Flow"
        RETRY["async-retry (npm: async-retry)"]
        CHECK["RETRY_STATUS_CODES Check"]
        HDR["POSSIBLE_RETRY_STATUS_HEADERS Parsing"]
    end

    RR --> RETRY
    RETRY --> FWT
    FWT --> CHECK
    CHECK -- "Match" --> HDR
    HDR -- "Delay < MAX_RETRY_LIMIT_MS" --> RETRY
```

**Sources:** [src/handlers/retryHandler.ts:65-181](), [src/globals.ts:5-11](), [src/middlewares/requestValidator/schema/config.ts:53-76]()

---

## Guardrail Hooks

The configuration supports hooks that allow for request and response interception. These are categorized into `before_request_hooks` (Input Guardrails) and `after_request_hooks` (Output Guardrails) [src/middlewares/requestValidator/schema/config.ts:97-118]().

- **Input Guardrails**: Validates or mutates the request before it is sent to the AI provider. Defined as `input_guardrails` in schema [src/middlewares/requestValidator/schema/config.ts:103]().
- **Output Guardrails**: Validates or mutates the response from the provider before it is returned to the client. Defined as `output_guardrails` in schema [src/middlewares/requestValidator/schema/config.ts:111]().

These hooks can be passed as arrays of strings (plugin IDs) or complex objects (plugin configurations) [src/middlewares/requestValidator/schema/config.ts:103-118](). In the internal `Options` and `Targets` interfaces, these are mapped to `defaultInputGuardrails` and `defaultOutputGuardrails` [src/types/requestBody.ts:134-135](), [src/types/requestBody.ts:222-223]().

**Sources:** [src/middlewares/requestValidator/schema/config.ts:97-118](), [src/types/requestBody.ts:132-135](), [src/types/requestBody.ts:222-223]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/index.ts](src/index.ts)
- [src/providers/bedrock/countTokens.ts](src/providers/bedrock/countTokens.ts)
- [src/providers/openai/api.ts](src/providers/openai/api.ts)
- [src/providers/openai/createSpeech.ts](src/providers/openai/createSpeech.ts)
- [src/providers/openai/index.ts](src/providers/openai/index.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/services/transformToProviderRequest.ts](src/services/transformToProviderRequest.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)

</details>



The Portkey AI Gateway is built as a high-performance middleware layer between your application and various AI providers. It leverages the [Hono](https://hono.dev/) framework to provide a lightweight, cross-runtime (Node.js, Cloudflare Workers, Bun) execution environment [src/index.ts:46-47]().

## Request Lifecycle Overview

When a request hits the gateway, it passes through a structured pipeline that validates the request, resolves the routing strategy (like fallback or load balancing), transforms the payload for the specific provider, and finally normalizes the response back to an OpenAI-compatible format.

### End-to-End Flow Diagram

The following diagram illustrates how a request moves from the entry point through the core services and handlers.

**Gateway Request Pipeline**
```mermaid
graph TD
    Client["Client Request"] --> Hono["Hono App (src/index.ts)"]
    Hono --> MW_Val["requestValidator (src/middlewares/requestValidator/index.ts)"]
    MW_Val --> MW_Hooks["hooks (src/middlewares/hooks/index.ts)"]
    MW_Hooks --> Handler["Endpoint Handler (e.g., chatCompletionsHandler)"]
    
    subgraph "Target Resolution"
        Handler --> TTR["tryTargetsRecursively (src/handlers/handlerUtils.ts)"]
        TTR --> CR["ConditionalRouter (src/services/conditionalRouter.ts)"]
        CR --> SPW["selectProviderByWeight (src/handlers/handlerUtils.ts)"]
    end

    subgraph "Provider Execution"
        SPW --> PC["ProviderContext (src/handlers/services/providerContext.ts)"]
        PC --> Trans["transformToProviderRequest"]
        Trans --> Fetch["retryRequest (src/handlers/retryHandler.ts)"]
    end

    Fetch --> RespNormal["responseHandler (src/handlers/responseHandlers.ts)"]
    RespNormal --> Client
```
**Sources:** [src/index.ts:15-38](), [src/handlers/handlerUtils.ts:32-39](), [src/handlers/handlerUtils.ts:355-365](), [src/handlers/responseHandlers.ts:38-55]()

---

## 1. Request Routing & Handler Pipeline
The gateway exposes endpoints that mirror the OpenAI API. Requests are first processed by `requestValidator`, which ensures the presence of necessary headers like `x-portkey-api-key`, `x-portkey-provider`, or `x-portkey-config`.

The Hono app routes requests to specific handlers based on the path:
* `/v1/chat/completions` -> `chatCompletionsHandler` [src/index.ts:147-147]()
* `/v1/embeddings` -> `embeddingsHandler` [src/index.ts:159-159]()
* `/v1/audio/speech` -> `createSpeechHandler` [src/index.ts:177-177]()
* `/v1/files` -> `filesHandler` [src/index.ts:196-208]()
* `/v1/responses` -> `modelResponsesHandler` [src/index.ts:37-37](), [src/index.ts:241-241]()
* `*` (Catch-all) -> `proxyHandler` [src/index.ts:245-245]()

For details, see [Request Routing & Handler Pipeline](#2.1).

**Sources:** [src/index.ts:147-245](), [src/handlers/proxyHandler.ts:26-45](), [src/index.ts:196-208](), [src/index.ts:37-37]()

---

## 2. Target Resolution & Routing Strategies
The core of Portkey's intelligence lies in `tryTargetsRecursively` [src/handlers/handlerUtils.ts:5-6](). This function processes the `config` object to determine which provider(s) should receive the request. It supports four primary `StrategyModes`:
1. **Single**: A single provider target [src/types/requestBody.ts:25-25]().
2. **Loadbalance**: Distributes traffic based on `weight` using `selectProviderByWeight` [src/handlers/handlerUtils.ts:204-220]().
3. **Fallback**: Switches to the next provider if the current one fails with specific status codes [src/types/requestBody.ts:24-24]().
4. **Conditional**: Uses the `ConditionalRouter` to pick a target based on request metadata or headers [src/handlers/handlerUtils.ts:27-27]().

For details, see [Target Resolution & Routing Strategies](#2.2).

**Sources:** [src/types/requestBody.ts:22-39](), [src/handlers/handlerUtils.ts:204-220](), [src/handlers/handlerUtils.ts:5-27]()

---

## 3. Request Transformation & Provider Abstraction
Portkey abstracts 45+ providers by mapping a unified request schema to provider-specific formats. This is managed via:
* **`ProviderConfig`**: Defines how individual parameters (like `max_tokens` vs `maxTokens`) are renamed and transformed [src/providers/types.ts:38-41]().
* **`ProviderAPIConfig`**: Generates the correct `baseURL`, headers, and endpoint paths for a specific provider [src/providers/types.ts:47-83]().
* **`Providers` Registry**: A central map of all supported provider configurations (e.g., `OpenAIConfig`) [src/providers/openai/index.ts:50-101]().

**Provider Mapping Logic**
```mermaid
graph LR
    Req["Gateway Request (Unified)"] --> PC["ProviderConfig (src/providers/types.ts)"]
    PC --> Map["ParameterConfig.transform() (src/providers/types.ts)"]
    Map --> Final["Provider-Specific Body"]
    
    subgraph "Code Entities"
        PC_Entity["ProviderConfig (src/providers/types.ts)"]
        API_Entity["ProviderAPIConfig (src/providers/types.ts)"]
        OpenAI_Map["OpenAIAPIConfig (src/providers/openai/api.ts)"]
    end
```
For details, see [Request Transformation & Provider Abstraction](#2.3).

**Sources:** [src/providers/types.ts:38-83](), [src/providers/openai/index.ts:50-101](), [src/providers/openai/api.ts:3-90](), [src/services/transformToProviderRequest.ts:143-162]()

---

## 4. Response Handling & Streaming
The `responseHandler` is responsible for normalizing various provider outputs (JSON, Server-Sent Events, or binary audio/images) back into the Gateway's standard format [src/handlers/responseHandlers.ts:38-55](). 
* **Streaming**: Uses `handleStreamingMode` to process `text/event-stream` and apply `stream-` transforms [src/handlers/responseHandlers.ts:118-129]().
* **AWS Streaming**: Specialized handling for AWS Bedrock binary stream framing via `readAWSStream` [src/handlers/streamHandler.ts:61-137]().
* **Normalization**: Converts provider-specific responses into OpenAI-compatible `ChatCompletionResponse` or `CompletionResponse` objects [src/providers/types.ts:171-260]().

For details, see [Response Handling & Streaming](#2.4).

**Sources:** [src/handlers/responseHandlers.ts:38-182](), [src/handlers/streamHandler.ts:61-209](), [src/providers/types.ts:171-260]()

---

## 5. Reliability: Retry, Fallback & Timeout
The gateway implements a robust reliability layer via `retryRequest` [src/handlers/retryHandler.ts:65-78](). It supports:
* **Exponential Backoff**: Configurable retry attempts via `RetrySettings` [src/types/requestBody.ts:8-15]().
* **Provider Compliance**: Respects `retry-after` and other headers from providers to avoid aggressive rate-limiting [src/handlers/retryHandler.ts:108-126]().
* **Timeouts**: Enforces global and per-request timeouts using `fetchWithTimeout` and `AbortController` [src/handlers/retryHandler.ts:4-15]().
* **Max Retry Limit**: Enforces a global `MAX_RETRY_LIMIT_MS` to prevent infinite loops [src/handlers/retryHandler.ts:84-84]().

For details, see [Retry, Fallback & Timeout Logic](#2.5).

**Sources:** [src/handlers/retryHandler.ts:4-152](), [src/types/requestBody.ts:8-15]()

---

## 6. Caching System
The gateway includes a pluggable caching architecture integrated as Hono middleware. 
* **`memoryCache`**: Intercepts requests before they reach handlers based on the `conf.json` settings [src/index.ts:108-110]().
* **Backends**: Supports multiple backends including Redis connection setup in Node.js [src/index.ts:49-51]().
* **Modes**: Supports `simple` and `semantic` cache modes defined in `CacheSettings` [src/types/requestBody.ts:17-20]().
* **Cache Normalization**: When a cache hit occurs, `responseHandler` can convert cached JSON back into a stream (e.g., `OpenAIChatCompleteJSONToStreamResponseTransform`) if the client requested streaming [src/handlers/responseHandlers.ts:81-97]().

For details, see [Caching System](#2.6).

**Sources:** [src/index.ts:17-110](), [src/types/requestBody.ts:17-20](), [src/handlers/responseHandlers.ts:81-97]()

---

## 7. Realtime & WebSocket Support
For low-latency applications, the gateway provides a `realTimeHandler` that proxies WebSocket connections, specifically for the OpenAI Realtime API [src/index.ts:30-30](). 
* **Node.js Support**: Includes specialized logic for handling WebSocket upgrades in Node.js environments [src/index.ts:65-86]().
* **Handshake**: Manages the initial HTTP-to-WebSocket upgrade and error propagation by checking the `upgrade` header [src/index.ts:75-75]().

For details, see [Realtime & WebSocket Support](#2.7).

**Sources:** [src/index.ts:30-30](), [src/index.ts:65-86]()

---

## 8. OpenAI Responses API Support
The gateway supports the OpenAI Responses API (`/v1/responses`) via the `modelResponsesHandler` [src/index.ts:37-37](). This subsystem handles complex lifecycle events for response objects, including streaming state transitions like `response.created` and `response.output_item.added`.

**Responses API Flow**
```mermaid
graph LR
    Req["POST /v1/responses"] --> MRH["modelResponsesHandler (src/handlers/modelResponsesHandler.ts)"]
    MRH --> TTR["tryTargetsRecursively"]
    TTR --> Trans["OpenAICreateModelResponseTransformer (src/providers/openai/index.ts)"]
    Trans --> Resp["OpenAI-Base Logic"]
```
For details, see [OpenAI Responses API Support](#2.8).

**Sources:** [src/index.ts:37-37](), [src/providers/openai/index.ts:96-99](), [src/handlers/responseHandlers.ts:90-92]()

---

# Page: Request Routing & Handler Pipeline

# Request Routing & Handler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/globals.ts](src/globals.ts)
- [src/handlers/chatCompletionsHandler.ts](src/handlers/chatCompletionsHandler.ts)
- [src/handlers/completionsHandler.ts](src/handlers/completionsHandler.ts)
- [src/handlers/createSpeechHandler.ts](src/handlers/createSpeechHandler.ts)
- [src/handlers/createTranscriptionHandler.ts](src/handlers/createTranscriptionHandler.ts)
- [src/handlers/createTranslationHandler.ts](src/handlers/createTranslationHandler.ts)
- [src/handlers/embeddingsHandler.ts](src/handlers/embeddingsHandler.ts)
- [src/handlers/imageGenerationsHandler.ts](src/handlers/imageGenerationsHandler.ts)
- [src/index.ts](src/index.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/bedrock/countTokens.ts](src/providers/bedrock/countTokens.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/providers/openai/api.ts](src/providers/openai/api.ts)
- [src/providers/openai/createSpeech.ts](src/providers/openai/createSpeech.ts)
- [src/providers/openai/createTranscription.ts](src/providers/openai/createTranscription.ts)
- [src/providers/openai/createTranslation.ts](src/providers/openai/createTranslation.ts)
- [src/providers/openai/index.ts](src/providers/openai/index.ts)
- [src/providers/stability-ai/api.ts](src/providers/stability-ai/api.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/services/transformToProviderRequest.ts](src/services/transformToProviderRequest.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



The Portkey AI Gateway uses the [Hono](https://hono.dev/) web framework to manage its request lifecycle. Every incoming request passes through a sequence of global middlewares for validation, logging, and caching before being dispatched to specific endpoint handlers. These handlers are responsible for extracting gateway configurations and initiating the provider resolution process.

## Pipeline Overview

The request flow follows a linear execution path through the Hono stack. The gateway is designed to be OpenAI-compliant, meaning it exposes standard endpoints like `/v1/chat/completions` and `/v1/embeddings`, but routes them to any supported provider based on the request headers.

### Request Flow Diagram
The following diagram illustrates the path from an incoming HTTP request to the final provider dispatch.

**Gateway Execution Flow**
```mermaid
graph TD
    A["Incoming Request"] --> B["Global Middlewares"]
    subgraph "Middleware Stack"
        B --> B1["logHandler (Node only)"]
        B1 --> B2["hooks (Guardrails)"]
        B2 --> B3["memoryCache"]
    end
    B3 --> C{"Hono Router"}
    C -->|"/v1/chat/completions"| D["chatCompletionsHandler"]
    C -->|"/v1/embeddings"| E["embeddingsHandler"]
    C -->|"/v1/audio/*"| F["audioHandlers"]
    C -->|"/v1/proxy/*"| G["proxyHandler"]
    
    subgraph "Endpoint Handlers"
        D --> H["requestValidator"]
        H --> I["constructConfigFromRequestHeaders"]
        I --> J["tryTargetsRecursively"]
    end
    
    J --> K["Provider Dispatch"]
```
**Sources:** [src/index.ts:46-240](), [src/handlers/chatCompletionsHandler.ts:16-31]()

## Request Validation Middleware

The `requestValidator` [src/middlewares/requestValidator/index.ts:85]() is the primary gatekeeper for the gateway. It ensures that the request contains the necessary Portkey headers and that the gateway configuration is syntactically valid.

### Key Validation Steps:
1.  **Content-Type Check**: Validates that the `Content-Type` is either `application/json`, `multipart/form-data`, or a supported audio/image pattern [src/middlewares/requestValidator/index.ts:88-109]().
2.  **Header Presence**: Ensures either `x-portkey-config` or `x-portkey-provider` is present [src/middlewares/requestValidator/index.ts:111-129]().
3.  **Provider Validation**: Checks if the provided `x-portkey-provider` exists in the `VALID_PROVIDERS` list [src/globals.ts:117-192](), [src/middlewares/requestValidator/index.ts:130-146]().
4.  **Config Schema Validation**: If a JSON config is passed in `x-portkey-config`, it is validated against the `configSchema` using Zod [src/middlewares/requestValidator/index.ts:164-203](), [src/middlewares/requestValidator/schema/config.ts:12-191]().
5.  **SSRF Protection**: Validates `x-portkey-custom-host` using `isValidCustomHost` against a list of `BLOCKED_HOSTS` (e.g., AWS metadata endpoints) and `BLOCKED_TLDS` (e.g., `.local`, `.internal`) [src/middlewares/requestValidator/index.ts:148-162](), [src/middlewares/requestValidator/index.ts:28-51]().

**Sources:** [src/middlewares/requestValidator/index.ts:85-233](), [src/middlewares/requestValidator/schema/config.ts:12-191](), [src/globals.ts:117-192]()

## Endpoint Handlers

Handlers are the final destination in the Hono routing table. Each handler is specialized for an OpenAI-compatible endpoint.

| Endpoint | Handler | Purpose |
| :--- | :--- | :--- |
| `/v1/chat/completions` | `chatCompletionsHandler` | Processes chat requests [src/handlers/chatCompletionsHandler.ts:16-57]() |
| `/v1/completions` | `completionsHandler` | Processes legacy completion requests [src/handlers/completionsHandler.ts:16-57]() |
| `/v1/embeddings` | `embeddingsHandler` | Processes vector embedding requests [src/handlers/embeddingsHandler.ts:16-57]() |
| `/v1/audio/speech` | `createSpeechHandler` | Text-to-speech conversion [src/index.ts:177]() |
| `/v1/audio/transcriptions` | `createTranscriptionHandler` | Speech-to-text conversion [src/index.ts:183-187]() |
| `/v1/images/generations` | `imageGenerationsHandler` | Text-to-image generation [src/index.ts:165]() |
| `/v1/images/edits` | `imageEditsHandler` | Image editing and manipulation [src/index.ts:171]() |
| `/v1/files` | `filesHandler` | CRUD operations on files [src/index.ts:196-208]() |
| `/v1/batches` | `batchesHandler` | Asynchronous batch processing [src/index.ts:211-230]() |
| `/v1/fine_tuning/jobs` | `finetuneHandler` | Fine-tuning job management [src/index.ts:233-236]() |
| `/v1/responses` | `modelResponsesHandler` | OpenAI Responses API support [src/index.ts:241-255]() |

### Handler Logic Pattern
Every handler follows a standard pattern:
1.  **Parse Body**: Extracts the JSON request body [src/handlers/chatCompletionsHandler.ts:18]().
2.  **Construct Config**: Calls `constructConfigFromRequestHeaders` to merge headers into a unified internal configuration object [src/handlers/chatCompletionsHandler.ts:20]().
3.  **Recursive Execution**: Invokes `tryTargetsRecursively`, passing the specific `endpointStrings` value (e.g., `'chatComplete'`, `'embed'`, `'imageEdit'`) [src/handlers/chatCompletionsHandler.ts:21-29](), [src/providers/types.ts:85-120]().

**Sources:** [src/index.ts:135-255](), [src/handlers/chatCompletionsHandler.ts:16-57](), [src/providers/types.ts:85-120]()

## Content-Type & Multi-part Handling

The gateway handles multiple content types depending on the endpoint. While most LLM interactions are JSON-based, audio, image editing, and file endpoints require `multipart/form-data`.

*   **JSON**: Handled by `c.req.json()` in standard handlers like `chatCompletionsHandler` [src/handlers/chatCompletionsHandler.ts:18]().
*   **Multipart**: Used for `createTranscription`, `createTranslation`, `uploadFile`, and `imageEdit`. The `MULTIPART_FORM_DATA_ENDPOINTS` constant identifies these routes [src/globals.ts:207-211]().
*   **Binary/Audio**: The `CONTENT_TYPES` registry includes `audio/mpeg` and `application/octet-stream` for speech generation and file downloads [src/globals.ts:194-205]().

**Sources:** [src/globals.ts:194-211](), [src/middlewares/requestValidator/index.ts:88-109](), [src/providers/openai/api.ts:17-23]()

## The Proxy Handler (Catch-all)

For providers or endpoints not explicitly modeled in the gateway's unified schema, Portkey provides the `proxyHandler`. This acts as a transparent or semi-transparent bridge.

*   **Route**: `app.all('/v1/proxy/*', requestValidator, proxyHandler)` [src/index.ts:238]().
*   **Behavior**: It forwards the request to the provider's native endpoint while still applying gateway features like retries, logging, and guardrails. It uses the `proxy` action type in the `endpointStrings` type [src/providers/types.ts:94]().

**Sources:** [src/index.ts:238](), [src/handlers/proxyHandler.ts:20](), [src/providers/types.ts:94]()

## Mapping Logic to Code Entities

This diagram maps the conceptual routing stages to the specific functions and files in the codebase.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Hono Entry"
        Entry["src/index.ts"]
    end

    subgraph "Validation Layer"
        Val["requestValidator (src/middlewares/requestValidator/index.ts)"]
        Schema["configSchema (src/middlewares/requestValidator/schema/config.ts)"]
    end

    subgraph "Handlers"
        ChatH["chatCompletionsHandler (src/handlers/chatCompletionsHandler.ts)"]
        ImgEditH["imageEditsHandler (src/handlers/imageEditsHandler.ts)"]
        Utils["handlerUtils.ts"]
    end

    subgraph "Provider Registry"
        Prov["Providers (src/providers/index.ts)"]
        Type["endpointStrings (src/providers/types.ts)"]
    end

    Entry -- "app.post()" --> Val
    Val -- "safeParse()" --> Schema
    Val -- "next()" --> ChatH
    ChatH -- "constructConfigFromRequestHeaders" --> Utils
    Utils -- "tryTargetsRecursively" --> Prov
    Prov -- "fn mapping" --> Type
```

**Sources:** [src/index.ts:147](), [src/middlewares/requestValidator/index.ts:185](), [src/handlers/chatCompletionsHandler.ts:20-21](), [src/providers/index.ts:78-151](), [src/providers/types.ts:85-120]()

---

# Page: Target Resolution & Routing Strategies

# Target Resolution & Routing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/services/conditionalRouter.ts](src/services/conditionalRouter.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)

</details>



The Portkey AI Gateway employs a recursive resolution engine to process complex provider configurations. This system allows for nested routing logic, enabling sophisticated fallback chains, load balancing across multiple models, and conditional routing based on request metadata.

## Recursive Resolution Engine: `tryTargetsRecursively`

The core of the gateway's routing logic is the `tryTargetsRecursively` function. It evaluates the provided configuration (either from request headers or a pre-defined config object) and resolves it into a single provider request or a sequence of requests.

### Data Flow & Execution
When a request enters a handler (e.g., `proxyHandler`), the gateway constructs a configuration object and passes it to the recursive engine.

1.  **Entry Point**: `proxyHandler` calls `tryTargetsRecursively` [src/handlers/proxyHandler.ts:35-43]().
2.  **Strategy Identification**: The engine checks the `strategy.mode` of the current target level [src/types/requestBody.ts:22-27]().
3.  **Recursive Step**:
    *   If the strategy is `single`, it executes `tryPost` for that provider.
    *   If the strategy is `loadbalance`, `fallback`, or `conditional`, it resolves the child `targets` array and calls itself recursively until a `single` provider is reached.

### Code Entity Mapping
The following diagram maps the high-level routing concepts to the specific internal classes and functions.

**Routing Engine Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LB["Load Balancing"]
        FB["Fallback"]
        CR["Conditional Routing"]
        RT["Retry Logic"]
    end

    subgraph "Code Entity Space"
        TTR["tryTargetsRecursively (src/handlers/handlerUtils.ts)"]
        SPW["selectProviderByWeight (src/handlers/handlerUtils.ts)"]
        COR["ConditionalRouter (src/services/conditionalRouter.ts)"]
        TP["tryPost (src/handlers/handlerUtils.ts)"]
        RH["retryRequest (src/handlers/retryHandler.ts)"]
    end

    LB --> TTR
    TTR --> SPW
    FB --> TTR
    CR --> TTR
    TTR --> COR
    TTR --> TP
    TP --> RH
    RT --> RH
```
Sources: [src/handlers/handlerUtils.ts:204-204](), [src/handlers/proxyHandler.ts:35-43](), [src/types/requestBody.ts:22-27](), [src/services/conditionalRouter.ts:32-32]()

---

## Routing Strategies

The gateway supports four primary strategy modes defined in the `StrategyModes` enum [src/types/requestBody.ts:22-27]().

### 1. Single Strategy
The simplest mode where a single provider is targeted. The engine proceeds directly to `tryPost`.

### 2. Loadbalance Strategy
Distributes requests across multiple targets based on assigned weights.
*   **Selection**: Uses `selectProviderByWeight` [src/handlers/handlerUtils.ts:204-218]().
*   **Weighting**: If a weight is missing, it defaults to `1` [src/handlers/handlerUtils.ts:206-209]().
*   **Logic**: It calculates a `totalWeight`, generates a random number via `Math.random()`, and iterates through providers to find the matching range [src/handlers/handlerUtils.ts:212-218]().

### 3. Fallback Strategy
Sequentially tries targets in the `targets` array if the previous target fails.
*   **Trigger**: Triggered by HTTP status codes defined in `onStatusCodes` [src/types/requestBody.ts:31]().
*   **Inheritance**: Child targets can inherit retry and timeout settings from the parent fallback config.

### 4. Conditional Strategy
Uses the `ConditionalRouter` to select a target based on request headers, body parameters, or metadata.
*   **Evaluation**: The `evaluateQuery` function matches `query` parameters against the incoming request context [src/services/conditionalRouter.ts:64-90]().
*   **Operators**: Supports comparison operators (e.g., `$eq`, `$gt`, `$regex`) and logical operators (`$and`, `$or`) [src/services/conditionalRouter.ts:15-30]().
*   **Context**: Can access values from `metadata`, `params`, or `url` [src/services/conditionalRouter.ts:150-156]().
*   **Default**: Falls back to a `default` target if no conditions match [src/services/conditionalRouter.ts:57-59]().

---

## The `tryPost` Pipeline

Once a specific provider target is resolved, the `tryPost` function manages the lifecycle of a single execution attempt.

### Execution Sequence
1.  **Validation**: Calls `PreRequestValidatorService.getResponse()` to check for early exits or pricing configs [src/handlers/services/preRequestValidatorService.ts:15-33]().
2.  **Context Setup**: Initializes `RequestContext` to manage provider options and request state [src/handlers/services/requestContext.ts:16-37]().
3.  **Transformation**: Converts the unified request into the provider's specific format via `transformToProviderRequestAndSave()` [src/handlers/services/requestContext.ts:211-224]().
4.  **Network Call**: Executes the request using `retryRequest` [src/handlers/handlerUtils.ts:23]().
5.  **Response Mapping**: Passes the raw `Response` to `ResponseService` to normalize it back to the OpenAI-compatible format [src/handlers/services/responseService.ts:31-71]().
6.  **Logging**: Builds a `LogObject` using `LogObjectBuilder` to record the attempt [src/handlers/services/logsService.ts:215-237]().

**Target Resolution to Execution Flow**
```mermaid
sequenceDiagram
    participant H as "Handler (src/handlers/proxyHandler.ts)"
    participant TTR as "tryTargetsRecursively (src/handlers/handlerUtils.ts)"
    participant TP as "tryPost (src/handlers/handlerUtils.ts)"
    participant RC as "RequestContext (src/handlers/services/requestContext.ts)"
    participant RS as "ResponseService (src/handlers/services/responseService.ts)"

    H->>TTR: Start Resolution
    TTR->>TTR: Resolve Strategy (LB/FB/Cond)
    TTR->>TP: Execute Resolved Target
    TP->>RC: transformToProviderRequestAndSave()
    RC-->>TP: Provider-Specific Body
    TP->>TP: retryRequest()
    TP->>RS: create()
    RS->>RS: getResponse() (Calls responseHandler)
    RS-->>TP: Normalized Response
    TP->>H: Final Response
```
Sources: [src/handlers/handlerUtils.ts:35-43](), [src/handlers/services/requestContext.ts:211-224](), [src/handlers/services/responseService.ts:31-71](), [src/handlers/services/responseService.ts:73-97]()

---

## Response Normalization & Headers

The `ResponseService` ensures that regardless of the provider used, the response adheres to the gateway's unified structure.

### Header Management
The gateway appends several tracking headers to the final response [src/handlers/services/responseService.ts:105-124]():
*   `x-portkey-last-used-option-index`: The index of the provider that finally succeeded.
*   `x-portkey-trace-id`: The unique trace ID for the request.
*   `x-portkey-retry-attempt-count`: Total number of retries performed.
*   `x-portkey-cache-status`: Indicates if the response was a `HIT`, `MISS`, or `DISABLED`.

### Provider-Specific Transformation
The `responseHandler` multiplexes the raw response to the correct transformer based on the provider and endpoint [src/handlers/responseHandlers.ts:38-77](). It handles:
*   **Streaming**: Processes SSE streams via `handleStreamingMode` [src/handlers/responseHandlers.ts:118-129]().
*   **Binary Data**: Manages audio and image responses [src/handlers/responseHandlers.ts:132-149]().
*   **JSON to Stream**: Can convert a cached JSON response back into a stream for unified consumption [src/handlers/responseHandlers.ts:81-97]().

### Streaming Transformation Details
The gateway implements specialized readers for different provider stream formats:
*   **AWS Stream**: `readAWSStream` handles binary framing and CRC checks for Amazon Bedrock [src/handlers/streamHandler.ts:61-137]().
*   **Standard SSE**: `readStream` uses a configurable `splitPattern` to parse chunks from most providers [src/handlers/streamHandler.ts:139-209]().

Sources:
- `src/handlers/handlerUtils.ts`
- `src/handlers/proxyHandler.ts`
- `src/handlers/responseHandlers.ts`
- `src/handlers/streamHandler.ts`
- `src/handlers/retryHandler.ts`
- `src/handlers/services/requestContext.ts`
- `src/handlers/services/responseService.ts`
- `src/handlers/services/preRequestValidatorService.ts`
- `src/services/conditionalRouter.ts`
- `src/types/requestBody.ts`

---

# Page: Request Transformation & Provider Abstraction

# Request Transformation & Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [src/globals.ts](src/globals.ts)
- [src/index.ts](src/index.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/bedrock/countTokens.ts](src/providers/bedrock/countTokens.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/providers/open-ai-base/constants.ts](src/providers/open-ai-base/constants.ts)
- [src/providers/open-ai-base/createModelResponse.ts](src/providers/open-ai-base/createModelResponse.ts)
- [src/providers/open-ai-base/helpers.ts](src/providers/open-ai-base/helpers.ts)
- [src/providers/open-ai-base/index.ts](src/providers/open-ai-base/index.ts)
- [src/providers/openai/api.ts](src/providers/openai/api.ts)
- [src/providers/openai/createSpeech.ts](src/providers/openai/createSpeech.ts)
- [src/providers/openai/index.ts](src/providers/openai/index.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/services/transformToProviderRequest.ts](src/services/transformToProviderRequest.ts)
- [src/types/inputList.ts](src/types/inputList.ts)
- [src/types/modelResponses.ts](src/types/modelResponses.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



The Portkey AI Gateway provides a unified interface for interacting with over 45 LLM providers by abstracting their unique API schemas. This is achieved through a robust transformation engine that converts OpenAI-compatible requests into provider-specific payloads and normalizes the responses back to a standard format.

### Overview of Transformation Flow

The transformation process is triggered during the request lifecycle after target resolution. The gateway uses a registry of `ProviderConfigs` to determine how each field in the incoming request should be mapped, transformed, or validated for the selected provider.

#### High-Level Data Flow
The following diagram bridges the transformation logic from the incoming request to the final provider-specific payload, highlighting the internal service functions and code entities.

```mermaid
graph TD
    subgraph "Request Entry"
        A["Incoming OpenAI Request Body"] --> B["chatCompletionsHandler"]
    end

    subgraph "Transformation Engine [src/services/transformToProviderRequest.ts]"
        B --> C["transformToProviderRequestJSON"]
        C --> D["transformUsingProviderConfig"]
        D --> E["getValue"]
        E --> S["setNestedProperty"]
    end

    subgraph "Provider Registry [src/providers/index.ts]"
        F["Providers Registry Object"] -.-> D
        G["ParameterConfig Rules"] -.-> E
    end

    subgraph "Execution"
        S --> H["Provider-Specific Payload"]
        H --> I["HTTP Fetch Client"]
    end

    linkStyle 1 stroke-width:2px;
    linkStyle 2 stroke-width:2px;
```
**Sources:** [src/services/transformToProviderRequest.ts:143-162](), [src/services/transformToProviderRequest.ts:75-127](), [src/services/transformToProviderRequest.ts:28-73](), [src/services/transformToProviderRequest.ts:16-26](), [src/handlers/chatCompletionsHandler.ts:1-20]()

---

### Core Transformation Components

The abstraction layer relies on three primary data structures and functions defined in the `src/providers` and `src/services` directories.

#### 1. ProviderConfig
A `ProviderConfig` is a mapping object where each key represents a standard OpenAI parameter (e.g., `messages`, `temperature`). The value is a `ParameterConfig` object or an array of `ParameterConfig` objects defining how that parameter behaves for the specific provider.

**Sources:** [src/providers/types.ts:38-41](), [src/services/transformToProviderRequest.ts:83-90]()

#### 2. ParameterConfig
This interface defines the rules for a single parameter:
- `param`: The actual key name expected by the provider API [src/providers/types.ts:21]().
- `default`: A default value (or function to generate one) if the parameter is missing [src/providers/types.ts:23]().
- `transform`: A function to programmatically alter the value (e.g., converting OpenAI's `messages` array into a provider-specific format) [src/providers/types.ts:31]().
- `min` / `max`: Constraints enforced by the gateway before sending the request [src/providers/types.ts:25-27]().

**Sources:** [src/providers/types.ts:19-32](), [src/services/transformToProviderRequest.ts:28-73](), [src/services/transformToProviderRequest.ts:108-123]()

#### 3. transformToProviderRequest
The main service responsible for orchestrating the transformation. It supports JSON, FormData, and raw ReadableStream payloads.

| Function | Role |
| :--- | :--- |
| `transformToProviderRequestJSON` | Entry point for JSON-based LLM APIs. Retrieves the config from the registry and calls `transformUsingProviderConfig` [src/services/transformToProviderRequest.ts:143-162](). |
| `transformUsingProviderConfig` | Iterates through the `ProviderConfig` and applies `getValue` to each parameter [src/services/transformToProviderRequest.ts:75-127](). |
| `getValue` | Handles logic for `transform` functions, defaults, and min/max enforcement for a specific value [src/services/transformToProviderRequest.ts:28-73](). |
| `setNestedProperty` | Allows mapping flat OpenAI keys to nested provider structures (e.g., mapping `user` to `metadata.user_id`) [src/services/transformToProviderRequest.ts:16-26](). |

**Sources:** [src/services/transformToProviderRequest.ts:16-26](), [src/services/transformToProviderRequest.ts:143-162](), [src/services/transformToProviderRequest.ts:75-127](), [src/services/transformToProviderRequest.ts:210-223]()

---

### Implementation Details: Complex Transformations

While many parameters are simple renames, complex parameters like `messages` often require custom logic to handle provider-specific content types.

#### The open-ai-base Utility
Many providers are "OpenAI-compatible" but require slight adjustments. The gateway uses `open-ai-base` as a shared foundation.

- **chatCompleteParams**: A utility to generate a `ProviderConfig` by extending `OpenAIChatCompleteConfig`, allowing for parameter exclusion via `excludeObjectKeys` or default value overrides [src/providers/open-ai-base/index.ts:50-80]().
- **completeParams**: Similar to `chatCompleteParams` but for the legacy completions endpoint [src/providers/open-ai-base/index.ts:89-170]().
- **OpenAIModelResponseJSONToStreamGenerator**: A generator function that converts standard JSON responses into Server-Sent Events (SSE) using helpers like `getResponseCreatedEvent` [src/providers/open-ai-base/createModelResponse.ts:159-243]().

```mermaid
graph LR
    subgraph "Natural Language / OpenAI Space"
        M["Message { role: 'developer', content: '...' }"]
    end

    subgraph "Code Entity Space [src/providers/open-ai-base/index.ts]"
        M --> CCP["chatCompleteParams()"]
        CCP --> T["transform() function"]
        T --> SR["role: 'system'"]
    end

    subgraph "Transformed Payload"
        SR --> BP["Provider-specific Message Object"]
    end
```
**Sources:** [src/providers/open-ai-base/index.ts:50-80](), [src/providers/open-ai-base/index.ts:60-66]()

---

### Provider Registry and API Configuration

Each provider must export a configuration that implements the `ProviderConfigs` interface. This includes:
1. **api**: Configuration for base URLs (`getBaseURL`), custom headers (`headers`), and endpoint construction logic (`getEndpoint`) [src/providers/types.ts:47-83]().
2. **getConfig**: A function that returns the specific `ProviderConfig` for the requested operation based on the model or provider options [src/providers/types.ts:153-160]().
3. **requestHandlers**: Optional custom handlers for complex request types [src/providers/types.ts:152]().

**Sources:** [src/providers/index.ts:78-151](), [src/providers/openai/api.ts:3-90](), [src/providers/openai/index.ts:50-101](), [src/providers/types.ts:47-83]()

---

### Summary of Key Files

| Path | Description |
| :--- | :--- |
| `src/services/transformToProviderRequest.ts` | Core engine executing parameter mapping and transformation logic [src/services/transformToProviderRequest.ts:1-223](). |
| `src/providers/types.ts` | Defines `ProviderConfig`, `ParameterConfig`, and `ProviderAPIConfig` interfaces [src/providers/types.ts:19-160](). |
| `src/providers/index.ts` | Central registry mapping provider names to their respective configurations [src/providers/index.ts:78-151](). |
| `src/providers/open-ai-base/index.ts` | Shared utilities for OpenAI-compatible providers (chatCompleteParams, etc.) [src/providers/open-ai-base/index.ts:50-201](). |
| `src/providers/open-ai-base/createModelResponse.ts` | Configuration and generators for the OpenAI Responses API abstraction [src/providers/open-ai-base/createModelResponse.ts:40-243](). |

**Sources:** [src/services/transformToProviderRequest.ts:1-5](), [src/providers/index.ts:1-151](), [src/providers/types.ts:1-160](), [src/providers/open-ai-base/index.ts:1-15]()

---

# Page: Response Handling & Streaming

# Response Handling & Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/messagesHandler.ts](src/handlers/messagesHandler.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/services/cacheService.ts](src/handlers/services/cacheService.ts)
- [src/handlers/services/hooksService.ts](src/handlers/services/hooksService.ts)
- [src/handlers/services/logsService.ts](src/handlers/services/logsService.ts)
- [src/handlers/services/preRequestValidatorService.ts](src/handlers/services/preRequestValidatorService.ts)
- [src/handlers/services/providerContext.ts](src/handlers/services/providerContext.ts)
- [src/handlers/services/requestContext.ts](src/handlers/services/requestContext.ts)
- [src/handlers/services/responseService.ts](src/handlers/services/responseService.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/middlewares/cache/index.ts](src/middlewares/cache/index.ts)
- [src/providers/predibase/api.ts](src/providers/predibase/api.ts)
- [src/providers/predibase/chatComplete.ts](src/providers/predibase/chatComplete.ts)
- [src/providers/predibase/index.ts](src/providers/predibase/index.ts)
- [src/providers/utils.ts](src/providers/utils.ts)
- [src/providers/utils/finishReasonMap.ts](src/providers/utils/finishReasonMap.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)

</details>



The Portkey AI Gateway provides a unified response format for all supported AI providers. This normalization layer ensures that regardless of the upstream provider's API structure, the gateway returns an OpenAI-compatible response (or a specific unified format for non-chat endpoints).

## 1. Response Multiplexer: `responseHandler`

The `responseHandler` function in `src/handlers/responseHandlers.ts` acts as the central multiplexer for all incoming provider responses. It determines the appropriate transformation logic based on the `content-type` header, the status code, and whether streaming was requested [src/handlers/responseHandlers.ts:38-55]().

### Data Flow & Logic
1.  **Transformer Selection**: It identifies the correct `responseTransform` from the provider's configuration. If the provider uses a dynamic configuration (via `getConfig`), it resolves the transformers at runtime [src/handlers/responseHandlers.ts:61-70]().
2.  **Streaming Detection**: If `streamingMode` is active and the status is successful (200 or 246), it routes the response to `handleStreamingMode` [src/handlers/responseHandlers.ts:102-130]().
3.  **Binary/Specialized Handling**: It handles non-JSON types like `audio/*`, `image/*`, or `application/octet-stream` using dedicated handlers like `handleAudioResponse` or `handleImageResponse` [src/handlers/responseHandlers.ts:132-149]().
4.  **Cache Hit Conversion**: If a request is a cache hit but the user requested a stream, it uses specialized generators to convert the stored JSON back into an SSE stream [src/handlers/responseHandlers.ts:81-97]().

### Code Entity Association: Response Handling
The following diagram bridges the high-level response types to the specific internal functions and services.

Title: Response Transformation Pipeline
```mermaid
graph TD
    subgraph "Provider Response"
        Raw["Raw Response"]
    end

    subgraph "ResponseService"
        RS["ResponseService.create()"]
    end

    subgraph "responseHandler [Multiplexer]"
        RH["responseHandler()"]
        StreamCheck{"Is Streaming?"}
        TypeCheck{"Content-Type?"}
    end

    subgraph "Specialized Handlers"
        HSM["handleStreamingMode()"]
        HNSM["handleNonStreamingMode()"]
        HTR["handleTextResponse()"]
        HAR["handleAudioResponse()"]
        HJS["handleJSONToStreamResponse()"]
    end

    Raw --> RS
    RS --> RH
    RH --> StreamCheck
    StreamCheck -- "Yes & Cache Hit" --> HJS
    StreamCheck -- "Yes & Cache Miss" --> HSM
    StreamCheck -- "No" --> TypeCheck
    
    TypeCheck -- "application/json" --> HNSM
    TypeCheck -- "text/plain" --> HTR
    TypeCheck -- "audio/*" --> HAR

    HNSM --> Final["Unified OpenAI-Compatible JSON"]
    HSM --> SSE["Server-Sent Events (SSE) Stream"]
```
**Sources:** [src/handlers/responseHandlers.ts:38-182](), [src/handlers/services/responseService.ts:25-97]()

## 2. Streaming & SSE Implementation

Streaming is managed by `handleStreamingMode` and the underlying `readStream` utility. The gateway normalizes provider-specific stream formats into standard `text/event-stream` (SSE).

### `readStream` Function
This utility manages the `ReadableStream` from the provider [src/handlers/streamHandler.ts:139-209]().
*   **Buffering**: It maintains a string buffer and splits it based on a `splitPattern` (retrieved via `getStreamModeSplitPattern`) [src/handlers/streamHandler.ts:172-175]().
*   **Transformation**: Each chunk is passed to a `transformFunction` which converts the provider's raw chunk into a unified OpenAI-compatible chunk [src/handlers/streamHandler.ts:189-199]().
*   **Sleep Injection**: To prevent event loop starvation, it injects a 25ms delay for the first chunk and 1ms for subsequent chunks if `isSleepTimeRequired` is true [src/handlers/streamHandler.ts:182-187]().

### AWS Binary Stream Framing
Amazon Bedrock uses a binary framing format (EventStream) rather than plain text SSE. The gateway handles this via `readAWSStream` [src/handlers/streamHandler.ts:61-137]().
*   **Prelude Parsing**: It uses `readUInt32BE` to read the first 12 bytes to determine total length and header length [src/handlers/streamHandler.ts:38-44]().
*   **Payload Extraction**: It extracts the payload bytes, handles base64 decoding if necessary, and converts them to JSON strings for the transformer [src/handlers/streamHandler.ts:45-52]().

**Sources:** [src/handlers/streamHandler.ts:139-209](), [src/handlers/streamHandler.ts:61-137](), [src/handlers/streamHandler.ts:19-27]()

## 3. JSON-to-Stream Conversion

When a response is retrieved from the cache (stored as a full JSON object) but the client requested a stream, the gateway performs "synthetic streaming."

### Key Generators
*   **Chat Completions**: `OpenAIChatCompleteJSONToStreamResponseTransform` takes a full JSON response and breaks it into multiple `chat.completion.chunk` events [src/handlers/responseHandlers.ts:84-86]().
*   **Anthropic Support**: `anthropicMessagesJsonToStreamGenerator` provides similar functionality for Anthropic's message format [src/handlers/responseHandlers.ts:87-89]().
*   **Base Models**: `OpenAIModelResponseJSONToStreamGenerator` handles generic model responses [src/handlers/responseHandlers.ts:90-92]().

**Sources:** [src/handlers/responseHandlers.ts:81-97](), [src/handlers/streamHandler.ts:107-116]()

## 4. Normalization & `finish_reason`

The gateway ensures that the `finish_reason` and other metadata fields are consistent across providers using the `transformFinishReason` utility [src/providers/utils.ts:73-84]().

### Transformation Mapping
Each provider defines a `responseTransforms` object. For example, Predibase maps its specific response structure back to the standard OpenAI shape using `PredibaseChatCompleteResponseTransform` [src/providers/predibase/chatComplete.ts:110-148]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Error Normalization** | Provider-specific errors are caught and transformed via `generateErrorResponse` [src/providers/utils.ts:25-43](). |
| **Finish Reason** | Standardized via `finishReasonMap`. If `strictOpenAiCompliance` is true, reasons are strictly mapped to OpenAI values [src/providers/utils.ts:73-84](). |
| **Usage Stats** | Unified into `prompt_tokens`, `completion_tokens`, and `total_tokens` [src/providers/predibase/chatComplete.ts:139-143](). |

### Code Entity Association: Provider Configuration
This diagram shows how a provider (e.g., Predibase) registers its response transformers within the `ProviderConfigs` registry.

Title: Provider Response Configuration
```mermaid
classDiagram
    class ProviderConfigs {
        +Object complete
        +Object chatComplete
        +Object responseTransforms
    }
    class PredibaseConfig {
        +PredibaseChatCompleteConfig chatComplete
        +PredibaseChatCompleteResponseTransform responseTransforms.chatComplete
        +PredibaseChatCompleteStreamChunkTransform responseTransforms.stream-chatComplete
    }
    class ResponseHandler {
        +responseHandler(c, response, streamingMode)
    }

    PredibaseConfig ..|> ProviderConfigs : implements
    ResponseHandler --> PredibaseConfig : looks up transformers via provider registry
```
**Sources:** [src/providers/predibase/chatComplete.ts:14-94](), [src/providers/predibase/chatComplete.ts:110-148](), [src/handlers/responseHandlers.ts:61-77]()

## 5. Header Management

The `ResponseService` updates outgoing headers before the response is sent to the client [src/handlers/services/responseService.ts:99-134]().

1.  **Portkey Metadata**: Appends `x-portkey-last-used-option-index`, `x-portkey-trace-id`, and `x-portkey-retry-attempt-count` [src/handlers/services/responseService.ts:105-116]().
2.  **Cache Status**: If the cache was involved, it appends `x-portkey-cache-status` (HIT/MISS) [src/handlers/services/responseService.ts:118-120]().
3.  **Header Cleaning**: Deletes `content-length` (since transformation changes the body size) and removes `content-encoding` or `transfer-encoding` in Node.js environments to prevent conflicts with Hono's streaming [src/handlers/services/responseService.ts:127-131]().

**Sources:** [src/handlers/services/responseService.ts:99-135]()

---

# Page: Retry, Fallback & Timeout Logic

# Retry, Fallback & Timeout Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/globals.ts](src/globals.ts)
- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



Portkey AI Gateway provides a robust resilience layer for LLM interactions. It handles transient network failures, provider rate limits, and model outages through a combination of configurable retry policies, fallback strategies, and timeout enforcements.

## Retry Mechanism

The gateway implements a retry logic that supports exponential backoff and respects provider-specific rate limit headers.

### Core Implementation
The primary entry point for retries is the `retryRequest` function in `src/handlers/retryHandler.ts`. It wraps the standard `fetch` call with the `async-retry` library [src/handlers/retryHandler.ts:65-78]().

1.  **Status Code Filtering**: Retries are only triggered if the response status code matches the `statusCodesToRetry` array [src/handlers/retryHandler.ts:103-104](). By default, the gateway retries on `429`, `500`, `502`, `503`, and `504` [src/globals.ts:38]().
2.  **Retry-After Compliance**: If a `429` (Too Many Requests) is received and `followProviderRetry` is enabled, the gateway searches for standard headers: `retry-after-ms`, `x-ms-retry-after-ms`, or `retry-after` [src/handlers/retryHandler.ts:110-115]().
3.  **MAX_RETRY_LIMIT_MS**: To prevent hanging requests, the gateway enforces a maximum cumulative retry wait time of 60 seconds [src/globals.ts:5](). If the provider's `retry-after` value exceeds this limit or the remaining budget, the retry is skipped [src/handlers/retryHandler.ts:130-137]().

### Code Entity Space: Retry Flow
The following diagram maps the logical retry flow to the specific functions and constants in the codebase.

```mermaid
graph TD
    subgraph "src/handlers/retryHandler.ts"
        A["retryRequest()"] --> B["fetchWithTimeout()"]
        B --> C{"Check Status"}
        C -- "In statusCodesToRetry?" --> D["Calculate Backoff"]
        D --> E{"followProviderRetry?"}
        E -- "Yes" --> F["Check POSSIBLE_RETRY_STATUS_HEADERS"]
        F --> G["Enforce MAX_RETRY_LIMIT_MS"]
        G --> A
    end
    
    subgraph "src/globals.ts"
        J["POSSIBLE_RETRY_STATUS_HEADERS"]
        K["MAX_RETRY_LIMIT_MS"]
        L["RETRY_STATUS_CODES"]
    end
    
    F -.-> J
    G -.-> K
    C -.-> L
```
**Sources:** [src/handlers/retryHandler.ts:65-154](), [src/globals.ts:5-11](), [src/globals.ts:38]()

---

## Fallback Logic

Fallback is a routing strategy where the gateway switches to an alternative "target" (provider or configuration) when the primary target fails.

### Execution Engine
Fallbacks are managed by `tryTargetsRecursively`, which iterates through a list of `Targets` defined in the configuration. This function is the recursive engine that implements the strategy logic [src/handlers/handlerUtils.ts:23]().

-   **Triggering**: A fallback occurs if the current target returns a status code defined in `onStatusCodes` [src/types/requestBody.ts:31]().
-   **Recursive Resolution**: The gateway supports nested strategies. For example, a `fallback` strategy can contain a `loadbalance` strategy as one of its targets [src/types/requestBody.ts:217]().
-   **Selection Logic**: In `loadbalance` mode, the gateway uses `selectProviderByWeight` to pick a target based on assigned probabilities [src/handlers/handlerUtils.ts:204-215]().

### Code Entity Space: Strategy Resolution
This diagram shows how the gateway coordinates between different strategy modes defined in the `StrategyModes` enum.

```mermaid
graph TD
    subgraph "src/handlers/handlerUtils.ts"
        TR["tryTargetsRecursively()"] --> SM{"StrategyModes"}
        SM -- "FALLBACK" --> FB["Iterate targets sequentially"]
        SM -- "LOADBALANCE" --> LB["selectProviderByWeight()"]
        SM -- "CONDITIONAL" --> CR["ConditionalRouter.resolve()"]
    end

    subgraph "src/types/requestBody.ts"
        ST["StrategyModes Enum"]
        RS["RetrySettings Interface"]
        TG["Targets Interface"]
    end

    subgraph "src/services/conditionalRouter.ts"
        CR_ENTITY["ConditionalRouter"]
    end

    SM -.-> ST
    TR -.-> TG
    CR -.-> CR_ENTITY
    FB -.-> RS
```
**Sources:** [src/handlers/handlerUtils.ts:204-215](), [src/types/requestBody.ts:22-27](), [src/handlers/proxyHandler.ts:35-43](), [src/handlers/handlerUtils.ts:27](), [src/types/requestBody.ts:186-225]()

---

## Timeout Management

The gateway provides two layers of timeout protection: global limits and request-specific overrides.

### Implementation Details
1.  **Request Timeout**: Users can specify a `requestTimeout` in milliseconds within the `Options` or `Targets` config object [src/types/requestBody.ts:83](). This is also exposed via the `x-portkey-request-timeout` header [src/globals.ts:24]().
2.  **AbortController**: The `fetchWithTimeout` function uses a native `AbortController`. If the timer expires before the fetch completes, `controller.abort()` is called [src/handlers/retryHandler.ts:10-11]().
3.  **Normalization**: When a timeout occurs, the gateway returns a standard `408 Request Timeout` status code with a JSON error body [src/handlers/retryHandler.ts:27-43]().

| Feature | Code Reference | Description |
| :--- | :--- | :--- |
| Timeout Status Code | `408` [src/globals.ts:40]() | Returned when `AbortError` is caught in `fetchWithTimeout`. |
| Max Retry Duration | `MAX_RETRY_LIMIT_MS` [src/globals.ts:5]() | Default cumulative cap for retries (60s). |
| Timeout Logic | `fetchWithTimeout` [src/handlers/retryHandler.ts:4-50]() | Wraps fetch with `AbortController` signal and handles `AbortError`. |

**Sources:** [src/globals.ts:5](), [src/globals.ts:40](), [src/handlers/retryHandler.ts:4-50](), [src/types/requestBody.ts:83]()

---

## Data Flow: End-to-End Resilience

When a request enters the gateway, it is processed through the routing and handler pipeline.

1.  **Handling**: The `proxyHandler` (or specific endpoint handlers) calls `tryTargetsRecursively` to begin the execution pipeline [src/handlers/proxyHandler.ts:35-43]().
2.  **Execution**: `tryTargetsRecursively` invokes `retryRequest`. If all retry attempts for a specific target fail with a retryable status code, the logic moves to the next fallback target [src/handlers/retryHandler.ts:166-172]().
3.  **Request Construction**: For every attempt, `constructRequest` is called to build the `fetch` options, including headers and body [src/handlers/handlerUtils.ts:169-193]().
4.  **Response**: The final response (either a success or the last failure) is processed by the `responseHandler`, which manages streaming or non-streaming normalization [src/handlers/responseHandlers.ts:38-55]().

**Sources:** [src/handlers/handlerUtils.ts:169-193](), [src/handlers/proxyHandler.ts:26-45](), [src/handlers/responseHandlers.ts:38-182](), [src/handlers/retryHandler.ts:65-78]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [initializeSettings.ts](initializeSettings.ts)
- [src/handlers/services/cacheService.ts](src/handlers/services/cacheService.ts)
- [src/handlers/services/hooksService.ts](src/handlers/services/hooksService.ts)
- [src/handlers/services/logsService.ts](src/handlers/services/logsService.ts)
- [src/handlers/services/preRequestValidatorService.ts](src/handlers/services/preRequestValidatorService.ts)
- [src/handlers/services/providerContext.ts](src/handlers/services/providerContext.ts)
- [src/handlers/services/requestContext.ts](src/handlers/services/requestContext.ts)
- [src/handlers/services/responseService.ts](src/handlers/services/responseService.ts)
- [src/middlewares/cache/index.ts](src/middlewares/cache/index.ts)
- [src/services/realtimeLlmEventParser.ts](src/services/realtimeLlmEventParser.ts)
- [src/shared/services/cache/backends/cloudflareKV.ts](src/shared/services/cache/backends/cloudflareKV.ts)
- [src/shared/services/cache/backends/file.ts](src/shared/services/cache/backends/file.ts)
- [src/shared/services/cache/backends/memory.ts](src/shared/services/cache/backends/memory.ts)
- [src/shared/services/cache/backends/redis.ts](src/shared/services/cache/backends/redis.ts)
- [src/shared/services/cache/index.ts](src/shared/services/cache/index.ts)
- [src/shared/services/cache/utils/rateLimiter.ts](src/shared/services/cache/utils/rateLimiter.ts)

</details>



The Portkey AI Gateway features a pluggable caching architecture designed to reduce latency and API costs by storing and reusing provider responses. The system supports multiple storage backends and offers both exact-match (simple) and similarity-based (semantic) caching modes.

## Architecture Overview

The caching system is integrated into the request lifecycle via the `CacheService` and the `memoryCache` middleware. It operates by intercepting requests before they reach the provider and attempting to retrieve a stored response based on a generated cache key.

### Data Flow

1.  **Key Generation**: A unique SHA-256 hash is generated by `getCacheKey` using the request body and the target provider URL [src/middlewares/cache/index.ts:14-26]().
2.  **Cache Lookup**: The `CacheService.getCachedResponse` method retrieves the `getFromCache` function from the Hono context and executes it [src/handlers/services/cacheService.ts:43-45, 93-102]().
3.  **Middleware Execution**: If a hit occurs, a `CacheResponseObject` is returned. If the request was successful, the `ResponseService` updates headers with the cache status (e.g., `HIT`) [src/handlers/services/cacheService.ts:129-135, src/handlers/services/responseService.ts:118-120]().
4.  **Cache Storage**: After a successful provider response, the `putInCache` function (called via the `memoryCache` middleware) stores the result [src/middlewares/cache/index.ts:60-81, 98-111]().

### Component Interaction

The following diagram illustrates the relationship between the core caching entities:

**Cache Service Interaction**
```mermaid
sequenceDiagram
    participant H as "hono::Context"
    participant CS as "CacheService"
    participant RS as "ResponseService"
    participant CB as "CacheBackend (Redis/KV/Mem)"

    H->>CS: "getCachedResponse(context, headers)"
    CS->>H: "get('getFromCache')"
    H-->>CS: "Function Reference"
    CS->>CB: "get(cacheKey)"
    CB-->>CS: "CacheEntry | null"
    
    alt "Cache Hit"
        CS-->>H: "CacheResponseObject (Status: HIT)"
    else "Cache Miss"
        CS-->>H: "CacheResponseObject (Status: MISS)"
        Note over H: "Proceed to Provider"
        RS->>CB: "set(cacheKey, responseBody, options)"
    end
```
Sources: [src/handlers/services/cacheService.ts:78-136](), [src/handlers/services/responseService.ts:15-23](), [src/middlewares/cache/index.ts:29-58]()

## Cache Modes

The gateway supports different caching strategies defined in the `CacheSettings` within the `RequestContext` [src/handlers/services/requestContext.ts:162-182]().

| Mode | Description |
| :--- | :--- |
| `simple` | Exact match caching. The request body and URL must be identical to trigger a hit [src/middlewares/cache/index.ts:15-16, 98](). |
| `semantic` | Similarity-based caching. Matches requests with similar intent (Status: `SEMANTIC_HIT`) [src/middlewares/cache/index.ts:7](). |
| `DISABLED` | Explicitly bypasses the caching layer [src/handlers/services/requestContext.ts:181](). |

## Cache Key Generation

The `getCacheKey` function creates a deterministic identifier for every request. It ensures that variations in the provider endpoint or request parameters result in different cache entries.

```typescript
const getCacheKey = async (requestBody: any, url: string) => {
  const stringToHash = `${JSON.stringify(requestBody)}-${url}`;
  const myText = new TextEncoder().encode(stringToHash);
  let cacheDigest = await crypto.subtle.digest({ name: 'SHA-256' }, myText);
  // ... conversion to hex string
};
```
Sources: [src/middlewares/cache/index.ts:14-26]()

## Supported Backends

The system uses a pluggable backend architecture. While `inMemoryCache` is the internal default for the simple middleware [src/middlewares/cache/index.ts:3](), the gateway provides specialized backends for distributed environments.

### Cloudflare KV Backend
Used when deploying on Cloudflare Workers. It maps the internal `CacheBackend` interface to Cloudflare's `KVNamespace`.

*   **File**: `src/shared/services/cache/backends/cloudflareKV.ts`
*   **Implementation**: `CloudflareKVCacheBackend` [src/shared/services/cache/backends/cloudflareKV.ts:28]()
*   **TTL Handling**: Leverages native `expirationTtl` in Cloudflare KV via `ICloudflareKVClient.set` [src/shared/services/cache/backends/cloudflareKV.ts:195]().

### Redis Backend
Used for high-performance, distributed caching in Node.js environments. It supports advanced features like Lua scripting for atomic operations.

*   **File**: `src/shared/services/cache/backends/redis.ts`
*   **Rate Limiting**: Includes a `RedisRateLimiter` that uses a Lua script (`RATE_LIMIT_LUA`) to manage token buckets in Redis [src/shared/services/cache/utils/rateLimiter.ts:5-82]().

### Backend Comparison

| Backend | Class Name | Environment | Persistence |
| :--- | :--- | :--- | :--- |
| Memory | `MemoryCacheBackend` | Any | Volatile |
| File | `FileCacheBackend` | Node.js | Persistent (Local) |
| Redis | `RedisCacheBackend` | Node.js | Persistent (Distributed) |
| Cloudflare KV | `CloudflareKVCacheBackend` | Workers | Persistent (Distributed) |

Sources: [src/shared/services/cache/backends/cloudflareKV.ts:28-175](), [src/shared/services/cache/utils/rateLimiter.ts:84-112](), [src/shared/services/cache/backends/redis.ts:23-227]()

## Implementation Details

### CacheService Integration
The `CacheService` is responsible for determining if an endpoint is cacheable. Certain operations, such as file uploads or batch management, are explicitly excluded from caching to prevent data inconsistency [src/handlers/services/cacheService.ts:22-41]().

**Non-Cacheable Endpoints**:
*   `uploadFile`, `deleteFile`, `retrieveFile`, `retrieveFileContent` [src/handlers/services/cacheService.ts:24-28]()
*   `createBatch`, `cancelBatch`, `getBatchOutput`, `listBatches` [src/handlers/services/cacheService.ts:29-33]()
*   `imageEdit` [src/handlers/services/cacheService.ts:38]()

### TTL and Expiration
TTL (Time-To-Live) is managed via the `maxAge` property in the `CacheSettings`.
*   If `maxAge` is provided in the request config, it is parsed and used by the service [src/handlers/services/requestContext.ts:169-171]().
*   The `memoryCache` middleware defaults to a 24-hour TTL (`new Date().getTime() + 24 * 60 * 60 * 1000`) if not specified [src/middlewares/cache/index.ts:107-109]().
*   Backends like `RedisCacheBackend` handle TTL by passing the `EX` flag to the Redis `SET` command [src/shared/services/cache/backends/redis.ts:112]().

### Forced Refresh
Clients can bypass the cache and force a fresh response from the provider by including the `x-portkey-cache-force-refresh` header in their request [src/middlewares/cache/index.ts:38-40]().

## System Class Diagram

This diagram maps the logical caching components to their respective TypeScript classes and interfaces.

```mermaid
classDiagram
    class RequestContext {
        +CacheSettings cacheConfig
        +get cacheConfig()
    }
    class CacheService {
        +isEndpointCacheable(endpoint)
        +getCachedResponse(context, headers)
    }
    class CacheBackend {
        <<interface>>
        +get(key, namespace)
        +set(key, value, options)
        +delete(key, namespace)
    }
    class CloudflareKVCacheBackend {
        -ICloudflareKVClient client
        +getStats()
    }
    class RedisCacheBackend {
        -Redis client
        +evalsha(sha, keys, args)
    }
    class ResponseService {
        +updateHeaders(response, cacheStatus)
    }
    class LogsService {
        +createLogObject()
    }

    CacheService ..> RequestContext : "uses"
    CacheService ..> CacheBackend : "interacts with"
    CloudflareKVCacheBackend ..|> CacheBackend
    RedisCacheBackend ..|> CacheBackend
    ResponseService ..> CacheService : "reports status"
    LogsService ..> RequestContext : "extracts cacheMode/cacheMaxAge"
```
Sources: [src/handlers/services/cacheService.ts:16-20](), [src/handlers/services/requestContext.ts:16-37, 162-182](), [src/shared/services/cache/backends/cloudflareKV.ts:28](), [src/handlers/services/responseService.ts:25-29](), [src/handlers/services/logsService.ts:199-200](), [src/shared/services/cache/backends/redis.ts:23]()

---

# Page: Realtime & WebSocket Support

# Realtime & WebSocket Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [initializeSettings.ts](initializeSettings.ts)
- [src/handlers/realtimeHandler.ts](src/handlers/realtimeHandler.ts)
- [src/handlers/realtimeHandlerNode.ts](src/handlers/realtimeHandlerNode.ts)
- [src/handlers/websocketUtils.ts](src/handlers/websocketUtils.ts)
- [src/services/realtimeLlmEventParser.ts](src/services/realtimeLlmEventParser.ts)
- [src/shared/services/cache/backends/cloudflareKV.ts](src/shared/services/cache/backends/cloudflareKV.ts)
- [src/shared/services/cache/backends/file.ts](src/shared/services/cache/backends/file.ts)
- [src/shared/services/cache/backends/memory.ts](src/shared/services/cache/backends/memory.ts)

</details>



The Portkey AI Gateway provides support for the OpenAI Realtime API and other WebSocket-based LLM interactions. It acts as a transparent proxy that intercepts WebSocket connections, handles authentication and provider-specific endpoint resolution, and parses streaming events for observability and logging purposes.

The implementation is split into two primary handlers to support different execution environments: Cloudflare Workers (using the `WebSocketPair` API) and Node.js (using the `ws` library via Hono's middleware).

## Architecture Overview

The gateway manages a bidirectional connection between a client (e.g., a frontend application) and an upstream provider (e.g., OpenAI).

### Data Flow
1.  **Handshake**: The client initiates a WebSocket upgrade request to the gateway.
2.  **Configuration**: The gateway extracts provider configuration from request headers using `constructConfigFromRequestHeaders` [src/handlers/realtimeHandler.ts:34-36]().
3.  **Upstream Connection**: The gateway establishes a second WebSocket connection to the provider's realtime endpoint.
4.  **Event Proxying**: Messages from the client are forwarded to the provider, and messages from the provider are forwarded back to the client.
5.  **Event Parsing**: The `RealtimeLlmEventParser` asynchronously processes provider messages to capture metadata and logs without blocking the socket [src/handlers/websocketUtils.ts:13-21]().

### Code Entity Relationship
The following diagram shows how the core WebSocket components interact during a session.

**WebSocket Interaction Diagram**
```mermaid
graph TD
    subgraph "Client_Space"
        [Client_WebSocket]
    end

    subgraph "Gateway_Entity_Space"
        [realTimeHandler_or_realTimeHandlerNode]
        [websocketUtils]
        [RealtimeLlmEventParser]
    end

    subgraph "Upstream_Space"
        [Provider_WebSocket_e.g._OpenAI]
    end

    [Client_WebSocket] <-->|"Upgrade Request"| [realTimeHandler_or_realTimeHandlerNode]
    [realTimeHandler_or_realTimeHandlerNode] -->|"getURLForOutgoingConnection"| [websocketUtils]
    [realTimeHandler_or_realTimeHandlerNode] -->|"getOptionsForOutgoingConnection"| [websocketUtils]
    [realTimeHandler_or_realTimeHandlerNode] <-->|"addListeners"| [websocketUtils]
    [websocketUtils] <-->|"Proxy Messages"| [Provider_WebSocket_e.g._OpenAI]
    [websocketUtils] -->|"handleEvent"| [RealtimeLlmEventParser]
```
Sources: [src/handlers/realtimeHandler.ts:30-92](), [src/handlers/websocketUtils.ts:6-52](), [src/handlers/realtimeHandlerNode.ts:10-111]()

---

## Environment-Specific Handlers

The gateway detects the environment and utilizes the appropriate handler to manage the WebSocket lifecycle.

### 1. Cloudflare Workers (`realTimeHandler`)
In the Cloudflare Workers environment, the gateway uses the `WebSocketPair` object to create a client-server socket pair.

*   **Logic**: It creates a `WebSocketPair`, accepts the "server" side locally, and returns the "client" side in a `101 Switching Protocols` response [src/handlers/realtimeHandler.ts:63-76]().
*   **Upstream**: It uses a standard `fetch` call with a `webSocket` property in the response to connect to the provider via `getOutgoingWebSocket` [src/handlers/realtimeHandler.ts:13-28]().

### 2. Node.js (`realTimeHandlerNode`)
For Node.js environments, the gateway utilizes Hono's `WSEvents` interface and the `ws` library [src/handlers/realtimeHandlerNode.ts:3]().

*   **Logic**: It returns an object containing `onOpen`, `onMessage`, `onClose`, and `onError` callbacks [src/handlers/realtimeHandlerNode.ts:87-101]().
*   **Synchronization**: It uses a `Promise` (`checkWebSocketOpen`) to ensure the upstream connection is established before allowing the client to send messages [src/handlers/realtimeHandlerNode.ts:79-85]().

Sources: [src/handlers/realtimeHandler.ts:30-92](), [src/handlers/realtimeHandlerNode.ts:10-111]()

---

## WebSocket Utilities

The `websocketUtils.ts` file contains shared logic for constructing connection parameters and managing listeners.

### Key Functions

| Function | Purpose |
| :--- | :--- |
| `getURLForOutgoingConnection` | Resolves the provider's base URL and realtime endpoint using `apiConfig.getBaseURL` and `apiConfig.getEndpoint` [src/handlers/websocketUtils.ts:76-95](). |
| `getOptionsForOutgoingConnection` | Generates necessary headers (Upgrade, Connection, Keep-Alive) for the upstream handshake [src/handlers/websocketUtils.ts:54-74](). |
| `addListeners` | Attaches event listeners to both client and server sockets to facilitate bidirectional proxying and error handling [src/handlers/websocketUtils.ts:6-52](). |

### Event Listening Logic
When a message is received from the provider (`outgoingWebSocket`), the gateway:
1.  Sends the raw data to the `server` (client-facing) socket [src/handlers/websocketUtils.ts:14]().
2.  Attempts to parse the JSON and passes it to the `RealtimeLlmEventParser.handleEvent` [src/handlers/websocketUtils.ts:15-17]().

Sources: [src/handlers/websocketUtils.ts:1-96]()

---

## Realtime Event Parsing

The `RealtimeLlmEventParser` is responsible for processing the stream of messages exchanged over the WebSocket. Unlike standard Chat Completions which have a fixed request/response cycle, Realtime events are granular.

### Session State and Handlers
The `RealtimeLlmEventParser` maintains an internal `sessionState` to track the conversation history and session details [src/services/realtimeLlmEventParser.ts:8-15]().

**Realtime Parsing Flow**
```mermaid
graph TD
    subgraph "RealtimeLlmEventParser"
        [handleEvent]
        [handleSessionCreated]
        [handleSessionUpdated]
        [handleConversationItemCreated]
        [handleResponseDone]
        [rebuildConversationSequence]
    end

    subgraph "Hono_Context_Logic"
        [addBackgroundTask]
        [realtimeEventParser_hook]
    end

    [handleEvent] -->|"session.created"| [handleSessionCreated]
    [handleEvent] -->|"session.updated"| [handleSessionUpdated]
    [handleEvent] -->|"conversation.item.created"| [handleConversationItemCreated]
    [handleEvent] -->|"response.done"| [handleResponseDone]
    
    [handleSessionCreated] -.->|"trigger"| [realtimeEventParser_hook]
    [handleResponseDone] --> [rebuildConversationSequence]
    [rebuildConversationSequence] -->|"ordered items"| [realtimeEventParser_hook]
    [realtimeEventParser_hook] --> [addBackgroundTask]
```

### Supported Events
The parser specifically handles the following OpenAI Realtime events [src/services/realtimeLlmEventParser.ts:19-41]():
*   `session.created` / `session.updated`: Stores session configuration and triggers background tasks [src/services/realtimeLlmEventParser.ts:44-85]().
*   `conversation.item.created`: Adds items to the internal session map [src/services/realtimeLlmEventParser.ts:88-91]().
*   `response.done`: Finalizes response tracking and rebuilds the conversation sequence for logging [src/services/realtimeLlmEventParser.ts:97-130]().

### Conversation Reconstruction
Since events can arrive out of order or represent partial state, `rebuildConversationSequence` traverses the conversation chain using `previous_item_id` to ensure logs reflect the correct chronological order [src/services/realtimeLlmEventParser.ts:142-160]().

Sources: [src/services/realtimeLlmEventParser.ts:1-165](), [src/handlers/websocketUtils.ts:13-21]()

---

## Error Handling & Connection Closure

The gateway ensures that if one side of the connection terminates or errors, the other side is cleaned up to prevent memory leaks or hanging sockets.

*   **Normal Closure**: If the upstream sends a `1005` (Normal Closure), the gateway closes the client socket [src/handlers/websocketUtils.ts:31-33]().
*   **Error Propagation**: Errors on the `outgoingWebSocket` trigger a `close()` on the `server` socket [src/handlers/websocketUtils.ts:38-41]().
*   **Node.js Specifics**: In `realTimeHandlerNode`, if the upstream connection fails during the initial handshake, the gateway sets a `websocketError` flag in the Hono context [src/handlers/realtimeHandlerNode.ts:103]().

Sources: [src/handlers/websocketUtils.ts:23-52](), [src/handlers/realtimeHandlerNode.ts:94-100]()

---

# Page: OpenAI Responses API Support

# OpenAI Responses API Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [src/handlers/chatCompletionsHandler.ts](src/handlers/chatCompletionsHandler.ts)
- [src/handlers/completionsHandler.ts](src/handlers/completionsHandler.ts)
- [src/handlers/createSpeechHandler.ts](src/handlers/createSpeechHandler.ts)
- [src/handlers/createTranscriptionHandler.ts](src/handlers/createTranscriptionHandler.ts)
- [src/handlers/createTranslationHandler.ts](src/handlers/createTranslationHandler.ts)
- [src/handlers/embeddingsHandler.ts](src/handlers/embeddingsHandler.ts)
- [src/handlers/imageGenerationsHandler.ts](src/handlers/imageGenerationsHandler.ts)
- [src/index.ts](src/index.ts)
- [src/providers/bedrock/countTokens.ts](src/providers/bedrock/countTokens.ts)
- [src/providers/open-ai-base/constants.ts](src/providers/open-ai-base/constants.ts)
- [src/providers/open-ai-base/createModelResponse.ts](src/providers/open-ai-base/createModelResponse.ts)
- [src/providers/open-ai-base/helpers.ts](src/providers/open-ai-base/helpers.ts)
- [src/providers/open-ai-base/index.ts](src/providers/open-ai-base/index.ts)
- [src/providers/openai/api.ts](src/providers/openai/api.ts)
- [src/providers/openai/createSpeech.ts](src/providers/openai/createSpeech.ts)
- [src/providers/openai/createTranscription.ts](src/providers/openai/createTranscription.ts)
- [src/providers/openai/createTranslation.ts](src/providers/openai/createTranslation.ts)
- [src/providers/openai/index.ts](src/providers/openai/index.ts)
- [src/providers/stability-ai/api.ts](src/providers/stability-ai/api.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/services/transformToProviderRequest.ts](src/services/transformToProviderRequest.ts)
- [src/types/inputList.ts](src/types/inputList.ts)
- [src/types/modelResponses.ts](src/types/modelResponses.ts)

</details>



The Portkey AI Gateway provides full support for the OpenAI Responses API (`/v1/responses`), enabling a unified interface for model-driven interactions that include tool calls, web searches, and file searches. This implementation leverages the `modelResponsesHandler` to manage the lifecycle of response objects, supporting both synchronous JSON and Server-Sent Events (SSE) streaming.

## 1. Request Handling & Routing

The Responses API is integrated into the Hono application instance and routed to the `modelResponsesHandler`. This handler manages four primary operations: creating, retrieving, deleting, and listing input items for responses.

### Route Mapping
The gateway maps OpenAI-compatible endpoints to the internal handler:

| Endpoint | Operation | Code Entity |
| :--- | :--- | :--- |
| `POST /v1/responses` | Create Model Response | `createModelResponse` |
| `GET /v1/responses/:id` | Retrieve Response | `getModelResponse` |
| `DELETE /v1/responses/:id` | Delete Response | `deleteModelResponse` |
| `GET /v1/responses/:id/input_items` | List Input Items | `listResponseInputItems` |

### Handler Implementation
The `modelResponsesHandler` utilizes `tryTargetsRecursively` to process requests, ensuring that the gateway's core features like retries, fallbacks, and load balancing are available for the Responses API [src/index.ts:227-248]().

### Data Flow: Create Model Response
The following diagram illustrates how a request flows from the Hono router to the provider-specific transformation layer.

**Responses API Request Flow**
```mermaid
graph TD
    subgraph "Hono Router (src/index.ts)"
        R["POST /v1/responses"] --> H["modelResponsesHandler"]
    end

    subgraph "Core Pipeline (src/handlers/handlerUtils.ts)"
        H --> TT["tryTargetsRecursively"]
        TT --> TR["transformToProviderRequest"]
    end

    subgraph "Provider Logic (src/providers/openai/index.ts)"
        TR --> PC["OpenAICreateModelResponseConfig"]
        PC --> RT["Response Transformer"]
    end

    subgraph "Natural Language Space"
        RT --> LLM["LLM Provider (OpenAI)"]
    end
```
Sources: [src/index.ts:227-248](), [src/handlers/modelResponsesHandler.ts:1-50](), [src/providers/openai/index.ts:65-100]()

## 2. Configuration & Parameter Mapping

The `OpenAICreateModelResponseConfig` defines how incoming gateway parameters are mapped to the provider's expected schema. This configuration is centralized in the `open-ai-base` module to allow reusability across OpenAI-compatible providers.

### Key Parameters Supported
The gateway supports the full suite of OpenAI Response parameters [src/providers/open-ai-base/createModelResponse.ts:40-157]():
*   **Core**: `model`, `input`, `instructions`, `stream`.
*   **Tools**: `tools`, `tool_choice`, `max_tool_calls`, `parallel_tool_calls`.
*   **Search**: `web_search` and `file_search` configurations.
*   **Advanced**: `reasoning`, `modalities`, `temperature`, `top_p`, and `truncation`.

### Provider Configuration Mapping
The `createModelResponseParams` helper function initializes these parameters, allowing for exclusion or default overrides [src/providers/open-ai-base/index.ts:240-258]().

Sources: [src/providers/open-ai-base/createModelResponse.ts:40-157](), [src/providers/open-ai-base/index.ts:240-258]()

## 3. Streaming & Event Lifecycle

The Responses API uses a sophisticated streaming model that goes beyond simple text deltas. The gateway implements the `OpenAIModelResponseJSONToStreamGenerator` to transform provider JSON responses into a stream of OpenAI-compatible events [src/providers/open-ai-base/createModelResponse.ts:159-161]().

### Event Types & Sequence
The gateway handles the lifecycle of a response through specific event types:

1.  **Initialization**: `response.created`, `response.in_progress`.
2.  **Output Items**: `response.output_item.added`, `response.output_item.done`.
3.  **Content Deltas**: `response.content_part.added`, `response.content_part.delta`, `response.content_part.done`.
4.  **Terminal States**: `response.completed`, `response.failed`, `response.incomplete`.

### Tool Call Support
The generator specifically handles multiple tool call types by yielding specific event sequences [src/providers/open-ai-base/createModelResponse.ts:182-231]():

| Tool Type | Events Generated |
| :--- | :--- |
| **Function Call** | `function_call_item_added` -> `arguments_delta` -> `function_call_item_done` |
| **Web Search** | `web_search_item_added` -> `in_progress` -> `searching` -> `completed` -> `done` |
| **File Search** | `file_search_item_added` -> `in_progress` -> `searching` -> `completed` -> `done` |
| **Computer Use** | `computer_call_item_added` -> `computer_call_item_done` |

**Streaming Event Generation Logic**
```mermaid
sequenceDiagram
    participant G as JSONToStreamGenerator
    participant H as Helpers (open-ai-base/helpers.ts)
    
    G->>H: getResponseCreatedEvent()
    G->>H: getResponseInProgressEvent()
    
    loop For each OutputItem
        alt is type: "message"
            G->>H: getResponseOutputMessageItemAddedEvent()
            G->>H: getResponseOutputMessageOutputTextContentPartDeltaEvent()
        else is type: "function_call"
            G->>H: getResponseOutputFunctionCallItemAddedEvent()
            G->>H: getResponseFunctionCallArgumentsDeltaEvents()
        end
    end
    
    G->>H: getResponseCompletedEvent()
```
Sources: [src/providers/open-ai-base/createModelResponse.ts:159-300](), [src/providers/open-ai-base/helpers.ts:1-50]()

## 4. Implementation Details

### Response Transformation
Responses are normalized using dedicated transformers in `src/providers/open-ai-base/index.ts`:
*   `OpenAICreateModelResponseTransformer`: Normalizes the creation response [src/providers/openai/index.ts:96]().
*   `OpenAIGetModelResponseTransformer`: Normalizes the retrieval of an existing response [src/providers/openai/index.ts:97]().
*   `OpenAIDeleteModelResponseTransformer`: Handles the response after a deletion request [src/providers/openai/index.ts:98]().
*   `OpenAIListInputItemsResponseTransformer`: Normalizes the list of input items [src/providers/openai/index.ts:99]().

### API Configuration
The `OpenAIAPIConfig` in `src/providers/openai/api.ts` defines the endpoint resolution logic. For the Responses API, it dynamically extracts the base path from the gateway request URL to maintain compatibility with OpenAI's versioned routing [src/providers/openai/api.ts:78-85]().

Sources: [src/providers/openai/index.ts:96-100](), [src/providers/openai/api.ts:78-85](), [src/providers/open-ai-base/index.ts:240-258]()

---

# Page: Provider Integrations

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.cn.md](.github/CONTRIBUTING.cn.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/README.cn.md](.github/README.cn.md)
- [.github/README.jp.md](.github/README.jp.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [README.md](README.md)
- [docs/images/cookbook-header.png](docs/images/cookbook-header.png)
- [docs/images/cookbooks/101-configs-1.png](docs/images/cookbooks/101-configs-1.png)
- [docs/images/cookbooks/101-configs-2.png](docs/images/cookbooks/101-configs-2.png)
- [src/data/models.json](src/data/models.json)
- [src/data/providers.json](src/data/providers.json)
- [src/globals.ts](src/globals.ts)
- [src/handlers/modelsHandler.ts](src/handlers/modelsHandler.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/iointelligence/api.ts](src/providers/iointelligence/api.ts)
- [src/providers/iointelligence/index.ts](src/providers/iointelligence/index.ts)
- [src/providers/matterai/api.ts](src/providers/matterai/api.ts)
- [src/providers/matterai/chatComplete.ts](src/providers/matterai/chatComplete.ts)
- [src/providers/matterai/index.ts](src/providers/matterai/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/providers/ovhcloud/api.ts](src/providers/ovhcloud/api.ts)
- [src/providers/ovhcloud/chatComplete.ts](src/providers/ovhcloud/chatComplete.ts)
- [src/providers/ovhcloud/index.ts](src/providers/ovhcloud/index.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



Portkey AI Gateway provides a unified interface to over 45 LLM providers and 250+ models [src/globals.ts:117-192](). By normalizing disparate API schemas into a single OpenAI-compatible format, the gateway allows developers to switch between models like `gpt-4o`, `claude-3-5-sonnet`, and `gemini-1.5-pro` by simply changing a header or a config property [src/globals.ts:13-28]().

## Architectural Pattern

Every provider integration in the gateway follows a consistent modular structure located in `src/providers/`. This modularity ensures that the core gateway logic remains decoupled from specific provider quirks.

### The Provider Module Structure
A standard provider integration consists of at least two core files:

1.  **`api.ts`**: Defines the `ProviderAPIConfig`. This file specifies how to construct the base URL, how to handle authentication headers, and how to map unified gateway functions (e.g., `chatComplete`, `embed`) to specific provider endpoints [src/providers/monsterapi/api.ts:3-16]().
2.  **`index.ts`**: The entry point for the provider. It exports a `ProviderConfigs` object that bundles the API configuration, parameter transformations, and response mappings [src/providers/monsterapi/index.ts:8-14](), [src/providers/ovhcloud/index.ts:9-18]().

### Provider Registration
All supported providers are registered in the central `Providers` registry in `src/providers/index.ts` [src/providers/index.ts:78-151](). This registry maps a string identifier (e.g., `anthropic`, `openai`) to its corresponding configuration object. The gateway uses this identifier to resolve the correct transformation logic during request processing.

**Entity Mapping: Code to Integration Logic**

| System Name | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Provider ID** | `VALID_PROVIDERS` | String constants used in headers (e.g., `x-portkey-provider`) [src/globals.ts:117-192](). |
| **API Config** | `ProviderAPIConfig` | Interface defining `getBaseURL`, `getEndpoint`, and `headers` [src/providers/monsterapi/api.ts:3](). |
| **Request Transform** | `ProviderConfig` | Interface for mapping OpenAI parameters to provider fields [src/providers/monsterapi/chatComplete.ts:13](). |
| **Response Transform** | `responseTransforms` | Normalizes provider responses back to OpenAI format [src/providers/monsterapi/index.ts:11-13](). |

**Sources:** `src/providers/index.ts`, `src/providers/monsterapi/api.ts`, `src/providers/monsterapi/chatComplete.ts`, `src/globals.ts`.

## Provider Families

The gateway categorizes integrations into families based on their API signatures and underlying infrastructure.

### OpenAI & Azure OpenAI
The reference implementation. Most other providers are mapped *to* this schema. Azure OpenAI adds complexities such as deployment-based routing and specialized authentication modes like Entra ID [src/middlewares/requestValidator/schema/config.ts:123-126]().
*   For details, see [OpenAI & Azure OpenAI](#3.1).

### Anthropic & Anthropic-Base
Handles the Anthropic Messages API [src/data/providers.json:20-25](). This family includes shared utilities used by other platforms that host Anthropic models (like Vertex AI or Azure AI Inference). It manages specific features like `cache_control` and "Extended Thinking".
*   For details, see [Anthropic & Anthropic-Base](#3.2).

### Google (Gemini & Vertex AI)
Integrates both Google AI Studio (Gemini API) and the enterprise Vertex AI platform [src/data/providers.json:90-109](). It handles OAuth2/JWT authentication and complex multimodal payloads [src/middlewares/requestValidator/schema/config.ts:94-96]().
*   For details, see [Google (Gemini & Vertex AI)](#3.3).

### Amazon Bedrock
A unique integration that uses AWS Signature V4 signing and supports both the `Converse` API and legacy `InvokeModel` paths [src/data/providers.json:34-39](). It requires specific AWS credentials in the config [src/middlewares/requestValidator/schema/config.ts:49-52]().
*   For details, see [Amazon Bedrock](#3.4).

### Azure AI Inference
Covers Azure's unified inference endpoints for models like Llama and Mistral, distinct from the standard Azure OpenAI service [src/providers/index.ts:38-40]().
*   For details, see [Azure AI Inference & Other Azure Services](#3.5).

### OpenAI-Compatible Providers
A large group of providers that natively support the OpenAI schema (e.g., Groq, Mistral, Together AI, Perplexity) [src/data/providers.json:83-88](). These often reuse the `open-ai-base` utilities to minimize code duplication [src/providers/ovhcloud/index.ts:12-15]().
*   For details, see [OpenAI-Compatible Providers](#3.6).

### Specialized & Niche Providers
Providers with unique API shapes, such as image generation specialists (Stability AI), 3D generation (Tripo3D), or local model runners (Ollama) [src/providers/index.ts:93-144](). Includes newer additions like Bytez [src/providers/index.ts:136](), MatterAI [src/providers/index.ts:141](), and IO Intelligence [src/providers/index.ts:148]().
*   For details, see [Specialized & Niche Providers](#3.7).

## Adding a New Provider

To add a new provider to the Portkey AI Gateway:

1.  **Define Constants**: Add the provider name to the `VALID_PROVIDERS` list in `src/globals.ts` [src/globals.ts:117-192]().
2.  **Create Directory**: Create a new folder in `src/providers/{provider-name}/`.
3.  **Implement `api.ts`**: Define the `getBaseURL` and `getEndpoint` logic [src/providers/monsterapi/api.ts:3-16]().
4.  **Implement Transforms**: Define how `chatComplete` or `embed` parameters should be transformed [src/providers/monsterapi/chatComplete.ts:13-58]().
5.  **Export in `index.ts`**: Bundle the configurations into a `ProviderConfigs` object [src/providers/monsterapi/index.ts:8-14]().
6.  **Register**: Import and add the new config to the central `Providers` registry in `src/providers/index.ts` [src/providers/index.ts:78-151]().

**Provider Request Flow**

```mermaid
graph TD
    subgraph "Request Phase"
        "UnifiedRequest"["Unified Request (OpenAI Schema)"] --> "transformToProviderRequest"["transformToProviderRequest"]
        "transformToProviderRequest" --> "ProviderConfig"["ProviderConfig (chatComplete.ts)"]
        "ProviderConfig" --> "ProviderAPIConfig"["ProviderAPIConfig (api.ts)"]
    end

    subgraph "Execution Phase"
        "ProviderAPIConfig" --> "fetch"["fetch(Provider Endpoint)"]
    end

    subgraph "Response Phase"
        "fetch" --> "ResponseTransformers"["Response Transformers"]
        "ResponseTransformers" --> "UnifiedResponse"["Unified Response (OpenAI Schema)"]
    end
```

**Provider Component Associations**

```mermaid
graph LR
    subgraph "src/providers/[provider]/"
        "api.ts"["api.ts (ProviderAPIConfig)"]
        "index.ts"["index.ts (ProviderConfigs)"]
        "chatComplete.ts"["chatComplete.ts (ProviderConfig)"]
    end

    "index.ts" --> "api.ts"
    "index.ts" --> "chatComplete.ts"
    "chatComplete.ts" -.-> "Params"["Params (Unified Template)"]
    "api.ts" --> "getBaseURL"["getBaseURL()"]
    "api.ts" --> "getEndpoint"["getEndpoint()"]
```

**Sources:**
- [src/providers/monsterapi/api.ts:1-18]() (API Config Pattern)
- [src/providers/monsterapi/index.ts:1-16]() (Module Export Pattern)
- [src/providers/monsterapi/chatComplete.ts:13-92]() (Request/Response Transform Pattern)
- [src/providers/index.ts:1-153]() (Central Provider Registry)
- [src/globals.ts:117-192]() (Provider Identifiers)
- [src/data/providers.json:1-110]() (Provider Metadata)

---

# Page: OpenAI & Azure OpenAI

# OpenAI & Azure OpenAI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/providers/azure-openai/api.ts](src/providers/azure-openai/api.ts)
- [src/providers/azure-openai/chatComplete.ts](src/providers/azure-openai/chatComplete.ts)
- [src/providers/azure-openai/complete.ts](src/providers/azure-openai/complete.ts)
- [src/providers/azure-openai/createBatch.ts](src/providers/azure-openai/createBatch.ts)
- [src/providers/azure-openai/embed.ts](src/providers/azure-openai/embed.ts)
- [src/providers/azure-openai/getBatchOutput.ts](src/providers/azure-openai/getBatchOutput.ts)
- [src/providers/azure-openai/index.ts](src/providers/azure-openai/index.ts)
- [src/providers/azure-openai/utils.ts](src/providers/azure-openai/utils.ts)
- [src/providers/bedrock/countTokens.ts](src/providers/bedrock/countTokens.ts)
- [src/providers/openai/api.ts](src/providers/openai/api.ts)
- [src/providers/openai/cancelBatch.ts](src/providers/openai/cancelBatch.ts)
- [src/providers/openai/chatComplete.ts](src/providers/openai/chatComplete.ts)
- [src/providers/openai/complete.ts](src/providers/openai/complete.ts)
- [src/providers/openai/createBatch.ts](src/providers/openai/createBatch.ts)
- [src/providers/openai/createSpeech.ts](src/providers/openai/createSpeech.ts)
- [src/providers/openai/deleteFile.ts](src/providers/openai/deleteFile.ts)
- [src/providers/openai/embed.ts](src/providers/openai/embed.ts)
- [src/providers/openai/getBatchOutput.ts](src/providers/openai/getBatchOutput.ts)
- [src/providers/openai/imageGenerate.ts](src/providers/openai/imageGenerate.ts)
- [src/providers/openai/index.ts](src/providers/openai/index.ts)
- [src/providers/openai/listBatches.ts](src/providers/openai/listBatches.ts)
- [src/providers/openai/listFiles.ts](src/providers/openai/listFiles.ts)
- [src/providers/openai/retrieveBatch.ts](src/providers/openai/retrieveBatch.ts)
- [src/providers/openai/retrieveFileContent.ts](src/providers/openai/retrieveFileContent.ts)
- [src/providers/openai/uploadFile.ts](src/providers/openai/uploadFile.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/services/transformToProviderRequest.ts](src/services/transformToProviderRequest.ts)

</details>



The OpenAI provider implementation serves as the architectural template for the Portkey AI Gateway. It defines the standard for request transformation, response normalization, and streaming handling that most other providers (especially OpenAI-compatible ones) inherit or replicate. The Azure OpenAI implementation extends this base to support Azure-specific requirements such as deployment-based routing and diverse authentication mechanisms (API Keys, Entra ID, Managed Identity, and Workload Identity).

## Provider Architecture

The integration is split into two primary modules: `openai` and `azure-openai`. While they share many transformation logic patterns, their API configurations differ significantly due to Azure's resource-based URL structure.

### OpenAI & Azure OpenAI Entity Mapping
The following diagram illustrates how high-level provider concepts map to specific code entities within the gateway.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Unified Gateway Layer"
        A["chatCompletionsHandler (index.ts)"] --> B["Target Resolution"]
    end

    subgraph "OpenAI Provider Module"
        B --> C["OpenAIConfig (openai/index.ts)"]
        C --> D["OpenAIAPIConfig (openai/api.ts)"]
        C --> E["OpenAIChatCompleteConfig (openai/chatComplete.ts)"]
        E --> F["ParameterConfig (types.ts)"]
    end

    subgraph "Azure OpenAI Provider Module"
        B --> G["AzureOpenAIConfig (azure-openai/index.ts)"]
        G --> H["AzureOpenAIAPIConfig (azure-openai/api.ts)"]
        G --> I["AzureOpenAIChatCompleteConfig (azure-openai/chatComplete.ts)"]
        H --> J["Azure Auth Utils (azure-openai/utils.ts)"]
    end

    F --> K["Request Transformation"]
    J --> L["Header Generation"]
```
**Sources:** [src/providers/openai/index.ts:50-101](), [src/providers/azure-openai/index.ts:44-104](), [src/providers/azure-openai/api.ts:12-102](), [src/providers/openai/chatComplete.ts:12-133]()

---

## Azure OpenAI API Configuration

The `AzureOpenAIAPIConfig` manages the construction of Azure-specific request metadata. Unlike standard OpenAI, Azure requires a `resourceName` and a `deploymentId` to construct the base URL and endpoint path.

### Deployment-Based Routing
The gateway dynamically constructs the endpoint based on the `fn` (function) type and provider options. If the `apiVersion` is "v1", the gateway switches to a standard `/v1` prefix; otherwise, it uses the `/deployments/${deploymentId}` pattern.

| Function (`fn`) | Azure Endpoint Pattern |
| :--- | :--- |
| `chatComplete` | `/deployments/${deploymentId}/chat/completions` |
| `complete` | `/deployments/${deploymentId}/completions` |
| `embed` | `/deployments/${deploymentId}/embeddings` |
| `imageGenerate`| `/deployments/${deploymentId}/images/generations` |
| `realtime` | `/realtime?deployment=${deploymentId}` |

The `getEndpoint` function handles mapping for proxy requests by inspecting the `urlToFetch` and setting the appropriate `mappedFn` [src/providers/azure-openai/api.ts:107-123](). It also appends the `api-version` query parameter if provided in `providerOptions` [src/providers/azure-openai/api.ts:127-129]().

**Sources:** [src/providers/azure-openai/api.ts:12-16](), [src/providers/azure-openai/api.ts:103-201]()

### Authentication Modes
Azure OpenAI supports multiple authentication strategies implemented in `headers` within `AzureOpenAIAPIConfig`:

1.  **API Key**: Uses the `api-key` header [src/providers/azure-openai/api.ts:87-89]().
2.  **Entra ID (Service Principal)**: Fetches tokens via `getAccessTokenFromEntraId` [src/providers/azure-openai/utils.ts:6-41]().
3.  **Managed Identity**: Uses the Azure Instance Metadata Service (IMDS) via `getAzureManagedIdentityToken` [src/providers/azure-openai/utils.ts:43-69]().
4.  **Workload Identity**: Specifically for Kubernetes/Node.js environments, reading from `AZURE_FEDERATED_TOKEN_FILE` [src/providers/azure-openai/api.ts:59-86](). It uses `getAzureWorkloadIdentityToken` to exchange the federated token for an access token [src/providers/azure-openai/utils.ts:71-107]().

**Sources:** [src/providers/azure-openai/api.ts:17-102](), [src/providers/azure-openai/utils.ts:1-107]()

---

## Request & Response Transformation

### Parameter Configuration
Both providers use `ProviderConfig` to map gateway parameters to provider-specific keys. In Azure, the `model` parameter is often transformed via `getAzureModelValue` to return the `deploymentId` if the API version is "v1" [src/providers/azure-openai/utils.ts:126-136](). The transformation logic is executed by `transformUsingProviderConfig`, which handles defaults, min/max constraints, and custom `transform` functions [src/services/transformToProviderRequest.ts:75-127]().

**Sources:** [src/providers/openai/chatComplete.ts:12-133](), [src/providers/azure-openai/chatComplete.ts:12-128](), [src/services/transformToProviderRequest.ts:75-127](), [src/providers/azure-openai/utils.ts:126-136]()

### JSON-to-Stream Transformation
The gateway provides utilities to convert a standard JSON response into a Server-Sent Events (SSE) stream. This is used when a provider returns a full JSON body but the user requested a stream, or for normalizing complex outputs.

**Logic Flow for `OpenAIChatCompleteJSONToStreamResponseTransform`:**
1.  Extracts `usage`, `choices`, and `id` from the JSON response [src/providers/openai/chatComplete.ts:162-170]().
2.  Creates a `streamChunkTemplate` containing metadata and provider info [src/providers/openai/chatComplete.ts:181-199]().
3.  Iterates through `choices`. If `content_blocks` (used for thinking/reasoning) exist, it chunks the text into 500-character segments to simulate a stream [src/providers/openai/chatComplete.ts:201-235]().
4.  Appends a final `[DONE]` message to signal the end of the stream [src/providers/openai/chatComplete.ts:285]().

**Sources:** [src/providers/openai/chatComplete.ts:157-287](), [src/providers/openai/complete.ts:105-167]()

---

## Shared OpenAI Base Utilities

To reduce duplication, the gateway utilizes an `open-ai-base` module. This module contains factory functions that allow other providers to "inherit" the OpenAI schema while excluding unsupported parameters.

**Code Interaction Diagram**
```mermaid
sequenceDiagram
    participant H as Handler (e.g., chatCompletionsHandler)
    participant B as "open-ai-base (index.ts)"
    participant O as "openai/chatComplete.ts"
    
    H->>B: chatCompleteParams(excludeList, defaults, extra)
    B->>O: Import OpenAIChatCompleteConfig
    O-->>B: Base Config Object
    B->>B: Refine config based on excludeList and defaults
    B-->>H: Returns Refined ProviderConfig
```
**Sources:** [src/providers/azure-openai/index.ts:35-41](), [src/providers/openai/index.ts:42-47]()

### Key Functions in `open-ai-base`
- `createModelResponseParams`: Configures parameters for the Model Response API, including Azure-specific model transformations [src/providers/azure-openai/index.ts:59-68]().
- `OpenAICreateModelResponseTransformer`: Normalizes model response creation across OpenAI and Azure OpenAI [src/providers/azure-openai/index.ts:95]().
- `OpenAIResponseTransform`: A generic transformer used for file and batch operations across both providers [src/providers/azure-openai/index.ts:84-94]().

**Sources:** [src/providers/azure-openai/index.ts:75-100](), [src/providers/openai/index.ts:75-100]()

---

# Page: Anthropic & Anthropic-Base

# Anthropic & Anthropic-Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/handlers/messagesCountTokensHandler.ts](src/handlers/messagesCountTokensHandler.ts)
- [src/providers/anthropic-base/constants.ts](src/providers/anthropic-base/constants.ts)
- [src/providers/anthropic-base/messages.ts](src/providers/anthropic-base/messages.ts)
- [src/providers/anthropic-base/types.ts](src/providers/anthropic-base/types.ts)
- [src/providers/anthropic-base/utils/streamGenerator.ts](src/providers/anthropic-base/utils/streamGenerator.ts)
- [src/providers/anthropic/api.ts](src/providers/anthropic/api.ts)
- [src/providers/anthropic/chatComplete.ts](src/providers/anthropic/chatComplete.ts)
- [src/providers/anthropic/complete.ts](src/providers/anthropic/complete.ts)
- [src/providers/anthropic/index.ts](src/providers/anthropic/index.ts)
- [src/providers/anthropic/messages.ts](src/providers/anthropic/messages.ts)
- [src/providers/anthropic/types.ts](src/providers/anthropic/types.ts)
- [src/providers/anthropic/utils.ts](src/providers/anthropic/utils.ts)
- [src/providers/azure-ai-inference/messages.ts](src/providers/azure-ai-inference/messages.ts)
- [src/providers/google-vertex-ai/listBatches.ts](src/providers/google-vertex-ai/listBatches.ts)
- [src/providers/google-vertex-ai/messages.ts](src/providers/google-vertex-ai/messages.ts)
- [src/providers/google-vertex-ai/messagesCountTokens.ts](src/providers/google-vertex-ai/messagesCountTokens.ts)
- [src/types/MessagesStreamResponse.ts](src/types/MessagesStreamResponse.ts)

</details>



This page details the integration of Anthropic's Messages and Completions APIs within the Portkey AI Gateway. It also covers the `anthropic-base` utility layer, which provides a shared foundation for Anthropic-compatible models hosted on other platforms like Google Vertex AI and Azure AI Inference.

## Overview

The Anthropic implementation supports the modern Messages API, legacy Text Completions, and advanced features such as Prompt Caching (`cache_control`), Extended Thinking (Reasoning), and Tool Use. The gateway normalizes these features to ensure a consistent interface while preserving provider-specific capabilities via custom headers and body parameters.

### Key Components
- **`AnthropicAPIConfig`**: Manages base URLs, endpoint routing, and specialized header injection (e.g., `anthropic-version`) [src/providers/anthropic/api.ts:3-41]().
- **`messagesBaseConfig`**: A shared `ProviderConfig` used to map standard gateway parameters to Anthropic's expected schema [src/providers/anthropic-base/messages.ts:3-67]().
- **`anthropic-base`**: A collection of utilities for stream generation and configuration sharing across Anthropic, Vertex AI, and Azure AI Inference [src/providers/anthropic-base/messages.ts:69-95]().
- **`AnthropicConfig`**: The central registry entry point that exports all configurations and transforms for the Anthropic provider [src/providers/anthropic/index.ts:19-32]().

---

## Request Transformation

Anthropic requests are transformed from the unified gateway format into the Anthropic schema using `ProviderConfig` definitions.

### API Configuration and Headers
The gateway injects mandatory headers required by Anthropic, such as `X-API-Key`, `anthropic-version`, and `anthropic-beta`.

| Header | Source Logic | Default |
| :--- | :--- | :--- |
| `X-API-Key` | `providerOptions.apiKey` or `providerOptions.anthropicApiKey` | `""` |
| `anthropic-version` | `providerOptions.anthropicVersion` or `gatewayRequestBody.anthropic_version` | `2023-06-01` |
| `anthropic-beta` | `providerOptions.anthropicBeta` | `messages-2023-12-15` |

Title: Anthropic Request Flow
```mermaid
graph TD
    subgraph "Gateway Request Space"
        A["Request (Hono Context)"] --> B["transformToProviderRequest"]
    end

    subgraph "Anthropic Logic Space"
        B --> C["AnthropicAPIConfig.headers"]
        B --> D["AnthropicMessagesConfig"]
        C --> E["Inject 'anthropic-version'"]
        D --> F["Map 'max_tokens' to 'max_tokens'"]
        B --> H["transformAssistantMessage"]
        B --> I["transformToolMessage"]
    end

    subgraph "Network Space"
        E --> G["POST /v1/messages"]
        F --> G
        H --> G
        I --> G
    end
```
**Sources:** [src/providers/anthropic/api.ts:3-41](), [src/providers/anthropic-base/messages.ts:3-67](), [src/providers/anthropic/api.ts:6-26](), [src/providers/anthropic/chatComplete.ts:141-196]()

### Parameter Mapping
The `messagesBaseConfig` handles the translation of common LLM parameters for the Messages API [src/providers/anthropic-base/messages.ts:3-67](). Legacy completions use `AnthropicCompleteConfig` [src/providers/anthropic/complete.ts:17-63]().

| Gateway Param | Anthropic Param | Notes |
| :--- | :--- | :--- |
| `max_tokens` | `max_tokens` | Required in Messages [src/providers/anthropic-base/messages.ts:12-15]() |
| `stop_sequences` | `stop_sequences` | Optional [src/providers/anthropic-base/messages.ts:32-35]() |
| `system` | `system` | Top-level parameter in Messages API [src/providers/anthropic-base/messages.ts:40-42]() |
| `thinking` | `thinking` | Enables extended thinking/reasoning [src/providers/anthropic-base/messages.ts:47-50]() |
| `prompt` | `prompt` | Wrapped in `\n\nHuman:` and `\n\nAssistant:` for legacy [src/providers/anthropic/complete.ts:23-27]() |

**Sources:** [src/providers/anthropic-base/messages.ts:3-67](), [src/providers/anthropic/complete.ts:17-63]()

---

## Prompt Caching & Tool Use

Anthropic's implementation supports granular control over caching and structured tool execution via `messagesBaseConfig` and `chatComplete.ts` transforms.

### Prompt Caching (`cache_control`)
Portkey supports Anthropic's ephemeral caching by allowing `cache_control` blocks within content arrays and tool calls.
- **Implementation**: The gateway passes through `cache_control` metadata if present in the messages or system prompt blocks. For images and documents, it automatically applies `ephemeral` cache control if requested [src/providers/anthropic/chatComplete.ts:230-233]().
- **Usage Tracking**: Response usage includes specialized tokens like `cache_creation_input_tokens` and `cache_read_input_tokens` as defined in the `AnthropicStreamState` [src/providers/anthropic/types.ts:9-10]().

### Tool Use Logic
Tools are mapped via the `tools` and `tool_choice` parameters in `messagesBaseConfig`.
- **`tool_choice`**: Controlled via the `tool_choice` parameter [src/providers/anthropic-base/messages.ts:51-54]().
- **`tools`**: Defined via the `tools` array [src/providers/anthropic-base/messages.ts:55-58]().
- **Assistant Message Transform**: When an assistant message contains `tool_calls`, the gateway transforms them into Anthropic's `tool_use` blocks, including parsing arguments from JSON strings [src/providers/anthropic/chatComplete.ts:163-177]().
- **Tool Result Transform**: Messages with role `tool` are converted to a `user` role message containing a `tool_result` content item [src/providers/anthropic/chatComplete.ts:184-196]().

**Sources:** [src/providers/anthropic-base/messages.ts:51-58](), [src/providers/anthropic/chatComplete.ts:163-196](), [src/providers/anthropic/types.ts:9-10]()

---

## Anthropic-Base Utilities

The `anthropic-base` directory contains logic shared between Anthropic and cloud providers (Vertex/Azure) that offer Anthropic models.

### Shared Configuration Factory
The `getMessagesConfig` function allows other providers to extend the base Anthropic configuration while excluding or overriding specific parameters [src/providers/anthropic-base/messages.ts:69-95]().

```typescript
// Example from Vertex AI integration
export const VertexAnthropicMessagesConfig = getMessagesConfig({
  extra: {
    anthropic_version: {
      param: 'anthropic_version',
      required: true,
      default: 'vertex-2023-10-16',
      transform: (params: Params, providerOptions?: Options) => {
        return (
          providerOptions?.anthropicVersion ||
          params['anthropic_version'] ||
          'vertex-2023-10-16'
        );
      },
    },
  },
  exclude: ['model'],
});
```
**Sources:** [src/providers/anthropic-base/messages.ts:69-95](), [src/providers/google-vertex-ai/messages.ts:10-26]()

### JSON-to-Stream Generation
For providers that return a full JSON response (like some Vertex AI configurations), the `anthropicMessagesJsonToStreamGenerator` utility converts a `MessagesResponse` into a sequence of Anthropic-compatible SSE events [src/providers/anthropic-base/utils/streamGenerator.ts:145-177]().

It yields events in the following order:
1. `message_start` [src/providers/anthropic-base/utils/streamGenerator.ts:148]()
2. Content blocks:
    - `text`: yields `content_block_start`, `content_block_delta` (text), and optional `citations_delta` [src/providers/anthropic-base/utils/streamGenerator.ts:152-160]()
    - `tool_use`: yields `content_block_start` and `content_block_delta` (json) [src/providers/anthropic-base/utils/streamGenerator.ts:161-164]()
    - `thinking`: yields `content_block_start`, `thinking_delta`, and `signature_delta` [src/providers/anthropic-base/utils/streamGenerator.ts:165-170]()
3. `message_delta` [src/providers/anthropic-base/utils/streamGenerator.ts:174]()
4. `message_stop` [src/providers/anthropic-base/utils/streamGenerator.ts:176]()

**Sources:** [src/providers/anthropic-base/utils/streamGenerator.ts:145-177]()

---

## Response Handling & Streaming

Anthropic uses Server-Sent Events (SSE) for streaming. The gateway normalizes these events into a format compatible with the OpenAI streaming standard.

### Streaming Event Transformation
The gateway processes specific Anthropic SSE events using functions like `AnthropicCompleteStreamChunkTransform` for legacy completions [src/providers/anthropic/complete.ts:119-162]() and specialized handlers for the Messages API.

Title: Response Transformation Logic
```mermaid
graph LR
    subgraph "Provider Response"
        R["Anthropic SSE Stream"]
    end

    subgraph "anthropic-base/utils"
        R --> S["anthropicMessagesJsonToStreamGenerator"]
        S --> T["getMessageStartEvent"]
        S --> U["getMessageDeltaEvent"]
        S --> X["thinkingContentBlockDeltaEvent"]
    end

    subgraph "Gateway Normalization"
        T --> V["Normalize to 'chat.completion.chunk'"]
        U --> W["Map 'stop_reason'"]
        X --> Y["Include reasoning_content"]
    end
```
**Sources:** [src/providers/anthropic/complete.ts:119-162](), [src/providers/anthropic-base/utils/streamGenerator.ts:145-177](), [src/providers/anthropic/types.ts:26-32]()

### Finish Reason Mapping
Anthropic stop reasons (e.g., `end_turn`, `tool_use`, `max_tokens`) are mapped to standard gateway finish reasons using the `transformFinishReason` utility [src/providers/anthropic/complete.ts:107-110]().

**Sources:** [src/providers/anthropic/complete.ts:107-110](), [src/providers/anthropic/types.ts:26-32]()

---

## Vertex & Azure AI Inference Specifics

Anthropic models hosted on Google Vertex AI or Azure AI Inference leverage the `anthropic-base` logic but require specific overrides.

- **Vertex AI**: Overrides the `anthropic_version` to `vertex-2023-10-16` and typically excludes the `model` parameter from the body as it is part of the URL [src/providers/google-vertex-ai/messages.ts:10-26]().
- **Azure AI Inference**: Uses `AzureAIInferenceMessagesConfig` which is a direct application of the base Anthropic messages configuration [src/providers/azure-ai-inference/messages.ts:9]().
- **Error Handling**: Both providers use `AnthropicErrorResponseTransform` to normalize error messages into the gateway format [src/providers/google-vertex-ai/messages.ts:33-37](), [src/providers/azure-ai-inference/messages.ts:16-20]().

### Token Counting
Anthropic's specialized token counting endpoint is supported via the `messagesCountTokens` function [src/providers/anthropic/api.ts:35-36](). This is handled by the `messagesCountTokensHandler` which routes the request to the appropriate provider and manages the recursive target selection logic [src/handlers/messagesCountTokensHandler.ts:16-57]().

**Sources:** [src/providers/google-vertex-ai/messages.ts:10-26](), [src/providers/azure-ai-inference/messages.ts:9-26](), [src/handlers/messagesCountTokensHandler.ts:16-57](), [src/providers/anthropic/api.ts:35-36]()

---

# Page: Google (Gemini & Vertex AI)

# Google (Gemini & Vertex AI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/providers/ai21/api.ts](src/providers/ai21/api.ts)
- [src/providers/anthropic/complete.ts](src/providers/anthropic/complete.ts)
- [src/providers/anthropic/messages.ts](src/providers/anthropic/messages.ts)
- [src/providers/anthropic/utils.ts](src/providers/anthropic/utils.ts)
- [src/providers/azure-ai-inference/messages.ts](src/providers/azure-ai-inference/messages.ts)
- [src/providers/google-vertex-ai/api.ts](src/providers/google-vertex-ai/api.ts)
- [src/providers/google-vertex-ai/chatComplete.ts](src/providers/google-vertex-ai/chatComplete.ts)
- [src/providers/google-vertex-ai/embed.ts](src/providers/google-vertex-ai/embed.ts)
- [src/providers/google-vertex-ai/imageGenerate.ts](src/providers/google-vertex-ai/imageGenerate.ts)
- [src/providers/google-vertex-ai/index.ts](src/providers/google-vertex-ai/index.ts)
- [src/providers/google-vertex-ai/messages.ts](src/providers/google-vertex-ai/messages.ts)
- [src/providers/google-vertex-ai/transformGenerationConfig.ts](src/providers/google-vertex-ai/transformGenerationConfig.ts)
- [src/providers/google-vertex-ai/types.ts](src/providers/google-vertex-ai/types.ts)
- [src/providers/google-vertex-ai/utils.ts](src/providers/google-vertex-ai/utils.ts)
- [src/providers/google/api.ts](src/providers/google/api.ts)
- [src/providers/google/chatComplete.ts](src/providers/google/chatComplete.ts)
- [src/providers/google/embed.ts](src/providers/google/embed.ts)
- [src/providers/google/index.ts](src/providers/google/index.ts)
- [src/providers/mistral-ai/api.ts](src/providers/mistral-ai/api.ts)
- [src/providers/mistral-ai/chatComplete.ts](src/providers/mistral-ai/chatComplete.ts)
- [src/providers/mistral-ai/index.ts](src/providers/mistral-ai/index.ts)
- [src/providers/palm/api.ts](src/providers/palm/api.ts)
- [src/providers/segmind/api.ts](src/providers/segmind/api.ts)
- [src/providers/segmind/index.ts](src/providers/segmind/index.ts)
- [src/providers/siliconflow/api.ts](src/providers/siliconflow/api.ts)
- [src/types/embedRequestBody.ts](src/types/embedRequestBody.ts)

</details>



Portkey provides a unified interface for interacting with Google's AI offerings through two primary entry points: **Google AI Studio** (the `google` provider) and **Google Vertex AI** (the `google-vertex-ai` provider). While they share the underlying Gemini model architecture, they differ significantly in authentication, endpoint structure, and enterprise features.

## 1. Authentication and Authorization

### Google AI Studio (Gemini API)
The `google` provider uses standard API key authentication. The key is passed via the `x-portkey-api-key` header and mapped to the `key` query parameter in the outgoing request [src/providers/google/api.ts:25-27]().

### Vertex AI (Enterprise)
Vertex AI requires OAuth2/JWT authentication using Google Cloud Service Account credentials.
- **JWT Generation**: The gateway implements a custom JWT signer using `crypto.subtle` to support environments like Cloudflare Workers where standard Node.js `crypto` or `jsonwebtoken` libraries might not be available [src/providers/google-vertex-ai/utils.ts:32-59]().
- **Token Caching**: Access tokens are cached using the gateway's internal cache service (e.g., Redis or Cloudflare KV) for 50 minutes (3000 seconds) to minimize the overhead of the OAuth2 handshake [src/providers/google-vertex-ai/utils.ts:147-152]().
- **Service Account Flow**: The `getAccessToken` function imports a PEM private key, signs a JWT with the `https://www.googleapis.com/auth/cloud-platform` scope, and exchanges it for a bearer token at `https://oauth2.googleapis.com/token` [src/providers/google-vertex-ai/utils.ts:91-156]().

Sources: [src/providers/google-vertex-ai/utils.ts:32-156](), [src/providers/google-vertex-ai/api.ts:67-84]()

## 2. Regional Endpoint Construction

Vertex AI endpoints are dynamically constructed based on the `vertexRegion` and `vertexProjectId` provided in the request options.

- **Base URL**: Defaults to `https://${vertexRegion}-aiplatform.googleapis.com`. If the region is set to `global`, it uses the non-regionalized `aiplatform.googleapis.com`. File-related endpoints route to `https://storage.googleapis.com` [src/providers/google-vertex-ai/api.ts:54-66]().
- **Pathing**: The gateway constructs the full resource path including the publisher and model: `/v1/projects/${projectId}/locations/${region}/publishers/${provider}/models/${model}:generateContent` [src/providers/google-vertex-ai/api.ts:165-182]().

Sources: [src/providers/google-vertex-ai/api.ts:11-28](), [src/providers/google-vertex-ai/api.ts:54-66](), [src/providers/google-vertex-ai/api.ts:163-182]()

## 3. Gemini Request Transformation

The gateway transforms OpenAI-compatible requests into the Gemini `contents` / `parts` schema.

### Message and Role Mapping
OpenAI roles are mapped to Gemini-specific roles:
- `user` → `user`
- `assistant` → `model`
- `tool` → `function`
- `developer` → `system` [src/providers/google/chatComplete.ts:178-191]()

### Multimodal Content
The gateway supports complex content types in the `messages` array:
- **inlineData**: For base64 encoded images/audio. The gateway automatically detects the mime-type or uses the provided one [src/providers/google-vertex-ai/chatComplete.ts:127-139]().
- **fileData**: For files hosted on Google Cloud Storage (`gs://`) or public URLs. These are mapped to `fileUri` [src/providers/google-vertex-ai/chatComplete.ts:140-150]().
- **System Instructions**: For Gemini 1.5+ models, the first message with a `system` or `developer` role is extracted and sent in the top-level `systemInstruction` field rather than the `contents` array [src/providers/google-vertex-ai/chatComplete.ts:187-208]().

### Configuration Parameters
The `transformGenerationConfig` function handles the mapping of standard LLM parameters:
- `max_tokens` / `max_completion_tokens` → `maxOutputTokens` [src/providers/google-vertex-ai/transformGenerationConfig.ts:22-30]()
- `stop` → `stopSequences` [src/providers/google-vertex-ai/transformGenerationConfig.ts:31-33]()
- `response_format: { type: 'json_object' }` → `application/json` [src/providers/google-vertex-ai/transformGenerationConfig.ts:34-36]()
- `response_format: { type: 'json_schema' }` → Uses `transformGeminiToolParameters` to convert JSON Schema to Gemini format [src/providers/google-vertex-ai/transformGenerationConfig.ts:46-53]().

Sources: [src/providers/google-vertex-ai/chatComplete.ts:69-185](), [src/providers/google-vertex-ai/transformGenerationConfig.ts:11-84](), [src/providers/google/chatComplete.ts:178-191]()

## 4. Model-as-a-Service (MaaS) on Vertex

Vertex AI supports running non-Google models (Anthropic Claude, Meta Llama, Mistral) via the same infrastructure. Portkey handles this by parsing the model string (e.g., `anthropic.claude-3-sonnet`) and switching the internal configuration.

### MaaS Routing Logic
The `getModelAndProvider` utility splits the model string to determine the actual publisher [src/providers/google-vertex-ai/utils.ts:158-173]().

| Publisher | Endpoint Type | Config Used |
| :--- | :--- | :--- |
| `google` | `:generateContent` | `VertexGoogleChatCompleteConfig` |
| `anthropic` | `:rawPredict` / `:streamRawPredict` | `VertexAnthropicMessagesConfig` |
| `meta` | `/endpoints/openapi/chat/completions` | `VertexLlamaChatCompleteConfig` |
| `mistralai` | `:rawPredict` | `MistralAIChatCompleteConfig` |

### MaaS Implementation Detail
- **Anthropic on Vertex**: Uses the `anthropic-base` utilities but routes to Vertex's `:rawPredict` endpoint and injects the `anthropic_version` (defaulting to `vertex-2023-10-16`) [src/providers/google-vertex-ai/messages.ts:10-26]().
- **Llama on Vertex**: Vertex provides an OpenAI-compatible endpoint for Llama models (`/endpoints/openapi/chat/completions`), which the gateway routes to while maintaining Vertex authentication [src/providers/google-vertex-ai/api.ts:204-206]().

Sources: [src/providers/google-vertex-ai/utils.ts:158-173](), [src/providers/google-vertex-ai/index.ts:107-161](), [src/providers/google-vertex-ai/api.ts:184-206]()

## 5. Thinking Config and Reasoning
For Gemini 2.0 models supporting "Thinking Mode", the gateway maps the `thinking` parameter:
- `thinking.budget_tokens` is mapped to `thinking_config.thinking_budget` [src/providers/google-vertex-ai/transformGenerationConfig.ts:55-62]().
- `reasoning_effort` is mapped to `thinkingConfig.thinkingLevel` [src/providers/google-vertex-ai/transformGenerationConfig.ts:68-72]().
- The gateway also supports `include_thoughts` based on the thinking type [src/providers/google-vertex-ai/transformGenerationConfig.ts:58-59]().

Sources: [src/providers/google-vertex-ai/transformGenerationConfig.ts:55-72]()

## 6. Architecture Diagrams

### Request Transformation Flow
This diagram shows how a unified request is routed and transformed specifically for Vertex AI.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Message: 'Analyze this image'"]
        ImageURL["URL: gs://bucket/image.png"]
    end

    subgraph "Code Entity Space: Google-Vertex-AI"
        Handler["Hono Route Handler"]
        APIConfig["GoogleApiConfig (api.ts)"]
        Transform["VertexGoogleChatCompleteConfig (chatComplete.ts)"]
        JWTUtil["getAccessToken (utils.ts)"]
        GenConfig["transformGenerationConfig (transformGenerationConfig.ts)"]
        
        Handler --> Transform
        Transform --> |"transformOpenAIRoleToGoogleRole"| GooglePayload["Gemini JSON Payload"]
        Transform --> |"fileData / inlineData"| GooglePayload
        Transform --> GenConfig
        
        APIConfig --> |"getProjectRoute"| URL["Vertex Endpoint URL"]
        JWTUtil --> |"importPrivateKey"| AuthHeader["Authorization: Bearer Token"]
    end

    UserRequest --> Handler
    ImageURL --> Transform
    GooglePayload --> FinalRequest["Final HTTPS Request"]
    URL --> FinalRequest
    AuthHeader --> FinalRequest
```
Sources: [src/providers/google-vertex-ai/api.ts:53-66](), [src/providers/google-vertex-ai/chatComplete.ts:62-185](), [src/providers/google-vertex-ai/utils.ts:91-156](), [src/providers/google-vertex-ai/transformGenerationConfig.ts:11-84]()

### Vertex MaaS Provider Resolution
This diagram illustrates how the gateway handles different publishers within the Vertex AI ecosystem.

```mermaid
graph TD
    subgraph "Input Model String"
        M1["'google/gemini-1.5-pro'"]
        M2["'anthropic.claude-3-sonnet'"]
        M3["'meta.llama-3-70b'"]
    end

    subgraph "Code Entity: getModelAndProvider"
        Splitter["utils.ts: getModelAndProvider"]
    end

    subgraph "Provider Routing (index.ts)"
        GConfig["VertexGoogleChatCompleteConfig"]
        AConfig["VertexAnthropicMessagesConfig"]
        LConfig["VertexLlamaChatCompleteConfig"]
    end

    subgraph "Endpoint Construction (api.ts)"
        GenContent[":generateContent"]
        RawPredict[":rawPredict"]
        OpenAICompatible["/openapi/chat/completions"]
    end

    M1 --> Splitter
    M2 --> Splitter
    M3 --> Splitter

    Splitter --> |"provider: google"| GConfig
    Splitter --> |"provider: anthropic"| AConfig
    Splitter --> |"provider: meta"| LConfig

    GConfig --> GenContent
    AConfig --> RawPredict
    LConfig --> OpenAICompatible
```
Sources: [src/providers/google-vertex-ai/utils.ts:158-173](), [src/providers/google-vertex-ai/index.ts:107-161](), [src/providers/google-vertex-ai/api.ts:163-206]()

## 7. Embedding Support
The `GoogleEmbedConfig` handles transformation for both text and multimodal embeddings.
- **Input Transformation**: Uses `transformEmbeddingInputs` to handle arrays of strings or multimodal objects containing text, images (GCS or base64), or video (including segment configuration) [src/providers/google-vertex-ai/transformGenerationConfig.ts:103-142]().
- **Parameters**: Maps `dimensions` to `outputDimensionality` for text models or `dimension` for multimodal models [src/providers/google-vertex-ai/transformGenerationConfig.ts:86-101]().
- **Response**: Normalizes the `predictions` array into a standard OpenAI-compatible `list` of embeddings, including support for `image_embedding`, `textEmbedding`, and `video_embeddings` fields [src/providers/google-vertex-ai/embed.ts:90-133]().

Sources: [src/providers/google-vertex-ai/embed.ts:35-51](), [src/providers/google-vertex-ai/transformGenerationConfig.ts:86-142](), [src/providers/google-vertex-ai/embed.ts:90-133]()

---

# Page: Amazon Bedrock

# Amazon Bedrock

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/bedrock/bedrock.test.ts](plugins/bedrock/bedrock.test.ts)
- [plugins/bedrock/index.ts](plugins/bedrock/index.ts)
- [plugins/bedrock/manifest.json](plugins/bedrock/manifest.json)
- [plugins/bedrock/type.ts](plugins/bedrock/type.ts)
- [plugins/bedrock/util.ts](plugins/bedrock/util.ts)
- [src/handlers/streamHandlerUtils.ts](src/handlers/streamHandlerUtils.ts)
- [src/providers/bedrock/api.ts](src/providers/bedrock/api.ts)
- [src/providers/bedrock/chatComplete.ts](src/providers/bedrock/chatComplete.ts)
- [src/providers/bedrock/complete.ts](src/providers/bedrock/complete.ts)
- [src/providers/bedrock/constants.ts](src/providers/bedrock/constants.ts)
- [src/providers/bedrock/createBatch.ts](src/providers/bedrock/createBatch.ts)
- [src/providers/bedrock/createFinetune.ts](src/providers/bedrock/createFinetune.ts)
- [src/providers/bedrock/getBatchOutput.ts](src/providers/bedrock/getBatchOutput.ts)
- [src/providers/bedrock/index.ts](src/providers/bedrock/index.ts)
- [src/providers/bedrock/listBatches.ts](src/providers/bedrock/listBatches.ts)
- [src/providers/bedrock/listFinetunes.ts](src/providers/bedrock/listFinetunes.ts)
- [src/providers/bedrock/messages.ts](src/providers/bedrock/messages.ts)
- [src/providers/bedrock/retrieveBatch.ts](src/providers/bedrock/retrieveBatch.ts)
- [src/providers/bedrock/retrieveFileContent.ts](src/providers/bedrock/retrieveFileContent.ts)
- [src/providers/bedrock/types.ts](src/providers/bedrock/types.ts)
- [src/providers/bedrock/uploadFile.ts](src/providers/bedrock/uploadFile.ts)
- [src/providers/bedrock/uploadFileUtils.ts](src/providers/bedrock/uploadFileUtils.ts)
- [src/providers/bedrock/utils.ts](src/providers/bedrock/utils.ts)
- [src/providers/bedrock/utils/messagesUtils.ts](src/providers/bedrock/utils/messagesUtils.ts)
- [src/providers/google-vertex-ai/createBatch.ts](src/providers/google-vertex-ai/createBatch.ts)
- [src/providers/google-vertex-ai/getBatchOutput.ts](src/providers/google-vertex-ai/getBatchOutput.ts)
- [src/providers/google-vertex-ai/uploadFile.ts](src/providers/google-vertex-ai/uploadFile.ts)
- [src/types/MessagesRequest.ts](src/types/MessagesRequest.ts)
- [src/types/messagesResponse.ts](src/types/messagesResponse.ts)

</details>



Amazon Bedrock integration in Portkey AI Gateway provides a unified interface for accessing AWS's managed foundation models. The implementation handles the complexities of AWS Signature V4 signing, multi-modal content transformation, and bridges the gap between the modern Bedrock Converse API and legacy model-specific invocation formats.

## Architecture and Routing

The Bedrock provider uses a dynamic configuration strategy. Unlike providers with a static API shape, Bedrock's request structure often depends on the specific model family (Anthropic, Cohere, Meta, etc.) being invoked.

### Model-Based Config Resolution
The `BedrockConfig` object implements a `getConfig` function that inspects the `model` parameter to determine the appropriate internal configuration and response transformers [src/providers/bedrock/index.ts:98-109](). This allows the gateway to switch between the generic Converse API and model-specific legacy endpoints (like Titan or Mistral) seamlessly.

### Converse API vs. Legacy InvokeModel
Portkey prefers the Bedrock Converse API for modern models (e.g., Claude 3.7, Llama 3.3) while maintaining `InvokeModel` support for legacy or specialized models.
- **Converse API**: Used for `chatComplete` and `messages` endpoints across most providers, specifically mapped via `BedrockConverseChatCompleteConfig` and its variants [src/providers/bedrock/chatComplete.ts:66-92](), [src/providers/bedrock/index.ts:113-116]().
- **Legacy Invoke**: Used for specialized tasks like Stability AI image generation [src/providers/bedrock/index.ts:184-190]() or older Cohere versions [src/providers/bedrock/index.ts:135-141]().

### Request Lifecycle Diagram

The following diagram illustrates how a request flows through the Bedrock provider, from initial endpoint resolution to AWS Signature V4 signing.

Title: Bedrock Request Flow
```mermaid
graph TD
    subgraph "Portkey Core"
        A["transformToProviderRequest"] --> B["BedrockConfig.getConfig"]
    end

    subgraph "Bedrock Provider Entity Space"
        B -- "Inspect Model Prefix" --> C{"Model Family?"}
        C -- "anthropic.*" --> D["BedrockConverseAnthropicChatCompleteConfig"]
        C -- "amazon.titan-embed-*" --> E["BedrockTitanEmbedConfig"]
        C -- "stability.*" --> F["BedrockStabilityAIImageGenerateV2Config"]
        
        D & E & F --> G["BedrockAPIConfig.getBaseURL"]
        G --> H["BedrockAPIConfig.headers"]
    end

    subgraph "AWS Authentication"
        H --> I["providerAssumedRoleCredentials (STS)"]
        I --> J["generateAWSHeaders (SigV4)"]
        J --> K["SignatureV4.sign"]
    end

    K --> L["Bedrock Runtime Endpoint"]
```
Sources: [src/providers/bedrock/index.ts:98-180](), [src/providers/bedrock/api.ts:148-207](), [src/providers/bedrock/utils.ts:21-75]().

## Authentication and Security

Bedrock requires AWS Signature Version 4 (SigV4) signing for all requests. The gateway handles this using the `@smithy/signature-v4` library.

### Signature V4 Signing
The `generateAWSHeaders` function constructs the signature by hashing the canonical request (method, path, query, headers, and body) [src/providers/bedrock/utils.ts:21-75](). It supports:
- **IAM User Credentials**: `awsAccessKeyId` and `awsSecretAccessKey` [src/providers/bedrock/utils.ts:35-37]().
- **Session Tokens**: Temporary credentials via `awsSessionToken` [src/providers/bedrock/utils.ts:38]().
- **Custom Domains**: Support for VPC endpoints via `AWS_ENDPOINT_DOMAIN` [src/providers/bedrock/utils.ts:18-19]().

### IAM Role Assumption (STS)
For environments where the gateway should not hold long-lived credentials, Portkey supports `assumedRole` auth. The `providerAssumedRoleCredentials` function (called within the header generator) uses AWS STS to fetch temporary credentials [src/providers/bedrock/api.ts:179-181](). The underlying logic in `getAssumedRoleCredentials` handles multi-step role assumption, supports external IDs, and caches credentials to minimize STS calls [plugins/bedrock/util.ts:144-237]().

## Multi-modal Content Transformation

Bedrock's Converse API uses a specific `content` block structure that Portkey maps from standard OpenAI-compatible requests.

### Supported Media Types
The gateway transforms content based on MIME types:
- **Images**: Maps `image_url` to Bedrock `image` blocks [src/providers/bedrock/chatComplete.ts:181-194]().
- **Video**: Supports video bytes and formats (e.g., mp4, mov) [src/providers/bedrock/chatComplete.ts:195-203]().
- **Documents**: Maps PDF and other text documents to `document` blocks [src/providers/bedrock/chatComplete.ts:204-214]().

### S3 Integration
For large files, Bedrock allows passing S3 URIs instead of raw bytes. Portkey supports this in the `file` content type, mapping `file_url` to `s3Location` [src/providers/bedrock/chatComplete.ts:223-228](). This is also reflected in the `messages` API transformation where `image` or `document` blocks can use `s3Location` [src/providers/bedrock/messages.ts:85-102]().

## Cross-Region Inference Profiles

Portkey supports Bedrock's Cross-Region Inference (CRI), which allows routing requests to multiple regions for higher throughput.
- The gateway detects CRI IDs (e.g., `us.anthropic.claude-3-sonnet...`) in the model parameter [src/providers/bedrock/index.ts:99-105]().
- The `getFoundationModelFromInferenceProfile` utility resolves the underlying model ID to apply the correct transformation logic [src/providers/bedrock/api.ts:117-127]().
- Region-specific endpoints are constructed dynamically based on the `awsRegion` provider option [src/providers/bedrock/api.ts:146]().

## Batch Operations and File Management

Bedrock's batch and file APIs are routed through different AWS services (Bedrock Control Plane vs. S3).

| Operation | Service | Code Entity |
| :--- | :--- | :--- |
| `createBatch` | `bedrock` | `BedrockCreateBatchConfig` [src/providers/bedrock/createBatch.ts]() |
| `getBatchOutput` | `s3` | `BedrockGetBatchOutputRequestHandler` [src/providers/bedrock/getBatchOutput.ts:46]() |
| `uploadFile` | `s3` | `BedrockUploadFileRequestHandler` [src/providers/bedrock/uploadFile.ts]() |
| `createFinetune` | `bedrock` | `BedrockCreateFinetuneConfig` [src/providers/bedrock/createFinetune.ts]() |

### Batch Output Processing
Retrieving batch results is a multi-step process:
1. Fetch the batch job details to find the S3 output URI [src/providers/bedrock/getBatchOutput.ts:100-102]().
2. Construct the S3 object URL for the `.out` file [src/providers/bedrock/getBatchOutput.ts:112-115]().
3. Stream the file through `getOctetStreamToOctetStreamTransformer` to normalize individual JSONL rows back to OpenAI format using `getRowTransform` [src/providers/bedrock/getBatchOutput.ts:25-44](), [src/providers/bedrock/getBatchOutput.ts:133-137]().

Title: Bedrock Batch Output Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'Get Batch Output' Request"]
        Res["'JSONL' Stream"]
    end

    subgraph "Code Entity Space"
        Req --> H["BedrockGetBatchOutputRequestHandler"]
        H --> API["BedrockAPIConfig.getBaseURL"]
        API -- "fn: retrieveBatch" --> AWS["AWS Bedrock API"]
        H --> S3["AWS S3 API"]
        S3 --> T["getOctetStreamToOctetStreamTransformer"]
        T --> RT["getRowTransform"]
        RT --> Res
    end
```
Sources: [src/providers/bedrock/getBatchOutput.ts:46-142](), [src/providers/bedrock/api.ts:114-147]().

## Additional Features

### Thinking & Reasoning
Support for Anthropic "thinking" blocks is implemented by mapping Portkey's `thinking` and `redacted_thinking` content types to Bedrock's `reasoningContent` [src/providers/bedrock/chatComplete.ts:126-146](). This includes handling `reasoningText` (with signatures) and `redactedContent` [src/providers/bedrock/messages.ts:149-172]().

### Guardrails
AWS Bedrock native guardrails can be triggered by passing `guardrailConfig` in the request [src/providers/bedrock/chatComplete.ts:52-61](). If a guardrail intervenes, the gateway normalizes the `stopReason` to `guardrail_intervened` [src/providers/bedrock/types.ts:258-265](). Additionally, a dedicated plugin handler `pluginHandler` facilitates applying Bedrock guardrails to any request or response content [plugins/bedrock/index.ts:80-213]().

### Fine-Tuning
The gateway supports the Bedrock fine-tuning lifecycle, including model customization job creation and listing. These use the `bedrock` control plane service rather than `bedrock-runtime` [src/providers/bedrock/api.ts:26-38](). The `BedrockCreateFinetuneConfig` handles the transformation of training and validation data S3 URIs [src/providers/bedrock/createFinetune.ts]().

Sources: [src/providers/bedrock/chatComplete.ts](), [src/providers/bedrock/api.ts](), [src/providers/bedrock/utils.ts](), [src/providers/bedrock/index.ts](), [src/providers/bedrock/getBatchOutput.ts](), [src/providers/bedrock/messages.ts](), [src/providers/bedrock/types.ts](), [plugins/bedrock/index.ts](), [plugins/bedrock/util.ts]().

---

# Page: Azure AI Inference & Other Azure Services

# Azure AI Inference & Other Azure Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/providers/azure-ai-inference/api.ts](src/providers/azure-ai-inference/api.ts)
- [src/providers/azure-ai-inference/chatComplete.ts](src/providers/azure-ai-inference/chatComplete.ts)
- [src/providers/azure-ai-inference/complete.ts](src/providers/azure-ai-inference/complete.ts)
- [src/providers/azure-ai-inference/embed.ts](src/providers/azure-ai-inference/embed.ts)
- [src/providers/azure-ai-inference/getBatchOutput.ts](src/providers/azure-ai-inference/getBatchOutput.ts)
- [src/providers/azure-ai-inference/index.ts](src/providers/azure-ai-inference/index.ts)
- [src/providers/azure-ai-inference/utils.ts](src/providers/azure-ai-inference/utils.ts)

</details>



The Azure AI Inference provider integration enables the Portkey AI Gateway to interact with various Azure-hosted models outside the standard Azure OpenAI service. This includes GitHub Models and serverless endpoints hosted on Azure AI Foundry (formerly Azure Machine Learning). While it shares some authentication logic with Azure OpenAI, it utilizes a distinct API structure and supports a broader range of models, including Llama, Mistral, and Anthropic models hosted on Azure.

### API Configuration & Base URL Resolution

The `AzureAIInferenceAPI` object handles the dynamic construction of base URLs and endpoints based on the specific Azure service being used. It distinguishes between standard inference calls and management operations like batch processing.

*   **GitHub Models**: If the provider is set to `GITHUB`, the base URL is hardcoded to `https://models.inference.ai.azure.com` [src/providers/azure-ai-inference/api.ts:35-37]().
*   **Azure AI Foundry**: Uses the `azureFoundryUrl` provided in the options [src/providers/azure-ai-inference/api.ts:38-40]().
*   **Non-Inference Endpoints**: For operations like `createBatch`, `retrieveBatch`, or `uploadFile` (defined in `NON_INFERENCE_ENDPOINTS`), the gateway strips the deployment path from the foundry URL and appends `/openai` to target the management plane [src/providers/azure-ai-inference/api.ts:11-22](), [src/providers/azure-ai-inference/api.ts:30-33]().

#### Data Flow: URL and Endpoint Resolution

The following diagram illustrates how `AzureAIInferenceAPI` resolves the final destination for a request.

**Azure AI Inference Routing Logic**
```mermaid
graph TD
    subgraph "Gateway Request"
        A["Request (fn)"] --> B{"is GitHub?"}
    end

    subgraph "AzureAIInferenceAPI Logic"
        B -- "Yes" --> C["Base: models.inference.ai.azure.com"]
        B -- "No" --> D{"is Batch/File?"}
        D -- "Yes" --> E["Base: Foundry Origin + /openai"]
        D -- "No" --> F["Base: azureFoundryUrl"]
        
        C --> G["getEndpoint(fn)"]
        E --> G
        F --> G
        
        G --> H{"is Anthropic?"}
        H -- "Yes" --> I["Path: /v1/messages"]
        H -- "No" --> J["Path: /chat/completions"]
    end

    subgraph "Final Target"
        I --> K["Transformed Provider URL"]
        J --> K
    end
```
Sources: [src/providers/azure-ai-inference/api.ts:26-43](), [src/providers/azure-ai-inference/api.ts:171-207]()

---

### Authentication Mechanisms

Azure AI Inference supports multiple authentication modes, mirroring the flexibility of the Azure OpenAI provider. This includes API Keys, Microsoft Entra ID, Managed Identities, and Workload Identities.

| Auth Mode | Implementation | Key Details |
| :--- | :--- | :--- |
| **API Key** | `apiKey` | Passed as `Authorization: Bearer <key>` (or `x-api-key` for Anthropic) [src/providers/azure-ai-inference/api.ts:161-168](). |
| **Entra ID** | `getAccessTokenFromEntraId` | Uses Client ID, Secret, and Tenant ID to fetch a JWT [src/providers/azure-ai-inference/api.ts:91-114](). |
| **Managed Identity** | `getAzureManagedIdentityToken` | Uses the system-assigned or user-assigned identity of the hosting environment [src/providers/azure-ai-inference/api.ts:115-129](). |
| **Workload Identity** | `getAzureWorkloadIdentityToken` | (Node.js only) Uses federated tokens from `AZURE_FEDERATED_TOKEN_FILE` [src/providers/azure-ai-inference/api.ts:131-159](). |

**Note on Anthropic Models**: When hosting Anthropic models on Azure AI Foundry, the gateway automatically sets the `anthropic-version` header to `2023-06-01` if not specified [src/providers/azure-ai-inference/api.ts:55-60]() and uses the `x-api-key` header for authentication regardless of the `azureAuthMode` [src/providers/azure-ai-inference/api.ts:107-111](), [src/providers/azure-ai-inference/api.ts:123-127]().

Sources: [src/providers/azure-ai-inference/api.ts:44-170](), [src/providers/azure-openai/utils.ts:5-8]()

---

### Request & Response Transformations

The provider utilizes specific configurations for Chat, Completion, and Embedding tasks. It also features a unique handling for "developer" roles in chat messages, mapping them to "system" roles to ensure compatibility with various inference backends.

#### Chat Completions
The `AzureAIInferenceChatCompleteConfig` maps standard OpenAI parameters to Azure AI Inference.
*   **Role Mapping**: The `messages` transform converts `developer` roles to `system` [src/providers/azure-ai-inference/chatComplete.ts:18-23]().
*   **Response**: The `AzureAIInferenceChatCompleteResponseTransform` wraps the provider response and injects the provider name (`azure-ai-inference` or `github`) [src/providers/azure-ai-inference/chatComplete.ts:130-144]().

#### Model-Specific Handling (Anthropic)
If the `azureFoundryUrl` contains "anthropic", the gateway switches from the standard Azure Inference config to `AnthropicChatCompleteConfig` and uses Anthropic-specific response transformers like `getAnthropicStreamChunkTransform` [src/providers/azure-ai-inference/index.ts:42-48](), [src/providers/azure-ai-inference/index.ts:72-75]().

**Entity Association: Transformation Pipeline**
```mermaid
graph LR
    subgraph "Portkey Gateway Core"
        A["Gateway Request"] --> B["ProviderConfigs.getConfig()"]
    end

    subgraph "Azure AI Inference Module"
        B --> C{"isAnthropicModel?"}
        C -- "Yes" --> D["AnthropicChatCompleteConfig"]
        C -- "No" --> E["AzureAIInferenceChatCompleteConfig"]
        
        D --> F["transformToProviderRequest"]
        E --> F
        
        F --> G["AzureAIInferenceAPI.headers()"]
        G --> H["Provider Endpoint"]
    end
```
Sources: [src/providers/azure-ai-inference/index.ts:38-97](), [src/providers/azure-ai-inference/chatComplete.ts:10-126]()

---

### Batch Processing & Output Retrieval

A significant difference from standard providers is how the gateway handles batch outputs. Azure AI Inference (and Azure OpenAI) often requires a two-step process to get results: retrieving the batch status and then fetching the file content.

#### `getBatchOutput` Implementation
The `AzureAIInferenceGetBatchOutputRequestHandler` automates this flow:
1.  **Retrieve Batch**: Calls the `retrieveBatch` endpoint using `AzureAIInferenceAPI.getEndpoint` to find the `output_file_id` or `error_file_id` [src/providers/azure-ai-inference/getBatchOutput.ts:20-66]().
2.  **Fetch Content**: Uses the resolved file ID to call the `retrieveFileContent` endpoint [src/providers/azure-ai-inference/getBatchOutput.ts:68-111]().
3.  **Stream Response**: Returns the file content directly as a `Response` (containing the fetch stream) to the client [src/providers/azure-ai-inference/getBatchOutput.ts:111]().

Sources: [src/providers/azure-ai-inference/getBatchOutput.ts:8-124](), [src/providers/azure-ai-inference/api.ts:11-22]()

---

### Provider Capability Mapping

The `AzureAIInferenceAPIConfig` maps various OpenAI-compatible endpoints to their Azure AI Inference equivalents or reuses Azure OpenAI/OpenAI logic where applicable.

| Capability | Configuration / Transformer | Source |
| :--- | :--- | :--- |
| **Chat** | `AzureAIInferenceChatCompleteConfig` | [src/providers/azure-ai-inference/chatComplete.ts:10]() |
| **Embeddings** | `AzureAIInferenceEmbedConfig` | [src/providers/azure-ai-inference/embed.ts:5]() |
| **Image Gen** | `AzureOpenAIImageGenerateConfig` (Reused) | [src/providers/azure-ai-inference/index.ts:54]() |
| **Speech** | `AzureOpenAICreateSpeechConfig` (Reused) | [src/providers/azure-ai-inference/index.ts:56]() |
| **File Upload** | `OpenAIFileUploadRequestTransform` (Reused) | [src/providers/azure-ai-inference/index.ts:68]() |
| **Batch** | `AzureAIInferenceGetBatchOutputRequestHandler` | [src/providers/azure-ai-inference/getBatchOutput.ts:8]() |
| **Messages** | `AzureAIInferenceMessagesConfig` | [src/providers/azure-ai-inference/messages.ts:34]() |

Sources: [src/providers/azure-ai-inference/index.ts:38-97]()

---

# Page: OpenAI-Compatible Providers

# OpenAI-Compatible Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [src/providers/ai21/api.ts](src/providers/ai21/api.ts)
- [src/providers/anyscale/api.ts](src/providers/anyscale/api.ts)
- [src/providers/anyscale/chatComplete.ts](src/providers/anyscale/chatComplete.ts)
- [src/providers/anyscale/complete.ts](src/providers/anyscale/complete.ts)
- [src/providers/anyscale/embed.ts](src/providers/anyscale/embed.ts)
- [src/providers/anyscale/index.ts](src/providers/anyscale/index.ts)
- [src/providers/bedrock/embed.ts](src/providers/bedrock/embed.ts)
- [src/providers/cerebras/api.ts](src/providers/cerebras/api.ts)
- [src/providers/cerebras/index.ts](src/providers/cerebras/index.ts)
- [src/providers/cohere/api.ts](src/providers/cohere/api.ts)
- [src/providers/cohere/chatComplete.ts](src/providers/cohere/chatComplete.ts)
- [src/providers/cohere/complete.ts](src/providers/cohere/complete.ts)
- [src/providers/cohere/embed.ts](src/providers/cohere/embed.ts)
- [src/providers/cohere/types.ts](src/providers/cohere/types.ts)
- [src/providers/deepinfra/api.ts](src/providers/deepinfra/api.ts)
- [src/providers/deepinfra/chatComplete.ts](src/providers/deepinfra/chatComplete.ts)
- [src/providers/deepinfra/index.ts](src/providers/deepinfra/index.ts)
- [src/providers/fireworks-ai/api.ts](src/providers/fireworks-ai/api.ts)
- [src/providers/fireworks-ai/chatComplete.ts](src/providers/fireworks-ai/chatComplete.ts)
- [src/providers/fireworks-ai/complete.ts](src/providers/fireworks-ai/complete.ts)
- [src/providers/fireworks-ai/embed.ts](src/providers/fireworks-ai/embed.ts)
- [src/providers/fireworks-ai/imageGenerate.ts](src/providers/fireworks-ai/imageGenerate.ts)
- [src/providers/fireworks-ai/index.ts](src/providers/fireworks-ai/index.ts)
- [src/providers/google/api.ts](src/providers/google/api.ts)
- [src/providers/google/embed.ts](src/providers/google/embed.ts)
- [src/providers/google/index.ts](src/providers/google/index.ts)
- [src/providers/groq/api.ts](src/providers/groq/api.ts)
- [src/providers/groq/chatComplete.ts](src/providers/groq/chatComplete.ts)
- [src/providers/groq/index.ts](src/providers/groq/index.ts)
- [src/providers/lingyi/chatComplete.ts](src/providers/lingyi/chatComplete.ts)
- [src/providers/lingyi/index.ts](src/providers/lingyi/index.ts)
- [src/providers/mistral-ai/api.ts](src/providers/mistral-ai/api.ts)
- [src/providers/mistral-ai/chatComplete.ts](src/providers/mistral-ai/chatComplete.ts)
- [src/providers/mistral-ai/index.ts](src/providers/mistral-ai/index.ts)
- [src/providers/moonshot/chatComplete.ts](src/providers/moonshot/chatComplete.ts)
- [src/providers/moonshot/index.ts](src/providers/moonshot/index.ts)
- [src/providers/novita-ai/api.ts](src/providers/novita-ai/api.ts)
- [src/providers/novita-ai/chatComplete.ts](src/providers/novita-ai/chatComplete.ts)
- [src/providers/novita-ai/complete.ts](src/providers/novita-ai/complete.ts)
- [src/providers/novita-ai/index.ts](src/providers/novita-ai/index.ts)
- [src/providers/nscale/api.ts](src/providers/nscale/api.ts)
- [src/providers/nscale/imageGenerate.ts](src/providers/nscale/imageGenerate.ts)
- [src/providers/nscale/index.ts](src/providers/nscale/index.ts)
- [src/providers/ollama/api.ts](src/providers/ollama/api.ts)
- [src/providers/ollama/chatComplete.ts](src/providers/ollama/chatComplete.ts)
- [src/providers/ollama/embed.ts](src/providers/ollama/embed.ts)
- [src/providers/ollama/index.ts](src/providers/ollama/index.ts)
- [src/providers/openrouter/chatComplete.ts](src/providers/openrouter/chatComplete.ts)
- [src/providers/openrouter/index.ts](src/providers/openrouter/index.ts)
- [src/providers/openrouter/utils.ts](src/providers/openrouter/utils.ts)
- [src/providers/palm/api.ts](src/providers/palm/api.ts)
- [src/providers/perplexity-ai/api.ts](src/providers/perplexity-ai/api.ts)
- [src/providers/perplexity-ai/chatComplete.ts](src/providers/perplexity-ai/chatComplete.ts)
- [src/providers/perplexity-ai/index.ts](src/providers/perplexity-ai/index.ts)
- [src/providers/sambanova/api.ts](src/providers/sambanova/api.ts)
- [src/providers/sambanova/chatComplete.ts](src/providers/sambanova/chatComplete.ts)
- [src/providers/sambanova/index.ts](src/providers/sambanova/index.ts)
- [src/providers/segmind/api.ts](src/providers/segmind/api.ts)
- [src/providers/segmind/index.ts](src/providers/segmind/index.ts)
- [src/providers/siliconflow/api.ts](src/providers/siliconflow/api.ts)
- [src/providers/together-ai/api.ts](src/providers/together-ai/api.ts)
- [src/providers/together-ai/chatComplete.ts](src/providers/together-ai/chatComplete.ts)
- [src/providers/together-ai/complete.ts](src/providers/together-ai/complete.ts)
- [src/providers/together-ai/embed.ts](src/providers/together-ai/embed.ts)
- [src/providers/together-ai/index.ts](src/providers/together-ai/index.ts)
- [src/providers/z-ai/api.ts](src/providers/z-ai/api.ts)
- [src/providers/z-ai/index.ts](src/providers/z-ai/index.ts)
- [src/providers/zhipu/api.ts](src/providers/zhipu/api.ts)
- [src/providers/zhipu/chatComplete.ts](src/providers/zhipu/chatComplete.ts)
- [src/providers/zhipu/embed.ts](src/providers/zhipu/embed.ts)
- [src/providers/zhipu/index.ts](src/providers/zhipu/index.ts)
- [src/tests/resources/testVariables.ts](src/tests/resources/testVariables.ts)
- [src/utils.ts](src/utils.ts)

</details>



OpenAI-compatible providers are a category of LLM services that implement the OpenAI API specification (e.g., `/v1/chat/completions`) with minimal variations. Portkey leverages this structural similarity by using shared utility functions and standardized transformation patterns, reducing the boilerplate required to support providers like Groq, Mistral AI, Together AI, Fireworks AI, Perplexity AI, DeepInfra, Anyscale, OpenRouter, Cohere, Ollama, SambaNova, and newer additions like inference-net, nextbit, nscale, and z-ai.

## Shared Infrastructure and Parameter Mapping

To avoid code duplication, Portkey utilizes shared utility patterns and factory functions. While some providers use the `open-ai-base` utilities to generate standard `ProviderConfig` objects, others define explicit `ProviderConfig` objects that mirror the OpenAI schema but include provider-specific defaults or constraints.

### Key Shared Patterns
*   **Role Normalization**: Most compatible providers (Mistral, Together, Perplexity, OpenRouter, DeepInfra, Ollama) transform the OpenAI `developer` role to `system` to maintain compatibility with models that do not yet support the developer role explicitly [src/providers/mistral-ai/chatComplete.ts:28-29](), [src/providers/together-ai/chatComplete.ts:29-30](), [src/providers/openrouter/chatComplete.ts:26-27](), [src/providers/ollama/chatComplete.ts:24-25](), [src/providers/deepinfra/chatComplete.ts:28-29]().
*   **Parameter Aliasing**: Providers often use different names for the same concept. For example, Together AI and Perplexity map `frequency_penalty` to `repetition_penalty` [src/providers/together-ai/chatComplete.ts:58-59](), [src/providers/perplexity-ai/chatComplete.ts:70-71]().
*   **Finish Reason Normalization**: The utility `transformFinishReason` is used across multiple providers (Mistral, Together, Cohere) to map internal stop signals to standard OpenAI values like `stop` or `length` [src/providers/mistral-ai/chatComplete.ts:192-195](), [src/providers/together-ai/chatComplete.ts:196-199](), [src/providers/cohere/chatComplete.ts:189-192]().

### Data Flow for OpenAI-Compatible Requests

The following diagram illustrates how a request for an OpenAI-compatible provider flows through the system, associating system components with specific code entities.

**Provider Configuration and Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Chat Request"]
    end

    subgraph "Code Entity Space"
        GatewayHandler["Gateway Handler"]
        ProviderConfig["ProviderConfig (e.g. MistralAIChatCompleteConfig)"]
        TransformReq["transformToProviderRequest"]
        ProviderAPI["Provider API Endpoint"]
    end

    UserRequest --> GatewayHandler
    GatewayHandler --> ProviderConfig
    ProviderConfig -- "defines param mappings" --> TransformReq
    TransformReq -- "maps Portkey Params to" --> ProviderReq["Provider-Specific JSON"]
    ProviderReq --> ProviderAPI
```
Sources: [src/providers/mistral-ai/chatComplete.ts:14-103](), [src/providers/together-ai/chatComplete.ts:17-76](), [src/providers/openrouter/chatComplete.ts:15-102]().

---

## Provider-Specific Implementation Details

### 1. OpenRouter
OpenRouter acts as an aggregator but introduces its own `transforms`, `models`, and `reasoning` parameters [src/providers/openrouter/chatComplete.ts:50-82]().
*   **Thinking Support**: It supports returning reasoning/thinking blocks. Portkey normalizes these into `content_blocks` in the response if `strictOpenAiCompliance` is disabled [src/providers/openrouter/chatComplete.ts:197-212]().
*   **Stream Handling**: Includes logic to handle specific `OPENROUTER PROCESSING` chunks to prevent stream timeouts by generating a dummy chunk with a role [src/providers/openrouter/chatComplete.ts:254-268]().

### 2. Cohere
Cohere's implementation handles significant structural differences in its V2 API:
*   **Tool Choice**: Translates OpenAI tool choice strings (`required`, `auto`, `none`) into Cohere's internal enum values like `REQUIRED` or `NONE` [src/providers/cohere/chatComplete.ts:102-114]().
*   **Embeddings**: Supports complex input types, transforming OpenAI-style `input` into Cohere's `texts` or `images` parameters depending on the content type [src/providers/cohere/embed.ts:18-52]().
*   **Usage Tracking**: Cohere provides usage in both `tokens` and `billed_units`, which Portkey normalizes to standard `prompt_tokens` and `completion_tokens` [src/providers/cohere/chatComplete.ts:171-178]().

### 3. Ollama
Ollama provides local LLM compatibility. Its config includes specific `thinking` (mapped to `think`) and `system_fingerprint` support [src/providers/ollama/chatComplete.ts:77-85](), [src/providers/ollama/chatComplete.ts:88-90]().

### 4. DeepInfra & SambaNova
These providers are highly compatible but require specific stream split patterns. DeepInfra and SambaNova use `\n` as a split pattern instead of the standard `\n\n` [src/utils.ts:44-50](). DeepInfra also includes a custom check to ignore `ping` chunks in the stream [src/providers/deepinfra/chatComplete.ts:187-193]().

---

## Technical Mapping Summary

| Provider | Model Default | Unique Parameter | Error Field |
| :--- | :--- | :--- | :--- |
| **Fireworks AI** | `accounts/fireworks/models/llama-v3p1-405b-instruct` [src/providers/fireworks-ai/chatComplete.ts:17]() | `prompt_truncate_len` [src/providers/fireworks-ai/chatComplete.ts:43]() | `fault` or `detail` [src/providers/fireworks-ai/chatComplete.ts:151-161]() |
| **Anyscale** | `Meta-Llama/Llama-Guard-7b` [src/providers/anyscale/complete.ts:14]() | `best_of` [src/providers/anyscale/complete.ts:66]() | `error` (handled via `AnyscaleErrorResponseTransform`) [src/providers/anyscale/complete.ts:99-102]() |
| **Perplexity** | `mistral-7b-instruct` [src/providers/perplexity-ai/chatComplete.ts:19]() | `search_domain_filter` [src/providers/perplexity-ai/chatComplete.ts:51]() | `error` [src/providers/perplexity-ai/chatComplete.ts:119]() |
| **DeepInfra** | `deepinfra/airoboros-70b` [src/providers/deepinfra/chatComplete.ts:20]() | N/A | `detail` (array) [src/providers/deepinfra/chatComplete.ts:96]() |

### Response Normalization Flow

This diagram bridges the provider-specific response types to the unified Gateway response format.

**Response Normalization Architecture**
```mermaid
graph LR
    subgraph "Provider Responses"
        FR["FireworksAIStreamChunk"]
        DI["DeepInfraStreamChunk"]
        OL["OllamaStreamChunk"]
    end

    subgraph "Transformation Logic"
        FT["FireworksAIChatCompleteStreamChunkTransform"]
        DT["DeepInfraChatCompleteStreamChunkTransform"]
        OT["OllamaChatCompleteStreamChunkTransform"]
    end

    subgraph "Unified Output"
        UCR["ChatCompletionResponse / Chunk"]
    end

    FR --> FT
    DI --> DT
    OL --> OT

    FT --> UCR
    DT --> UCR
    OT --> UCR
```
Sources: [src/providers/fireworks-ai/chatComplete.ts:215-243](), [src/providers/deepinfra/chatComplete.ts:183-225](), [src/providers/ollama/chatComplete.ts:139-159]().

## Error Normalization
OpenAI-compatible providers often vary in how they return errors. Portkey implements custom logic to extract messages from different JSON structures:
*   **DeepInfra**: Parses a `detail` array, joins location fields into a string, and extracts the message and type [src/providers/deepinfra/chatComplete.ts:132-144]().
*   **Fireworks AI**: Handles both `fault.faultstring` (Apigee style) and standard `detail` fields [src/providers/fireworks-ai/chatComplete.ts:151-172]().
*   **Together AI**: Implements `TogetherAIErrorResponseTransform` which checks for both string-based `error`, object-based `error` fields, and `message` fields [src/providers/together-ai/chatComplete.ts:112-147]().

Sources:
* [src/providers/openrouter/chatComplete.ts:15-102]()
* [src/providers/cohere/chatComplete.ts:23-137]()
* [src/providers/together-ai/chatComplete.ts:17-76]()
* [src/providers/mistral-ai/chatComplete.ts:14-103]()
* [src/providers/fireworks-ai/chatComplete.ts:13-102]()
* [src/providers/deepinfra/chatComplete.ts:16-81]()
* [src/providers/perplexity-ai/chatComplete.ts:15-89]()
* [src/providers/ollama/chatComplete.ts:13-86]()
* [src/providers/anyscale/complete.ts:10-75]()
* [src/utils.ts:14-57]()

---

# Page: Specialized & Niche Providers

# Specialized & Niche Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/providers/ai21/chatComplete.ts](src/providers/ai21/chatComplete.ts)
- [src/providers/ai21/complete.ts](src/providers/ai21/complete.ts)
- [src/providers/ai21/embed.ts](src/providers/ai21/embed.ts)
- [src/providers/ai21/index.ts](src/providers/ai21/index.ts)
- [src/providers/bedrock/imageGenerate.ts](src/providers/bedrock/imageGenerate.ts)
- [src/providers/bytez/api.ts](src/providers/bytez/api.ts)
- [src/providers/bytez/chatComplete.ts](src/providers/bytez/chatComplete.ts)
- [src/providers/bytez/index.ts](src/providers/bytez/index.ts)
- [src/providers/bytez/types.ts](src/providers/bytez/types.ts)
- [src/providers/deepseek/chatComplete.ts](src/providers/deepseek/chatComplete.ts)
- [src/providers/deepseek/types.ts](src/providers/deepseek/types.ts)
- [src/providers/google/types.ts](src/providers/google/types.ts)
- [src/providers/huggingface/api.ts](src/providers/huggingface/api.ts)
- [src/providers/huggingface/chatComplete.ts](src/providers/huggingface/chatComplete.ts)
- [src/providers/huggingface/complete.ts](src/providers/huggingface/complete.ts)
- [src/providers/huggingface/index.ts](src/providers/huggingface/index.ts)
- [src/providers/huggingface/types.ts](src/providers/huggingface/types.ts)
- [src/providers/huggingface/utils.ts](src/providers/huggingface/utils.ts)
- [src/providers/jina/api.ts](src/providers/jina/api.ts)
- [src/providers/jina/embed.ts](src/providers/jina/embed.ts)
- [src/providers/jina/index.ts](src/providers/jina/index.ts)
- [src/providers/meshy/api.ts](src/providers/meshy/api.ts)
- [src/providers/meshy/index.ts](src/providers/meshy/index.ts)
- [src/providers/mistral-ai/types.ts](src/providers/mistral-ai/types.ts)
- [src/providers/oracle/api.ts](src/providers/oracle/api.ts)
- [src/providers/oracle/chatComplete.ts](src/providers/oracle/chatComplete.ts)
- [src/providers/oracle/index.ts](src/providers/oracle/index.ts)
- [src/providers/oracle/types/ChatDetails.ts](src/providers/oracle/types/ChatDetails.ts)
- [src/providers/oracle/types/GenericChatResponse.ts](src/providers/oracle/types/GenericChatResponse.ts)
- [src/providers/oracle/utils.ts](src/providers/oracle/utils.ts)
- [src/providers/palm/chatComplete.ts](src/providers/palm/chatComplete.ts)
- [src/providers/palm/complete.ts](src/providers/palm/complete.ts)
- [src/providers/palm/embed.ts](src/providers/palm/embed.ts)
- [src/providers/palm/index.ts](src/providers/palm/index.ts)
- [src/providers/recraft-ai/api.ts](src/providers/recraft-ai/api.ts)
- [src/providers/recraft-ai/imageGenerate.ts](src/providers/recraft-ai/imageGenerate.ts)
- [src/providers/recraft-ai/index.ts](src/providers/recraft-ai/index.ts)
- [src/providers/recraft-ai/utils.ts](src/providers/recraft-ai/utils.ts)
- [src/providers/reka-ai/chatComplete.ts](src/providers/reka-ai/chatComplete.ts)
- [src/providers/segmind/imageGenerate.ts](src/providers/segmind/imageGenerate.ts)
- [src/providers/stability-ai/constants.ts](src/providers/stability-ai/constants.ts)
- [src/providers/stability-ai/imageGenerate.ts](src/providers/stability-ai/imageGenerate.ts)
- [src/providers/stability-ai/imageGenerateV2.ts](src/providers/stability-ai/imageGenerateV2.ts)
- [src/providers/stability-ai/index.ts](src/providers/stability-ai/index.ts)
- [src/providers/stability-ai/utils.ts](src/providers/stability-ai/utils.ts)
- [src/providers/tripo3d/api.ts](src/providers/tripo3d/api.ts)
- [src/providers/tripo3d/index.ts](src/providers/tripo3d/index.ts)
- [src/providers/workers-ai/api.ts](src/providers/workers-ai/api.ts)
- [src/providers/workers-ai/chatComplete.ts](src/providers/workers-ai/chatComplete.ts)
- [src/providers/workers-ai/complete.ts](src/providers/workers-ai/complete.ts)
- [src/providers/workers-ai/embed.ts](src/providers/workers-ai/embed.ts)
- [src/providers/workers-ai/imageGenerate.ts](src/providers/workers-ai/imageGenerate.ts)
- [src/providers/workers-ai/index.ts](src/providers/workers-ai/index.ts)
- [src/providers/workers-ai/utils.ts](src/providers/workers-ai/utils.ts)
- [src/types/responseBody.ts](src/types/responseBody.ts)
- [src/utils/CryptoUtils.ts](src/utils/CryptoUtils.ts)

</details>



This section covers provider integrations within the Portkey AI Gateway that deviate from the standard OpenAI-compatible patterns. These providers often require specialized request signing, unique message structures, or support non-text modalities like 3D generation and specialized image models.

## 1. Oracle OCI Generative AI

Oracle Cloud Infrastructure (OCI) requires a complex integration due to its specific authentication mechanism and deeply nested request structures.

### Request Transformation
The gateway transforms OpenAI-formatted requests into the OCI `GENERIC` API format. This involves wrapping the chat details within a `chatRequest` object and providing OCI-specific identifiers like `compartmentId`.

*   **Serving Modes**: Supports `ON_DEMAND` and `DEDICATED` serving types, configured via `oracleServingMode` in the provider options [src/providers/oracle/chatComplete.ts:53-62]().
*   **Message Mapping**: OpenAI roles are mapped to OCI-specific roles using `openAIToOracleRoleMap` [src/providers/oracle/chatComplete.ts:29-29]().
*   **Content Handling**: Supports `TEXT`, `IMAGE`, and `AUDIO` content types within the message array [src/providers/oracle/chatComplete.ts:81-107]().

### OCI Data Flow
The following diagram illustrates how the gateway entities map to the Oracle OCI API structure.

**Oracle OCI Request Mapping**
```mermaid
graph TD
    subgraph "Gateway Entity Space"
        A["Params (OpenAI Format)"]
        B["Options (Provider Metadata)"]
    end

    subgraph "Oracle Provider Space"
        C["OracleChatCompleteConfig"]
        D["OracleChatDetailsConfig"]
        E["OracleMessageRole"]
    end

    subgraph "OCI API Structure"
        F["chatRequest"]
        G["compartmentId"]
        H["servingMode"]
        I["messages[]"]
    end

    A --> C
    B --> C
    C -->|transform| F
    B -->|oracleCompartmentId| G
    B -->|oracleServingMode| H
    A -->|messages| D
    D -->|openAIToOracleRoleMap| I
```
Sources: [src/providers/oracle/chatComplete.ts:32-64](), [src/providers/oracle/chatComplete.ts:66-137](), [src/providers/oracle/utils.ts:1-20]()

## 2. Cloudflare Workers AI

Workers AI provides a simplified inference API. The gateway manages the translation between OpenAI's chat completion format and the Cloudflare `result` / `response` structure.

*   **Role Normalization**: Workers AI does not natively support the `developer` role, so the gateway maps it to `system` [src/providers/workers-ai/chatComplete.ts:18-22]().
*   **Streaming**: Implements `WorkersAiChatCompleteStreamChunkTransform` to convert Cloudflare's stream chunks into OpenAI-compatible SSE `chat.completion.chunk` events [src/providers/workers-ai/chatComplete.ts:98-140]().

Sources: [src/providers/workers-ai/chatComplete.ts:14-38](), [src/providers/workers-ai/chatComplete.ts:55-96]()

## 3. Specialized Image & 3D Generation

The gateway integrates several niche providers focused on creative modalities.

### Stability AI
Stability AI (V1 and V2) requires specific prompt weighting and dimension handling.
*   **Prompt Weighting**: The gateway transforms a single string prompt into an array of `text_prompts` with a default weight of 1 [src/providers/stability-ai/imageGenerate.ts:9-20]().
*   **Dimension Parsing**: Converts OpenAI-style `1024x1024` strings into separate `height` and `width` integers required by the Stability API [src/providers/stability-ai/imageGenerate.ts:26-39]().

### Segmind & Recraft AI
These providers are typically integrated for high-quality image generation using specialized models. They follow the `imageGenerate` pattern but often include unique parameters like `style_preset` or `steps`.

### Tripo3D & Meshy
These integrations support 3D model generation, utilizing specialized API configurations defined in their respective `api.ts` files [src/providers/tripo3d/api.ts:1-10](), [src/providers/meshy/api.ts:1-10]().

Sources: [src/providers/stability-ai/imageGenerate.ts:8-61](), [src/providers/recraft-ai/index.ts:1-10](), [src/providers/tripo3d/index.ts:1-10]()

## 4. Google PaLM (Legacy)

While Gemini is the primary Google integration, the gateway maintains support for the legacy PaLM API, which uses a different request shape than the newer Vertex/AI Studio endpoints.

*   **Candidate Count**: Maps OpenAI's `n` to PaLM's `candidateCount` [src/providers/palm/chatComplete.ts:58-63]().
*   **Safety Settings**: PaLM responses are passed through `GoogleErrorResponseTransform` to handle errors consistently with the Google ecosystem [src/providers/palm/chatComplete.ts:83-89]().

Sources: [src/providers/palm/chatComplete.ts:17-77](), [src/providers/palm/complete.ts:13-62]()

## 5. Implementation Pattern for Niche Providers

Niche providers follow the standard `ProviderConfigs` interface but often implement custom logic in their `index.ts` or `utils.ts`.

**Provider Implementation Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Config["ProviderConfig (Mapping)"]
        API["Base URL & Auth Logic"]
        Transform["ResponseTransform (Normalization)"]
        Registry["ProviderConfigs (Index)"]
    end

    subgraph "Provider Instances"
        OCI["Oracle OCI"]
        HF["Hugging Face"]
        Jina["Jina AI"]
        Bytez["Bytez Inference"]
    end

    Config --> OCI
    Config --> HF
    API --> Jina
    Transform --> Bytez
    Registry --> OCI
    Registry --> HF
    Registry --> Jina
    Registry --> Bytez
```

### Jina AI & Bytez
*   **Jina**: Focuses on high-precision embeddings. The `JinaEmbedConfig` maps `input` directly while ensuring the `encoding_format` and `dimensions` are passed through to the Jina API [src/providers/jina/embed.ts:9-25]().
*   **Bytez**: Uses a nested parameter structure where inference settings are placed under a `params` object (e.g., `params.max_new_tokens`) [src/providers/bytez/chatComplete.ts:6-32]().

Sources: [src/providers/jina/embed.ts:33-67](), [src/providers/bytez/chatComplete.ts:34-75](), [src/providers/bytez/index.ts:5-11]()

## 6. Reka AI Alternation Logic

Reka AI requires a strict alternating conversation history (`human` -> `model` -> `human`). The gateway implements a transformation to ensure compliance even if the incoming messages do not alternate perfectly.

*   **Placeholder Injection**: If consecutive messages have the same role, the gateway injects a "Placeholder for alternation" message [src/providers/reka-ai/chatComplete.ts:47-55]().
*   **Image Positioning**: Reka requires images to be at the beginning of the conversation history. The gateway unshifts messages containing `media_url` to the front of the array [src/providers/reka-ai/chatComplete.ts:58-58]().

Sources: [src/providers/reka-ai/chatComplete.ts:27-87]()

## 7. Summary Table of Specialized Parameters

| Provider | Unique Parameter | Gateway Mapping | Purpose |
| :--- | :--- | :--- | :--- |
| **Oracle** | `compartmentId` | `oracleCompartmentId` | OCI Resource isolation [src/providers/oracle/chatComplete.ts:46-51]() |
| **Stability** | `style_preset` | `style` | Visual style of generated image [src/providers/stability-ai/imageGenerate.ts:40-42]() |
| **Workers AI** | `raw` | `raw` | Bypass template processing [src/providers/workers-ai/chatComplete.ts:29-31]() |
| **Reka AI** | `conversation_history` | `messages` | Specialized alternating message format [src/providers/reka-ai/chatComplete.ts:25-87]() |
| **Bytez** | `params.max_new_tokens` | `max_tokens` | Nested parameter structure [src/providers/bytez/chatComplete.ts:11-15]() |

Sources: [src/providers/oracle/chatComplete.ts:238-257](), [src/providers/reka-ai/chatComplete.ts:19-132](), [src/providers/bytez/chatComplete.ts:6-32]()

---

# Page: Guardrails & Plugin System

# Guardrails & Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)
- [plugins/default/alllowercase.ts](plugins/default/alllowercase.ts)
- [plugins/default/alluppercase.ts](plugins/default/alluppercase.ts)
- [plugins/default/contains.ts](plugins/default/contains.ts)
- [plugins/default/default.test.ts](plugins/default/default.test.ts)
- [plugins/default/endsWith.ts](plugins/default/endsWith.ts)
- [plugins/default/jsonKeys.ts](plugins/default/jsonKeys.ts)
- [plugins/default/manifest.json](plugins/default/manifest.json)
- [plugins/default/modelRules.ts](plugins/default/modelRules.ts)
- [plugins/default/modelWhitelist.ts](plugins/default/modelWhitelist.ts)
- [plugins/default/notNull.ts](plugins/default/notNull.ts)
- [plugins/default/requiredMetadataKeys.ts](plugins/default/requiredMetadataKeys.ts)
- [plugins/default/webhook.ts](plugins/default/webhook.ts)
- [plugins/index.ts](plugins/index.ts)
- [plugins/types.ts](plugins/types.ts)
- [plugins/utils.ts](plugins/utils.ts)
- [src/middlewares/hooks/index.ts](src/middlewares/hooks/index.ts)
- [src/middlewares/hooks/types.ts](src/middlewares/hooks/types.ts)
- [start-test.js](start-test.js)

</details>



The Portkey AI Gateway features a robust, extensible hooks architecture designed to intercept, validate, and modify requests and responses. This system allows developers to enforce safety policies, transform data, and integrate with third-party observability or security tools.

The system is built around a "Verdict" architecture where plugins evaluate content and return a boolean decision along with detailed metadata.

### System Architecture Overview

The plugin system operates via the `HooksManager`, which orchestrates the execution of plugins at two primary lifecycle stages: `beforeRequestHook` and `afterRequestHook` [[src/middlewares/hooks/index.ts:113-118]]().

#### Hook Execution Pipeline
The following diagram illustrates how the `HooksManager` and `HookSpan` interact with the plugin registry to process a request.

**Hook Lifecycle Flow**
```mermaid
sequenceDiagram
    participant GW as "GatewayMiddleware"
    participant HM as "HooksManager"
    participant HS as "HookSpan"
    participant PR as "PluginRegistry"
    participant PL as "PluginHandler"

    GW->>HM: "createSpan(requestParams, metadata, ...)"
    HM->>HS: "new HookSpan()"
    GW->>HM: "executeHooks(spanId, ['beforeRequestHook'], options)"
    HM->>PR: "Resolve from plugins object (plugins/index.ts)"
    PR-->>HM: "handler functions"
    loop "For each Hook"
        HM->>PL: "handler(context, parameters, eventType)"
        PL-->>HM: "PluginHandlerResponse (verdict, data, transformedData)"
    end
    HM-->>GW: "{ results: HookResult[], shouldDeny: boolean }"
    
    Note over GW: "Provider Request/Response"
    
    GW->>HS: "setContextResponse(responseJson, statusCode)"
    GW->>HM: "executeHooks(spanId, ['afterRequestHook'], options)"
    HM->>PL: "handler(context, parameters, eventType)"
    PL-->>HM: "PluginHandlerResponse"
    HM-->>GW: "Final HookResults"
```
**Sources:** [[src/middlewares/hooks/index.ts:18-62]](), [[src/middlewares/hooks/index.ts:202-235]](), [[src/middlewares/hooks/index.ts:246-250]](), [[plugins/index.ts:71-165]]()

---

### Core Concepts

#### 1. The Verdict System
Every plugin (defined as a `PluginHandler` [[plugins/types.ts:24-33]]()) returns a `PluginHandlerResponse` [[plugins/types.ts:13-20]](). The core of this response is the `verdict`, a boolean indicating whether the check passed or failed based on the provided `PluginParameters`.
- **Verdict `true`**: The condition was met (e.g., regex matched) [[plugins/default/default.test.ts:39]]().
- **Verdict `false`**: The condition was not met [[plugins/default/default.test.ts:52]]().
- **Inversion**: Many default plugins support a `not` parameter to invert the verdict logic (e.g., `regexMatch`, `modelWhitelist`, `alluppercase`) [[plugins/default/modelWhitelist.ts:31-35]](), [[plugins/default/alluppercase.ts:35]]().

#### 2. Hook Types
The system distinguishes between two primary types of hooks via the `HookType` enum [[src/middlewares/hooks/types.ts:112-115]]():
- **`GUARDRAIL`**: Focused on validation and safety. If a guardrail fails and the `deny` flag is set, the gateway can block the request [[src/middlewares/hooks/types.ts:95]]().
- **`MUTATOR`**: Focused on transforming the request or response body (e.g., `addPrefix` or `regexReplace`) [[plugins/index.ts:91-92]]().

#### 3. Plugin Registry
The gateway maintains a centralized registry in `plugins/index.ts` that exports all available plugins, categorized by provider (e.g., `default`, `portkey`, `patronus`, `pangea`, `qualifire`). This registry is consumed by the `HooksManager` [[plugins/index.ts:71-165]](), [[src/middlewares/hooks/index.ts:206-208]]().

---

### Execution & Context

Plugins do not access the raw Hono context. Instead, they receive a `PluginContext` which contains a normalized view of the request and response, including `requestType`, `provider`, and `metadata` [[plugins/types.ts:1-6]](). Utilities like `getText` and `getCurrentContentPart` help plugins extract content across different request types (chat, completion, embeddings) [[plugins/utils.ts:45-76]]().

| Entity | Role |
| :--- | :--- |
| `HookSpan` | Stores the state of a single request lifecycle, including the `HookSpanContext` (request/response JSON and text) [[src/middlewares/hooks/index.ts:18-27]](). |
| `HooksManager` | Manages the collection of `HookSpan` objects and handles the asynchronous or sequential execution of hooks [[src/middlewares/hooks/index.ts:202-250]](). |
| `PluginHandler` | The functional interface for all plugins. It accepts context, parameters, and the event type [[plugins/types.ts:24-33]](). |

**Code Entity Mapping**
```mermaid
classDiagram
    class HooksManager {
        -spans: Record~string_HookSpan~
        -plugins: any
        +createSpan() HookSpan
        +executeHooks() Promise
        +setSpanContextResponse()
    }
    class HookSpan {
        +id: string
        -context: HookSpanContext
        -hooksResult: AllHookResults
        +setContextResponse(json, status)
        +addHookResult(eventType, result)
        +getContext() HookSpanContext
    }
    class PluginHandler {
        <<interface>>
        +handler(context: PluginContext, params: PluginParameters, eventType: HookEventType)
    }
    class HookSpanContext {
        +request: HookSpanContextRequest
        +response: HookSpanContextResponse
        +provider: string
        +requestType: string
    }
    HooksManager "1" --> "*" HookSpan : "manages via spans record"
    HooksManager ..> PluginHandler : "executes via plugins registry"
    HookSpan "1" --> "1" HookSpanContext : "holds request/response state"
```
**Sources:** [[src/middlewares/hooks/index.ts:18-200]](), [[src/middlewares/hooks/index.ts:202-250]](), [[src/middlewares/hooks/types.ts:45-51]](), [[plugins/types.ts:24-33]]()

---

### Child Pages

For detailed information on specific areas of the Guardrail & Plugin system, refer to the following sub-pages:

*   **[Hooks Middleware & Execution Engine](#4.1)**: Internal architecture of `HooksManager`, `HookSpan`, and the execution pipeline. Covers lifecycle stages, verdict aggregation, and `GuardrailFeedback`.
*   **[Built-in Default Plugins](#4.2)**: Reference for standard plugins like `regexMatch`, `jsonSchema`, `wordCount`, and `modelWhitelist`. Includes details on `manifest.json` parameters.
*   **[Third-Party Guardrail Plugins](#4.3)**: Integration details for partners like Patronus AI, Pangea, Aporia, Azure Content Safety, Bedrock Guardrails, Qualifire, and Lasso.
*   **[Writing a Custom Plugin](#4.4)**: A step-by-step guide on creating new plugins, folder structure, the `PluginHandler` interface, and building with `npm run build-plugins`.

---
**Sources:**
- [[src/middlewares/hooks/index.ts:18-250]]()
- [[plugins/index.ts:1-165]]()
- [[plugins/types.ts:1-33]]()
- [[src/middlewares/hooks/types.ts:1-120]]()
- [[plugins/default/manifest.json:1-226]]()
- [[plugins/utils.ts:45-118]]()

---

# Page: Hooks Middleware & Execution Engine

# Hooks Middleware & Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/default/requiredMetadataKeys.ts](plugins/default/requiredMetadataKeys.ts)
- [plugins/default/webhook.ts](plugins/default/webhook.ts)
- [plugins/types.ts](plugins/types.ts)
- [plugins/utils.ts](plugins/utils.ts)
- [src/handlers/services/cacheService.ts](src/handlers/services/cacheService.ts)
- [src/handlers/services/hooksService.ts](src/handlers/services/hooksService.ts)
- [src/handlers/services/logsService.ts](src/handlers/services/logsService.ts)
- [src/handlers/services/preRequestValidatorService.ts](src/handlers/services/preRequestValidatorService.ts)
- [src/handlers/services/providerContext.ts](src/handlers/services/providerContext.ts)
- [src/handlers/services/requestContext.ts](src/handlers/services/requestContext.ts)
- [src/handlers/services/responseService.ts](src/handlers/services/responseService.ts)
- [src/middlewares/cache/index.ts](src/middlewares/cache/index.ts)
- [src/middlewares/hooks/index.ts](src/middlewares/hooks/index.ts)
- [src/middlewares/hooks/types.ts](src/middlewares/hooks/types.ts)

</details>



The Hooks Middleware and Execution Engine provide a sophisticated interception layer for Portkey AI Gateway. It allows for the execution of arbitrary logic—classified as either **Guardrails** or **Mutators**—at critical stages of the request-response lifecycle. This system is responsible for validating inputs, transforming payloads, and enforcing safety constraints through a unified plugin interface.

## Core Architecture: HooksManager & HookSpan

The execution engine is built around two primary entities: the `HooksManager` and the `HookSpan`.

### HooksManager
The `HooksManager` acts as a registry and orchestrator for all hook-related activities within a request's lifecycle. It maintains a collection of `HookSpan` objects and handles the actual execution of plugins [src/middlewares/hooks/index.ts:202-208](). It is retrieved from the Hono context during request processing [src/handlers/services/requestContext.ts:202-204]().

### HookSpan
A `HookSpan` represents a single execution context for a set of hooks. It stores the state of the request and response, including JSON bodies, raw text, headers, and metadata [src/middlewares/hooks/index.ts:18-27](). Every span is assigned a unique UUID [src/middlewares/hooks/index.ts:61]().

**Key HookSpan Capabilities:**
*   **Context Management**: It extracts and normalizes text from various provider formats (OpenAI, Anthropic, etc.) into a common `HookSpanContext` [src/middlewares/hooks/index.ts:71-111]().
*   **Result Aggregation**: It stores the results of every hook executed within its lifecycle, categorized by the event type (`beforeRequestHook` or `afterRequestHook`) [src/middlewares/hooks/index.ts:162-168]().
*   **Transformation Tracking**: It tracks whether the request or response has been modified by a hook via the `isTransformed` flag [src/middlewares/hooks/index.ts:133-148]().

### Diagram: Hook Execution Lifecycle
This diagram illustrates how the `HooksManager` orchestrates the flow through the `HookSpan` and into individual `PluginHandlers`.

```mermaid
graph TD
    subgraph "Request Lifecycle"
        A["proxyHandler"] --> B["tryTargetsRecursively"]
        B --> C["HooksService.execute"]
    end

    subgraph "Hooks Execution Engine"
        C --> D["HooksManager.createSpan()"]
        D --> E["HookSpan (id: UUID)"]
        E --> F["HooksManager.executeHooks()"]
        
        F --> G{"HookType?"}
        G -- "GUARDRAIL" --> H["PluginHandler (Verdict Logic)"]
        G -- "MUTATOR" --> I["PluginHandler (Transform Logic)"]
        
        H --> J["Aggregate Results"]
        I --> K["Update HookSpan Context"]
        
        J --> L["GuardrailFeedback Generation"]
        K --> L
    end

    subgraph "State Entities"
        E -- "stores" --> M["HookSpanContext"]
        M -- "Request" --> N["HookSpanContextRequest"]
        M -- "Response" --> O["HookSpanContextResponse"]
    end
```
**Sources:** [src/middlewares/hooks/index.ts:18-200](), [src/middlewares/hooks/index.ts:202-253](), [plugins/types.ts:24-33](), [src/middlewares/hooks/types.ts:29-42](), [src/handlers/services/requestContext.ts:202-204]()

---

## Hook Types and Execution Modes

Hooks are categorized by their intent and their execution behavior.

### Hook Types
1.  **GUARDRAIL** (`HookType.GUARDRAIL`): Primary purpose is validation. It returns a `verdict` (boolean). If a guardrail fails and the hook configuration has `deny: true`, the gateway can terminate the request [src/middlewares/hooks/types.ts:112-115](), [src/middlewares/hooks/types.ts:95]().
2.  **MUTATOR** (`HookType.MUTATOR`): Primary purpose is transformation. It can modify the `json` or `text` of the request or response [src/middlewares/hooks/types.ts:112-115](), [plugins/utils.ts:127-146]().

### Execution Pipeline
The engine supports both sequential and parallel execution:
*   **Sequential Execution**: Hooks are executed one after another. If a hook is marked as `sequential: true`, the engine waits for its completion before starting the next [src/middlewares/hooks/types.ts:22]().
*   **Parallel Execution**: By default, hooks can be executed concurrently to minimize latency.
*   **Async Hooks**: Hooks marked as `async: true` are executed without blocking the main request flow, though their results may not be available for immediate denial [src/middlewares/hooks/types.ts:21]().

**Sources:** [src/middlewares/hooks/types.ts:17-27](), [src/middlewares/hooks/types.ts:112-115](), [plugins/utils.ts:127-146]()

---

## The Hook Lifecycle: Before and After

The Gateway executes hooks at two distinct lifecycle events: `beforeRequestHook` and `afterRequestHook` [src/middlewares/hooks/types.ts:110]().

### 1. beforeRequestHook
*   **Trigger**: Occurs after the gateway has resolved the target provider but *before* the request is dispatched to the LLM.
*   **Context**: Contains the incoming request body and headers via `HookSpanContextRequest` [src/middlewares/hooks/types.ts:29-35]().
*   **Common Use Cases**: PII redaction (Mutator), Prompt Injection detection (Guardrail), and Metadata validation [plugins/default/requiredMetadataKeys.ts:31-36]().

### 2. afterRequestHook
*   **Trigger**: Occurs after the LLM has returned a response but *before* the final response is sent back to the client.
*   **Context**: Contains both the original request and the LLM's response (JSON and text) via `HookSpanContextResponse` [src/middlewares/hooks/types.ts:37-42]().
*   **Common Use Cases**: Hallucination detection, Answer quality checks, and Response formatting [plugins/utils.ts:180-185](), [plugins/default/webhook.ts:94-99]().

### Diagram: Data Flow and Entity Association
This diagram bridges the conceptual "Natural Language" space with the specific TypeScript interfaces and files.

```mermaid
graph LR
    subgraph "Input Space"
        Input["Client Request"]
    end

    subgraph "Code Entity Space (Execution)"
        direction TB
        subgraph "Lifecycle: beforeRequestHook"
            H1["HookObject (eventType: 'beforeRequestHook')"]
            C1["HookSpanContext.request"]
        end
        
        subgraph "Lifecycle: afterRequestHook"
            H2["HookObject (eventType: 'afterRequestHook')"]
            C2["HookSpanContext.response"]
        end
        
        Manager["HooksManager"]
        Plugin["PluginHandler (plugins/types.ts)"]
    end

    subgraph "Output Space"
        Verdict["HookResult (GuardrailResult)"]
        Feedback["GuardrailFeedback"]
    end

    Input --> Manager
    Manager --> H1
    H1 --> Plugin
    Plugin --> C1
    
    C1 -- "LLM Call" --> C2
    C2 --> H2
    H2 --> Plugin
    Plugin --> Verdict
    Verdict --> Feedback
```
**Sources:** [src/middlewares/hooks/types.ts:17-51](), [src/middlewares/hooks/index.ts:71-91](), [plugins/types.ts:1-33]()

---

## Verdict Aggregation and Feedback

When hooks execute, they produce a `HookResult` (specifically a `GuardrailResult`).

### GuardrailResult Structure
A result includes the overall `verdict`, execution time, and a list of individual `GuardrailCheckResult` objects for hooks containing multiple checks [src/middlewares/hooks/types.ts:87-100](). Each check result tracks its own `verdict`, `execution_time`, and potential `transformedData` [src/middlewares/hooks/types.ts:67-85]().

### GuardrailFeedback
The system aggregates results into a `GuardrailFeedback` object. This includes:
*   **Value/Weight**: Numeric scores representing the "safety" or "quality" of the interaction [src/middlewares/hooks/types.ts:59-63]().
*   **Metadata**: Summary counts of successful, failed, and errored checks [src/middlewares/hooks/types.ts:53-57]().

### Transformation Logic
Plugins use helper functions like `getText` and `setCurrentContentPart` to interact with the context without needing to understand the specific provider's JSON schema [plugins/utils.ts:45-52](), [plugins/utils.ts:127-146](). The `setCurrentContentPart` function specifically handles updating the correct fields in `chatComplete`, `complete`, or `messages` request types [plugins/utils.ts:148-178]().

### Integration with Logging and Caching
Hook results and span IDs are integrated into the gateway's observability and caching layers:
*   **Logging**: `LogsService` captures the `hookSpanId` as part of the `LogObject` for every request [src/handlers/services/logsService.ts:32](), [src/handlers/services/logsService.ts:60]().
*   **Caching**: `CacheService` appends `beforeRequestHook` results to cached responses when available [src/handlers/services/cacheService.ts:116-123](). If hooks failed, the cached response status is adjusted to `246` [src/handlers/services/cacheService.ts:124-126]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Result Storage** | `HookSpan.hooksResult` [src/middlewares/hooks/index.ts:22-25]() |
| **Aggregation** | `HooksManager.executeHooks` [src/middlewares/hooks/index.ts:246-250]() |
| **Plugin Interface** | `PluginHandler` [plugins/types.ts:24-33]() |
| **Text Extraction** | `extractRequestText` / `extractResponseText` [src/middlewares/hooks/index.ts:93-111](), [src/middlewares/hooks/index.ts:150-160]() |
| **Observability** | `LogObject.hookSpanId` [src/handlers/services/logsService.ts:60]() |

**Sources:** [src/middlewares/hooks/types.ts:53-103](), [src/middlewares/hooks/index.ts:93-160](), [plugins/utils.ts:45-178](), [src/handlers/services/logsService.ts:1-62](), [src/handlers/services/cacheService.ts:116-135]()

---

# Page: Built-in Default Plugins

# Built-in Default Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)
- [plugins/default/addPrefix.ts](plugins/default/addPrefix.ts)
- [plugins/default/alllowercase.ts](plugins/default/alllowercase.ts)
- [plugins/default/alluppercase.ts](plugins/default/alluppercase.ts)
- [plugins/default/characterCount.ts](plugins/default/characterCount.ts)
- [plugins/default/contains.ts](plugins/default/contains.ts)
- [plugins/default/containsCode.ts](plugins/default/containsCode.ts)
- [plugins/default/default.test.ts](plugins/default/default.test.ts)
- [plugins/default/endsWith.ts](plugins/default/endsWith.ts)
- [plugins/default/jsonKeys.ts](plugins/default/jsonKeys.ts)
- [plugins/default/jsonSchema.ts](plugins/default/jsonSchema.ts)
- [plugins/default/manifest.json](plugins/default/manifest.json)
- [plugins/default/modelRules.ts](plugins/default/modelRules.ts)
- [plugins/default/modelWhitelist.ts](plugins/default/modelWhitelist.ts)
- [plugins/default/notNull.ts](plugins/default/notNull.ts)
- [plugins/default/regexMatch.ts](plugins/default/regexMatch.ts)
- [plugins/default/regexReplace.ts](plugins/default/regexReplace.ts)
- [plugins/default/sentenceCount.ts](plugins/default/sentenceCount.ts)
- [plugins/default/validUrls.ts](plugins/default/validUrls.ts)
- [plugins/default/wordCount.ts](plugins/default/wordCount.ts)
- [plugins/index.ts](plugins/index.ts)
- [start-test.js](start-test.js)

</details>



This page provides a technical reference for the default suite of plugins included in the Portkey AI Gateway. These plugins are categorized as either **Guardrails** (which validate request/response content and return a verdict) or **Mutators** (which transform the request/response data).

The default plugins are registered in the global plugin registry within `plugins/index.ts` and are exposed via the `plugins.default` object [plugins/index.ts:71-95]().

## Overview of Default Plugins

The `default` plugin set contains functions that handle common tasks such as regex matching, JSON validation, content counting, and metadata enforcement [plugins/index.ts:72-95](). These plugins are designed to be runtime-agnostic, working across Node.js and Edge environments like Cloudflare Workers.

### Data Flow and Execution
Default plugins implement the `PluginHandler` interface [plugins/default/modelWhitelist.ts:8-12](). They receive a `PluginContext` (containing request/response data), `PluginParameters` (configured in the gateway config), and a `HookEventType` (indicating the current lifecycle stage, such as `beforeRequestHook` or `afterRequestHook`) [plugins/default/regexMatch.ts:9-13]().

The following diagram illustrates the relationship between the Gateway's hook system and the plugin handlers:

**Plugin Execution Pipeline**
```mermaid
graph TD
    subgraph "Request Lifecycle (HooksManager)"
        START["Incoming Request"] --> BRH["beforeRequestHook"]
        BRH --> TARGET["Target Provider"]
        TARGET --> ARH["afterRequestHook"]
        ARH --> END["Final Response"]
    end

    subgraph "Plugin Logic (PluginHandler Implementation)"
        CONTEXT["PluginContext"] --> PARAMS["PluginParameters"]
        PARAMS --> LOGIC{"Plugin Logic"}
        
        LOGIC -->|Guardrail| VERDICT["Return { verdict: boolean, data: any }"]
        LOGIC -->|Mutator| TRANS["Return { transformedData: any, transformed: true }"]
    end

    BRH -.->|Pass Context| CONTEXT
    ARH -.->|Pass Context| CONTEXT
    VERDICT -.->|Verdict Aggregation| BRH
    TRANS -.->|Modify Request/Response| BRH
```
Sources: [plugins/default/regexMatch.ts:9-13](), [plugins/default/addPrefix.ts:150-166](), [plugins/default/manifest.json:11]()

---

## Guardrail Plugins

Guardrails analyze text or metadata and return a `verdict`. If a verdict is `false`, the gateway may block the request or trigger a fallback depending on the `HooksManager` configuration.

### 1. Regex & Content Validation

| Plugin | ID | Description |
| :--- | :--- | :--- |
| **Regex Match** | `regexMatch` | Matches text against a regular expression pattern. Supports capturing groups and named groups [plugins/default/regexMatch.ts:30-31](). |
| **Regex Replace** | `regexReplace` | Performs pattern-based string replacement in the content [plugins/index.ts:92](). |
| **Contains** | `contains` | Checks if specific strings exist within the content [plugins/index.ts:79](). |
| **Contains Code** | `containsCode` | Detects Markdown code blocks (e.g., ` ```python `) and maps file extensions to language names using a built-in `languageMap` [plugins/default/containsCode.ts:18-51](). |
| **Valid URLs** | `validUrls` | Extracts URLs and validates them via HTTP HEAD requests (`checkUrl`) or DNS lookups (`checkDNS`) using Cloudflare's 1.1.1.1 DoH [plugins/default/validUrls.ts:111-165](). |
| **Case Checks** | `alluppercase`, `alllowercase` | Validates if all alphabetic characters are in a specific case [plugins/default/alluppercase.ts:9-15](). |

### 2. Structural & Schema Validation

#### JSON Schema (`jsonSchema`)
Validates JSON found within the response text (even if wrapped in Markdown code blocks) against a provided schema [plugins/default/jsonSchema.ts:31-50](). It uses the `@cfworker/json-schema` validator for 2020-12 draft compliance [plugins/default/jsonSchema.ts:27]().

#### JSON Keys (`jsonKeys`)
A lighter alternative to schema validation that ensures specific keys are present in a JSON object [plugins/index.ts:78]().

### 3. Quantitative Guardrails
These plugins count content units and verify they fall within a `min` and `max` range defined in the plugin parameters.

*   **Character Count** (`characterCount`) [plugins/index.ts:76]()
*   **Word Count** (`wordCount`) [plugins/index.ts:75]()
*   **Sentence Count** (`sentenceCount`) [plugins/default/manifest.json:161-209]()

### 4. Routing & Model Guardrails

| Plugin | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| **Model Whitelist** | `modelWhitelist` | Ensures the `model` parameter in `context.request.json` is within an allowed list [plugins/default/modelWhitelist.ts:18-31](). |
| **Model Rules** | `modelRules` | Applies specific rules based on the requested model [plugins/index.ts:88](). |
| **Allowed Request Types** | `allowedRequestTypes` | Restricts access to specific gateway endpoints (e.g., `chatComplete`, `embed`, `imageGenerate`) [plugins/default/manifest.json:47-159](). |

---

## Transformer (Mutator) Plugins

Mutators modify the request or response object. They return `transformed: true` and a `transformedData` object.

### Add Prefix (`addPrefix`)
Adds a specified string to the beginning of a prompt or message.
*   **Chat Completions**: Can target specific roles (e.g., `system`, `user`) and either prepend to existing content or insert a new message using `addPrefixToChatCompletion` [plugins/default/addPrefix.ts:32-148]().
*   **Completions**: Prepends the prefix to the raw prompt string using `addPrefixToCompletion` [plugins/default/addPrefix.ts:9-30]().

### Metadata, Auth & Logging
*   **Required Metadata Keys** (`requiredMetadataKeys`): Ensures that specific keys exist in the request metadata [plugins/index.ts:90]().
*   **JWT** (`jwt`): Validates or processes JSON Web Tokens in the request [plugins/index.ts:89]().
*   **Log** (`log`): Explicitly triggers a logging event for the request/response cycle [plugins/index.ts:82]().
*   **Webhook** (`webhook`): Sends the request/response payload to a configured external URL [plugins/index.ts:81]().

---

## Technical Reference: Entity Mapping

This diagram maps the natural language plugin concepts to the specific TypeScript handlers and utility functions used in the implementation.

**Code Entity Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        RE["Regex Matching"]
        JS["JSON Validation"]
        PRE["Prefix Injection"]
        URL["URL Verification"]
        MOD["Model Control"]
    end

    subgraph "Code Entity Space (src/plugins/default/)"
        RE_H["handler (regexMatch.ts)"]
        JS_H["handler (jsonSchema.ts)"]
        PRE_H["handler (addPrefix.ts)"]
        URL_H["handler (validUrls.ts)"]
        MW_H["handler (modelWhitelist.ts)"]
        
        UTIL_GT["getText (utils.ts)"]
        UTIL_SC["setCurrentContentPart (utils.ts)"]
        JSON_V["Validator (@cfworker/json-schema)"]
        DOH["checkDNS (1.1.1.1/dns-query)"]
    end

    RE --> RE_H
    JS --> JS_H
    PRE --> PRE_H
    URL --> URL_H
    MOD --> MW_H

    RE_H --> UTIL_GT
    JS_H --> JSON_V
    PRE_H --> UTIL_SC
    URL_H --> DOH
    MW_H --> UTIL_GT
```
Sources: [plugins/default/regexMatch.ts:7-20](), [plugins/default/jsonSchema.ts:7-28](), [plugins/default/addPrefix.ts:7-19](), [plugins/default/validUrls.ts:7-153](), [plugins/default/modelWhitelist.ts:1-20]()

### Implementation Detail: `getText` Utility
Most default plugins use the `getText` utility to abstract away the differences between Chat Completion (messages array) and Completion (raw string) formats [plugins/default/regexMatch.ts:20](), [plugins/default/jsonSchema.ts:28](). This ensures that a single Guardrail like `regexMatch` can be applied to any endpoint type.

### Common Parameters
Most default guardrails support an optional `not` boolean parameter [plugins/default/manifest.json:31-41](). When `not: true`, the verdict is inverted (e.g., `regexMatch` with `not: true` returns `verdict: true` if the pattern is **not** found) [plugins/default/regexMatch.ts:35]().

Sources: [plugins/index.ts:71-95](), [plugins/default/manifest.json:1-226](), [plugins/default/regexMatch.ts:9-77](), [plugins/default/jsonSchema.ts:10-132](), [plugins/default/addPrefix.ts:150-245](), [plugins/default/validUrls.ts:9-109](), [plugins/default/modelWhitelist.ts:8-57](), [plugins/default/containsCode.ts:9-124]()

---

# Page: Third-Party Guardrail Plugins

# Third-Party Guardrail Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/guardrails/Langchain Chatbot with PII Guardrails.ipynb](cookbook/guardrails/Langchain Chatbot with PII Guardrails.ipynb)
- [plugins/README.md](plugins/README.md)
- [plugins/acuvity/helper.test.ts](plugins/acuvity/helper.test.ts)
- [plugins/acuvity/helper.ts](plugins/acuvity/helper.ts)
- [plugins/acuvity/manifest.json](plugins/acuvity/manifest.json)
- [plugins/acuvity/model.ts](plugins/acuvity/model.ts)
- [plugins/acuvity/scan.test.ts](plugins/acuvity/scan.test.ts)
- [plugins/acuvity/scan.ts](plugins/acuvity/scan.ts)
- [plugins/aporia/aporia.test.ts](plugins/aporia/aporia.test.ts)
- [plugins/aporia/manifest.json](plugins/aporia/manifest.json)
- [plugins/aporia/validateProject.ts](plugins/aporia/validateProject.ts)
- [plugins/azure/azure.test.ts](plugins/azure/azure.test.ts)
- [plugins/azure/contentSafety.ts](plugins/azure/contentSafety.ts)
- [plugins/azure/manifest.json](plugins/azure/manifest.json)
- [plugins/azure/pii.ts](plugins/azure/pii.ts)
- [plugins/azure/protectedMaterial.ts](plugins/azure/protectedMaterial.ts)
- [plugins/azure/shieldPrompt.ts](plugins/azure/shieldPrompt.ts)
- [plugins/azure/types.ts](plugins/azure/types.ts)
- [plugins/azure/utils.ts](plugins/azure/utils.ts)
- [plugins/bedrock/bedrock.test.ts](plugins/bedrock/bedrock.test.ts)
- [plugins/bedrock/index.ts](plugins/bedrock/index.ts)
- [plugins/bedrock/manifest.json](plugins/bedrock/manifest.json)
- [plugins/bedrock/type.ts](plugins/bedrock/type.ts)
- [plugins/bedrock/util.ts](plugins/bedrock/util.ts)
- [plugins/crowdstrike-aidr/aidr.test.ts](plugins/crowdstrike-aidr/aidr.test.ts)
- [plugins/crowdstrike-aidr/guardChatCompletion.ts](plugins/crowdstrike-aidr/guardChatCompletion.ts)
- [plugins/crowdstrike-aidr/manifest.json](plugins/crowdstrike-aidr/manifest.json)
- [plugins/crowdstrike-aidr/version.ts](plugins/crowdstrike-aidr/version.ts)
- [plugins/default/log.ts](plugins/default/log.ts)
- [plugins/exa/exa.test.ts](plugins/exa/exa.test.ts)
- [plugins/exa/manifest.json](plugins/exa/manifest.json)
- [plugins/exa/online.ts](plugins/exa/online.ts)
- [plugins/f5-guardrails/manifest.json](plugins/f5-guardrails/manifest.json)
- [plugins/f5-guardrails/scan.test.ts](plugins/f5-guardrails/scan.test.ts)
- [plugins/f5-guardrails/scan.ts](plugins/f5-guardrails/scan.ts)
- [plugins/mistral/index.ts](plugins/mistral/index.ts)
- [plugins/mistral/manifest.json](plugins/mistral/manifest.json)
- [plugins/mistral/mistral.test.ts](plugins/mistral/mistral.test.ts)
- [plugins/pangea/manifest.json](plugins/pangea/manifest.json)
- [plugins/pangea/pangea.test.ts](plugins/pangea/pangea.test.ts)
- [plugins/pangea/pii.ts](plugins/pangea/pii.ts)
- [plugins/pangea/textGuard.ts](plugins/pangea/textGuard.ts)
- [plugins/pangea/version.ts](plugins/pangea/version.ts)
- [plugins/panw-prisma-airs/intercept.ts](plugins/panw-prisma-airs/intercept.ts)
- [plugins/panw-prisma-airs/manifest.json](plugins/panw-prisma-airs/manifest.json)
- [plugins/panw-prisma-airs/panw.airs.test.ts](plugins/panw-prisma-airs/panw.airs.test.ts)
- [plugins/patronus/custom.ts](plugins/patronus/custom.ts)
- [plugins/patronus/globals.ts](plugins/patronus/globals.ts)
- [plugins/patronus/isConcise.ts](plugins/patronus/isConcise.ts)
- [plugins/patronus/isHelpful.ts](plugins/patronus/isHelpful.ts)
- [plugins/patronus/isPolite.ts](plugins/patronus/isPolite.ts)
- [plugins/patronus/manifest.json](plugins/patronus/manifest.json)
- [plugins/patronus/noApologies.ts](plugins/patronus/noApologies.ts)
- [plugins/patronus/noGenderBias.ts](plugins/patronus/noGenderBias.ts)
- [plugins/patronus/noRacialBias.ts](plugins/patronus/noRacialBias.ts)
- [plugins/patronus/patronus.test.ts](plugins/patronus/patronus.test.ts)
- [plugins/patronus/phi.ts](plugins/patronus/phi.ts)
- [plugins/patronus/pii.ts](plugins/patronus/pii.ts)
- [plugins/patronus/retrievalAnswerRelevance.ts](plugins/patronus/retrievalAnswerRelevance.ts)
- [plugins/patronus/retrievalHallucination.ts](plugins/patronus/retrievalHallucination.ts)
- [plugins/pillar/globals.ts](plugins/pillar/globals.ts)
- [plugins/pillar/manifest.json](plugins/pillar/manifest.json)
- [plugins/pillar/pillar.test.ts](plugins/pillar/pillar.test.ts)
- [plugins/pillar/scanPrompt.ts](plugins/pillar/scanPrompt.ts)
- [plugins/pillar/scanResponse.ts](plugins/pillar/scanResponse.ts)
- [plugins/portkey/gibberish.ts](plugins/portkey/gibberish.ts)
- [plugins/portkey/globals.ts](plugins/portkey/globals.ts)
- [plugins/portkey/language.ts](plugins/portkey/language.ts)
- [plugins/portkey/manifest.json](plugins/portkey/manifest.json)
- [plugins/portkey/moderateContent.ts](plugins/portkey/moderateContent.ts)
- [plugins/portkey/pii.ts](plugins/portkey/pii.ts)
- [plugins/portkey/portkey.test.ts](plugins/portkey/portkey.test.ts)
- [plugins/promptfoo/globals.ts](plugins/promptfoo/globals.ts)
- [plugins/promptfoo/guard.ts](plugins/promptfoo/guard.ts)
- [plugins/promptfoo/harm.ts](plugins/promptfoo/harm.ts)
- [plugins/promptfoo/manifest.json](plugins/promptfoo/manifest.json)
- [plugins/promptfoo/pii.ts](plugins/promptfoo/pii.ts)
- [plugins/promptfoo/promptfoo.test.ts](plugins/promptfoo/promptfoo.test.ts)
- [plugins/promptfoo/types.ts](plugins/promptfoo/types.ts)
- [plugins/promptsecurity/manifest.json](plugins/promptsecurity/manifest.json)
- [plugins/promptsecurity/promptsecurity.test.ts](plugins/promptsecurity/promptsecurity.test.ts)
- [plugins/promptsecurity/protectPrompt.ts](plugins/promptsecurity/protectPrompt.ts)
- [plugins/promptsecurity/protectResponse.ts](plugins/promptsecurity/protectResponse.ts)
- [plugins/promptsecurity/shared.ts](plugins/promptsecurity/shared.ts)
- [plugins/qualifire/contentModeration.ts](plugins/qualifire/contentModeration.ts)
- [plugins/qualifire/globals.ts](plugins/qualifire/globals.ts)
- [plugins/qualifire/grounding.ts](plugins/qualifire/grounding.ts)
- [plugins/qualifire/hallucinations.ts](plugins/qualifire/hallucinations.ts)
- [plugins/qualifire/manifest.json](plugins/qualifire/manifest.json)
- [plugins/qualifire/pii.ts](plugins/qualifire/pii.ts)
- [plugins/qualifire/policy.ts](plugins/qualifire/policy.ts)
- [plugins/qualifire/promptInjections.ts](plugins/qualifire/promptInjections.ts)
- [plugins/qualifire/qualifire.test.ts](plugins/qualifire/qualifire.test.ts)
- [plugins/qualifire/toolUseQuality.ts](plugins/qualifire/toolUseQuality.ts)
- [plugins/sydelabs/manifest.json](plugins/sydelabs/manifest.json)
- [plugins/sydelabs/sydeguard.ts](plugins/sydelabs/sydeguard.ts)
- [plugins/sydelabs/sydelabs.test.ts](plugins/sydelabs/sydelabs.test.ts)
- [plugins/walledai/manifest.json](plugins/walledai/manifest.json)
- [plugins/walledai/walledai.test.ts](plugins/walledai/walledai.test.ts)
- [plugins/walledai/walledprotect.ts](plugins/walledai/walledprotect.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page provides a technical reference for the third-party and partner guardrail plugins integrated into the Portkey AI Gateway. These plugins allow for external validation, redaction, and safety checks of LLM inputs and outputs by delegating to specialized security and observability providers.

## Architecture Overview

Third-party guardrails are implemented as `PluginHandler` functions that conform to the Gateway's internal plugin architecture. They are typically triggered during the `beforeRequestHook` (for input validation) or `afterRequestHook` (for output validation) [plugins/acuvity/scan.ts:77-81]().

### Data Flow

The general execution flow for a third-party guardrail involves:
1.  **Extraction**: Extracting the text content from the `PluginContext` using utilities like `getCurrentContentPart` [plugins/acuvity/scan.ts:100-100]() or `getText` [plugins/pangea/textGuard.ts:37-37]().
2.  **External Call**: Forwarding the content to the partner's API (e.g., Acuvity, Pangea, Bedrock) using the `post` utility [plugins/acuvity/scan.ts:74-74]().
3.  **Verdict Determination**: Parsing the partner's response to determine if the content violates a policy (`verdict: false`) or passes (`verdict: true`) [plugins/pangea/textGuard.ts:87-88]().
4.  **Transformation (Optional)**: If the plugin supports redaction (like PII masking), it modifies the request/response body before passing it to the next stage using `setCurrentContentPart` [plugins/portkey/pii.ts:148-153]().

### Code Entity Relationship Diagram

This diagram maps the natural language plugin names to their specific implementation handlers and utility functions.

"Third-Party Guardrail Mapping"
```mermaid
graph TD
    subgraph "Gateway Hooks Engine"
        HooksManager["HooksManager"] --> PluginHandler["PluginHandler"]
    end

    subgraph "Third-Party Implementations"
        PluginHandler --> C["Acuvity Handler"]
        PluginHandler --> D["Bedrock Handler"]
        PluginHandler --> E["Portkey PII Handler"]
        PluginHandler --> F["Qualifire Handler"]
        PluginHandler --> G["Pangea TextGuard"]
        PluginHandler --> K["Aporia Handler"]
        PluginHandler --> M["Mistral Handler"]
    end

    subgraph "Code Entities"
        C --- C1["plugins/acuvity/scan.ts:handler"]
        D --- D1["plugins/bedrock/index.ts:pluginHandler"]
        E --- E1["plugins/portkey/pii.ts:handler"]
        F --- F1["plugins/qualifire/globals.ts:postQualifire"]
        G --- G1["plugins/pangea/textGuard.ts:handler"]
        K --- K1["plugins/aporia/validateProject.ts:handler"]
        M --- M1["plugins/mistral/index.ts:handler"]
    end

    subgraph "External API Helpers"
        C1 --> H["postAcuvityScan"]
        D1 --> I["bedrockPost"]
        E1 --> J["fetchPortkey"]
        K1 --> L["validate"]
    end
```
Sources: [plugins/acuvity/scan.ts:77-188](), [plugins/bedrock/index.ts:80-213](), [plugins/portkey/pii.ts:50-199](), [plugins/pangea/textGuard.ts:10-99](), [plugins/aporia/validateProject.ts:33-121](), [plugins/mistral/index.ts:14-64]().

---

## 1. Portkey Guardrails

Portkey provides its own suite of hosted guardrails for PII detection, language validation, gibberish detection, and content moderation.

### PII Detection & Redaction
The PII plugin uses the Portkey API to detect sensitive entities. It supports a `redact` parameter which, if true, masks the detected PII in the request/response stream [plugins/portkey/pii.ts:147-156]().

*   **Key Function**: `detectPII` [plugins/portkey/pii.ts:20-48]()
*   **API Endpoint**: `https://api.portkey.ai/v1/execute-guardrails/pii` [plugins/portkey/globals.ts:5-12]()

### Implementation Detail
"Portkey PII Redaction Flow"
```mermaid
sequenceDiagram
    participant G as Gateway
    participant P as Portkey PII Plugin
    participant API as Portkey API

    G->>P: handler(context, params, eventType)
    P->>P: getCurrentContentPart()
    P->>API: fetchPortkey(/pii, textArray)
    API-->>P: { response, log }
    alt params.redact == true
        P->>P: setCurrentContentPart(redactedText)
        P-->>G: { verdict: true, transformed: true }
    else
        P-->>G: { verdict: !hasPII, transformed: false }
    end
```
Sources: [plugins/portkey/pii.ts:50-199](), [plugins/portkey/globals.ts:67-135]().

---

## 2. Amazon Bedrock Guardrails

The Bedrock plugin integrates AWS Bedrock's native guardrail capabilities. It supports `ANONYMIZED` action for PII redaction and `GUARDRAIL_INTERVENED` for blocking [plugins/bedrock/index.ts:152-157]().

### Authentication
It supports both static credentials and IAM Role Assumption (STS) via `getAssumedRoleCredentials` [plugins/bedrock/index.ts:24-78]().
*   **Functions**: `getAssumedRoleCredentials` [plugins/bedrock/util.ts:144-237](), `generateAWSHeaders` (SigV4) [plugins/bedrock/util.ts:6-48]().

### PII Redaction Logic
If the Bedrock API returns PII assessments, the plugin can manually redact the text using `redactPii` if the API itself didn't return an anonymized version [plugins/bedrock/util.ts:101-142]().

Sources: [plugins/bedrock/index.ts:80-213](), [plugins/bedrock/util.ts:50-80]().

---

## 3. Acuvity

The Acuvity plugin scans for various risks including prompt injection, jailbreaks, toxicity, and malicious URLs.

### Guard Evaluation
The plugin uses a `ResponseHelper` class to map Acuvity's detection scores against user-defined thresholds [plugins/acuvity/scan.ts:190-268]().

| Guard Name | Code Entity | Parameter |
| :--- | :--- | :--- |
| Prompt Injection | `GuardName.PROMPT_INJECTION` | `prompt_injection_threshold` |
| Jailbreak | `GuardName.JAIL_BREAK` | `jail_break_threshold` |
| Malicious URL | `GuardName.MALICIOUS_URL` | `malicious_url_threshold` |
| Toxicity | `GuardName.TOXIC` | `toxic_threshold` |

Sources: [plugins/acuvity/helper.ts:12-34](), [plugins/acuvity/scan.ts:77-188]().

---

## 4. Pangea

Pangea integration includes `textGuard` for general safety and a specialized `pii` plugin.

*   **Text Guard**: Checks for `prompt_injection`, `pii_entity`, `malicious_entity`, and `secrets_detection` [plugins/pangea/textGuard.ts:78-88]().
*   **Implementation**: Uses the `/v1/text/guard` endpoint [plugins/pangea/textGuard.ts:35-35]().

Sources: [plugins/pangea/textGuard.ts:10-99]().

---

## 5. Qualifire

Qualifire focuses on LLM evaluation and quality metrics. It includes specific handlers for:
*   **Tool Use Quality**: Validates the correctness of tool calls [plugins/qualifire/toolUseQuality.ts]().
*   **General Evaluation**: Uses `postQualifire` to send data to `https://proxy.qualifire.ai/api/evaluation/evaluate` [plugins/qualifire/globals.ts:3-45]().

The Gateway converts OpenAI-formatted messages into Qualifire's expected schema using `convertToMessages` [plugins/qualifire/globals.ts:109-150]().

Sources: [plugins/qualifire/globals.ts:24-45]().

---

## 6. Aporia

The Aporia plugin validates messages against a specific project ID. It determines the `validation_target` (either `prompt` or `response`) based on the `eventType` [plugins/aporia/validateProject.ts:63-68]().

*   **Verdict Logic**: If the API returns `action: "passthrough"`, the verdict is `true`. Otherwise, it is `false` [plugins/aporia/validateProject.ts:108-112]().

Sources: [plugins/aporia/validateProject.ts:33-121]().

---

## 7. Additional Partner Plugins

Portkey supports a wide range of security partners through standardized plugin handlers.

| Provider | Primary Capability | Key Implementation File |
| :--- | :--- | :--- |
| **Patronus** | Hallucination, Bias, Toxicity, PII | `plugins/patronus/pii.ts` [plugins/patronus/pii.ts](), `plugins/patronus/phi.ts` [plugins/patronus/phi.ts]() |
| **Azure** | Content Safety, PII | `plugins/azure/contentSafety.ts` [plugins/azure/contentSafety.ts](), `plugins/azure/pii.ts` [plugins/azure/pii.ts]() |
| **Promptfoo** | PII Redaction | `plugins/promptfoo/pii.ts` [plugins/promptfoo/pii.ts]() |
| **Exa** | Online Search/Verification | `plugins/exa/online.ts` [plugins/exa/online.ts]() |
| **CrowdStrike** | AIDR (AI Detection & Response) | `plugins/crowdstrike-aidr/guardChatCompletion.ts` [plugins/crowdstrike-aidr/guardChatCompletion.ts]() |
| **Palo Alto** | Prisma AIRS Interception | `plugins/panw-prisma-airs/intercept.ts` [plugins/panw-prisma-airs/intercept.ts]() |
| **F5** | Safety Scanning | `plugins/f5-guardrails/scan.ts` [plugins/f5-guardrails/scan.ts]() |
| **Mistral** | Content Moderation | `plugins/mistral/index.ts` [plugins/mistral/index.ts]() |
| **WalledAI** | Safety Guardrails | `plugins/walledai/walledai.test.ts` [plugins/walledai/walledai.test.ts]() |
| **Javelin** | Security Gateway | `plugins/README.md` [plugins/README.md]() |
| **Lasso** | Security Guardrails | `plugins/README.md` [plugins/README.md]() |
| **Sydelabs** | Risk Assessment | `plugins/README.md` [plugins/README.md]() |

Sources: [plugins/README.md](), [plugins/acuvity/scan.ts](), [plugins/patronus/pii.ts](), [plugins/azure/contentSafety.ts](), [plugins/mistral/index.ts]().

---

# Page: Writing a Custom Plugin

# Writing a Custom Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)
- [plugins/default/alllowercase.ts](plugins/default/alllowercase.ts)
- [plugins/default/alluppercase.ts](plugins/default/alluppercase.ts)
- [plugins/default/contains.ts](plugins/default/contains.ts)
- [plugins/default/default.test.ts](plugins/default/default.test.ts)
- [plugins/default/endsWith.ts](plugins/default/endsWith.ts)
- [plugins/default/jsonKeys.ts](plugins/default/jsonKeys.ts)
- [plugins/default/manifest.json](plugins/default/manifest.json)
- [plugins/default/modelRules.ts](plugins/default/modelRules.ts)
- [plugins/default/modelWhitelist.ts](plugins/default/modelWhitelist.ts)
- [plugins/default/notNull.ts](plugins/default/notNull.ts)
- [plugins/default/requiredMetadataKeys.ts](plugins/default/requiredMetadataKeys.ts)
- [plugins/default/webhook.ts](plugins/default/webhook.ts)
- [plugins/index.ts](plugins/index.ts)
- [plugins/types.ts](plugins/types.ts)
- [plugins/utils.ts](plugins/utils.ts)
- [src/middlewares/hooks/index.ts](src/middlewares/hooks/index.ts)
- [src/middlewares/hooks/types.ts](src/middlewares/hooks/types.ts)
- [start-test.js](start-test.js)

</details>



Portkey AI Gateway features a pluggable architecture that allows developers to intercept and modify requests and responses using **Guardrails** and **Mutators**. This guide provides a technical walkthrough for implementing a custom plugin, from directory structure to testing.

## Plugin Architecture Overview

Plugins are executed by the `HooksManager` [src/middlewares/hooks/index.ts:202-202]() within a `HookSpan` [src/middlewares/hooks/index.ts:18-18](). They operate on two primary lifecycle events defined by `HookEventType`:
1.  **`beforeRequestHook`**: Executed after the gateway receives the request but before it is sent to the provider [plugins/types.ts:22-22]().
2.  **`afterRequestHook`**: Executed after the provider returns a response but before it is sent back to the client [plugins/types.ts:22-22]().

### Data Flow and Entity Mapping

The following diagram illustrates how high-level plugin concepts map to specific code entities and interfaces.

**Diagram: Plugin Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Definition"]
        B["Plugin Logic"]
        C["Plugin Settings"]
        D["Plugin Context"]
    end

    subgraph "Code Entity Space"
        A --> E["manifest.json"]
        B --> F["PluginHandler (Function)"]
        C --> G["PluginParameters (Interface)"]
        D --> H["PluginContext (Interface)"]
    end

    F -- "implements" --> I["plugins/types.ts"]
    G -- "defines" --> I
    H -- "defines" --> I
    E -- "describes" --> J["plugins/default/manifest.json"]
```
Sources: [plugins/types.ts:1-34](), [plugins/default/manifest.json:1-45]()

---

## Step 1: Folder Structure

All plugins reside in the `plugins/` directory. If you are creating a collection of related plugins (e.g., for a specific third-party provider), create a new subfolder. For general-purpose plugins, use the `plugins/default/` directory [plugins/index.ts:71-94]().

**Required Files:**
- `manifest.json`: Metadata and configuration schema [plugins/default/manifest.json:1-1]().
- `[pluginName].ts`: The actual implementation [plugins/default/modelWhitelist.ts:1-1]().
- `[pluginName].test.ts`: Jest tests [plugins/default/default.test.ts:1-1]().

---

## Step 2: Defining the Manifest

The `manifest.json` file describes the plugin's capabilities to the Gateway and the Portkey UI. It defines the parameters the plugin accepts using JSON Schema.

**Key Fields in `manifest.json`:**
- `id`: Unique identifier for the plugin group [plugins/default/manifest.json:2-2]().
- `functions`: An array of plugin definitions [plugins/default/manifest.json:6-6]().
    - `type`: Either `guardrail` (returns a verdict) or `mutator` (modifies data) [src/middlewares/hooks/types.ts:112-115]().
    - `supportedHooks`: Array containing `beforeRequestHook` and/or `afterRequestHook` [plugins/default/manifest.json:11-11]().
    - `parameters`: JSON Schema defining the input configuration [plugins/default/manifest.json:18-44]().

Sources: [plugins/default/manifest.json:1-159](), [src/middlewares/hooks/types.ts:112-115]()

---

## Step 3: Implementing the PluginHandler

A plugin must export a `handler` function that implements the `PluginHandler` interface [plugins/types.ts:24-33]().

### Interface Definitions

| Type | Description |
| :--- | :--- |
| `PluginContext` | Contains `request` and `response` objects, `provider` info, and `metadata` [plugins/types.ts:1-6](). |
| `PluginParameters` | The configuration values passed via the Gateway config, matching the manifest schema [plugins/types.ts:8-11](). |
| `HookEventType` | Indicates if the hook is running before or after the provider request [plugins/types.ts:22-22](). |
| `PluginHandlerResponse` | The return object containing `verdict`, `error`, and optional `transformedData` [plugins/types.ts:13-20](). |

### Implementation Example: Model Whitelist

The `modelWhitelist` plugin demonstrates how to access the request body and return a verdict based on configuration.

**Logic Flow:**
1.  Extract the requested model from `context.request.json.model` [plugins/default/modelWhitelist.ts:20-20]().
2.  Compare it against the `modelList` provided in `parameters.models` [plugins/default/modelWhitelist.ts:18-30]().
3.  Return a `verdict` (boolean) and an `explanation` in the `data` object [plugins/default/modelWhitelist.ts:31-56]().

Sources: [plugins/types.ts:1-34](), [plugins/default/modelWhitelist.ts:1-58]()

---

## Step 4: Interacting with Content

Plugins often need to read or modify the text content of a request (prompt/messages) or response (choices). Use the provided utility functions in `plugins/utils.ts`.

- **`getText(context, eventType)`**: Concatenates all text parts from the current context [plugins/utils.ts:45-52]().
- **`getCurrentContentPart(context, eventType)`**: Retrieves the raw JSON content and a text array [plugins/utils.ts:60-76]().
- **`setCurrentContentPart(context, eventType, transformedData, textArray)`**: Updates the content in the `transformedData` object, which the Gateway uses to update the request/response stream [plugins/utils.ts:127-146]().

**Diagram: Data Transformation Pipeline**
```mermaid
sequenceDiagram
    participant H as "HooksManager"
    participant P as "PluginHandler"
    participant U as "plugins/utils.ts"

    H->>P: Call handler(context, params, eventType)
    P->>U: getText(context, eventType)
    U-->>P: Returns "Hello World"
    Note over P: Logic: Uppercase Text
    P->>U: setCurrentContentPart(context, eventType, transformedData, ["HELLO WORLD"])
    U-->>P: Updates transformedData.request.json
    P-->>H: Return { transformed: true, transformedData }
```
Sources: [plugins/utils.ts:45-209](), [plugins/types.ts:13-33](), [src/middlewares/hooks/index.ts:202-202]()

---

## Step 5: Integration and Building

After writing your plugin, you must register it in the main registry.

1.  **Register Plugin**: Add your handler to the `plugins` object in `plugins/index.ts` [plugins/index.ts:71-162]().
2.  **Format Code**: The project uses Husky to enforce formatting. Run `npm run format` to comply with the project's Prettier settings before committing [.husky/pre-commit:1-1]().
3.  **Build**: If using the gateway in a production environment that requires pre-compiled plugins, run the build command to generate necessary assets.

Sources: [plugins/index.ts:1-163](), [.husky/pre-commit:1-1]()

---

## Step 6: Testing with Jest

Tests should be co-located with the plugin or placed in `plugins/default/default.test.ts`. Use the `PluginContext` and `PluginParameters` mocks to simulate Gateway behavior.

**Testing Checklist:**
- Test `verdict: true` for valid inputs [plugins/default/default.test.ts:31-42]().
- Test `verdict: false` for invalid inputs [plugins/default/default.test.ts:44-55]().
- Test error handling for missing parameters or malformed context [plugins/default/default.test.ts:122-132]().
- If the plugin transforms data, verify `transformedData` matches expected output [plugins/default/default.test.ts:160-186]().

**Example Test Structure:**
The `regexMatch` test uses a `mockContext` and `mockEventType` to verify the `regexMatchHandler` returns the correct `verdict` and `explanation` [plugins/default/default.test.ts:22-42]().

Sources: [plugins/default/default.test.ts:1-158](), [plugins/types.ts:1-11]()

---

# Page: Observability & APM

# Observability & APM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [conf.example.json](conf.example.json)
- [conf.json](conf.json)
- [src/handlers/services/cacheService.ts](src/handlers/services/cacheService.ts)
- [src/handlers/services/hooksService.ts](src/handlers/services/hooksService.ts)
- [src/handlers/services/logsService.ts](src/handlers/services/logsService.ts)
- [src/handlers/services/preRequestValidatorService.ts](src/handlers/services/preRequestValidatorService.ts)
- [src/handlers/services/providerContext.ts](src/handlers/services/providerContext.ts)
- [src/handlers/services/requestContext.ts](src/handlers/services/requestContext.ts)
- [src/handlers/services/responseService.ts](src/handlers/services/responseService.ts)
- [src/middlewares/adminAuth/index.ts](src/middlewares/adminAuth/index.ts)
- [src/middlewares/cache/index.ts](src/middlewares/cache/index.ts)
- [src/middlewares/log/index.ts](src/middlewares/log/index.ts)
- [src/public/index.html](src/public/index.html)
- [src/start-server.ts](src/start-server.ts)

</details>



Portkey AI Gateway provides a comprehensive observability stack designed for high-throughput AI workloads. It features a multi-layered telemetry pipeline that captures request/response metadata, emits real-time logs via Server-Sent Events (SSE), and integrates with industry-standard APM tools like Prometheus and Loki.

The system is centered around the `LogsService`, which acts as the primary engine for capturing and formatting telemetry data before it is dispatched to various sinks.

## System Architecture

The observability pipeline is integrated directly into the gateway's request-response lifecycle via middleware and dedicated services.

### Telemetry Flow Diagram
This diagram illustrates how telemetry data flows from the `RequestContext` through the `LogsService` and into various observability backends.

```mermaid
graph TD
    subgraph "Request Lifecycle"
        A["honoContext"] -- "1. Init" --> B["RequestContext"]
        B -- "2. Execute" --> C["ResponseService"]
        C -- "3. Capture" --> D["LogsService"]
    end

    subgraph "Telemetry Pipeline"
        D -- "4. Build Log" --> E["LogObjectBuilder"]
        E -- "5. Emit" --> F["logHandler"]
    end

    subgraph "Observability Sinks"
        F -- "SSE Stream" --> G["/log/stream"]
        F -- "APM Integration" --> H["Prometheus / Loki"]
        D -- "Tracing" --> I["otlpSpanObject"]
    end

    style D stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [src/handlers/services/logsService.ts:94-213](), [src/middlewares/log/index.ts:149-166](), [src/handlers/services/requestContext.ts:22-37](), [src/handlers/services/responseService.ts:25-71]()

### Code Entity Association
The following diagram maps high-level observability concepts to the specific classes and functions in the codebase.

```mermaid
classDiagram
    class "Log Pipeline" {
        +logHandler()
        +processLog()
        +broadcastLog()
    }
    class "Data Aggregators" {
        +LogsService
        +LogObjectBuilder
        +RequestContext
    }
    class "Transport" {
        +log_stream["/log/stream"]
        +streamSSE()
        +sendWithTimeout()
    }

    "Log Pipeline" ..> "Data Aggregators" : Uses
    "Transport" ..> "Log Pipeline" : Consumes logs from
    "Data Aggregators" ..> "RequestContext" : Extracts metadata
```
**Sources:** [src/middlewares/log/index.ts:4-147](), [src/handlers/services/logsService.ts:94-215](), [src/start-server.ts:89-152]()

## Core Components

### LogsService & Telemetry Pipeline
The `LogsService` is responsible for aggregating data from the `RequestContext` and `ProviderContext`. It constructs a comprehensive `LogObject` that includes the original request, transformed provider request, response metadata, and execution timing [src/handlers/services/logsService.ts:165-204]().

- **LogObjectBuilder**: A utility class used to incrementally build log data throughout the request lifecycle, ensuring that metadata is captured even if parts of the request fail [src/handlers/services/logsService.ts:215-237]().
- **OTLP Span Emission**: Supports generating spans for tool execution and internal operations, adhering to OpenTelemetry standards via the `otlpSpanObject` interface [src/handlers/services/logsService.ts:64-92](), [src/handlers/services/logsService.ts:97-163]().

### Real-Time Log Streaming
The gateway includes a built-in log streaming capability via the `logHandler` middleware. It captures request/response metadata and broadcasts it to connected clients via SSE [src/middlewares/log/index.ts:80-110]().

- **SSE Dashboard**: The `/log/stream` endpoint, defined in the Node.js server entry point, allows developers to view live traffic logs [src/start-server.ts:89-152]().
- **Broadcast Pipeline**: Uses `broadcastLog` to send updates in parallel to all active SSE clients stored in the `logClients` Map [src/middlewares/log/index.ts:8-16]().
- **Safety Limits**: Large responses are truncated to `MAX_RESPONSE_LENGTH` (100,000 characters) to prevent memory exhaustion and SSE buffer overflows [src/middlewares/log/index.ts:5-6]().
- **Admin Security**: Access to the log stream and the local UI requires an `admin_token` configured in `conf.json` [src/start-server.ts:49-56](), [src/middlewares/adminAuth/index.ts:8-20]().

### Metrics & Tracing
The gateway supports external observability backends through environment-variable-driven configurations.

- **Prometheus**: Exports request counts, latency, and error rates using standard metric keys.
- **Loki**: Supports structured log ingestion for deep debugging and historical log analysis.
- **OTLP**: Emits traces (spans) for complex operations like tool calls, providing visibility into the internal "thought process" of the gateway [src/handlers/services/logsService.ts:64-92]().

## Integration Summary

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Log Capture** | `logHandler` | Middleware that triggers `processLog` after request completion [src/middlewares/log/index.ts:149-166](). |
| **Data Aggregation** | `LogsService` | Service that creates `LogObject` from `RequestContext` [src/handlers/services/logsService.ts:94-95](). |
| **Real-time API** | `/log/stream` | SSE endpoint for live log consumption [src/start-server.ts:89](). |
| **Trace Format** | `otlpSpanObject` | Interface for OTLP-compliant span data [src/handlers/services/logsService.ts:64-92](). |
| **Response Headers** | `ResponseService` | Appends `trace-id` and `retry-attempt-count` to headers [src/handlers/services/responseService.ts:109-116](). |
| **Security** | `adminAuthMiddleware` | Protects observability endpoints via token or session [src/middlewares/adminAuth/index.ts:80-107](). |

## Detailed Sub-Pages

For more technical details on specific observability features, refer to the following child pages:

### [Real-Time Log Streaming](#5.1)
Covers the implementation of the SSE pipeline, including `addLogClient`, `removeLogClient`, heartbeat mechanisms, and how the gateway prunes dead connections to maintain performance. For details, see [Real-Time Log Streaming](#5.1).

### [Metrics & Tracing Integrations](#5.2)
Detailed reference for configuring Loki and Prometheus, the structure of OTLP spans emitted by the gateway, and the `METRICS_KEYS` used for monitoring. For details, see [Metrics & Tracing Integrations](#5.2).

---
**Sources:** [src/middlewares/log/index.ts:1-167](), [src/handlers/services/logsService.ts:1-213](), [src/start-server.ts:1-216](), [src/handlers/services/responseService.ts:99-134](), [src/middlewares/adminAuth/index.ts:1-162]()

---

# Page: Real-Time Log Streaming

# Real-Time Log Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [conf.example.json](conf.example.json)
- [conf.json](conf.json)
- [src/handlers/services/cacheService.ts](src/handlers/services/cacheService.ts)
- [src/handlers/services/hooksService.ts](src/handlers/services/hooksService.ts)
- [src/handlers/services/logsService.ts](src/handlers/services/logsService.ts)
- [src/handlers/services/preRequestValidatorService.ts](src/handlers/services/preRequestValidatorService.ts)
- [src/handlers/services/providerContext.ts](src/handlers/services/providerContext.ts)
- [src/handlers/services/requestContext.ts](src/handlers/services/requestContext.ts)
- [src/handlers/services/responseService.ts](src/handlers/services/responseService.ts)
- [src/middlewares/adminAuth/index.ts](src/middlewares/adminAuth/index.ts)
- [src/middlewares/cache/index.ts](src/middlewares/cache/index.ts)
- [src/middlewares/log/index.ts](src/middlewares/log/index.ts)
- [src/public/index.html](src/public/index.html)
- [src/start-server.ts](src/start-server.ts)

</details>



The Portkey AI Gateway provides a built-in real-time observability pipeline that captures request and response metadata and streams it to connected clients via Server-Sent Events (SSE). This system allows developers to monitor gateway traffic in real-time through the built-in dashboard or custom listeners.

## Architecture Overview

The log streaming pipeline consists of three main stages:
1.  **Capture**: The `logHandler` middleware intercepts the Hono request/response cycle to extract metadata [src/middlewares/log/index.ts:149-166]().
2.  **Processing**: The `processLog` function normalizes the data, truncates large payloads, and handles asynchronous execution based on the runtime environment (Node.js vs. Cloudflare Workers) [src/middlewares/log/index.ts:112-147]().
3.  **Broadcasting**: The `broadcastLog` function pushes the processed JSON payload to all active SSE clients registered via the `/log/stream` endpoint [src/middlewares/log/index.ts:80-110]().

### Log Streaming Data Flow

The following diagram illustrates the flow from an incoming LLM request to a real-time log update on a dashboard.

**Log Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Request Lifecycle"
        A["Incoming Request"] --> B["logHandler (Middleware)"]
        B --> C["next()"]
        C --> D["Provider Response"]
        D --> E["processLog()"]
    end

    subgraph "Processing & Storage"
        E --> F{"Is Stream?"}
        F -- "Yes" --> G["Set placeholder message"]
        F -- "No" --> H["Clone Response & Parse JSON"]
        H --> I["MAX_RESPONSE_LENGTH Truncation"]
    end

    subgraph "Broadcasting Pipeline"
        I --> J["broadcastLog()"]
        J --> K["logClients (Map)"]
        K --> L["client.sendLog()"]
        L --> M["/log/stream (SSE Endpoint)"]
    end

    style B stroke-width:2px
    style E stroke-width:2px
    style J stroke-width:2px
    style M stroke-width:2px
```
Sources: [src/middlewares/log/index.ts:1-167](), [src/start-server.ts:89-152]()

## Middleware Implementation

### The logHandler
The `logHandler` is a Hono middleware that initializes the logging context for every request. It injects `addLogClient` and `removeLogClient` into the Hono context `c` so that the SSE endpoint can manage the client registry [src/middlewares/log/index.ts:151-152]().

The actual processing of the log happens after the response is generated. The middleware uses environment-specific background execution:
*   **Cloudflare Workers (`workerd`)**: Uses `c.executionCtx.waitUntil()` to ensure the log is processed even after the response is sent [src/middlewares/log/index.ts:160-161]().
*   **Node.js/Bun/Deno**: Executes `processLog` as a promise that resolves independently of the main response flow [src/middlewares/log/index.ts:162-164]().

### Data Sanitization and Truncation
Before broadcasting, the gateway sanitizes sensitive information:
*   **Headers**: The `sanitizeHeaders` function replaces all header values with `[REDACTED]` [src/middlewares/log/index.ts:18-19]().
*   **Provider Options**: Only specific keys like `provider`, `overrideParams`, `retry`, `cache`, `requestURL`, and `rubeusURL` are allowed; others are redacted [src/middlewares/log/index.ts:21-38]().

To prevent memory issues and SSE buffer overflows, the gateway enforces a `MAX_RESPONSE_LENGTH` of 100,000 characters [src/middlewares/log/index.ts:5](). If a response exceeds this limit, it is truncated in `processLog` [src/middlewares/log/index.ts:127-132]().

Sources: [src/middlewares/log/index.ts:4-147]()

## The SSE Endpoint (`/log/stream`)

The streaming endpoint is defined in the server entry point and utilizes Hono's `streamSSE` utility [src/start-server.ts:89-152](). It is protected by `adminAuthMiddleware` [src/start-server.ts:89]().

### Connection Lifecycle
When a client connects to `/log/stream`:
1.  **Registration**: A unique `clientId` is generated using `Date.now()`, and a client object containing a `sendLog` method is added to the `logClients` Map [src/start-server.ts:90, 100-105]().
2.  **Heartbeat**: A 10-second interval is established to send a `heartbeat` event with `pulse` data. This keeps the connection alive [src/start-server.ts:120-135]().
3.  **Timeout Protection**: All SSE writes (logs and heartbeats) are wrapped in `sendWithTimeout` (default 200ms) to prevent a slow client from blocking the gateway's event loop [src/start-server.ts:78-87, 102]().
4.  **Pruning**: If a write fails or the client sends an `abort` signal, the `removeLogClient` function is called to clean up the registry [src/start-server.ts:108-111, 133, 148]().

**Client Management Sequence**
```mermaid
sequenceDiagram
    participant C as Client (Dashboard)
    participant S as /log/stream (start-server.ts)
    participant M as logClients (Map)
    participant B as broadcastLog (log/index.ts)

    C->>S: GET /log/stream
    S->>M: addLogClient(clientId, client)
    S-->>C: event: connected
    
    loop Every 10s (heartbeatInterval)
        S->>C: event: heartbeat (pulse)
    end

    Note over B, M: New LLM Request Completes
    B->>M: Iterate logClients.entries()
    M->>C: client.sendLog(message)
    
    C--xS: Disconnect (Abort)
    S->>M: removeLogClient(clientId)
```
Sources: [src/start-server.ts:78-152](), [src/middlewares/log/index.ts:7-16]()

## Implementation Details

| Component | Entity in Code | Description |
| :--- | :--- | :--- |
| **Storage** | `logClients` | A `Map<string \| number, any>` storing active SSE stream controllers [src/middlewares/log/index.ts:8](). |
| **Truncation** | `MAX_RESPONSE_LENGTH` | Constant set to 100,000 to limit log size [src/middlewares/log/index.ts:5](). |
| **Keep-Alive** | `heartbeatInterval` | 10,000ms interval for sending SSE pulse [src/start-server.ts:120-135](). |
| **Write Safety** | `sendWithTimeout` | Race condition helper that rejects after 200ms to drop slow clients [src/start-server.ts:78-87](). |
| **Parallelism** | `Promise.all` | Used in `broadcastLog` to push to all clients simultaneously [src/middlewares/log/index.ts:90-104](). |

### Client Pruning Logic
The `broadcastLog` function maintains a `deadClients` array [src/middlewares/log/index.ts:87](). During the parallel broadcast, if `client.sendLog(message)` fails or hits its internal 1000ms timeout [src/middlewares/log/index.ts:95-97](), the client ID is added to `deadClients`. These IDs are removed from the registry immediately after the broadcast loop finishes [src/middlewares/log/index.ts:107-109](). This ensures the system does not leak memory for disconnected browser tabs.

Sources: [src/middlewares/log/index.ts:80-110](), [src/start-server.ts:78-87]()

---

# Page: Metrics & Tracing Integrations

# Metrics & Tracing Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [conf.example.json](conf.example.json)
- [conf.json](conf.json)
- [src/handlers/services/cacheService.ts](src/handlers/services/cacheService.ts)
- [src/handlers/services/hooksService.ts](src/handlers/services/hooksService.ts)
- [src/handlers/services/logsService.ts](src/handlers/services/logsService.ts)
- [src/handlers/services/preRequestValidatorService.ts](src/handlers/services/preRequestValidatorService.ts)
- [src/handlers/services/providerContext.ts](src/handlers/services/providerContext.ts)
- [src/handlers/services/requestContext.ts](src/handlers/services/requestContext.ts)
- [src/handlers/services/responseService.ts](src/handlers/services/responseService.ts)
- [src/middlewares/adminAuth/index.ts](src/middlewares/adminAuth/index.ts)
- [src/middlewares/cache/index.ts](src/middlewares/cache/index.ts)
- [src/middlewares/log/index.ts](src/middlewares/log/index.ts)
- [src/public/index.html](src/public/index.html)
- [src/start-server.ts](src/start-server.ts)

</details>



Portkey AI Gateway provides a robust observability pipeline designed to export request metadata, performance metrics, and distributed traces to external backends. This system is primarily driven by the `LogsService`, which aggregates data from the `RequestContext`, `ProviderContext`, and `HooksService` to generate structured logs and OTLP-compliant spans.

## Telemetry Data Flow

The gateway captures telemetry at multiple stages of the request lifecycle. The `LogsService` acts as the central orchestrator for preparing these data objects before they are dispatched to observability providers like Prometheus, Loki, or OTLP collectors.

### Log & Span Generation Process

1.  **Context Aggregation**: During request execution, `RequestContext` [src/handlers/services/requestContext.ts:16-37]() and `ProviderContext` [src/handlers/services/providerContext.ts:13-18]() collect environment variables, provider-specific configurations, and request parameters.
2.  **Span Initialization**: The `HooksService` tracks the execution of guardrails and plugins, providing a `hookSpanId` for correlation [src/handlers/services/logsService.ts:60]().
3.  **Object Construction**: `LogsService` uses the `LogObjectBuilder` [src/handlers/services/logsService.ts:215-237]() to assemble a comprehensive `LogObject`.
4.  **Trace Emission**: The service generates `otlpSpanObject` [src/handlers/services/logsService.ts:64-92]() entries, including specialized spans for tool calls via `createExecuteToolSpan` [src/handlers/services/logsService.ts:97-163]().
5.  **Real-time Streaming**: For local debugging and the gateway UI, the `logHandler` middleware [src/middlewares/log/index.ts:149-166]() broadcasts sanitized logs to connected clients via Server-Sent Events (SSE) [src/middlewares/log/index.ts:80-110]().

### Code Entity Mapping: Telemetry Pipeline
The following diagram maps the logical telemetry flow to the specific classes and methods responsible for data collection and formatting.

"Telemetry Pipeline Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming Request"]
        B["Provider Interaction"]
        C["Observability Export"]
    end

    subgraph "Code Entity Space"
        A --> RC["RequestContext (src/handlers/services/requestContext.ts)"]
        RC --> LS["LogsService (src/handlers/services/logsService.ts)"]
        B --> PC["ProviderContext (src/handlers/services/providerContext.ts)"]
        PC --> LS
        LS --> LOB["LogObjectBuilder (src/handlers/services/logsService.ts)"]
        LOB --> OTLP["otlpSpanObject (src/handlers/services/logsService.ts)"]
        LS --> LH["logHandler (src/middlewares/log/index.ts)"]
        LH --> BL["broadcastLog (src/middlewares/log/index.ts)"]
    end
```
Sources: [src/handlers/services/logsService.ts:64-92](), [src/handlers/services/requestContext.ts:16-37](), [src/handlers/services/providerContext.ts:13-18](), [src/middlewares/log/index.ts:80-166]()

---

## OTLP Tracing & Span Format

The Gateway emits traces in the OpenTelemetry Protocol (OTLP) format. This allows integration with backends like Jaeger, Honeycomb, or Grafana Tempo.

### Span Structure
The `otlpSpanObject` interface [src/handlers/services/logsService.ts:64-92]() defines the structure for spans:
*   **Trace/Span IDs**: Uses standard `traceId` and `spanId` for distributed tracing [src/handlers/services/logsService.ts:66-67]().
*   **Attributes**: Key-value pairs following GenAI semantic conventions (e.g., `gen_ai.operation.name`) [src/handlers/services/logsService.ts:118-124]().
*   **Events**: Used to log specific points in time, such as `gen_ai.tool.input` and `gen_ai.tool.output` [src/handlers/services/logsService.ts:138-161]().

### Tool Call Tracing
When a model executes a tool, the `createExecuteToolSpan` function [src/handlers/services/logsService.ts:97-163]() generates a child span with `SPAN_KIND_INTERNAL`. It captures:
*   **Tool Name**: Extracted from `toolCall.function.name` [src/handlers/services/logsService.ts:126-130]().
*   **Inputs/Outputs**: Serialized arguments and return values mapped to span events [src/handlers/services/logsService.ts:141-160]().

Sources: [src/handlers/services/logsService.ts:64-163]()

---

## Metrics & Logger Implementation

### Prometheus & Loki
The gateway supports exporting metrics (like request latency) and logs. 
*   **Loki Integration**: Log data is structured using the `LogObjectSchema` [src/handlers/services/logsService.ts:9-34]() which includes metadata required for ingestion.
*   **Sanitization**: Before logs are broadcast or stored, sensitive data is removed via `sanitizeRequestOption` [src/middlewares/log/index.ts:40-78](), which redacts headers [src/middlewares/log/index.ts:18-19]() and non-whitelisted provider options [src/middlewares/log/index.ts:30-38]().
*   **Cache Observability**: The `CACHE_STATUS` constants are used to track cache performance [src/middlewares/cache/index.ts:5-12]().

### Response Headers for Observability
The `ResponseService` injects observability metadata into the final response headers via `updateHeaders` [src/handlers/services/responseService.ts:99-134]():
*   `x-portkey-trace-id`: The unique trace ID for the request [src/handlers/services/responseService.ts:110-112]().
*   `x-portkey-cache-status`: Indicates if the response was a hit or miss [src/handlers/services/responseService.ts:118-120]().
*   `x-portkey-retry-attempt-count`: The number of retries attempted [src/handlers/services/responseService.ts:114-116]().

Sources: [src/handlers/services/logsService.ts:27-33](), [src/handlers/services/responseService.ts:99-134](), [src/middlewares/log/index.ts:18-78](), [src/middlewares/cache/index.ts:5-12]()

---

## Configuration & External Backends

External observability backends are typically configured via environment variables. The gateway's telemetry can be integrated into various agent frameworks.

### Log Streaming Endpoint
For real-time monitoring, the gateway provides an authenticated SSE endpoint at `/log/stream` [src/start-server.ts:89-152](). 
*   **Heartbeat**: A pulse is sent every 10 seconds to keep connections alive [src/start-server.ts:120-135]().
*   **Pruning**: Dead clients are automatically removed from the `logClients` map [src/middlewares/log/index.ts:87-110]().

### Data Flow: Request to Log Object
The following diagram illustrates how raw request data is transformed into a structured `LogObject` for external consumption.

"Log Object Construction Data Flow"
```mermaid
graph LR
    subgraph "Input Data"
        R["Raw Request Body"]
        H["Request Headers"]
    end

    subgraph "Processing"
        RC["RequestContext (src/handlers/services/requestContext.ts)"]
        LS["LogsService (src/handlers/services/logsService.ts)"]
        LH["logHandler (src/middlewares/log/index.ts)"]
    end

    subgraph "Storage/Stream"
        LO["LogObject (src/handlers/services/logsService.ts)"]
        SSE["/log/stream (src/start-server.ts)"]
    end

    R --> RC
    H --> RC
    RC --> LS
    LS --> LH
    LH --> LO
    LO --> SSE
```
Sources: [src/handlers/services/logsService.ts:36-62](), [src/handlers/services/requestContext.ts:16-37](), [src/start-server.ts:89-152]()

---

## Log Object Reference

The `LogObject` [src/handlers/services/logsService.ts:36-62]() is the primary data structure for all gateway telemetry.

| Property | Type | Description |
| :--- | :--- | :--- |
| `providerOptions` | `Object` | Includes `requestURL`, `rubeusURL`, and provider-specific metadata [src/handlers/services/logsService.ts:37-41](). |
| `transformedRequest` | `Object` | The body and headers sent to the provider after transformation [src/handlers/services/logsService.ts:42-45](). |
| `originalResponse` | `Object` | The raw JSON response received from the provider [src/handlers/services/logsService.ts:50-52](). |
| `executionTime` | `number` | Total time taken for the request in milliseconds [src/handlers/services/logsService.ts:61](). |
| `cacheStatus` | `string` | Status of the cache for this specific request [src/handlers/services/logsService.ts:55](). |
| `hookSpanId` | `string` | Reference to the span tracking guardrail execution [src/handlers/services/logsService.ts:60](). |

Sources: [src/handlers/services/logsService.ts:36-62]()

---

# Page: Testing & Development

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/workflows/check_code_formatting.yml](.github/workflows/check_code_formatting.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.prettierignore](.prettierignore)
- [.prettierrc](.prettierrc)
- [src/tests/common.test.ts](src/tests/common.test.ts)
- [src/tests/resources/constants.ts](src/tests/resources/constants.ts)
- [src/tests/resources/requestTemplates.ts](src/tests/resources/requestTemplates.ts)
- [src/tests/resources/utils.ts](src/tests/resources/utils.ts)
- [src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts](src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts)

</details>



The Portkey AI Gateway infrastructure is designed to ensure high reliability across 45+ providers. The testing suite encompasses unit tests for internal logic, integration tests for provider endpoints, and a comprehensive set of "cookbooks" that serve as both documentation and functional verification for complex orchestration patterns.

## Development Workflow & CI/CD

Development follows a structured process where changes are validated through automated pipelines and local formatting checks. The gateway uses [Hono](https://hono.dev/) as its web framework, and the test suite is built on [Jest](https://jestjs.io/).

### GitHub Actions Pipeline
The CI/CD pipeline, defined in `run_tests.yml`, automates the verification of pull requests. It performs the following steps:
1. **Trigger**: Initiated by a "run tests" comment on a Pull Request `[.github/workflows/run_tests.yml:9-9]()`.
2. **Environment Setup**: Installs dependencies and builds the project `[.github/workflows/run_tests.yml:18-22]()`.
3. **Gateway Launch**: Starts the server in the background using `build/start-server.js` and waits for the health check at `http://localhost:8787` to return a success status `[.github/workflows/run_tests.yml:28-32]()`.
4. **Execution**: Runs the test suite via `npm run test:gateway` `[.github/workflows/run_tests.yml:34-34]()`.
5. **Reporting**: Uses `github-script` to create a Check Run on the PR with the test outcome `[.github/workflows/run_tests.yml:36-65]()`.

### Formatting & Pre-commit Hooks
To maintain code quality, the project uses [Prettier](https://prettier.io/).
*   **Prettier**: Configuration is managed via `.prettierrc` `[.prettierrc:1-10]()`, with exclusions defined in `.prettierignore` `[.prettierignore:1-6]()`.
*   **CI Check**: A dedicated workflow `check_code_formatting.yml` ensures all PRs adhere to the style guide by running `npm run format:check` `[.github/workflows/check_code_formatting.yml:24-25]()`.
*   **Git History**: Large-scale formatting changes are excluded from `git blame` via `.git-blame-ignore-revs` `[.git-blame-ignore-revs:1-2]()`.

**Sources:** `[.github/workflows/run_tests.yml:1-76]()`, `[.github/workflows/check_code_formatting.yml:1-26]()`, `[.prettierrc:1-11]()`, `[.prettierignore:1-6]()`, `[.git-blame-ignore-revs:1-2]()`

---

## Test Infrastructure Overview

The testing suite is split between core logic validation and provider-specific integration checks.

### Request Templates
To maintain consistency across tests, the gateway uses a central repository of request templates in `src/tests/resources/requestTemplates.ts`. These templates provide standard payloads for different LLM tasks.
*   **`getChatCompleteWithMessageStringRequest`**: Generates a standard OpenAI-compatible chat completion body with string content `[src/tests/resources/requestTemplates.ts:49-54]()`.
*   **`getChatCompleteWithMessageContentArraysRequest`**: Generates a body using the multi-modal array format for message content `[src/tests/resources/requestTemplates.ts:24-31]()`.

### Integration Test Logic
The gateway runs integration tests by iterating through supported providers and executing route-specific tests if the provider supports that capability (e.g., `chatComplete`).

| Component | Responsibility | Source Reference |
| :--- | :--- | :--- |
| **`common.test.ts`** | Main entry point that loops through `testVariables` and triggers provider tests. | `[src/tests/common.test.ts:5-18]()` |
| **`chatCompletion.ts`** | Contains the actual `fetch` logic to `CHAT_COMPLETIONS_ENDPOINT`. | `[src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:10-40]()` |
| **`utils.ts`** | Helper functions to generate `x-portkey-provider` and `Authorization` headers. | `[src/tests/resources/utils.ts:1-11]()` |
| **`constants.ts`** | Defines the local base URL and endpoint paths for testing. | `[src/tests/resources/constants.ts:1-3]()` |

### System Connectivity Diagram
This diagram illustrates how the test runner interacts with the Gateway server and external Provider APIs.

```mermaid
graph TD
    subgraph "TestRunner_Jest"
        ["common.test.ts"] --> ["chatCompletion.ts"]
        ["chatCompletion.ts"] --> ["requestTemplates.ts"]
    end

    subgraph "GatewayServer_Hono"
        ["CHAT_COMPLETIONS_ENDPOINT"]
    end

    subgraph "External_Entities"
        ["Upstream_Provider_API"]
    end

    ["chatCompletion.ts"] -- "fetch()_with_x-portkey-provider" --> ["CHAT_COMPLETIONS_ENDPOINT"]
    ["CHAT_COMPLETIONS_ENDPOINT"] -- "Gateway_Internal_Logic" --> ["Upstream_Provider_API"]
    ["Upstream_Provider_API"] -- "JSON_Response" --> ["CHAT_COMPLETIONS_ENDPOINT"]
    ["CHAT_COMPLETIONS_ENDPOINT"] -- "Normalized_Response" --> ["chatCompletion.ts"]
    ["chatCompletion.ts"] -- "expect(res.status).toEqual(200)" --> ["common.test.ts"]
```
**Sources:** `[src/tests/common.test.ts:1-18]()`, `[src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:24-39]()`, `[src/tests/resources/constants.ts:1-2]()`

---

## Child Pages

For detailed documentation on specific areas of testing and development, refer to the following pages:

### [Unit & Integration Tests](#6.1)
Detailed breakdown of the `src/tests/` and `tests/` directories. This page covers:
*   How to run tests locally using `npm run test:gateway`.
*   The structure of `testVariables` for providing API keys during local development.
*   Plugin-specific testing for guardrails and mutators.
*   Configuration of Jest for the gateway environment.

### [Cookbook & Integration Examples](#6.2)
Overview of the `cookbook/` directory containing executable Jupyter notebooks and scripts. This page covers:
*   **Feature Guides**: Examples for Caching, Retries, and Fallbacks.
*   **Framework Integrations**: How to use Portkey with Vercel AI SDK, LangChain, and Phidata.
*   **Provider Examples**: Specific implementations for Bedrock, Vertex AI, and more.

---

## Code-to-System Mapping
This diagram maps the natural language concept of "Testing a Provider" to the specific code entities involved in the execution.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["'Test_Provider_Chat'"]
    end

    subgraph "Code_Entity_Space"
        TV["testVariables"]
        EP["CHAT_COMPLETIONS_ENDPOINT"]
        RT["getChatCompleteWithMessageStringRequest()"]
        EX["executeChatCompletionEndpointTests()"]
        CH["createDefaultHeaders()"]
    end

    ["'Test_Provider_Chat'"] --> TV
    TV -- "providerName" --> EX
    EX -- "body" --> RT
    EX -- "url" --> EP
    EX -- "headers" --> CH
```
**Sources:** `[src/tests/common.test.ts:5-7]()`, `[src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:10-13]()`, `[src/tests/resources/requestTemplates.ts:49-50]()`, `[src/tests/resources/utils.ts:1-11]()`

---

# Page: Unit & Integration Tests

# Unit & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [src/tests/common.test.ts](src/tests/common.test.ts)
- [src/tests/resources/constants.ts](src/tests/resources/constants.ts)
- [src/tests/resources/requestTemplates.ts](src/tests/resources/requestTemplates.ts)
- [src/tests/resources/utils.ts](src/tests/resources/utils.ts)
- [src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts](src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts)

</details>



The Portkey AI Gateway employs a comprehensive testing suite designed to validate provider integrations, request/response transformations, and core middleware logic. The testing infrastructure is primarily built using **Jest** and is structured to allow for both isolated unit tests and end-to-end integration tests against a running gateway instance.

## Test Structure & Organization

The testing logic is distributed across `src/tests/` and specific plugin directories. The suite is categorized into resource templates, route-specific test functions, and unit tests for core handler services.

### Request Templates
To ensure consistency across tests, the gateway uses a centralized repository of request payloads in `src/tests/resources/requestTemplates.ts` [src/tests/resources/requestTemplates.ts:1-54](). These templates define standard OpenAI-compatible structures that are used to verify if providers correctly handle different input formats.

| Template Function | Purpose |
| :--- | :--- |
| `getChatCompleteWithMessageContentArraysRequest` | Generates a request where `messages.content` is an array of objects (e.g., for vision or structured text) [src/tests/resources/requestTemplates.ts:24-31](). |
| `getChatCompleteWithMessageStringRequest` | Generates a standard request where `messages.content` is a simple string [src/tests/resources/requestTemplates.ts:49-54](). |

**Sources:** [src/tests/resources/requestTemplates.ts:1-54]()

### Integration Test Flow
The integration tests simulate real-world usage by sending HTTP requests to a local gateway instance. The `common.test.ts` file acts as a dynamic test runner that iterates through all providers defined in the `testVariables` resource [src/tests/common.test.ts:5-18]().

#### Data Flow: Integration Testing
The following diagram illustrates how a test case moves from a template to an execution against the Hono `app` instance.

**Test Execution Pipeline**
```mermaid
graph TD
    subgraph "Test Configuration Space"
        TV["testVariables.ts"]
        RT["requestTemplates.ts"]
    end

    subgraph "Execution Logic"
        CT["common.test.ts"]
        ECC["executeChatCompletionEndpointTests"]
    end

    subgraph "Code Entity Space"
        APP["app (src/index.ts)"]
        PV["Providers (src/providers/index.ts)"]
    end

    TV -->|"Provides API Keys/Models"| CT
    RT -->|"Provides JSON Payloads"| ECC
    CT -->|"Iterates Providers"| PV
    CT -->|"Calls"| ECC
    ECC -->|"fetch(CHAT_COMPLETIONS_ENDPOINT)"| APP
    APP -->|"Returns 200 OK"| ECC
```
**Sources:** [src/tests/common.test.ts:5-18](), [src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:23-39](), [src/tests/resources/constants.ts:1-3]()

## Core Handler Service Testing

Unit tests focus on the modular services under `src/handlers/services/` that manage the request lifecycle.

### Handler Service Architecture
The following diagram maps the relationships between the primary services that are subject to unit testing.

**Service Dependency Mapping**
```mermaid
graph TD
    subgraph "Service Layer"
        RC["RequestContext"]
        HS["HooksService"]
        CS["CacheService"]
        RS["ResponseService"]
        LS["LogsService"]
        PVS["PreRequestValidatorService"]
    end

    RC -->|"Provides Config/Params"| HS
    RC -->|"Provides CacheConfig"| CS
    HS -->|"Provides Hook Results"| CS
    HS -->|"Provides Sync Status"| RS
    RC -->|"Provides TraceID/Provider"| RS
    RC -->|"Context Data"| LS
```
**Sources:** [src/handlers/services/responseService.ts:25-29](), [src/handlers/services/cacheService.ts:16-20](), [src/handlers/services/hooksService.ts:7-13](), [src/handlers/services/logsService.ts:94-95]() (Note: Citations refer to typical service patterns in the gateway architecture).

### Key Service Responsibilities
*   **`RequestContext`**: Manages the state of a single request, including normalization of configurations and determining streaming status.
*   **`CacheService`**: Determines if an endpoint is cacheable and handles retrieval from the pluggable cache backend.
*   **`ResponseService`**: Handles the final mapping of provider responses, appending trace IDs and retry attempt counts.
*   **`LogsService`**: Constructs log objects for telemetry and generates OTLP-compliant spans.
*   **`HooksService`**: Manages the hook execution lifecycle and aggregates verdicts from guardrails.
*   **`PreRequestValidatorService`**: Performs early validation or pricing lookups before reaching a provider.

**Sources:** [src/handlers/services/requestContext.ts:1-240](), [src/handlers/services/cacheService.ts:1-137](), [src/handlers/services/responseService.ts:1-135](), [src/handlers/services/logsService.ts:1-213]()

## GitHub Actions Workflow

The gateway uses a specialized GitHub Action (`run_tests.yml`) to automate testing. These tests are triggered by a PR comment (`run tests`) to manage costs associated with external API providers [ .github/workflows/run_tests.yml:3-9]().

### Workflow Steps:
1.  **Environment Setup:** Installs dependencies via `npm ci` [ .github/workflows/run_tests.yml:19]().
2.  **Build:** Compiles the TypeScript source using `npm run build` [ .github/workflows/run_tests.yml:22]().
3.  **Background Server:** Starts the gateway server in the background using `npm run build/start-server.js &` [ .github/workflows/run_tests.yml:28]().
4.  **Health Check:** Polls `http://localhost:8787` using `curl` until the gateway responds [ .github/workflows/run_tests.yml:30-32]().
5.  **Execution:** Runs the full test suite via `npm run test:gateway` [ .github/workflows/run_tests.yml:34]().
6.  **Reporting:** Uses `github-script` to create a Check Run on the PR, reporting the `outcome` (success/failure) back to the GitHub UI [ .github/workflows/run_tests.yml:37-71]().

**Sources:** [ .github/workflows/run_tests.yml:1-76]()

## Running Tests Locally

To run the tests in a local environment, follow these steps:

1.  **Configure Environment:**
    Ensure you have the necessary API keys exported in your shell as expected by `testVariables` [src/tests/common.test.ts:5-12]().
    ```bash
    export OPENAI_API_KEY="your_key"
    export COHERE_API_KEY="your_key"
    ```

2.  **Execute Tests:**
    Run the Jest suite. 
    ```bash
    npm run test:gateway
    ```

### Request Transformation Mapping
The following diagram maps how a test request is constructed and which code entities it interacts with during a local test run.

```mermaid
graph LR
    subgraph "Input Space"
        TPL["getChatCompleteWithMessageStringRequest (requestTemplates.ts)"]
        UTIL["createDefaultHeaders (utils.ts)"]
    end

    subgraph "Processing Space"
        H["Hono app (src/index.ts)"]
        END["CHAT_COMPLETIONS_ENDPOINT (constants.ts)"]
    end

    subgraph "Result Space"
        RES["expect(res.status).toEqual(200)"]
    end

    TPL -->|"Body JSON"| H
    UTIL -->|"Headers (x-portkey-provider)"| H
    H -->|"Route Matching"| END
    END -->|"Success"| RES
```
**Sources:** [src/tests/resources/utils.ts:1-11](), [src/tests/routeSpecificTestFunctions.ts/chatCompletion.ts:24-29](), [src/tests/resources/requestTemplates.ts:49-54]()

---

# Page: Cookbook & Integration Examples

# Cookbook & Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/README.md](cookbook/README.md)
- [cookbook/guardrails/Langchain Chatbot with PII Guardrails.ipynb](cookbook/guardrails/Langchain Chatbot with PII Guardrails.ipynb)
- [cookbook/integrations/Instructor_with_Portkey.ipynb](cookbook/integrations/Instructor_with_Portkey.ipynb)
- [cookbook/integrations/Phidata_with_Portkey.ipynb](cookbook/integrations/Phidata_with_Portkey.ipynb)
- [cookbook/integrations/Tool_Use_with_Portkey.ipynb](cookbook/integrations/Tool_Use_with_Portkey.ipynb)
- [cookbook/integrations/vercel/package-lock.json](cookbook/integrations/vercel/package-lock.json)
- [cookbook/integrations/vercel/package.json](cookbook/integrations/vercel/package.json)
- [cookbook/integrations/vercel/pnpm-lock.yaml](cookbook/integrations/vercel/pnpm-lock.yaml)
- [cookbook/monitoring-agents/Autogen_with_Telemetry.ipynb](cookbook/monitoring-agents/Autogen_with_Telemetry.ipynb)
- [cookbook/monitoring-agents/ControlFlow_with_Telemetry.ipynb](cookbook/monitoring-agents/ControlFlow_with_Telemetry.ipynb)
- [cookbook/monitoring-agents/CrewAI_with_Telemetry.ipynb](cookbook/monitoring-agents/CrewAI_with_Telemetry.ipynb)
- [cookbook/monitoring-agents/Llama_Agents_with_Telemetry.ipynb](cookbook/monitoring-agents/Llama_Agents_with_Telemetry.ipynb)
- [cookbook/providers/anthropic.ipynb](cookbook/providers/anthropic.ipynb)
- [cookbook/providers/nvidia.ipynb](cookbook/providers/nvidia.ipynb)
- [cookbook/use-cases/Claude_3_5_Sonnet_vs_GPT_4o_Portkey.ipynb](cookbook/use-cases/Claude_3_5_Sonnet_vs_GPT_4o_Portkey.ipynb)
- [cookbook/use-cases/Claude_3_5_Sonnet_with_Portkey.ipynb](cookbook/use-cases/Claude_3_5_Sonnet_with_Portkey.ipynb)
- [cookbook/use-cases/Creating_Artifacts_with_GPT_4o_.ipynb](cookbook/use-cases/Creating_Artifacts_with_GPT_4o_.ipynb)
- [cookbook/use-cases/LMSYS Series/Comparision_of_Top_6_LMSYS_Vison_models_using_Portkey.ipynb](cookbook/use-cases/LMSYS Series/Comparision_of_Top_6_LMSYS_Vison_models_using_Portkey.ipynb)
- [cookbook/use-cases/LMSYS Series/README.md](cookbook/use-cases/LMSYS Series/README.md)
- [cookbook/use-cases/LMSYS Series/comparing-top10-LMSYS-models-with-Portkey.ipynb](cookbook/use-cases/LMSYS Series/comparing-top10-LMSYS-models-with-Portkey.ipynb)
- [cookbook/use-cases/Nemotron_GPT_Finetuning_Portkey.ipynb](cookbook/use-cases/Nemotron_GPT_Finetuning_Portkey.ipynb)
- [cookbook/use-cases/Testing_Top_Vision_Models.ipynb](cookbook/use-cases/Testing_Top_Vision_Models.ipynb)
- [plugins/promptsecurity/manifest.json](plugins/promptsecurity/manifest.json)
- [plugins/promptsecurity/promptsecurity.test.ts](plugins/promptsecurity/promptsecurity.test.ts)
- [plugins/promptsecurity/protectPrompt.ts](plugins/promptsecurity/protectPrompt.ts)
- [plugins/promptsecurity/protectResponse.ts](plugins/promptsecurity/protectResponse.ts)
- [plugins/promptsecurity/shared.ts](plugins/promptsecurity/shared.ts)

</details>



The `cookbook/` directory serves as a comprehensive technical resource for developers to implement production-grade LLM patterns using the Portkey AI Gateway. It contains executable Jupyter notebooks, integration guides, and configuration templates that demonstrate how to solve challenges related to cost, latency, reliability, and security.

## Directory Structure Overview

The cookbook is organized by the primary developer objective:

| Category | Purpose | Key Examples |
| :--- | :--- | :--- |
| **Getting Started** | Basic gateway patterns | Cache, Retries, Fallbacks, Config writing |
| **Providers** | Provider-specific optimizations | OpenAI, Anthropic, Mistral, Nvidia NIM, Groq |
| **Integrations** | Third-party framework connectors | LangChain, LlamaIndex, Instructor, Phidata, Vercel AI |
| **Monitoring Agents** | Observability for agentic workflows | AutoGen, CrewAI, Llama Agents, ControlFlow |
| **Use Cases** | End-to-end application scenarios | Synthetic Datasets, LMSYS Model Comparison |

**Sources:** [cookbook/README.md:10-65]()

---

## Core Gateway Patterns

The "Getting Started" notebooks demonstrate the implementation of the gateway's core features via the `Config` object.

### Reliability and Cost Optimization
*   **Automatic Retries:** Implementation of exponential backoff and retry logic to handle rate limits or transient provider errors [cookbook/README.md:25-25]().
*   **Fallbacks:** Logic for automatically switching from a primary provider (e.g., OpenAI) to a secondary one (e.g., Azure OpenAI) when specific error codes are encountered [cookbook/README.md:28-28]().
*   **Caching:** Configuration of simple or semantic cache to reduce costs and latency for repetitive queries [cookbook/README.md:24-24]().

### Configuration Workflow
The gateway operates based on a JSON configuration. The cookbook provides a guide for writing these configurations, which are then passed via the `x-portkey-config` header or a Config ID [cookbook/README.md:27-27]().

---

## Framework Integrations

Portkey integrates with popular LLM orchestration libraries by acting as an OpenAI-compatible proxy.

### Instructor (Structured Outputs)
The `Instructor` integration allows developers to enforce Pydantic schemas across 100+ LLMs by routing requests through the gateway.

**Implementation Flow:**
1.  Initialize an `OpenAI` client pointing to `PORTKEY_GATEWAY_URL` [cookbook/integrations/Instructor_with_Portkey.ipynb:102-106]().
2.  Add Portkey-specific headers (API Key, Virtual Keys) using `createHeaders` [cookbook/integrations/Instructor_with_Portkey.ipynb:107-111]().
3.  Wrap the client with `instructor.from_openai(portkey)` [cookbook/integrations/Instructor_with_Portkey.ipynb:118-118]().

### Vercel AI SDK
The gateway supports the Vercel AI SDK via the `@portkey-ai/vercel-provider` package. This allows Next.js applications to use Portkey features like load balancing and fallbacks while using the `ai` library's hooks [cookbook/integrations/vercel/package.json:11-16]().

### LangChain with Guardrails
This integration demonstrates how to use Portkey's plugin system to enforce PII (Personally Identifiable Information) detection within a LangChain `RunnableWithMessageHistory` [cookbook/guardrails/Langchain Chatbot with PII Guardrails.ipynb:122-135]().

---

## Monitoring Agentic Workflows

Agent frameworks often generate high volumes of nested LLM calls. The cookbook provides patterns for capturing telemetry (cost, tokens, latency) for these complex traces.

### CrewAI & AutoGen Implementation
For both frameworks, the integration is achieved by overriding the `base_url` and injecting Portkey headers into the underlying LLM class. In CrewAI, the `LLM` class is configured with `PORTKEY_GATEWAY_URL` and `extra_headers` generated by `createHeaders` [cookbook/monitoring-agents/CrewAI_with_Telemetry.ipynb:94-121]().

**Code Entity Mapping:**
The following diagram shows how the `LLM` entity in CrewAI maps to the Gateway's `PORTKEY_GATEWAY_URL`.

Title: Agent Telemetry Data Flow
```mermaid
graph TD
    subgraph "Agent_Framework"
        A["LLM_Class_Instance"] -- "base_url: PORTKEY_GATEWAY_URL" --> B["Request_Payload"]
        C["createHeaders()"] -- "x-portkey-api-key" --> B
    end

    subgraph "Portkey_AI_Gateway"
        B --> D["Request_Routing"]
        D --> E["LogsService"]
        D --> F["Provider_Transformation"]
    end

    subgraph "External_Provider"
        F --> G["OpenAI_/_Anthropic_/_etc."]
    end

    E --> H["Observability_Dashboard"]
```
**Sources:** [cookbook/monitoring-agents/CrewAI_with_Telemetry.ipynb:94-121](), [cookbook/monitoring-agents/Autogen_with_Telemetry.ipynb:31-49]()

---

## Security & Guardrails Implementation

The cookbook provides detailed examples of implementing security plugins, such as the `promptsecurity` integration. This plugin intercepts prompts and responses to ensure safety compliance.

### Plugin Logic (Prompt Security)
The plugin implements two primary handlers: `protectPrompt` (for `beforeRequestHook`) and `protectResponse` (for `afterRequestHook`).

*   **protectPrompt:** Extracts text from the context using `getText(context, eventType)`, sends it to the `promptSecurityProtectApi` which targets the `/api/protect` endpoint, and returns a `verdict` based on the `passed` field [plugins/promptsecurity/protectPrompt.ts:10-31](), [plugins/promptsecurity/shared.ts:3-10]().
*   **protectResponse:** Performs similar validation on the LLM's output before it reaches the client by calling the same shared protection API [plugins/promptsecurity/protectResponse.ts:10-31]().

Title: Guardrail Plugin Execution
```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "AI_Gateway_Hono"
    participant PS as "promptsecurity_Plugin"
    participant LLM as "LLM_Provider"

    Client->>Gateway: ChatCompletion_Request
    Gateway->>PS: handler (eventType: beforeRequestHook)
    Note over PS: protectPrompt.ts
    PS->>PS: promptSecurityProtectApi()
    PS-->>Gateway: verdict: true/false
    alt verdict is true
        Gateway->>LLM: Transformed_Request
        LLM-->>Gateway: Response
        Gateway->>PS: handler (eventType: afterRequestHook)
        Note over PS: protectResponse.ts
        PS-->>Gateway: verdict: true/false
        Gateway->>Client: Normalized_Response
    else verdict is false
        Gateway->>Client: 400_Bad_Request_(Guardrail_Triggered)
    end
```
**Sources:** [plugins/promptsecurity/protectPrompt.ts:10-31](), [plugins/promptsecurity/protectResponse.ts:10-31](), [plugins/promptsecurity/shared.ts:3-10]()

---

## Use-Case Walkthroughs

The cookbook includes notebooks for benchmarking and advanced generation tasks:
*   **LMSYS Series:** Comparing the performance and cost of the top 10 models on the LMSYS leaderboard using the gateway's unified interface [cookbook/README.md:19-19]().
*   **Synthetic Data:** Using models like Nemotron-340B to generate datasets for fine-tuning [cookbook/README.md:18-18]().
*   **Phidata:** Building assistants that use `duckduckgo_search` tools while monitoring performance via Portkey [cookbook/integrations/Phidata_with_Portkey.ipynb:36-36]().

**Sources:** [cookbook/README.md:1-65](), [cookbook/integrations/Phidata_with_Portkey.ipynb:36-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.cn.md](.github/CONTRIBUTING.cn.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/README.cn.md](.github/README.cn.md)
- [.github/README.jp.md](.github/README.jp.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [README.md](README.md)
- [docs/images/cookbook-header.png](docs/images/cookbook-header.png)
- [docs/images/cookbooks/101-configs-1.png](docs/images/cookbooks/101-configs-1.png)
- [docs/images/cookbooks/101-configs-2.png](docs/images/cookbooks/101-configs-2.png)
- [eslint.config.js](eslint.config.js)
- [src/globals.ts](src/globals.ts)
- [src/handlers/handlerUtils.ts](src/handlers/handlerUtils.ts)
- [src/handlers/proxyHandler.ts](src/handlers/proxyHandler.ts)
- [src/handlers/responseHandlers.ts](src/handlers/responseHandlers.ts)
- [src/handlers/retryHandler.ts](src/handlers/retryHandler.ts)
- [src/handlers/streamHandler.ts](src/handlers/streamHandler.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/iointelligence/api.ts](src/providers/iointelligence/api.ts)
- [src/providers/iointelligence/index.ts](src/providers/iointelligence/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/providers/open-ai-base/constants.ts](src/providers/open-ai-base/constants.ts)
- [src/providers/open-ai-base/createModelResponse.ts](src/providers/open-ai-base/createModelResponse.ts)
- [src/providers/open-ai-base/helpers.ts](src/providers/open-ai-base/helpers.ts)
- [src/providers/open-ai-base/index.ts](src/providers/open-ai-base/index.ts)
- [src/types/inputList.ts](src/types/inputList.ts)
- [src/types/modelResponses.ts](src/types/modelResponses.ts)
- [src/types/requestBody.ts](src/types/requestBody.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the Portkey AI Gateway. It serves as a reference for engineers to understand how high-level AI concepts map to specific code entities.

## Core Concepts

### Provider
A "Provider" refers to an upstream LLM service (e.g., OpenAI, Anthropic, Bedrock). In the codebase, each provider is implemented as a module containing its API configuration and transformation logic.
*   **Implementation**: Defined in `src/providers/` and registered in the central registry [src/providers/index.ts:78-151]().
*   **Constants**: Internal identifiers for providers are stored as string constants [src/globals.ts:43-115]().

### Config (Gateway Config)
The JSON object that defines routing strategies, retries, caching, and guardrails for a request. It can be passed via the `x-portkey-config` header.
*   **Structure**: Defined by the `Config` interface [src/types/requestBody.ts:233-241]().
*   **Validation**: Validated against `configSchema` using Zod to ensure proper strategy modes and provider details [src/middlewares/requestValidator/schema/config.ts:12-191]().

### Strategy
A logic layer that determines how to select or traverse `Targets` within a Config.
*   **Modes**: `loadbalance`, `fallback`, `single`, and `conditional` [src/types/requestBody.ts:22-27]().
*   **Logic**: Implemented primarily in `tryTargetsRecursively` [src/handlers/handlerUtils.ts:35-43]().

### Target
A specific upstream destination defined within a Config. A target includes the provider name, API keys, and optional parameter overrides.
*   **Structure**: Defined by the `Targets` interface [src/types/requestBody.ts:186-225]().

---

## Technical Terms & Components

### ProviderConfig
An interface used to map OpenAI-compatible request parameters to provider-specific parameters.
*   **Location**: `src/providers/types.ts`.
*   **Usage**: Each provider defines a `ProviderConfig` object that specifies how to transform fields like `model`, `messages`, and `max_tokens`. For example, `OpenAICreateModelResponseConfig` handles the OpenAI Responses API [src/providers/open-ai-base/createModelResponse.ts:40-157]().

### RequestContext
A class that encapsulates all data related to an incoming request, including headers, method, endpoint, and the transformed body.
*   **Usage**: Used across handlers to maintain state during the request lifecycle [src/handlers/handlerUtils.ts:38]().

### Hook (Guardrail / Plugin)
A piece of logic that intercepts the request (pre-request) or the response (post-response). 
*   **Types**: `beforeRequestHooks` and `afterRequestHooks` [src/types/requestBody.ts:132-133]().
*   **Span**: `HookSpan` tracks the lifecycle and results of hooks for a single request [src/handlers/handlerUtils.ts:26]().

### Custom Host
A parameter that allows routing requests to a custom endpoint instead of the default provider URL. It is subject to SSRF validation.
*   **Validation**: Checked via `isValidCustomHost` to block internal IPs and metadata endpoints [src/middlewares/requestValidator/index.ts:149-162]().

---

## Data Flow: Request Transformation

The following diagram illustrates how a request moves through the system from the Hono router to the final provider-specific payload.

**Request Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User sends OpenAI-compatible JSON"]
    end

    subgraph "Code Entity Space"
        Hono["Hono Route (e.g. /v1/chat/completions)"]
        PH["proxyHandler (src/handlers/proxyHandler.ts)"]
        TTR["tryTargetsRecursively (src/handlers/handlerUtils.ts)"]
        RC["RequestContext (src/handlers/handlerUtils.ts)"]
        CR["constructRequest (src/handlers/handlerUtils.ts)"]
        CRB["constructRequestBody (src/handlers/handlerUtils.ts)"]
        Fetch["fetch() to Upstream"]

        UserRequest --> Hono
        Hono --> PH
        PH --> TTR
        TTR --> RC
        RC --> CR
        CR --> CRB
        CRB --> Fetch
    end
```
**Sources**: [src/handlers/proxyHandler.ts:26-45](), [src/handlers/handlerUtils.ts:169-193](), [src/handlers/handlerUtils.ts:41-76]()

---

## Data Flow: Strategy Execution

This diagram maps the routing strategies (Fallback/Load Balance) to the selection logic implemented in the gateway.

**Target Resolution Logic**
```mermaid
graph TD
    subgraph "Strategy Logic"
        Start["Incoming Config"]
        ModeCheck{"Strategy Mode?"}
        
        ModeCheck -- "loadbalance" --> WeightSelect["selectProviderByWeight()"]
        ModeCheck -- "fallback" --> TryFirst["Try Target Index 0"]
        
        subgraph "Execution Entity"
            TTR["tryTargetsRecursively"]
            RetryH["retryRequest() (src/handlers/retryHandler.ts)"]
            RH["responseHandler (src/handlers/responseHandlers.ts)"]
        end

        WeightSelect --> TTR
        TryFirst --> TTR
        TTR --> RH
        RH --> ResponseCheck{"Status Code?"}
        ResponseCheck -- "429/5xx" --> RetryH
        RetryH -- "Retry Exhausted" --> NextTarget["Move to Next Target"]
        NextTarget --> TTR
    end
```
**Sources**: [src/handlers/handlerUtils.ts:204-219](), [src/handlers/retryHandler.ts:65-78](), [src/globals.ts:38](), [src/handlers/responseHandlers.ts:38-55]()

---

## Key Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Used for streaming LLM responses via `text/event-stream` [src/globals.ts:197](). |
| **SSRF** | Server-Side Request Forgery | Protection applied to `custom_host` to block restricted IPs like `169.254.169.254` [src/middlewares/requestValidator/index.ts:31](). |
| **SigV4** | Signature Version 4 | AWS authentication method used for Bedrock and SageMaker requests. |
| **MIME** | Multipurpose Internet Mail Extensions | Used to map file extensions (e.g., `.mp4`, `.pdf`) to content types [src/globals.ts:213-231](). |

---

## Implementation Details: Stream Handling

The gateway supports multiple streaming modes, including standard SSE and AWS binary framing.

*   **readUInt32BE**: Utility to read big-endian integers from binary buffers, essential for parsing AWS Bedrock stream headers [src/handlers/streamHandler.ts:19-27]().
*   **getPayloadFromAWSChunk**: Extracts and decodes the JSON payload from a raw AWS binary chunk [src/handlers/streamHandler.ts:38-52]().
*   **readStream**: An async generator that handles standard text streams, splitting by patterns (like `\n\n`) and applying transformation functions [src/handlers/streamHandler.ts:139-209]().
*   **responseHandler**: A multiplexer that determines if a response should be handled as a stream, audio, image, or plain JSON [src/handlers/responseHandlers.ts:38-182]().
*   **OpenAIModelResponseJSONToStreamGenerator**: Specifically handles the conversion of OpenAI Response objects into a stream of events like `response.created` and `response.output_item.added` [src/providers/open-ai-base/createModelResponse.ts:159-245]().

**Sources**: [src/handlers/streamHandler.ts:19-209](), [src/handlers/responseHandlers.ts:38-182](), [src/globals.ts:194-205](), [src/providers/open-ai-base/createModelResponse.ts:159-245]()
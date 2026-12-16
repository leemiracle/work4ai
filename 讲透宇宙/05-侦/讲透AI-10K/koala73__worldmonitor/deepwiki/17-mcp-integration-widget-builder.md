<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 17 MCP Integration & Widget Builder · fetched 2026-11-19 -->

# MCP Integration & Widget Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.zh-CN.md](README.zh-CN.md)
- [api/api-route-exceptions.json](api/api-route-exceptions.json)
- [api/mcp.ts](api/mcp.ts)
- [api/mcp/constants.ts](api/mcp/constants.ts)
- [api/mcp/handler.ts](api/mcp/handler.ts)
- [api/mcp/types.ts](api/mcp/types.ts)
- [api/mcp/ui/shell.ts](api/mcp/ui/shell.ts)
- [docs/mcp-apps.mdx](docs/mcp-apps.mdx)
- [docs/mcp-overview.mdx](docs/mcp-overview.mdx)
- [e2e/widget-builder.spec.ts](e2e/widget-builder.spec.ts)
- [middleware.ts](middleware.ts)
- [public/.well-known/api-catalog](public/.well-known/api-catalog)
- [public/.well-known/mcp-registry-auth](public/.well-known/mcp-registry-auth)
- [public/.well-known/mcp/docs-server-card.json](public/.well-known/mcp/docs-server-card.json)
- [public/.well-known/mcp/server-card.json](public/.well-known/mcp/server-card.json)
- [public/agent.txt](public/agent.txt)
- [public/agents.md](public/agents.md)
- [public/api/llms.txt](public/api/llms.txt)
- [public/developers.md](public/developers.md)
- [public/llms-full.txt](public/llms-full.txt)
- [public/llms.txt](public/llms.txt)
- [public/mcp-server.md](public/mcp-server.md)
- [public/openapi.md](public/openapi.md)
- [public/robots.txt](public/robots.txt)
- [public/sdks.md](public/sdks.md)
- [public/sitemap.xml](public/sitemap.xml)
- [server.json](server.json)
- [src/components/CustomWidgetPanel.ts](src/components/CustomWidgetPanel.ts)
- [src/components/WidgetChatModal.ts](src/components/WidgetChatModal.ts)
- [src/config/variant-meta.ts](src/config/variant-meta.ts)
- [src/config/variant.ts](src/config/variant.ts)
- [src/services/panel-gating.ts](src/services/panel-gating.ts)
- [src/services/widget-store.ts](src/services/widget-store.ts)
- [src/utils/widget-sanitizer.ts](src/utils/widget-sanitizer.ts)
- [tests/live-api-cache-auth-regression.test.mjs](tests/live-api-cache-auth-regression.test.mjs)
- [tests/llms-txt-mcp-tools.test.mjs](tests/llms-txt-mcp-tools.test.mjs)
- [tests/mcp-capability-parity.test.mjs](tests/mcp-capability-parity.test.mjs)
- [tests/mcp-jmespath.test.mjs](tests/mcp-jmespath.test.mjs)
- [tests/mcp-registry-artifacts.test.mjs](tests/mcp-registry-artifacts.test.mjs)
- [tests/mcp-resources.test.mjs](tests/mcp-resources.test.mjs)
- [tests/mcp-tools-list-compression.test.mjs](tests/mcp-tools-list-compression.test.mjs)
- [tests/mcp-transport-conformance.test.mjs](tests/mcp-transport-conformance.test.mjs)
- [tests/mcp.test.mjs](tests/mcp.test.mjs)
- [tests/middleware-bot-gate.test.mts](tests/middleware-bot-gate.test.mts)
- [tests/variant-meta-index-html-drift.test.mts](tests/variant-meta-index-html-drift.test.mts)
- [tests/widget-builder.test.mjs](tests/widget-builder.test.mjs)
- [tests/widget-store.test.mts](tests/widget-store.test.mts)

</details>



World Monitor extends its core intelligence dashboard capabilities through the **Model Context Protocol (MCP)** and an **AI-powered Widget Builder**. These systems allow users to integrate external data sources and generate custom visualization panels using natural language, bridging the gap between static geopolitical data and dynamic, user-defined intelligence needs.

## MCP Integration

The Model Context Protocol (MCP) integration enables World Monitor to act as a high-performance server for MCP-compatible clients (Claude Desktop, Cursor, etc.) while also allowing the dashboard to connect to external data providers. The system implements the Model Context Protocol to expose World Monitor's live global-intelligence stack—including markets, conflict events, and military posture—as machine-readable tools.

### Architecture & Protocol Negotiation
The MCP implementation resides in the `api/mcp/` directory, with a thin re-export shim at `api/mcp.ts` to preserve the Vercel edge route [api/mcp.ts:1-25](). The server supports protocol versions `2025-03-26` and `2025-06-18`, negotiating the version during the `initialize` handshake [api/mcp.ts:35-41](). It supports both standard JSON-RPC over HTTP and SSE (Server-Sent Events) transports for clients advertising `text/event-stream` [api/mcp/handler.ts:119-129]().

### Security & Public Discovery
The system implements a "public discovery" model where metadata is accessible without authentication to allow agents to learn server capabilities before challenging for credentials [api/mcp/handler.ts:34-52]().
*   **Public Methods**: `initialize`, `tools/list`, `resources/list`, and `prompts/list` are servable without credentials [api/mcp/handler.ts:63-73]().
*   **Protected Data**: Methods that return live intelligence data (`tools/call` and data-bearing `resources/read`) require either an OAuth 2.1 Bearer token or a `X-WorldMonitor-Key` [api/mcp/handler.ts:57-62, 79-82]().
*   **Quota Management**: Pro users are subject to a daily reservation of 50 quota-consuming calls, managed via an INCR-first reservation loop in Redis [api/mcp/quota.ts:41-45]().

### MCP Workflow
The system maps internal intelligence services to a standardized tool registry.

| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `TOOL_REGISTRY` | Merged catalog of RPC-based and cache-backed intelligence tools | [api/mcp/registry/index.ts:83-85]() |
| `dispatchToolsCall` | Router that executes requested tools and handles telemetry/budgets | [api/mcp/dispatch.ts:48-50]() |
| `McpAuthContext` | Resolved identity containing principal ID and entitlement tier | [api/mcp/types.ts:65]() |
| `evaluateFreshness` | Logic determining if tool output is stale based on `seed-meta` timestamps | [api/mcp/freshness.ts:111]() |

For technical implementation details, see **[MCP Proxy & Data Connectors](#17.1)**.

---

## Widget Builder & Custom Panels

The Widget Builder is an AI-driven system that allows users to create bespoke visualization panels using natural language prompts. It utilizes a specialized LLM agent to generate HTML, CSS, and (in Pro mode) JavaScript to visualize data fetched from World Monitor's internal APIs.

### Natural Language to Code Mapping
The following diagram illustrates how user intent is transformed into a functional UI component within the `WidgetChatModal` and stored via the `widget-store`.

**Widget Generation & Security Flow**
```mermaid
graph TD
    User["User Prompt"] -- "Natural Language" --> ChatModal["WidgetChatModal"]
    ChatModal -- "POST /widget-agent" --> Relay["ais-relay.cjs (Railway)"]
    Relay -- "isWidgetEndpointAllowed" --> Guard["isWidgetEndpointAllowed()"]
    Guard -- "fetch(api.worldmonitor.app)" --> WM_API["DataLoaderManager"]
    Relay -- "SSE (html_complete)" --> ChatModal
    ChatModal -- "sanitizeWidgetHtml" --> Sanitizer["widget-sanitizer.ts"]
    Sanitizer -- "saveWidget" --> Store["widget-store.ts"]
    Store -- "render" --> Panel["CustomWidgetPanel"]

    subgraph "Natural Language Space"
    User
    ChatModal
    end

    subgraph "Code Entity Space"
    Relay
    Guard
    Sanitizer
    Store
    Panel
    end
```
Sources: [src/components/WidgetChatModal.ts:63-106](), [scripts/ais-relay.cjs:98-107](), [tests/widget-builder.test.mjs:97-101](), [src/services/widget-store.ts:50-85](), [src/utils/widget-sanitizer.ts:90-110]()

### SSRF Guardrails & Sanitization
Because the Widget Builder can fetch data from internal APIs, the `ais-relay.cjs` implements a strict SSRF guard.
*   **Endpoint Allowlist**: The `isWidgetEndpointAllowed` function restricts the agent to `/api/` prefixes and explicitly blocks dangerous inference or write paths like `deduct-situation` [tests/widget-builder.test.mjs:97-107, 127-141]().
*   **HTML Sanitization**: All generated code passes through `widget-sanitizer.ts`, which uses `DOMPurify` to strip unsafe tags and attributes [src/utils/widget-sanitizer.ts:3-19]().
*   **Pro Capabilities**: Pro widgets can use `Chart.js` for advanced visualization, rendered within a sandboxed `iframe` [src/utils/widget-sanitizer.ts:57-87]().

### Data Persistence
Widgets and their metadata (titles, prompts, conversation history) are persisted in `localStorage`. 

**Entity Association**
| System Concept | Code Identifier | File Path |
| :--- | :--- | :--- |
| **Agent Key** | `WIDGET_AGENT_KEY` | [scripts/ais-relay.cjs:57-60]() |
| **Body Limit** | `163840` (160KB) | [tests/widget-builder.test.mjs:84-88]() |
| **Storage Key** | `wm-custom-widgets` | [src/services/widget-store.ts:5]() |
| **Sandbox Page** | `/wm-widget-sandbox.html` | [src/utils/widget-sanitizer.ts:138]() |

For details on the AI agent and rendering logic, see **[Widget Builder & Custom Panels](#17.2)**.

---

## Analytics & Monitoring
Both MCP and Widget Builder interactions are tracked to monitor feature engagement and success rates.

*   **MCP Telemetry**: Emits structured logs for `tools/call` and `initialize` events, including tool names and principal IDs [api/mcp/telemetry.ts:54-61]().
*   **Usage Tracking**: The `createMcpUsage` utility tracks phase-to-reason mapping for the `/mcp` funnel [api/mcp/usage.ts:31, 62-67]().
*   **Bot Protection**: The `middleware.ts` bot gate explicitly allows AI crawlers to access `llms.txt` and `product-catalog` while blocking them from general `/api/` paths [middleware.ts:19-46]().

Sources: [api/mcp/telemetry.ts:54-61](), [api/mcp/usage.ts:31](), [middleware.ts:19-46]()

---


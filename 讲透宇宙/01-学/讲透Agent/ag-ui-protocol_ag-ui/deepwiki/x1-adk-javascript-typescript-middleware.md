<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page ADK JavaScript/TypeScript Middleware · fetched 2026-11-13 -->

# ADK JavaScript/TypeScript Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [integrations/adk-middleware/python/tests/test_capabilities.py](integrations/adk-middleware/python/tests/test_capabilities.py)
- [integrations/adk-middleware/typescript/README.md](integrations/adk-middleware/typescript/README.md)
- [integrations/adk-middleware/typescript/package.json](integrations/adk-middleware/typescript/package.json)
- [integrations/adk-middleware/typescript/src/__tests__/adk-agent.test.ts](integrations/adk-middleware/typescript/src/__tests__/adk-agent.test.ts)
- [integrations/adk-middleware/typescript/src/index.ts](integrations/adk-middleware/typescript/src/index.ts)
- [integrations/adk-middleware/typescript/vitest.config.ts](integrations/adk-middleware/typescript/vitest.config.ts)
- [nx.json](nx.json)
- [package.json](package.json)
- [scripts/check-types.mjs](scripts/check-types.mjs)
- [scripts/release/verify-nx-release-allowlist.sh](scripts/release/verify-nx-release-allowlist.sh)

</details>



The **ADK JavaScript/TypeScript Middleware** packages (`@ag-ui/adk` and `@ag-ui/adk-js`) located under `integrations/adk-middleware/` provide the client and runtime bridge connecting Google’s Agent Development Kit (ADK) agents to AG-UI protocol clients [integrations/adk-middleware/typescript/README.md:1-5](). This document covers package build setup, exports, capability discovery, subagent emission handling, and parity with the companion Python middleware.

---

## 1. Package Structure, Build Setup, and Exports

The TypeScript client package (`@ag-ui/adk`) is configured via `package.json` to publish standardized ES modules and CommonJS builds bundled using `tsdown` [integrations/adk-middleware/typescript/package.json:1-69](). 

- **Entry Points**: Defined via `main` (`./dist/index.js`), `module` (`./dist/index.mjs`), and `types` (`./dist/index.d.ts`) [integrations/adk-middleware/typescript/package.json:5-7]().
- **Exports Map**: Exposes root exports and package manifest for node resolution [integrations/adk-middleware/typescript/package.json:62-68]().
- **Peer Dependencies**: Requires `@ag-ui/core`, `@ag-ui/client`, and `rxjs` [integrations/adk-middleware/typescript/package.json:33-37]().
- **Dependencies**: Relies on `zod` for runtime validation of schemas such as `AgentCapabilitiesSchema` [integrations/adk-middleware/typescript/package.json:38-40](), [integrations/adk-middleware/typescript/src/index.ts:3-59]().

```json
{
  "name": "@ag-ui/adk",
  "version": "0.0.3",
  "main": "./dist/index.js",
  "module": "./dist/index.mjs",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "require": "./dist/index.js",
      "import": "./dist/index.mjs"
    }
  }
}
```

Sources: `[integrations/adk-middleware/typescript/package.json:1-69]()`, `[package.json:5-28]()`

---

## 2. Core Classes and Methods (`ADKAgent`)

The primary entry point for TypeScript clients interacting with ADK-backed endpoints is the `ADKAgent` class, which extends `HttpAgent` from `@ag-ui/client` [integrations/adk-middleware/typescript/src/index.ts:5-61]().

```
+-------------------------------------------------------------+
|                     "HttpAgent" (@ag-ui/client)             |
+-------------------------------------------------------------+
                               ^
                               | extends
+-------------------------------------------------------------+
|                      "ADKAgent" (@ag-ui/adk)                |
|  - capabilitiesUrl(): string                                |
|  - capabilitiesRequestInit(): RequestInit                   |
|  - getCapabilities(): Promise<AgentCapabilities>            |
+-------------------------------------------------------------+
```

### Key Methods and Execution Flow
- **Constructor Configuration**: Accepts `url`, `threadId`, `initialMessages`, and HTTP `headers` via `AgentConfig` [integrations/adk-middleware/typescript/README.md:26-34]().
- **`run(input)`**: Returns an RxJS `Observable<BaseEvent>` taking a full `RunAgentInput` object [integrations/adk-middleware/typescript/README.md:36-49]().
- **`getCapabilities()`**: Issues a `GET` request to `{url}/capabilities`, parses the JSON payload, and validates it against `AgentCapabilitiesSchema` [integrations/adk-middleware/typescript/src/index.ts:30-60]().

Sources: `[integrations/adk-middleware/typescript/src/index.ts:5-61]()`, `[integrations/adk-middleware/typescript/README.md:21-66]()`

---

## 3. Capability Discovery and Validation Contract

`ADKAgent` implements capability discovery to query the server-side agent's configuration and supported transport features [integrations/adk-middleware/typescript/src/index.ts:30-60](). The client constructs the endpoint URL by sanitizing trailing slashes and appending `/capabilities` while preserving query parameters [integrations/adk-middleware/typescript/src/index.ts:10-14](), [integrations/adk-middleware/typescript/src/__tests__/adk-agent.test.ts:61-97]().

```mermaid
sequenceDiagram
  participant "ADKAgent" as ADKAgent
  participant "FetchAPI" as fetch
  participant "ZodValidator" as AgentCapabilitiesSchema

  ADKAgent->>FetchAPI: "fetch(capabilitiesUrl(), capabilitiesRequestInit())"
  FetchAPI-->>ADKAgent: "Response (JSON)"
  ADKAgent->>ZodValidator: "AgentCapabilitiesSchema.safeParse(data)"
  ZodValidator-->>ADKAgent: "Parsed AgentCapabilities"
```

*Description*: This diagram maps natural language capability requests to the exact code entities (`ADKAgent`, `fetch`, `AgentCapabilitiesSchema`) executed during capability retrieval.

Sources: `[integrations/adk-middleware/typescript/src/index.ts:30-60]`, `[integrations/adk-middleware/typescript/src/__tests__/adk-agent.test.ts:13-181]()`

---

## 4. Subagent Emission and Parity with Python Middleware

To maintain strict protocol parity between the TypeScript client (`@ag-ui/adk`), the JavaScript runtime (`@ag-ui/adk-js`), and the companion Python middleware (`ag_ui_adk`), event schemas and route registrations are standardized across runtimes [integrations/adk-middleware/typescript/README.md:86-89]().

- **Endpoint Routing**: FastAPI route helpers (`add_adk_fastapi_endpoint`) register `/capabilities`, `/chat`, and associated paths with proper trailing-slash normalization [integrations/adk-middleware/python/tests/test_capabilities.py:13-52]().
- **Subagent Attribution**: Multi-agent handoffs and subagent executions map to `subagentRunId`, `parentToolCallId`, and structured event payloads (`SUBAGENT_STARTED`, `SUBAGENT_FINISHED`, `SUBAGENT_ERROR`) across both Python and TypeScript/JS runtimes.
- **Error Propagation**: Non-200 responses from capability or run endpoints throw descriptive errors containing HTTP status codes and response bodies [integrations/adk-middleware/typescript/src/index.ts:34-42](), [integrations/adk-middleware/typescript/src/__tests__/adk-agent.test.ts:99-128]().

```mermaid
graph TD
  Client["ADKAgent (TypeScript)"] -->|GET /capabilities| PythonServer["add_adk_fastapi_endpoint (Python)"]
  PythonServer -->|Returns AgentCapabilities| Client
  Client -->|run(RunAgentInput)| PythonServer
  PythonServer -->|SSE Stream (BaseEvent)| Client

  style Client fill:#fff,stroke:#333,stroke-width:2px
  style PythonServer fill:#fff,stroke:#333,stroke-width:2px
```

*Description*: High-level communication bridge showing `ADKAgent` interfacing with Python server endpoints managed by `add_adk_fastapi_endpoint`.

Sources: `[integrations/adk-middleware/typescript/src/index.ts:30-60]()`, `[integrations/adk-middleware/python/tests/test_capabilities.py:13-190]()`, `[integrations/adk-middleware/typescript/README.md:67-85]()`

---


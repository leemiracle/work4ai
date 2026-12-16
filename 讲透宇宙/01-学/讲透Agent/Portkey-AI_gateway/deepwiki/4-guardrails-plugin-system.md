<!-- source: DeepWiki mcp.deepwiki.com · repo Portkey-AI/gateway · page 4 Guardrails & Plugin System · fetched 2026-11-13 -->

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


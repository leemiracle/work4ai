<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Event Protocol · fetched 2026-11-19 -->

# Event Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/vscode/vscode-airi/package.json](integrations/vscode/vscode-airi/package.json)
- [packages/plugin-protocol/package.json](packages/plugin-protocol/package.json)
- [packages/plugin-protocol/src/types/events.ts](packages/plugin-protocol/src/types/events.ts)
- [packages/plugin-sdk/package.json](packages/plugin-sdk/package.json)
- [packages/server-runtime/src/index.ts](packages/server-runtime/src/index.ts)
- [packages/server-runtime/src/middlewares/index.ts](packages/server-runtime/src/middlewares/index.ts)
- [packages/server-runtime/src/middlewares/route.test.ts](packages/server-runtime/src/middlewares/route.test.ts)
- [packages/server-runtime/src/middlewares/route.ts](packages/server-runtime/src/middlewares/route.ts)
- [packages/server-runtime/src/middlewares/route/match-expression.ts](packages/server-runtime/src/middlewares/route/match-expression.ts)
- [packages/server-runtime/src/types/conn.ts](packages/server-runtime/src/types/conn.ts)
- [packages/server-runtime/vitest.config.ts](packages/server-runtime/vitest.config.ts)
- [packages/server-sdk/src/client.ts](packages/server-sdk/src/client.ts)
- [packages/server-sdk/src/index.ts](packages/server-sdk/src/index.ts)
- [packages/server-sdk/test/client.test.ts](packages/server-sdk/test/client.test.ts)
- [packages/server-sdk/tsconfig.json](packages/server-sdk/tsconfig.json)
- [packages/server-shared/src/types/websocket/events.ts](packages/server-shared/src/types/websocket/events.ts)
- [packages/server-shared/tsconfig.json](packages/server-shared/tsconfig.json)
- [packages/stage-layouts/src/composables/use-chat-interruption.test.ts](packages/stage-layouts/src/composables/use-chat-interruption.test.ts)
- [packages/stage-layouts/src/composables/use-chat-interruption.ts](packages/stage-layouts/src/composables/use-chat-interruption.ts)
- [packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts](packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts)
- [packages/stage-ui/src/stores/mods/api/context-bridge.ts](packages/stage-ui/src/stores/mods/api/context-bridge.ts)
- [packages/stage-ui/src/utils/event-source.ts](packages/stage-ui/src/utils/event-source.ts)

</details>



## Purpose and Scope
This page documents the WebSocket event protocol used for real-time communication between clients, the backend runtime (`[packages/server-runtime/src/index.ts:1-214]()`), and extension modules in the AIRI system. It details the core event structure, event types (covering input, output, context, spark, and module lifecycle events), metadata conventions, routing mechanisms, and schema serialization.

For information about the WebSocket server and SDK implementation, see **3.4.1 WebSocket Server and SDK**. For multi-window coordination patterns, see **3.4.3 Multi-window Synchronization**.

Sources: `[packages/server-runtime/src/index.ts:1-214]`, `[packages/server-runtime/src/middlewares/route.ts:1-152]`, `[packages/server-shared/src/types/websocket/events.ts:1-66]`

---

## Event Structure and Metadata

All WebSocket events conform to a standardized schema defined by `WebSocketBaseEvent` (`[packages/server-shared/src/types/websocket/events.ts:24-41]()`). Each event contains a type, a data payload (`data`), metadata for causality tracking and tracing (`metadata`), and an optional routing configuration (`route`).

```typescript
export interface WebSocketBaseEvent<T, D, S extends string = string> {
  type: T
  data: D
  /** @deprecated Prefer metadata.source. */
  source?: WebSocketEventSource | S
  metadata: {
    source: MetadataEventSource
    event: {
      id: string
      parentId?: string
    }
    /** Set by the server on forwarded events. See WebSocketEventSender. */
    sender?: WebSocketEventSender
  }
  route?: RouteConfig
}
```

The `metadata.source` field identifies the module instance, extension package, or kit API surface that originated the event via `MetadataEventSource` (`[packages/plugin-protocol/src/types/events.ts:123-123]()`). When the server forwards an event, it injects a `metadata.sender` object containing the `peerId` and announced `modules` (`[packages/server-shared/src/types/websocket/events.ts:17-22]()`).

Sources: `[packages/server-shared/src/types/websocket/events.ts:1-41]`, `[packages/plugin-protocol/src/types/events.ts:123-123]`

---

## Event Categories and Specific Types

The protocol categorizes events into functional domains: module lifecycle, input ingestion, AI generation output, context synchronization, and autonomous agent spark coordination.

Title: "WebSocket Event Protocol Architecture"
```mermaid
graph TB
    subgraph "ModuleLifecycle"
        AUTH["module:authenticate"]
        ANNOUNCE["extension:module:announce"]
        AUTHENTICATED["module:authenticated"]
    end

    subgraph "InputEvents"
        INPUT_TEXT["input:text"]
        INPUT_VOICE["input:voice"]
        INPUT_COMBINED["input:text:voice"]
    end

    subgraph "OutputEvents"
        OUTPUT_MESSAGE["output:gen-ai:chat:message"]
        OUTPUT_TOOL["output:gen-ai:chat:tool-call"]
    end

    subgraph "ContextManagement"
        CONTEXT_UPDATE["context:update"]
    end

    subgraph "SparkProtocol"
        SPARK_NOTIFY["spark:notify"]
        SPARK_COMMAND["spark:command"]
    end
```
Sources: `[packages/server-shared/src/types/websocket/events.ts:1-66]`, `[packages/plugin-protocol/src/types/events.ts:1-124]`

### 1. Input Events
Input events transmit user messages and media streams into the server runtime and processing pipelines (`[packages/server-runtime/src/index.ts:1-214]()`). Key types include `input:text`, `input:voice`, and `input:text:voice` (`[packages/server-shared/src/types/websocket/events.ts:45-49]()`), which are consumed by client registration orchestrators (`[packages/stage-ui/src/stores/mods/api/context-bridge.ts:46-52]()`).

Sources: `[packages/server-runtime/src/index.ts:1-214]`, `[packages/server-shared/src/types/websocket/events.ts:45-49]`, `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:46-52]`

### 2. Output Events
Output events stream generated content back to clients, such as AI chat responses (`output:gen-ai:chat:message`) and tool invocation executions (`output:gen-ai:chat:tool-call`), handled via the client SDK transport layer (`[packages/server-sdk/src/client.ts:142-168]()`).

Sources: `[packages/server-sdk/src/client.ts:142-168]`

### 3. Context Management Events
Context events, such as `context:update`, allow modules and extension hosts to inject state updates, environment prompts, or memory segments into active chat sessions (`[packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts:147-162]()`).

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts:147-162]`

### 4. Spark Protocol & Command Generation
The Spark Protocol manages autonomous agent actions. The `spark:command` event is emitted by LLMs. Providers utilize strict JSON schemas where dynamic records are normalized into schema-safe structures before runtime conversion.

Sources: `[packages/server-shared/src/types/websocket/events.ts:1-66]`, `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:46-52]`

---

## Routing, Policies, and Destinations

Event delivery is coordinated by the server runtime’s routing middleware system (`[packages/server-runtime/src/middlewares/route.ts:7-27]()`).

### Route Decisions and Policies
Middleware functions evaluate incoming events and return a `RouteDecision` (`[packages/server-runtime/src/middlewares/route.ts:7-11]()`):

```typescript
export type RouteDecision
  = | { type: 'drop' }
    | { type: 'broadcast' }
    | { type: 'targets', targetIds: Set<string> }
```

Policy enforcement (`peerMatchesPolicy`) ensures unauthenticated peers are never routable and verifies extension/label access constraints (`[packages/server-runtime/src/middlewares/route.ts:69-94]()`). Trusted devtools senders are identified via `isDevtoolsPeer` (`[packages/server-runtime/src/middlewares/route.ts:50-54]()`).

### Target Matching Expressions
Destinations are extracted via `collectDestinations` (`[packages/server-runtime/src/middlewares/route.ts:137-150]()`). When a command omits destinations (e.g., dropped by the LLM tool adapter to broadcast), `collectDestinations` returns `undefined` rather than an empty array, ensuring broadcast behavior (`[packages/server-runtime/src/middlewares/route.test.ts:164-184]()`).

Route target expressions (`RouteTargetExpression`) are evaluated via `matchesRouteExpression` supporting logical operators, globs, peer IDs, plugins, instances, labels, and modules (`[packages/server-runtime/src/middlewares/route/match-expression.ts:1-100]()`).

Sources: `[packages/server-runtime/src/middlewares/route.ts:1-152]`, `[packages/server-runtime/src/middlewares/route.test.ts:63-205]`, `[packages/server-runtime/src/middlewares/route/match-expression.ts:1-100]`

---

## Event Flow and Code Entity Association

Title: "Natural Language to Code Entity Space Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_COMMAND["LLM Spark Command Intent"]
    end

    subgraph "CodeEntitySpace"
        CLIENT["Client (packages/server-sdk/src/client.ts)"]
        MIDDLEWARE["collectDestinations (packages/server-runtime/src/middlewares/route.ts)"]
        MATCHER["matchesRouteExpression (packages/server-runtime/src/middlewares/route/match-expression.ts)"]
    end

    NL_COMMAND --> CLIENT
    CLIENT -->|"WebSocket event"| MIDDLEWARE
    MIDDLEWARE --> MATCHER
```
Sources: `[packages/server-sdk/src/client.ts:1-218]`, `[packages/server-runtime/src/middlewares/route.ts:1-152]`, `[packages/server-runtime/src/middlewares/route/match-expression.ts:1-100]`

---

## Tool Resolver and Spark Dispatch Integration

LLM tools are aggregated via `resolveLlmTools`. The default spark-command branch wires its dispatch option to the server channel store (`[packages/server-runtime/src/index.ts:1-214]()`).

Title: "Tool Resolution and Dispatch Lifecycle"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        USER_PROMPT["User Prompt Request"]
    end

    subgraph "CodeEntitySpace"
        SERVER_RUNTIME["createServer (packages/server-runtime/src/index.ts)"]
    end

    USER_PROMPT --> SERVER_RUNTIME
```
Sources: `[packages/server-runtime/src/index.ts:1-214]`

---

# References

- Server runtime implementation and connection setup — `[packages/server-runtime/src/index.ts:1-214]()`
- Client SDK protocol connection and message serialization — `[packages/server-sdk/src/client.ts:1-218]()`
- Route middleware and destination collection — `[packages/server-runtime/src/middlewares/route.ts:1-152]()`
- Route matching and expression handlers — `[packages/server-runtime/src/middlewares/route/match-expression.ts:1-100]()`
- WebSocket event definitions — `[packages/server-shared/src/types/websocket/events.ts:1-65]()`
- Plugin event identities — `[packages/plugin-protocol/src/types/events.ts:1-124]()`

---


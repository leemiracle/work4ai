<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page WebSocket Server and SDK · fetched 2026-11-19 -->

# WebSocket Server and SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/src/main/services/airi/channel-server/index.ts](apps/stage-tamagotchi/src/main/services/airi/channel-server/index.ts)
- [apps/stage-tamagotchi/src/renderer/pages/settings/system/general.vue](apps/stage-tamagotchi/src/renderer/pages/settings/system/general.vue)
- [apps/stage-tamagotchi/src/renderer/stores/settings/server-channel.test.ts](apps/stage-tamagotchi/src/renderer/stores/settings/server-channel.test.ts)
- [apps/stage-tamagotchi/src/renderer/stores/settings/server-channel.ts](apps/stage-tamagotchi/src/renderer/stores/settings/server-channel.ts)
- [packages/ccc/README.md](packages/ccc/README.md)
- [packages/ccc/package.json](packages/ccc/package.json)
- [packages/ccc/src/define/card.ts](packages/ccc/src/define/card.ts)
- [packages/ccc/src/export/index.ts](packages/ccc/src/export/index.ts)
- [packages/ccc/src/export/json.ts](packages/ccc/src/export/json.ts)
- [packages/electron-screen-capture/tsdown.config.ts](packages/electron-screen-capture/tsdown.config.ts)
- [packages/plugin-protocol/src/types/events.ts](packages/plugin-protocol/src/types/events.ts)
- [packages/scenarios-stage-tamagotchi-electron/src/scenarios/settings-connection.ts](packages/scenarios-stage-tamagotchi-electron/src/scenarios/settings-connection.ts)
- [packages/server-runtime/src/bin/run.ts](packages/server-runtime/src/bin/run.ts)
- [packages/server-runtime/src/index.test.ts](packages/server-runtime/src/index.test.ts)
- [packages/server-runtime/src/index.ts](packages/server-runtime/src/index.ts)
- [packages/server-runtime/src/middlewares/index.ts](packages/server-runtime/src/middlewares/index.ts)
- [packages/server-runtime/src/middlewares/route.test.ts](packages/server-runtime/src/middlewares/route.test.ts)
- [packages/server-runtime/src/middlewares/route.ts](packages/server-runtime/src/middlewares/route.ts)
- [packages/server-runtime/src/middlewares/route/match-expression.ts](packages/server-runtime/src/middlewares/route/match-expression.ts)
- [packages/server-runtime/src/server-ws/airi/index.ts](packages/server-runtime/src/server-ws/airi/index.ts)
- [packages/server-runtime/src/server.test.ts](packages/server-runtime/src/server.test.ts)
- [packages/server-runtime/src/server/index.ts](packages/server-runtime/src/server/index.ts)
- [packages/server-runtime/src/types/conn.ts](packages/server-runtime/src/types/conn.ts)
- [packages/server-runtime/tsconfig.json](packages/server-runtime/tsconfig.json)
- [packages/server-runtime/tsdown.config.ts](packages/server-runtime/tsdown.config.ts)
- [packages/server-runtime/vitest.config.ts](packages/server-runtime/vitest.config.ts)
- [packages/server-sdk/src/client.ts](packages/server-sdk/src/client.ts)
- [packages/server-sdk/src/index.ts](packages/server-sdk/src/index.ts)
- [packages/server-sdk/test/client.test.ts](packages/server-sdk/test/client.test.ts)
- [packages/server-sdk/tsconfig.json](packages/server-sdk/tsconfig.json)
- [packages/server-sdk/tsdown.config.ts](packages/server-sdk/tsdown.config.ts)
- [packages/server-shared/src/index.ts](packages/server-shared/src/index.ts)
- [packages/server-shared/src/types/websocket/events.ts](packages/server-shared/src/types/websocket/events.ts)
- [packages/server-shared/tsconfig.json](packages/server-shared/tsconfig.json)
- [packages/server-shared/tsdown.config.ts](packages/server-shared/tsdown.config.ts)
- [packages/stage-layouts/src/composables/use-chat-interruption.test.ts](packages/stage-layouts/src/composables/use-chat-interruption.test.ts)
- [packages/stage-layouts/src/composables/use-chat-interruption.ts](packages/stage-layouts/src/composables/use-chat-interruption.ts)
- [packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts](packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts)
- [packages/stage-ui/src/stores/mods/api/context-bridge.ts](packages/stage-ui/src/stores/mods/api/context-bridge.ts)
- [packages/stage-ui/src/utils/event-source.ts](packages/stage-ui/src/utils/event-source.ts)

</details>



## Purpose and Scope

The WebSocket Server and SDK module provides the real-time communication backbone for AIRI. It enables event-driven interactions between core UI applications (`stage-web`, `stage-tamagotchi`), agent runtimes (like Minecraft and Discord bots), and plugins.

- The **`server-runtime`** package implements a WebSocket server runtime on Node.js using `@proj-airi/better-ws` primitives and the `h3` framework. It manages peer connection lifecycles, authentication using constant-time comparisons, event routing policies, and consumer orchestrators [packages/server-runtime/src/index.ts:1-214](), [packages/server-runtime/src/server/index.ts:108-188]().
- The **`server-sdk`** package supplies a typed client SDK (`Client` class) for establishing connections, handling handshakes (module or manual), managing connection statuses (`idle`, `connecting`, `authenticating`, `announcing`, `ready`, `reconnecting`, etc.), and sending/receiving typed WebSocket events [packages/server-sdk/src/client.ts:28-111]().
- **Event Contracts** under `server-shared` and `plugin-protocol` define strict type safety for payload exchange, sender tracking (`WebSocketEventSender`), and routing metadata [packages/server-shared/src/types/websocket/events.ts:17-41](), [packages/plugin-protocol/src/types/events.ts:19-99]().

Sources:
[packages/server-runtime/src/index.ts:1-214](),
[packages/server-runtime/src/server/index.ts:108-188](),
[packages/server-sdk/src/client.ts:28-111](),
[packages/server-shared/src/types/websocket/events.ts:17-41](),
[packages/plugin-protocol/src/types/events.ts:19-99]()

---

## System Architecture & better-ws Primitives

The architecture utilizes a hub-and-spoke model. Low-level WebSocket connections are abstracted via `@proj-airi/better-ws` and `crossws`, allowing runtime portability across browser and server environments.

- The server exposes endpoints via `h3` and custom connectors [packages/server-runtime/src/index.ts:24-34](), [packages/server-runtime/src/server/index.ts:153-175]().
- Transport security and parsing are decoupled from application-level event routing, ensuring that text frames are cleanly decoded into typed `WebSocketEvent` structures.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ClientApp["Client Application"]
        WSServer["WebSocket Server Runtime"]
        TransportLayer["Transport Abstraction"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CLI["Client (@proj-airi/server-sdk)"]
        CON["createTextProtocolConnector()"]
        WS["createWsServer() (@proj-airi/better-ws)"]
        H3["toH3Handler() (h3)"]
        HS["createServer() (@proj-airi/server-runtime)"]
    end

    ClientApp --> CLI
    TransportLayer --> CON
    WSServer --> HS

    CLI -->|WebSocket| CON
    CON -->|CrossWsMessage| WS
    WS --> H3
    H3 --> HS
    HS --> parseEvent
```

**Explanation:**
- Bridges natural language concepts like client applications and transport layers directly to concrete code symbols such as `Client`, `createTextProtocolConnector()`, `createWsServer()`, `toH3Handler()`, and `createServer()`.
- `createWsServer()` from `better-ws` establishes the transport layer [packages/server-runtime/src/index.ts:24-24]().
- `toH3Handler()` adapts the WebSocket server to the `h3` routing framework [packages/server-runtime/src/index.ts:25-25]().
- `createServer()` initializes peer registries and middleware pipelines inside `server-runtime` [packages/server-runtime/src/server/index.ts:108-188]().
- `Client` and `createTextProtocolConnector()` in `server-sdk` handle outbound transport wrapping [packages/server-sdk/src/client.ts:142-168]().

Sources:
[packages/server-runtime/src/index.ts:24-34](),
[packages/server-runtime/src/server/index.ts:108-188](),
[packages/server-sdk/src/client.ts:142-168]()

---

## Server Implementation (`server-runtime`)

The `server-runtime` package handles incoming socket connections, authenticates peers, and manages message routing.

### Authentication and Security

- Secrets and authentication tokens are evaluated using `timingSafeCompare()` to protect against timing side-channel attacks (CWE-208) [packages/server-runtime/src/index.ts:110-129]().
- Logger configuration can be dynamically resolved from application options and environment variables via `normalizeLoggerConfig()` [packages/server-runtime/src/index.ts:173-185]().
- Server lifecycle control (start, stop, restart, config updates) is encapsulated by `createServer()` in `packages/server-runtime/src/server/index.ts` [packages/server-runtime/src/server/index.ts:108-226]().
- In desktop environments like `stage-tamagotchi`, an Electron-side channel server manages local TLS certificate generation via `mkcert` and provides runtime configuration via IPC [apps/stage-tamagotchi/src/main/services/airi/channel-server/index.ts:20-153]().

Sources:
[packages/server-runtime/src/index.ts:110-185](),
[packages/server-runtime/src/server/index.ts:108-226](),
[apps/stage-tamagotchi/src/main/services/airi/channel-server/index.ts:20-153]()

### Routing Policies and Match Expressions

- The routing system evaluates `RoutingPolicy` constraints (allow/deny extensions and label selectors) using `peerMatchesPolicy()` [packages/server-runtime/src/middlewares/route.ts:69-94]().
- Route target expressions (`RouteTargetExpression`) support advanced filtering such as glob matching, instance filtering, label matching, and module lookups via `matchesRouteExpression()` [packages/server-runtime/src/middlewares/route/match-expression.ts:66-107]().
- `collectDestinations()` extracts explicit destination overrides from event payloads or route envelopes [packages/server-runtime/src/middlewares/route.ts:137-150]().

```mermaid
graph TB
    subgraph NaturalLanguageSpaceRouting ["Routing & Policy Evaluation"]
        EventIngest["Incoming WebSocket Event"]
        DestinationCheck["Explicit Destination Lookup"]
        PolicyFilter["Policy Allow/Deny Evaluation"]
    end

    subgraph CodeEntitySpaceRouting ["Code Entity Space"]
        EVT["WebSocketEvent"]
        COL["collectDestinations()"]
        POL["peerMatchesPolicy()"]
        MAT["matchesRouteExpression()"]
        DEC["RouteDecision"]
    end

    EventIngest --> EVT
    DestinationCheck --> COL
    PolicyFilter --> POL

    EVT --> COL
    COL -->|Destinations Present| MAT
    COL -->|No Destinations| POL
    MAT --> DEC
    POL --> DEC
```

**Explanation:**
- Associates natural language routing concepts with underlying code symbols (`collectDestinations()`, `peerMatchesPolicy()`, `matchesRouteExpression()`, `RouteDecision`) [packages/server-runtime/src/middlewares/route.ts:7-26](), [packages/server-runtime/src/middlewares/route.ts:69-150]().
- Incoming events are processed to find explicit targets via `collectDestinations()` [packages/server-runtime/src/middlewares/route.ts:137-150]().
- If omitted, policy checks run through `peerMatchesPolicy()` and `matchesRouteExpression()` to return a `RouteDecision` (`drop`, `broadcast`, or specific `targetIds`) [packages/server-runtime/src/middlewares/route.ts:7-26](), [packages/server-runtime/src/middlewares/route.ts:69-94]().

Sources:
[packages/server-runtime/src/middlewares/route.ts:69-150](),
[packages/server-runtime/src/middlewares/route/match-expression.ts:66-107]()

---

## SDK Implementation (`server-sdk`)

The `server-sdk` package provides a robust client implementation for interacting with the AIRI WebSocket server.

### Client Lifecycle States

The `Client` class manages connection states through `ClientStatus`, ranging from initialization (`idle`) to handshakes (`authenticating`, `announcing`) and active connection (`ready`) [packages/server-sdk/src/client.ts:28-39](), [packages/server-sdk/src/client.ts:215-218]().

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> connecting : "connect()"
    connecting --> authenticating : "open"
    authenticating --> announcing : "auth success"
    announcing --> ready : "modules announced"
    ready --> reconnecting : "connection lost"
    reconnecting --> connecting : "retry attempt"
    ready --> closing : "close()"
    closing --> closed
    ready --> failed : "error / limit reached"
```

**Explanation:**
- The state machine tracks connection progression and triggers appropriate callbacks (`onReady`, `onError`, `onClose`, `onStateChange`) [packages/server-sdk/src/client.ts:80-87]().

Sources:
[packages/server-sdk/src/client.ts:28-111](),
[packages/server-sdk/src/client.ts:215-218]()

---

## Event Contracts and Module Registry

Events exchanged over the WebSocket connection conform to strongly typed definitions in `server-shared` and `plugin-protocol`.

- **`WebSocketBaseEvent`** structures all messages with a `type`, `data`, and a `metadata` envelope containing source descriptors and unique event IDs (`event.id`, `event.parentId`) [packages/server-shared/src/types/websocket/events.ts:24-41]().
- **`WebSocketEventSender`** is injected by the server on forwarded events, recording the sender's `peerId` and announced `modules` to prevent clients from spoofing origin metadata [packages/server-shared/src/types/websocket/events.ts:17-22]().
- **`AuthenticatedPeer`** and **`RegisteredExtensionModule`** track connected clients, their advertised session identities, and active module registrations within the server-runtime peer registry [packages/server-runtime/src/types/conn.ts:30-61]().

Sources:
[packages/server-shared/src/types/websocket/events.ts:17-41](),
[packages/server-runtime/src/types/conn.ts:30-61](),
[packages/plugin-protocol/src/types/events.ts:19-99]()

---


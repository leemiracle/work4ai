<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 6 Real-time Communication · fetched 2026-11-19 -->

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/lib/opencode/provider-tracker.ts](packages/ui/src/lib/opencode/provider-tracker.ts)
- [packages/web/server/lib/event-stream/DOCUMENTATION.md](packages/web/server/lib/event-stream/DOCUMENTATION.md)
- [packages/web/server/lib/event-stream/directory-ws-bridge.js](packages/web/server/lib/event-stream/directory-ws-bridge.js)
- [packages/web/server/lib/event-stream/global-hub.js](packages/web/server/lib/event-stream/global-hub.js)
- [packages/web/server/lib/event-stream/global-hub.test.js](packages/web/server/lib/event-stream/global-hub.test.js)
- [packages/web/server/lib/event-stream/global-ws-bridge.js](packages/web/server/lib/event-stream/global-ws-bridge.js)
- [packages/web/server/lib/event-stream/index.js](packages/web/server/lib/event-stream/index.js)
- [packages/web/server/lib/event-stream/protocol.js](packages/web/server/lib/event-stream/protocol.js)
- [packages/web/server/lib/event-stream/protocol.test.js](packages/web/server/lib/event-stream/protocol.test.js)
- [packages/web/server/lib/event-stream/runtime.js](packages/web/server/lib/event-stream/runtime.js)
- [packages/web/server/lib/event-stream/runtime.test.js](packages/web/server/lib/event-stream/runtime.test.js)
- [packages/web/server/lib/event-stream/upstream-reader.js](packages/web/server/lib/event-stream/upstream-reader.js)
- [packages/web/server/lib/event-stream/upstream-reader.test.js](packages/web/server/lib/event-stream/upstream-reader.test.js)
- [packages/web/server/lib/opencode/startup-pipeline-runtime.js](packages/web/server/lib/opencode/startup-pipeline-runtime.js)

</details>



This page provides a high-level overview of the end-to-end real-time event pipeline and transport mechanisms connecting the OpenCode AI backend to OpenChamber clients deployed on Web, Desktop, VSCode, and Mobile platforms. For detailed deep-dives into specific real-time subsystems, refer to the child pages:
- [Event Stream Pipeline](#6.1) — covers the client SDK wrapper, server SSE runtime, WebSocket bridges, SSE consumer hooks, and VS Code proxying.
- [Notifications and Push](#6.2) — covers the notification subsystem lifecycle, push support (APNS, Web Push), visibility beacons, and settings/templates.

---

## Architecture Overview

The real-time communication layer in OpenChamber enables continuous event updates and synchronization between the OpenCode AI backend and clients. This is implemented via a hybrid transport system where the server consumes Server-Sent Events (SSE) from OpenCode and then fans out updates to connected clients using WebSockets and optionally SSE.

The server runtime separates upstream OpenCode SSE ingestion from downstream client WebSocket connections. This architecture improves scalability and robustness by creating dedicated components:

- **Upstream Reader** — continuously fetches SSE events from OpenCode.
- **Global Message Stream Hub** — maintains a shared SSE reader for global events with a bounded replay buffer.
- **WebSocket Runtime** — handles client WS connections and dispatches events from the global hub or per-directory scoped readers.
- **Client Event Pipeline** — managed by the client SDK (`createEventPipeline`), which negotiates transport, manages reconnections, coalesces deltas, and dispatches normalized events.

This layered design ensures that clients can reliably resynchronize after disconnects using replay buffers keyed by event IDs, handles directory-specific routing, and delivers a consistent real-time experience.

```mermaid
graph TD
    OpenCodeBackend["OpenCode Backend"] -- "SSE stream" --> UpstreamReader["createUpstreamSseReader"]

    subgraph Server["packages/web: Server Runtime"]
        UpstreamReader -- "Normalized Events" --> GlobalHub["createGlobalMessageStreamHub"]
        GlobalHub -- "WS & SSE fanout" --> WsRuntime["createMessageStreamWsRuntime"]
    end

    subgraph Client["packages/ui: Client SDK"]
        WsRuntime -- "WebSocket (JSON Frames)" --> EventPipeline["createEventPipeline"]
        EventPipeline -- "onEvent callbacks" --> SyncProvider["SyncProvider"]
        SyncProvider -- "dispatch events" --> ChildStoreManager["ChildStoreManager"]
    end
```
Sources: [packages/web/server/lib/event-stream/upstream-reader.js:66-82](), [packages/web/server/lib/event-stream/global-hub.js:13-183]()

---

## Event Stream Pipeline

The event stream pipeline covers the flow of real-time events from the OpenCode backend through the server runtime to frontend client stores.

### Server-Side Components

- **Upstream SSE Reader** — The `createUpstreamSseReader` function [packages/web/server/lib/event-stream/upstream-reader.js:66-82]() manages the connection to OpenCode's `/api/event` SSE stream. It tracks the latest event ID, aborts stalled connections after a configurable timeout (e.g., `DEFAULT_UPSTREAM_STALL_TIMEOUT_MS` [packages/web/server/lib/event-stream/upstream-reader.js:3]()), and automatically reconnects with exponential backoff using `Last-Event-ID` headers to avoid lost events [packages/web/server/lib/event-stream/upstream-reader.js:158-160]().
- **Global Message Stream Hub** — The `createGlobalMessageStreamHub` function [packages/web/server/lib/event-stream/global-hub.js:13-22]() builds on the upstream reader to manage subscription-based event dispatching for global events. It buffers a replay suffix of events (default up to `MESSAGE_STREAM_GLOBAL_REPLAY_LIMIT` events and `MESSAGE_STREAM_GLOBAL_REPLAY_BYTES` bytes [packages/web/server/lib/event-stream/global-hub.js:10-11]()) keyed by event IDs to support reliable client reconnection and resynchronization [packages/web/server/lib/event-stream/global-hub.js:100-118](). It also coalesces streaming deltas using `createDeltaCoalescer` [packages/web/server/lib/event-stream/global-hub.js:127]() to reduce event counts while preserving data integrity.
- **WebSocket Runtime** — The `createMessageStreamWsRuntime` function [packages/web/server/lib/opencode/startup-pipeline-runtime.js:91-103]() integrates into the server HTTP(S) layer to upgrade incoming WebSocket connections. It supports two distinct WS endpoints defined in `protocol.js`:
  - `MESSAGE_STREAM_GLOBAL_WS_PATH` (`/api/global/event/ws`) [packages/web/server/lib/event-stream/protocol.js:1]() — for global event streams, connecting clients to the shared global hub.
  - `MESSAGE_STREAM_DIRECTORY_WS_PATH` (`/api/event/ws`) [packages/web/server/lib/event-stream/protocol.js:2]() — for directory-scoped event streams, each with a dedicated upstream SSE reader for isolation.

Client WebSocket connections receive JSON-framed events via these bridges with heartbeat pings (e.g., `MESSAGE_STREAM_WS_HEARTBEAT_INTERVAL_MS` [packages/web/server/lib/event-stream/protocol.js:3]()) automatically sent to keep connections alive. The server also implements backpressure mechanisms, closing connections if `MESSAGE_STREAM_WS_MAX_BUFFERED_BYTES` is exceeded [packages/web/server/lib/event-stream/protocol.js:95-101]().

### Client-Side SDK

The client SDK wraps these transports with `createEventPipeline`, which manages:

- Automatic selection between WebSocket and SSE transports based on availability.
- Reconnection and retry logic with event replay using the last seen event ID.
- Debouncing and delta coalescing of rapid event bursts to optimize UI updates.
- Routing events by directory to relevant stores.

For comprehensive technical documentation of the full pipeline, including SDK internals, server upstream reader, global and directory WS bridges, SSE consumer hooks, and VS Code webview proxying, see the child page [Event Stream Pipeline](#6.1).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        UserExperience["Typing indicators, streaming UI updates"]
        Recovery["Connection recovery, missed event resync"]
    end

    subgraph CodeEntities["Code Entity Space"]
        UserExperience --> EventPipeline["createEventPipeline (client)"]
        EventPipeline --> Reducer["applyDirectoryEvent (store handler)"]
        
        Recovery --> ReconnectHelper["getReconnectCandidateSessionIds (reconnect-recovery.ts)"]
        ReconnectHelper --> SessionMerge["mergeBootstrapSessions (reconnect-recovery.ts)"]
    end
```
Sources: [packages/web/server/lib/event-stream/upstream-reader.js:66-82](), [packages/web/server/lib/event-stream/global-hub.js:13-183](), [packages/web/server/lib/event-stream/protocol.js:1-154](), [packages/web/server/lib/opencode/startup-pipeline-runtime.js:91-103]()

---

## Notifications and Push

Notifications in OpenChamber provide asynchronous user alerts triggered by real-time events or backend status updates. The notification subsystem integrates tightly with the event pipeline but uses specialized transports and delivery mechanisms optimized per platform.

Key aspects include:

- **Server Notifications Runtime** — The `registerNotificationRoutes` function [packages/web/server/lib/notifications/routes.js:27-56]() defines API endpoints for managing push subscriptions and sending notifications. It generates structured notification events, serializes them, and dispatches them to clients.
- **Notification Templates and Formatting** — Defines message payload formats and localization templates for consistency and customization.
- **Push Delivery Mechanisms**:
  - **APNS Support** — The `/api/push/apns-token` routes [packages/web/server/lib/notifications/routes.js:150-194]() handle Apple Push Notification Service (APNS) integration to deliver iOS push notifications via `addOrUpdateApnsToken` and `removeApnsToken`.
  - **Web Push** — The `/api/push/subscribe` routes [packages/web/server/lib/notifications/routes.js:80-145]() allow web clients to subscribe to push notifications. The service worker (`packages/web/src/sw.ts` [packages/web/src/sw.ts:1-100]()) listens for push messages and displays system notifications using `self.registration.showNotification` [packages/web/src/sw.ts:54]().
  - **Desktop IPC** — Electron (desktop) notifications are delivered via IPC to the native environment for a richer user experience.
- **Client Visibility Tracking** — The `usePushVisibilityBeacon` hook [packages/ui/src/hooks/usePushVisibilityBeacon.ts:28-115]() monitors if clients are in the foreground or background to suppress duplicate notifications and improve user experience by calling the server's `/api/push/visibility` endpoint [packages/web/server/lib/notifications/routes.js:196]().
- **Settings and Controls** — User-configurable notification preferences, channels, and templates controlled in the client UI. The `createWebNotificationsAPI` [packages/web/src/api/notifications.ts:287]() handles client-side notification logic, including deduplication [packages/web/src/api/notifications.ts:85-115]() and targeting [packages/web/src/api/notifications.ts:26-32]().

This design allows OpenChamber to provide reliable, platform-appropriate user alerts without negatively impacting essential real-time event processing.

For an in-depth exploration of the notification runtime, message formatting, push integrations, and visibility beacon utilities, see the child page [Notifications and Push](#6.2).

Sources: [packages/web/server/lib/notifications/routes.js:27-56](), [packages/web/server/lib/notifications/routes.js:150-194](), [packages/web/server/lib/notifications/routes.js:80-145](), [packages/web/src/sw.ts:1-100](), [packages/ui/src/hooks/usePushVisibilityBeacon.ts:28-115](), [packages/web/server/lib/notifications/routes.js:196](), [packages/web/src/api/notifications.ts:287](), [packages/web/src/api/notifications.ts:85-115](), [packages/web/src/api/notifications.ts:26-32]()

---

# References and Further Reading

- [Event Stream Pipeline](#6.1): for complete details of SSE bridging, WS runtimes, and client SDK usage.
- [Notifications and Push](#6.2): for notification lifecycle and push integration.
- Event Stream Module Documentation in `packages/web/server/lib/event-stream/DOCUMENTATION.md`
- Upstream SSE Reader Implementation: `packages/web/server/lib/event-stream/upstream-reader.js`
- Global Hub Implementation: `packages/web/server/lib/event-stream/global-hub.js`
- WebSocket Protocol Definitions: `packages/web/server/lib/event-stream/protocol.js`
- Server Startup Pipeline Runtime: `packages/web/server/lib/opencode/startup-pipeline-runtime.js`
- Notification Routes: `packages/web/server/lib/notifications/routes.js`
- Web Service Worker: `packages/web/src/sw.ts`
- Client Notifications API: `packages/web/src/api/notifications.ts`
- Push Visibility Beacon Hook: `packages/ui/src/hooks/usePushVisibilityBeacon.ts`

---


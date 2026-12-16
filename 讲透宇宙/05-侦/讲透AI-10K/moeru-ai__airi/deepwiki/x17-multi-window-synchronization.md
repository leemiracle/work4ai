<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Multi-window Synchronization · fetched 2026-11-19 -->

# Multi-window Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-pocket/ios/App/App/HostWebSocketBridge.swift](apps/stage-pocket/ios/App/App/HostWebSocketBridge.swift)
- [apps/stage-pocket/ios/App/App/URLSessionHostWebSocketSession.swift](apps/stage-pocket/ios/App/App/URLSessionHostWebSocketSession.swift)
- [apps/stage-pocket/ios/App/App/WeakScriptMessageHandler.swift](apps/stage-pocket/ios/App/App/WeakScriptMessageHandler.swift)
- [packages/plugin-protocol/src/types/events.ts](packages/plugin-protocol/src/types/events.ts)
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
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.vue](packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.vue](packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-list.vue](packages/stage-ui/src/components/scenarios/chat/components/sessions-list.vue)
- [packages/stage-ui/src/libs/chat-sync/cloud-mapper.test.ts](packages/stage-ui/src/libs/chat-sync/cloud-mapper.test.ts)
- [packages/stage-ui/src/libs/chat-sync/cloud-mapper.ts](packages/stage-ui/src/libs/chat-sync/cloud-mapper.ts)
- [packages/stage-ui/src/stores/chat-background-tasks.browser.test.ts](packages/stage-ui/src/stores/chat-background-tasks.browser.test.ts)
- [packages/stage-ui/src/stores/chat/session-store-lifecycle.browser.test.ts](packages/stage-ui/src/stores/chat/session-store-lifecycle.browser.test.ts)
- [packages/stage-ui/src/stores/chat/session-store.browser.test.ts](packages/stage-ui/src/stores/chat/session-store.browser.test.ts)
- [packages/stage-ui/src/stores/chat/session-store.ts](packages/stage-ui/src/stores/chat/session-store.ts)
- [packages/stage-ui/src/stores/mods/api/channel-server.test.ts](packages/stage-ui/src/stores/mods/api/channel-server.test.ts)
- [packages/stage-ui/src/stores/mods/api/channel-server.ts](packages/stage-ui/src/stores/mods/api/channel-server.ts)
- [packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts](packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts)
- [packages/stage-ui/src/stores/mods/api/context-bridge.ts](packages/stage-ui/src/stores/mods/api/context-bridge.ts)
- [packages/stage-ui/src/types/chat-session.ts](packages/stage-ui/src/types/chat-session.ts)
- [packages/stage-ui/src/utils/event-source.ts](packages/stage-ui/src/utils/event-source.ts)

</details>



This document details the multi-window coordination mechanisms within AIRI, focusing on the **Context Bridge**, **Web Locks API**, the `pinia-plugin-synced` package, and `BroadcastChannel` usage. These systems collectively enable consistent state synchronization and smooth cooperative behavior across multiple application windows or tabs (for example, Stage Web or Stage Tamagotchi desktop windows).

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:44-103]`, `[packages/server-runtime/src/index.ts:1-214]()`

---

## System Architecture and Leadership (`pinia-plugin-synced`)

### Overview

The multi-window synchronization framework revolves around distinct renderer windows cooperating via state synchronization and leadership election, ensuring only one window acts as the "leader" to intake server input and dispatch commands. Followers maintain replicated state and subscribe to interactions without causing duplicate work.

The leadership election is handled by `pinia-plugin-synced`, coupled with the Web Locks API to enforce mutexes representing leadership locks `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:44-103]()`.

### Core Components

- **Synchronization Runtime**: Each window instantiates a synced Pinia runtime with a leadership mode (`leader-only`, `follower-only`, or combined), managing shared state replication and leadership changes `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:44-103]()`.
- **Web Locks API**: Used to request and hold an asynchronous system-wide lock (`navigator.locks.request`), preventing multiple windows from processing server input simultaneously. If a window lacks the lock, it waits and only listens to broadcast updates.
- **Broadcast Channels**: Facilitates lightweight publish-subscribe messaging between windows for context updates, chat streaming tokens, and autonomous character spark events `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:80-88]()`.

### Multi-window Leadership and Event Flow

```mermaid
graph TD
    subgraph server["WebSocketServer"]
        WSInput["IncomingInputEvents"]
    end

    subgraph leader["LeaderWindow"]
        LeaderStore["useContextBridgeStore"]
        LeaderLock["navigatorLocksRequest"]
        BCContext["BroadcastChannel"]
    end

    subgraph follower["FollowerWindow"]
        FollowerStore["useContextBridgeStore"]
        FollowerLock["navigatorLocksWait"]
        BCContextFollower["BroadcastChannel"]
    end

    WSInput -->|ServerToLeader| LeaderStore
    LeaderStore -->|RequestLock| LeaderLock
    FollowerStore -->|WaitForLock| FollowerLock

    LeaderStore -->|BroadcastContext| BCContext
    BCContext -->|ReceiveUpdates| BCContextFollower
    BCContextFollower -->|UpdateStore| FollowerStore
```

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:44-103]()`

---

## Context Bridge Store Implementation

The `useContextBridgeStore` Pinia store in `packages/stage-ui/src/stores/mods/api/context-bridge.ts` provides the core state synchronization and event coordination across windows.

### Responsibilities

- **Leadership and Mutex Management**: Holds Web Locks API mutexes to serialize input event consumption, with automatic fallback for followers to update from leader broadcasts `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:44-103]()`.
- **Broadcast Channel Integration**:
  - Creates and manages `BroadcastChannel` instances for context updates, spark notifications, and chat streaming token forwarding `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:80-88]()`.
  - Uses `createContextChannel()` to register handlers for incoming broadcast messages and to emit outgoing messages `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:29-89]()`.
- **Remote Stream Guard**:
  - Maintains a `remoteStreams` reactive map that tracks active streaming generation data (`sessionId`, `generation`, `turnId`, `started`, `completed`) `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:95-104]()`.
  - Prevents out-of-sequence or stale token updates being applied in follower windows, only permitting token updates that advance the generation.
- **Input Event Consumers**:
  - The store subscribes to WebSocket input events such as `input:text`, `input:text:voice`, and `input:voice` `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:46-50]()`.
  - These inputs trigger internal store updates and broadcast context messages to synchronize multiple windows.

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:29-157]()`

---

## Synchronization Channels Overview

AIRI uses distinct broadcast messaging channels to manage different streams of data and coordination intents between windows:

| Channel Name | Purpose | Implementation Highlights |
|---|---|---|
| `airi-spark-notify-bridge` | Routes autonomous character reactions like spark notification options and performance results | Managed by `useContextBridgeStore` using `useBroadcastChannel` with `SparkNotifyBridgeMessage` payloads `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:64-89]()` |
| Context/Stream Channels | Broadcasts server-side context state and manual context changes, plus streaming text tokens | Created via `createContextChannel()` to serialize context messages and handle subscriptions `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:29-140]()` |

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:26-103]()`

---

## Chat Stream and Session Synchronization

### Session Consistency Across Windows

- The **chat session state** (selected conversation turns, active generation session IDs, message progression) is kept consistent across multiple renderer windows by sharing canonical session states.
- Leadership windows coordinate primary cloud outbox flushing, thus eliminating duplicate network requests or converging conflicting states `[packages/stage-ui/src/stores/chat/session-store.browser.test.ts:132-164]()`.

### Generation Cancellation and Interruption

- The synchronization system tracks the active generation session IDs to coordinate cancellation across windows via `cancelRemoteStream(sessionId)` `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:132-142]()`.
- Chat interruption controls remain consistent by observing reactive states such as `remoteStreamSessionId`, `liveRemoteStreamSessionId`, and leadership active send session IDs `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:105-120]()`.

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:42-142]()`, `[packages/stage-ui/src/stores/chat/session-store.browser.test.ts:132-164]()`

---

## Code Entity Mapping: Core Synchronization Architecture

```mermaid
graph TD
  NL_Leadership["LeadershipElection"] --> Code_PiniaSynced["pinia-plugin-synced"]
  NL_Leadership --> Code_LeadershipChangeCb["syncedPiniaHandlers"]

  NL_Mutex["MutualExclusionWebLocks"] --> Code_WebLocks["navigatorLocksRequest"]
  NL_Mutex --> Code_ContextBridgeStore["useContextBridgeStore"]

  NL_Broadcast["BroadcastChannels"] --> Code_BroadcastChannelHook["useBroadcastChannel"]
  NL_Broadcast --> Code_ContextChannel["createContextChannel"]

  NL_ChatStreaming["ChatStreamGuarding"] --> Code_ChatStore["useChatStore"]
  NL_ChatStreaming --> Code_RemoteStreamGuard["remoteStreamsMap"]
```

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:42-103]()`

---

## Code Entity Mapping: Runtime Event Propagation

```mermaid
graph TD
  NL_ServerInput["ServerInputEvent"] --> Code_ClientRenderer["ClientRendererWindow"]

  Code_ClientRenderer --> Code_ContextBridge_Leader["useContextBridgeStoreLeader"]

  Code_ContextBridge_Leader --> Code_Mutex["MutexAcquire"]
  Code_ContextBridge_Leader --> Code_BroadcastContext["BroadcastBridgeMessage"]

  Code_BroadcastContext --> Code_ContextBridge_Follower["useContextBridgeStoreFollower"]
  Code_ContextBridge_Follower --> Code_StreamGuard["remoteStreamsValidation"]
  Code_StreamGuard --> Code_SessionUpdate["refreshCompletedRemoteStream"]
```

Sources: `[packages/stage-ui/src/stores/mods/api/context-bridge.ts:42-162]()`

---

## References and Additional Notes

- Automated browser-mode testing under `context-bridge.contract.browser.test.ts` validates the behavior of broadcast channels, hooks, state updates, and leadership context `[packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts:1-184]()`.
- Integration of the Web Locks API with leadership and reactive state ensures multi-window data consistency without race conditions or visual glitches.

Sources:
`[packages/stage-ui/src/stores/mods/api/context-bridge.ts:42-168]()`  
`[packages/stage-ui/src/stores/mods/api/context-bridge.contract.browser.test.ts:1-184]()`

---


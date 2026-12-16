<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Chat Lifecycle and Hooks · fetched 2026-11-19 -->

# Chat Lifecycle and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-pocket/ios/App/App/HostWebSocketBridge.swift](apps/stage-pocket/ios/App/App/HostWebSocketBridge.swift)
- [apps/stage-pocket/ios/App/App/URLSessionHostWebSocketSession.swift](apps/stage-pocket/ios/App/App/URLSessionHostWebSocketSession.swift)
- [apps/stage-pocket/ios/App/App/WeakScriptMessageHandler.swift](apps/stage-pocket/ios/App/App/WeakScriptMessageHandler.swift)
- [apps/stage-tamagotchi/src/renderer/components/chat-viewport-layout.browser.test.ts](apps/stage-tamagotchi/src/renderer/components/chat-viewport-layout.browser.test.ts)
- [packages/core-agent/src/runtime/chat-orchestrator-host-options.test.ts](packages/core-agent/src/runtime/chat-orchestrator-host-options.test.ts)
- [packages/core-agent/src/runtime/chat-orchestrator-runtime.test.ts](packages/core-agent/src/runtime/chat-orchestrator-runtime.test.ts)
- [packages/core-agent/src/runtime/chat-orchestrator-runtime.ts](packages/core-agent/src/runtime/chat-orchestrator-runtime.ts)
- [packages/core-agent/src/types/chat.ts](packages/core-agent/src/types/chat.ts)
- [packages/stage-pages/src/pages/settings/airi-card/components/CardEditor.vue](packages/stage-pages/src/pages/settings/airi-card/components/CardEditor.vue)
- [packages/stage-pages/src/pages/settings/airi-card/components/card-editor.browser.test.ts](packages/stage-pages/src/pages/settings/airi-card/components/card-editor.browser.test.ts)
- [packages/stage-ui/src/components/gestures/swipeable.ts](packages/stage-ui/src/components/gestures/swipeable.ts)
- [packages/stage-ui/src/components/gestures/swipeable.vue](packages/stage-ui/src/components/gestures/swipeable.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/action-menu/index.test.ts](packages/stage-ui/src/components/scenarios/chat/components/action-menu/index.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/action-menu/index.ts](packages/stage-ui/src/components/scenarios/chat/components/action-menu/index.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/action-menu/index.vue](packages/stage-ui/src/components/scenarios/chat/components/action-menu/index.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/action-menu/menu-items.ts](packages/stage-ui/src/components/scenarios/chat/components/action-menu/menu-items.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/assistant-item.vue](packages/stage-ui/src/components/scenarios/chat/components/assistant-item.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/chat-history-scroll-container.vue](packages/stage-ui/src/components/scenarios/chat/components/chat-history-scroll-container.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/error-item.vue](packages/stage-ui/src/components/scenarios/chat/components/error-item.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/history-message-frame.vue](packages/stage-ui/src/components/scenarios/chat/components/history-message-frame.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/history.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/components/history.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/history.vue](packages/stage-ui/src/components/scenarios/chat/components/history.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.vue](packages/stage-ui/src/components/scenarios/chat/components/sessions-dialog.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.vue](packages/stage-ui/src/components/scenarios/chat/components/sessions-drawer.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/sessions-list.vue](packages/stage-ui/src/components/scenarios/chat/components/sessions-list.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/user-item.vue](packages/stage-ui/src/components/scenarios/chat/components/user-item.vue)
- [packages/stage-ui/src/components/scenarios/chat/composables/use-chat-history-scroll.browser.test.ts](packages/stage-ui/src/components/scenarios/chat/composables/use-chat-history-scroll.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/chat/composables/use-chat-history-scroll.ts](packages/stage-ui/src/components/scenarios/chat/composables/use-chat-history-scroll.ts)
- [packages/stage-ui/src/components/scenarios/chat/composables/use-virtualizer-scroll.ts](packages/stage-ui/src/components/scenarios/chat/composables/use-virtualizer-scroll.ts)
- [packages/stage-ui/src/libs/chat-sync/cloud-mapper.test.ts](packages/stage-ui/src/libs/chat-sync/cloud-mapper.test.ts)
- [packages/stage-ui/src/libs/chat-sync/cloud-mapper.ts](packages/stage-ui/src/libs/chat-sync/cloud-mapper.ts)
- [packages/stage-ui/src/libs/chat-sync/wire-message.test.ts](packages/stage-ui/src/libs/chat-sync/wire-message.test.ts)
- [packages/stage-ui/src/libs/chat-sync/wire-message.ts](packages/stage-ui/src/libs/chat-sync/wire-message.ts)
- [packages/stage-ui/src/services/airi-card-editor.test.ts](packages/stage-ui/src/services/airi-card-editor.test.ts)
- [packages/stage-ui/src/services/airi-card-editor.ts](packages/stage-ui/src/services/airi-card-editor.ts)
- [packages/stage-ui/src/services/airi-card-import-export.test.ts](packages/stage-ui/src/services/airi-card-import-export.test.ts)
- [packages/stage-ui/src/services/airi-card-import-export.ts](packages/stage-ui/src/services/airi-card-import-export.ts)
- [packages/stage-ui/src/stores/chat-background-tasks.browser.test.ts](packages/stage-ui/src/stores/chat-background-tasks.browser.test.ts)
- [packages/stage-ui/src/stores/chat.contract.test.ts](packages/stage-ui/src/stores/chat.contract.test.ts)
- [packages/stage-ui/src/stores/chat.ts](packages/stage-ui/src/stores/chat.ts)
- [packages/stage-ui/src/stores/chat/session-store-lifecycle.browser.test.ts](packages/stage-ui/src/stores/chat/session-store-lifecycle.browser.test.ts)
- [packages/stage-ui/src/stores/chat/session-store.browser.test.ts](packages/stage-ui/src/stores/chat/session-store.browser.test.ts)
- [packages/stage-ui/src/stores/chat/session-store.ts](packages/stage-ui/src/stores/chat/session-store.ts)
- [packages/stage-ui/src/stores/mods/api/channel-server.test.ts](packages/stage-ui/src/stores/mods/api/channel-server.test.ts)
- [packages/stage-ui/src/stores/mods/api/channel-server.ts](packages/stage-ui/src/stores/mods/api/channel-server.ts)
- [packages/stage-ui/src/types/airiCard.ts](packages/stage-ui/src/types/airiCard.ts)
- [packages/stage-ui/src/types/chat-session.ts](packages/stage-ui/src/types/chat-session.ts)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/src/components/form/index.ts](packages/ui/src/components/form/index.ts)
- [packages/ui/src/components/layouts/scrollable-area.vue](packages/ui/src/components/layouts/scrollable-area.vue)

</details>



## Purpose and Scope

This page documents the technical implementation of the chat lifecycle within AIRI. It covers the chat orchestrator store (`useChatStore`), the message ingestion pipeline managed by `createChatOrchestratorRuntime`, the LLM streaming service with transient retry logic (`streamFrom`), session persistence and cloud synchronization via `useChatSessionStore`, the chat history UI components (`ChatHistory`, `ChatUserItem`, `ChatErrorItem`), and lifecycle hooks for extensibility and telemetry tracking.

---

## Core Architecture and Orchestrator Store

The AIRI chat system is anchored around the `useChatStore` Pinia store, which provides a frontend interface for sending, retrying, and managing chat messages `[packages/stage-ui/src/stores/chat.ts:1-176]()`. The backend engine coordinating message ingestion, request queuing, streaming, and lifecycle events is the platform-agnostic `createChatOrchestratorRuntime` `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()`.

Supporting stores include `useChatSessionStore` managing persistent conversation history and metadata `[packages/stage-ui/src/stores/chat/session-store.ts:66-85]()`, and `useChatStreamStore` tracking the real-time streaming state of assistant responses `[packages/stage-ui/src/stores/chat.ts:58]()`.

### Key Stores and Runtime

| Component | Location | Role |
|---|---|---|
| `useChatStore` | `[packages/stage-ui/src/stores/chat.ts:1-176]()` | Frontend Pinia facade managing chat actions, sends, retries, and orchestration runtime invocation. |
| `createChatOrchestratorRuntime` | `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()` | Core orchestrator managing message queues, provider streaming, lifecycle hooks, and ingestion pipeline. |
| `useChatSessionStore` | `[packages/stage-ui/src/stores/chat/session-store.ts:66-85]()` | State store persisting session metadata, message histories, outbox queues, and cloud sync coordination. |

### Chat System Implementation Mapping Diagram

This diagram bridges natural language concepts of AIRI's chat system to code entities, outlining key modules that implement chat lifecycle management and AI integration using exact class and function identifiers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ChatOrchestration["Chat Orchestrator"]
        SessionManagement["Session Store & Persistence"]
        LLMStreaming["LLM Streaming Pipeline"]
    end

    subgraph "CodeEntitySpace"
        Orch["createChatOrchestratorRuntime() in chat-orchestrator-runtime.ts"]
        Store["useChatStore() in chat.ts"]
        SessStore["useChatSessionStore() in session-store.ts"]
        LLMService["streamFrom() in llm-service.ts"]
    end

    ChatOrchestration --> Store
    ChatOrchestration --> Orch
    SessionManagement --> SessStore
    LLMStreaming --> LLMService
```

Sources:  
`[packages/stage-ui/src/stores/chat.ts:1-176]()`,  
`[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()`,  
`[packages/stage-ui/src/stores/chat/session-store.ts:66-85]()`,  
`[packages/core-agent/src/runtime/llm-service.ts:75-162]()`

---

## Message Ingestion Pipeline and Queued Sends

The chat orchestrator manages message ingestion and sending via an internal queue of items to guarantee serialized processing of messages and avoid race conditions `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()`.

### Ingestion Workflow

1. **Outgoing Message Initiation**: UI components call `useChatStore.send()`, which builds a `ChatSendPayload` containing text, attachments, tool selections, and reply references `[packages/stage-ui/src/stores/chat.ts:81-107]()`.
2. **Queue Management**: `createChatOrchestratorRuntime` places messages into a serialized execution queue, checking session generation and abort signals `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()`.
3. **Session Generation Validation**: Each session holds a generation counter; if a user switches sessions or resets mid-queue, pending actions verify validity to prevent cross-contamination `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:65-85]()`.
4. **Prompt Composition and Formatting**: The orchestrator prefixes time constraints, formats reply quotations via `formatReplyPromptPrefix()`, and composes the final conversation payload `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:28-84]()`.
5. **LLM Execution & Streaming**: The runtime invokes model streams through `streamFrom()`, processing stream events (`StreamEvent`) such as text deltas, reasoning deltas, and tool calls `[packages/core-agent/src/runtime/llm-service.ts:75-162]()`, `[packages/core-agent/src/types/llm.ts:17-27]()`.
6. **Persistence**: Final turns are committed to the session store and indexed locally `[packages/stage-ui/src/stores/chat/session-store.ts:154-160]()`.

### Ingestion and Synchronization Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as "useChatStore"
    participant Runtime as "createChatOrchestratorRuntime"
    participant LLMService as "streamFrom"
    participant SessionStore as "useChatSessionStore"

    UI->>Runtime: "ingest(text, sendOptions)"
    Runtime->>Runtime: "Enqueue QueuedSend"
    Runtime->>SessionStore: "commitUserMessage(sessionId, message)"
    Runtime->>LLMService: "streamFrom(model, chatProvider, conversation, options)"
    LLMService-->>Runtime: "StreamEvent (text-delta / finish)"
    Runtime->>SessionStore: "appendSessionMessage(sessionId, streamingMessage)"
```

Sources:  
`[packages/stage-ui/src/stores/chat.ts:81-107]()`,  
`[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:28-84]()`,  
`[packages/core-agent/src/runtime/llm-service.ts:75-162]()`,  
`[packages/stage-ui/src/stores/chat/session-store.ts:154-160]()`

---

## LLM Streaming Service and Transient Retries

The underlying network and streaming execution is governed by `streamFrom` and `streamOnce` in `[packages/core-agent/src/runtime/llm-service.ts:75-162]()`.

### Key Mechanics

- **Transient Error Backoff**: If a request encounters temporary HTTP status codes (such as `408`, `429`, or `>= 500`), `transientRetryDelayMs` calculates exponential backoff delays (`3000ms`, `6000ms`, `12000ms`) or obeys server `Retry-After` headers up to `maxRetryAfterMs = 30000ms` `[packages/core-agent/src/runtime/llm-service.ts:19-47]()`.
- **Content Array & Tool Compatibility**: `StreamOptions` tracks `contentArrayCompatibility` and `toolsCompatibility` per model key, falling back to string flattening or disabling tools dynamically if a provider rejects complex structured payloads `[packages/core-agent/src/types/llm.ts:89-110]()`.
- **Event Dispatching**: `StreamEvent` definitions cover delta outputs, citations, search states, and tool results, ensuring robust consumer handling across chat UI components `[packages/core-agent/src/types/llm.ts:17-27]()`.

Sources:  
`[packages/core-agent/src/runtime/llm-service.ts:19-162]()`,  
`[packages/core-agent/src/types/llm.ts:17-110]()`

---

## Lifecycle Hooks and Observability

To enhance extensibility and observability, the orchestrator runtime implements lifecycle hooks via `createChatHooks` `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:16]()`. Hooks expose extension points allowing analytics, UI components, and advanced tooling to observe or modify behavior during chat message lifecycle stages.

### Lifecycle Hook Summary

| Hook | Purpose | Location |
|---|---|---|
| `onBeforeMessageComposed` | Hook invoked before constructing the final message array for the LLM request. | `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()` |
| `onStreamEvent` | Emitted for every token/chunk and tooling event during the streaming response from the LLM. | `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()` |
| `onUsage` | Receives token usage statistics (`LlmUsage`) after a completed stream. | `[packages/core-agent/src/types/llm.ts:70-71]()` |

Sources:  
`[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts:1-163]()`,  
`[packages/core-agent/src/types/llm.ts:70-71]()`

---

## Session Persistence and Cloud Synchronization

The `useChatSessionStore` manages conversation history, session metadata, and synchronization between local IndexedDB repositories and remote cloud backends `[packages/stage-ui/src/stores/chat/session-store.ts:66-160]()`.

### Highlights of Session Store

- **IndexedDB Repository**: Uses `chatSessionsRepo` for low-level persistent storage of sessions, indexes, and outbox messages `[packages/stage-ui/src/database/repos/chat-sessions.repo.ts:1-31]()`.
- **Outbox Queue for Cloud Sync**: Sent messages and deletions are enqueued to an outbox persisted in IDB. Failed items retry up to `OUTBOX_MAX_ATTEMPTS = 5` before being flagged for user inspection `[packages/stage-ui/src/stores/chat/session-store.ts:52-59]()`.
- **Multi-Window Coordination**: Synchronization primitives ensure that background sessions and leader-follower tabs coordinate state writes without navigating concurrent active windows `[packages/stage-ui/src/stores/chat/session-store.browser.test.ts:130-164]()`.
- **Reactive Flags**: `outboxPendingCount` tracks unsynced messages to surface sync progress indicators in the UI `[packages/stage-ui/src/stores/chat/session-store.ts:109-115]()`.

### Session Synchronization Workflow Diagram

```mermaid
sequenceDiagram
    participant SessionStore as "useChatSessionStore"
    participant IndexedDB as "chatSessionsRepo"
    participant Cloud as "CloudChatMapper"

    SessionStore->>IndexedDB: "saveSession(sessionId, records)"
    IndexedDB-->>SessionStore: "Resolved"
    SessionStore->>IndexedDB: "enqueueOutbox(entry)"
    SessionStore->>Cloud: "sendMessages(outbox)"
    Cloud-->>SessionStore: "Acknowledgment"
    SessionStore->>IndexedDB: "dequeueOutbox(entry.id)"
```

Sources:  
`[packages/stage-ui/src/stores/chat/session-store.ts:52-160]()`,  
`[packages/stage-ui/src/stores/chat/session-store.browser.test.ts:130-164]()`

---

## Chat History UI and Rendering Pipeline

UI presentation for chat consists of modular Vue components engineered for virtualized rendering:

- **`ChatHistory` (`history.vue`)**: Virtualized list container using `virtua/vue` to render message histories efficiently, managing time separators, overscan limits, and scroll alignment `[packages/stage-ui/src/components/scenarios/chat/components/history.vue:1-110]()`.
- **Message Item Renderers**: 
  - `ChatUserItem`: Renders user messages, supporting Markdown rendering, image previews (`useChatAssetUrls`), voice message players, and reply quotes (`ChatReplyQuote`) `[packages/stage-ui/src/components/scenarios/chat/components/user-item.vue:1-75]()`.
  - `ChatAssistantItem`: Renders model outputs, tool call blocks, and citation slices `[packages/stage-ui/src/components/scenarios/chat/components/history.vue:14]()`.
  - `ChatErrorItem`: Displays error details, stack traces, expansion toggles, and retry actions `[packages/stage-ui/src/components/scenarios/chat/components/error-item.vue:1-46]()`.

### Chat UI Compose-Render Code Entity Mapping Diagram

This diagram bridges natural language interface abstractions to concrete Vue components and store code entities within the chat history rendering pipeline.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HistoryFeed["Virtualised Chat History Feed"]
        UserBubble["User Message Bubble"]
        AssistantBubble["Assistant Response Bubble"]
        ErrorBubble["Error Display Item"]
    end

    subgraph "CodeEntitySpace"
        HistoryVue["ChatHistory in history.vue"]
        UserItemVue["ChatUserItem in user-item.vue"]
        AssistantItemVue["ChatAssistantItem in assistant-item.vue"]
        ErrorItemVue["ChatErrorItem in error-item.vue"]
        ChatStore["useChatStore() in chat.ts"]
        SessionStore["useChatSessionStore() in session-store.ts"]
    end

    HistoryFeed --> HistoryVue
    UserBubble --> UserItemVue
    AssistantBubble --> AssistantItemVue
    ErrorBubble --> ErrorItemVue
    HistoryVue --> UserItemVue
    HistoryVue --> AssistantItemVue
    HistoryVue --> ErrorItemVue
    UserItemVue --> ChatStore
    AssistantItemVue --> ChatStore
    ErrorItemVue --> ChatStore
    ChatStore --> SessionStore
```

Sources:  
`[packages/stage-ui/src/components/scenarios/chat/components/history.vue:1-110]()`,  
`[packages/stage-ui/src/components/scenarios/chat/components/user-item.vue:1-75]()`,  
`[packages/stage-ui/src/components/scenarios/chat/components/error-item.vue:1-46]()`,  
`[packages/stage-ui/src/stores/chat.ts:1-176]()`

---

## References

- `[packages/stage-ui/src/stores/chat.ts]()`
- `[packages/stage-ui/src/stores/chat.contract.test.ts]()`
- `[packages/stage-ui/src/stores/chat/session-store.ts]()`
- `[packages/stage-ui/src/stores/chat/session-store.browser.test.ts]()`
- `[packages/core-agent/src/runtime/chat-orchestrator-runtime.ts]()`
- `[packages/core-agent/src/runtime/llm-service.ts]()`
- `[packages/core-agent/src/types/llm.ts]()`
- `[packages/stage-ui/src/components/scenarios/chat/components/history.vue]()`
- `[packages/stage-ui/src/components/scenarios/chat/components/user-item.vue]()`
- `[packages/stage-ui/src/components/scenarios/chat/components/error-item.vue]()`

---


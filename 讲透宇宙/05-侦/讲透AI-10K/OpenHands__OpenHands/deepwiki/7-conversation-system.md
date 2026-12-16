<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 7 Conversation System · fetched 2026-11-19 -->

# Conversation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/terminal/terminal-empty-state.test.tsx](__tests__/components/terminal/terminal-empty-state.test.tsx)
- [__tests__/contexts/conversation-websocket-context.test.tsx](__tests__/contexts/conversation-websocket-context.test.tsx)
- [__tests__/contexts/conversation-websocket-provider.behavior.test.tsx](__tests__/contexts/conversation-websocket-provider.behavior.test.tsx)
- [__tests__/hooks/use-terminal.test.tsx](__tests__/hooks/use-terminal.test.tsx)
- [src/components/features/terminal/terminal.tsx](src/components/features/terminal/terminal.tsx)
- [src/contexts/conversation-websocket-context.tsx](src/contexts/conversation-websocket-context.tsx)
- [src/hooks/use-terminal.ts](src/hooks/use-terminal.ts)
- [src/routes/conversation.tsx](src/routes/conversation.tsx)
- [src/utils/terminal-commands.ts](src/utils/terminal-commands.ts)

</details>



The Conversation System manages the end-to-end lifecycle of agent interactions, encompassing state persistence, real-time event streaming via WebSockets, and the complex UI orchestration of the conversation panel and main view. It serves as the primary bridge between the user's intent and the Agent Server's execution via `AgentServerConversationService`.

For details on specific subsystems, see the child pages:
- [Conversation Service and Lifecycle](#7.1) — Document `AgentServerConversationService`: `createConversation` pipeline, `sendMessage`, search, fork, switchProfile, `conversation-metadata-store`, child conversation launch, stop/pause mutations.
- [WebSocket and Event Streaming](#7.2) — Document `ConversationWebSocketContext`, `useWebSocket`, `useEventStore`, `streaming-delta-batcher`, status utilities, page-visibility reconnect, and event-service for older events.
- [Conversation Panel and List](#7.3) — Document the `ConversationPanel` sidebar: pagination, filtering, sorting, grouping, tags, pinned/archived conversations, `ConversationCard` and its context menu, preferences store.
- [Conversation Tabs and Main View](#7.4) — Document `ConversationTabs` (chat, files, commits, browser, terminal, planner, usage), tab content containers, context menu, `ConversationName` inline editing, mobile panel pages, right-panel toggle, `canvas-ui` service.
- [Conversation Modals: Skills, Hooks, and System Message](#7.5) — Document the conversation-panel modals: `skills-modal` and sections, `hooks-modal` and `hook-matcher-content`, `plugins-modal`, `system-message-modal`, and conversation workspace boundaries.

---

## System Architecture

The system operates across three primary layers: the REST API Service Layer, the WebSocket Streaming Layer (`ConversationWebSocketContext`), and the State Management Layer (`useEventStore`, `useConversationStore`).

```mermaid
graph TD
    UIComponents["ConversationMain"] -->|"triggers"| UseCreateConversation["useCreateConversation"]
    UseCreateConversation -->|"calls"| AgentServerConversationService["AgentServerConversationService"]
    AgentServerConversationService -->|"REST HTTP"| ASClient["ConversationClient"]
    
    ASWSContext["ConversationWebSocketContext"] -->|"receives frame"| StreamingDeltaBatcher["StreamingDeltaBatcher"]
    StreamingDeltaBatcher -->|"coalesced updates"| UseEventStore["useEventStore"]
    UseEventStore -->|"reactive sync"| UIComponents
```

Sources:
- [src/contexts/conversation-websocket-context.tsx:1-177]()
- [src/routes/conversation.tsx:1-152]()

---

## Conversation Lifecycle and Service

The `AgentServerConversationService` manages the creation, searching, and modification of conversations. It normalizes data from the Agent Server into `AppConversation` objects, handling differences between Local and Cloud backends.

For details, see [Conversation Service and Lifecycle](#7.1).

Sources:
- [src/contexts/conversation-websocket-context.tsx:65-95]()

---

## WebSocket and Event Streaming

Real-time interaction is powered by `ConversationWebSocketContext` and `useWebSocket`. It maintains primary connections for standard agent events and task orchestration, routing incoming frames via `StreamingDeltaBatcher` to update `useEventStore`.

```mermaid
graph LR
    WS["useWebSocket"] -->|"raw message"| Router["routeSessionFrame"]
    Router -->|"delta frame"| Batcher["StreamingDeltaBatcher"]
    Batcher -->|"batch flush"| Store["useEventStore"]
    Store -->|"render"| TerminalView["Terminal / ChatInterface"]
```

For details, see [WebSocket and Event Streaming](#7.2).

Sources:
- [src/contexts/conversation-websocket-context.tsx:1-177]()
- [src/hooks/use-terminal.ts:91-207]()

---

## Conversation Panel and List

The `ConversationPanel` sidebar handles organizational aspects such as pagination, filtering, sorting, grouping, and management of pinned or archived conversations via custom preference stores and card previews.

For details, see [Conversation Panel and List](#7.3).

Sources:
- [src/routes/conversation.tsx:1-43]()

---

## Conversation Tabs and Main View

The main view provides a multi-tab environment (`ConversationTabs`) supporting chat, file management, git commits, browser views, terminals, and planners. The terminal integration relies on `useTerminal` and xterm.js to render command histories and output streams.

For details, see [Conversation Tabs and Main View](#7.4).

Sources:
- [src/components/features/terminal/terminal.tsx:1-35]()
- [src/hooks/use-terminal.ts:91-207]()
- [src/utils/terminal-commands.ts:1-27]()

---

## Conversation Modals: Skills, Hooks, and System Message

Modal dialogs support advanced configurations including the skills modal, hooks modal with matcher content, plugins modal, advanced runtime options, system message edits, and transcript export features.

For details, see [Conversation Modals: Skills, Hooks, and System Message](#7.5).

Sources:
- [src/contexts/conversation-websocket-context.tsx:40-60]()

---


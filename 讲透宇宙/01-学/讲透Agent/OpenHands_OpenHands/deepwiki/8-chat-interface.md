<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 8 Chat Interface · fetched 2026-11-13 -->

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/chat/chat-interface.test.tsx](__tests__/components/chat/chat-interface.test.tsx)
- [__tests__/components/features/chat/pending-user-messages.test.tsx](__tests__/components/features/chat/pending-user-messages.test.tsx)
- [src/components/features/chat/chat-interface.tsx](src/components/features/chat/chat-interface.tsx)
- [src/components/features/chat/pending-user-messages.tsx](src/components/features/chat/pending-user-messages.tsx)

</details>



## Purpose and Scope

The Chat Interface serves as the primary interaction hub between the user and the OpenHands agent runtime [src/components/features/chat/chat-interface.tsx:88-102](). It manages real-time message streams, handles user input (including file uploads, drafts, and commands), and renders complex agent states such as tool executions, reasoning steps, and error banners [src/components/features/chat/chat-interface.tsx:103-147]().

As a parent page, this document provides a high-level overview of the chat subsystems. For detailed technical specifications, refer to the child pages:
- [Chat Interface and Input](#8.1) — Documenting `ChatInterface`, `CustomChatInput`, `InteractiveChatBox`, and draft persistence [src/components/features/chat/chat-interface.tsx:88]().
- [Event Rendering and Message Display](#8.2) — Documenting the event normalization pipeline, `handleEventForUI`, and message list components [src/components/conversation-events/chat/messages.tsx:1-52]().
- [Chat Model Switching and Context Window](#8.3) — Documenting in-conversation model switching, profile pickers, and token context usage [src/components/features/chat/chat-interface.tsx:21-22]().
- [Git Control Bar and File Operations](#8.4) — Documenting `GitControlBar`, diff viewers, and file synchronization hooks [src/components/features/chat/chat-interface.tsx:89]().

Sources:
- [src/components/features/chat/chat-interface.tsx:88-147]()
- [src/components/conversation-events/chat/messages.tsx:1-52]()

---

## Architecture Overview

The chat interface bridges the **Natural Language Space** (user prompts, agent thoughts, conversational responses) with the **Code Entity Space** (underlying agent server events, tool calls, REST queries via `EventService`, and WebSocket synchronization).

### Chat System Architecture
Title: Chat System Architecture and Component Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt / Chat Input"]
        AgentThought["Agent Reasoning / Think Tags"]
        ChatDisplay["Message Stream & Markdown"]
    end

    subgraph "CodeEntitySpace"
        ChatInterface["ChatInterface<br/>(chat-interface.tsx)"]
        InteractiveChatBox["InteractiveChatBox<br/>(interactive-chat-box.tsx)"]
        EventService["EventService<br/>(event-service.api.ts)"]
        EventStore["useEventStore<br/>(use-event-store.ts)"]
        HistoryQuery["useConversationHistory<br/>(use-conversation-history.ts)"]
    end

    UserPrompt -- "Submits via" --> InteractiveChatBox
    InteractiveChatBox -- "Invokes" --> ChatInterface
    ChatInterface -- "Renders stream" --> ChatDisplay
    AgentThought -- "Normalized by" --> EventStore
    EventStore -- "Hydrated by" --> HistoryQuery
    HistoryQuery -- "Calls REST" --> EventService
```

Sources:
- [src/components/features/chat/chat-interface.tsx:88-102]()
- [src/components/features/chat/interactive-chat-box.tsx:1-24]()
- [src/hooks/query/use-conversation-history.ts:1-40]()

---

## Sub-System Overviews

### 1. Chat Interface and Input
The input subsystem coordinates user interaction, supporting rich text prompts, file uploads with validation, draft persistence, and optimistic user message enqueuing via `useOptimisticUserMessageStore` [src/components/features/chat/chat-interface.tsx:45-56](). It provides send and stop mutation controls alongside docked composer targets [src/components/features/chat/chat-interface.tsx:69-102]().
- For details, see [Chat Interface and Input](#8.1).

Sources:
- [src/components/features/chat/chat-interface.tsx:45-102]()
- [src/components/features/chat/pending-user-messages.tsx:1-47]()

### 2. Event Rendering and Message Display
The event display pipeline translates raw WebSocket streams and REST history pages into structured UI components [src/components/conversation-events/chat/messages.tsx:1-52](). It uses event filtering hooks, groups consecutive tool invocations, and renders markdown content alongside error banners [src/components/features/chat/chat-interface.tsx:26-52]().
- For details, see [Event Rendering and Message Display](#8.2).

Sources:
- [src/components/features/chat/chat-interface.tsx:26-52]()
- [src/components/conversation-events/chat/messages.tsx:1-52]()

### 3. Chat Model Switching and Context Window
Users can switch LLM profiles mid-conversation using model selectors or slash commands [src/components/features/chat/chat-interface.tsx:21-22](). This subsystem tracks active models through `useModelStore`, records model switch observations, and displays context window consumption metrics.
- For details, see [Chat Model Switching and Context Window](#8.3).

Sources:
- [src/components/features/chat/chat-interface.tsx:21-22]()
- [src/stores/model-store.ts:1-30]()

### 4. Git Control Bar and File Operations
Embedded directly above or within the chat experience, the git control and file subsystem exposes branch selection, push/pull actions, PR creation triggers, unified diff views, and auto-refresh hooks triggered during file edits [src/components/features/chat/chat-interface.tsx:31-89]().
- For details, see [Git Control Bar and File Operations](#8.4).

Sources:
- [src/components/features/chat/chat-interface.tsx:31-89]()

---

## Event Pipeline and Data Flow

### Event Pipeline Flow
Title: Event Pipeline Flow from Storage to UI Rendering

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        RemoteEventsList["RemoteEventsList<br/>(remote-events-list.ts)"]
        EventServiceAPI["EventService<br/>(event-service.api.ts)"]
        ConversationHistory["useConversationHistory<br/>(use-conversation-history.ts)"]
        LoadOlderEvents["useLoadOlderEvents<br/>(use-load-older-events.ts)"]
    end

    subgraph "NaturalLanguageSpace"
        RenderableUI["Renderable Chat Stream"]
    end

    EventServiceAPI -- "Searches" --> RemoteEventsList
    ConversationHistory -- "Fetches tail" --> EventServiceAPI
    LoadOlderEvents -- "Paginates older" --> EventServiceAPI
    ConversationHistory -- "Seeds events" --> RenderableUI
    LoadOlderEvents -- "Appends older" --> RenderableUI
```

Sources:
- [src/api/event-service/event-service.api.ts:1-50]()
- [src/hooks/query/use-conversation-history.ts:1-50]()
- [src/hooks/use-load-older-events.ts:1-50]()

---


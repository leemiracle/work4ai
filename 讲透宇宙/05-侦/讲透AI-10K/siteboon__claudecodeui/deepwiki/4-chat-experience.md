<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 4 Chat Experience · fetched 2026-11-19 -->

# Chat Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/providers/services/provider-capabilities.service.ts](server/modules/providers/services/provider-capabilities.service.ts)
- [server/modules/providers/services/provider-runtime.service.ts](server/modules/providers/services/provider-runtime.service.ts)
- [src/modules/chat/ChatInterface.tsx](src/modules/chat/ChatInterface.tsx)
- [src/modules/chat/composer/BackgroundSendDialog.tsx](src/modules/chat/composer/BackgroundSendDialog.tsx)
- [src/modules/chat/composer/ChatComposer.tsx](src/modules/chat/composer/ChatComposer.tsx)
- [src/modules/chat/hooks/useChatComposerState.ts](src/modules/chat/hooks/useChatComposerState.ts)
- [src/modules/chat/tests/backgroundSendDialog.test.tsx](src/modules/chat/tests/backgroundSendDialog.test.tsx)
- [src/modules/chat/tests/composerSendCleanupScope.test.ts](src/modules/chat/tests/composerSendCleanupScope.test.ts)
- [src/modules/chat/tests/composerSendOverBackgroundWork.test.ts](src/modules/chat/tests/composerSendOverBackgroundWork.test.ts)
- [src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx](src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx)
- [src/modules/i18n/locales/de/chat.json](src/modules/i18n/locales/de/chat.json)
- [src/modules/i18n/locales/en/chat.json](src/modules/i18n/locales/en/chat.json)
- [src/modules/i18n/locales/es/chat.json](src/modules/i18n/locales/es/chat.json)
- [src/modules/i18n/locales/fr/chat.json](src/modules/i18n/locales/fr/chat.json)
- [src/modules/i18n/locales/it/chat.json](src/modules/i18n/locales/it/chat.json)
- [src/modules/i18n/locales/ja/chat.json](src/modules/i18n/locales/ja/chat.json)
- [src/modules/i18n/locales/ko/chat.json](src/modules/i18n/locales/ko/chat.json)
- [src/modules/i18n/locales/ru/chat.json](src/modules/i18n/locales/ru/chat.json)
- [src/modules/i18n/locales/tr/chat.json](src/modules/i18n/locales/tr/chat.json)
- [src/modules/i18n/locales/zh-CN/chat.json](src/modules/i18n/locales/zh-CN/chat.json)
- [src/modules/i18n/locales/zh-TW/chat.json](src/modules/i18n/locales/zh-TW/chat.json)

</details>



The chat experience module located under `src/modules/chat` (~200 files) provides the primary conversational interface for interacting with AI coding-agent CLIs (`Claude`, `Cursor`, `Codex`, `OpenCode`) [src/modules/chat/ChatInterface.tsx:57-73](). It unifies message composition, transcript rendering, tool output visualization, realtime websocket synchronization, and background message queues into a cohesive workspace shell.

```mermaid
graph TD
    UI["ChatInterface\n(src/modules/chat/ChatInterface.tsx)"]
    Comp["useChatComposerState\n(src/modules/chat/hooks/useChatComposerState.ts)"]
    Pane["ChatMessagesPane\n(src/modules/chat/transcript/ChatMessagesPane.tsx)"]
    Real["useChatRealtimeHandlers\n(src/modules/chat/hooks/useChatRealtimeHandlers.ts)"]
    Store["useSessionStore\n(src/modules/chat/hooks/useSessionStore.ts)"]

    UI --> Comp
    UI --> Pane
    UI --> Real
    Real --> Store
    Pane --> Store
```
*Diagram: Chat Subsystem Architecture and State Flow*

Sources: [src/modules/chat/ChatInterface.tsx:57-73]()

---

## 4.1 Composer and Message Submission

The input subsystem managed by `useChatComposerState` and rendered via `ChatComposer` handles user input, draft persistence, file mentions (`@`), slash commands (`/`), image attachments, and soft-keyboard behavior [src/modules/chat/hooks/useChatComposerState.ts:1-77](), [src/modules/chat/composer/ChatComposer.tsx:138-143](). It supports advanced submission modes including queueing messages for subsequent turns, steering running turns, and spawning side-question forks [src/modules/chat/hooks/useChatComposerState.ts:97-117]().

For details, see [Composer and Message Submission](#4.1).

```mermaid
graph LR
    Input["ChatComposer\n(ChatComposer.tsx)"]
    Hook["useChatComposerState\n(useChatComposerState.ts)"]
    Drafts["chatDrafts\n(src/shared/chatDrafts.ts)"]
    Send["sendMessage\n(WebSocket)"]

    Input -->|"user input"| Hook
    Hook -->|"hydrate/write"| Drafts
    Hook -->|"submit / steer / queue"| Send
```
*Diagram: Composer Input and Submission Lifecycle*

Sources: [src/modules/chat/hooks/useChatComposerState.ts:1-77](), [src/modules/chat/composer/ChatComposer.tsx:138-143]()

---

## 4.2 Transcript Rendering and Message Store

Transcripts are rendered through `ChatMessagesPane` using lazy message rows, a robust message store, and pagination mechanics [src/modules/chat/ChatInterface.tsx:135-165](). It handles smooth scrolling behavior, auto-scroll locking when scrolled up, and full rendering support for Markdown, LaTeX, image attachments, model labels, and compaction summary rows.

For details, see [Transcript Rendering and Message Store](#4.2).

```mermaid
graph TD
    Pane["ChatMessagesPane\n(ChatMessagesPane.tsx)"]
    Store["useSessionStore\n(useSessionStore.ts)"]
    Pagination["loadEarlierMessages\n(useChatSessionState.ts)"]
    
    Pane -->|"reads visible messages"| Store
    Pane -->|"triggers scroll/pagination"| Pagination
```
*Diagram: Transcript Rendering Pipeline*

Sources: [src/modules/chat/ChatInterface.tsx:135-165]()

---

## 4.3 Tool Views and Interactive Panels

Tool outputs and agent actions are visualized via `ToolRenderer`, which groups related tool calls and presents specialized views for bash commands, file edit diffs, task workflows, and question-answer interactions [src/modules/chat/ChatInterface.tsx:47-50](). It also incorporates permission request banners, MCP elicitation panels, and collapsible token usage summaries [src/modules/chat/composer/ChatComposer.tsx:33-36]().

For details, see [Tool Views and Interactive Panels](#4.3).

```mermaid
graph LR
    Renderer["ToolRenderer\n(ToolRenderer.tsx)"]
    Bash["Bash Diff View"]
    Edit["Edit Diff View"]
    MCP["MCP Elicitation Panel"]

    Renderer --> Bash
    Renderer --> Edit
    Renderer --> MCP
```
*Diagram: Tool Rendering Dispatch*

Sources: [src/modules/chat/ChatInterface.tsx:47-50](), [src/modules/chat/composer/ChatComposer.tsx:33-36]()

---

## 4.4 Realtime Handlers and Session Handoff

Realtime event synchronization is driven by `useChatRealtimeHandlers` and WebSocket connection contexts, processing event kinds such as stream deltas, stream ends, and status changes [src/modules/chat/ChatInterface.tsx:75-83](). It manages reconnect catch-up logic, provider selection empty states, and seamless conversation handoffs across provider sessions.

For details, see [Realtime Handlers and Session Handoff](#4.4).

```mermaid
graph TD
    WS["WebSocketContext\n(WebSocketContext.tsx)"]
    Handlers["useChatRealtimeHandlers\n(useChatRealtimeHandlers.ts)"]
    Store["useSessionStore\n(useSessionStore.ts)"]

    WS -->|"event deltas & status"| Handlers
    Handlers -->|"update state"| Store
```
*Diagram: Realtime WebSocket Synchronization*

Sources: [src/modules/chat/ChatInterface.tsx:75-83]()

---

## 4.5 Scheduled and Queued Messages

The scheduled messages subsystem uses repository claimDue semantics and dispatcher polling to manage queued composer messages [src/modules/chat/composer/useScheduledMessages.ts:1-30](). It dispatches `scheduled_messages_changed` events over WebSockets and exposes state via the `useScheduledMessages` hook [src/modules/chat/ChatInterface.tsx:20]().

For details, see [Scheduled and Queued Messages](#4.5).

```mermaid
graph LR
    Hook["useScheduledMessages\n(useScheduledMessages.ts)"]
    Repo["scheduled-messages repository"]
    Dispatcher["Background Dispatcher"]

    Hook --> Repo
    Dispatcher -->|"claimDue semantics"| Repo
```
*Diagram: Scheduled Message Dispatch Flow*

Sources: [src/modules/chat/ChatInterface.tsx:20](), [src/modules/chat/composer/useScheduledMessages.ts:1-30]()

---


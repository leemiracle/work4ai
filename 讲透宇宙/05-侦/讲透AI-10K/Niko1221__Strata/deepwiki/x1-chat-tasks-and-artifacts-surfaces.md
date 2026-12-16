<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · extra page Chat, Tasks and Artifacts Surfaces · fetched 2026-11-19 -->

# Chat, Tasks and Artifacts Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/scripts/chat-growth-proxy.mjs](apps/host/scripts/chat-growth-proxy.mjs)
- [apps/host/scripts/chat-growth.mjs](apps/host/scripts/chat-growth.mjs)
- [apps/host/server/artifacts.mjs](apps/host/server/artifacts.mjs)
- [apps/host/src/components/ArtifactCard.tsx](apps/host/src/components/ArtifactCard.tsx)
- [apps/host/src/components/ArtifactPanel.tsx](apps/host/src/components/ArtifactPanel.tsx)
- [apps/host/src/components/ChatToolbar.tsx](apps/host/src/components/ChatToolbar.tsx)
- [apps/host/src/components/CloudflareDialog.tsx](apps/host/src/components/CloudflareDialog.tsx)
- [apps/host/src/components/CopyBtn.tsx](apps/host/src/components/CopyBtn.tsx)
- [apps/host/src/components/Deliverables.tsx](apps/host/src/components/Deliverables.tsx)
- [apps/host/src/components/SubagentRow.tsx](apps/host/src/components/SubagentRow.tsx)
- [apps/host/src/components/TaskBoard.tsx](apps/host/src/components/TaskBoard.tsx)
- [apps/host/src/lib/deliverables.ts](apps/host/src/lib/deliverables.ts)
- [apps/host/src/lib/draft-view.ts](apps/host/src/lib/draft-view.ts)
- [apps/host/src/lib/use-copy.ts](apps/host/src/lib/use-copy.ts)
- [apps/host/src/screens/Chat.tsx](apps/host/src/screens/Chat.tsx)
- [apps/host/src/screens/Tasks.tsx](apps/host/src/screens/Tasks.tsx)
- [apps/host/src/styles/annotation-fixes.css](apps/host/src/styles/annotation-fixes.css)
- [apps/host/src/styles/board.css](apps/host/src/styles/board.css)
- [apps/host/src/styles/liquid.css](apps/host/src/styles/liquid.css)
- [apps/host/tests/answer-text.test.mjs](apps/host/tests/answer-text.test.mjs)
- [apps/host/tests/chat-details.test.mjs](apps/host/tests/chat-details.test.mjs)
- [apps/host/tests/chat-render-memo.test.mjs](apps/host/tests/chat-render-memo.test.mjs)
- [apps/host/tests/chat-shell.test.mjs](apps/host/tests/chat-shell.test.mjs)
- [apps/host/tests/clipboard-copy.test.mjs](apps/host/tests/clipboard-copy.test.mjs)
- [apps/host/tests/new-chat-button.test.mjs](apps/host/tests/new-chat-button.test.mjs)
- [apps/host/tests/reliability.test.mjs](apps/host/tests/reliability.test.mjs)
- [apps/host/tests/ui-r3.test.mjs](apps/host/tests/ui-r3.test.mjs)

</details>



## Purpose and Scope
This page details the implementation of the three core product interaction surfaces within the Strata Host Web UI (`apps/host/src`): the **Chat Transcript and Composer** (`Chat.tsx`, `ChatToolbar.tsx`), the **Tasks and Board Management** (`Tasks.tsx`, `TaskBoard.tsx`), and the **Deliverables and Artifacts Panel** (`ArtifactPanel.tsx`, `Deliverables.tsx`). It also documents **TimeSkip panels**, the **Liquid Glass and Board styling layers** (`liquid.css`, `board.css`), and the regression test suites (`ui-r3.test.mjs`).

Sources: `[apps/host/src/screens/Chat.tsx:1-830]`, `[apps/host/src/screens/Tasks.tsx:1-96]`, `[apps/host/tests/ui-r3.test.mjs:1-83]()`

---

## 1. Chat Transcript Rendering and Memoization Architecture

The chat interface is hosted in `ChatScreen` (`[apps/host/src/screens/Chat.tsx:52]()`), which monitors active sessions, streaming tokens, user selection text for quoting [`[apps/host/src/screens/Chat.tsx:77-94]()`], parked messages [`[apps/host/src/screens/Chat.tsx:95-102]()`], and persisted drafts [`[apps/host/src/screens/Chat.tsx:103-110]()`].

To prevent excessive main-thread work and DOM garbage collection overhead during high-frequency token streaming (where 10+ turns would otherwise re-render the entire chat history), message rows are wrapped in React's `memo` [`[apps/host/tests/chat-render-memo.test.mjs:11-14]()`]:

```typescript
const Message = memo(MessageView);
```

Furthermore, event handlers passed down to message rows are stabilized using `useMemo` with empty dependency arrays [`[apps/host/tests/chat-render-memo.test.mjs:16-21]()`]:

```typescript
const messageHandlers = useMemo(() => ({
  onEditPrompt,
  onPreview,
  onOpenTimeSkip,
  onOpenLink
}), []);
```

### Natural Language to Code Entity Space: Chat Streaming & Rendering

```mermaid
graph TD
    UserQuery["User Natural Language Prompt"] -->|Streamed SSE/HTTP| StoreQueue[store.ts queueText]
    StoreQueue -->|Batched 90ms Frame| ChatScreen["Chat.tsx (ChatScreen)"]
    ChatScreen -->|Props & Stable Handlers| MemoMessage["MessageView (memo)"]
    MemoMessage -->|Incremental DOM Patch| Transcripts["Chat Transcript Surface"]
```
Sources: `[apps/host/src/screens/Chat.tsx:52-830]`, `[apps/host/tests/chat-render-memo.test.mjs:1-33]()`

---

## 2. Chat Toolbar, Composer, and Subagents

The top of the chat surface is managed by `ChatToolbar` (`[apps/host/src/components/ChatToolbar.tsx:16]()`), which exposes session titles, model selection via `ChatModelPicker` [`[apps/host/src/components/ChatToolbar.tsx:40]()`], a live subagent counter [`[apps/host/src/components/ChatToolbar.tsx:32-35]()`], and access to session options [`[apps/host/src/components/ChatToolbar.tsx:43-46]()`].

- **Subagent Popover**: Displays running vs completed subagents using `SubagentRow` components [`[apps/host/src/components/ChatToolbar.tsx:42]()`], reacting to live state changes (`working`, `completed`, `failed`) [`[apps/host/src/styles/annotation-fixes.css:109-115]()`].
- **Response Settings Drawer**: Accessible via the chat options menu, loading `SamplingDrawer` (`[apps/host/src/components/ChatToolbar.tsx:45]()`) to override parameters like temperature and top-p on a per-session basis.

Sources: `[apps/host/src/components/ChatToolbar.tsx:1-48]`, `[apps/host/src/styles/annotation-fixes.css:100-115]()`

---

## 3. Approval Dock and Safety Gates

Interactive permission prompts are coordinated through `ApprovalDock` and `ApprovalCard` (`[apps/host/src/screens/Chat.tsx:34]()`). When agents attempt restricted operations (file writes outside the workspace, terminal execution, or network requests), the approval dock intercedes, presenting a granular scope selector (`SCOPE`) to allow or deny the transaction before execution resumes.

Sources: `[apps/host/src/screens/Chat.tsx:34]()`

---

## 4. Tasks Surface and TaskBoard

The tasks surface (`TasksScreen` in `[apps/host/src/screens/Tasks.tsx:15]()`) supports two interchangeable presentation views managed via query parameters (`#/tasks?view=board`): the **Schedule view** and the **TaskBoard view** [`[apps/host/src/screens/Tasks.tsx:71-73]()`].

- **Polling and Synchronization**: Polls `/api/tasks` every 3,000 milliseconds and listens to window-level custom events (`strata:tasks`) to keep task states synchronized with background execution [`[apps/host/src/screens/Tasks.tsx:29-44]()`].
- **Execution Controls**: Supports pausing, resuming, deleting, editing, and immediate forced execution (`/api/tasks/{id}/run`) or termination (`/api/tasks/{id}/stop`) [`[apps/host/src/screens/Tasks.tsx:76-82]()`].

### Natural Language to Code Entity Space: Task Management & Background Polling

```mermaid
graph TD
    UserUI["Task Schedule / Board UI"] -->|HTTP GET/PATCH| APIEndpoint["/api/tasks"]
    APIEndpoint -->|JSON Task List| TasksScreen["Tasks.tsx (TasksScreen)"]
    TasksScreen -->|setInterval & strata:tasks| SyncLoop["Background Polling Loop"]
    SyncLoop -->|State Refresh| TaskBoard["TaskBoard.tsx (TaskBoard)"]
```
Sources: `[apps/host/src/screens/Tasks.tsx:15-96]`, `[apps/host/tests/ui-r3.test.mjs:1-83]()`

---

## 5. Deliverables, Artifact Panel, and Cards

Generated assets, source files, and code changes are structured as `Deliverable` and `ActivityGroup` records (`[apps/host/src/lib/deliverables.ts:11-19]()`).

- **ArtifactPanel** (`[apps/host/src/components/ArtifactPanel.tsx:14]()`): A side-by-side preview container supporting Markdown, code snippets, CSV tables, PDFs, and images. It handles asynchronous content fetching with an `AbortController` [`[apps/host/src/components/ArtifactPanel.tsx:40-63]()`] and features exit transition animations governed by the motion system [`[apps/host/tests/chat-details.test.mjs:56-61]()`].
- **FilesSummary** (`[apps/host/src/components/Deliverables.tsx:63]()`): Used when tool runs produce massive file counts (exceeding `COMPACT_FILES_FROM`), aggregating deliveries into folder chips and collapsible summary lists rather than rendering individual cards for hundreds of files.

Sources: `[apps/host/src/components/ArtifactPanel.tsx:1-171]`, `[apps/host/src/lib/deliverables.ts:1-103]`, `[apps/host/src/components/Deliverables.tsx:1-156]()`

---

## 6. TimeSkip Panels and Branching

TimeSkip integration (`TimeSkipPanel`, `TimeSkipWorking` in `[apps/host/src/screens/Chat.tsx:5-7]`) allows users to inspect historical checkpoints, branch conversations from past turns (`branchFrom`), or fast-forward execution states [`[apps/host/src/screens/Chat.tsx:45]()`].

Sources: `[apps/host/src/screens/Chat.tsx:5-7, 45]()`

---

## 7. Styling Systems: `liquid.css` and `board.css`

The visual presentation relies on two primary stylesheet overlays:
- **`liquid.css`** (`[apps/host/src/styles/liquid.css:1-163]()`): Establishes the "liquid glass" design language. It defines ambient warm/cool gradients (`--st-ambient-warm`, `--st-ambient-cool`) [`[apps/host/src/styles/liquid.css:41-49]()`], frosted sidebar navigation panes (`.nav`) with backdrop filtering [`[apps/host/src/styles/liquid.css:82-87]()`], and subtle hover/active interaction washes.
- **`board.css`**: Defines layout geometry, column wrapping, and card drop targets for the `TaskBoard` component.

Sources: `[apps/host/src/styles/liquid.css:1-163]`, `[apps/host/src/styles/board.css:1-1]`

---

## 8. Regression and Test Suites (`ui-r3`)

The `ui-r3` test suite (`[apps/host/tests/ui-r3.test.mjs:1-83]()`) validates core host GUI requirements and component invariants:
1. **Model Page Layout**: Confirms deprecated paragraphs (such as explicit DFlash2 text or picture-reader notes) are absent while maintaining drafting dropdowns [`[apps/host/tests/ui-r3.test.mjs:16-21]()`].
2. **Context Defaults**: Verifies that conversation context defaults to 128K (`DEFAULT_CONTEXT = 131072`) with hardware-tightness warning checks rather than silent refusals [`[apps/host/tests/ui-r3.test.mjs:40-69]()`].
3. **Subagent Empty States**: Asserts correct rendering when zero subagents are recorded [`[apps/host/tests/ui-r3.test.mjs:79-83]()`].

Sources: `[apps/host/tests/ui-r3.test.mjs:1-83]`, `[apps/host/tests/chat-render-memo.test.mjs:1-33]()`

---


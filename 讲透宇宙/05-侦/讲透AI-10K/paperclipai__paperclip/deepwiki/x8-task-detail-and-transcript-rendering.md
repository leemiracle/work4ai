<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page Task Detail and Transcript Rendering · fetched 2026-11-19 -->

# Task Detail and Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [packages/adapter-utils/src/log-redaction.ts](packages/adapter-utils/src/log-redaction.ts)
- [packages/adapters/codex-local/src/ui/parse-stdout.test.ts](packages/adapters/codex-local/src/ui/parse-stdout.test.ts)
- [packages/adapters/codex-local/src/ui/parse-stdout.ts](packages/adapters/codex-local/src/ui/parse-stdout.ts)
- [packages/adapters/cursor-local/src/cli/format-event.ts](packages/adapters/cursor-local/src/cli/format-event.ts)
- [packages/adapters/cursor-local/src/cli/index.ts](packages/adapters/cursor-local/src/cli/index.ts)
- [packages/adapters/cursor-local/src/server/parse.ts](packages/adapters/cursor-local/src/server/parse.ts)
- [packages/adapters/cursor-local/src/shared/stream.ts](packages/adapters/cursor-local/src/shared/stream.ts)
- [packages/adapters/cursor-local/src/ui/parse-stdout.ts](packages/adapters/cursor-local/src/ui/parse-stdout.ts)
- [packages/paperclip-runner/runner/crates/runner-core/src/provider_events.rs](packages/paperclip-runner/runner/crates/runner-core/src/provider_events.rs)
- [packages/paperclip-runner/src/provider-events.test.ts](packages/paperclip-runner/src/provider-events.test.ts)
- [packages/paperclip-runner/src/provider-events.ts](packages/paperclip-runner/src/provider-events.ts)
- [server/src/__tests__/codex-local-adapter.test.ts](server/src/__tests__/codex-local-adapter.test.ts)
- [server/src/__tests__/cursor-local-adapter.test.ts](server/src/__tests__/cursor-local-adapter.test.ts)
- [server/src/adapters/plugin-loader.ts](server/src/adapters/plugin-loader.ts)
- [server/src/services/chat-channels/task-retry-input.ts](server/src/services/chat-channels/task-retry-input.ts)
- [server/src/services/execution-projection-agent-queue.test.ts](server/src/services/execution-projection-agent-queue.test.ts)
- [server/src/services/execution-projection.test.ts](server/src/services/execution-projection.test.ts)
- [server/src/services/execution-projection.ts](server/src/services/execution-projection.ts)
- [ui/src/adapters/cursor-coalescing.test.ts](ui/src/adapters/cursor-coalescing.test.ts)
- [ui/src/adapters/index.ts](ui/src/adapters/index.ts)
- [ui/src/adapters/metadata.ts](ui/src/adapters/metadata.ts)
- [ui/src/adapters/registry.test.ts](ui/src/adapters/registry.test.ts)
- [ui/src/adapters/transcript.test.ts](ui/src/adapters/transcript.test.ts)
- [ui/src/adapters/transcript.ts](ui/src/adapters/transcript.ts)
- [ui/src/components/ActiveAgentsPanel.tsx](ui/src/components/ActiveAgentsPanel.tsx)
- [ui/src/components/IssueChatThread.test.tsx](ui/src/components/IssueChatThread.test.tsx)
- [ui/src/components/IssueChatThread.tsx](ui/src/components/IssueChatThread.tsx)
- [ui/src/components/LiveRunWidget.tsx](ui/src/components/LiveRunWidget.tsx)
- [ui/src/components/TaskChatThread.test.tsx](ui/src/components/TaskChatThread.test.tsx)
- [ui/src/components/TaskChatThread.tsx](ui/src/components/TaskChatThread.tsx)
- [ui/src/components/task-chat/TaskChatComposer.test.tsx](ui/src/components/task-chat/TaskChatComposer.test.tsx)
- [ui/src/components/task-chat/TaskChatComposer.tsx](ui/src/components/task-chat/TaskChatComposer.tsx)
- [ui/src/components/task-chat/TaskChatLiveRunPill.test.tsx](ui/src/components/task-chat/TaskChatLiveRunPill.test.tsx)
- [ui/src/components/task-chat/TaskChatLiveRunPill.tsx](ui/src/components/task-chat/TaskChatLiveRunPill.tsx)
- [ui/src/components/task-chat/TaskChatRunnerTurn.test.tsx](ui/src/components/task-chat/TaskChatRunnerTurn.test.tsx)
- [ui/src/components/task-chat/TaskChatRunnerTurn.tsx](ui/src/components/task-chat/TaskChatRunnerTurn.tsx)
- [ui/src/components/task-chat/TaskChatThreadView.tsx](ui/src/components/task-chat/TaskChatThreadView.tsx)
- [ui/src/components/task-chat/adjacent-errors.ts](ui/src/components/task-chat/adjacent-errors.ts)
- [ui/src/components/task-chat/task-chat-model.ts](ui/src/components/task-chat/task-chat-model.ts)
- [ui/src/components/task-chat/transcript-adapter.test.ts](ui/src/components/task-chat/transcript-adapter.test.ts)
- [ui/src/components/task-chat/transcript-adapter.ts](ui/src/components/task-chat/transcript-adapter.ts)
- [ui/src/components/task-chat/useWaitingToStart.ts](ui/src/components/task-chat/useWaitingToStart.ts)
- [ui/src/components/transcript/RunTranscriptView.test.tsx](ui/src/components/transcript/RunTranscriptView.test.tsx)
- [ui/src/components/transcript/RunTranscriptView.tsx](ui/src/components/transcript/RunTranscriptView.tsx)
- [ui/src/components/transcript/native-run-events.test.ts](ui/src/components/transcript/native-run-events.test.ts)
- [ui/src/components/transcript/native-run-events.ts](ui/src/components/transcript/native-run-events.ts)
- [ui/src/components/transcript/useLiveRunTranscripts.test.tsx](ui/src/components/transcript/useLiveRunTranscripts.test.tsx)
- [ui/src/components/transcript/useLiveRunTranscripts.ts](ui/src/components/transcript/useLiveRunTranscripts.ts)
- [ui/src/fixtures/runTranscriptFixtures.ts](ui/src/fixtures/runTranscriptFixtures.ts)
- [ui/src/lib/issue-chat-messages.test.ts](ui/src/lib/issue-chat-messages.test.ts)
- [ui/src/lib/issue-chat-messages.ts](ui/src/lib/issue-chat-messages.ts)
- [ui/src/pages/IssueDetail.test.tsx](ui/src/pages/IssueDetail.test.tsx)
- [ui/src/pages/IssueDetail.tsx](ui/src/pages/IssueDetail.tsx)
- [ui/src/pages/RunTranscriptUxLab.tsx](ui/src/pages/RunTranscriptUxLab.tsx)
- [ui/storybook/stories/runs-adapters/agent-queue-wait.stories.tsx](ui/storybook/stories/runs-adapters/agent-queue-wait.stories.tsx)

</details>



This page details the frontend architecture and data pipelines that transform low-level runtime execution logs, heartbeat events, and server projections into the unified, interactive task timeline (`IssueDetail` and `TaskChatThread`) inside Paperclip's control plane.

---

## Purpose and Scope

The task timeline is the primary operator surface for inspecting what an agent is doing, reviewing its artifacts, and providing human steering or approval. The rendering pipeline must handle multiple concurrent states:
1. **Durable historical records** (comments, past run outcomes, workspace checkpoints).
2. **Real-time streaming transcripts** (live runner turns, tool calls, stdout/stderr streams).
3. **Execution projections** (interrupted states, handoff previews, blockages).

This page explains how `IssueDetail`, chat components, transcript adapters, and live widgets collaborate to construct this view.

Sources: [ui/src/pages/IssueDetail.tsx:1-160](), [ui/src/components/TaskChatThread.tsx:1-100]()

---

## Data Flow: From Run Events to Timeline Items

The frontend consumes normalized stream chunks from the database (`heartbeat_run_events`) and API endpoints (`/api/heartbeats/...`) and translates them into high-level React UI items via dedicated parsing adapters.

```mermaid
graph TD
    DB["heartbeat_run_events"] -->|"poll/stream"| LiveHook["useLiveRunTranscripts.ts"]
    LiveHook -->|"TranscriptEntry[]"| Adapter["transcript-adapter.ts"]
    Adapter -->|"assembleThreadItems()"| Thread["TaskChatThread.tsx"]
    Thread -->|"render turns"| RunnerTurn["TaskChatRunnerTurn.tsx"]
    Thread -->|"render pills"| LivePill["TaskChatLiveRunPill.tsx"]
```
*Sources: [ui/src/components/TaskChatThread.tsx:40-88](), [ui/src/components/transcript/useLiveRunTranscripts.ts:1-130]()*

1. **Event Ingestion**: The backend writes run progress events to `heartbeat_run_events`.
2. **Hook Polling & Streaming**: `useLiveRunTranscripts` polls or streams chunks associated with active or recent runs [ui/src/components/transcript/useLiveRunTranscripts.ts:1-60]().
3. **Transcript Adaptation**: Raw logs pass through `transcript-adapter.ts` to convert adapter-specific stdout or structured provider events into universal `TaskChatItem` models (`TaskChatTurnItem`, `TaskChatRuntimeRequestItem`, etc.) [ui/src/components/task-chat/transcript-adapter.ts:1-90]().
4. **Assembly**: `TaskChatThread` gathers comments, system notifications, and adapted transcript items into a single interleaved timeline order [ui/src/components/TaskChatThread.tsx:60-80]().

---

## Core UI Components

### `IssueDetail` (`ui/src/pages/IssueDetail.tsx`)
`IssueDetail` acts as the root orchestrator view for an individual task. It manages:
- Layout containment, breadcrumbs, and panel states (side panels, task plug-ins).
- Polling initialization for issue data, comments, attachments, and work products.
- Active run tracking via `resolveIssueActiveRun` [ui/pages/IssueDetail.tsx:150-160]().

### `TaskChatThread` and `IssueChatThread`
These components handle the rendering of the chronological message list, comment composition, and active interaction cards.
- **`TaskChatThread.tsx`**: High-level wrapper that incorporates live runs, plan document pinning, blockers, and coordinator UI integrations [ui/src/components/TaskChatThread.tsx:1-125]().
- **`IssueChatThread.tsx`**: Renders individual chat items, handles markdown parsing, draft storage, and inline action dialogs [ui/src/components/IssueChatThread.tsx:1-100]().

```mermaid
graph TD
    IssueDetail["IssueDetail.tsx"] --> TaskChatThread["TaskChatThread.tsx"]
    TaskChatThread --> IssueChatThread["IssueChatThread.tsx"]
    IssueChatThread --> MarkdownBody["MarkdownBody.tsx"]
    IssueChatThread --> RunnerTurn["TaskChatRunnerTurn.tsx"]
    IssueChatThread --> InteractionCard["TaskChatInteractionCard.tsx"]
```
*Sources: [ui/src/pages/IssueDetail.tsx:30-40](), [ui/src/components/TaskChatThread.tsx:120-130](), [ui/src/components/IssueChatThread.tsx:160-180]()*

---

## Transcript Parsing and Adapters

Adapters isolate core UI logic from provider-specific log formats (e.g., Claude local, Codex local, custom process runners). 

- **`transcript-adapter.ts`**: Contains functions like `transcriptToTaskChatItems`, `assembleThreadItems`, and `attachSettledTurns` to turn flat lists of log entries into structured assistant turns with collapsible reasoning and tool use blocks [ui/src/components/task-chat/transcript-adapter.ts:50-85]().
- **`useLiveRunTranscripts.ts`**: Manages windowed log fetching, buffer parsing limits, and debounced polling intervals for active execution loops [ui/src/components/transcript/useLiveRunTranscripts.ts:20-80]().

---

## Live Run Pills and Runner Turns

When a run is actively executing, the UI surfaces live state indicators:
- **`TaskChatLiveRunPill.tsx`**: Renders concise pill components displaying run duration, active tool counts, and current status badges inside the thread or header [ui/src/components/task-chat/TaskChatLiveRunPill.tsx:1-90]().
- **`TaskChatRunnerTurn.tsx`**: Renders an agent's active execution block, grouping tool calls, thinking outputs, and terminal response states into an expandable container [ui/src/components/task-chat/TaskChatRunnerTurn.tsx:1-60]().

---

## Where to Change It & Investigation Map

| Responsibility | Owning Source File | Key Functions / Classes |
| :--- | :--- | :--- |
| **Page Orchestration & Data Loading** | `ui/src/pages/IssueDetail.tsx` | `IssueDetail`, `getIssueDetailQueryOptions` [ui/src/pages/IssueDetail.tsx:150-160]() |
| **Timeline Assembly & Thread logic** | `ui/src/components/TaskChatThread.tsx` | `TaskChatThread`, `assembleThreadItems` [ui/src/components/TaskChatThread.tsx:60-80]() |
| **Transcript Parsing & Structuring** | `ui/src/components/task-chat/transcript-adapter.ts` | `transcriptToTaskChatItems`, `attachSettledTurns` [ui/src/components/task-chat/transcript-adapter.ts:50-85]() |
| **Live Run Polling** | `ui/src/components/transcript/useLiveRunTranscripts.ts` | `useLiveRunTranscripts` [ui/src/components/transcript/useLiveRunTranscripts.ts:20-60]() |
| **Runner Turn UI** | `ui/src/components/task-chat/TaskChatRunnerTurn.tsx` | `TaskChatRunnerTurn`, `TaskChatRunnerHeader` [ui/src/components/task-chat/TaskChatRunnerTurn.tsx:1-55]() |

### Investigation Steps for Characteristic Failures
1. **Missing Live Log Updates**: Check `useLiveRunTranscripts` polling interval and verify that the run record status is still marked as `running` in the backend API response [ui/src/components/transcript/useLiveRunTranscripts.ts:40-70]().
2. **Malformed Transcript Blocks**: Inspect `transcript-adapter.ts` to ensure raw event kinds (`assistant`, `tool_call`, `stderr`) map correctly to expected `TaskChatItem` discriminators [ui/src/components/task-chat/transcript-adapter.ts:60-80]().
3. **Scroll Jumps During Streaming**: Verify that `captureComposerViewportSnapshot` and `shouldPreserveComposerViewport` correctly lock the view position when new deltas stream in [ui/src/components/IssueChatThread.tsx:190-200]().

---


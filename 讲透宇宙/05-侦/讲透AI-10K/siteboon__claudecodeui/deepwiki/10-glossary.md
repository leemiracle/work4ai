<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/list/claude/claude-session-synchronizer.provider.ts](server/modules/providers/list/claude/claude-session-synchronizer.provider.ts)
- [server/modules/providers/list/claude/claude-sessions.provider.ts](server/modules/providers/list/claude/claude-sessions.provider.ts)
- [server/modules/providers/list/cursor/cursor-runtime.provider.js](server/modules/providers/list/cursor/cursor-runtime.provider.js)
- [server/modules/providers/services/session-conversations-search.service.ts](server/modules/providers/services/session-conversations-search.service.ts)
- [server/modules/providers/tests/claude-api-request-log.test.ts](server/modules/providers/tests/claude-api-request-log.test.ts)
- [server/modules/providers/tests/claude-pasted-content.test.ts](server/modules/providers/tests/claude-pasted-content.test.ts)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/claude-sessions.test.ts](server/modules/providers/tests/claude-sessions.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/services/shell-websocket.service.ts](server/modules/websocket/services/shell-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [server/shared/tests/strip-ansi-sequences.test.ts](server/shared/tests/strip-ansi-sequences.test.ts)
- [server/shared/types.ts](server/shared/types.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)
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
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout CloudCLI (formerly Claude Code UI). It serves as a comprehensive technical reference for onboarding engineers to understand how system concepts map to underlying files, classes, services, and protocol frames.

## Core Architectural Concepts & Identifiers

### App Session ID vs Provider-Native Session ID
- **App Session ID**: The primary canonical identifier assigned by CloudCLI's SQLite database (`sessionsDb`) for a conversation session. Used across frontend routers, websocket communication frames (`chat.send`, `chat.subscribe`), and UI state stores.
- **Provider-Native Session ID**: The identifier generated or expected by the underlying coding-agent CLI/SDK (e.g., Claude's session UUID or JSONL filename, Codex/Cursor/OpenCode session references). 
- **Code Pointer**: Managed in database repositories and session resolution services.
Sources: `server/shared/types.ts:1-1802()`, `src/shared/types.ts:1-2006()`

### Run Registry (`chatRunRegistry`)
- **Definition**: The backend service tracking active run executions per session, managing run admission, event sequencing, buffering, completion scoping, and ensuring background work outlives individual turn executions.
- **Code Pointer**: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`

### Synchronizer
- **Definition**: Background watcher/synchronizer modules that parse provider filesystem stores (e.g., Claude JSONL files, session metadata sidecars) and sync them into CloudCLI's SQLite database (`sessionsDb`).
- **Code Pointer**: `server/modules/providers/list/claude/claude-session-synchronizer.provider.ts`
Sources: `server/modules/providers/tests/claude-sessions.test.ts:1-2289()`

### Provider Facet
- **Definition**: The modular subsystem architecture under `server/modules/providers/` dividing provider capabilities into discrete concerns: runtime, sessions, models, auth, skills, mcp, side-question, and synchronizer.
- **Code Pointer**: `server/modules/providers/`
Sources: `server/shared/types.ts:1-1802()`

Sources: `server/shared/types.ts:1-1802()`, `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `server/modules/providers/tests/claude-sessions.test.ts:1-2289()`

---

## Chat and Interaction Mechanisms

### Steering
- **Definition**: The capability to inject a user message into an actively running turn so the provider reads it during its next tool call or reasoning step without waiting for the entire turn to conclude.
- **Code Pointer**: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/i18n/locales/en/chat.json:1-178()`
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/i18n/locales/en/chat.json:1-178()`

### Side Question
- **Definition**: A lightweight forked sub-conversation or sidechain query launched within a session to answer ancillary questions without disrupting the main prompt/response transcript flow.
- **Code Pointer**: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`

### Background Work & Background Task Summary
- **Definition**: Spawned agents (`local_agent`), workflows (`local_workflow`), or shell commands (`local_bash`) that continue executing in a session after the primary response turn has settled. Tracked via `BackgroundTaskSummary`.
- **Code Pointer**: `src/shared/types.ts:170-189()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`
Sources: `src/shared/types.ts:170-189()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`

### Queued vs Scheduled Message
- **Queued Message**: A message held in the client composer's local queue to be sent automatically immediately after the current turn completes.
- **Scheduled Message**: A persisted message (`ScheduledMessage`) with an ISO timestamp (`scheduledFor`) managed by the scheduled-messages module, allowing messages to fire at a future time.
- **Code Pointer**: `src/shared/types.ts:74-86()`, `src/modules/i18n/locales/en/chat.json:1-178()`
Sources: `src/shared/types.ts:74-86()`, `src/modules/i18n/locales/en/chat.json:1-178()`

### Compaction
- **Definition**: Transcript summarization or compression rows (`CompactionInfo`) used when conversation history exceeds token budget thresholds, condensing older turns while preserving context.
- **Code Pointer**: `server/modules/providers/list/claude/claude-sessions.provider.ts:1-1880()`
Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:1-1880()`

### Transcript Anchor & History Truncation
- **Definition**: Reference identifiers (`anchorId`) used in `history_truncated` events to replace or supersede previously sent message subtrees during session handoffs or edits.
- **Code Pointer**: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`
Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`

Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/i18n/locales/en/chat.json:1-178()`, `src/shared/types.ts:74-189()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`, `server/modules/providers/list/claude/claude-sessions.provider.ts:1-1880()`

---

## Agents, Workflows, and Extensibility

### Subagent Transcript
- **Definition**: Detailed sidechain execution logs and metadata sidecars (`.meta.json`) generated by autonomous subagents spawned during Claude SDK runs, parsed and flattened into the unified message timeline.
- **Code Pointer**: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`
Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`

### Task Notification
- **Definition**: XML-tagged status blocks (`<task-notification>`, `<task-id>`, `<status>completed</status>`) embedded in provider message streams to report asynchronous subagent completion and summaries.
- **Code Pointer**: `server/modules/providers/tests/claude-sessions.test.ts:131-140()`
Sources: `server/modules/providers/tests/claude-sessions.test.ts:131-140()`

### MCP Elicitation
- **Definition**: Model Context Protocol interactive prompting flow where MCP servers request structured input, credentials, or parameters from the user via specialized UI panels.
- **Code Pointer**: `src/modules/i18n/locales/en/chat.json:97-119()`
Sources: `src/modules/i18n/locales/en/chat.json:97-119()`

### Permission Modes
- **Definition**: Security policies regulating agent autonomy (e.g., `default`, `auto`, `acceptEdits`, `bypassPermissions`, `plan`), determining whether tool calls require manual user approval or run autonomously.
- **Code Pointer**: `src/modules/i18n/locales/en/chat.json:139-156()`
Sources: `src/modules/i18n/locales/en/chat.json:139-156()`

### Skills
- **Definition**: Reusable agent capabilities and custom slash commands registered via `.agents` standards and provider configuration formats, available in composer autocomplete and backend execution.
- **Code Pointer**: `src/modules/i18n/locales/en/chat.json:166-175()`
Sources: `src/modules/i18n/locales/en/chat.json:166-175()`

### TaskMaster
- **Definition**: Advanced project management subsystem integrating AI task planning, PRD parsing, and workflow automation.
- **Code Pointer**: `src/shared/types.ts:119-124()`
Sources: `src/shared/types.ts:119-124()`

Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`, `src/modules/i18n/locales/en/chat.json:97-175()`, `src/shared/types.ts:119-124()`

---

## Workspace, State, and Infrastructure

### Worktree Descriptor
- **Definition**: Configuration and path representation for parallel Git worktrees enabling simultaneous checkouts and independent branch operations.
- **Code Pointer**: `src/shared/types.ts:1-2006()`
Sources: `src/shared/types.ts:1-2006()`

### Draft Scope
- **Definition**: Persistent state representing unsubmitted draft text, attachments, and composer metadata stored per session or project.
- **Code Pointer**: `src/shared/types.ts:1-2006()`
Sources: `src/shared/types.ts:1-2006()`

### `session_upserted`
- **Definition**: Realtime server event emitted whenever a session is created, updated, or modified, driving sidebar synchronization and project state updates via `useProjectsState`.
- **Code Pointer**: `src/modules/project-workspace/hooks/useProjectsState.ts`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:65-68()`
Sources: `src/modules/project-workspace/hooks/useProjectsState.ts`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:65-68()`

### PTY Session Key & Reattachment Grace Period
- **Definition**: Unique session identifiers (`PTY session key`) used by the `node-pty` shell websocket service to manage pseudo-terminal instances and allow seamless client reattachment during the grace period.
- **Code Pointer**: `server/modules/websocket/services/shell-websocket.service.ts`
Sources: `server/modules/websocket/services/shell-websocket.service.ts`

### sbx Sandbox
- **Definition**: Containerized execution environment (Docker sandbox mode) securing CLI agent tool runs and shell commands.
- **Code Pointer**: `src/shared/types.ts:1-2006()`
Sources: `src/shared/types.ts:1-2006()`

Sources: `src/shared/types.ts:1-2006()`, `src/modules/project-workspace/hooks/useProjectsState.ts`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:65-68()`, `server/modules/websocket/services/shell-websocket.service.ts`

---

## Natural Language to Code Entity Mapping

### Diagram 1: Realtime Event Flow and Session Synchronization
```mermaid
graph TD
    Client["Frontend UI (useChatRealtimeHandlers.ts)"] -->|"chat.send / chat.subscribe"| WS["WebSocket Gateway (chat-websocket.service.ts)"]
    WS --> Registry["Run Registry (chat-run-registry.service.ts)"]
    Registry --> Runtime["Provider Runtime Gateway (claude-runtime.provider.ts)"]
    Runtime --> Synchronizer["Session Synchronizer (claude-session-synchronizer.provider.ts)"]
    Synchronizer --> DB["SQLite Sessions Database (sessionsDb)"]
    DB -->|"session_upserted"| State["Projects State (useProjectsState.ts)"]
    State --> Client
```
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`, `src/modules/project-workspace/hooks/useProjectsState.ts`

### Diagram 2: Subagent Transcript and Task Notification Pipeline
```mermaid
graph LR
    Subagent["Claude SDK Subagent"] -->|"Writes JSONL & .meta.json"| Transcripts["Subagent Transcripts (~/subagents/)"]
    Transcripts --> SessionsProv["Claude Sessions Provider (claude-sessions.provider.ts)"]
    SessionsProv -->|"readClaudeSubagentTranscript"| Unifier["Message Unification & Normalization"]
    Unifier --> UI["Transcript Rendering (ChatMessagesPane)"]
    Parent["Parent Session Stream"] -->|"<task-notification>"| Notif["Task Notification Parser"]
    Notif --> Background["Background Task Tracker"]
    Background --> UI
```
Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`
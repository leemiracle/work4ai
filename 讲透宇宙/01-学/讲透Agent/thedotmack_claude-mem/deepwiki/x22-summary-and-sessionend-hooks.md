<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Summary and SessionEnd Hooks · fetched 2026-11-13 -->

# Summary and SessionEnd Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [src/services/integrations/TelegramWrapupNotifier.ts](src/services/integrations/TelegramWrapupNotifier.ts)
- [src/services/worker/events/SessionEventBroadcaster.ts](src/services/worker/events/SessionEventBroadcaster.ts)
- [src/services/worker/session/SessionCompletionHandler.ts](src/services/worker/session/SessionCompletionHandler.ts)
- [tests/integrations/telegram-wrapup-notifier.test.ts](tests/integrations/telegram-wrapup-notifier.test.ts)
- [tests/services/sqlite/session-store-mark-completed.test.ts](tests/services/sqlite/session-store-mark-completed.test.ts)
- [tests/worker/agents/response-processor-wrapup.test.ts](tests/worker/agents/response-processor-wrapup.test.ts)
- [tests/worker/http/session-end-route.test.ts](tests/worker/http/session-end-route.test.ts)
- [tests/worker/session-manager-wrapup.test.ts](tests/worker/session-manager-wrapup.test.ts)

</details>



This page documents the session summarization, resource cleanup, and optional notification delivery executed at the end of a session turn via the Stop (Summary) and SessionEnd hooks.

---

## Overview

When an AI agent session concludes, the system captures the final state, summarizes the conversation, finalizes the database state, and optionally dispatches session wrap-up metrics. This is orchestrated through lifecycle hook handlers (`summarizeHandler` and SessionEnd routes) interfacing with either the Worker Service or the Server runtime.

| Hook Component | Execution Timing | Purpose | Timeout |
|:---|:---|:---|:---|
| **Stop Hook** | Post-turn completion | Primary engine for session summarization and turn finalization. | 120s [plugin/hooks/hooks.json:56]() |
| **SessionEnd Route** | Session teardown / clear | Triggers cleanup, session completion, and optional Telegram wrap-up delivery. | N/A (HTTP endpoint) [src/services/worker/http/routes/SessionRoutes.ts:15-21]() |

**Sources:** [src/cli/handlers/summarize.ts:54-55](), [src/services/worker/http/routes/SessionRoutes.ts:15-21]()

---

## Summarize Handler (Stop Hook)

The `summarizeHandler` defined in `src/cli/handlers/summarize.ts` processes the end of an interactive turn.

### 1. Extraction and Sanitization
*   **Assistant Message Resolution:** If `input.lastAssistantMessage` is supplied, it is used directly; otherwise, the handler extracts the last turn from the transcript path using `extractLastAssistantTurn` and retrieves the model via `extractLastAssistantModel` [src/cli/handlers/summarize.ts:88-106]().
*   **Tag Stripping:** All extracted dialogue is passed through `stripMemoryTags` to strip internal XML control markers prior to summary queuing [src/cli/handlers/summarize.ts:89](), [src/cli/handlers/summarize.ts:100]().
*   **Guard Rails:** Sub-agent contexts (`input.agentId`) and un-tracked projects (`shouldTrackProject`) bypass summarization [src/cli/handlers/summarize.ts:56-58](), [src/cli/handlers/summarize.ts:67-74]().

### 2. Runtime Dispatch
The handler resolves the active execution context via `resolveRuntimeContext` [src/cli/handlers/summarize.ts:127]():
*   **Server Runtime:** Calls `runtime.client.startSession` (idempotent), logs the final `assistant_message` event via `runtime.client.recordEvent`, and closes the session via `runtime.client.endSession` [src/cli/handlers/summarize.ts:27-49]().
*   **Worker Runtime:** Dispatches a `POST` request to `/api/sessions/summarize` containing `contentSessionId`, `last_assistant_message`, `platformSource`, `observedModel`, and `observedBilling` [src/cli/handlers/summarize.ts:150-160]().

**Sources:** [src/cli/handlers/summarize.ts:18-52](), [src/cli/handlers/summarize.ts:54-160]()

---

## SessionEnd and Wrap-up Delivery

Session teardown messages received by the worker route (`/api/sessions/session-end`) trigger cleanup and optional Telegram wrap-ups through `SessionManager` and `TelegramWrapupNotifier`.

*   **Session State Lookup:** The worker maps the external `contentSessionId` and `platformSource` to an internal `sessionDbId` using `SessionStore.findSessionDbIdByContentSessionId` [tests/worker/http/session-end-route.test.ts:112-120]().
*   **Wrap-up Queuing:** `SessionManager.requestSessionWrapup` marks the session and arms a grace timer (`SESSION_END_WRAPUP_GRACE_MS`) to allow pending generations to settle before dispatching [tests/worker/session-manager-wrapup.test.ts:134-145]().
*   **Formatting and Transport:** `deliverSessionWrapup` fetches the latest stored summary, formats it using the active provider model (`TelegramWrapupFormatter`), escapes output via `formatWrapupMessage`, and sends the message to the configured chat route [src/services/integrations/TelegramWrapupNotifier.ts:153-186](), [src/services/integrations/TelegramWrapupNotifier.ts:188-207](), [tests/worker/http/session-end-route.test.ts:61-84]().

**Sources:** [src/services/integrations/TelegramWrapupNotifier.ts:153-207](), [tests/worker/http/session-end-route.test.ts:61-138](), [tests/worker/session-manager-wrapup.test.ts:134-176]()

---

## Session Finalization and Cleanup

The `SessionCompletionHandler` in `src/services/worker/session/SessionCompletionHandler.ts` manages database and in-memory cleanup when a session terminates.

1.  **Duplicate Guard:** Validates that the session exists in `SessionStore` and is not already marked as `completed` [src/services/worker/session/SessionCompletionHandler.ts:17-25]().
2.  **Database Persistence:** Updates the SQLite session status to `completed` via `SessionStore.markSessionCompleted` [src/services/worker/session/SessionCompletionHandler.ts:27]().
3.  **Event Broadcasting:** Triggers `SessionEventBroadcaster.broadcastSessionCompleted` to notify connected UI clients via Server-Sent Events (SSE) [src/services/worker/session/SessionCompletionHandler.ts:33]().

**Sources:** [src/services/worker/session/SessionCompletionHandler.ts:7-37]()

---

## Data Flow and Architecture

The following diagrams bridge the natural language output space (AI turn completion) to the code entity execution space.

### Summary and SessionEnd Execution Flow

```mermaid
sequenceDiagram
    participant NL as "NaturalLanguageSpace (Claude Code Turn)"
    participant H as "summarizeHandler (src/cli/handlers/summarize.ts)"
    participant W as "WorkerService / HTTP API (/api/sessions/summarize)"
    participant SM as "SessionManager (src/services/worker/SessionManager.ts)"
    participant SCH as "SessionCompletionHandler (src/services/worker/session/SessionCompletionSessionCompletionHandler.ts)"
    participant DB as "SessionStore (src/services/sqlite/SessionStore.ts)"

    NL->>H: "Stop hook execution (transcriptPath, lastAssistantMessage)"
    H->>H: "extractLastAssistantTurn() & stripMemoryTags()"
    H->>W: "POST /api/sessions/summarize"
    W->>SM: "queueSummarize(contentSessionId)"
    SM->>SCH: "finalizeSession(sessionDbId)"
    SCH->>DB: "markSessionCompleted(sessionDbId)"
    SCH->>W: "broadcastSessionCompleted(sessionDbId)"
    W-->>H: "JSON Response { status: 'queued' }"
    H-->>NL: "HookResult { continue: true, suppressOutput: true }"
```

**Sources:** [src/cli/handlers/summarize.ts:54-160](), [src/services/worker/session/SessionCompletionHandler.ts:7-37]()

### Component Hierarchy and Teardown Pipeline

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        S1["User Prompt / Assistant Turn"]
        S2["Session Close / Clear Event"]
    end

    subgraph "CodeEntitySpace — Hook Handlers"
        H1["summarizeHandler [src/cli/handlers/summarize.ts]"]
        H2["SessionRoutes [src/services/worker/http/routes/SessionRoutes.ts]"]
    end

    subgraph "CodeEntitySpace — Orchestration & Delivery"
        SM["SessionManager [src/services/worker/SessionManager.ts]"]
        TW["deliverSessionWrapup [src/services/integrations/TelegramWrapupNotifier.ts]"]
        SCH["SessionCompletionHandler [src/services/worker/session/SessionCompletionHandler.ts]"]
    end

    subgraph "CodeEntitySpace — Persistence & Events"
        DB["SessionStore [src/services/sqlite/SessionStore.ts]"]
        EB["SessionEventBroadcaster [src/services/worker/events/SessionEventBroadcaster.ts]"]
    end

    S1 --> H1
    S2 --> H2
    H1 --> SM
    H2 --> SM
    SM --> SCH
    SM --> TW
    SCH --> DB
    SCH --> EB
```

**Sources:** [src/cli/handlers/summarize.ts:54-160](), [src/services/worker/http/routes/SessionRoutes.ts:1-58](), [src/services/worker/SessionManager.ts:1-123](), [src/services/integrations/TelegramWrapupNotifier.ts:188-284](), [src/services/worker/session/SessionCompletionHandler.ts:7-37]()

---


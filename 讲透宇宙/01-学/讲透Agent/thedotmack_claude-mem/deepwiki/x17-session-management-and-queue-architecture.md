<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Session Management and Queue Architecture · fetched 2026-11-13 -->

# Session Management and Queue Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)
- [src/services/worker/retry.ts](src/services/worker/retry.ts)
- [tests/worker/llm-timeout.test.ts](tests/worker/llm-timeout.test.ts)
- [tests/worker/reactive-quota-abort-reason.test.ts](tests/worker/reactive-quota-abort-reason.test.ts)

</details>



This page explains the in-memory session state (`ActiveSession`), the dual-layer queue architecture (`SessionMessageBuffer`), asynchronous message processing, and the claim-confirm pattern used to guarantee reliable processing across agent interactions.

For the HTTP endpoints that trigger session operations, see [3.2.1](). For the AI agents that consume from the queue, see [3.3](). For crash recovery and startup replay of pending work, see [6.3]().

---

## Overview

Each lifecycle event arriving from an integrated IDE hook—such as a tool use observation or a summarize request—must be processed exactly once by an active AI agent. The architecture achieves this with three cooperating layers:

1. **In-memory `ActiveSession`** — Fast, mutable state tracking a live session's abort controller, token counters, generator handle, and conversation history [src/services/worker-types.ts:9-89]().
2. **`SessionMessageBuffer`** — A per-session in-RAM buffer managing deduplication and providing an async iterator (`drain`) for model generators [src/services/worker/SessionManager.ts:13-17]().
3. **Durable SQLite Store** — The `SessionStore` provides persistent storage for session metadata, observations, and prompts, enabling recovery across restarts [src/services/sqlite/SessionStore.ts:165-192]().

The `SessionManager` coordinates these components, routing incoming hook payloads to buffers while orchestrating generator coroutines [src/services/worker/SessionManager.ts:12-161]().

Sources: [src/services/worker-types.ts:9-89](), [src/services/worker/SessionManager.ts:12-17](), [src/services/sqlite/SessionStore.ts:165-192]()

---

## The `ActiveSession` Object

`ActiveSession` represents the runtime state of a monitored IDE session. It resides in memory inside the `SessionManager.sessions` map (keyed by SQLite primary key `sessionDbId`) [src/services/worker/SessionManager.ts:14]().

**Definition:** [src/services/worker-types.ts:9-89]()

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `sessionDbId` | `number` | SQLite primary key in `sdk_sessions` [src/services/worker-types.ts:10]() |
| `contentSessionId` | `string` | The IDE session identifier received from hooks [src/services/worker-types.ts:11]() |
| `memorySessionId` | `string \| null` | SDK-assigned session identifier used for conversation resume [src/services/worker-types.ts:12]() |
| `project` | `string` | Working directory / project path [src/services/worker-types.ts:13]() |
| `userPrompt` | `string` | Most recent user prompt text [src/services/worker-types.ts:15]() |
| `abortController` | `AbortController` | Signals the running AI agent coroutine to terminate [src/services/worker-types.ts:16]() |
| `generatorPromise` | `Promise<void> \| null` | Handle to the running agent generator; `null` when idle [src/services/worker-types.ts:17]() |
| `conversationHistory` | `ConversationMessage[]` | Multi-turn transcript history supporting provider switches [src/services/worker-types.ts:24]() |
| `currentProvider` | `string \| null` | Identifier of the active agent provider (`claude`, `gemini`, `openrouter`) [src/services/worker-types.ts:25]() |
| `consecutiveContextOverflows` | `number` | Tracks token limit rejections to trigger recycling or pausing [src/services/worker-types.ts:46]() |

When a session is initialized after a worker restart, `memorySessionId` is intentionally cleared to ensure a fresh SDK context is captured, avoiding stale resume errors [src/services/worker/SessionManager.ts:102-108]().

Sources: [src/services/worker-types.ts:9-89](), [src/services/worker/SessionManager.ts:12-161]()

---

## `SessionMessageBuffer` and Queue Architecture

The `SessionMessageBuffer` handles immediate observation enqueueing and tool-use deduplication in memory [src/services/worker/SessionManager.ts:17-18]().

### Deduplication and FIFO Ingestion
Messages are queued per session and processed in FIFO order. If a `toolUseId` is provided in a `PendingMessage`, the buffer checks against seen identifiers to suppress redundant ingestions [src/services/worker-types.ts:91-102]().

### Async Iterator (`drain`)
Agent providers consume queued items by calling the `drain()` method on the buffer. If no generator is currently active, `SessionRoutes` calls `ensureGeneratorRunning` to spawn the worker coroutine using the selected provider [src/services/worker/http/routes/SessionRoutes.ts:76-134](), [src/services/worker/SessionManager.ts:13-17]().

Sources: [src/services/worker-types.ts:91-102](), [src/services/worker/SessionManager.ts:17-18](), [src/services/worker/http/routes/SessionRoutes.ts:76-134]()

---

## Claim-Confirm Pattern

To prevent message loss and handle failures safely, the system implements a **Claim-Confirm** pattern:

1. **Claim:** When an agent generator yields a message from the buffer, its identifier is appended to `ActiveSession.claimedMessageIds` [src/services/worker-types.ts:23]().
2. **Confirm:** Upon successful XML parsing and SQLite persistence via `ResponseProcessor`, `confirmClaimedMessages()` removes the processed messages from the RAM buffer [src/services/worker/agents/ResponseProcessor.ts:22-29]()
3. **Reset:** If an error occurs (such as missing IDs or quota limits), claimed messages are reset back to the pending queue via `resetProcessingToPending()` [src/services/worker/SessionManager.ts:12-21]().

**Message Lifecycle State Machine**

```mermaid
stateDiagram-v2
    direction TB
    state "Buffered" as Buffered
    state "Claimed" as Claimed
    state "Confirmed" as Confirmed
    state "ResetToPending" as ResetToPending

    [*] --> Buffered: "SessionManager.queueObservation()"
    Buffered --> Claimed: "Iterator Drain / drain()"
    Claimed --> Confirmed: "ResponseProcessor Store Success"
    Claimed --> ResetToPending: "Missing ID or Quota / Error"
    ResetToPending --> Buffered: "Re-queue Messages"
    Confirmed --> [*]: "Removed from RAM Buffer"
```

Sources: [src/services/worker-types.ts:23](), [src/services/worker/SessionManager.ts:12-21](), [src/services/worker/agents/ResponseProcessor.ts:22-29]()

---

## `SessionManager` Orchestration

`SessionManager` acts as the central orchestrator maintaining runtime sessions and the underlying message buffers.

**Session Management Component Relationships**

```mermaid
classDiagram
    class SessionManager {
        -Map sessions
        -SessionMessageBuffer buffer
        -DatabaseManager dbManager
        +initializeSession(sessionDbId) ActiveSession
        +queueObservation(sessionDbId, data)
        +confirmClaimedMessages(sessionDbId)
        +resetProcessingToPending(sessionDbId)
    }

    class SessionMessageBuffer {
        -Map queues
        -Map seenToolUseIds
        +enqueue(sessionDbId, message)
        +getPendingCount(sessionDbId)
        +drain(sessionDbId)
    }

    class ResponseProcessor {
        +processAgentResponse(text, session, ...)
    }

    SessionManager --> ActiveSession : "manages"
    SessionManager --> SessionMessageBuffer : "owns"
    ResponseProcessor ..> SessionManager : "calls confirmClaimedMessages"
    ResponseProcessor ..> SessionManager : "calls resetProcessingToPending"
```

Sources: [src/services/worker/SessionManager.ts:12-161](), [src/services/worker/agents/ResponseProcessor.ts:22-29]()

---

## Data Flow and Execution Architecture

This sequence bridges the natural language space (IDE tool observations and hooks) to the internal code execution path in the worker service.

**Natural Language to Code Entity Space Flow**

```mermaid
sequenceDiagram
    participant Hook as "Claude Code Hook"
    participant Routes as "SessionRoutes.ts"
    participant SM as "SessionManager.ts"
    participant Agent as "ClaudeProvider.ts"
    participant RP as "ResponseProcessor.ts"
    participant Store as "SessionStore.ts"

    Note over Hook, Store: "Natural Language Event" -> "Code Entities"
    Hook->>Routes: POST /api/sessions/observations
    Routes->>SM: queueObservation(sessionDbId, data)
    Routes->>Routes: ensureGeneratorRunning(sessionDbId)
    Routes->>Agent: startGeneratorWithProvider(session, provider)
    Agent->>SM: buffer.drain(sessionDbId)
    SM-->>Agent: yield PendingMessage
    Agent->>RP: processAgentResponse(text, session)
    RP->>Store: storeObservations(memorySessionId, ...)
    RP->>SM: confirmClaimedMessages(sessionDbId)
```

### Resilience, Timeouts, and Error Recovery
* **Per-Attempt Deadlines:** LLM provider requests operate under configurable timeouts resolved via `resolveLlmTimeoutMs()`, preventing hung connections from locking worker threads [src/services/worker/retry.ts:68-94]().
* **Reactive Error Classification:** Errors like HTTP 429s or rate limits are classified via `ClassifiedProviderError` and assign preserving abort reasons (e.g., `quota:quota_exhausted`) rather than prematurely finalizing sessions [src/services/worker/retry.ts:103-125]()
* **Session Completion:** The `SessionCompletionHandler` finalizes sessions in the database and broadcasts termination events via SSE upon session teardown [src/services/worker-service.ts:97]().

Sources: [src/services/worker-service.ts:97](), [src/services/worker/http/routes/SessionRoutes.ts:76-134](), [src/services/worker/SessionManager.ts:12-161](), [src/services/worker/retry.ts:68-125]()

---


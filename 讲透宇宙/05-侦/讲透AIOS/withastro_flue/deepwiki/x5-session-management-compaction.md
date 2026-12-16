<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · extra page Session Management & Compaction · fetched 2026-11-16 -->

# Session Management & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/reference/streaming-protocol.md](apps/docs/src/content/docs/reference/streaming-protocol.md)
- [apps/docs/src/content/docs/sdk/flue-client.md](apps/docs/src/content/docs/sdk/flue-client.md)
- [apps/www/package.json](apps/www/package.json)
- [examples/chat-sdk/package.json](examples/chat-sdk/package.json)
- [examples/hello-world/package.json](examples/hello-world/package.json)
- [examples/react-chat/package.json](examples/react-chat/package.json)
- [packages/runtime/src/cloudflare/workers-ai-provider.ts](packages/runtime/src/cloudflare/workers-ai-provider.ts)
- [packages/runtime/src/compaction.ts](packages/runtime/src/compaction.ts)
- [packages/runtime/src/conversation-projections.ts](packages/runtime/src/conversation-projections.ts)
- [packages/runtime/src/conversation-public.ts](packages/runtime/src/conversation-public.ts)
- [packages/runtime/src/conversation-records.ts](packages/runtime/src/conversation-records.ts)
- [packages/runtime/src/conversation-reducer.ts](packages/runtime/src/conversation-reducer.ts)
- [packages/runtime/src/conversation-writer.ts](packages/runtime/src/conversation-writer.ts)
- [packages/runtime/src/runtime/providers.ts](packages/runtime/src/runtime/providers.ts)
- [packages/sdk/src/public/conversation-stream.ts](packages/sdk/src/public/conversation-stream.ts)
- [packages/sdk/src/public/conversation.ts](packages/sdk/src/public/conversation.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details how Flue manages agent session lifecycles, persists conversation history through durable record streams, and handles long-running interactions via an automated context compaction system and durable submission protocol.

---

## 1. Overview & Session Architecture

In Flue, a **Session** is the primary unit of interaction between a user (or trigger) and an agent instance. It maintains conversation state, manages the underlying LLM harness, and coordinates persistence via a `ConversationStreamStore` [packages/runtime/src/runtime/conversation-stream-store.ts](). As conversations grow, Flue uses an automated **Compaction** system to summarize historical context and track file operations without context window overflow.

The core execution coordinates through the `Session` class [packages/runtime/src/session.ts](), wrapping agent execution models from `@earendil-works/pi-agent-core` [packages/runtime/src/session.ts:15]().

Title: Session Data Flow & Code Entities
```mermaid
sequenceDiagram
    participant SDK as "FlueClient (@flue/sdk)"
    participant App as "createAgentRouter() (flue-app.ts)"
    participant Coord as "NodeAgentCoordinator (agent-coordinator.ts)"
    participant Sess as "Session (session.ts)"
    participant Writer as "ConversationRecordWriter (conversation-writer.ts)"
    participant Store as "ConversationStreamStore (conversation-stream-store.ts)"

    SDK->>App: "send(DeliveredMessage)"
    App->>Coord: "admitDispatch()"
    Coord->>Store: "appendBatch(submission_admitted)"
    Coord->>Sess: "processSubmissionInput()"
    Sess->>Writer: "append(user_message)"
    Sess->>Sess: "runAgentLoop()"
    Note over Sess: "Render -> Inference -> Tool"
    Sess->>Writer: "append(assistant_message_started)"
    Sess->>Coord: "settle()"
    Coord->>Store: "appendBatch(submission_settled)"
```
Sources: [packages/runtime/src/session.ts:311](), [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/node/agent-coordinator.ts:107](), [packages/runtime/src/conversation-writer.ts:140-150]()

Sources: [packages/runtime/src/session.ts](), [packages/runtime/src/runtime/conversation-stream-store.ts](), [packages/runtime/src/node/agent-coordinator.ts](), [packages/runtime/src/conversation-writer.ts]()

---

## 2. The Agent Loop & State Management

The execution engine follows a strict four-phase agent loop: **render → inference → tool execution → settlement**.

1. **Render**: The agent function executes, invoking hooks like `useTool`, `useModel`, and `useDataWriter` to assemble the active turn configuration.
2. **Inference**: The runtime builds a `CanonicalContext` from the `ReducedConversationState` [packages/runtime/src/conversation-reducer.ts:130]() and submits model requests via the active provider [packages/runtime/src/runtime/providers.ts:31]().
3. **Tool Execution**: Tool calls are dispatched and executed. Tools marked with `durable: true` utilize `ctx.step` and `step.do()` to memoize side effects.
4. **Settlement**: The submission concludes when the model returns a terminal stop reason or a terminal tool completes.

### Conversation Projections & Reducers
Instead of reading raw append-only logs on every turn, Flue projects raw `ConversationRecord` arrays into a `ReducedInstanceState` using `reduceConversationRecords` [packages/runtime/src/conversation-reducer.ts:9](). The `ReducedConversationState` [packages/runtime/src/conversation-reducer.ts:130]() maintains active branches, in-progress assistant messages, tool outcome caches, and response metadata.

Title: Conversation Reduction & Projection
```mermaid
flowchart TD
    Raw["Raw ConversationRecord Stream"] --> Reducer["reduceConversationRecords() (conversation-reducer.ts)"]
    Reducer --> State["ReducedInstanceState (conversation-reducer.ts)"]
    State --> Projected["ReducedConversationState (conversation-reducer.ts)"]
    Projected --> UI["projectConversationUi() (conversation-projections.ts)"]
    UI --> Snapshot["AgentConversationSnapshot (conversation-public.ts)"]
```
Sources: [packages/runtime/src/conversation-reducer.ts:1-183](), [packages/runtime/src/conversation-projections.ts:1-150](), [packages/runtime/src/conversation-public.ts:32-48]()

Sources: [packages/runtime/src/conversation-reducer.ts](), [packages/runtime/src/conversation-projections.ts](), [packages/runtime/src/conversation-public.ts]()

---

## 3. Compaction System & File Operation Tracking

Compaction prevents context exhaustion by summarizing older conversation segments when token counts exceed safety thresholds [packages/runtime/src/compaction.ts:172-181]().

### Trigger Modes & Configuration
* **Threshold Compaction**: Evaluated via `shouldCompact()` when estimated context tokens exceed `contextWindow - reserveTokens` [packages/runtime/src/compaction.ts:172-181](). Default thresholds are computed dynamically via `deriveCompactionDefaults()` [packages/runtime/src/compaction.ts:53-74]().
* **Overflow Recovery**: Triggered automatically when the LLM returns a context overflow status (`isContextOverflow`) [packages/runtime/src/compaction.ts:20](), executing emergency summarization before retrying the inference turn.

### File-Op Tracking
During compaction and conversation reduction, file modifications and read operations are tracked via `FileOps` structures [packages/runtime/src/compaction.ts:185-189]() extracted from assistant tool calls (`read`, `write`, `edit`), preserving workspace state context across summary boundaries.

Sources: [packages/runtime/src/compaction.ts:1-204]()

---

## 4. Durable Submissions, Join Protocol & Deadlines

Flue guarantees that admitted work reaches a terminal state through persistent submission tracking and admission pipelines.

### Submission Lifecycle & Classification
The persisted state of any input is classified using `classifySubmissionState()` [packages/runtime/src/submission-state.ts](), which analyzes active-path entries following a submission record to determine if execution is completed, interrupted, or requires a recovery resume mode (`input_only`, `tool_results`, `stream_continuation`, `overflow`, or `aborted_partial`) [packages/runtime/src/submission-state.ts:94-101]().

### Join Protocol & Deadline Enforcement
* **Join Protocol**: Direct deliveries arriving while an agent is busy are absorbed at turn boundaries via join sources, preventing stale model execution.
* **Deadline Enforcement**: Timed executions evaluate the `enforce_deadline` FlueEvent to trigger force-settlement and handle graceful termination of long-running sessions.

Sources: [packages/runtime/src/submission-state.ts:1-485]()

---

## 5. Delegation, Task Spawning & Sandbox Swapping

Agents can spawn child tasks and delegate execution to subagents.

* **Task Delegation**: `useSubagent` registers child capabilities called via the built-in `task` tool [packages/runtime/src/hooks/use-subagent.ts](). The runtime spawns isolated `TaskSession` scopes [packages/runtime/src/session-identity.ts]().
* **Environment Swapping**: `SessionEnvSlot` enables mid-conversation sandbox swapping. When an agent invokes `useSandbox()` with a new factory, subsequent tool executions seamlessly transition to the new environment without breaking the parent session continuity.

Sources: [packages/runtime/src/session.ts](), [packages/runtime/src/session-identity.ts](), [packages/runtime/src/hooks/use-subagent.ts]()

---


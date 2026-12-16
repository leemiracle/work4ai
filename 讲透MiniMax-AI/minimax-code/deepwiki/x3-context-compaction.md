<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · extra page Context Compaction · fetched 2026-12-14 -->

# Context Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-modules/context-manager/src/manager.ts](packages/agent-modules/context-manager/src/manager.ts)
- [packages/agent-modules/context-manager/src/types.ts](packages/agent-modules/context-manager/src/types.ts)
- [packages/agent-modules/context-manager/test/compaction-usage.test.ts](packages/agent-modules/context-manager/test/compaction-usage.test.ts)
- [packages/local-runtime/src/context/token-counter-adapters/openai-chat-tokenizers.ts](packages/local-runtime/src/context/token-counter-adapters/openai-chat-tokenizers.ts)
- [packages/local-runtime/src/context/token-counter-adapters/responses.ts](packages/local-runtime/src/context/token-counter-adapters/responses.ts)
- [packages/local-runtime/test/unit/token-counter-adapter-routing.test.ts](packages/local-runtime/test/unit/token-counter-adapter-routing.test.ts)

</details>



This page details the context compaction subsystem in `packages/local-runtime-v2`, managed primarily by `AutomaticContextCompactor` and its associated strategies (`tool_archive`, `tool_trim`, and `llm_checkpoint`). Context compaction automatically detects when conversational history and tool results approach model input limits, reducing token footprints while preserving semantic continuity through LLM checkpoints or structural archiving.

Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:53-125]()

---

## 1. Automatic Context Compactor and Trigger Mechanics

The `AutomaticContextCompactor` class implements the `AutomaticContextCompactorPort` interface [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:53](). It intercepts turn execution before LLM requests are dispatched, evaluating whether the current context footprint exceeds configured triggers.

### Key Components & Data Flow
- **`probeBeforeLlm`**: Evaluates whether compaction should start without side effects by calling `prepareAutomaticCompaction()` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:73-84]().
- **`compactBeforeLlm`**: Executes the compaction lifecycle:
  1. Inspects the request message footprint against provider limits using `resolveCompactionTokenBudget` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:161-165]().
  2. Materializes tool result compaction candidates via `ToolResultArchiver` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:103-107]().
  3. Dispatches policy execution through `runAutomaticPolicy` [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:112-122]().
  4. Invalidates the process-local usage anchor for the session [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:123]().

```mermaid
graph TD
    A["AutomaticContextCompactor.compactBeforeLlm"] --> B["prepareAutomaticCompaction"]
    B --> C{"shouldStart?"}
    C -- "No" --> D["Return unchanged"]
    C -- "Yes" --> E["ToolResultArchiver.plan"]
    E --> F["runAutomaticPolicy"]
    F --> G["ContextUsageAnchorState.invalidate"]
    G --> H["Return ContextCompactionResult"]
```
Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.ts:73-125]()

---

## 2. Compaction Strategies (`tool_archive`, `tool_trim`, `llm_checkpoint`)

When compaction triggers, the subsystem [packages/local-runtime-v2/src/service/turn-system/compaction/algorithm/compact-context.ts]() follows a strict priority chain across three strategies:

1. **`tool_archive`**: Non-destructive or recoverable archiving of historical tool outputs. Replaces bulky tool outputs with lightweight receipts (e.g., `[Tool result removed by context compaction.]`) while keeping structural message envelopes intact [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.test.ts:31]().
2. **`tool_trim`**: Legacy fallback method retained for recovery compatibility that drops older tool payloads [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:152-157]().
3. **`llm_checkpoint`**: Invokes the checkpoint provider to synthesize the entire conversation history into a structured semantic handoff markdown summary (`## Goal`, `## Constraints & Preferences`, `## Completed Work`, `## Current State`, etc.) [packages/local-runtime-v2/src/service/turn-system/compaction/automatic-context-compactor.test.ts:54-76]().

### Strategy Selection Flow
```mermaid
graph TD
    A["compactContext"] --> B{"Direct Trim Admitted?"}
    B -- "Yes" --> C["Apply tool_archive / tool_trim"]
    B -- "No" --> D["Open CheckpointSession"]
    D --> E["Generate llm_checkpoint Summary"]
    E --> F["Commit ReplacementMessages"]
```
Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/algorithm/compact-context.test.ts:44-112](), [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:141-163]()

---

## 3. Checkpoint Provider and Request Shapes

The checkpoint provider [`createCheckpointSession`]() handles LLM interactions during `llm_checkpoint` compaction. It supports two request shapes defined in compaction contracts:

- **`shared_prefix`**: Repeats the main request's system prompt, tools, and history prefix to maximize provider prompt cache hits. If an input overflow or tool call error occurs under `shared_prefix`, it transparently falls back to an isolated request [packages/local-runtime-v2/src/service/turn-system/compaction/execution/checkpoint-provider.ts:138-158]().
- **`isolated`**: Sends the checkpoint prompt (`CHECKPOINT_SYSTEM_PROMPT`) as its own system prompt without bound tools, ensuring maximum reliability under tight context constraints [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:17-21]().

```mermaid
graph TD
    A["createCheckpointSession"] --> B["generateCheckpoint"]
    B --> C{"sharedPrefix configured?"}
    C -- "Yes" --> D["trySharedPrefixCheckpoint"]
    D --> E{"Fits & Succeeds?"}
    E -- "Yes" --> F["Return CheckpointGeneration"]
    E -- "No" --> G["Record SharedPrefixFallback"]
    C -- "No" --> H["requestCheckpoint isolated"]
    G --> H
    H --> F
```
Sources: [packages/local-runtime-v2/src/service/turn-system/compaction/execution/checkpoint-provider.ts:89-158](), [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/contracts.ts:17-21]()

---

## 4. Hook Integration and Session Identity

Compaction integrates with turn execution via `createAutomaticContextCompactionHook`, which wraps `AutomaticContextCompactor` as a `PiBeforeLlmCallHook` [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/context-compaction.ts:81-96]().

### Session Identity Preservation
Because compaction strips away old message history, models can lose track of their active session scope. The runtime uses `messagesCarrySessionId` to verify whether recent user messages or session identity reminders carry the correct `sessionId` after the latest compaction summary [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/session-identity.ts:7-23](). If absent, a reminder hook injects the session identity into the prompt stream.

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/context-compaction.ts:81-175](), [packages/local-runtime-v2/src/service/turn-system/agent-host/compaction/session-identity.ts:1-37]()

---


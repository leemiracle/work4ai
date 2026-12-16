<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · extra page Compaction & Message History · fetched 2026-11-13 -->

# Compaction & Message History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/fixtures/agent-compaction-measured/agent/agent.ts](e2e/fixtures/agent-compaction-measured/agent/agent.ts)
- [e2e/fixtures/agent-compaction-measured/agent/instructions.md](e2e/fixtures/agent-compaction-measured/agent/instructions.md)
- [e2e/fixtures/agent-compaction-measured/evals/evals.config.ts](e2e/fixtures/agent-compaction-measured/evals/evals.config.ts)
- [e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts](e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts)
- [e2e/fixtures/agent-compaction-measured/package.json](e2e/fixtures/agent-compaction-measured/package.json)
- [e2e/fixtures/agent-compaction-measured/tsconfig.json](e2e/fixtures/agent-compaction-measured/tsconfig.json)
- [e2e/fixtures/agent-compaction-regressions/agent/agent.ts](e2e/fixtures/agent-compaction-regressions/agent/agent.ts)
- [e2e/fixtures/agent-session-limits/evals/limits/session-token-limit-continuation.eval.ts](e2e/fixtures/agent-session-limits/evals/limits/session-token-limit-continuation.eval.ts)
- [packages/eve/extension-contracts/compatibility/dynamicTool/v33.ts](packages/eve/extension-contracts/compatibility/dynamicTool/v33.ts)
- [packages/eve/extension-contracts/compatibility/tool/v35.ts](packages/eve/extension-contracts/compatibility/tool/v35.ts)
- [packages/eve/extension-contracts/reports/dynamicTool/v34.json](packages/eve/extension-contracts/reports/dynamicTool/v34.json)
- [packages/eve/extension-contracts/reports/tool/v36.json](packages/eve/extension-contracts/reports/tool/v36.json)
- [packages/eve/src/compiler/compile-from-memory.ts](packages/eve/src/compiler/compile-from-memory.ts)
- [packages/eve/src/execution/durable-session-store.test.ts](packages/eve/src/execution/durable-session-store.test.ts)
- [packages/eve/src/execution/session-limit-cancellation.integration.test.ts](packages/eve/src/execution/session-limit-cancellation.integration.test.ts)
- [packages/eve/src/harness/compaction.test.ts](packages/eve/src/harness/compaction.test.ts)
- [packages/eve/src/harness/compaction.ts](packages/eve/src/harness/compaction.ts)
- [packages/eve/src/harness/hitl/approval-input-requests.ts](packages/eve/src/harness/hitl/approval-input-requests.ts)
- [packages/eve/src/harness/hitl/question-input-requests.ts](packages/eve/src/harness/hitl/question-input-requests.ts)
- [packages/eve/src/harness/hitl/session-limit-input-requests.ts](packages/eve/src/harness/hitl/session-limit-input-requests.ts)
- [packages/eve/src/harness/input-extraction.test.ts](packages/eve/src/harness/input-extraction.test.ts)
- [packages/eve/src/harness/input-extraction.ts](packages/eve/src/harness/input-extraction.ts)
- [packages/eve/src/harness/input-requests.test.ts](packages/eve/src/harness/input-requests.test.ts)
- [packages/eve/src/harness/input-requests.ts](packages/eve/src/harness/input-requests.ts)
- [packages/eve/src/harness/messages.test.ts](packages/eve/src/harness/messages.test.ts)
- [packages/eve/src/harness/messages.ts](packages/eve/src/harness/messages.ts)
- [packages/eve/src/harness/session-limit-continuation.test.ts](packages/eve/src/harness/session-limit-continuation.test.ts)
- [packages/eve/src/harness/session-limit-continuation.ts](packages/eve/src/harness/session-limit-continuation.ts)
- [packages/eve/src/harness/session-limit-enforcement.ts](packages/eve/src/harness/session-limit-enforcement.ts)
- [packages/eve/src/harness/stale-input-responses.test.ts](packages/eve/src/harness/stale-input-responses.test.ts)
- [packages/eve/src/harness/stale-input-responses.ts](packages/eve/src/harness/stale-input-responses.ts)
- [packages/eve/src/internal/testing/app-harness.ts](packages/eve/src/internal/testing/app-harness.ts)

</details>



## Purpose and Scope

This page details the implementation of token accounting, conversation compaction, message history normalization, session limit enforcement, continuation contracts, and regression test fixtures within the Eve framework harness. These subsystems ensure long-running agent sessions remain within model context windows while preserving execution provenance, secure HITL boundaries, and structural conversation invariants.

Sources: [`packages/eve/src/harness/compaction.ts:1-524`](), [`packages/eve/src/harness/messages.ts:1-440`](), [`packages/eve/src/harness/input-requests.ts:1-232`]()

---

## Token Accounting & Compaction Thresholds

Eve manages conversation context growth by combining exact token usage telemetry reported by the underlying model with rapid character-based estimations for newly appended, uncommitted messages. 

### Key Functions & Data Structures
- `getInputTokenCount(messages, config)`: Computes active token consumption by taking `config.lastKnownInputTokens` and adding an estimate of any messages appended since `config.lastKnownPromptMessageCount` using `estimateTokens(messages.slice(priorCount))` [packages/eve/src/harness/compaction.ts:37-55]().
- `shouldCompact(messages, config)`: Evaluates whether the estimated token count plus the fixed `COMPACTION_PROMPT_OVERHEAD_TOKENS` exceeds `config.threshold` [packages/eve/src/harness/compaction.ts:61-69]().
- `resolveCompactionModel(input)`: Selects either the active model reference or a configured dedicated `compactionModelReference` to perform older-context summarization [packages/eve/src/harness/compaction.ts:77-96]().
- `COMPACTION_HEURISTICS`: An ordered array of model-free transformation heuristics (such as `toolResultCapHeuristic`) that prune bulky tool outputs before falling back to LLM-driven summarization [packages/eve/src/harness/compaction.ts:125-160]().

### Diagram: Compaction Decision & Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A["Check Token Limit"] --> B["Estimate Active Tokens"]
      B --> C["Should Compact Conversation?"]
      C -->|Yes| D["Apply Model-Free Heuristics"]
      D -->|Insufficient| E["Summarize Older Context via LLM"]
      C -->|No| F["Proceed with Active Turn"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      A1["shouldCompact()"] --> B1["getInputTokenCount()"]
      B1 --> C1["estimateTokens()"]
      C1 --> D1["COMPACTION_HEURISTICS (toolResultCapHeuristic)"]
      D1 -->|Insufficient| E1["resolveCompactionModel() & generateText()"]
      C1 -->|No| F1["executeTurn()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
```
Sources: [`packages/eve/src/harness/compaction.ts:37-96](), [`packages/eve/src/harness/compaction.ts:125-160]()`, [`packages/eve/src/harness/compaction.test.ts:28-204`]()

---

## Message Normalization & Semantic History

Model message history in Eve enforces strict typing and provenance through classified user roles and content sanitization.

### Message Classification & Validation
- `UserMessageKind` & `FrameworkMessageKind`: Every user-role message must carry a classified kind (`"user"`, `"context.instruction"`, `"context.state"`, `"context.compaction"`, `"memory.load"`, `"execution.background_task"`, `"execution.continuation"`, `"execution.retry"`) [packages/eve/src/harness/messages.ts:14-24]().
- `validateHarnessModelMessages(messages)`: Scans conversation history to guarantee every user-role message possesses a valid framework or user classification, throwing a `TypeError` if unclassified messages are detected [packages/eve/src/harness/messages.ts:88-103]().
- `normalizeUserContent(content)`: Strips empty text parts from user content blocks, returning `undefined` if no model-visible content remains to prevent empty prompt segments [packages/eve/src/harness/messages.ts:199-202]().

### Stale Input Resolution
When interactive tool approvals or questions become stale (e.g. cleared by a subsequent turn or cancellation), they are intercepted by `convertStaleResponsesToUserMessage` and `dropStaleSessionLimitContinuationResponses` to prevent security bypasses or fail-open behaviors [packages/eve/src/harness/stale-input-responses.ts:32-76]().

### Diagram: Message Normalization & Stale Input Handling

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      IN["Incoming Message / StepInput"] --> VAL["Validate User Role Provenance"]
      VAL --> NORM["Normalize Empty Content"]
      NORM --> STALE["Check for Stale HITL / Continuation Responses"]
      STALE -->|Stale Approval| CONV["Convert to Non-Authorizing User Text"]
      STALE -->|Valid Response| PROC["Process Structured Input Batch"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      IN_C["StepInput"] --> VAL_C["validateHarnessModelMessages()"]
      VAL_C --> NORM_C["normalizeUserContent()"]
      NORM_C --> STALE_C["convertStaleResponsesToUserMessage() & dropStaleSessionLimitContinuationResponses()"]
      STALE_C -->|Stale| CONV_C["formatModelMessage() & appendOptionalUserContent()"]
      STALE_C -->|Valid| PROC_C["resolvePendingInput()"]
    end

    IN --> IN_C
    VAL --> VAL_C
    NORM --> NORM_C
    STALE --> STALE_C
    CONV --> CONV_C
    PROC --> PROC_C
```
Sources: [`packages/eve/src/harness/messages.ts:88-103](), [`packages/eve/src/harness/messages.ts:199-202](), [`packages/eve/src/harness/stale-input-responses.ts:32-130]()`, [`packages/eve/src/harness/input-requests.ts:62-131`]()

---

## Session Limit Enforcement & Continuation

Session limits guard resource consumption by monitoring input tokens, output tokens, cumulative cost, and wall-clock timeout thresholds.

### Enforcement Flow
- When limits are reached, `resolvePendingInput` routes control to session-limit input handlers [packages/eve/src/harness/input-requests.ts:118-120]().
- `dropStaleSessionLimitContinuationResponses` ensures that stale session-limit continuation answers (such as expired grants or outdated stop commands) are dropped rather than interpreted as conversational prose or unauthorized quota extensions [packages/eve/src/harness/stale-input-responses.ts:32-56]().
- Continuation tokens and durable session checkpoints maintain strict recovery boundaries across worker restarts and asynchronous task execution [packages/eve/src/execution/durable-session-store.test.ts:13-51]().

Sources: [`packages/eve/src/harness/input-requests.ts:118-120](), [`packages/eve/src/harness/stale-input-responses.ts:32-56](), [`packages/eve/src/execution/durable-session-store.test.ts:13-51`]()

---

## Regression Fixtures & Guarding Compaction Behavior

Compaction behavior, token accounting heuristics, and task survival invariants are guarded by end-to-end regression suites located under `e2e/fixtures/`.

### Key Regression Fixtures
- `agent-compaction-regressions`: Exercises specific edge cases including content output file stubs (`content-output-file-stub`), redundant tool calls, stale todo work, and task text survival after checkpoint insertion (`task-survival`) [e2e/fixtures/agent-compaction-regressions/agent/agent.ts:23-28]().
- `renderHistoryShape(request)`: Renders conversation request history into a stable role-and-kind sequence (`system`, `tool:result`, `assistant:checkpoint`, `user:checkpoint-marker`) to allow evaluation assertions against exact conversation topologies before and after compaction [e2e/fixtures/agent-compaction-regressions/agent/agent.ts:41-59]().
- `agent-compaction-measured`: Validates token accounting heuristics against real model-reported token counts [e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts:1-21]().

Sources: [`e2e/fixtures/agent-compaction-regressions/agent/agent.ts:17-163](), [`e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts:1-50`]()

---


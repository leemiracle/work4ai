<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · extra page Compaction & Context Management · fetched 2026-11-19 -->

# Compaction & Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/shutdown-deadline.ts](packages/cli/src/shutdown-deadline.ts)
- [packages/cli/test/fixture/shutdown-hang.ts](packages/cli/test/fixture/shutdown-hang.ts)
- [packages/cli/test/shutdown-deadline.test.ts](packages/cli/test/shutdown-deadline.test.ts)
- [packages/core/src/codemode/catalog.ts](packages/core/src/codemode/catalog.ts)
- [packages/core/src/codemode/instructions.ts](packages/core/src/codemode/instructions.ts)
- [packages/core/src/config/plugin/instruction.ts](packages/core/src/config/plugin/instruction.ts)
- [packages/core/src/instruction-discovery.ts](packages/core/src/instruction-discovery.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/context.ts](packages/core/src/session/context.ts)
- [packages/core/src/session/history.ts](packages/core/src/session/history.ts)
- [packages/core/src/session/instruction-entry.ts](packages/core/src/session/instruction-entry.ts)
- [packages/core/src/session/instruction-state.ts](packages/core/src/session/instruction-state.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/src/util/which.ts](packages/core/src/util/which.ts)
- [packages/core/test/codemode.test.ts](packages/core/test/codemode.test.ts)
- [packages/core/test/codemode/catalog.test.ts](packages/core/test/codemode/catalog.test.ts)
- [packages/core/test/codemode/instructions.test.ts](packages/core/test/codemode/instructions.test.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/effect/cross-spawn-spawner.test.ts](packages/core/test/effect/cross-spawn-spawner.test.ts)
- [packages/core/test/fixture/app-execution-alias.ts](packages/core/test/fixture/app-execution-alias.ts)
- [packages/core/test/instruction-discovery.test.ts](packages/core/test/instruction-discovery.test.ts)
- [packages/core/test/instruction-state.test.ts](packages/core/test/instruction-state.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/core/test/util/which.test.ts](packages/core/test/util/which.test.ts)
- [packages/schema/src/instruction-entry.ts](packages/schema/src/instruction-entry.ts)
- [packages/util/src/cross-spawn-spawner.ts](packages/util/src/cross-spawn-spawner.ts)
- [packages/util/src/effect/layer-node.ts](packages/util/src/effect/layer-node.ts)
- [packages/util/src/flock.ts](packages/util/src/flock.ts)
- [packages/util/src/fs-util.ts](packages/util/src/fs-util.ts)
- [packages/util/src/glob.ts](packages/util/src/glob.ts)
- [packages/util/src/teardown.ts](packages/util/src/teardown.ts)

</details>



## Purpose & Scope
This page details OpenCode's context management, compaction architecture, and token lifecycle mechanisms implemented in `packages/core`. It covers the `SessionCompaction` service (`[packages/core/src/session/compaction.ts:83]()`), context assembly via `SessionModelRequest` (`[packages/core/src/session/model-request.ts:106]()`), runtime overflow recovery loops in `SessionRunnerLLM` (`[packages/core/src/session/runner/llm.ts:63]()`), instruction discovery (such as `AGENTS.md` parsing and `CodeModeInstructions` [`[packages/core/src/codemode/instructions.ts:1]()`]), and dynamic token budgeting.

---

## 1. Summary vs. Native Compaction
OpenCode supports two distinct modes of context reduction to handle long-running sessions that approach model context windows: **Summary Compaction** (local structural abstraction) and **Native Compaction** (provider-handled state caching/compaction).

The compaction engine is managed by `SessionCompaction.Service` (`[packages/core/src/session/compaction.ts:83]`), which evaluates triggers (`auto`, `overflow`, or `manual`) and produces an outcome status (`skipped`, `completed`, or `failed`) (`[packages/core/src/session/compaction.ts:59-70]`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SessionRunnerLLM.drain()"] -->|"Overflow/Limit Exceeded"| B["SessionCompaction.Service.compact()"]
        B -->|"Manual /compact"| C{Trigger Decision}
        C -->|"Summary Mode"| D["SessionModelRequest.compaction()"]
        C -->|"Native Mode"| E["SessionHistory.NativeWindow"]
        D --> F["LLMClient.Service.stream()"]
        F --> G["SessionStore.Service"]
    end
    subgraph "Natural Language Space"
        H["Manual or Automatic Trigger"] -->|"Evaluate Context Window"| I["Context Abstraction & Native Caching"]
        I -->|"Persist Structured Checkpoint"| J["Durable Session Events"]
    end
```
Sources: [`[packages/core/src/session/runner/llm.ts:130-145]()`, `[packages/core/src/session/compaction.ts:59-83]()`]

### Summary Compaction Format
When executing summary compaction, the system enforces a strict Markdown template that separates state into explicit blocks: Objective, Requirements, Decisions, Work State (Completed, Active, Blocked), Next Move, Relevant Files, and Important Context (`[packages/core/test/session-compaction.test.ts:130-138]()`).

Rules enforced during summary generation require terse, single-line bullets, exact path preservation, and the omission of transient tool outputs (`[packages/core/src/session/compaction.ts:140-151]()`).

Sources: [`[packages/core/test/session-compaction.test.ts:130-138]()`, `[packages/core/src/session/compaction.ts:140-151]()`]

---

## 2. Context Assembly & Instructions Discovery
Before an LLM request is dispatched, the session context assembler compiles system prompts, available tool inventories, discovered instructions (`AGENTS.md`), and historical message transcripts (`[packages/core/src/session/model-request.ts:106-129]()`). The `baseTranscript` function in `SessionModelRequest` is responsible for this assembly (`[packages/core/src/session/model-request.ts:106-129]()`).

### Instruction Discovery & Code Mode Integration
Instruction files like `AGENTS.md` are dynamically discovered when tools (such as the `read` tool) traverse project paths. Additionally, specialized instruction providers like `CodeModeInstructions` render dynamic catalogs (`[packages/core/src/codemode/instructions.ts:27-38]()`) with inventory budgets (`[packages/core/src/codemode/instructions.ts:78]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        AA["InstructionDiscovery.Service"] -->|"Scan AGENTS.md"| BB["SessionInboxTable"]
        CC["SessionContext.select()"] --> AA
        DD["CodeModeInstructions.render()"] --> EE["CodeModeCatalog.summarize()"]
        FF["SessionModelRequest.baseTranscript()"] --> GG["LLMRequest"]
    end
    subgraph "Natural Language Space"
        HH["Filesystem Traversal"] -->|"Discover Instructions"| II["Synthetic System Instructions"]
        II --> JJ["Assembled Prompt Payload"]
    end
```
Sources: [`[packages/core/src/session/model-request.ts:106-129]()`, `[packages/core/src/codemode/instructions.ts:27-38]()`, `[packages/core/src/codemode/instructions.ts:78]()`]

---

## 3. Token Budgeting & Output Limits
To prevent hitting maximum context limits mid-generation, `SessionModelRequest` dynamically computes output token limits based on model limits, measured input tokens, and estimated text expansions (`[packages/core/src/session/model-request.ts:96-104]()`).

The `outputLimit` function calculates the requested output tokens, considering the model's context window and the input tokens already consumed (`[packages/core/src/session/model-request.ts:96-104]()`). The output headroom formula accounts for an estimation error margin (`ESTIMATE_ERROR = 0.15`) over raw character lengths (`[packages/core/src/session/model-request.ts:58-62]()`). If the catalog provides no limit, it falls back to `OUTPUT_TOKEN_FALLBACK` (32,000 tokens), capped by `OUTPUT_TOKEN_MAX` (256,000 tokens) and floored by `OUTPUT_TOKEN_MIN` (1,024 tokens) (`[packages/core/src/session/model-request.ts:54-65]()`).

Sources: [`[packages/core/src/session/model-request.ts:54-65]()`, `[packages/core/src/session/model-request.ts:96-104]()`]

---

## 4. Overflow Shrinking & Recovery Loop
When a model rejects a prompt due to context length overflow (`isContextOverflowFailure`) (`[packages/core/src/session/compaction.ts:8]()`), the execution pipeline initiates an overflow recovery shrinkage sequence defined by `SHRINK_STEPS` (`[packages/core/src/session/compaction.ts:127]()`). This process is managed by `SessionCompaction.compact` (`[packages/core/src/session/compaction.ts:72]()`).

```mermaid
graph TD
    SessionRunnerLLM["SessionRunnerLLM.drain() (packages/core/src/session/runner/llm.ts)"] --> SessionModelRequest["SessionModelRequest (packages/core/src/session/model-request.ts)"]
    SessionModelRequest --> LLMClientStream["LLMClient.Service.stream() (packages/ai/effect)"]
    LLMClientStream -->|"ContextOverflowFailure"| SessionCompactionCompact["SessionCompaction.compact() (packages/core/src/session/compaction.ts)"]
    SessionCompactionCompact -->|"Shrink step: 0.85, 0.7, 0.5, 0.35 (SHRINK_STEPS)"| RetryRequest[Retry Request]
    RetryRequest --> SessionRunnerRetry["SessionRunnerRetry (packages/core/src/session/runner/retry.ts)"]
```
Sources: [`[packages/core/src/session/runner/llm.ts:130-145]()`, `[packages/core/src/session/compaction.ts:8]()`, `[packages/core/src/session/compaction.ts:72]()`, `[packages/core/src/session/compaction.ts:127]()`]

---


<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · extra page Session Runner & LLM Execution Loop · fetched 2026-11-19 -->

# Session Runner & LLM Execution Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/protocols/open-responses-channel.ts](packages/ai/src/protocols/open-responses-channel.ts)
- [packages/ai/src/protocols/open-responses-continuation.ts](packages/ai/src/protocols/open-responses-continuation.ts)
- [packages/ai/src/provider-error.ts](packages/ai/src/provider-error.ts)
- [packages/ai/src/route/executor-service.ts](packages/ai/src/route/executor-service.ts)
- [packages/ai/src/route/executor.ts](packages/ai/src/route/executor.ts)
- [packages/ai/src/route/transport/websocket.ts](packages/ai/src/route/transport/websocket.ts)
- [packages/ai/src/schema/errors.ts](packages/ai/src/schema/errors.ts)
- [packages/ai/test/executor.test.ts](packages/ai/test/executor.test.ts)
- [packages/ai/test/provider-error.test.ts](packages/ai/test/provider-error.test.ts)
- [packages/ai/test/provider/open-responses-errors.test.ts](packages/ai/test/provider/open-responses-errors.test.ts)
- [packages/ai/test/schema.test.ts](packages/ai/test/schema.test.ts)
- [packages/core/src/aisdk.ts](packages/core/src/aisdk.ts)
- [packages/core/src/effect/app-node-platform.ts](packages/core/src/effect/app-node-platform.ts)
- [packages/core/src/effect/websocket-constructor.ts](packages/core/src/effect/websocket-constructor.ts)
- [packages/core/src/job.ts](packages/core/src/job.ts)
- [packages/core/src/kv.ts](packages/core/src/kv.ts)
- [packages/core/src/plugin/provider/chatgpt.ts](packages/core/src/plugin/provider/chatgpt.ts)
- [packages/core/src/plugin/provider/claude-agent/integration.ts](packages/core/src/plugin/provider/claude-agent/integration.ts)
- [packages/core/src/plugin/provider/credential-settings.ts](packages/core/src/plugin/provider/credential-settings.ts)
- [packages/core/src/plugin/provider/dynamic.ts](packages/core/src/plugin/provider/dynamic.ts)
- [packages/core/src/plugin/provider/gitlab.ts](packages/core/src/plugin/provider/gitlab.ts)
- [packages/core/src/plugin/provider/openai-context-caps.ts](packages/core/src/plugin/provider/openai-context-caps.ts)
- [packages/core/src/plugin/provider/sap-ai-core.ts](packages/core/src/plugin/provider/sap-ai-core.ts)
- [packages/core/src/plugin/provider/sdk-factory.ts](packages/core/src/plugin/provider/sdk-factory.ts)
- [packages/core/src/plugin/provider/snowflake-cortex.ts](packages/core/src/plugin/provider/snowflake-cortex.ts)
- [packages/core/src/session/background.ts](packages/core/src/session/background.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/execution.ts](packages/core/src/session/execution.ts)
- [packages/core/src/session/execution/restart.ts](packages/core/src/session/execution/restart.ts)
- [packages/core/src/session/execution/subagent-report.ts](packages/core/src/session/execution/subagent-report.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/model-transport.ts](packages/core/src/session/model-transport.ts)
- [packages/core/src/session/run-coordinator.ts](packages/core/src/session/run-coordinator.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/retry.ts](packages/core/src/session/runner/retry.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/store.ts](packages/core/src/session/store.ts)
- [packages/core/src/session/subagent-completion.ts](packages/core/src/session/subagent-completion.ts)
- [packages/core/src/session/subagent-job.ts](packages/core/src/session/subagent-job.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/src/session/to-session-error.ts](packages/core/src/session/to-session-error.ts)
- [packages/core/src/shell.ts](packages/core/src/shell.ts)
- [packages/core/src/shell/result.ts](packages/core/src/shell/result.ts)
- [packages/core/src/shell/select.ts](packages/core/src/shell/select.ts)
- [packages/core/src/tool/plugin/image-generate.ts](packages/core/src/tool/plugin/image-generate.ts)
- [packages/core/src/tool/plugin/shell.ts](packages/core/src/tool/plugin/shell.ts)
- [packages/core/src/tool/plugin/subagent.ts](packages/core/src/tool/plugin/subagent.ts)
- [packages/core/test/aisdk.test.ts](packages/core/test/aisdk.test.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/config/shell.test.ts](packages/core/test/config/shell.test.ts)
- [packages/core/test/effect-app-node-platform.test.ts](packages/core/test/effect-app-node-platform.test.ts)
- [packages/core/test/job.test.ts](packages/core/test/job.test.ts)
- [packages/core/test/kv.test.ts](packages/core/test/kv.test.ts)
- [packages/core/test/plugin/provider-chatgpt.test.ts](packages/core/test/plugin/provider-chatgpt.test.ts)
- [packages/core/test/plugin/provider-snowflake-cortex.test.ts](packages/core/test/plugin/provider-snowflake-cortex.test.ts)
- [packages/core/test/session-background.test.ts](packages/core/test/session-background.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-error.test.ts](packages/core/test/session-error.test.ts)
- [packages/core/test/session-execution.test.ts](packages/core/test/session-execution.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-model-transport-live.test.ts](packages/core/test/session-model-transport-live.test.ts)
- [packages/core/test/session-model-transport.test.ts](packages/core/test/session-model-transport.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-run-coordinator.test.ts](packages/core/test/session-run-coordinator.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-shell.test.ts](packages/core/test/session-shell.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/core/test/shell.test.ts](packages/core/test/shell.test.ts)
- [packages/core/test/subagent-completion.test.ts](packages/core/test/subagent-completion.test.ts)
- [packages/core/test/subagent-idle-e2e.test.ts](packages/core/test/subagent-idle-e2e.test.ts)
- [packages/core/test/subagent-report.test.ts](packages/core/test/subagent-report.test.ts)
- [packages/core/test/tool-shell.test.ts](packages/core/test/tool-shell.test.ts)
- [packages/core/test/tool-subagent.test.ts](packages/core/test/tool-subagent.test.ts)
- [packages/plugin/src/effect/storage.ts](packages/plugin/src/effect/storage.ts)
- [packages/protocol/src/groups/shell.ts](packages/protocol/src/groups/shell.ts)
- [packages/schema/src/shell.ts](packages/schema/src/shell.ts)
- [packages/server/src/handlers/shell.ts](packages/server/src/handlers/shell.ts)
- [services/site/src/docs/content/mcp-servers.mdx](services/site/src/docs/content/mcp-servers.mdx)
- [services/site/src/docs/content/permissions.mdx](services/site/src/docs/content/permissions.mdx)
- [services/site/src/docs/content/tools.mdx](services/site/src/docs/content/tools.mdx)

</details>



### Purpose & Scope
This page details the implementation of the core session execution engine within OpenCode, specifically the `SessionRunnerLLM` service (`[packages/core/src/session/runner/llm.ts:1-60]()`). It covers the drain and step event-loop, model-request compilation (`[packages/core/src/session/model-request.ts:1-48]()`), transient retry logic, error mapping (`[packages/core/src/session/to-session-error.ts:1-40]()`), real-time LLM event publishing (`[packages/core/src/session/runner/publish-llm-event.ts:105-136]()`), and snapshot integration with git workflows (`[packages/core/src/snapshot.ts:1-50]()`).

---

### Drain & Step Execution Loop (`SessionRunnerLLM`)

The session execution loop is orchestrated by `SessionRunnerLLM`, which consumes items from the session inbox, manages execution steps, drives tool calls, and handles mid-stream interruptions or compactions (`[packages/core/src/session/runner/llm.ts:54-144]()`).

When a drain request is triggered via `SessionRunner.drain()`, the service evaluates pending promotable items in the session inbox (`[packages/core/src/session/runner/llm.ts:64-77]()`). Once active, it enters an uninterruptible mask loop (`advanceToStep`) that checks location liveness and synchronizes control actions like manual compactions or workspace moves (`[packages/core/src/session/runner/llm.ts:82-115]()`).

Diagram: Natural Language Space to Code Entity Space for Drain Execution
```mermaid
graph TD
  DrainTrigger["DrainTrigger"] --> Drain["SessionRunner.drain()"]
  Drain --> NextPromotable["SessionInbox.nextPromotable()"]
  NextPromotable --> AwaitActivation["Plugin.awaitActivation"]
  AwaitActivation --> AdvanceToStep["SessionRunnerLLM.advanceToStep()"]
  AdvanceToStep --> IsClosed["LocationLifecycle.isClosed()"]
  IsClosed -->|Active| Serialized["SessionInbox.serialized()"]
  Serialized --> Compact["SessionCompaction.compact()"]
  Serialized --> CompactionReq["SessionModelRequest.compaction()"]
```
Sources: `[packages/core/src/session/runner/llm.ts:54-144]()`

If an incomplete stream or interruption occurs, the runner appends continuation markers to maintain conversational continuity without re-processing completed parts (`[packages/core/src/session/runner/llm.ts:37-42]()`).

Sources: `[packages/core/src/session/runner/llm.ts:37-144]()`

---

### Model-Request Construction (`SessionModelRequest`)

Before dispatching prompts to model providers, OpenCode compiles session histories, system instructions, and tool definitions into a normalized `LLMRequest` object using `SessionModelRequest` (`[packages/core/src/session/model-request.ts:1-48]()`).

The core transcript builder (`baseTranscript`) aggregates system prompts from agent specifications, injected instruction files, and initial session metadata, then maps historical messages via `toLLMMessages` (`[packages/core/src/session/model-request.ts:106-129]()`, `[packages/core/src/session/runner/to-llm-message.ts:142-177]()`).

Diagram: Natural Language Space to Code Entity Space for Model Request Building
```mermaid
graph TD
  TranscriptAssembly["TranscriptAssembly"] --> ModelRequest["SessionModelRequest"]
  ModelRequest --> BaseTranscript["SessionModelRequest.baseTranscript()"]
  BaseTranscript --> AgentInfo["Agent.Info"]
  BaseTranscript --> SystemPrompt["SessionSystemPrompt.make()"]
  BaseTranscript --> ToLLMMessages["toLLMMessages()"]
  ToLLMMessages --> LLMRequestOutput["LLMRequest"]
```
Sources: `[packages/core/src/session/model-request.ts:106-129]()`, `[packages/core/src/session/runner/to-llm-message.ts:142-177]()`

Token limits and output budgets are dynamically computed using `outputLimit`, which evaluates model context caps, measured/estimated prompt tokens, and reserves room for final responses and summaries (`[packages/core/src/session/model-request.ts:96-104]()`). Media assets (images, audio, PDFs) are validated against model capability definitions and stripped or removed if unsupported (`[packages/core/src/session/model-request.ts:141-156]()`).

Sources: `[packages/core/src/session/model-request.ts:96-156]()`

---

### Retries, Error Mapping, and Provider Failures

When interacting with LLM providers, failures can occur due to rate limiting, context overflows, or provider internal errors. OpenCode classifies these errors to determine whether a request can be safely retried (`[packages/ai/src/provider-error.ts:72-87]()`).

Context overflows are detected via pattern matchers that inspect error messages for threshold breaches, triggering automatic or manual compaction flows (`[packages/core/src/session/compaction.ts:59-64]()`). Raw errors are mapped into standardized session error structures via `toSessionError` (`[packages/core/src/session/to-session-error.ts:1-40]()`).

Sources: `[packages/ai/src/provider-error.ts:72-87]()`, `[packages/core/src/session/compaction.ts:59-64]()`, `[packages/core/src/session/to-session-error.ts:1-40]()`

---

### LLM Event Publishing (`createLLMEventPublisher`)

During step execution, streaming responses and tool invocations emit fine-grained events via `createLLMEventPublisher` (`[packages/core/src/session/runner/publish-llm-event.ts:105-136]()`). 

The publisher maintains thread-safe synchronization between concurrent provider output processing and tool execution fibers. Two concurrency invariants govern this design:
1. **Synchronous State Marking**: State updates (such as `tool.settled` or `stepStarted`) must be marked synchronously before any `await` or `yield` to preserve atomicity under cooperative scheduling (`[packages/core/src/session/runner/publish-llm-event.ts:97-104]()`).
2. **Event Sequencing**: Cross-source ordering relies on per-source monotonic sequences rather than global locks (`[packages/core/src/session/runner/publish-llm-event.ts:97-104]()`).

Diagram: Event Publishing Architecture
```mermaid
graph TD
  LLMStreamOutput["LLMStreamOutput"] --> LLMEvent["LLMEvent"]
  LLMEvent --> Publisher["createLLMEventPublisher()"]
  Publisher -->|SessionEvent.Step.Started| BusService["Bus.Service"]
  Publisher -->|SessionEvent.Step.Streamed| BusService
  Publisher -->|Tool Execution| ToolExecute["Tool.Snapshot.execute()"]
  ToolExecute --> SessionMessage["SessionMessage"]
```
Sources: `[packages/core/src/session/runner/publish-llm-event.ts:105-144]()`

Delta text chunks are batched at regular intervals (defaulting to `100ms`) to minimize database write contention and UI re-render thrashing (`[packages/core/src/session/runner/publish-llm-event.ts:105-108]()`).

Sources: `[packages/core/src/session/runner/publish-llm-event.ts:105-160]()`

---

### Snapshots and Git Integration

To maintain project integrity across execution steps, the session runner integrates with the `Snapshot` service and local version control systems (`[packages/core/src/snapshot.ts:1-50]()`).

Before a step initiates, pending snapshots are captured asynchronously, allowing file-system modifications to be tracked and correlated with assistant turns (`[packages/core/src/session/runner/publish-llm-event.ts:25-26]()`). Working tree diffs, branch resolutions, and commit statuses are managed through git utility hooks, ensuring changes applied by tools can be audited or reverted (`[packages/core/src/snapshot.ts:1-50]()`).

Sources: `[packages/core/src/session/runner/publish-llm-event.ts:25-26]()`, `[packages/core/src/snapshot.ts:1-50]()`

---


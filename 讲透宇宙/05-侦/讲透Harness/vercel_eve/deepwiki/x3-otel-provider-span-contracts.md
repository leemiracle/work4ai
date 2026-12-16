<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · extra page OTel Provider & Span Contracts · fetched 2026-11-13 -->

# OTel Provider & Span Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/meta.json](docs/guides/meta.json)
- [docs/guides/remote-agents.md](docs/guides/remote-agents.md)
- [packages/eve/scripts/vendor-compiled/declarations/@opentelemetry/api.d.ts](packages/eve/scripts/vendor-compiled/declarations/@opentelemetry/api.d.ts)
- [packages/eve/scripts/vendor-compiled/declarations/@vercel/otel.d.ts](packages/eve/scripts/vendor-compiled/declarations/@vercel/otel.d.ts)
- [packages/eve/src/cli/commands/trace-detail.test.ts](packages/eve/src/cli/commands/trace-detail.test.ts)
- [packages/eve/src/cli/commands/trace-detail.ts](packages/eve/src/cli/commands/trace-detail.ts)
- [packages/eve/src/execution/workflow-trace-context.ts](packages/eve/src/execution/workflow-trace-context.ts)
- [packages/eve/src/instrumentation/ai-sdk-hook-bridge.test.ts](packages/eve/src/instrumentation/ai-sdk-hook-bridge.test.ts)
- [packages/eve/src/instrumentation/ai-sdk-hook-bridge.ts](packages/eve/src/instrumentation/ai-sdk-hook-bridge.ts)
- [packages/eve/src/instrumentation/lifecycle.ts](packages/eve/src/instrumentation/lifecycle.ts)
- [packages/eve/src/instrumentation/native-events.ts](packages/eve/src/instrumentation/native-events.ts)
- [packages/eve/src/instrumentation/runtime.test.ts](packages/eve/src/instrumentation/runtime.test.ts)
- [packages/eve/src/instrumentation/runtime.ts](packages/eve/src/instrumentation/runtime.ts)
- [packages/eve/src/instrumentation/session-context.ts](packages/eve/src/instrumentation/session-context.ts)
- [packages/eve/src/protocol/traceparent.test.ts](packages/eve/src/protocol/traceparent.test.ts)
- [packages/eve/src/protocol/traceparent.ts](packages/eve/src/protocol/traceparent.ts)
- [packages/eve/src/public/channels/eve-forwarded-principal.integration.test.ts](packages/eve/src/public/channels/eve-forwarded-principal.integration.test.ts)
- [packages/eve/src/public/channels/eve-session-routes.test.ts](packages/eve/src/public/channels/eve-session-routes.test.ts)
- [packages/eve/src/subagents/remote-dispatch.test.ts](packages/eve/src/subagents/remote-dispatch.test.ts)
- [packages/eve/src/subagents/remote-dispatch.ts](packages/eve/src/subagents/remote-dispatch.ts)
- [packages/eve/src/tracing/agent-action-instrumentation.ts](packages/eve/src/tracing/agent-action-instrumentation.ts)
- [packages/eve/src/tracing/agent-approval-instrumentation.ts](packages/eve/src/tracing/agent-approval-instrumentation.ts)
- [packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts](packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts)
- [packages/eve/src/tracing/agent-otel-provider.test.ts](packages/eve/src/tracing/agent-otel-provider.test.ts)
- [packages/eve/src/tracing/agent-otel-provider.ts](packages/eve/src/tracing/agent-otel-provider.ts)
- [packages/eve/src/tracing/agent-otel-runtime-context.ts](packages/eve/src/tracing/agent-otel-runtime-context.ts)
- [packages/eve/src/tracing/agent-otel-session-context.ts](packages/eve/src/tracing/agent-otel-session-context.ts)
- [packages/eve/src/tracing/agent-otel-usage.ts](packages/eve/src/tracing/agent-otel-usage.ts)
- [packages/eve/src/tracing/agent-span-contract.ts](packages/eve/src/tracing/agent-span-contract.ts)
- [packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts](packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts)
- [packages/eve/src/tracing/agent-tool-instrumentation.ts](packages/eve/src/tracing/agent-tool-instrumentation.ts)
- [packages/eve/src/tracing/agent-trace-context-codec.ts](packages/eve/src/tracing/agent-trace-context-codec.ts)
- [packages/eve/src/tracing/agent-trace-context-store.test.ts](packages/eve/src/tracing/agent-trace-context-store.test.ts)
- [packages/eve/src/tracing/agent-trace-context-store.ts](packages/eve/src/tracing/agent-trace-context-store.ts)
- [packages/eve/src/tracing/agent-trace-state.ts](packages/eve/src/tracing/agent-trace-state.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.ts](packages/eve/src/tracing/install-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts](packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts)
- [packages/eve/src/tracing/otel-declaration.ts](packages/eve/src/tracing/otel-declaration.ts)
- [packages/eve/src/tracing/otel-registration.scenario.test.ts](packages/eve/src/tracing/otel-registration.scenario.test.ts)
- [packages/eve/src/tracing/otel-registration.test.ts](packages/eve/src/tracing/otel-registration.test.ts)
- [packages/eve/src/tracing/otel-registration.ts](packages/eve/src/tracing/otel-registration.ts)
- [packages/eve/src/tracing/sampled-trace.ts](packages/eve/src/tracing/sampled-trace.ts)

</details>



## Purpose and Scope

This document specifies the OpenTelemetry (OTel) instrumentation architecture within the Eve framework. It covers the core initialization function `createAgentOtelInstrumentation`, the hierarchical span lifecycle scopes (session, turn, attempt, and action), deterministic idempotency keys, trace capture policies driven by channel audiences, and trace context propagation across serverless worker boundaries and remote agent calls.

Sources: `[packages/eve/src/tracing/agent-otel-provider.ts:84-108]`, `[packages/eve/src/instrumentation/lifecycle.ts:18-150]`

---

## Instrumentation Factory (`createAgentOtelInstrumentation`)

The primary entrypoint for Eve's OpenTelemetry integration is `createAgentOtelInstrumentation`, which accepts an `AgentOtelInstrumentationInput` configuration and returns an `AgentOtelInstrumentation` definition containing lifecycle hooks and trace context runners.

```ts
export function createAgentOtelInstrumentation(
  input: AgentOtelInstrumentationInput,
): AgentOtelInstrumentation { ... }
```

The function coordinates several specialized instrumentation sub-modules:
- **Actions**: `createAgentActionInstrumentation` manages durable `agent.action` spans around runtime dispatches (`[packages/eve/src/tracing/agent-action-instrumentation.ts:58-69]()`).
- **Approvals**: `createAgentApprovalInstrumentation` wraps Human-in-the-Loop (HITL) authorization gates (`[packages/eve/src/tracing/agent-otel-provider.ts:134-139]()`).
- **Tools**: `createAgentToolInstrumentation` instruments individual tool executions (`[packages/eve/src/tracing/agent-otel-provider.ts:140-153]()`).
- **Memory**: `createAgentMemoryInstrumentation` tracks memory scope reads and writes (`[packages/eve/src/tracing/agent-otel-provider.ts:154-154]()`).
- **Session & Turn Context**: `createAgentOtelSessionContext` handles session/turn initialization, trace seeding, and sampling decisions (`[packages/eve/src/tracing/agent-otel-session-context.ts:51-137]()`).

### Diagram: Initialization & Subsystem Delegation

```mermaid
graph TD
  A["Client Request"] --> B["createAgentOtelInstrumentation()"]
  B --> C["createAgentOtelSessionContext()"]
  B --> D["createAgentActionInstrumentation()"]
  B --> E["createAgentToolInstrumentation()"]
  B --> F["createAgentApprovalInstrumentation()"]
  B --> G["createAgentMemoryInstrumentation()"]
  C --> H["AgentSessionTraceState / AgentTurnTraceState"]
  D --> I["AgentActionTraceState"]
  E --> J["Tool Spans"]
  F --> K["Approval Spans"]
  G --> L["Memory Spans"]

  subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
  end
```
Sources: `[packages/eve/src/tracing/agent-otel-provider.ts:111-157]`, `[packages/eve/src/tracing/agent-otel-session-context.ts:51-137]`, `[packages/eve/src/tracing/agent-action-instrumentation.ts:58-69]`

---

## Structural Scopes & Idempotency Keys

Eve structures traces into a strict hierarchy of execution scopes. Each scope is associated with an explicit idempotency key constructor, allowing durable state stores to prevent duplicate recording across retries or worker restarts.

### Hierarchy Scopes

1. **Session Scope (`session`)**: Represents an entire conversation session. Created via `sessionIdempotencyKey(sessionId)` (`[packages/eve/src/instrumentation/lifecycle.ts:116-118]()`).
2. **Turn Scope (`turn`)**: Represents a single user input or autonomous scheduler tick. Created via `turnIdempotencyKey(sessionId, turnId)` (`[packages/eve/src/instrumentation/lifecycle.ts:120-122]()`).
3. **Attempt Scope (`step.attempt`)**: Represents a model generation attempt within a specific step. Defined by `InstrumentationAttemptScope` and keyed via `attemptIdempotencyKey(scope)` (`[packages/eve/src/instrumentation/lifecycle.ts:18-27]`, `[124-126]()`).
4. **Model Call Scope (`model`)**: A lower-level execution of an LLM call inside a step, keyed via `modelCallIdempotencyKey(scope, stepNumber)` (`[packages/eve/src/instrumentation/lifecycle.ts:129-134]()`).
5. **Action/Tool Scope (`action`)**: Represents tool executions, subagent calls, or remote agent dispatches, keyed via `actionIdempotencyKey` or `toolCallIdempotencyKey` (`[packages/eve/src/instrumentation/lifecycle.ts:136-142]()`).

Sources: `[packages/eve/src/instrumentation/lifecycle.ts:18-150]`, `[packages/eve/src/tracing/agent-trace-state.ts:16-70]`

---

## Trace Capture Policies & Channel Audience

Tracing behavior is guarded by `TraceCapturePolicy` declarations and `ChannelAudience` levels (`public`, `private`, `unknown`) (`[packages/eve/src/tracing/otel-declaration.ts:84]`, `[packages/eve/src/shared/channel-audience.ts]()`). The policy determines whether inputs, outputs, or entire traces are recorded.

```mermaid
graph TD
  A["Incoming Event & Context"] --> B["normalizeChannelAudience()"]
  B --> C["resolveTracePolicyDecision()"]
  C --> D{"Decision Action?"}
  D -->|Drop| E["Suppress Span / Emit Empty"]
  D -->|Record| F["Apply Content Options (recordInputs / recordOutputs)"]
  F --> G["Export Filtered Span Processor"]

  subgraph "Code Entity Space"
    B["normalizeChannelAudience()"]
    C["resolveTracePolicyDecision()"]
    G["contentFilteringProcessor()"]
  end
```
Sources: `[packages/eve/src/tracing/agent-otel-provider.ts:45-53]`, `[packages/eve/src/tracing/otel-declaration.ts:84]`, `[packages/eve/src/tracing/content-span-processor.ts]`

---

## Trace Context Propagation Across Workers & Remote Agents

When an Eve worker dispatches work to a remote agent (`defineRemoteAgent`) or encounters a serverless worker handoff, trace context must be serialized and propagated (`[docs/guides/remote-agents.md:6-18]()`).

### Propagation Mechanism

- **Trace Seeds**: `InstrumentationTraceSeed` encapsulates `traceId`, `spanId`, `traceFlags`, and capture decisions (`[packages/eve/src/instrumentation/lifecycle.ts:64]`).
- **Forwarded Trace Policies**: Handled via `ParentTraceContextKey` and baggage headers, allowing child workers or remote agents to inherit the strict telemetry ceilings of their caller without expanding access (`[packages/eve/src/tracing/agent-otel-session-context.ts:80-134]`, `[packages/eve/src/subagents/remote-dispatch.ts]()`).
- **State Store Persistence**: Durable state stores (`AgentTraceStateStore`) persist session, turn, and invocation state (`[packages/eve/src/tracing/agent-trace-state.ts:90-133]()`), enabling suspended or migrated serverless functions to resume span hierarchies seamlessly.

Sources: `[packages/eve/src/tracing/agent-otel-session-context.ts:80-134]`, `[packages/eve/src/subagents/remote-dispatch.ts]`, `[packages/eve/src/tracing/agent-trace-state.ts:90-133]`

---


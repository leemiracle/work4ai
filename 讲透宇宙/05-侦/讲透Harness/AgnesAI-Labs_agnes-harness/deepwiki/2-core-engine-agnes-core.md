<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 2 Core Engine (@agnes/core) · fetched 2026-11-13 -->

# Core Engine (@agnes/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/reduce/chunked-map.ts](packages/core/src/reduce/chunked-map.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fork-live-parent.test.ts](packages/core/test/fork-live-parent.test.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/core/test/open-replay.test.ts](packages/core/test/open-replay.test.ts)
- [packages/core/test/reduce-equivalence.test.ts](packages/core/test/reduce-equivalence.test.ts)
- [packages/core/test/reduce-purity.test.ts](packages/core/test/reduce-purity.test.ts)
- [packages/core/test/reducer.test.ts](packages/core/test/reducer.test.ts)
- [packages/core/test/tracker.test.ts](packages/core/test/tracker.test.ts)
- [packages/core/testkit/encode-ledger-state.ts](packages/core/testkit/encode-ledger-state.ts)
- [packages/core/testkit/index.ts](packages/core/testkit/index.ts)
- [packages/core/testkit/op-cell-cases.ts](packages/core/testkit/op-cell-cases.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)

</details>



The `@agnes/core` package is the core execution engine of the Agnes Harness (AGH). It implements an event-sourced agent loop, state machine progression, session ledger durability, tool orchestration, and multi-agent tree delegation. This document provides a high-level overview of the core engine subsystems. 

---

## Sessions, Kernel and the Ledger

The core engine is anchored by the `Kernel` class [packages/core/src/kernel.ts:79-132] and the `SessionImpl` runtime [packages/core/src/step/session.ts]. The `Kernel` acts as the composition root, managing shared registries for tools, hooks, and resources while instantiating isolated session instances. Each session maintains a state-tracked ledger via `SessionLogImpl` [packages/core/src/log/session-log.ts:77-188], which provides append-only event durability, optimistic concurrency control through writer leases, and in-memory materialized register maps.

For comprehensive details on composition roots, session log lifecycle, writer leases, register states (`op.state`), and session recovery, see [Sessions, Kernel and the Ledger](#2.1).

Diagram: Kernel Composition and Session Routing
```mermaid
graph TD
    Kernel["Kernel"] -->|creates| Session["SessionImpl"]
    Session -->|appends| Log["SessionLogImpl"]
    Log -->|persists via| Storage["StorageAdapter"]
    Kernel -->|registers| Tools["ToolRegistry"]
    Session -->|evaluates| Tracker["StateTracker"]
```
Sources: `packages/core/src/kernel.ts`, `packages/core/src/step/session.ts`, `packages/core/src/log/session-log.ts`

---

## Step Machine: Inference, Tools, Gates

The agent execution model operates via an event-sourced step phase machine. A session turn advances through request derivation, model inference (`runInference`), tool execution batches (`runToolsPhase`), stop gate evaluations, and context compaction or summarization [packages/core/src/step/session.ts]. The step machine ensures that every state transition is recorded as an immutable event before proceeding to subsequent phases.

For detailed information on request derivation, inference loops, tool dispatch batches, stop gates, and compaction routines, see [Step Machine: Inference, Tools, Gates](#2.2).

Diagram: Step Phase Transition Loop
```mermaid
graph TD
    Start["TurnStart"] --> Derive["DeriveRequest"]
    Derive --> Infer["runInference"]
    Infer --> Gate["StopGates"]
    Gate -->|tools requested| Tools["runToolsPhase"]
    Tools --> Infer
    Gate -->|completed| End["TurnEnd"]
```
Sources: `packages/core/src/step/session.ts`, `packages/core/src/kernel.ts`

---

## Tool Execution, Policy and Approvals

Tool execution in `@agnes/core` is governed by strict policy envelopes, taint propagation, and approval workflows. When an agent requests a tool invocation, the harness evaluates resolved tool call policies, checks permission grants, and manages interactive approval states (`approveAndExecute`) [packages/core/src/step/session.ts]. Unverified or high-risk tool operations taint the session state and enforce sandbox boundaries.

For deep technical details on approval callbacks, resolved policies, taint tracking, and grant scopes, see [Tool Execution, Policy and Approvals](#2.3).

Sources: `packages/core/src/step/session.ts`, `packages/core/src/registry/tool-policy.ts`

---

## Subagents: Fork and Spawn

Child session creation is handled by `KernelChildren` [packages/core/src/child/factory.ts:28-38], which implements the `ChildrenFactory` interface. The engine supports branching an existing session via `fork` or creating independent child tasks via `spawn`. Subagent generation depth, token budgets (`treeBudgetCredits`), fan-out limits, and workspace sandboxing are strictly enforced at creation time to prevent runaway recursion.

For details on child session factories, budget inheritances, generation depth checks, and workspace isolation, see [Subagents: Fork and Spawn](#2.4).

Sources: `packages/core/src/child/factory.ts`, `packages/core/src/kernel.ts`

---


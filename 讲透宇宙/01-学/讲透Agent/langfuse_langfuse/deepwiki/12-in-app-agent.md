<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 12 In-App Agent · fetched 2026-11-13 -->

# In-App Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/src/features/inAppAgent/types.ts](packages/shared/src/features/inAppAgent/types.ts)
- [packages/shared/src/in-app-agent/constants.ts](packages/shared/src/in-app-agent/constants.ts)
- [packages/shared/src/in-app-agent/schema.ts](packages/shared/src/in-app-agent/schema.ts)
- [packages/shared/src/in-app-agent/server/persistence.ts](packages/shared/src/in-app-agent/server/persistence.ts)
- [packages/shared/src/in-app-agent/server/runLifecycle.test.ts](packages/shared/src/in-app-agent/server/runLifecycle.test.ts)
- [packages/shared/src/in-app-agent/server/runLifecycle.ts](packages/shared/src/in-app-agent/server/runLifecycle.ts)
- [packages/shared/src/in-app-agent/server/tunables.ts](packages/shared/src/in-app-agent/server/tunables.ts)
- [web/src/__tests__/server/in-app-agent-api-route-auth.servertest.ts](web/src/__tests__/server/in-app-agent-api-route-auth.servertest.ts)
- [web/src/__tests__/server/in-app-agent-background-run.servertest.ts](web/src/__tests__/server/in-app-agent-background-run.servertest.ts)
- [web/src/__tests__/server/in-app-agent-persistence.servertest.ts](web/src/__tests__/server/in-app-agent-persistence.servertest.ts)
- [web/src/features/in-app-agent/server/backgroundRunService.ts](web/src/features/in-app-agent/server/backgroundRunService.ts)
- [web/src/features/in-app-agent/server/router.ts](web/src/features/in-app-agent/server/router.ts)
- [worker/src/features/in-app-agent/executeInAppAgentRun.test.ts](worker/src/features/in-app-agent/executeInAppAgentRun.test.ts)
- [worker/src/features/in-app-agent/executeInAppAgentRun.ts](worker/src/features/in-app-agent/executeInAppAgentRun.ts)
- [worker/src/features/in-app-agent/runtime/agent.test.ts](worker/src/features/in-app-agent/runtime/agent.test.ts)
- [worker/src/features/in-app-agent/runtime/agent.ts](worker/src/features/in-app-agent/runtime/agent.ts)
- [worker/src/features/in-app-agent/runtime/instrumentation.test.ts](worker/src/features/in-app-agent/runtime/instrumentation.test.ts)
- [worker/src/features/in-app-agent/runtime/instrumentation.ts](worker/src/features/in-app-agent/runtime/instrumentation.ts)

</details>



## Purpose and scope

The In-App Agent is a project-scoped assistant whose browser-facing conversation is backed by durable runs executed by workers. This parent page summarizes how its AG-UI event stream, run lifecycle, sandbox, and MCP tools fit together; implementation details are covered in the child pages. [web/src/features/in-app-agent/server/router.ts:111-128](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:118-155]()

Sources: [web/src/features/in-app-agent/server/router.ts:111-128](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:118-155]()

## Agent Architecture & AG-UI Protocol

The web layer exposes `inAppAgentRouter` procedures for project-scoped conversations and run operations. A run request carries a message and AG-UI context; server-side code validates and stores that request for worker execution. The worker’s `createAgUiStream` produces the agent event stream, while shared persistence stores conversation events with per-conversation sequence numbers for replay and watching. [web/src/features/in-app-agent/server/router.ts:61-99](), [web/src/features/in-app-agent/server/router.ts:111-128](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:68-77](), [packages/shared/src/in-app-agent/server/persistence.ts:69-79]()

The event log supports distinct uses: persisted events can be replayed or projected for display, and the worker instrumentation converts agent activity into Langfuse observations. This is the high-level basis for the one-log/three-derivations contract. For the event vocabulary, UI components, and lifecycle details, see [Agent Architecture & AG-UI Protocol](#12.1). [packages/shared/src/in-app-agent/server/persistence.ts:25-42](), [worker/src/features/in-app-agent/runtime/instrumentation.ts:136-164]()

Sources: [web/src/features/in-app-agent/server/router.ts:61-99](), [web/src/features/in-app-agent/server/router.ts:111-128](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:68-77](), [packages/shared/src/in-app-agent/server/persistence.ts:25-42](), [packages/shared/src/in-app-agent/server/persistence.ts:69-79](), [worker/src/features/in-app-agent/runtime/instrumentation.ts:136-164]()

**Natural-language request to code entities: protocol and persistence**

```mermaid
flowchart LR
    User["Natural-language message"] --> Router["inAppAgentRouter"]
    Router --> Lifecycle["createQueuedRun"]
    Lifecycle --> Run["InAppAgentRun"]
    Run --> Event["InAppAgentEvent"]
    Event --> Replay["getConversationMessagesForReplay"]
    Event --> Display["projectInAppAgentMessagesForDisplay"]
    Event --> Watch["watchConversationFrames"]
```

Sources: [web/src/features/in-app-agent/server/router.ts:61-77](), [web/src/features/in-app-agent/server/router.ts:111-128](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:138-219](), [packages/shared/src/in-app-agent/server/persistence.ts:69-79](), [packages/shared/src/in-app-agent/server/persistence.ts:155-223](), [web/src/__tests__/server/in-app-agent-persistence.servertest.ts:39-59]()

## Agent Runtime & Sandbox

The worker claims queued runs before execution and hands the agent input to `createAgUiStream`. The runtime uses Mastra’s `Agent` and `MastraAgent` integrations, an MCP client, and sandbox tool wiring; the worker also registers active runs so shutdown can abort them. [worker/src/features/in-app-agent/executeInAppAgentRun.ts:85-93](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:118-127](), [worker/src/features/in-app-agent/runtime/agent.ts:1-16](), [worker/src/features/in-app-agent/runtime/agent.ts:39-59]()

The runtime formats request and sandbox context for the agent. The prompt describes the sandbox as supporting file operations and shell commands, with no egress network connection; provider configuration and sandbox lifecycle specifics belong in [Agent Runtime & Sandbox](#12.2). [worker/src/features/in-app-agent/runtime/agent.ts:142-154]()

Sources: [worker/src/features/in-app-agent/executeInAppAgentRun.ts:85-93](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:118-127](), [worker/src/features/in-app-agent/runtime/agent.ts:1-16](), [worker/src/features/in-app-agent/runtime/agent.ts:39-59](), [worker/src/features/in-app-agent/runtime/agent.ts:142-154]()

**Natural-language task to code entities: runtime and tools**

```mermaid
flowchart LR
    Task["Natural-language task"] --> Execute["executeInAppAgentRun"]
    Execute --> Stream["createAgUiStream"]
    Stream --> Agent["MastraAgent and Agent"]
    Agent --> MCP["MCPClient"]
    Agent --> SandboxTools["createSandboxTools"]
    SandboxTools --> Sandbox["InAppAgentSandbox"]
    Stream --> Events["Ag-UI events"]
    Events --> Persist["appendRunEvents"]
```

Sources: [worker/src/features/in-app-agent/executeInAppAgentRun.ts:118-127](), [worker/src/features/in-app-agent/runtime/agent.ts:1-16](), [worker/src/features/in-app-agent/runtime/agent.ts:39-59](), [packages/shared/src/in-app-agent/server/persistence.ts:155-170]()

## Agent Persistence & MCP Integration

PostgreSQL is the authority for run lifecycle transitions. `claimQueuedRun` uses a conditional update to move a queued run to running; heartbeats and terminal transitions likewise check run status. Conversation events are appended with sequence numbers, which provide the cursor used to attach a live event tail to a snapshot. [packages/shared/src/in-app-agent/server/runLifecycle.ts:35-58](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:64-84](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:92-124](), [packages/shared/src/in-app-agent/server/persistence.ts:69-79](), [packages/shared/src/in-app-agent/server/persistence.ts:155-223]()

MCP tool availability is filtered through policy, and the agent runtime applies tool approval handling. The worker creates and cleans up run-scoped MCP API keys as part of execution. For persistence mechanics, policy rules, tool results, compaction, and prompt seeding, see [Agent Persistence & MCP Integration](#12.3). [worker/src/features/in-app-agent/runtime/agent.ts:46-58](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:12-15](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:47-62](), [web/src/__tests__/server/in-app-agent-api-route-auth.servertest.ts:70-120]()

Sources: [packages/shared/src/in-app-agent/server/runLifecycle.ts:35-58](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:64-84](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:92-124](), [packages/shared/src/in-app-agent/server/persistence.ts:69-79](), [packages/shared/src/in-app-agent/server/persistence.ts:155-223](), [worker/src/features/in-app-agent/runtime/agent.ts:46-58](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:12-15](), [worker/src/features/in-app-agent/executeInAppAgentRun.ts:47-62](), [web/src/__tests__/server/in-app-agent-api-route-auth.servertest.ts:70-120]()

**Run execution and persistence overview**

```mermaid
flowchart TD
    Submit["startBackgroundRun"] --> Queued["createQueuedRun"]
    Queued --> Queue["InAppAgentRunQueue"]
    Queue --> Worker["executeInAppAgentRun"]
    Worker --> Claim["claimQueuedRun"]
    Claim --> Stream["createAgUiStream"]
    Stream --> MCP["MCPClient and tool policy"]
    Stream --> Append["appendRunEvents"]
    Append --> Log["InAppAgentEvent"]
    Worker --> Finish["finishClaimedRun"]
```

Sources: [worker/src/features/in-app-agent/executeInAppAgentRun.ts:118-155](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:35-58](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:92-124](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:138-219](), [worker/src/features/in-app-agent/runtime/agent.ts:15-16](), [worker/src/features/in-app-agent/runtime/agent.ts:46-58](), [web/src/__tests__/server/in-app-agent-background-run.servertest.ts:67-86]()

## Child Pages

- [Agent Architecture & AG-UI Protocol](#12.1) — Event vocabulary, one-log/three-derivations contract, layer boundaries, lifecycle, and browser UI.
- [Agent Runtime & Sandbox](#12.2) — Worker execution, model and MCP runtime, sandbox lifecycle, tool operations, and security model.
- [Agent Persistence & MCP Integration](#12.3) — Durable run and event storage, cursors, MCP policy, tool results, compaction, and prompt seeding.

Sources: [web/src/features/in-app-agent/server/router.ts:61-77](), [packages/shared/src/in-app-agent/server/persistence.ts:69-79](), [worker/src/features/in-app-agent/runtime/agent.ts:1-16](), [packages/shared/src/in-app-agent/server/runLifecycle.ts:35-58]()

---


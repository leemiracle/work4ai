<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · extra page Human-in-the-Loop, Memory & Background Tasks · fetched 2026-11-19 -->

# Human-in-the-Loop, Memory & Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/routes/__tests__/memories.spec.js](api/server/routes/__tests__/memories.spec.js)
- [api/server/routes/memories.js](api/server/routes/memories.js)
- [api/server/routes/memories.test.js](api/server/routes/memories.test.js)
- [api/server/services/Endpoints/agents/subagentThreadStore.js](api/server/services/Endpoints/agents/subagentThreadStore.js)
- [api/server/services/Endpoints/agents/subagentThreadStore.spec.js](api/server/services/Endpoints/agents/subagentThreadStore.spec.js)
- [api/test/__mocks__/logger.js](api/test/__mocks__/logger.js)
- [e2e/specs/mock/scenarios/mcp-env-approval.spec.ts](e2e/specs/mock/scenarios/mcp-env-approval.spec.ts)
- [e2e/specs/mock/scenarios/mcp-scoped-approval.spec.ts](e2e/specs/mock/scenarios/mcp-scoped-approval.spec.ts)
- [e2e/specs/mock/scenarios/memory-token-count.spec.ts](e2e/specs/mock/scenarios/memory-token-count.spec.ts)
- [packages/api/src/agents/__tests__/memory.test.ts](packages/api/src/agents/__tests__/memory.test.ts)
- [packages/api/src/agents/background.shutdown.spec.ts](packages/api/src/agents/background.shutdown.spec.ts)
- [packages/api/src/agents/background.spec.ts](packages/api/src/agents/background.spec.ts)
- [packages/api/src/agents/background.ts](packages/api/src/agents/background.ts)
- [packages/api/src/agents/backgroundCompletion.ts](packages/api/src/agents/backgroundCompletion.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.spec.ts](packages/api/src/agents/backgroundCompletionWakeup.spec.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.ts](packages/api/src/agents/backgroundCompletionWakeup.ts)
- [packages/api/src/agents/guard.spec.ts](packages/api/src/agents/guard.spec.ts)
- [packages/api/src/agents/guard.ts](packages/api/src/agents/guard.ts)
- [packages/api/src/agents/handlers.background.spec.ts](packages/api/src/agents/handlers.background.spec.ts)
- [packages/api/src/agents/handlers.shutdown.spec.ts](packages/api/src/agents/handlers.shutdown.spec.ts)
- [packages/api/src/agents/harvest.ts](packages/api/src/agents/harvest.ts)
- [packages/api/src/agents/hitl/allow.ts](packages/api/src/agents/hitl/allow.ts)
- [packages/api/src/agents/hitl/hookLoader.spec.ts](packages/api/src/agents/hitl/hookLoader.spec.ts)
- [packages/api/src/agents/hitl/hookLoader.ts](packages/api/src/agents/hitl/hookLoader.ts)
- [packages/api/src/agents/hitl/hooks.spec.ts](packages/api/src/agents/hitl/hooks.spec.ts)
- [packages/api/src/agents/hitl/hooks.ts](packages/api/src/agents/hitl/hooks.ts)
- [packages/api/src/agents/hitl/index.ts](packages/api/src/agents/hitl/index.ts)
- [packages/api/src/agents/hitl/modes.spec.ts](packages/api/src/agents/hitl/modes.spec.ts)
- [packages/api/src/agents/hitl/modes.ts](packages/api/src/agents/hitl/modes.ts)
- [packages/api/src/agents/hitl/policy.spec.ts](packages/api/src/agents/hitl/policy.spec.ts)
- [packages/api/src/agents/hitl/policy.ts](packages/api/src/agents/hitl/policy.ts)
- [packages/api/src/agents/hitl/runtime.spec.ts](packages/api/src/agents/hitl/runtime.spec.ts)
- [packages/api/src/agents/hitl/runtime.ts](packages/api/src/agents/hitl/runtime.ts)
- [packages/api/src/agents/initialize.files.spec.ts](packages/api/src/agents/initialize.files.spec.ts)
- [packages/api/src/agents/memory.spec.ts](packages/api/src/agents/memory.spec.ts)
- [packages/api/src/agents/memory.ts](packages/api/src/agents/memory.ts)
- [packages/api/src/agents/subagentTaskRouting.ts](packages/api/src/agents/subagentTaskRouting.ts)
- [packages/api/src/agents/subagentThreads.spec.ts](packages/api/src/agents/subagentThreads.spec.ts)
- [packages/api/src/agents/subagentThreads.ts](packages/api/src/agents/subagentThreads.ts)
- [packages/api/src/agents/view.spec.ts](packages/api/src/agents/view.spec.ts)
- [packages/api/src/agents/view.ts](packages/api/src/agents/view.ts)
- [packages/api/src/memory/authorization.spec.ts](packages/api/src/memory/authorization.spec.ts)
- [packages/api/src/memory/authorization.ts](packages/api/src/memory/authorization.ts)
- [packages/api/src/memory/handlers.ts](packages/api/src/memory/handlers.ts)
- [packages/api/src/memory/index.ts](packages/api/src/memory/index.ts)
- [packages/api/src/middleware/access.spec.ts](packages/api/src/middleware/access.spec.ts)
- [packages/api/src/middleware/access.ts](packages/api/src/middleware/access.ts)
- [packages/data-provider/src/types/subagents.ts](packages/data-provider/src/types/subagents.ts)
- [packages/data-schemas/src/methods/message.spec.ts](packages/data-schemas/src/methods/message.spec.ts)
- [packages/data-schemas/src/methods/message.ts](packages/data-schemas/src/methods/message.ts)
- [packages/data-schemas/src/schema/memory.ts](packages/data-schemas/src/schema/memory.ts)
- [packages/data-schemas/src/schema/message.ts](packages/data-schemas/src/schema/message.ts)
- [packages/data-schemas/src/types/message.ts](packages/data-schemas/src/types/message.ts)

</details>



## Purpose and scope

This page describes the agent-run components for Human-in-the-Loop (HITL) approval, persistent memory tools, background tool execution, subagent threads, and the compaction-related integration points visible in the supplied code. [packages/api/src/agents/run.ts:74-138](), [packages/api/src/agents/memory.ts:76-96](), [packages/api/src/agents/background.ts:1-31](), [packages/api/src/agents/subagentThreads.ts:81-108](), [api/server/controllers/agents/client.js:193-210]()

Sources: [packages/api/src/agents/run.ts:74-138](), [packages/api/src/agents/memory.ts:76-96](), [packages/api/src/agents/background.ts:1-31](), [packages/api/src/agents/subagentThreads.ts:81-108](), [api/server/controllers/agents/client.js:193-210]()

---

## Human-in-the-Loop (HITL) Approval Policy and Resume

HITL wiring is assembled in the agent-run path. `run.ts` imports policy resolution, approval hooks, approval-session helpers, `buildHITLRunWiring`, and the agent checkpointer; the controller’s imports include helpers for constructing pending actions and capturing approval bindings. [packages/api/src/agents/run.ts:74-138](), [api/server/controllers/agents/client.js:43-60]()

The provided excerpts show the integration points, but not the implementations of the policy resolver, approval hooks, checkpointing, or resume handler. The table therefore identifies the visible responsibilities without inferring policy precedence or persistence behavior not established by these excerpts.

| Concern | Visible code entities | What the supplied excerpt establishes |
|---|---|---|
| Policy resolution | `resolveToolApprovalPolicy` | Resolves the effective policy from layered sources (endpoint, agent, skills, attached code environment). [packages/api/src/agents/hitl/policy.ts:63-78]() |
| Policy enablement | `isHITLEnabled` | Checks if the policy is explicitly enabled. [packages/api/src/agents/hitl/policy.ts:95-99]() |
| Pause capability | `isToolApprovalPauseCapable` | Determines if the policy can structurally return `ask` for any tool. [packages/api/src/agents/hitl/policy.ts:111-148]() |
| Policy mapping | `mapToolApprovalPolicy` | Maps the policy for use by the SDK's `createToolPolicyHook`. [packages/api/src/agents/hitl/runtime.ts:112-116]() |
| Hook wiring | `buildToolApprovalHooks`, `buildHITLRunWiring` | These components are imported by `run.ts` for agent-run setup. `buildHITLRunWiring` assembles static and programmatic hooks. [packages/api/src/agents/run.ts:114-138](), [packages/api/src/agents/hitl/runtime.ts:59-177]() |
| Approval session | `createAgentToolApprovalSession`, `bindRunToolApprovalSession` | These session helpers are imported by `run.ts`. [packages/api/src/agents/run.ts:114-118]() |
| Checkpoint support | `getAgentCheckpointer` | The run module imports the checkpointer; the excerpt does not show how checkpoints are stored or resumed. [packages/api/src/agents/run.ts:128-134]() |
| Pending action and bindings | `buildPendingAction`, `toClientPendingAction`, `captureRunToolApprovalBindings` | The controller imports these helpers; their implementations are not included in the excerpt. [api/server/controllers/agents/client.js:43-60]() |

Sources: [packages/api/src/agents/run.ts:74-138](), [api/server/controllers/agents/client.js:43-60](), [packages/api/src/agents/hitl/policy.ts:63-78](), [packages/api/src/agents/hitl/policy.ts:95-99](), [packages/api/src/agents/hitl/policy.ts:111-148](), [packages/api/src/agents/hitl/runtime.ts:59-177]()

### HITL run wiring: natural-language concepts to code entities

The diagram maps the approval concepts to the symbols named in the run setup and controller imports. It shows visible associations, not undocumented internal call order.

**Diagram: HITL concepts and run/controller entities**

```mermaid
flowchart LR
    Policy["Approval policy (TToolApprovalPolicy)"] --> Resolve["resolveToolApprovalPolicy"]
    Policy --> IsEnabled["isHITLEnabled"]
    Policy --> IsPauseCapable["isToolApprovalPauseCapable"]
    Policy --> MapPolicy["mapToolApprovalPolicy"]
    Hooks["Programmatic hooks"] --> BuildHooks["buildToolApprovalHooks"]
    Resolve --> Wiring["buildHITLRunWiring"]
    BuildHooks --> Wiring
    MapPolicy --> Wiring
    Wiring --> HookRegistry["HookRegistry"]
    Session["Approval session"] --> CreateSession["createAgentToolApprovalSession"]
    Session --> BindSession["bindRunToolApprovalSession"]
    Checkpoint["Checkpoint support"] --> Checkpointer["getAgentCheckpointer"]
    Pending["Pending action representation"] --> BuildPending["buildPendingAction"]
    Pending --> ClientPending["toClientPendingAction"]
    Bindings["Approval bindings"] --> CaptureBindings["captureRunToolApprovalBindings"]
```

Sources: [packages/api/src/agents/run.ts:114-138](), [api/server/controllers/agents/client.js:43-60](), [packages/api/src/agents/hitl/policy.ts:63-78](), [packages/api/src/agents/hitl/policy.ts:95-99](), [packages/api/src/agents/hitl/policy.ts:111-148](), [packages/api/src/agents/hitl/runtime.ts:59-177]()

---

## Agent Memory Tools

`memory.ts` defines `set_memory` and `delete_memory` tool names, memory instructions, and the `createMemoryTool` factory. The instructions tell the agent to use memory tools only when the user asks to remember or forget information, and not to store information merely because it appeared in conversation. [packages/api/src/agents/memory.ts:76-132]()

`formatMemoryContext` formats the persistent-memory instructions and, when available, existing user memory. For an empty store it can announce that memory is available; callers can disable that announcement with `announceEmpty`. [packages/api/src/agents/memory.ts:76-90]()

`createMemoryTool` accepts a user ID, an optional agent partition, memory methods, optional key and size constraints, token-count state, filters, and an `onWrite` callback. Its local `writeChain` and per-key token-count map support serialized writes and updating token accounting when an existing key is replaced. The excerpt shows the setup and rationale, but not the complete tool handlers or their persistence and event-emission behavior. [packages/api/src/agents/memory.ts:136-178]()

| Memory concern | Code entity | Details visible in the supplied excerpt |
|---|---|---|
| Tool identifiers | `SET_MEMORY_TOOL_NAME`, `DELETE_MEMORY_TOOL_NAME` | The identifiers are `set_memory` and `delete_memory`. [packages/api/src/agents/memory.ts:93-94]() |
| User-facing memory context | `memoryInstructions`, `formatMemoryContext` | Supplies instructions and optionally formats existing memory or an empty-store announcement. [packages/api/src/agents/memory.ts:76-90]() |
| Tool construction | `createMemoryTool` | Takes user and optional agent scope alongside memory methods and limits. [packages/api/src/agents/memory.ts:136-162]() |
| Write coordination | `writeChain`, `currentTokensByKey` | Serializes writes and tracks per-key token contributions in the factory’s local state. [packages/api/src/agents/memory.ts:163-172]() |
| Tool use policy | `getDefaultInstructions` | Restricts memory actions to explicit user requests. [packages/api/src/agents/memory.ts:103-132]() |

Sources: [packages/api/src/agents/memory.ts:76-90](), [packages/api/src/agents/memory.ts:93-94](), [packages/api/src/agents/memory.ts:103-132](), [packages/api/src/agents/memory.ts:136-178]()

### Memory flow: natural-language concepts to code entities

This diagram links the user’s memory request to the tool names and factory parameters present in the excerpt. The actual persistence implementation is not shown.

**Diagram: Memory request and tool construction**

```mermaid
flowchart LR
    UserRequest["Explicit request to remember or forget"] --> Instructions["getDefaultInstructions"]
    Instructions --> ToolNames["SET_MEMORY_TOOL_NAME / DELETE_MEMORY_TOOL_NAME"]
    ToolNames --> Factory["createMemoryTool"]
    Factory --> UserScope["userId"]
    Factory --> AgentScope["optional agentId"]
    Factory --> Methods["MemoryMethods.setMemory / deleteMemory"]
    Factory --> Limits["tokenLimit / validKeys / charLimit"]
    Context["Existing memory"] --> Format["formatMemoryContext"]
    Format --> Prompt["memoryInstructions and formatted context"]
```

Sources: [packages/api/src/agents/memory.ts:76-96](), [packages/api/src/agents/memory.ts:103-132](), [packages/api/src/agents/memory.ts:136-162]()

---

## Background Tasks & Subagent Threads

### Background Tool Execution

The background-task module describes a host-side path for detaching eligible event-driven tool calls. The graph receives a synthetic handle so its superstep can resolve while the real invocation runs separately; the model can retrieve results using the `check_background_task` poll tool. [packages/api/src/agents/background.ts:1-10]()

The feature is gated by the `AgentCapabilities.run_in_background` capability and per-tool `tool_options[name].run_in_background` configuration. The code-execution tools `execute_code` and `bash_tool` are described as background-native when the capability is enabled, unless explicitly opted out. [packages/api/src/agents/background.ts:25-31]()

Background work remains owned by one Node process. The module documents a separate deadline signal for detached invocation, result persistence onto the invoking response in some cases, and the limitation that process death does not recreate a live tool execution. Ephemeral request-scoped MCP tools are kept in the foreground because their connection is torn down at request end. [packages/api/src/agents/background.ts:12-23]()

`CHECK_BACKGROUND_TASK_NAME` is the host-special-cased poll tool. The module also defines a set of tools that must not be backgrounded, including memory tools, `ask_user_question`, the subagent tool, and the poll tool itself. [packages/api/src/agents/background.ts:130-159]()

| Background concern | Code entity | Visible behavior |
|---|---|---|
| Request argument | `RUN_IN_BACKGROUND_ARG` | The argument is named `run_in_background`. [packages/api/src/agents/background.ts:111-112]() |
| Poll tool | `CHECK_BACKGROUND_TASK_NAME` | The host-special-cased poll tool is derived from `Constants.CHECK_BACKGROUND_TASK`. [packages/api/src/agents/background.ts:130-131]() |
| Tool eligibility | `EXCLUDED_BACKGROUND_TOOL_NAMES` | The exclusion set includes `set_memory`, `delete_memory`, `ask_user_question`, `subagent`, and the poll tool. [packages/api/src/agents/background.ts:145-159]() |
| Dispatch and result ownership | Background module overview | The detached invoke is process-owned; terminal results may be persisted, but process death does not recreate execution. [packages/api/src/agents/background.ts:12-23]() |
| Subagent integration | `registerBackgroundTaskTool`, `stripBackgroundFromToolRegistry` | `run.ts` imports background registration and registry helpers. [packages/api/src/agents/run.ts:83-88]() |

Sources: [packages/api/src/agents/background.ts:1-31](), [packages/api/src/agents/background.ts:111-131](), [packages/api/src/agents/background.ts:145-159](), [packages/api/src/agents/run.ts:83-88]()

### Subagent threads

`subagentThreads.ts` builds on `InMemorySubagentTaskStore` and defines task-store interfaces for start requests, claims, controls, snapshots, and updates. It also imports message mapping utilities to convert between chat messages and stored messages. [packages/api/src/agents/subagentThreads.ts:9-30]()

The host-side thread implementation defines scope information containing a user ID, parent conversation ID, and optional tenant ID. It also declares lease, drain, routing, and activity-retention limits. These declarations show that thread/task lifecycle and activity handling have bounded and scoped state; the excerpt does not provide the full lifecycle methods. [packages/api/src/agents/subagentThreads.ts:81-108](), [packages/api/src/agents/subagentThreads.ts:110-158]()

The message schema includes server-side subagent fields: a transcript, an activity projection, task status and attempt metadata, a result claim, and control receipts. The transcript and activity projection fields are excluded from default selection, while task status is constrained to `running`, `completed`, `error`, or `cancelled`. [packages/data-schemas/src/schema/message.ts:155-184](), [packages/data-schemas/src/schema/message.ts:199-244]()

`message.ts` contains message-method support for listing subagent tasks and threads, claiming and releasing task results, recording control receipts, and claiming background tool results. The supplied excerpt from that file shows receipt retention and terminal-status handling, but not the full implementations of those methods. [packages/data-schemas/src/methods/message.ts:110-174](), [packages/data-schemas/src/methods/message.spec.ts:35-65]()

### Compaction integration points

The supplied controller excerpt imports `createCompactionSemanticIndexProjection`, `restoreCompactionSemanticIndexSnapshot`, and `markCompactionOutcome`. These names identify compaction-related integration points in the controller, but the excerpt does not show their implementations or the compaction algorithm. [api/server/controllers/agents/client.js:193-210]()

Sources: [api/server/controllers/agents/client.js:193-210]()

### Background and subagent flows: natural-language concepts to code entities

This diagram maps dispatch, polling, detached subagent execution, and stored thread data to the code symbols visible in the supplied files. It distinguishes background-tool registry handling from the separate subagent task store. [packages/api/src/agents/background.ts:1-23](), [packages/api/src/agents/run.ts:83-93](), [packages/api/src/agents/subagentThreads.ts:9-30](), [packages/data-schemas/src/schema/message.ts:155-184]()

**Diagram: Background dispatch and subagent thread entities**

```mermaid
flowchart LR
    ToolCall["Tool call with run_in_background"] --> BackgroundModule["packages/api/src/agents/background.ts"]
    BackgroundModule --> Registry["Background task registry and detached invocation"]
    Registry --> SyntheticHandle["Synthetic handle returned to graph"]
    SyntheticHandle --> PollName["CHECK_BACKGROUND_TASK_NAME"]
    PollName --> Result["Poll and retrieve task result"]
    RunSetup["createRun setup"] --> RegisterTool["registerBackgroundTaskTool"]
    RunSetup --> StripRegistry["stripBackgroundFromToolRegistry"]
    SubagentCall["Subagent task"] --> ThreadStore["SubagentThreadTaskStore"]
    ThreadStore --> InMemoryStore["InMemorySubagentTaskStore"]
    ThreadStore --> MessageFields["IMessage.subagentTranscript / IMessage.subagentActivityProjection"]
    ThreadStore --> TaskFields["IMessage.subagentTask"]
    Compaction["Compaction integration"] --> Projection["createCompactionSemanticIndexProjection"]
    Compaction --> Restore["restoreCompactionSemanticIndexSnapshot"]
    Compaction --> Outcome["markCompactionOutcome"]
```

Sources: [packages/api/src/agents/background.ts:1-23](), [packages/api/src/agents/background.ts:130-159](), [packages/api/src/agents/run.ts:83-93](), [packages/api/src/agents/subagentThreads.ts:9-30](), [packages/data-schemas/src/schema/message.ts:155-184](), [packages/data-schemas/src/schema/message.ts:199-244](), [api/server/controllers/agents/client.js:193-210]()

### Persistence and lifecycle reference

| Data or operation | Code pointer | Notes |
|---|---|---|
| Subagent transcript and activity projection | `IMessage.subagentTranscript`, `IMessage.subagentActivityProjection` | Both are defined as nested schema fields and excluded from default selection. [packages/data-schemas/src/schema/message.ts:165-184]() |
| Task lifecycle status | `IMessage.subagentTask.status` | Allowed values are `running`, `completed`, `error`, and `cancelled`. [packages/data-schemas/src/schema/message.ts:199-209]() |
| Result claim | `IMessage.subagentTask.resultClaim` | Stores claim kind, ID, and time. [packages/data-schemas/src/schema/message.ts:210-218]() |
| Control receipts | `IMessage.subagentTask.controlReceipts` | Stores invocation identity, action, status, and timing fields. [packages/data-schemas/src/schema/message.ts:219-244]() |
| Message-method surface | `createMessageMethods` test setup | Tests bind methods for thread listing, result claims, control receipts, and background-result claims. [packages/data-schemas/src/methods/message.spec.ts:35-65]() |
| Receipt retention behavior | `retainSubagentControlReceipts` | The shown code detects duplicate invocation IDs, conflicting fingerprints, terminal receipts, and capacity limits. [packages/data-schemas/src/methods/message.ts:110-174]() |

Sources: [packages/data-schemas/src/schema/message.ts:155-184](), [packages/data-schemas/src/schema/message.ts:199-244](), [packages/data-schemas/src/methods/message.ts:110-174](), [packages/data-schemas/src/methods/message.spec.ts:35-65]()

---


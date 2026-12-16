<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · extra page Agent Functions, Hooks & Lifecycle · fetched 2026-11-16 -->

# Agent Functions, Hooks & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/guide/mcp.md](apps/docs/src/content/docs/guide/mcp.md)
- [apps/docs/src/content/docs/guide/skills.md](apps/docs/src/content/docs/guide/skills.md)
- [apps/docs/src/content/docs/guide/tools.md](apps/docs/src/content/docs/guide/tools.md)
- [apps/docs/src/content/docs/reference/agent-api.md](apps/docs/src/content/docs/reference/agent-api.md)
- [biome.jsonc](biome.jsonc)
- [packages/runtime/src/abort.ts](packages/runtime/src/abort.ts)
- [packages/runtime/src/agent.ts](packages/runtime/src/agent.ts)
- [packages/runtime/src/cloudflare/cf-sandbox.ts](packages/runtime/src/cloudflare/cf-sandbox.ts)
- [packages/runtime/src/context.ts](packages/runtime/src/context.ts)
- [packages/runtime/src/hooks/use-tool.ts](packages/runtime/src/hooks/use-tool.ts)
- [packages/runtime/src/mcp-types.ts](packages/runtime/src/mcp-types.ts)
- [packages/runtime/src/mcp.ts](packages/runtime/src/mcp.ts)
- [packages/runtime/src/node/local-env.ts](packages/runtime/src/node/local-env.ts)
- [packages/runtime/src/node/local.ts](packages/runtime/src/node/local.ts)
- [packages/runtime/src/result.ts](packages/runtime/src/result.ts)
- [packages/runtime/src/sandbox.ts](packages/runtime/src/sandbox.ts)
- [packages/runtime/src/skill-frontmatter.ts](packages/runtime/src/skill-frontmatter.ts)
- [packages/runtime/src/tool-entrypoint.ts](packages/runtime/src/tool-entrypoint.ts)
- [packages/runtime/src/tool-types.ts](packages/runtime/src/tool-types.ts)
- [packages/runtime/src/tool.ts](packages/runtime/src/tool.ts)
- [turbo.jsonc](turbo.jsonc)

</details>



This page provides full technical reference documentation for the Flue agent function model and lifecycle runtime [apps/docs/src/content/docs/reference/agent-api.md:1-8](). In this architecture, autonomous AI agents are authored as plain TypeScript functions marked with the `'use agent'` directive [packages/runtime/src/index.ts:98-98](). They declare their capabilities, tools, states, and event listeners entirely through synchronous **Hooks**, following a strict **Render Contract** where the function executes on every conversation turn to determine the agent's live configuration state [packages/runtime/src/client.ts:5-10]().

Sources: [packages/runtime/src/index.ts:98-98](), [packages/runtime/src/client.ts:5-10](), [apps/docs/src/content/docs/reference/agent-api.md:1-8]()

---

## Agent Functions & The `'use agent'` Directive

An agent is defined by exporting a capitalized function from a module that starts with the `'use agent'` directive [packages/runtime/src/index.ts:98-98](). The build system scans these modules via `@flue/vite` to register the exported function's durable identity and route bindings [packages/runtime/src/runtime/registration.ts:112-117]().

```ts title="src/agents/support-agent.ts"
'use agent';
import { useModel, useTool } from '@flue/runtime';
import { lookupOrder } from '../tools/lookup-order.ts';

export function SupportAgent() {
  useModel('anthropic/claude-haiku-4-5');
  useTool(lookupOrder);
  return 'Help customers check the status of their orders.';
}
```

- **Identity & Statics**: The PascalCase name of the exported function serves as the durable storage namespace [packages/runtime/src/runtime/registration.ts:112-117](). An optional `agentName` static property can override this default name [packages/runtime/src/types.ts:113-113]().
- **Agent Props**: When invoked by the runtime harness, the root agent function receives an `AgentProps` object containing the instance `id` [packages/runtime/src/types.ts:85-87](), active incarnation unique identifier `uid` [packages/runtime/src/types.ts:108-108](), and initial data payload [packages/runtime/src/types.ts:90-97]().
- **Synchronous Execution**: Agent functions must execute synchronously. Returning a promise throws `[flue] Agent functions must be synchronous.` [apps/docs/src/content/docs/reference/agent-api.md:30-31]()

Sources: [packages/runtime/src/runtime/registration.ts:112-117](), [packages/runtime/src/types.ts:85-113](), [apps/docs/src/content/docs/reference/agent-api.md:30-31]()

---

## Natural Language to Code Entity Mapping: Agent Registration & Routing

This diagram maps natural-language agent configuration concepts to the concrete runtime code entities and build annotations that execute them.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_AGENT["Agent Function Definition"]
        NL_HOOKS["Declarative Capabilities (Hooks)"]
        NL_ROUTE["Route & ID Resolution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DIR["'use agent' directive (index.ts)"]
        REG["__flueBindAgentModule() (registration.ts)"]
        ROUTER["createAgentRouter() (handle-agent.ts)"]
        SESS["Session & Harness (session.ts / harness.ts)"]
    end

    NL_AGENT -->|"stamped at build time"| DIR
    DIR -->|"registers export"| REG
    REG -->|"mounted to"| ROUTER
    NL_HOOKS -->|"evaluated inside"| SESS
    NL_ROUTE -->|"keyed by agentName"| ROUTER
```

Sources: [packages/runtime/src/index.ts:98-98](), [packages/runtime/src/runtime/registration.ts:112-117](), [packages/runtime/src/session.ts:1-30]()

---

## The Render Contract & Execution Loop

Flue executes agents using an iterative **Render → Inference → Execution** loop coordinated by the `Session` and `Harness` classes [packages/runtime/src/session.ts:241-242]().

1. **Render Phase**: The agent function is evaluated synchronously. All hooks execute in a deterministic order to construct the active render frame [packages/runtime/src/client.ts:5-10]().
2. **Inference Phase**: The runtime compiles tools, system prompt modifications, model configurations, and memory parameters returned by hooks, feeding them to the underlying LLM provider [packages/runtime/src/session.ts:79-87]().
3. **Execution Phase**: If the model emits tool calls, the runtime executes them against the sandbox or registered tool handlers, records outputs, and triggers a fresh re-render turn [packages/runtime/src/session.ts:182-184]().
4. **Settlement**: When the model emits text responses or completes execution paths, the turn settles and results are committed to the durable conversation stream [packages/runtime/src/session.ts:153-157]().

### Hook Rules
- **Top-Level Execution**: Hooks must always be invoked at the top level of the agent function block.
- **No Conditional Hooks**: Hooks cannot be wrapped inside conditional statements (`if`), loops (`for`), or nested subroutines.
- **Deterministic Ordering**: The relative invocation order of all hooks must remain constant across every re-render of a single instance [packages/runtime/src/client.ts:5-10]().

Sources: [packages/runtime/src/client.ts:5-10](), [packages/runtime/src/session.ts:79-184]()

---

## Agent Hooks Reference

### Capability Hooks
These hooks declare model behavior, filesystem environments, tools, skills, subagents, and MCP connections.

| Hook | Signature / Arguments | Description |
| :--- | :--- | :--- |
| `useModel` | `(model: string, config?: CompactionConfig, level?: ThinkingLevel)` | Configures the underlying LLM model specifier, compaction thresholds, and reasoning depth [packages/runtime/src/hooks/use-model.ts:63](). |
| `useSandbox` | `(factory: SandboxFactory)` | Attaches a sandboxed filesystem and shell environment provider (e.g., `local()`) [packages/runtime/src/hooks/use-sandbox.ts:72-72](). |
| `useTool` | `(definition: ToolDefinition)` | Registers a custom tool created via `defineTool` [packages/runtime/src/tool.ts:21-42](). |
| `useSkill` | `(definition: SkillDefinition \| SkillReference)` | Injects skill instructions and supporting resources from `SKILL.md` bundles [packages/runtime/src/hooks/use-skill.ts:48](). |
| `useSubagent` | `(definition: GeneralSubagent)` | Registers a delegate agent that can be spawned via the internal `task` tool [packages/runtime/src/hooks/use-subagent.ts:74-74](). |
| `useMcpConnection` | `(definition: McpConnectionDefinition)` | Connects to remote Model Context Protocol servers to expose external tools [packages/runtime/src/mcp.ts:96-98](). |

### Data & State Hooks
These hooks provide access to session memory, input messages, instructions, and initial payloads.

| Hook | Return Type | Description |
| :--- | :--- | :--- |
| `useInstruction` | `void` | Dynamically appends system prompt instructions to the context [packages/runtime/src/hooks/use-instruction.ts:26](). |
| `usePersistentState` | `[T, StateSetter<T>]` | Manages durable JSON state that survives session restarts and turn iterations [packages/runtime/src/hooks/use-persistent-state.ts:69-69](). |
| `useInitialData` | `T` | Retrieves the validated birth data passed when the instance was created [packages/runtime/src/hooks/use-initial-data.ts:49](). |
| `useDelivery` | `DeliveredMessage` | Returns the current user message or system signal triggering the turn [packages/runtime/src/hooks/use-delivery.ts:61](). |

Sources: [packages/runtime/src/tool.ts:21-42](), [packages/runtime/src/mcp.ts:96-98](), [packages/runtime/src/hooks/use-model.ts:63](), [packages/runtime/src/hooks/use-sandbox.ts:72-72](), [packages/runtime/src/hooks/use-skill.ts:48](), [packages/runtime/src/hooks/use-subagent.ts:74-74](), [packages/runtime/src/hooks/use-instruction.ts:26](), [packages/runtime/src/hooks/use-persistent-state.ts:69-69](), [packages/runtime/src/hooks/use-initial-data.ts:49](), [packages/runtime/src/hooks/use-delivery.ts:61]()

---

## Entity Definitions (`defineTool`, `defineSkill`, `defineSubagent`)

### defineTool
`defineTool` creates strongly-typed agent tools backed by Valibot parameter schemas [packages/runtime/src/tool.ts:21-42]().
- **durable: true**: When enabled, tool executions utilize durable steps (`ctx.step` / `step.do()`) to memoize side effects, ensuring external API calls or mutations are not re-run during recovery replays [packages/runtime/src/tool-types.ts:27-32]().
- **harness: true**: Grants the tool direct handle access to the underlying `FlueHarness` environment facilities [packages/runtime/src/tool-types.ts:64-64]().

```ts title="src/tools/lookup-order.ts"
import { defineTool } from '@flue/runtime';
import * as v from 'valibot';

export const lookupOrder = defineTool({
  name: 'lookup_order',
  description: 'Look up one order by id and return its current status.',
  input: v.object({ orderId: v.string() }),
  async run({ data }) {
    return { output: { status: 'shipped', eta: 'tomorrow' } };
  },
});
```

### defineSkill & defineSubagent
`defineSkill` packages markdown instruction files (`SKILL.md`) and resource assets into reusable capability definitions consumed by `useSkill()` [apps/docs/src/content/docs/guide/skills.md:98-112](). `defineSubagent` wraps agent functions or references into subagent definitions invoked via delegation scopes [packages/runtime/src/hooks/use-subagent.ts:74-74]().

Sources: [packages/runtime/src/tool.ts:21-42](), [packages/runtime/src/tool-types.ts:27-64](), [packages/runtime/src/hooks/use-subagent.ts:74-74](), [apps/docs/src/content/docs/guide/skills.md:98-112]()

---

## Natural Language to Code Entity Mapping: Submission & Turn Lifecycle

This diagram maps user interaction states and system flows to concrete runtime modules during a message submission and execution cycle.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        USER_MSG["User Sends Message / Prompt"]
        TURN_EXEC["Model Tool Calling / Generation"]
        TURN_SETTLE["Turn Finalization"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ROUTER["createAgentRouter() (handle-agent.ts)"]
        SESSION["Session.runTurn() (session.ts)"]
        AGENT_FN["AgentFunction Execution (client.ts)"]
        REC_WRITER["ConversationRecordWriter (conversation-writer.ts)"]
    end

    USER_MSG -->|"HTTP POST /:id"| ROUTER
    ROUTER -->|"admits & dispatches"| SESSION
    SESSION -->|"evaluates hooks"| AGENT_FN
    AGENT_FN -->|"returns instructions"| SESSION
    SESSION -->|"commits events"| REC_WRITER
    TURN_SETTLE -->|"settles submission"| ROUTER
```

Sources: [packages/runtime/src/client.ts:1-25](), [packages/runtime/src/session.ts:1-30]()

---

## Submission & Turn Lifecycle

Every message delivered to an agent instance creates a tracked **Submission** object processed through admission, rendering, inference, and settlement stages [packages/runtime/src/runtime/handle-agent.ts:91-133]().

```mermaid
sequenceDiagram
    participant Client
    participant Router as "createAgentRouter (handle-agent.ts)"
    participant Session as "Session (session.ts)"
    participant Agent as "Agent Function (client.ts)"

    Client->>Router: "POST /:id (DeliveredMessage)"
    Router->>Router: "parseDeliveredInput() & Admit"
    Router-->>Client: "202 Accepted (submissionId)"
    
    loop Turn Execution Loop
        Router->>Agent: "Render (Run Hooks)"
        Agent-->>Router: "Configuration (Model, Tools, Sandbox)"
        Router->>Session: "Process Turn"
        Session->>LLM: "Inference Request"
        LLM-->>Session: "Tool Call or Text Output"
        Session->>Router: "Commit Stream Record"
    end
    
    Session->>Router: "Settle Submission Outbox"
```

Sources: [packages/runtime/src/runtime/handle-agent.ts:91-133](), [packages/runtime/src/session.ts:1-30](), [packages/runtime/src/client.ts:1-25]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/app/api/search/route.ts](apps/docs/app/api/search/route.ts)
- [apps/docs/lib/geistdocs/config.tsx](apps/docs/lib/geistdocs/config.tsx)
- [apps/docs/lib/integrations/connection-setup.test.ts](apps/docs/lib/integrations/connection-setup.test.ts)
- [apps/docs/lib/integrations/connection-setup.ts](apps/docs/lib/integrations/connection-setup.ts)
- [apps/docs/lib/integrations/data.ts](apps/docs/lib/integrations/data.ts)
- [apps/docs/lib/integrations/discovery.test.ts](apps/docs/lib/integrations/discovery.test.ts)
- [apps/docs/lib/integrations/discovery.ts](apps/docs/lib/integrations/discovery.ts)
- [apps/docs/lib/integrations/logos.tsx](apps/docs/lib/integrations/logos.tsx)
- [apps/docs/lib/integrations/source.ts](apps/docs/lib/integrations/source.ts)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/registry.json](apps/docs/registry.json)
- [apps/docs/scripts/validate-connection-registry.ts](apps/docs/scripts/validate-connection-registry.ts)
- [docs/agent-config.md](docs/agent-config.md)
- [docs/channels/custom.mdx](docs/channels/custom.mdx)
- [docs/channels/eve.mdx](docs/channels/eve.mdx)
- [docs/concepts/sessions-runs-and-streaming.md](docs/concepts/sessions-runs-and-streaming.md)
- [docs/guides/frontend/overview.mdx](docs/guides/frontend/overview.mdx)
- [packages/eve-catalog/src/index.test.ts](packages/eve-catalog/src/index.test.ts)
- [packages/eve-catalog/src/index.ts](packages/eve-catalog/src/index.ts)
- [packages/eve/src/execution/node-step.test.ts](packages/eve/src/execution/node-step.test.ts)
- [packages/eve/src/execution/node-step.ts](packages/eve/src/execution/node-step.ts)
- [packages/eve/src/harness/emission-state.ts](packages/eve/src/harness/emission-state.ts)
- [packages/eve/src/harness/emission.test.ts](packages/eve/src/harness/emission.test.ts)
- [packages/eve/src/harness/emission.ts](packages/eve/src/harness/emission.ts)
- [packages/eve/src/harness/interruptible-stream.ts](packages/eve/src/harness/interruptible-stream.ts)
- [packages/eve/src/harness/ordered-stream-emitter.test.ts](packages/eve/src/harness/ordered-stream-emitter.test.ts)
- [packages/eve/src/harness/ordered-stream-emitter.ts](packages/eve/src/harness/ordered-stream-emitter.ts)
- [packages/eve/src/harness/step-hooks.test.ts](packages/eve/src/harness/step-hooks.test.ts)
- [packages/eve/src/harness/step-hooks.ts](packages/eve/src/harness/step-hooks.ts)
- [packages/eve/src/harness/stream-actions.ts](packages/eve/src/harness/stream-actions.ts)
- [packages/eve/src/harness/tool-call-input-errors.ts](packages/eve/src/harness/tool-call-input-errors.ts)
- [packages/eve/src/harness/tool-loop-compaction-accounting.test.ts](packages/eve/src/harness/tool-loop-compaction-accounting.test.ts)
- [packages/eve/src/harness/tool-loop.test.ts](packages/eve/src/harness/tool-loop.test.ts)
- [packages/eve/src/harness/tool-loop.ts](packages/eve/src/harness/tool-loop.ts)
- [packages/eve/src/harness/types.ts](packages/eve/src/harness/types.ts)
- [packages/eve/src/instrumentation/lifecycle.ts](packages/eve/src/instrumentation/lifecycle.ts)
- [packages/eve/src/instrumentation/native-events.ts](packages/eve/src/instrumentation/native-events.ts)
- [packages/eve/src/instrumentation/runtime.test.ts](packages/eve/src/instrumentation/runtime.test.ts)
- [packages/eve/src/instrumentation/runtime.ts](packages/eve/src/instrumentation/runtime.ts)
- [packages/eve/src/instrumentation/session-context.ts](packages/eve/src/instrumentation/session-context.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.ts)
- [packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts](packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts)
- [packages/eve/src/public/channels/eve.test.ts](packages/eve/src/public/channels/eve.test.ts)
- [packages/eve/src/public/channels/eve.ts](packages/eve/src/public/channels/eve.ts)
- [packages/eve/src/tracing/agent-action-instrumentation.ts](packages/eve/src/tracing/agent-action-instrumentation.ts)
- [packages/eve/src/tracing/agent-approval-instrumentation.ts](packages/eve/src/tracing/agent-approval-instrumentation.ts)
- [packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts](packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts)
- [packages/eve/src/tracing/agent-otel-provider.test.ts](packages/eve/src/tracing/agent-otel-provider.test.ts)
- [packages/eve/src/tracing/agent-otel-provider.ts](packages/eve/src/tracing/agent-otel-provider.ts)
- [packages/eve/src/tracing/agent-otel-runtime-context.ts](packages/eve/src/tracing/agent-otel-runtime-context.ts)
- [packages/eve/src/tracing/agent-otel-session-context.ts](packages/eve/src/tracing/agent-otel-session-context.ts)
- [packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts](packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts)
- [packages/eve/src/tracing/agent-trace-context-codec.ts](packages/eve/src/tracing/agent-trace-context-codec.ts)
- [packages/eve/src/tracing/agent-trace-context-store.test.ts](packages/eve/src/tracing/agent-trace-context-store.test.ts)
- [packages/eve/src/tracing/agent-trace-context-store.ts](packages/eve/src/tracing/agent-trace-context-store.ts)
- [packages/eve/src/tracing/agent-trace-state.ts](packages/eve/src/tracing/agent-trace-state.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.ts](packages/eve/src/tracing/install-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts](packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This glossary defines Eve-specific terms, abbreviations, and domain concepts essential for understanding the framework's architecture, runtime behavior, authoring model, and integrations.

---

## Core Concepts

### Filesystem-First
Eve organizes agent capabilities using a filesystem-first approach. The directory structure under `agent/` is scanned recursively during compilation and discovery. Each file or folder defines a capability—tools, skills, channels, hooks, extensions, subagents, etc.—with their identifiers derived deterministically from the relative path.

For example, a tool implemented at `agent/tools/get_weather.ts` is referenced as `get_weather`. This convention drives manifest compilation, runtime routing, and telemetry correlation.

**Sources:** [packages/eve/src/compiler/discovery.ts:30-70](), [docs/concepts/sessions-runs-and-streaming.md:10-22]()

---

### Durable Sessions, Turns, and Steps
Eve models conversational interactions as a hierarchy of durable units tracked by unique IDs:

- **Session:** A long-lived conversation context. Durable for up to 30 days by default, maintaining state, history, and context.
- **Turn:** A session's atomic interaction, representing a single user input and its corresponding agent reaction. Turns have sequential IDs.
- **Step:** The smallest durable unit inside a turn, typically representing a single language model call or tool invocation.

These units collectively form the durable **workflow execution** model. The runtime persists the durable session state and can resume from interruptions or process restarts. 

The `turnStep` function marks the durable execution boundary: it wraps one turn's lifecycle, managing language model calls, tool execution, input requests, and state compaction.

**Sources:** [packages/eve/src/execution/workflow-steps.ts:63-127](), [docs/concepts/sessions-runs-and-streaming.md:34-87](), [packages/eve/src/harness/tool-loop.ts:1-185]()

---

### Harness
The **harness** is Eve’s core tool-execution loop driving model interactions and orchestrating tool calls, input resolutions, authorization decisions, and compaction. It manages:

- Language Model (LM) streaming and intermediate events.
- Tool call scheduling and execution.
- Human-in-the-Loop (HITL) blocking and queuing pending approvals.
- Emission of structured trace and lifecycle events.
- Token tracking and context window compaction.

Implemented in `createToolLoopHarness`, the harness consumes model messages, invokes tools with typed inputs/outputs, and emits normalized message events for the runtime protocol.

**Sources:** [packages/eve/src/harness/tool-loop.ts:50-185](), [packages/eve/src/harness/emission.ts:90-130]()

---

### Compaction
Compaction reduces historic message volume to fit into model context window limits by summarizing or pruning prior turns/messages. It is triggered when usage thresholds are crossed and is driven by:

- The `shouldCompact` heuristic checks token counts against limits.
- `compactMessages` creates a checkpoints state for the session history.
- Compaction emits `compaction.requested` and `compaction.completed` events in the stream.

The compaction strategy ensures continuous context without exceeding provider limits.

**Sources:** [packages/eve/src/harness/compaction.ts:70-110](), [docs/concepts/sessions-runs-and-streaming.md:74-75]()

---

### HITL (Human-in-the-Loop)
**HITL** refers to execution pauses requiring human approval, input, or authorization before proceeding. This includes tool call approvals, `ask_question` prompt inputs, and authorization challenges like OAuth flows.

During HITL:

- The harness emits `input.requested` events with pending input batches.
- The session is *parked* awaiting user response (see "Parked Work").
- On receiving input, the session resume is triggered to continue processing.

Eve tracks HITL states with input batches and authorization challenges in the harness state.

**Sources:** [packages/eve/src/harness/input-requests.ts:70-90](), [packages/eve/src/protocol/message.ts:213-220](), [packages/eve/src/harness/tool-loop.ts:113-118]()

---

### Parked Work
Parked work represents any execution suspended while waiting for external input — either human actions (HITL) or asynchronous subagent tasks. While parked:

- The durable session emits a `session.waiting` event.
- Incoming continuation tokens are held.
- No further turns proceed until the park condition is resolved.

Parking is represented as an `action: 'park'` in the durable step result, indicating the session must wait.

**Sources:** [packages/eve/src/execution/workflow-steps.ts:112-122](), [packages/eve/src/harness/tool-loop.ts:115-120]()

---

### Continuation Token
A **continuation token** is a channel-local opaque handle representing the current state or cursor in a conversation (e.g., a Slack thread context). It's distinct from the durable session ID and allows the channel to map incoming events to the correct session backend.

Channels emit and accept continuation tokens to support reconnects, resumptions, and parallel interactions.

**Sources:** [packages/eve/src/harness/types.ts:120-130](), [docs/concepts/sessions-runs-and-streaming.md:18-22]()

---

### Audience
The **audience** designates who can interact with an Eve agent via a channel, defining content policies, observability scopes, and authorization boundaries. Audiences include `public`, `internal`, and `private`.

The concept integrates in context keys and tracing instrumentation to segregate traffic and data visibility.

**Sources:** [packages/eve/src/shared/channel-audience.ts:10](), [packages/eve/src/harness/tool-loop.ts:153-160]()

---

### Manifest
The agent **manifest** is the compiled configuration object derived from the filesystem and authored code. It includes definitions for tools, instructions, channels, schedules, extensions, and more, mapping file paths to runtime entities.

The manifest drives runtime loading, route generation, and workflow execution.

**Sources:** [packages/eve/src/compiler/discovery.ts:20-60](), [packages/eve/src/compiler/compile.ts:30-90]()

---

### Extension
An **extension** is a locally or externally authored package of tools, skills, and integrations that augment an Eve agent's capabilities. Extensions can be installed via the registry and mounted under the `agent/extensions/` directory.

The self-modification system itself is implemented as a special extension mounted as a subagent.

**Sources:** [apps/docs/registry.json:4-192](), [packages/eve-catalog/src/index.ts:60-72]()

---

### Registry Item
A **registry item** is a package or integration published in the Eve registry. It contains metadata, dependencies, and file target mappings for installation via the `eve add` CLI.

Items include channels (e.g., Slack), extensions (e.g., browser automation), memory providers, and more.

**Sources:** [apps/docs/registry.json:5-200](), [apps/docs/lib/integrations/data.ts:10-50]()

---

### ACP (Agent Control Panel)
ACP is Eve's desktop Harness environment implemented as a channel with extended capabilities like steering and background task management. ACP provides authors and users visual feedback, input interfaces, and workflow steering controls.

Buzz is an example ACP adapter channel.

**Sources:** [apps/docs/lib/integrations/data.ts:150-160]()

---

### BYOK (Bring Your Own Key)
A cryptographic configuration mode allowing users to supply their own encryption keys for private data at rest within an agent. BYOK ensures data isolation and compliance with security policies.

**Sources:** Not explicitly defined in code snippets; noted in documentation context for encryption and security.

---

### Steering
**Steering** is the external influence on model generations, such as vetoing, replacement, or amendments to model outputs before they are accepted by the runtime. Used primarily in the harness for interactive session control or HITL approval flows.

The `GenerationSteering` class orchestrates steering decisions.

**Sources:** [packages/eve/src/harness/generation-steering.ts:5-40](), [packages/eve/src/harness/tool-loop.ts:2-20]()

---

### Subagent Pump
The **subagent pump** is the mechanism that manages and tracks background or delegated subagent executions. Subagents run as nested agents each with a scoped session ID; the pump polls or replays subagent task completions and manages their lifecycle.

Subagents are invoked via special tools and managed by the harness and durable workflow engine.

**Sources:** [packages/eve/src/harness/tool-loop.ts:50-180](), [packages/eve/src/subagents/handles/prompt.ts:10-50]()

---

## Technical Terms and Code Pointers

| Term                   | Definition                                                                                  | Code / Files                                                                                  |
|------------------------|---------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| **Action**             | A request that the model emits to perform a task like calling a tool or subagent invocation.| `ActionsRequestedStreamEvent` in [src/protocol/message.ts:204-212]()                          |
| **Channel**            | Message delivery interface (Slack, Web, Discord, etc.)                                     | `defineChannel` API in [src/public/definitions/channel.ts:60-67]()                           |
| **Compaction**         | Summarizing or pruning historic message history to maintain token limits                   | `compactMessages` function in [src/harness/compaction.ts:70-110]()                           |
| **Connection**         | Remote integration via MCP or OpenAPI with auth and provisioning                            | Registry/connection definitions in [eve-catalog/src/index.ts:40-75]() and [apps/docs/registry.json]() |
| **Continuation Token** | Channel-scoped opaque token for continuation/reconnection                                | Context key and protocol in [src/harness/types.ts:120-130]()                                |
| **Durable Session**    | Persisted conversation execution state across restarts                                    | Managed in [src/execution/workflow-steps.ts:50-128]()                                       |
| **Harness**            | Core runtime orchestrator of LM calls, tools, HITL, and emission                          | `createToolLoopHarness` [src/harness/tool-loop.ts:50-185]()                                 |
| **HITL**               | Human in the Loop—manual approvals/input pauses to execution                            | Input requests in [src/harness/input-requests.ts:60-90](), Events [src/protocol/message.ts:215-219]() |
| **Instruction**        | System prompt instructions guiding the agent behavior                                  | `defineInstructions` [packages/eve/package.json:189-193]()                                  |
| **Sandbox**            | Isolated environment for running tools safely                                         | `defineSandbox` [packages/eve/package.json:139-143]()                                       |
| **Skill**              | Reusable logical units comprised of instructions or code                            | `defineSkill` [packages/eve/package.json:184-188]()                                         |
| **Subagent**           | Nested agent invoked for sub-tasks, managed with a subagent pump                      | Subagent tooling in [src/harness/tool-loop.ts:50-185](), prompt management in [src/subagents/handles/prompt.ts]() |
| **Tool**               | Typed action callable by the model, with input/output validation and authorization    | `defineTool` API [packages/eve/package.json:109-113]()                                     |
| **Turn**               | Single user input/agent output interaction covering one conversation step             | Events and durable execution in [src/protocol/message.ts:156-162]()                         |

---

## Diagrams

### Mapping: Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        NL_Slack["'The agent should talk on Slack'"]
        NL_Weather["'The agent needs to check weather'"]
        NL_Instructions["'The agent must follow these rules'"]
        NL_HITL["'Wait for me to approve this'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        CE_SlackChannel["slackChannel()"]
        CE_DefineTool["defineTool()"]
        CE_DefineInstructions["defineInstructions()"]
        CE_NeedsApproval["needsApproval: true"]
    end

    subgraph "FilesystemSpace" ["Filesystem Space"]
        FS_SlackPath["agent/channels/slack.ts"]
        FS_WeatherTool["agent/tools/get_weather.ts"]
        FS_InstructionsMd["agent/instructions.md"]
    end

    NL_Slack --> CE_SlackChannel
    NL_Weather --> CE_DefineTool
    NL_Instructions --> CE_DefineInstructions
    NL_HITL --> CE_NeedsApproval

    CE_SlackChannel -.-> FS_SlackPath
    CE_DefineTool -.-> FS_WeatherTool
    CE_DefineInstructions -.-> FS_InstructionsMd
```

**Sources:** [packages/eve/src/public/channels/slack/slackChannel.ts:34-36](), [packages/eve/package.json:109-113](), [packages/eve/package.json:189-193](), [apps/docs/lib/integrations/data.ts:170-175]()

---

### Durable Runtime Execution Flow

```mermaid
sequenceDiagram
    participant User as "User / Channel"
    participant Workflow as "Workflow Runtime"
    participant Step as "turnStep (Durable)"
    participant Harness as "ToolLoopHarness"
    participant LM as "LanguageModel (AI SDK)"
    participant Tool as "Tool.execute()"

    User->>Workflow: POST /eve/v1/session (new message)
    Workflow->>Step: turnStep(TurnStepInput)
    Step->>Harness: createToolLoopHarness()
    Harness->>LM: streamText() request to LM
    LM-->>Harness: returns Tool Call requesting approval
    
    alt Human-in-the-Loop (HITL)
        Harness-->>Step: throws ToolInterrupt (pending approval)
        Step-->>Workflow: DurableStepResult action='park' (waiting input)
        Workflow-->>User: HTTP 200 with input.requested event
        User->>Workflow: POST /eve/v1/session (input approved)
        Workflow->>Step: Resumes turnStep with input
    end

    Step->>Harness: Resume tool execution
    Harness->>Tool: execute() tool call
    Tool-->>Harness: returns result
    Harness->>LM: Continue with assistant response
    LM-->>Harness: final assistant message
    Harness-->>Step: StepResult with output
    Step-->>Workflow: DurableStepResult action='done'
    Workflow-->>User: message.completed event
```

**Sources:** [packages/eve/src/execution/workflow-steps.ts:98-127](), [packages/eve/src/harness/tool-loop.ts:50-180](), [docs/concepts/sessions-runs-and-streaming.md:34-87]()

---

## Abbreviations

| Abbreviation | Meaning                                  | Description / Context                                                             | Source Locations                                      |
|--------------|------------------------------------------|----------------------------------------------------------------------------------|-------------------------------------------------------|
| ALS          | AsyncLocalStorage                        | Internal context system for durable state and runtime context storage.           | [packages/eve/src/harness/tool-loop.ts:25-33]()      |
| ACP          | Agent Control Panel                      | Specialized Harness environment, e.g., Buzz ACP channel adapter.                  | [apps/docs/lib/integrations/data.ts:154-159]()       |
| BYOK         | Bring Your Own Key                      | User-supplied encryption keys for secure data handling (not explicit in code).   | Security / documentation context                       |
| CLI          | Command Line Interface                   | The `eve` CLI binary and tooling entrypoint.                                    | [packages/eve/package.json:33-35]()                    |
| HITL         | Human-in-the-Loop                        | Interaction points requiring human approvals or inputs during agent execution.   | [packages/eve/CHANGELOG.md:13-15](), [packages/eve/src/harness/input-requests.ts:70-90]() |
| MCP          | Model Context Protocol                   | Wire protocol used by connections to communicate.                               | [packages/eve-catalog/src/index.ts:25-35]()           |
| NDJSON       | Newline Delimited JSON                   | Streaming format of turn/session events over HTTP.                              | [packages/eve/src/protocol/message.ts:17-19]()        |
| OIDC         | OpenID Connect                          | Authentication protocol used in Vercel Connect for OAuth and identity tokens.    | [apps/docs/lib/integrations/data.ts:32-40]()          |
| TUI          | Terminal User Interface                  | Interactive console interface exposed by `eve dev`.                            | [packages/eve/CHANGELOG.md:57-60](), [docs/reference/cli.md:16-16]() |

---

# Summary

This glossary provides essential definitions and mappings linking Eve’s conceptual model, authoring surface, and runtime implementation. Core concepts like durability, harness, compaction, and HITL illustrate how the system maintains robust conversational state and controlled execution of AI-powered agents.

The diagrams bridge the natural language intent to concrete code entities and runtime operation flow, aiding authors and developers navigating Eve’s complex architecture.

---

**Overall Sources:**  
- [packages/eve/src/harness/tool-loop.ts:1-185]()  
- [packages/eve/src/execution/workflow-steps.ts:20-130]()  
- [packages/eve/src/protocol/message.ts:150-211]()  
- [packages/eve/src/public/definitions/channel.ts:50-70]()  
- [apps/docs/lib/integrations/data.ts:10-60]()  
- [packages/eve-catalog/src/index.ts:40-80]()  
- [apps/docs/registry.json:1-200]()  
- [docs/concepts/sessions-runs-and-streaming.md:1-87]()
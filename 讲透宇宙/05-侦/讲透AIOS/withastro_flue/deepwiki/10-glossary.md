<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/runtime/README.md](packages/runtime/README.md)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/ids.ts](packages/runtime/src/runtime/ids.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This glossary defines the core technical terms, domain concepts, and jargon specific to the Flue v2.0 codebase. It is intended to help onboarding engineers navigate the abstractions that bridge AI models with secure execution environments and durable storage.

## Core Concepts

### Agent Function
In Flue v2.0, an **Agent** is a plain TypeScript function marked with the `'use agent'` directive. The framework derives the agent's durable identity from the function's name or a static `agentName` property [packages/runtime/src/types.ts:110-113]().
*   **Implementation:** An exported capitalized function [packages/runtime/src/types.ts:110-110]().
*   **Directive:** Must be the first statement in the module: `'use agent'` [packages/vite/src/agent-scan.ts:10-10](). This directive is scanned by the `@flue/vite` plugin [packages/vite/src/agent-scan.ts:10-10]() to identify agent modules.

Sources: [packages/runtime/src/types.ts:110-113](), [packages/runtime/src/runtime/flue-app.ts:82-88](), [packages/vite/src/agent-scan.ts:10-10]()

### Agent Hooks
Functions prefixed with `use*` that provide access to the Flue runtime within an Agent Function. They must be called synchronously and in the same order every render [packages/runtime/src/index.ts:60-75]().
*   **Examples:** `useModel` [packages/runtime/src/hooks/use-model.ts](), `useSandbox` [packages/runtime/src/hooks/use-sandbox.ts](), `useTool` [packages/runtime/src/hooks/use-tool.ts](), `useSkill` [packages/runtime/src/hooks/use-skill.ts](), `useSubagent` [packages/runtime/src/hooks/use-subagent.ts](), `usePersistentState` [packages/runtime/src/hooks/use-persistent-state.ts]().

Sources: [packages/runtime/src/index.ts:60-75](), [packages/runtime/src/session.ts:109-110]()

### app.ts
The required route map for a Flue application. It explicitly defines how agents and channels are mounted to HTTP paths using `createAgentRouter` and `createChannelRouter` [CHANGELOG.md:17-17]().
*   **`createAgentRouter`**: A function from `@flue/runtime/routing` that creates a Hono router for agent endpoints [packages/runtime/src/runtime/routing.ts:10-10]().
*   **`createChannelRouter`**: A function from `@flue/runtime/routing` that creates a Hono router for channel webhooks [packages/runtime/src/runtime/channel-routes.ts:99-99]().
*   **`Fetchable`**: An interface implemented by the return value of `createAgentRouter` and `createChannelRouter`, making them compatible with standard `fetch` APIs [packages/runtime/src/runtime/routing.ts:10-10]().

Sources: [CHANGELOG.md:17-17](), [packages/runtime/src/index.ts:93-95](), [packages/runtime/src/runtime/routing.ts:10-10](), [packages/runtime/src/runtime/channel-routes.ts:99-99]()

### Durable Streams (DS)
The protocol for conversation event consumption. Conversations are URL-addressable durable event streams where updates are fetched via an offset-based protocol [packages/sdk/package.json:30-30]().
*   **Offset Format:** Two 16-digit zero-padded integers joined by an underscore (e.g., `0000000000000001_0000000000000000`) [packages/runtime/src/runtime/handle-agent.ts:122-128]().

Sources: [packages/sdk/package.json:30-30](), [packages/runtime/src/runtime/handle-agent.ts:122-128]()

### flue() plugin
The main Vite plugin for Flue applications, defined in `@flue/vite`. It orchestrates agent discovery, virtual module generation, and target-specific build configurations [packages/vite/src/index.ts:10-10]().
*   **`flueWorkerConfig()`**: A helper function within `@flue/vite` that merges Flue's Cloudflare Worker configuration with user-provided `wrangler.jsonc` settings [packages/vite/src/cloudflare.ts:10-10]().
*   **`virtual:flue/* modules`**: Virtual modules generated by the `flue()` plugin, providing runtime access to discovered agents, database configurations, and server entry points (e.g., `virtual:flue/agents`, `virtual:flue/db`, `virtual:flue/server`) [packages/vite/src/index.ts:10-10]().

Sources: [packages/vite/src/index.ts:10-10](), [packages/vite/src/cloudflare.ts:10-10]()

---

## Technical Terms & Jargon

### Admission
The process of validating and durably recording an incoming message before it is processed by the execution engine [packages/runtime/src/runtime/handle-agent.ts:91-118]().
*   **`submissionId`**: A unique identifier (ULID) assigned during admission that identifies the work unit [packages/runtime/src/types.ts:141-141](). Replaces the v1 `dispatchId`.
    *   **`sub_` prefix**: Standard submission ID.
    *   **`sub_ik_` prefix**: Indicates the submission ID was derived from an `idempotencyKey` [packages/runtime/src/runtime/ids.ts:35-35]().
*   **`idempotencyKey`**: An optional caller-provided string that ensures a retried dispatch converges on the original submission, preventing duplicate turns [packages/runtime/src/types.ts:119-120]().

Sources: [packages/runtime/src/runtime/handle-agent.ts:91-118](), [packages/runtime/src/types.ts:141-141](), [packages/runtime/src/runtime/ids.ts:35-35](), [packages/runtime/src/types.ts:119-120]()

### AgentReply
The response object returned by `init().read()` or `FlueClient.wait()`, containing the agent's messages, tool calls, and other metadata [packages/runtime/src/agent-client.ts:19-19]().

Sources: [packages/runtime/src/agent-client.ts:19-19]()

### AttachmentStore
An interface for persisting and retrieving attachments (e.g., images) associated with messages [packages/runtime/src/runtime/attachment-store.ts:10-10]().

Sources: [packages/runtime/src/runtime/attachment-store.ts:10-10]()

### Blueprint
Markdown files with JSON frontmatter that define how to integrate external services (sandboxes, channels, databases, tooling) into a Flue project. Used by `flue add` and `flue update` [blueprints/README.md]().
*   **`flue add`**: CLI command to fetch and apply a blueprint, scaffolding integration code [packages/cli/src/commands/add.ts]().
*   **`flue update`**: CLI command to update existing blueprint-managed integrations [packages/cli/src/commands/update.ts]().
*   **`FLUE_REGISTRY_URL`**: Environment variable to specify an alternative blueprint registry URL [packages/cli/src/commands/add.ts:10-10]().

Sources: [blueprints/README.md](), [packages/cli/src/commands/add.ts](), [packages/cli/src/commands/update.ts:10-10]()

### Channel
A verified provider ingress system for integrating Flue agents with external platforms (e.g., Slack, GitHub). Channels handle signature verification, protocol handshakes, and typed payloads, converting them into `signal`-kind `DeliveredMessage`s [packages/runtime/src/runtime/channel-routes.ts:10-10]().
*   **`conversationKey()`**: A function that derives a unique key for a conversation within a channel, binding provider threads to agent instances [packages/runtime/src/runtime/channel-routes.ts:10-10]().
*   **`signal`**: A `DeliveredMessage` of `kind: 'signal'`, used for machine-initiated turns or structured events from channels [packages/runtime/src/types.ts:69-75]().

Sources: [packages/runtime/src/runtime/channel-routes.ts:10-10](), [packages/runtime/src/types.ts:69-75]()

### Compaction
The mechanism that summarizes or truncates conversation history when the context window limit is approached [packages/runtime/src/session.ts:50-60]().
*   **`CompactionConfig`**: Configuration options for how and when compaction occurs, including thresholds and summarization strategies [packages/runtime/src/types.ts:130-130]().
*   **`ReducedConversationState`**: The state of the conversation after history has been processed through the reducer, representing a compact view of the conversation [packages/runtime/src/conversation-reducer.ts:84-84]().

Sources: [packages/runtime/src/session.ts:50-60](), [packages/runtime/src/conversation-reducer.ts:84-84](), [packages/runtime/src/types.ts:130-130]()

### ConversationRecordWriter
An interface for writing canonical conversation records to the persistence layer [packages/runtime/src/conversation-writer.ts:10-10]().

Sources: [packages/runtime/src/conversation-writer.ts:10-10]()

### ConversationStreamStore
An interface for storing and retrieving conversation event streams, forming the basis of durable streams [packages/runtime/src/runtime/conversation-stream-store.ts:10-10]().

Sources: [packages/runtime/src/runtime/conversation-stream-store.ts:10-10]()

### DeliveredMessage
The unified input shape for both `dispatch()` and direct HTTP prompts [packages/runtime/src/types.ts:66-75]().
*   **`kind: 'user'`**: A direct chat turn with `body` and optional `attachments` [packages/runtime/src/types.ts:67-67]().
*   **`kind: 'signal'`**: Structured events (e.g., webhooks) with a `type` and metadata `attributes` [packages/runtime/src/types.ts:69-75]().
*   **`DeliveredAttachment`**: An attachment included in a `kind: 'user'` message, mirroring `pi-ai`'s content structures [packages/runtime/src/types.ts:42-42]().

Sources: [packages/runtime/src/types.ts:66-75](), [CHANGELOG.md:17-17](), [packages/runtime/src/types.ts:42-42]()

### `dispatch()`
The primary function for asynchronously delivering messages or signals to an agent instance. It returns a `DispatchReceipt` immediately after admission, without waiting for agent processing [packages/runtime/src/runtime/flue-app.ts:71-74]().
*   **`DispatchReceipt`**: The receipt returned by `dispatch()`, containing the `submissionId`, `acceptedAt` timestamp, and the instance `uid` [packages/runtime/src/types.ts:136-157]().

Sources: [packages/runtime/src/runtime/flue-app.ts:71-74](), [packages/runtime/src/types.ts:136-157]()

### `DurabilityConfig`
Configuration options that control the durability behavior of agent submissions, such as retry budgets and timeouts [packages/runtime/src/types.ts:131-131]().

Sources: [packages/runtime/src/types.ts:131-131]()

### `DurableStreamError`
An error class from `@flue/sdk` indicating issues with durable stream consumption, such as stream not found or invalid offset [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `enforce_deadline`
A `FlueEvent` operation marking the signaling of a grace window and subsequent force-settlement of a submission if it exceeds its deadline [CHANGELOG.md:41-41]().

Sources: [CHANGELOG.md:41-41]()

### `extend()`
A Cloudflare-specific helper function that allows wrapping generated Durable Object classes (e.g., `Flue<PascalName>Agent`) with custom logic, such as Sentry instrumentation [packages/runtime/src/cloudflare/index.ts:10-10]().

Sources: [packages/runtime/src/cloudflare/index.ts:10-10]()

### Fiber
In the Cloudflare Workers context, a "fiber" refers to an asynchronous execution path within a Durable Object that processes a submission [CHANGELOG.md:41-41]().

Sources: [CHANGELOG.md:41-41]()

### `FlueApiError`
An error class from `@flue/sdk` representing API-level errors returned by the Flue server [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `FlueClient`
The conversation-scoped client from `@flue/sdk`, created via `createFlueClient()`, used to interact with a Flue agent instance [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `FlueEvent`
A structured event emitted by the Flue runtime, capturing various operations like model turns, tool calls, and internal state changes [packages/runtime/src/types.ts:136-136]().

Sources: [packages/runtime/src/types.ts:136-136]()

### `FlueExecutionError`
An error class from `@flue/sdk` indicating an error occurred during the agent's execution [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `Flue<PascalName>Agent`
The naming convention for Durable Object classes generated by `@flue/vite` for each agent in a Cloudflare Workers target [packages/vite/src/cloudflare.ts:10-10]().

Sources: [packages/vite/src/cloudflare.ts:10-10]()

### Hono
A lightweight, fast, and edge-optimized web framework used by Flue for routing HTTP requests to agents and channels [packages/runtime/package.json:92-92]().

Sources: [packages/runtime/package.json:92-92]()

### `init()`
A function from `@flue/runtime` that returns an `AgentInstanceHandle` for a specific agent instance [packages/runtime/src/agent-client.ts:22-22]().

Sources: [packages/runtime/src/agent-client.ts:22-22]()

### Join Protocol
A mechanism (dispatch-while-busy) that allows new messages arriving while an agent is busy to be joined into the active execution turn [packages/runtime/src/session.ts:157-157]().

Sources: [packages/runtime/src/session.ts:157-157]()

### `just-bash`
A lightweight, pure JavaScript implementation of a Bash-like shell environment [packages/runtime/package.json:101-101]().

Sources: [packages/runtime/package.json:101-101]()

### Lease
In Node.js deployments, a lease represents a claim by a coordinator process on an agent submission, ensuring exclusive execution [packages/runtime/src/node/agent-coordinator.ts:10-10]().

Sources: [packages/runtime/src/node/agent-coordinator.ts:10-10]()

### `local()`
A `SandboxFactory` from `@flue/runtime/node` that creates a sandbox executing commands directly on the host filesystem and shell [packages/runtime/src/node/local.ts:10-10]().

Sources: [packages/runtime/src/node/local.ts:10-10]()

### `mcp__<server>__<tool>`
The naming convention for tools exposed via the Model Context Protocol (MCP) [packages/runtime/src/mcp-types.ts:10-10]().

Sources: [packages/runtime/src/mcp-types.ts:10-10]()

### `observe()`
A function from `@flue/runtime` that allows subscribing to `FlueEvent`s emitted by the runtime [packages/runtime/src/runtime/events.ts:100-100]().

Sources: [packages/runtime/src/runtime/events.ts:100-100]()

### PersistenceAdapter
An interface that defines the contract for Flue's persistence layer, abstracting away the underlying database [packages/runtime/src/adapter.ts:10-10]().
*   **`db.ts`**: Conventional file where the adapter is configured [packages/runtime/src/config.ts:10-10]().

Sources: [packages/runtime/src/adapter.ts:10-10](), [packages/runtime/src/config.ts:10-10]()

### Pi (`@earendil-works/pi-ai`)
The underlying AI model abstraction layer used by Flue [packages/runtime/package.json:88-88]().

Sources: [packages/runtime/package.json:88-88]()

### `providers config`
A configuration option within the `flue()` Vite plugin that specifies which LLM providers to bundle [packages/vite/src/index.ts:10-10]().

Sources: [packages/vite/src/index.ts:10-10]()

### SandboxFactory
An interface for creating `Sandbox` instances [packages/runtime/src/types.ts:165-165]().
*   **`SessionEnv`**: Deprecated alias for `Sandbox` [CHANGELOG.md:34-34]().
*   **`cloudflareSandbox()`**: Cloudflare-specific sandbox factory [CHANGELOG.md:32-32]().
*   **`cloudflareBindingProvider()`**: Provides access to Cloudflare Workers AI bindings [packages/runtime/src/cloudflare/workers-ai-provider.ts:10-10]().

Sources: [packages/runtime/src/types.ts:165-165](), [CHANGELOG.md:34-34](), [CHANGELOG.md:32-32](), [packages/runtime/src/cloudflare/workers-ai-provider.ts:10-10]()

### Settlement Outbox
A persistence pattern where terminal outcomes are recorded durably before being finalized [packages/runtime/src/session.ts:157-157]().

Sources: [packages/runtime/src/session.ts:157-157]()

### `setProvider()`
A function from `@flue/runtime` used to register LLM provider implementations [packages/runtime/src/runtime/providers.ts:102-102]().

Sources: [packages/runtime/src/runtime/providers.ts:102-102]()

### Skill
A reusable, self-contained piece of agent logic defined in Markdown or TypeScript [packages/runtime/src/types.ts:159-159]().

Sources: [packages/runtime/src/types.ts:159-159]()

### `start()`
A function from `@flue/runtime` used to run an agent as a standalone script or entry point [packages/runtime/src/agent-client.ts:22-22]().

Sources: [packages/runtime/src/agent-client.ts:22-22]()

### Submission
The durable record of an incoming message and its associated execution attempt [packages/runtime/src/runtime/agent-submissions.ts:49-50]().

Sources: [packages/runtime/src/runtime/agent-submissions.ts:49-50]()

### Subagent
An agent that is delegated a task by another agent [packages/runtime/src/hooks/use-subagent.ts:10-10]().

Sources: [packages/runtime/src/hooks/use-subagent.ts:10-10]()

### `ThinkingLevel`
An enum from `pi-agent-core` representing reasoning effort [packages/runtime/src/types.ts:1-1]().

Sources: [packages/runtime/src/types.ts:1-1]()

### Tool
An external function or capability invoked by an agent [packages/runtime/src/tool.ts:10-10]().

Sources: [packages/runtime/src/tool.ts:10-10]()

### `tsdown`
A TypeScript build tool used in the Flue monorepo [packages/cli/package.json:43-43]().

Sources: [packages/cli/package.json:43-43]()

### ULID
Universally Unique Lexicographically Sortable Identifier [packages/cli/package.json:37-37]().

Sources: [packages/cli/package.json:37-37]()

### `useFlueAgent`
A React hook from `@flue/react` for integrating Flue agents into React UIs [packages/react/src/index.ts:9]().

Sources: [packages/react/src/index.ts:9]()

### Valibot
A lightweight schema validation library [packages/runtime/package.json:95-95]().

Sources: [packages/runtime/package.json:95-95]()

---

## System Architecture Diagrams

### Natural Language to Code Entities
This diagram maps developer concepts to specific code symbols and files in Flue v2.0.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["SendAMessage"]
    B["DefineATool"]
    C["RunASubagent"]
    D["ObserveActivity"]
    E["ConfigureLLMProvider"]
  end

  subgraph "CodeEntitySpace"
    A --> A_CODE["dispatch()"]
    A_CODE --> A_FILE["packages/runtime/src/runtime/flue-app.ts"]
    
    B --> B_CODE["defineTool()"]
    B_CODE --> B_FILE["packages/runtime/src/tool.ts"]
    
    C --> C_CODE["useSubagent()"]
    C_CODE --> C_FILE["packages/runtime/src/hooks/use-subagent.ts"]

    D --> D_CODE["observe()"]
    D_CODE --> D_FILE["packages/runtime/src/runtime/events.ts"]

    E --> E_CODE["setProvider()"]
    E_CODE --> E_FILE["packages/runtime/src/runtime/providers.ts"]
  end
```
Sources: [packages/runtime/src/runtime/flue-app.ts:71-74](), [packages/runtime/src/tool.ts:10-10](), [packages/runtime/src/hooks/use-subagent.ts:10-10](), [packages/runtime/src/runtime/events.ts:100-100](), [packages/runtime/src/runtime/providers.ts:102-102]()

### Build & Execution Pipeline
Maps how the Vite plugin processes source code into deployable execution units.

```mermaid
graph LR
  subgraph "BuildTime"
    SRC["AgentSourceFile"]
    SCAN["agent-scan.ts"]
    VIRT["virtual:flue/*"]
    FLUE_PLUGIN["fluePlugin()"]
  end

  subgraph "RuntimeSpace"
    HAPP["flue-app.ts"]
    SESS["session.ts"]
  end

  SRC --> SCAN
  SCAN --> VIRT
  VIRT --> FLUE_PLUGIN
  FLUE_PLUGIN --> HAPP
  HAPP --> SESS
```
Sources: [packages/vite/src/agent-scan.ts:10-10](), [packages/vite/src/index.ts:10-10](), [packages/runtime/src/runtime/flue-app.ts:49-50](), [packages/runtime/src/session.ts:8-15]()

---

## Component Reference Table

| Term | Code Symbol | Primary Location | Description |
| :--- | :--- | :--- | :--- |
| **Agent Function** | `AgentFunction` | [packages/runtime/src/types.ts:110-110]() | The core logic unit in Flue v2.0. |
| **Dispatch** | `dispatch()` | [packages/runtime/src/runtime/flue-app.ts:71-74]() | Programmatic message delivery verb. |
| **Submission** | `AgentSubmission` | [packages/runtime/src/runtime/agent-submissions.ts:49-50]() | Durable operational payload of a message. |
| **Persistence** | `PersistenceAdapter` | [packages/runtime/src/adapter.ts:10-10]() | Interface for pluggable storage backends. |
| **Thinking Level** | `ThinkingLevel` | [packages/runtime/src/types.ts:1-1]() | Model reasoning effort configuration. |

Sources: [packages/runtime/src/types.ts:1-174](), [packages/runtime/src/runtime/flue-app.ts:1-189](), [packages/runtime/src/adapter.ts:10-10]()
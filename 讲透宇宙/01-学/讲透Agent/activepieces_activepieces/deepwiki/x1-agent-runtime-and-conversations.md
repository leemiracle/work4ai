<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · extra page Agent Runtime and Conversations · fetched 2026-11-13 -->

# Agent Runtime and Conversations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/ai-agents.md](brain/knowledge/ai-intelligence/ai-agents.md)
- [brain/knowledge/flows-execution/chat.md](brain/knowledge/flows-execution/chat.md)
- [brain/knowledge/flows-execution/flows.md](brain/knowledge/flows-execution/flows.md)
- [docs/admin-guide/security/audit-logs/user-invitation-accepted.mdx](docs/admin-guide/security/audit-logs/user-invitation-accepted.mdx)
- [docs/admin-guide/security/audit-logs/user-invitation-deleted.mdx](docs/admin-guide/security/audit-logs/user-invitation-deleted.mdx)
- [docs/admin-guide/security/audit-logs/user-invitation-sent.mdx](docs/admin-guide/security/audit-logs/user-invitation-sent.mdx)
- [packages/core/execution/package.json](packages/core/execution/package.json)
- [packages/core/execution/src/lib/workers/job-data.ts](packages/core/execution/src/lib/workers/job-data.ts)
- [packages/core/execution/src/lib/workers/worker-contract.ts](packages/core/execution/src/lib/workers/worker-contract.ts)
- [packages/core/shared/src/lib/ee/agent/agent.ts](packages/core/shared/src/lib/ee/agent/agent.ts)
- [packages/core/shared/src/lib/ee/agent/index.ts](packages/core/shared/src/lib/ee/agent/index.ts)
- [packages/core/shared/src/lib/ee/audit-events/index.ts](packages/core/shared/src/lib/ee/audit-events/index.ts)
- [packages/core/shared/src/lib/ee/audit-events/mock-event-builder.ts](packages/core/shared/src/lib/ee/audit-events/mock-event-builder.ts)
- [packages/core/shared/test/ee/sign-in-summary.test.ts](packages/core/shared/test/ee/sign-in-summary.test.ts)
- [packages/core/utils/src/lib/ai-provider-health.ts](packages/core/utils/src/lib/ai-provider-health.ts)
- [packages/server/api/src/app/authentication/authentication-side-effects.ts](packages/server/api/src/app/authentication/authentication-side-effects.ts)
- [packages/server/api/src/app/authentication/authentication.controller.ts](packages/server/api/src/app/authentication/authentication.controller.ts)
- [packages/server/api/src/app/authentication/passwordless-auth.controller.ts](packages/server/api/src/app/authentication/passwordless-auth.controller.ts)
- [packages/server/api/src/app/ee/agent/agent-controller.ts](packages/server/api/src/app/ee/agent/agent-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-controller.ts](packages/server/api/src/app/ee/agent/agent-conversation-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-entity.ts](packages/server/api/src/app/ee/agent/agent-conversation-entity.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-service.ts](packages/server/api/src/app/ee/agent/agent-conversation-service.ts)
- [packages/server/api/src/app/ee/agent/agent-helpers.ts](packages/server/api/src/app/ee/agent/agent-helpers.ts)
- [packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts](packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts)
- [packages/server/api/src/app/ee/agent/agent-run-controller.ts](packages/server/api/src/app/ee/agent/agent-run-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-service.ts](packages/server/api/src/app/ee/agent/agent-service.ts)
- [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts](packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts)
- [packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts](packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts)
- [packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts](packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-entity.ts](packages/server/api/src/app/ee/audit-logs/audit-event-entity.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-module.ts](packages/server/api/src/app/ee/audit-logs/audit-event-module.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-service.ts](packages/server/api/src/app/ee/audit-logs/audit-event-service.ts)
- [packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-controller.ts](packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-controller.ts)
- [packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-service.ts](packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-service.ts)
- [packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-module.ts](packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-module.ts)
- [packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-service.ts](packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-service.ts)
- [packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-controller.ts](packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-controller.ts)
- [packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-service.ts](packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-service.ts)
- [packages/server/api/src/app/ee/managed-authn/managed-authn-controller.ts](packages/server/api/src/app/ee/managed-authn/managed-authn-controller.ts)
- [packages/server/api/src/app/ee/signing-key/signing-key-controller.ts](packages/server/api/src/app/ee/signing-key/signing-key-controller.ts)
- [packages/server/api/src/app/helper/application-events.ts](packages/server/api/src/app/helper/application-events.ts)
- [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts](packages/server/api/src/app/workers/rpc/worker-rpc-service.ts)
- [packages/server/api/test/helpers/application-events.ts](packages/server/api/test/helpers/application-events.ts)
- [packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts](packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-events.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-events.test.ts)
- [packages/server/api/test/integration/ce/flows/flow/flow-lifecycle-events.test.ts](packages/server/api/test/integration/ce/flows/flow/flow-lifecycle-events.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts](packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts](packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts)
- [packages/server/api/test/integration/cloud/project-role/project-role-events.test.ts](packages/server/api/test/integration/cloud/project-role/project-role-events.test.ts)
- [packages/server/api/test/integration/cloud/signing-key/signing-key-events.test.ts](packages/server/api/test/integration/cloud/signing-key/signing-key-events.test.ts)
- [packages/server/api/test/integration/ee/agent/agent-controller.test.ts](packages/server/api/test/integration/ee/agent/agent-controller.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts](packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts](packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts)
- [packages/server/engine/src/lib/handler/context/test-execution-context.ts](packages/server/engine/src/lib/handler/context/test-execution-context.ts)
- [packages/server/engine/test/handler/context/test-execution-context.test.ts](packages/server/engine/test/handler/context/test-execution-context.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts)
- [packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts](packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts)
- [packages/web/src/app/guards/agents-flag-guard.tsx](packages/web/src/app/guards/agents-flag-guard.tsx)
- [packages/web/src/app/routes/agents/id/configure-panel/index.tsx](packages/web/src/app/routes/agents/id/configure-panel/index.tsx)
- [packages/web/src/app/routes/agents/id/index.tsx](packages/web/src/app/routes/agents/id/index.tsx)
- [packages/web/src/app/routes/agents/id/runs/index.tsx](packages/web/src/app/routes/agents/id/runs/index.tsx)
- [packages/web/src/app/routes/agents/index.tsx](packages/web/src/app/routes/agents/index.tsx)
- [packages/web/src/app/routes/agents/lib/agents-list-state.ts](packages/web/src/app/routes/agents/lib/agents-list-state.ts)
- [packages/web/src/app/routes/platform/infra/event-destinations/lib/event-groups.ts](packages/web/src/app/routes/platform/infra/event-destinations/lib/event-groups.ts)
- [packages/web/src/app/routes/platform/infra/event-destinations/lib/event-labels.ts](packages/web/src/app/routes/platform/infra/event-destinations/lib/event-labels.ts)
- [packages/web/src/app/routes/platform/security/audit-logs/index.tsx](packages/web/src/app/routes/platform/security/audit-logs/index.tsx)
- [packages/web/src/features/agents/agent-card.tsx](packages/web/src/features/agents/agent-card.tsx)
- [packages/web/src/features/agents/agent-table.tsx](packages/web/src/features/agents/agent-table.tsx)
- [packages/web/src/features/agents/api/agents.ts](packages/web/src/features/agents/api/agents.ts)
- [packages/web/src/features/agents/hooks/agents-hooks.ts](packages/web/src/features/agents/hooks/agents-hooks.ts)
- [packages/web/src/features/agents/index.ts](packages/web/src/features/agents/index.ts)
- [packages/web/src/features/agents/new-blank-agent-button.tsx](packages/web/src/features/agents/new-blank-agent-button.tsx)
- [packages/web/src/features/workspace/lib/rail-collapsed.ts](packages/web/src/features/workspace/lib/rail-collapsed.ts)
- [packages/web/test/app/routes/agents/id/side-panel.test.tsx](packages/web/test/app/routes/agents/id/side-panel.test.tsx)
- [packages/web/test/app/routes/agents/lib/agents-list-state.test.ts](packages/web/test/app/routes/agents/lib/agents-list-state.test.ts)

</details>



## Purpose and Scope
This document provides full technical detail on the Enterprise Edition (EE) AI Agent runtime and conversation subsystem in Activepieces. It covers the end-to-end execution pipeline spanning API controllers, BullMQ worker jobs, API-to-worker RPC contracts, LLM loop handling via the Vercel AI SDK wrapper (`runAgentTurn`), agent tools, skills, database persistence entities, and state management.

---

## 1. Agent Entities and Conversations
Activepieces models interactive and autonomous agent workloads using relational database entities that manage conversation history, persistent user-level context, and agent configurations.

### Core Data Models
- **`AgentConversation` (`agent_conversation`)**: Represents an interactive session or execution thread between a user/flow and the agent runtime. It tracks lifecycle states (`STREAMING`, `IDLE`, `ERROR`), the `activeRunId`, compaction metadata (`summary`, `summarizedUpToIndex`), and persisted JSONB message histories (`messages`, `uiMessages`). [brain/knowledge/flows-execution/chat.md:14]()
- **`UserMemory` (`user_memory`)**: Stores cross-session semantic state per user and platform (`instructions` text and `memories` string array). Edits go through pessimistic row locking (`agentHelpers.saveUserMemory`) with an AI reconcile step to prevent stale overwrites or race conditions. [brain/knowledge/flows-execution/chat.md:15]()
- **`Agent` (`agent`)**: Defines reusable, configured agent behaviors (instructions, models, step ceilings, and bound tools) stored in `ee/agent/agent-entity.ts`. Flows can execute agents via the `run_agent` piece action (`@activepieces/piece-ai`). [brain/knowledge/ai-intelligence/ai-agents.md:7-11]()

```mermaid
graph TD
    subgraph "Database Entities"
        AgentConv["AgentConversationEntity"]
        UserMem["UserMemoryEntity"]
        AgentEnt["AgentEntity"]
    end

    AgentConv -->|BelongsTo| Project
    AgentConv -->|PersistsMessages| JSONB["ModelMessage[] JSONB"]
    UserMem -->|ScopedTo| UserPlatform["Platform & User ID"]
    AgentEnt -->|Defines| DraftPublished["Draft & Published Config"]

    Sources: "brain/knowledge/flows-execution/chat.md:12-16", "packages/server/api/src/app/ee/agent/agent-helpers.ts:40-43"
```

Sources: `brain/knowledge/flows-execution/chat.md:12-16`, `packages/server/api/src/app/ee/agent/agent-helpers.ts:40-43`

---

## 2. Worker RPC and Agent Config Resolution (`agent-config-rpc`)
Because the LLM loop executes inside isolated **workers** (decoupled from the Fastify API server via BullMQ), workers communicate back to the API server through a bidirectional JSON-RPC contract (`WorkerToApiContract`).

### Configuration Resolution Flow
When an agent run initializes, the worker invokes `getAgentConfig` via `workerRpcService`. The API handles this request through `agentConfigRpc.getAgentConfig()`, which loads conversation history, user preferences, project context, and AI provider credentials.

```mermaid
sequenceDiagram
    participant Worker as execute-agent-run.ts
    participant RPC as WorkerRpcService (API)
    participant ConfigRPC as agent-config-rpc.ts
    participant DB as PostgreSQL

    Worker->>RPC: getAgentConfig(GetAgentConfigRequest)
    RPC->>ConfigRPC: agentConfigRpc(log).getAgentConfig(input)
    ConfigRPC->>DB: loadOrStartConversation(...)
    ConfigRPC->>DB: aiToolConfigService.getEnabledTools(...)
    ConfigRPC->>DB: agentMcp.getCredentials(...)
    ConfigRPC-->>Worker: AgentConfigResponse (Tools, Model, Prompt)

    Sources: "packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:76-95", "packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-55"
```

Sources: `packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:76-95`, `packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-55`, `packages/core/execution/src/lib/workers/worker-contract.ts:90`

---

## 3. Agent Execution Pipeline (`execute-agent-run`)
The central execution unit for any chat turn, agent session, or flow-step agent invocation is the BullMQ job type `WorkerJobType.EXECUTE_AGENT_RUN`, processed by `executeAgentRunJob`.

### Implementation Details
`executeAgentRunJob` orchestrates the execution lifecycle:
1. Validates tool name policies via `agentToolPolicy.withValidNames`. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:54-55]()
2. Fetches runtime configuration through `ctx.apiClient.getAgentConfig`. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:101]()
3. Establishes MCP client connections if external MCP servers are configured (`agentMcpClient`). [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:7-69]()
4. Executes the ReAct loop via `runAgentTurn`. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:14]()
5. Streams intermediate UI chunks and final responses back to the frontend using `ctx.apiClient.sendAgentEvent` with exponential backoff retry. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:60-64]()

### Turn Liveness Management
To prevent wedged runs or premature timeouts during extended reasoning or waiting periods, `execute-agent-run.ts` relies on three synchronized timers:
- **Heartbeat Interval (`HEARTBEAT_INTERVAL_MS` = 15s)**: Regularly updates the conversation timestamp via `heartbeatAgentConversation` RPC and sends keepalive chunks. [brain/knowledge/flows-execution/chat.md:28]()
- **DB Stale Recovery (`STREAMING_STALENESS_TIMEOUT_MS` = 90s)**: Background and on-read sweeps reset conversations stuck in `STREAMING` status with no updates. [brain/knowledge/flows-execution/chat.md:29]()
- **Stream Idle Watchdog**: Monitors output streams, ensuring active tool calls or reasoning reasoning blocks prevent silent timeouts up to the absolute wall-clock ceiling (`MAX_AGENT_TURN_WALL_CLOCK_MS`). [brain/knowledge/flows-execution/chat.md:30]()

Sources: `packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:48-105`, `brain/knowledge/flows-execution/chat.md:26-31`

---

## 4. The Turn Execution Loop (`run-agent-turn`)
The core reasoning loop is implemented in `runAgentTurn` within `run-agent-turn.ts`. It wraps the Vercel AI SDK `streamText()` method to manage multi-step tool calls, context compaction, and automatic continuations.

```mermaid
flowchart TD
    Start([runAgentTurn]) --> InitModels["Resolve Models & Tiers"]
    InitModels --> BuildSurface["Build Skill & Tool Surface"]
    BuildSurface --> StreamCall["streamText() Execution"]
    StreamCall --> CheckFinish{Finish Reason?}
    
    CheckFinish -->|Length / Truncation| CheckContinuation{"continuations < 3?"}
    CheckContinuation -->|Yes| Nudge["Inject CONTINUE_NUDGE"] --> StreamCall
    CheckContinuation -->|No| Finish["Complete Turn"]

    CheckFinish -->|Tool Call| ExecTools["Execute Tool Calls & Check Gates"] --> StreamCall
    CheckFinish -->|Stop / Complete| Finish

    Sources: "packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:71-115", "packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:28-41"
```

Sources: `packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:71-115`, `packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:28-41`

---

## 5. Agent Tools, Skills, and Execution Surface
Agents interact with projects and external systems via the `AgentTool` discriminated union.

### Tool Classification Types
- **`PIECE`**: Executes specific piece actions (`pieceName`, `pieceVersion`, `actionName`), optionally locking predefined inputs. [brain/knowledge/ai-intelligence/ai-agents.md:26]()
- **`FLOW`**: Triggers subordinate flows asynchronously via `externalFlowId`. [brain/knowledge/ai-intelligence/ai-agents.md:27]()
- **`MCP`**: Bridges external Model Context Protocol servers over SSE or Streamable HTTP. [brain/knowledge/ai-intelligence/ai-agents.md:28]()
- **`KNOWLEDGE_BASE`**: Performs vector semantic search over uploaded files or database tables using 768-dimensional embeddings. [brain/knowledge/ai-intelligence/ai-agents.md:29]()

### Two-Phase Execution Gating
Agent conversations operate under a two-phase architecture:
1. **Discovery Phase**: The model gathers context, queries metadata, and evaluates available capabilities.
2. **Build Phase**: Triggered automatically when loading specific build skills (`entersBuildPhase`) or executing modifying actions. Destructive actions and flow publications are subject to Redis pub/sub approval gates with a 5-minute timeout. [brain/knowledge/flows-execution/chat.md:20-21]()

Sources: `brain/knowledge/ai-intelligence/ai-agents.md:24-31`, `brain/knowledge/flows-execution/chat.md:19-21`

---

## 6. Agents UI and Client Interaction
The frontend application interfaces with the agent runtime through dedicated routes (`packages/web/src/app/routes/agents/`) and reactive state components.

### Event Streaming & WebSocket Delivery
The web client consumes real-time updates via WebSocket events (such as `CHAT_MESSAGE_CHUNK`). 

```mermaid
sequenceDiagram
    participant UI as React UI (packages/web)
    participant API as Fastify Controller
    participant Worker as execute-agent-run.ts
    participant LLM as Vercel AI SDK streamText

    UI->>API: POST /conversations/:id/messages
    API->>Worker: Enqueue WorkerJobType.EXECUTE_AGENT_RUN
    Worker->>LLM: streamText() loop
    LLM-->>Worker: Text / Reasoning / Tool Deltas
    Worker->>API: sendAgentEvent RPC
    API-->>UI: WebSocket CHAT_MESSAGE_CHUNK
    UI->>UI: Update Zustand Store & Timeline

    Sources: "brain/knowledge/flows-execution/chat.md:10", "packages/core/execution/src/lib/workers/worker-contract.ts:122-127"
```

Sources: `brain/knowledge/flows-execution/chat.md:10`, `packages/core/execution/src/lib/workers/worker-contract.ts:122-127`, `packages/web/src/app/routes/agents/id/index.tsx`

---


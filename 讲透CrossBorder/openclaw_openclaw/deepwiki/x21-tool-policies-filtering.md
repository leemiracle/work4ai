<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Tool Policies & Filtering · fetched 2026-11-17 -->

# Tool Policies & Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/hook-tool-enumeration-137880.txt](config/test-lines-allocations/hook-tool-enumeration-137880.txt)
- [config/test-lines-allocations/unknown-session-agent-filter.txt](config/test-lines-allocations/unknown-session-agent-filter.txt)
- [docs/concepts/session-controller.md](docs/concepts/session-controller.md)
- [docs/concepts/session.md](docs/concepts/session.md)
- [docs/plugins/hooks/prompt-and-session.md](docs/plugins/hooks/prompt-and-session.md)
- [extensions/codex/src/app-server/run-attempt-sandbox-tools.test-helper.ts](extensions/codex/src/app-server/run-attempt-sandbox-tools.test-helper.ts)
- [scripts/perf/harness-tool-authority-measure.ts](scripts/perf/harness-tool-authority-measure.ts)
- [scripts/perf/hook-isolation-measure.ts](scripts/perf/hook-isolation-measure.ts)
- [scripts/perf/operator-authority-measure.ts](scripts/perf/operator-authority-measure.ts)
- [scripts/perf/operator-role-source-policy-measure.mjs](scripts/perf/operator-role-source-policy-measure.mjs)
- [scripts/perf/response-decode-measure.mts](scripts/perf/response-decode-measure.mts)
- [scripts/perf/transport-pull-allocation-measure.mjs](scripts/perf/transport-pull-allocation-measure.mjs)
- [scripts/perf/ws-counter-stress-preload.ts](scripts/perf/ws-counter-stress-preload.ts)
- [scripts/perf/ws-counter-stress.ts](scripts/perf/ws-counter-stress.ts)
- [scripts/perf/ws-event-diagnostics-measure.ts](scripts/perf/ws-event-diagnostics-measure.ts)
- [src/agents/agent-tools.plugin-policy.test.ts](src/agents/agent-tools.plugin-policy.test.ts)
- [src/agents/cli-runner/tool-authority.test.ts](src/agents/cli-runner/tool-authority.test.ts)
- [src/agents/cli-runner/tool-authority.ts](src/agents/cli-runner/tool-authority.ts)
- [src/agents/harness/tool-authority.runtime.admission.test.ts](src/agents/harness/tool-authority.runtime.admission.test.ts)
- [src/agents/harness/tool-authority.runtime.ts](src/agents/harness/tool-authority.runtime.ts)
- [src/agents/provider-transport-fetch.test.ts](src/agents/provider-transport-fetch.test.ts)
- [src/agents/provider-transport-sse.ts](src/agents/provider-transport-sse.ts)
- [src/auto-reply/reply/session.ts](src/auto-reply/reply/session.ts)
- [src/config/zod-schema.gateway-auth.test.ts](src/config/zod-schema.gateway-auth.test.ts)
- [src/gateway/exec-approval-manager.test.ts](src/gateway/exec-approval-manager.test.ts)
- [src/gateway/gateway.sessions-send-provenance.cancellation.test-support.ts](src/gateway/gateway.sessions-send-provenance.cancellation.test-support.ts)
- [src/gateway/gateway.sessions-send-provenance.e2e.test.ts](src/gateway/gateway.sessions-send-provenance.e2e.test.ts)
- [src/gateway/gateway.sessions-send-provenance.provider-test-support.ts](src/gateway/gateway.sessions-send-provenance.provider-test-support.ts)
- [src/gateway/gateway.sessions-send-provenance.test-support.ts](src/gateway/gateway.sessions-send-provenance.test-support.ts)
- [src/gateway/in-process-session-run.ts](src/gateway/in-process-session-run.ts)
- [src/gateway/operator-role-policy.ts](src/gateway/operator-role-policy.ts)
- [src/gateway/operator-role-source-policy.ts](src/gateway/operator-role-source-policy.ts)
- [src/gateway/operator-run-authority.ts](src/gateway/operator-run-authority.ts)
- [src/gateway/operator-run-authority.worker.test.ts](src/gateway/operator-run-authority.worker.test.ts)
- [src/gateway/operator-run-recovery.test-support.ts](src/gateway/operator-run-recovery.test-support.ts)
- [src/gateway/operator-run-recovery.test.ts](src/gateway/operator-run-recovery.test.ts)
- [src/gateway/operator-run-recovery.ts](src/gateway/operator-run-recovery.ts)
- [src/gateway/server.sessions.list-explicit-ownership.test.ts](src/gateway/server.sessions.list-explicit-ownership.test.ts)
- [src/gateway/server.sessions.reset-cleanup.test.ts](src/gateway/server.sessions.reset-cleanup.test.ts)
- [src/gateway/server/ws-connection-diagnostics.ts](src/gateway/server/ws-connection-diagnostics.ts)
- [src/gateway/session-reset-service.ts](src/gateway/session-reset-service.ts)
- [src/gateway/session-row-projection.worker-read.test.ts](src/gateway/session-row-projection.worker-read.test.ts)
- [src/image-generation/types.ts](src/image-generation/types.ts)
- [src/infra/agent-lifecycle-error.ts](src/infra/agent-lifecycle-error.ts)
- [src/infra/restart-recovery-errors.ts](src/infra/restart-recovery-errors.ts)
- [src/media-understanding/types.ts](src/media-understanding/types.ts)
- [src/plugins/compat/types.ts](src/plugins/compat/types.ts)
- [src/plugins/hook-agent-context.types.ts](src/plugins/hook-agent-context.types.ts)
- [src/plugins/hook-before-agent-start.types.ts](src/plugins/hook-before-agent-start.types.ts)
- [src/plugins/hook-isolation.ts](src/plugins/hook-isolation.ts)
- [src/plugins/hooks.phase-hooks.test.ts](src/plugins/hooks.phase-hooks.test.ts)
- [src/plugins/hooks.ts](src/plugins/hooks.ts)
- [src/plugins/host-hook-turn-types.ts](src/plugins/host-hook-turn-types.ts)
- [src/plugins/install-source-info.types.ts](src/plugins/install-source-info.types.ts)
- [src/plugins/plugin-cache-artifacts.ts](src/plugins/plugin-cache-artifacts.ts)
- [src/plugins/provider-replay.types.ts](src/plugins/provider-replay.types.ts)
- [src/plugins/provider-thinking.types.ts](src/plugins/provider-thinking.types.ts)
- [src/plugins/runtime/types.ts](src/plugins/runtime/types.ts)
- [src/shared/model-context-message.ts](src/shared/model-context-message.ts)
- [src/shared/operator-scope-compat.test.ts](src/shared/operator-scope-compat.test.ts)
- [src/shared/operator-scope-compat.ts](src/shared/operator-scope-compat.ts)
- [src/tts/tts-runtime-types.ts](src/tts/tts-runtime-types.ts)
- [src/video-generation/types.ts](src/video-generation/types.ts)
- [ui/src/pages/chat/talk/audio.ts](ui/src/pages/chat/talk/audio.ts)

</details>



This page documents the tool policy resolution workflow, filtering mechanisms, and safety guards in OpenClaw's agent runtime. Tool policies control which tools are permitted or denied according to global settings, agent configuration, auth profiles, ownership boundaries, and plugin integration.

---

## Policy Resolution Hierarchy

OpenClaw employs a layered approach to tool policy resolution. The effective policy is resolved by merging global defaults with agent-specific overrides, profile-based restrictions, and sub-agent capability constraints.

### Implementation Details

The core logic for assembling the tool surface resides in tool configuration helpers and runtime execution boundaries. 
- `readToolAllowlistIntersection` [src/agents/tool-policy.ts:6-6]() reads and computes allowed tool intersections.
- `applyEmbeddedAttemptToolsAllow` [src/plugins/hooks.phase-hooks.test.ts:4-4]() applies allowlists during embedded attempt preparations.
- `applyToolPolicyPipeline` executes the primary filtering steps across global, agent, and user profile configuration layers.
- `withPreparedEmbeddedRunToolAuthority` [src/agents/harness/tool-authority.runtime.ts:67-75]() binds validated tool authority to the running agent turn context.

### Data Flow and Normalization

Before policies are applied, tool names and parameters are normalized to ensure consistency across different model providers:
- `expandToolGroups` resolves group aliases (e.g., `coding`) into their constituent tool names.
- Tool policy matchers check active capabilities against registered execution rules.

### Tool Policy Resolution Workflow

Title: "Tool Policy Resolution Pipeline"
```mermaid
flowchart TD
  subgraph ConfigurationSource ["openclaw.json & Auth Profiles"]
    GlobalCfg["Global tools.allow/deny"]
    AgentCfg["Agent-specific tools.allow/deny"]
    ProfileCfg["Auth Profile tools.allow/deny"]
  end

  subgraph ContextResolution ["Policy Resolution Layer"]
    RCCP["resolveConversationCapabilityProfile()"]
    RETP["readToolAllowlistIntersection()"]
  end

  subgraph FilteringLogic ["Policy Pipeline Execution"]
    ATPP["applyToolPolicyPipeline()"]
    ITABP["isToolAllowedByPolicies()"]
  end

  GlobalCfg --> RCCP
  AgentCfg --> RCCP
  ProfileCfg --> RCCP
  RCCP --> RETP
  RETP --> ATPP
  ATPP --> ITABP
  ITABP --> FinalSet["Final Permitted Tool Surface"]
```

Sources: [src/agents/tool-policy.ts:6-6](), [src/plugins/hooks.phase-hooks.test.ts:4-4](), [src/agents/harness/tool-authority.runtime.ts:67-75]()

---

## Owner-Only Restrictions

Certain high-risk system tools are restricted by design to the verified gateway owner. 

- Core administrative and host-level primitives explicitly gate capabilities such as raw container execution, gateway configuration mutation, and sensitive host manipulation.
- When an untrusted session or non-owner caller attempts to invoke an owner-only tool, the policy pipeline evaluates identity claims and rejects execution before validation or argument parsing occurs via `captureGatewayOperatorRunAuthority` [src/gateway/operator-run-authority.ts:124-131]().

Sources: [src/gateway/operator-run-authority.ts:120-135]()

---

## Sandbox vs Host Tools

OpenClaw distinguishes between tools running in a restricted sandbox (e.g., Docker, Crabbox) and those running directly on the host machine.

### Filesystem Isolation
The system dynamically selects tool implementations based on sandboxing flags and container bindings:
- **Path Guarding:** Workspace and permission checks ensure that host-mode tools remain bounded within the designated agent working directory.
- **Sandbox Config:** Agent configurations determine whether execution occurs within containerized isolation or direct host boundaries.

### Exec & Shell Policy
Shell execution is governed by execution policy layers and process supervisor bindings:
- **Elevated Privileges:** Restricting unauthorized binaries or unconstrained administrative execution.
- **Background Processes:** Buffering output for long-running tasks via execution supervisor hooks.
- **Scoping:** Process environments are isolated across sessions and run identifiers.

Sources: [src/gateway/operator-run-authority.ts:120-135](), [src/agents/harness/tool-authority.runtime.ts:67-75]()

---

## Approvals & Execution Validation

To ensure operator control over mutating or destructive operations, OpenClaw implements execution validation and approval checkpoints.

- **Pre-Execution Validation:** Tool execution wrappers verify parameters, schemas, and authorization state before dispatching invocations.
- **Approval Pending Results:** Synthetic interruption payloads are constructed when an execution requires explicit operator consent or role verification before continuing.

Sources: [src/agents/harness/tool-authority.runtime.ts:67-75]()

---

## Plugin Tool Integration

Plugins can inject custom tools into the agent's runtime environment, subject to identical policy validation and filtering stages as core tools.

- **Discovery:** Plugin registries retrieve tools exported by active modules during initialization.
- **Grant Management:** Dynamic runtime grants allow plugins to request capability extensions during active agent runs.
- **Metadata Retrieval:** Tool schemas and metadata are extracted for policy evaluation and catalog indexing.

### Plugin Tool Flow

Title: "Plugin Tool Registration and Policy Pipeline"
```mermaid
flowchart TD
  subgraph PluginSystem ["Plugin Architecture"]
    PTM["getPluginToolMeta()"]
    RPTG["appendRuntimePluginToolGrant()"]
  end

  subgraph AgentConstruction ["Agent Tool Binding"]
    ROPTO["resolveOpenClawPluginToolsForOptions()"]
  end

  subgraph PolicyEnforcement ["Gateway Enforcement Layer"]
    FTP["applyToolPolicyPipeline()"]
  end

  PTM --> ROPTO
  RPTG --> ROPTO
  ROPTO --> FTP
```

Sources: [src/plugins/hooks.phase-hooks.test.ts:4-4](), [src/agents/harness/tool-authority.runtime.ts:67-75]()

---

## Tool Search & Compaction

For agents managing large tool catalogs (such as MCP bridges or extensive plugin suites), OpenClaw utilizes indexing and search runtimes to prevent context window overflow.

- **Catalog Indexing:** Tools are indexed using lexical ranking and tokenization utilities, allowing agents to search and discover relevant capabilities on demand.
- **Deferred Resolution:** Instead of exposing hundreds of tool definitions in every LLM turn, the agent interacts via metadata search tools and invokes discovered targets via controlled execution dispatchers.

Sources: [src/agents/harness/tool-authority.runtime.ts:67-75]()

---

## Policy & Execution Entity Map

| Code Entity | Role in Filtering / Execution | Source |
| :--- | :--- | :--- |
| `readToolAllowlistIntersection` | Computes intersection of allowed tool policies | [src/agents/tool-policy.ts:6-6]() |
| `applyEmbeddedAttemptToolsAllow` | Applies tool allowlists during embedded attempt runs | [src/plugins/hooks.phase-hooks.test.ts:4-4]() |
| `withPreparedEmbeddedRunToolAuthority` | Binds tool execution authority for an active run | [src/agents/harness/tool-authority.runtime.ts:67-75]() |
| `captureGatewayOperatorRunAuthority` | Captures and enforces operator run authority | [src/gateway/operator-run-authority.ts:124-131]() |

Sources: [src/agents/tool-policy.ts:6-6](), [src/plugins/hooks.phase-hooks.test.ts:4-4](), [src/agents/harness/tool-authority.runtime.ts:67-75](), [src/gateway/operator-run-authority.ts:120-135]()

---


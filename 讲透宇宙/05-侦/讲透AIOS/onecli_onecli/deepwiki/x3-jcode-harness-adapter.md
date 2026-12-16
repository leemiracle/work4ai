<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · extra page jcode Harness Adapter · fetched 2026-11-16 -->

# jcode Harness Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sandbox-supervisor/src/capabilities/processes.ts](apps/sandbox-supervisor/src/capabilities/processes.ts)
- [apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts](apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts](apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.tools.test.ts](apps/sandbox-supervisor/src/harness/jcode.tools.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.ts](apps/sandbox-supervisor/src/harness/jcode.ts)
- [apps/sandbox-supervisor/src/harness/testing/mock-provider.ts](apps/sandbox-supervisor/src/harness/testing/mock-provider.ts)
- [apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts](apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts)
- [apps/sandbox-supervisor/src/processes/manager.ts](apps/sandbox-supervisor/src/processes/manager.ts)
- [apps/sandbox-supervisor/src/supervisor.conversations.test.ts](apps/sandbox-supervisor/src/supervisor.conversations.test.ts)
- [apps/ssh-terminator/package.json](apps/ssh-terminator/package.json)
- [apps/ssh-terminator/src/backend/kube/exec-backend.ts](apps/ssh-terminator/src/backend/kube/exec-backend.ts)
- [apps/ssh-terminator/src/backend/types.ts](apps/ssh-terminator/src/backend/types.ts)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx)
- [docker/agent.Dockerfile](docker/agent.Dockerfile)
- [docs/channels-slack.md](docs/channels-slack.md)
- [packages/api/src/routes/instance.ts](packages/api/src/routes/instance.ts)
- [packages/api/src/services/channels/channel-integration-service.ts](packages/api/src/services/channels/channel-integration-service.ts)

</details>



This page presents a detailed technical deep dive into the **jcode runtime adapter** used in the OneCLI hosted agent infrastructure. The jcode harness adapter forms the critical anti-corruption layer between the platform and the upstream [jcode](https://github.com/1jehuang/jcode) runtime, managing how agents instantiate, operate, and interact with the model provider and runtime tools.

We cover the following key topics in full implementation detail:

- The tool mapping and disabled tool set enforcing platform guardrails.
- Prompt construction, including platform identity and swarm discipline.
- State pinning and cleanup across agent lifecycle.
- Background merge tasks and the self-wake mechanism.
- The mock OpenAI-compatible model provider used in integration tests.

This page is a leaf in the Hosted Agent Infrastructure documentation (Section 11.2.1). It focuses exclusively on the jcode harness adapter implemented primarily in `apps/sandbox-supervisor/src/harness/jcode.ts` and its test/mock-related code.

---

## 1. Overview: Role and Invariant Boundaries

The jcode harness adapter sits directly inside the sandbox supervisor, implementing the harness interface (§11.2), and managing interactions with the jcode binary/runtime.

### Anti-Corruption Layer

The adapter abstracts all jcode-specific concepts from the rest of the platform and enforces strict invariants:

- Zero branching on vendor-specific terms above it.
- No exposure of vendor identity to the model.
- Environment and config constants pin the runtime behavior.
- Every vendor version pin and patch is centrally tracked here.

This ensures the platform remains shielded from jcode's evolving internal behavior while retaining necessary runtime features.

```mermaid
flowchart TD
  "Hosted Agent Supervisor" -->|"Harness Interface"| "jcode Harness Adapter (apps/sandbox-supervisor/src/harness/jcode.ts)"
  "jcode Harness Adapter" -->|"SDK (calls, config, tooling)"| "jcode Runtime Binary (pinned vendor release)"
  "jcode Runtime Binary" -->|"Model API Calls"| "OpenAI-Compatible LLM Provider"
  "jcode Harness Adapter" -->|"Background & Wake Tasks"| "Background Merge / Swarm / Wake Modules"
  classDef adapter fill:#fff,stroke:#000,stroke-width:1px;
  class "jcode Harness Adapter (apps/sandbox-supervisor/src/harness/jcode.ts)" adapter;
```

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:1-127`  
- `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts:1-140`

---

## 2. Tool Mapping and Disabled Tools

### Tool Disable List (`JCODE_DISABLED_TOOLS_VALUE`)

The adapter specifies an explicit comma-separated list of *disabled* native tools that jcode ships with but which are deliberately removed from the model's visible tool list. This is foundational to platform security and policy enforcement because:

- Some vendor tools duplicate or compete with platform-native versions (e.g., `schedule`, `skill_manage`).
- Some tools can leak vendor identity or telemetry (`maintainer_feedback`, `jcode_docs`).
- Some native tools require zero credentials or external flows that break platform governance (`gmail`, `integration_tools`).
- The `browser` tool (a Firefox extension bridge) is disabled because it cannot work in a headless sandbox.
- The universal meta-tool `mcp` must never be disabled by name, as it disables all dynamic `mcp__*` tools including the platform bridge.

Removing these tools from the model-visible catalog is the ONLY safe way to enforce these restrictions. If the model calls a disabled tool, it's fatal.

```ts
// Example disabled tools pin (from test suite)
schedule,skill_manage,gmail,integration_tools,memory,maintainer_feedback,jcode_docs,browser
```

This list is exposed as the launch environment variable `JCODE_DISABLED_TOOLS`, linking runtime condition to verified test expectations.

### Managed Config Toml Pins

The adapter also pins the `mcp_tools = "eager"` configuration under `[tools]`, controlling dynamic MCP tooling load to ensure platform tools cannot be dropped stealthily.

It also pins `check_updates = false` to disable the jcode runtime's auto-update thread, enforced by a tri-part pinning scheme:

- Vendored binary pinned.
- Environment variables: `JCODE_NO_AUTO_UPDATE=1`.
- Managed config's `check_updates=false` setting.

```mermaid
flowchart TD
  EnvVars["Launch Environment\nJCODE_DISABLED_TOOLS, JCODE_SWARM_ENV, JCODE_NO_AUTO_UPDATE"] -->|Overrides| jcodeRuntime["jcode Runtime (Pinned binary)"]
  jcodeRuntime -->|Configured by| configToml["Managed config.toml"]
  configToml -->|Pins| ManagedConfigKeys["tools.mcp_tools = eager\ncheck_updates = false"]
  jcodeRuntime -.->|Exposure to Model| LLMProvider["OpenAI-Compatible Provider"]
  jcodeRuntime -.->|Native tools hidden| ModelToolList["Model-visible tools"]
```

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:29-105`  
- `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts:1-140`

---

## 3. Prompt Construction and Identity Control

The adapter enforces platform identity hygiene by overwriting and healing jcode's prompt slots. The baseline prompt `PLATFORM_SYSTEM_PROMPT` overrides the vendor's default system prompt to steer the model identity away from:

- Vendor or runtime branding (e.g., "jcode" or "coding assistant").
- Vendor-provided identities, toolsets, or instructions that conflict with platform identity.
- Unsafe recommendations to use native vendor tooling.

Additionally, the platform appends a **Swarm discipline prompt block** (`SWARM_LIGHT_PROMPT`) which:

- Caps concurrent helpers spawned (e.g., max 8).
- Disallows recursive spawning or passing sentinel flags for recursion (`swarm-deep`).
- Discourages wasting modeling effort on discovering runtime topology or relay hygiene.
- Directs the model to route all external calls via the platform gateway.

The adapter manages writing these prompts atomically and read-only at two slots simultaneously (agent durable volume and project overlay path), healing either if tampered.

This assures no accidental vendor prompt fragments leak to the model, protecting platform identity and security.

```mermaid
flowchart LR
  PLATFORM_SYSTEM_PROMPT["Platform System Prompt\n(clean, no vendor names)"] --> WriteTo["Write to:\n - <home>/.jcode-home/system-prompt.md\n - <project>/.jcode/system-prompt.md"]
  SWARM_LIGHT_PROMPT["Swarm Discipline Prompt\n(concurrency, fan-out limits, no recursion)"] --> WriteTo
  WriteTo -->|Read by harness startup| jcodeRuntime
  jcodeRuntime -->|Reads prompts, empties overlays| Model
```

The prompt construction module also deletes additive hooks (e.g., `prompt-overlay.md`) to clear any agent-injected upstream overlays that might accidentally reintroduce unauthorized text.

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts:1-163`  
- `apps/sandbox-supervisor/src/harness/jcode.ts:14-17,21-23`

---

## 4. Pinning and Directory Cleanup

### Home and Workspace Directory Constants

- The adapter defines `POSIX_HOME_DIRNAME` set to `.home` to designate the agent's POSIX home directory inside the workspace volume.
- `JCODE_HOME_DIRNAME` points to `.jcode-home` (the durable runtime home).

These directories correspond exactly to the agent image's user home contract, ensuring stable paths for file writes, config, and IPC sockets.

### Runtime Binary Resolution and Cleanup

The runtime binary used by the adapter is pinned to a vendored, checksum-verified release inside the agent image. It never relies on the SDK's fallback binary or a system-wide `jcode` executable on `$PATH`.

On agent startup:

- The adapter deletes the updater state directories created by the runtime's built-in updater which is disabled on purpose.
- This prevents silent exec-based mid-run updates that break socket connections.
- These cleanup steps fix repeated failure modes observed in initial deployments.

This tight control over the binary and its update internals enforces platform stability invariant §9.

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:107-127`  
- `docker/agent.Dockerfile:1-135`

---

## 5. Background Merge and Self-Wake

To enhance runtime orchestration and turn handling, the adapter implements the following features:

### Background Merge

- `mergeBackgroundTasks` is invoked by the harness to merge partial outputs or events in the background.
- Concrete background task constructors like `createJcodeBackgroundTasks`, `createJcodeSwarmTasks`, and `createJcodeWakeFeed` create harness-native background tasks supporting concurrency, fan-out, and wake semantics.

### Self-Wake

- The adapter manages the runtime wake behavior on turn completion.
- It patches runtime config and environment flags to enable an *external* wake ownership mode (available in jcode v0.81+).
- This prevents leaked invisible turns where the runtime autonomously runs a wake turn with no subscribers, which caused message leaks.
- The self-wake mechanism integrates tightly into the supervisor transport and turn event plumbing.

These tasks and features improve agent responsiveness, coordination, and resource cleanup, ensuring correctness of multi-turn conversational flows.

```mermaid
flowchart TD
  TurnCompletion -->|Fire background tasks| BackgroundMergeTasks
  BackgroundMergeTasks -->|Fan-out helper turns| SwarmTasks
  BackgroundMergeTasks -->|Trigger event| WakeFeed
  WakeFeed -->|Starts new turn| jcodeRuntime
  jcodeRuntime -->|Produces events/results| SupervisorTransport
```

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:24-27`

---

## 6. Mock Provider for Tests

The adapter defines a **mock model provider** for live integration testing inside the sandbox supervisor tests:

- Implemented in `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts`.
- Serves an OpenAI-compatible SSE `/chat/completions` endpoint.
- Supports scripted responses keyed on the last user message content.
- Supports a special `"LONGRUN"` marker to simulate long-running turns with keepalive deltas.
- Tracks request metadata including tool names visible to the model for verifying disabled tool hides.
- The adapter rewrites its jcode runtime config at launch during tests to pin the default model to this mock provider profile.
- This enables deterministic tests of runtime behavior (e.g., self-wake scenarios, background merges) without unstable external dependencies.

```mermaid
flowchart LR
  TestScript --> MockProvider["MockProvider (Test SSE Server)"]
  jcodeHarnessAdapter -->|Uses provider profile| MockProvider
  MockProvider -- Simulates --> jcodeRuntime
  jcodeRuntime -->|Streams completions| Supervisor
```

Sources:  
- `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts`  
- `apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts:1-190`  
- `apps/sandbox-supervisor/src/harness/jcode.ts:42-60`

---

## 7. Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
  NL_NaturalLanguage["Natural Language: jcode runtime adapter"] --> AdapterCode["Code: apps/sandbox-supervisor/src/harness/jcode.ts"]
  NL_Tools["Natural Language: Disabled native tools list"] --> ToolsCode["Constant: JCODE_DISABLED_TOOLS_VALUE in jcode.tools.test.ts"]
  NL_Prompt["Natural Language: Platform system and swarm prompt construction"] --> PromptCode["Constants: PLATFORM_SYSTEM_PROMPT & SWARM_LIGHT_PROMPT\nTests: jcode.prompt.test.ts"]
  NL_SelfWake["Natural Language: Self-wake fix & background merge"] --> WakeCode["Modules: background-merge.ts, jcode-background.ts, jcode-wake.ts"]
  NL_MockProvider["Natural Language: OpenAI-compatible mock provider for live tests"] --> MockCode["Module: harness/testing/mock-provider.ts\nTest: jcode-selfwake.live.test.ts"]
  
  AdapterCode -. imports & uses .-> ToolsCode
  AdapterCode -. writes .-> PromptCode
  AdapterCode -. calls .-> WakeCode
  AdapterCode -. injects test fixtures .-> MockCode
```

---

## 8. Summary Table of Key Code Artifacts

| Feature                      | Code Location                               | Purpose                                                  |
|------------------------------|--------------------------------------------|----------------------------------------------------------|
| jcode Adapter Harness        | `apps/sandbox-supervisor/src/harness/jcode.ts` | Core adapter implementing vendor-specific interface and controls. |
| Disabled Tools Constant      | `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts` | Pins disabled tool names preventing vendor tool use.    |
| Prompt Construction & Hygiene| `apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts` | Constructs platform system and swarm discipline prompts. |
| Background & Wake Tasks      | `apps/sandbox-supervisor/src/harness/background-merge.ts` and related | Background task orchestration and wake handling.        |
| Mock AI Provider             | `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts` | OpenAI-compatible mock server used in live runtime tests.|

---

# End of jcode Harness Adapter Page

---

**Sources:**  
- `apps/sandbox-supervisor/src/harness/jcode.ts:1-127`  
- `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts:1-140`  
- `apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts:1-163`  
- `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts:1-190`  
- `apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts:1-190`  
- `docker/agent.Dockerfile:1-135`

---


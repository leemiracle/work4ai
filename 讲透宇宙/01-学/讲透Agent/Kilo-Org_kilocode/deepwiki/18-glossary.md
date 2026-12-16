<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 18 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/kilo-gateway/package.json](packages/kilo-gateway/package.json)
- [packages/kilo-i18n/package.json](packages/kilo-i18n/package.json)
- [packages/kilo-telemetry/package.json](packages/kilo-telemetry/package.json)
- [packages/kilo-ui/package.json](packages/kilo-ui/package.json)
- [packages/kilo-vscode/package.json](packages/kilo-vscode/package.json)
- [packages/opencode/package.json](packages/opencode/package.json)
- [packages/opencode/src/config/config.ts](packages/opencode/src/config/config.ts)
- [packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts)
- [packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts)
- [packages/opencode/src/kilocode/session/processor.ts](packages/opencode/src/kilocode/session/processor.ts)
- [packages/opencode/src/kilocode/session/response-metadata.ts](packages/opencode/src/kilocode/session/response-metadata.ts)
- [packages/opencode/src/kilocode/tool/task.ts](packages/opencode/src/kilocode/tool/task.ts)
- [packages/opencode/src/provider/provider.ts](packages/opencode/src/provider/provider.ts)
- [packages/opencode/src/provider/transform.ts](packages/opencode/src/provider/transform.ts)
- [packages/opencode/src/server/server.ts](packages/opencode/src/server/server.ts)
- [packages/opencode/src/session/compaction.ts](packages/opencode/src/session/compaction.ts)
- [packages/opencode/src/session/llm.ts](packages/opencode/src/session/llm.ts)
- [packages/opencode/src/session/message-v2.ts](packages/opencode/src/session/message-v2.ts)
- [packages/opencode/src/session/processor.ts](packages/opencode/src/session/processor.ts)
- [packages/opencode/src/session/prompt.ts](packages/opencode/src/session/prompt.ts)
- [packages/opencode/src/tool/registry.ts](packages/opencode/src/tool/registry.ts)
- [packages/opencode/src/tool/task.ts](packages/opencode/src/tool/task.ts)
- [packages/opencode/test/config/config.test.ts](packages/opencode/test/config/config.test.ts)
- [packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts](packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts)
- [packages/opencode/test/kilocode/server/httpapi-public.test.ts](packages/opencode/test/kilocode/server/httpapi-public.test.ts)
- [packages/opencode/test/kilocode/session-processor-incomplete-response-retry.test.ts](packages/opencode/test/kilocode/session-processor-incomplete-response-retry.test.ts)
- [packages/opencode/test/kilocode/session-processor-invalid-arguments.test.ts](packages/opencode/test/kilocode/session-processor-invalid-arguments.test.ts)
- [packages/opencode/test/kilocode/session-processor-review-telemetry.test.ts](packages/opencode/test/kilocode/session-processor-review-telemetry.test.ts)
- [packages/opencode/test/kilocode/session-prompt-permission-refresh.test.ts](packages/opencode/test/kilocode/session-prompt-permission-refresh.test.ts)
- [packages/opencode/test/kilocode/session-response-metadata.test.ts](packages/opencode/test/kilocode/session-response-metadata.test.ts)
- [packages/opencode/test/kilocode/task-edit-permissions.test.ts](packages/opencode/test/kilocode/task-edit-permissions.test.ts)
- [packages/opencode/test/kilocode/task-nesting.test.ts](packages/opencode/test/kilocode/task-nesting.test.ts)
- [packages/opencode/test/kilocode/tool-task-model.test.ts](packages/opencode/test/kilocode/tool-task-model.test.ts)
- [packages/opencode/test/provider/amazon-bedrock.test.ts](packages/opencode/test/provider/amazon-bedrock.test.ts)
- [packages/opencode/test/provider/gitlab-duo.test.ts](packages/opencode/test/provider/gitlab-duo.test.ts)
- [packages/opencode/test/provider/provider.test.ts](packages/opencode/test/provider/provider.test.ts)
- [packages/opencode/test/provider/transform.test.ts](packages/opencode/test/provider/transform.test.ts)
- [packages/opencode/test/session/compaction.test.ts](packages/opencode/test/session/compaction.test.ts)
- [packages/opencode/test/session/llm.test.ts](packages/opencode/test/session/llm.test.ts)
- [packages/opencode/test/session/message-v2.test.ts](packages/opencode/test/session/message-v2.test.ts)
- [packages/opencode/test/session/messages-pagination.test.ts](packages/opencode/test/session/messages-pagination.test.ts)
- [packages/opencode/test/session/processor-effect.test.ts](packages/opencode/test/session/processor-effect.test.ts)
- [packages/opencode/test/session/prompt.test.ts](packages/opencode/test/session/prompt.test.ts)
- [packages/opencode/test/session/snapshot-tool-race.test.ts](packages/opencode/test/session/snapshot-tool-race.test.ts)
- [packages/opencode/test/tool/registry.test.ts](packages/opencode/test/tool/registry.test.ts)
- [packages/opencode/test/tool/task.test.ts](packages/opencode/test/tool/task.test.ts)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/plugin/src/example.ts](packages/plugin/src/example.ts)
- [packages/plugin/src/tool.ts](packages/plugin/src/tool.ts)
- [packages/plugin/tsconfig.json](packages/plugin/tsconfig.json)
- [packages/script/package.json](packages/script/package.json)
- [packages/sdk/js/example/example.ts](packages/sdk/js/example/example.ts)
- [packages/sdk/js/package.json](packages/sdk/js/package.json)
- [packages/sdk/js/src/gen/sdk.gen.ts](packages/sdk/js/src/gen/sdk.gen.ts)
- [packages/sdk/js/src/gen/types.gen.ts](packages/sdk/js/src/gen/types.gen.ts)
- [packages/sdk/js/src/v2/gen/sdk.gen.ts](packages/sdk/js/src/v2/gen/sdk.gen.ts)
- [packages/sdk/js/src/v2/gen/types.gen.ts](packages/sdk/js/src/v2/gen/types.gen.ts)
- [packages/sdk/js/tsconfig.json](packages/sdk/js/tsconfig.json)
- [packages/sdk/openapi.json](packages/sdk/openapi.json)
- [packages/ui/package.json](packages/ui/package.json)
- [perf/test-suite.md](perf/test-suite.md)
- [script/upstream/package.json](script/upstream/package.json)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope
This glossary provides comprehensive technical definitions for codebase-specific terms, domain concepts, jargon, and abbreviations used across the `kilocode` and `opencode` ecosystems. It serves as an exhaustive reference for onboarding engineers to map conceptual ideas to their underlying code entities, data flows, and architectural boundaries.

---

## Session & Execution Lifecycle

### Session
The primary stateful unit representing an ongoing or historical AI-assisted interaction or conversation. It encapsulates message history, project context, agent configurations, and environment constraints.

- **Implementation**: Managed by the `Session` class and its processor [packages/opencode/src/session/prompt.ts:35-36]()
- **Storage**: Maintained in relational database tables such as `SessionTable`, `MessageTable`, and `PartTable` [packages/opencode/src/session/message-v2.ts:32-34]()
- **Lifecycle**: Handled by the `prompt()` execution loop which coordinates message sequencing and manages state transitions (e.g., idle, running) [packages/opencode/src/session/prompt.ts:15-100]()

### Turn
A single conversational interaction cycle consisting of a user input prompt, any intermediate tool executions, and the assistant’s final response.

- **Events**: Lifecycle events `EventSessionTurnOpen` and `EventSessionTurnClose` mark each turn [packages/sdk/js/src/v2/gen/types.gen.ts:103-104]()
- **Processing**: Coordinated via the `SessionProcessor` which handles iterative tool calls and output streaming during a turn [packages/opencode/src/session/prompt.ts:59-61]()

### Part
An atomic subdivision of a message representing discrete content chunks such as text, tool outputs, reasoning steps, files, or diffs.

- **Types**: Core part types include `TextPart`, `ToolPart`, `FilePart`, `CompactionPart`, among others [packages/opencode/src/session/message-v2.ts:50-80]()
- **UI Rendering**: The `PART_MAPPING` registry maps part types to UI components rendering those parts [packages/ui/package.json:35-61]()
  
### Compaction
An automated context reduction mechanism that condenses earlier conversation history into a summarized single compaction message to avoid hitting token limits.

- **Service**: Provided via the `SessionCompaction` service [packages/opencode/src/session/compaction.ts:30-60]()
- **Mechanism**: Summarizes and merges multiple prior turns preserving semantic context while reducing token cost.

### Pruning
The active removal or truncation of verbose or redundant tool output and metadata before persisting session parts or broadcasting over SSE to optimize storage and network use.

- **Implementation**: Utilities such as `stripPartMetadata()` in `message-v2.ts` implement pruning logic [packages/opencode/src/session/message-v2.ts:110-180]()

---

## Environment & Workspace Management

### Worktree
An isolated Git worktree environment dynamically created for agent workspace isolation. This enables safe, isolated editing and testing without affecting the primary work directory.

- **Representation**: Worktrees are tracked and managed by the worktree service [packages/sdk/js/src/v2/gen/types.gen.ts:93-94]()
- **Lifecycle**: Creation, pooling, resetting, and removal orchestration happen via the worktree manager [packages/opencode/src/config/config.ts:40-70]()

### Snapshot
A versioned capture of project filesystem state used for diff generation, revert checkpoints, and workspace rollbacks.

- **Mechanics**: `Snapshot` manages patch creation, application, cleanup, and materialization [packages/opencode/src/snapshot/index.ts:1-45]()
- **Session Integration**: The session revert mechanism uses snapshots to restore prior session states [packages/opencode/src/session/prompt.ts:34-35]()

### FileTime
A safety check ensuring filesystem modification timestamps match expectations before writing files, guarding against race conditions and out-of-order edits.

- **Enforcement**: Used in critical tools and prompt execution to prevent data races during file writes [packages/opencode/src/tool/registry.ts:70-100]()

### Sandbox (Bubblewrap / Seatbelt)
A security isolation framework deploying OS-native sandbox technologies to restrict agent tool execution environment.

- **Platforms**: Uses `bubblewrap` (`bwrap`) on Linux and `seatbelt` (`sandbox-exec`) on macOS.
- **Policy**: Policies are configured based on session context to restrict filesystem, network, and environment access [packages/opencode/src/session/prompt.ts:20-60]()

### Instance
An isolated runtime context encapsulating a project directory, its configurations, and running background services.

- **Management**: Managed by `InstanceState` and referenced via `InstanceRef` [packages/opencode/src/effect/instance-state.ts:1-60](), [packages/opencode/src/effect/instance-ref.ts:1-11]()

### Workspace
A higher-level logical container grouping related projects and their instances into a unified management context.

- **Request Routing**: Workspace routing middleware dispatches HTTP requests to the appropriate instance based on workspace context.

### Control Plane
The orchestration layer managing multiple workspaces and instances, including proxying between local and cloud services for centralized coordination.

---

## Protocols & External Interfaces

### MCP (Model Context Protocol)
An open protocol for agents to discover and interoperate with external tool servers, resource catalogs, and prompt templates.

- **Service**: The `MCP` manages registry, client-server lifecycle, and OAuth flows [packages/opencode/src/mcp/index.ts:150-200]()
- **Transports**: Supports stdio, SSE, and HTTP-based streaming transport layers.

### ACP (Agent Client Protocol)
A specialized communication protocol between the backend engine and external editor extensions, enabling rich interactions.

- **SDK**: Defined and implemented in the SDK generated clients (e.g. for Zed extension) [packages/sdk/js/src/v2/gen/sdk.gen.ts:1-50]()

### LSP (Language Server Protocol)
Provides code intelligence features such as diagnostics, symbol navigation, and hover via LSP servers and clients.

- **Service**: Managed by the `LSP` service [packages/opencode/src/session/prompt.ts:48-50]()
- **Events**: Diagnostic and update events are streamed to clients [packages/sdk/js/src/v2/gen/types.gen.ts:120-122]()

### Kilo Gateway
A unified hosted API layer that routes AI requests across multiple providers, manages profiles, organizations, and usage.

- **Implementation**: The Kilo gateway also maps to SDK provider models in `ProviderTransform` for routing logic [packages/opencode/src/provider/transform.ts:86-92]()

### BYOK ("Bring Your Own Key")
A deployment pattern where users supply their own API keys for AI providers, instead of relying on hosted authentication flows.

- **Handling**: Managed in the configuration layers and authentication stores [packages/opencode/src/config/config.ts:100-130]()

---

## Agent, Tool & Prompt Framework

### Plugin
An extensible module system allowing the backend and UI clients to load custom capabilities, tools, and UI extensions.

- **Initialization**: Managed through `Plugin.Service`, which registers plugins and hooks [packages/opencode/src/plugin/index.ts:1-80](), [packages/opencode/src/agent/agent.ts:94-110]()

### Hook
Interception points exposed by plugins or runtime components to run callbacks during lifecycle events such as pre-prompt or post-tool execution.

### Skill
Reusable domain-specific behaviors and instruction sets packaged to extend agent capabilities.

- **Service**: Managed by `Skill.Service` similar to plugins [packages/opencode/src/skill/index.ts:10-80]()

### Agent
An AI assistant persona configuration including system prompt, tool access allowlist, model overrides, and permissions.

- **Definition**: Validated against `Agent.Info` schema [packages/opencode/src/agent/agent.ts:42-67]()
  
### Subagent
A delegated child agent used to perform background or specialized subtasks isolated from the main agent.

- **Implementation**: Managed via the `TaskTool` which can spawn subagents [packages/opencode/src/tool/task.ts:20-90]()

### Provider
Abstraction layer encapsulating AI model backends including authentication, model capability discovery, and request dispatch.

- **Implementation**: Managed by `Provider.Service` which includes built-in and bundled providers [packages/opencode/src/provider/provider.ts:1-120]()
- **Examples**: OpenAI, Anthropic, Bedrock, Google Vertex.

### ProviderTransform
A message and request normalization utility adjusting prompts, tool schemas, and options to provider-specific requirements and quirks.

- **Implementation**: Defined in [packages/opencode/src/provider/transform.ts:1-150]()

### Effect Service / Layer
The foundational functional dependency injection and effect management pattern used throughout, based on the `effect` library.

- **Pattern**: Core services are implemented as `Context.Service` and composed as layers [packages/opencode/src/agent/agent.ts:90-110]()

### ToolRegistry
The central registry that manages all available AI tools: registration, permissions gating, JSON schema validation, and tool execution surface.

- **Implementation**: Coordinated with session prompt cycles [packages/opencode/src/tool/registry.ts:120-155]()

### Codemode
A sandboxed code interpreter runtime enabling agents to execute code and scripts safely on behalf of the user.

- **Package**: Located in `packages/codemode`, which provides the interpreted sandbox environment and tool bindings.

### kilo-memory
A dedicated subsystem for agent long-term memory: capturing, storing, recalling key decisions and knowledge across sessions.

- **Package**: Implemented as the `kilo-memory` package which interfaces with session context [packages/kilo-memory]() and effect layers.

### NotebookHost
A service bridge exposing interactive Jupyter-like notebook cells and executions to the AI agents via notebook-specific tools.

- **Specification**: Defined in generated types and backend services [packages/sdk/js/src/v2/gen/types.gen.ts:119-120]()

---

## Runtime, UI & Infrastructure Architecture

### Bus / Event Manifest
The central event distribution system broadcasting asynchronous notifications around session state changes, telemetry, and background tasks.

- **Implementation**: Built over global event channels and buses [packages/opencode/src/config/config.ts:17-19]()

### SyncProvider
A frontend service context for synchronizing state from backend event streams (SSE) to local UI stores.

- **Reference**: Exposed via SDK event types [packages/sdk/js/src/v2/gen/types.gen.ts:7-30]()

### DataBridge
The data serialization and communication layer used by webview UIs and session prompt components to interact bi-directionally with the backend.

- **Implementation**: Wrapped in session and effect bridges enabling cross-component data flow [packages/opencode/src/session/prompt.ts:77-80]()

### PART_MAPPING
A UI mapping registry that associates message part type identifiers such as `text`, `tool`, `file` to React/Solid component renderers.

### http-recorder
A testing tool subsystem implementing cassette recording and replay for HTTP provider traffic, enabling repeatable tests and integration fixtures.

- **Package**: Implemented within `packages/http-recorder`.

### Pierre diffs
A performant diff rendering library providing syntax-highlighted, interactive code and patch diffs used in the UI.

- **Dependency**: Utilized via the `@pierre/diffs` package [package.json references:3-48]()

### KiloBundle
A compiled artifact package bundling provider integrations, plugins, and runtime helper scripts for distribution and extension.

---

## Packaging, Tooling & Build Configuration

### kilocode markers (`kilocode_change`)
Source code annotation comments marking custom branding, extensions, or modifications applied on top of the upstream `opencode` project.

### Channel / Variant / Baseline / Musl
Build classifiers applied during Bun-based CLI compilation for version, flavor, compatibility, and linking strategy classification.

- **Channel**: Release stream such as `stable` or `preview`.
- **Variant**: Build flavor or feature set.
- **Baseline**: CPU instruction baseline (e.g. non-AVX).
- **Musl**: Statically linked binary using the musl libc for wider container compatibility.

### Changeset
A markdown-based changelog and versioning format utilizing the `@changesets/cli` tool for managing package releases across the monorepo.

### JSONC (JSON with Comments)
A JSON superset supporting comments, used extensively for parsing user configuration files like `kilo.jsonc` and `opencode.json`.

- **Parser**: Parsed using the `jsonc-parser` library [packages/opencode/src/config/config.ts:14-17]()

---

## Natural Language to Code Entity Mapping

### Interaction Flow Diagram
This diagram illustrates how a user's natural language prompt traverses through key backend components, culminating in AI provider interaction and frontend sync.

```mermaid
graph TD
  User["User Input"] -->|HTTP Request| Server["HTTP Server - packages/opencode/src/server/server.ts"]
  Server -->|invoke prompt| SessionPrompt["SessionPrompt - packages/opencode/src/session/prompt.ts"]
  SessionPrompt -->|stream request| LLMService["LLM Service - packages/opencode/src/session/llm.ts"]
  LLMService -->|normalize| ProviderTransform["ProviderTransform - packages/opencode/src/provider/transform.ts"]
  ProviderTransform -->|send request| AIProvider["AI Model Provider API"]
  AIProvider -->|SSE Stream| GlobalBus["Global Bus - packages/opencode/src/config/config.ts"]
  GlobalBus -->|event dispatch| FrontendSync["SyncProvider - Frontend UI"]
```
Sources: 
- `packages/opencode/src/server/server.ts`
- `packages/opencode/src/session/prompt.ts`
- `packages/opencode/src/session/llm.ts`
- `packages/opencode/src/provider/transform.ts`
- `packages/opencode/src/config/config.ts`

### State & Storage Entity Mapping Diagram
Associates foundational system concepts with their definitive code storage, service, and registry entities.

```mermaid
graph LR
  SessionConcept["Session"] --- SessionTable["SessionTable - packages/opencode/src/session/message-v2.ts"]
  AgentConcept["Agent"] --- AgentService["Agent.Service - packages/opencode/src/agent/agent.ts"]
  ConfigConcept["Configuration"] --- ConfigService["Config.Service - packages/opencode/src/config/config.ts"]
  MCPConcept["MCP"] --- MCPService["MCP Service - packages/opencode/src/mcp/index.ts"]
  ProviderConcept["Provider"] --- ProviderService["Provider.Service - packages/opencode/src/provider/provider.ts"]
```
Sources:
- `packages/opencode/src/session/message-v2.ts`
- `packages/opencode/src/agent/agent.ts`
- `packages/opencode/src/config/config.ts`
- `packages/opencode/src/mcp/index.ts`
- `packages/opencode/src/provider/provider.ts`

---

# References

Sources:

- `packages/opencode/src/session/prompt.ts`
- `packages/opencode/src/session/message-v2.ts`
- `packages/opencode/src/session/compaction.ts`
- `packages/sdk/js/src/v2/gen/types.gen.ts`
- `packages/opencode/src/snapshot/index.ts`
- `packages/opencode/src/config/config.ts`
- `packages/opencode/src/mcp/index.ts`
- `packages/opencode/src/plugin/index.ts`
- `packages/opencode/src/agent/agent.ts`
- `packages/opencode/src/tool/task.ts`
- `packages/opencode/src/provider/provider.ts`
- `packages/opencode/src/provider/transform.ts`
- `packages/opencode/src/tool/registry.ts`
- `packages/ui/package.json`
- `packages/opencode/src/effect/instance-state.ts`
- `packages/opencode/src/effect/instance-ref.ts`
- `packages/opencode/src/session/llm.ts`
- `packages/opencode/src/server/server.ts`
- `packages/sdk/js/src/v2/gen/sdk.gen.ts`
- `packages/http-recorder`
- `packages/opencode/package.json`
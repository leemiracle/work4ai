<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/app/package.json](packages/app/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/client/package.json](packages/client/package.json)
- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/httpapi-codegen/package.json](packages/httpapi-codegen/package.json)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [sdks/vscode/package.json](sdks/vscode/package.json)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural concepts, data structures, and jargon used throughout the OpenCode monorepo. It provides a technical reference linking domain terminology with code entities, services, Effect layers, protocol contracts, and runtime components. The goal is to clarify the intersection of high-level concepts and their concrete implementations across packages like `packages/core`, `packages/ai`, `packages/server`, `packages/tui`, and `packages/app`.

---

## 1. Effect Service and Layer Patterns

OpenCode leverages the `effect` library for structured dependency injection, asynchronous computations, and lifecycle management.

- **Effect Service**: An interface tagged by `Context.Tag` representing a service with defined behavior and state, accessed from the Effect runtime context.
  - *Implementation*: Services define both the interface and a concrete implementation layer.
  - *Example*: `Session.Interface` and `Session.Service` in [packages/core/src/session.ts:124-170]().
- **Layer**: Immutable, composable "blueprints" that produce services with lifecycle management, enabling modular and testable dependency graphs.
  - *Example of assembly and composition* in test layer groups: [packages/core/test/session-create.test.ts:46-64]().
- **LayerNode**: A utility structuring multiple layers into a group for efficient initialization and runtime scoping within app nodes.
  - *Example*: `AppNodeBuilder` uses `LayerNode.group` to assemble runtime layers [packages/core/test/session-create.test.ts:46-64]().

```mermaid
graph TD
  "AppNodeBuilder" -->|"builds with LayerNode.group"| "Database.node"
  "AppNodeBuilder" --> "Bus.node"
  "AppNodeBuilder" --> "Session.node"
  "Session.Service" -->|"resolved via Effect Context"| "SessionStore.Service"
```

Sources: [packages/core/src/session.ts:124-170](), [packages/core/test/session-create.test.ts:46-64]()

---

## 2. Session Subsystem: Inbox, Projector, Compaction, Durable Events, Steer & Handoff

The session subsystem manages conversational state, ensuring reliable event delivery, state projection, compaction, and execution control semantics.

- **Session Inbox**: A durable queue of admitted but not yet projected session inputs and synthesized messages. It ensures messages are processed in order and enables retry, steering, or fork workflows.
  - *Key delivery modes*: `steer` vs `queue` routing as defined in `SessionInboxDelivery` [packages/client/src/promise/generated/types.ts:96-96]().
  - *Key functions/classes*: `SessionInbox` management in [packages/core/src/session/projector.ts:13-16]().
- **Session Projector**: The state updater that consumes persisted durable session events from the inbox and updates session state tables such as `SessionTable` and `SessionMessageTable`. It is the authoritative source for session message histories and state.
  - *Implementation*: `SessionProjector` in [packages/core/src/session/projector.ts:1-30]().
- **Compaction**: Transforming long or costly session history into compressed summaries or specialized "native" provider context representations to fit within model context window constraints.
  - *Types of compaction*: Summary compaction (transforming messages), native compaction (provider-specific caches).
  - *TypeScript Type*: `ProviderCompaction` in [packages/client/src/promise/generated/types.ts:24-24]().
- **Durable Events**: Immutable event entries published to the event bus and persisted in the event log, backing session history, enabling event replay, synchronization, and recovery.
  - *Events*: `SessionEvent` defined and tested in [packages/core/test/session-create.test.ts:31-31]().
- **Steer**: A prompt delivery mechanism where a user message interrupts or adjusts the active execution run immediately rather than waiting behind current tool execution queues.
- **Handoff**: Passing control of an active task, execution state, or subagent context between different agents or model sessions seamlessly.

```mermaid
graph TD
  "UserInput" -->|"placed in"| "SessionInbox"
  "SessionInbox" -->|"consumed by"| "SessionProjector"
  "SessionProjector" -->|"updates"| "SessionTable"
  "SessionProjector" -->|"publishes"| "SessionEvent.DurableEvent"
```

Sources: [packages/core/src/session/projector.ts:1-16](), [packages/client/src/promise/generated/types.ts:24-96](), [packages/core/test/session-create.test.ts:31-31]()

---

## 3. Inference, Gateway & Tool Routing: Sticky Tool Grouping, Zen/Go, and Microcents

The SaaS inference gateway, tool execution engine, and billing subsystems incorporate domain-specific financial and routing concepts.

- **Sticky Tool Grouping**: Grouping tool execution calls or maintaining execution affinity so that related tool chains remain co-located on the same worker or runtime context, minimizing serialization overhead.
- **Zen / Go**: Product tiers and inference gateway modes. Zen supports full features and provider-guided frontier models with Bring-Your-Own-Key (BYOK) or managed keys. Go provides lightweight, optimized, scaled tiers targeting enhanced usage patterns.
  - *Code*: Request handler routing by tier in [packages/protocol/openapi.json:1-50]().
- **Sticky Provider**: A session-aware provider affinity tracker that routes consecutive session requests consistently to the same API provider instance, preserving cache hit ratio and minimizing cold starts.
- **Microcents**: Fine-grained integer units for fractional currency computations, with 100,000,000 microcents per USD dollar, facilitating accurate token cost accounting at scale.
  - *Code*: `Money` in [packages/core/test/session-create.test.ts:7-7]().

```mermaid
graph TD
  "APIEvent" -->|"parses"| "ZenData.list"
  "ZenData.list" -->|"controls routing with"| "StickyProviderTracker"
  "StickyProviderTracker" -->|"uses for accounting"| "Money"
```

Sources: [packages/protocol/openapi.json:1-50](), [packages/core/test/session-create.test.ts:7-7]()

---

## 4. Core Architecture & Runtime Components

- **CodeMode**: A sandboxed JavaScript interpreter environment implemented inside `packages/codemode` that permits safe programmatic script execution. It offers a filtering standard library plus dynamic runtime schema generation for embedded tool runtimes.
  - *Code Location*: `CodeMode` runtime integration in [packages/core/test/session-create.test.ts:28-30]().
- **ACP (Agent Client Protocol)**: A JSON-RPC over stdio protocol implemented in the CLI and IDE integrations including the Zed editor. It manages multi-turn session state, access permissions, agent catalogs, and serves as the basis for IDE-native LLM interaction.
  - *Code Location*: `packages/cli/src/acp`.
- **Leader Key**: A dedicated modifier key mechanism in the TUI keymap system enabling chorded shortcut sequences for efficient terminal navigation and command invocation.
  - *Found in*: `packages/tui` keybinding system and theme context.
- **FOD / node_modules hash**: Fixed-Output Derivation (FOD) hashes computed for the `node_modules` dependency tree. Used in the Nix build system and containerization to guarantee deterministic and reproducible dependency trees for builds, desktop app packaging, and offline caching.
  - *Config files*: `flake.nix`, `nix/hashes.json`, [bun.lock:1-28]().

```mermaid
graph TD
  "ClientPrompt" -->|"executes skill identified by"| "SkillInstructions"
  "SkillInstructions" -->|"loads markdown definitions into"| "QuestionTool"
  "QuestionTool" -->|"runs scripts inside"| "CodeModeEngine"
```

Sources: [packages/core/test/session-create.test.ts:28-30](), [packages/core/test/session-create.test.ts:9-9](), [bun.lock:1-28]()

---

## 5. Extensibility, Models & Ecosystem Terms

- **Catalog**: Centralized registry and metadata catalog for models and providers. It defines capabilities, pricing, variants, and provider policies for client-side resolution.
- **Variant**: Specific model variants or aliases defining behaviors such as reasoning effort, prompt styles, or experimental capabilities.
- **Skills**: Modular, markdown-defined semantic extensions (`SKILL.md` files) that expand agent behavior and intent handling in sessions. Skills are dynamically discovered and integrated into session agents.
  - *Types*: `Skill` schema in [packages/core/test/session-create.test.ts:9-9]().
- **Subagent**: Child agent tasks spawned within a session with isolated lifetimes, permissions, and capabilities for delegation of complex or multi-step user requests.
- **Patchmark**: A markdown parser used for rendering session content, particularly for displaying diffs, code highlighting, and structured patches.
- **GUI Plugins**: Extensible UI components loaded into the graphical client (`packages/app`) via `packages/gui-plugins` to provide additional functionality, such as browser automation, terminal integration, review panels, or artifact views.
  - *Code Location*: `packages/gui-plugins`.
- **Process Daemon**: A robust background service (implemented in Rust in `packages/process-daemon` and integrated via core persistent-pty bindings) providing persistent PTY and process supervision across client disconnects and desktop sidecar restarts.
- **DataSyncWorkflow**: A Cloudflare Workflow defined across `packages/data` and supporting workers that orchestrates usage aggregates read from R2 SQL and synchronized to downstream data warehouses like PlanetScale on automated schedules.

---

## Natural Language to Code Entity Mapping Diagrams

### Diagram 1: Core Runtime & Protocol Entities
```mermaid
graph TD
  subgraph Natural_Language_Space
    UserInput["User Input"]
    ReceivedEvent["Durable Event"]
    Interpreter["CodeMode Interpreter"]
    CLIProtocol["ACP Protocol"]
    KeyBinding["Leader Key"]
  end

  subgraph Code_Entity_Space
    SessionInbox["SessionInbox (packages/core/src/session/inbox.ts)"]
    SessionEvent["SessionEvent (packages/core/src/session/event.ts)"]
    CodeModeInstructionsClass["SessionStore (packages/core/test/session-create.test.ts)"]
    ACPSDK["ACP Integration (packages/cli/src/acp)"]
    LeaderKeyModel["Leader Key (packages/tui)"]
  end

  UserInput --> SessionInbox
  ReceivedEvent --> SessionEvent
  Interpreter --> CodeModeInstructionsClass
  CLIProtocol --> ACPSDK
  KeyBinding --> LeaderKeyModel
```

Sources: [packages/core/src/session/projector.ts:1-30](), [packages/core/test/session-create.test.ts:7-31]()

### Diagram 2: Gateway, Ecosystem & Infrastructure Entities
```mermaid
graph TD
  subgraph Natural_Language_Space
    InferenceProvider["Zen / Go Inference"]
    BillingUnits["Microcents"]
    SkillExtension["Skill (SKILL.md)"]
    AgentExtension["Subagent"]
    GUICustomization["GUI Plugins"]
    DependencyManagement["FOD / node_modules hash"]
    ModelRegistry["Catalog"]
    ProcessDaemonTerm["Process Daemon"]
    SyncWorkflowTerm["DataSyncWorkflow"]
  end

  subgraph Code_Entity_Space
    ZenHandler["Zen Gateway Handler (packages/protocol/openapi.json)"]
    MoneyType["Money (packages/core/test/session-create.test.ts)"]
    SkillInstructionsClass["Skill (packages/core/test/session-create.test.ts)"]
    QuestionToolClass["SessionExecution (packages/core/test/session-create.test.ts)"]
    GUIPackage["GUI Plugins (packages/gui-plugins)"]
    BunLockfile["bun.lock"]
    CatalogDependency["Catalog Service"]
    ProcessDaemonPkg["packages/process-daemon"]
    DataSyncPkg["packages/data"]
  end

  InferenceProvider --> ZenHandler
  ZenHandler --> MoneyType
  BillingUnits --> MoneyType
  SkillExtension --> SkillInstructionsClass
  AgentExtension --> QuestionToolClass
  GUICustomization --> GUIPackage
  DependencyManagement --> BunLockfile
  ModelRegistry --> CatalogDependency
  ProcessDaemonTerm --> ProcessDaemonPkg
  SyncWorkflowTerm --> DataSyncPkg
```

Sources: [packages/core/test/session-create.test.ts:7-31](), [packages/protocol/openapi.json:1-50](), [bun.lock:1-28]()

---

## Session Data Flow Diagram

```mermaid
graph TD
  UserInput["User Input (unpromoted)"] --> Inbox["Session Inbox (durable queue)"]
  SyntheticMsgs["Synthetic Messages / Controls"] --> Inbox
  Inbox --> Projector["Session Projector (event handler)"]
  Projector --> EventBus["SessionEvent Bus (durable events)"]
  EventBus --> EventLog["Event Log / DB Persistence"]
  Projector --> StateTables["SessionTable, SessionMessageTable"]
  StateTables --> ContextWindow["Context Window for LLM"]
  ContextWindow -->|compaction triggers| Compactor["Session Compaction Engine"]
  Compactor --> Inbox["adds summary / native compaction tasks to inbox"]
```

Sources: [packages/core/src/session/projector.ts:1-30](), [packages/client/src/promise/generated/types.ts:24-24](), [packages/core/test/session-create.test.ts:31-31]()

---

This glossary page connects OpenCode domain terms with the underlying code implementations to aid contributors and developers in understanding system design and codebase structure. It is continually updated as the repository evolves to maintain accuracy and coverage.
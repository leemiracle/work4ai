<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 3 Runtime and Agent Modules · fetched 2026-12-14 -->

# Runtime and Agent Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/local-runtime-v2/src/application/session/process-local-application.ts](packages/local-runtime-v2/src/application/session/process-local-application.ts)
- [packages/local-runtime-v2/src/application/session/runtime-session-composition.ts](packages/local-runtime-v2/src/application/session/runtime-session-composition.ts)
- [packages/local-runtime-v2/src/application/session/session-title-policy.test.ts](packages/local-runtime-v2/src/application/session/session-title-policy.test.ts)
- [packages/local-runtime-v2/src/application/session/session-title-policy.ts](packages/local-runtime-v2/src/application/session/session-title-policy.ts)
- [packages/local-runtime-v2/src/local/cli-service.ts](packages/local-runtime-v2/src/local/cli-service.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.test.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.test.ts)
- [packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.ts](packages/local-runtime-v2/src/service/model-system/catalog/model-favorites.ts)
- [packages/local-runtime-v2/src/service/model-system/index.ts](packages/local-runtime-v2/src/service/model-system/index.ts)
- [packages/local-runtime-v2/src/service/session-system/sessions/lifecycle/record-service.ts](packages/local-runtime-v2/src/service/session-system/sessions/lifecycle/record-service.ts)
- [packages/local-runtime-v2/src/services.test.ts](packages/local-runtime-v2/src/services.test.ts)
- [packages/local-runtime-v2/src/services.ts](packages/local-runtime-v2/src/services.ts)
- [packages/tui/src/runtime/adapter.ts](packages/tui/src/runtime/adapter.ts)
- [packages/tui/src/runtime/adapters/product-access.ts](packages/tui/src/runtime/adapters/product-access.ts)
- [packages/tui/src/runtime/port.ts](packages/tui/src/runtime/port.ts)

</details>



This page provides a high-level overview of the host runtime layers within the MiniMax codebase, covering `local-runtime`, `local-runtime-v2`, `agent-runtime`, `agent-modules`, and `agent-tools`. It describes how a session flows through these runtime abstractions and links to detailed child pages for each subsystem.

The core agent logic remains decoupled from direct I/O, relying on host runtime layers to manage persistence, process spawning, SQLite databases, and communication channels.

## Runtime Layer Overview

The execution environment separates user interface adapters from product logic and core execution engines. Requests initiated by user interfaces or headless runners flow through `CliService` into local application services [packages/local-runtime-v2/src/local/cli-service.ts:154-177](), which coordinate turn execution, state persistence, and model resolution.

Title: "Runtime Request Flow to Local Services"
```mermaid
graph TD
    UI["TUI or ACP Adapters"] --> CliSvc["CliService\npackages/local-runtime-v2/src/local/cli-service.ts"]
    CliSvc --> AppLayer["createProcessLocalApplication\npackages/local-runtime-v2/src/application/session/process-local-application.ts"]
    AppLayer --> ServiceLayer["Runtime Services"]
    ServiceLayer --> HostFac["Host Facilities (local-runtime)"]
    ServiceLayer --> AgentMods["Agent Modules & Tools"]
    AgentMods --> TurnRunner["Pi Turn Runner"]
```
Sources: [packages/local-runtime-v2/src/local/cli-service.ts:154-177](), [packages/local-runtime-v2/src/application/session/process-local-application.ts:63-67]()

---

## 3.1 Local Runtime V2 (Product Entry Point)

`packages/local-runtime-v2` serves as the modern product entry point, housing the application, service, local, and infrastructure layers. It manages sessions, conversation queues, model selection catalogs, and automatic context compaction.

For details, see [Local Runtime V2 (Product Entry Point)](#3.1).

### Session Routing and Service Initialization (Code Entity Space)
Title: "Session Routing and Composition"
```mermaid
graph TD
    Host["createLocalRuntimeHostV2"] --> App["createProcessLocalApplication\npackages/local-runtime-v2/src/application/session/process-local-application.ts"]
    App --> Cli["CliService\npackages/local-runtime-v2/src/local/cli-service.ts"]
    Cli --> Q["Query & Lifecycle Handlers"]
```
Sources: [packages/local-runtime-v2/src/application/session/process-local-application.ts:63-67](), [packages/local-runtime-v2/src/local/cli-service.ts:154-177]()

---

## 3.2 Legacy Local Runtime and Host Facilities

`packages/local-runtime` provides reusable host facilities including database initialization, file system helpers, skill seeding, memory stores, and task binding utilities. Modern workflows rely on compatibility shims to bridge older host calls into the V2 architecture.

For details, see [Legacy Local Runtime and Host Facilities](#3.2).

Sources: [packages/local-runtime-v2/src/services.ts:1-12]()

---

## 3.3 Agent Modules

`packages/agent-modules` contains discrete feature modules that enhance agent capabilities, including permission enforcement, context managers, background task execution, cron schedulers, goal evaluation, MCP integrations, plugin hooks, runaway guards, and conversation contracts.

For details, see [Agent Modules](#3.3).

Sources: [packages/local-runtime-v2/src/services.ts:20-47]()

---

## 3.4 Agent Tools and Extensions

`packages/agent-tools` delivers cloud utilities, desktop control bindings, MCP discovery tools, and plugin extensions. The component brokering short-lived tokens secures subprocess communication across tool boundaries.

For details, see [Agent Tools and Extensions](#3.4).

Sources: [packages/local-runtime-v2/src/services.ts:1-11]()

---

## 3.5 Sandbox and Browser Execution

Execution isolation is handled by a fork of `third_party/sandbox-runtime` combined with native integrity verification and platform-specific seatbelt backends. Browser automation capabilities are driven via `packages/browser-core`.

For details, see [Sandbox and Browser Execution](#3.5).

### Turn Assembly and Agent Configuration (Code Entity Space)
Title: "Turn Assembly and Composition Flow"
```mermaid
graph TD
    Comp["createProductionSessionComposition\npackages/local-runtime-v2/src/application/session/runtime-session-composition.ts"] --> Prod["createRuntimeAgentProduct"]
    Prod --> Sandbox["Browser & Sandbox Capabilities"]
    Sandbox --> Runner["Pi Turn Runner"]
```
Sources: [packages/local-runtime-v2/src/application/session/runtime-session-composition.ts:123-125](), [packages/local-runtime-v2/src/services.ts:44-177]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 2 Core Runtime (packages/core) · fetched 2026-11-19 -->

# Core Runtime (packages/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config.ts](packages/core/src/config.ts)
- [packages/core/src/config/normalize.ts](packages/core/src/config/normalize.ts)
- [packages/core/src/config/plugin/agent.ts](packages/core/src/config/plugin/agent.ts)
- [packages/core/src/config/plugin/command.ts](packages/core/src/config/plugin/command.ts)
- [packages/core/src/config/plugin/compaction.ts](packages/core/src/config/plugin/compaction.ts)
- [packages/core/src/config/plugin/reference.ts](packages/core/src/config/plugin/reference.ts)
- [packages/core/src/config/plugin/skill.ts](packages/core/src/config/plugin/skill.ts)
- [packages/core/src/flag.ts](packages/core/src/flag.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/src/v1/config/migrate.ts](packages/core/src/v1/config/migrate.ts)
- [packages/core/src/v1/config/provider.ts](packages/core/src/v1/config/provider.ts)
- [packages/core/src/wellknown.ts](packages/core/src/wellknown.ts)
- [packages/core/src/wellknown/plugin.ts](packages/core/src/wellknown/plugin.ts)
- [packages/core/test/config/agent.test.ts](packages/core/test/config/agent.test.ts)
- [packages/core/test/config/command.test.ts](packages/core/test/config/command.test.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/config/config.test.ts](packages/core/test/config/config.test.ts)
- [packages/core/test/config/normalization.test.ts](packages/core/test/config/normalization.test.ts)
- [packages/core/test/config/reload.test.ts](packages/core/test/config/reload.test.ts)
- [packages/core/test/config/skill.test.ts](packages/core/test/config/skill.test.ts)
- [packages/core/test/fixture/config-nodes.ts](packages/core/test/fixture/config-nodes.ts)
- [packages/core/test/flag.test.ts](packages/core/test/flag.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/core/test/wellknown.test.ts](packages/core/test/wellknown.test.ts)
- [packages/schema/src/config/agent.ts](packages/schema/src/config/agent.ts)
- [packages/schema/src/config/experimental.ts](packages/schema/src/config/experimental.ts)
- [packages/schema/src/config/flag.ts](packages/schema/src/config/flag.ts)
- [packages/schema/src/config/formatter.ts](packages/schema/src/config/formatter.ts)
- [packages/schema/src/config/lsp.ts](packages/schema/src/config/lsp.ts)

</details>



The Core Runtime (`packages/core`) is the foundational Effect-based engine powering OpenCode sessions, tool executions, AI provider integrations, configuration loading, and persistence [packages/core/package.json:1-139](). Built on top of the Effect concurrency and service model, it orchestrates lifecycle management across independent location contexts, supervising plugins [packages/core/src/plugin/supervisor.ts:124-162](), managing filesystem watchers, and coordinating the LLM execution loop [packages/core/src/session/runner/llm.ts:43-61]().

This page provides a high-level overview of the core runtime subsystems. For deep technical details, follow the links to the individual child pages below.

---

## Architecture & Service Layering

The core runtime uses Effect services and layers (`LayerNode`, `LayerMap`) to instantiate and supervise domain services [packages/core/src/plugin/internal.ts:108-158](). Services such as `Session.Service`, `Tool.Service`, `Config.Service`, and `Plugin.Service` are scoped within instance boundaries or globally shared depending on their lifecycle requirements [packages/core/src/config.ts:73-82]().

### Core Runtime Service Dependency Diagram

```mermaid
graph TB
    subgraph LocationServiceMap["Location Service Map"]
        LocationSvc["Location.Service<br/>(packages/core/src/location.ts)"]
        InstanceLayer["Instance.layer<br/>(packages/core/src/instance.ts)"]
    end

    subgraph CoreServices["Core Service Graph"]
        ConfigSvc["Config.Service<br/>(packages/core/src/config.ts)"]
        PluginSvc["Plugin.Service<br/>(packages/core/src/plugin.ts)"]
        SessionSvc["Session.Service<br/>(packages/core/src/session.ts)"]
        ToolSvc["Tool.Service<br/>(packages/core/src/tool.ts)"]
        DbSvc["Database.Service<br/>(packages/core/src/database/database.ts)"]
    end

    LocationServiceMap --> InstanceLayer
    InstanceLayer --> ConfigSvc
    ConfigSvc --> PluginSvc
    PluginSvc --> SessionSvc
    SessionSvc --> ToolSvc
    SessionSvc --> DbSvc
```

Sources: [packages/core/src/plugin/internal.ts:108-158](), [packages/core/src/config.ts:73-82]()

---

## Subsystem Overview

### 2.1. Session Model & Event Sourcing
Session management governs conversational state, message history, and durable event logs [packages/core/src/session/runner/llm.ts:63-80](). It handles project context, inbox queues, projectors, message updaters, and session forking or reverting.
- For details on the session lifecycle, durable events, and store mechanics, see [Session Model & Event Sourcing](#2.1).
- For details on the step loop and LLM execution, see [Session Runner & LLM Execution Loop](#2.1.1).
- For details on context assembly and compaction, see [Compaction & Context Management](#2.1.2).

Sources: [packages/core/src/session/runner/llm.ts:43-80]()

### 2.2. Configuration System
The configuration engine handles schema-driven validation, loading, environment variable overrides (`ConfigVariable.substitute`), normalization, v1 migration rules, and well-known path resolution for project and global settings [packages/core/src/config.ts:119-145](), [packages/core/src/v1/config/migrate.ts:113-139](). It supports substitutions for environment variables (`{env:VAR}`) and file contents (`{file:path}`) within configuration files.
- For details, see [Configuration System](#2.2).

Sources: [packages/core/src/config.ts:119-145](), [packages/core/src/v1/config/migrate.ts:113-139]()

### 2.3. Tool System & Permissions
Tools provide capabilities like reading, writing, editing, file patching, searching (`grep`, `glob`), shell execution, web fetching, search, subagents, and skills [packages/core/test/session-runner.test.ts:61-67](). Permissions evaluate tool safety and enforce user confirmations.
- For details, see [Tool System & Permissions](#2.3).

Sources: [packages/core/test/session-runner.test.ts:61-67]()

### 2.4. Agents, Skills & Commands
Agents define AI personas and execution modes (such as plan mode) [packages/core/src/config/plugin/agent.ts:75-108](). Skills discovery parses `SKILL.md` bundles, and command registries map user slash commands and subagent jobs.
- For details, see [Agents, Skills & Commands](#2.4).

Sources: [packages/core/src/config/plugin/agent.ts:75-108]()

### 2.5. Plugin System
The plugin supervisor and host manage internal registries, local plugin loading, npm package integration, and effect/promise APIs with robust supervisor reload strategies [packages/core/src/plugin/supervisor.ts:19-122](), [packages/core/src/plugin/internal.ts:108-158]().
- For details, see [Plugin System](#2.5).

Sources: [packages/core/src/plugin/supervisor.ts:19-122](), [packages/core/src/plugin/internal.ts:108-158]()

### 2.6. MCP Integration
Model Context Protocol (MCP) clients support external tool servers, OAuth authentication flows, MCP-backed web search, and interactive TUI dialogs [packages/core/src/v1/config/migrate.ts:84-111]().
- For details, see [MCP Integration](#2.6).

Sources: [packages/core/src/v1/config/migrate.ts:84-111]()

### 2.7. Filesystem, Search & Projects
The filesystem service manages file operations, ripgrep binary integration, watchers, and workspace/project location resolution [packages/core/src/config.ts:123-130]().
- For details, see [Filesystem, Search & Projects](#2.7).

Sources: [packages/core/src/config.ts:123-130]()

### 2.8. Persistence: Database & Migrations
Persistence is driven by SQLite (supporting Bun, Node, and Workerd drivers) via `drizzle-orm`, with schema migrations, v1 data migration handlers, and KV store utilities [packages/core/package.json:33-76]().
- For details, see [Persistence: Database & Migrations](#2.8).

Sources: [packages/core/package.json:33-76]()

### 2.9. CodeMode Interpreter
The CodeMode package provides a sandboxed JavaScript interpreter with custom stdlib and dynamic tool schema generation for programmatic agent execution [packages/core/test/session-runner.test.ts:104-106]().
- For details, see [CodeMode Interpreter](#2.9).

Sources: [packages/core/test/session-runner.test.ts:104-106]()

---

## Bridging Natural Language Space & Code Entities

The following diagrams associate natural language operations with their corresponding core runtime entities and files.

### Natural Language to Core Runtime Execution

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    UserSession[""Start new session & execute turn""]
    UserPlugin[""Reload local plugin on file change""]
    UserConfig[""Load workspace configuration""]
  end

  subgraph CodeEntitySpace
    SessionDrain["SessionRunnerLLM.drain<br/>(packages/core/src/session/runner/llm.ts)"]
    PluginSupervisor["PluginSupervisor<br/>(packages/core/src/plugin/supervisor.ts)"]
    ConfigSvc["Config.Service<br/>(packages/core/src/config.ts)"]
  end

  UserSession --> SessionDrain
  UserPlugin --> PluginSupervisor
  UserConfig --> ConfigSvc
```

Sources: [packages/core/src/session/runner/llm.ts:63-75](), [packages/core/src/config.ts:33-36]()

### Natural Language to Advanced Compaction & Tools

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    UserCompact[""Compact session context overflow""]
    UserTool[""Execute tool with permission check""]
  end

  subgraph CodeEntitySpace
    SessionCompaction["SessionCompaction.compact<br/>(packages/core/src/session/compaction.ts)"]
    ModelRequest["SessionModelRequest.Prepared<br/>(packages/core/src/session/model-request.ts)"]
  end

  UserCompact --> SessionCompaction
  UserTool --> ModelRequest
```

Sources: [packages/core/src/session/compaction.ts:71-73](), [packages/core/src/session/model-request.ts:70-79]()

---


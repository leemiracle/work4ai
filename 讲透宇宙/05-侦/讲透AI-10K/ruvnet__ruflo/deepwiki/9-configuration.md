<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 9 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/helpers/statusline.cjs](.claude/helpers/statusline.cjs)
- [.claude/settings.json](.claude/settings.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ruflo/package.json](ruflo/package.json)
- [scripts/smoke-statusline-generator-delegation.mjs](scripts/smoke-statusline-generator-delegation.mjs)
- [v3/@claude-flow/cli/.claude/helpers/.helpers-version](v3/@claude-flow/cli/.claude/helpers/.helpers-version)
- [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json](v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json)
- [v3/@claude-flow/cli/.claude/helpers/statusline.cjs](v3/@claude-flow/cli/.claude/helpers/statusline.cjs)
- [v3/@claude-flow/cli/__tests__/funnel.test.ts](v3/@claude-flow/cli/__tests__/funnel.test.ts)
- [v3/@claude-flow/cli/__tests__/helper-cli-resolution-trust.test.ts](v3/@claude-flow/cli/__tests__/helper-cli-resolution-trust.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-bridge-agentdb-lock.test.ts](v3/@claude-flow/cli/__tests__/memory-bridge-agentdb-lock.test.ts)
- [v3/@claude-flow/cli/__tests__/statusline-cost-display.test.ts](v3/@claude-flow/cli/__tests__/statusline-cost-display.test.ts)
- [v3/@claude-flow/cli/catalog-manifest.json](v3/@claude-flow/cli/catalog-manifest.json)
- [v3/@claude-flow/cli/package.json](v3/@claude-flow/cli/package.json)
- [v3/@claude-flow/cli/src/init/settings-generator.ts](v3/@claude-flow/cli/src/init/settings-generator.ts)
- [v3/@claude-flow/cli/src/init/statusline-generator.ts](v3/@claude-flow/cli/src/init/statusline-generator.ts)
- [v3/@claude-flow/memory/package.json](v3/@claude-flow/memory/package.json)
- [v3/@claude-flow/memory/src/agentdb-lock-guard.test.ts](v3/@claude-flow/memory/src/agentdb-lock-guard.test.ts)
- [v3/@claude-flow/memory/src/agentdb-lock-guard.ts](v3/@claude-flow/memory/src/agentdb-lock-guard.ts)
- [v3/package-lock.json](v3/package-lock.json)
- [v3/pnpm-lock.yaml](v3/pnpm-lock.yaml)

</details>



This page is the primary reference for all configuration surfaces in Ruflo: files written to disk, environment variables, and runtime data files. It describes where each piece of configuration lives, what subsystem reads it, and what values are accepted.

Ruflo's configuration comprises several key files and environment variables, each governing different aspects of the system including hooks, permissions, multi-agent teams, memory backends, and daemon workers.

For granular details, see the linked child pages:
- [settings.json](#9.1) — Complete reference for `.claude/settings.json`, including environment variables, hooks configuration, permissions, memory settings, Agent Teams, and the settings risk scanner.
- [CLAUDE.md](#9.2) — Explanation of CLAUDE.md templates (minimal, standard, full, security, performance, solo), behavioral rules, file organization, and swarm protocols.
- [Config Management and Precedence](#9.3) — Documentation of the `config` command, config file manager, project vs user vs default isolation, write rollback, and environment variable precedence.

---

## Configuration Surfaces Overview

The diagram below maps each configuration file to the subsystems that read it, bridging the gap between natural language requirements and the code entities that enforce them.

```mermaid
graph LR
    subgraph "Files_on_Disk" ["Files on Disk"]
        S[".claude/settings.json"]
        CM["CLAUDE.md"]
        MCP[".mcp.json"]
        ENV[".env (never committed)"]
        PKG["package.json"]
    end

    subgraph "Runtime_Data" ["Runtime Data (.claude-flow/)"]
        GS[".claude-flow/routing-outcomes.json"]
        RC[".claude-flow/memory-package.json"]
        DB[".swarm/memory.db"]
        ADB[".swarm/agentdb-memory.db"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        CC["Claude Code (hooks, permissions, env)"]
        HH["hook-handler.cjs"]
        AMH["auto-memory-hook.mjs"]
        MB["memory-bridge.ts"]
        SG["settings-generator.ts"]
        MG["mcp-generator.ts"]
    end

    S --> CC
    S --> HH
    CM --> CC
    ENV --> CC
    S --> AMH
    PKG --> SG
    S --> MG
    DB --> MB
    ADB --> MB
    GS --> HH
    RC --> AMH
```

This mapping shows how `.claude/settings.json` drives environment variables, permissions, and hooks executed by Claude Code and `hook-handler.cjs`. The CLAUDE.md file informs behavioral and swarm protocols. The runtime data files maintain state for memory persistence and agent coordination.

Sources:  
[.claude/settings.json:1-160](), [v3/@claude-flow/cli/src/init/settings-generator.ts:12-169](), [v3/@claude-flow/cli/src/memory/memory-bridge.ts:132-136](), [v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts:193-193]()

---

## Configuration Files

### `.claude/settings.json`

The core runtime configuration file read by Claude Code at startup. It governs session environment variables, permissions, hooks, attribution, and Ruflo-specific advanced settings in the `claudeFlow` block.

The file includes these principal top-level keys:

| Key            | Type   | Purpose                                                                                       |
|----------------|--------|-----------------------------------------------------------------------------------------------|
| `env`          | object | Environment variables injected into the session, such as feature toggles                      |
| `permissions`  | object | Lists of `allow` and `deny` rules controlling tool execution and file access                  |
| `hooks`        | object | Hook event definitions mapping events like `SessionStart` or `PreToolUse` to commands        |
| `attribution`  | object | Opt-in commit/PR attribution strings utilizing a no-reply bot email                           |
| `claudeFlow`   | object | Advanced Ruflo settings for agent teams, swarm topology, memory backend, daemon workers, etc. |

Key hook event command handlers are scripts under `.claude/helpers/` such as `hook-handler.cjs` and `auto-memory-hook.mjs`, invoked with arguments like `session-restore`, `route`, `post-edit` [v3/@claude-flow/cli/src/init/settings-generator.ts:180-195]() and [.claude/settings.json:44-159]().

The `permissions.allow` includes common safe command prefixes like `Bash(git status)`, `mcp__claude-flow__*` for MCP tool access, while `deny` blocks dangerous patterns such as `Read(./.env)` or `Bash(rm -rf /)` [.claude/settings.json:11-42]().

The Ruflo core features enabled by default include multi-agent coordination (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`), version 3 engine (`CLAUDE_FLOW_V3_ENABLED`), and hook execution (`CLAUDE_FLOW_HOOKS_ENABLED`).

For details on settings schemas, risk scanning, and environment variables, see [settings.json](#9.1).

Sources:  
[.claude/settings.json:1-160](), [v3/@claude-flow/cli/src/init/settings-generator.ts:12-169]()

### `CLAUDE.md`

Placed at the project root, `CLAUDE.md` specifies high-level behavioral rules, file organization standards, swarm coordination protocols, and routing guidance for the agent orchestration.

Generated by the `claudemd-generator.ts` utility, it can adopt various templates: `minimal`, `standard`, `full`, `security`, `performance`, and `solo` [v3/@claude-flow/cli/src/init/claudemd-generator.ts:1-117]().

Highlights include:

- **Behavioral Rules:** Imperative constraints such as "NEVER create files unless absolutely necessary", forming ethical and operational guardrails.
- **Implementation Loop:** A 12-step workflow governing task breakdown, planning, execution, review, and context management.
- **Agent Communication:** Swarm messaging patterns emphasizing first-class `SendMessage` coordination and parallel task broadcasting.

This file guides agents how to behave and collaborate at a human-understandable level and is consumed by the Claude Code agent frameworks and swarm layers.

For detailed template syntax and generation processes, see [CLAUDE.md](#9.2).

Sources:  
[v3/@claude-flow/cli/src/init/claudemd-generator.ts:1-117]()

### `package.json` (Root and Monorepo Packages)

The root `package.json` defines the monorepo workspace and core dependencies. Individual packages—especially `v3/@claude-flow/cli`—export modules for CLI commands, core functionalities, hooks, the intelligence layer, and more.

During initialization, the CLI version is dynamically resolved to ensure helper scripts (`.claude/helpers`) remain synchronized with the CLI binary to prevent version mismatches [v3/@claude-flow/cli/src/init/executor.ts:31-31]().

Sources:
[package.json:1-217](), [v3/@claude-flow/cli/package.json:1-187]()

---

## Environment Variables

Ruflo supports a number of environment variables recognized at runtime globally or injected via `.claude/settings.json`. These variables enable or toggle core features, define paths, and control integrations.

| Variable                        | Default                     | Description                                                                |
|---------------------------------|-----------------------------|----------------------------------------------------------------------------|
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` | `"1"`                 | Enables multi-agent team coordination features                            |
| `CLAUDE_FLOW_V3_ENABLED`        | `"true"`                    | Enables Ruflo’s v3 engine including SONA and HNSW capabilities            |
| `CLAUDE_FLOW_HOOKS_ENABLED`     | `"true"`                    | Enables the intelligent hooks framework                                   |
| `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` | `"1"`                   | Enables function hooks within Claude Code                                 |
| `CLAUDE_FLOW_MEMORY_PATH`       | `.swarm`                    | Root directory where memory databases are persisted                       |
| `CLAUDE_FLOW_DB_PATH`           | `memory.db`                 | Overrides the SQLite database file path for the memory backend            |
| `CLAUDE_FLOW_DISABLE_BRIDGE`   | `"0"`                        | Forces fallback to WASM `sql.js` memory implementation by disabling native |
| `RUFLO_MEMORY_SCAN_ON_WRITE`   | `"0"`                        | Enables memory injection scanning to gate potentially malicious payloads  |

These environment variables are typically set in `.claude/settings.json` under `env`, or can be exported in shell environments for CLI usage. For precedence audits and environment variable rules, see [Config Management and Precedence](#9.3).

Sources:  
[.claude/settings.json:4-9](), [v3/@claude-flow/cli/src/memory/memory-initializer.ts:106-162](), [v3/@claude-flow/cli/src/memory/memory-bridge.ts:52-58](), [v3/@claude-flow/cli/src/commands/memory.ts:159-160]()

---

## Hook Handler Configuration

Hooks in Ruflo respond to lifecycle events, routing, tool invocation, and session management. Each hook event maps to one or more command handlers defined in `.claude/settings.json` and executed by helper scripts.

These helpers live in `.claude/helpers/` such as:

- `hook-handler.cjs` — main cross-platform dispatcher for hooks
- `auto-memory-hook.mjs` — specialized memory sync and import/export
- Pre- and post-commit hooks, session managers, and statusline scripts

Sample hook event mappings:

| Hook Event       | Handler Command                                                    | Purpose                                  |
|------------------|-------------------------------------------------------------------|------------------------------------------|
| `SessionStart`   | `node .claude/helpers/hook-handler.cjs session-restore`           | Restores prior session context           |
| `UserPromptSubmit`| `node .claude/helpers/hook-handler.cjs route`                    | Routes user prompt tasks to agents       |
| `PreToolUse`     | `node .claude/helpers/hook-handler.cjs pre-bash`                  | Validates shell command safety            |
| `PostToolUse`    | `node .claude/helpers/hook-handler.cjs post-edit`                 | Records tool execution result for learning |
| `PreCompact`     | `node .claude/helpers/hook-handler.cjs compact-auto/man`          | Triggers infinite context compaction via ADR-051 |
| `Stop`           | `node .claude/helpers/auto-memory-hook.mjs sync`                  | Synchronizes memory state on shutdown     |
| `SubagentStop`   | `node .claude/helpers/hook-handler.cjs post-task`                 | Cleans up and triggers training after tasks |

These handlers are carefully generated and injected by the initialization tools to be platform-aware and resilient [v3/@claude-flow/cli/src/init/settings-generator.ts:180-195](), [v3/@claude-flow/cli/.claude/helpers/hook-handler.cjs:1-146]().

Sources:
[.claude/settings.json:44-159](), [v3/@claude-flow/cli/src/init/settings-generator.ts:180-195]()

---

## `claudeFlow` Block in `.claude/settings.json`

The `claudeFlow` section in `settings.json` consolidates Ruflo-specific configurations for major subsystems such as agent teams, swarm orchestration, memory backends, neural components, daemon management, and security scanning.

```mermaid
graph TD
    CF["claudeFlow Configuration"]
    CF --> AT["agentTeams (Coordination)"]
    CF --> SW["swarm (Topology)"]
    CF --> ME["memory (Backends)"]
    CF --> DA["daemon (Workers)"]
    CF --> SEC["security (Scanning)"]

    AT --> |"teammateMode: auto"| AT_L["Multi-agent task management"]
    SW --> |"maxAgents: 15"| SW_L["Swarm orchestration scale"]
    ME --> |"backend: hybrid"| ME_L["Hybrid SQLite + AgentDB"]
    DA --> |"autoStart: false"| DA_L["Daemon worker opt-in"]
    SEC --> |"autoScan: true"| SEC_L["Continuous CVE and threat modeling"]
```

### Key Sub-blocks and Highlights

| Sub-block     | Notable Keys / Settings                               | Purpose                                          |
|---------------|-------------------------------------------------------|-------------------------------------------------|
| `agentTeams`  | `enabled`, `teammateMode`, `coordination`             | Controls multi-agent teams, task lists, mailbox, coordination behavior [.claude/settings.json:172-194]() |
| `swarm`       | `topology`, `maxAgents`                               | Defines swarm communication topology and size [.claude/settings.json:196-198]()                      |
| `memory`      | `backend` (e.g., hybrid), `enableHNSW`, `learningBridge`, `memoryGraph` | Configures multi-tier memory and vector search, learning bridge [.claude/settings.json:200-205]()    |
| `neural`      | `enabled`                                             | Toggles neural network models and training [.claude/settings.json:206-208]()                         |
| `daemon`      | `autoStart`, `workers`, `schedules`                   | Defines background worker processes and scheduling, opt-in to prevent unintended token use [.claude/settings.json:209-231]() |
| `learning`    | `enabled`, `autoTrain`, `patterns`, `retention`       | Controls pattern learning, automatic training, and retention periods [.claude/settings.json:232-236]() |
| `security`    | `autoScan`, `scanOnEdit`, `cveCheck`, `threatModel`   | Governs continuous security scanning and threat analysis [.claude/settings.json:252-256]()           |

This block is critical for Ruflo's internal orchestration of agents, memory persistence, neural intelligence, and background services.

Sources:  
[.claude/settings.json:165-257](), [v3/@claude-flow/cli/src/init/settings-generator.ts:79-166]()

---

## Bridging Natural Language Space to Code Entity Space: Ruflo Configuration to Code

```mermaid
graph TD
    NL["Natural Language Concept"]
    CE["Code Entity"]

    NL -->|reads| S_JSON["settings.json"]
    NL -->|governs| CLAUDE_MD["CLAUDE.md behavioral rules"]
    NL -->|uses| ENV_VARS["Environment Variables"]

    S_JSON -->|parsed by| ClaudeCode["Claude Code Core"]
    S_JSON -->|defines| Hooks["Hook Configs"]
    Hooks -->|executed by| HookHandler["hook-handler.cjs"]
    Hooks -->|memory sync| AutoMemoryHook["auto-memory-hook.mjs"]

    ENV_VARS -->|control| MemoryBackend["Memory Backend (SQLite/AgentDB)"]
    ENV_VARS -->|enable| NeuralModule["Neural Intelligence Module"]
    ENV_VARS -->|toggle| DaemonWorkers["Daemon Worker Manager"]

    CLAUDE_MD -->|guides| AgentSwarm["Agent Swarm Coordination"]
    AgentSwarm -->|implemented in| SwarmModule["Swarm Core Package"]

    HookHandler -->|invokes| Helpers["Helpers (.claude/helpers/)"]
```

This diagram clarifies how configuration files link to runtime components controlling Ruflo behavior, illustrating flows from user-facing config toward agents, hooks, and memory systems.

Sources:  
[.claude/settings.json:1-160](), [v3/@claude-flow/cli/src/init/settings-generator.ts:180-195](), [v3/@claude-flow/cli/.claude/helpers/hook-handler.cjs:1-146]()

---

## Summary

- Ruflo’s configuration is centered on `.claude/settings.json` for runtime settings, hooks, and permissions.
- Behavioral and coordination protocols are defined in project-level `CLAUDE.md`.
- Environment variables influence runtime behavior and service toggles.
- Hooks are managed by `hook-handler.cjs` and helpers, triggered on key lifecycle events such as session start/end or tool execution.
- The `claudeFlow` section in `settings.json` controls Ruflo’s major subsystems including multi-agent teams, swarm topology, memory backends, and daemon workers.
- Initialization tools generate and maintain these configuration files aware of platform differences, security concerns, and version compatibility.

For full detail on configuration specifics, files, and environment variable policies, please consult the child pages:
- [settings.json](#9.1)
- [CLAUDE.md](#9.2)
- [Config Management and Precedence](#9.3)

Sources:  
[.claude/settings.json:1-160](), [v3/@claude-flow/cli/src/init/settings-generator.ts:12-169](),  
[.claude/helpers/hook-handler.cjs:1-146](), [v3/@claude-flow/cli/src/init/claudemd-generator.ts:1-117](),  
[v3/@claude-flow/cli/src/memory/memory-bridge.ts:132-136](), [v3/@claude-flow/cli/src/memory/memory-initializer.ts:106-162]()

---


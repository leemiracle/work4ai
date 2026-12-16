<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)
- [.claude/skills/test-it-locally/references/devstack.md](.claude/skills/test-it-locally/references/devstack.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and core domain concepts used across the HumanLayer (`RIPTIDE`) monorepo. It serves as a technical reference linking high-level architectural ideas to their concrete implementations and code entities.

---

## Core Domain Concepts

### RIPTIDE
`RIPTIDE` is the internal codename for the current version of the HumanLayer monorepo architecture. It transitions the codebase from earlier single-binary designs into a decoupled Turborepo workspace comprising an oRPC/Hono API, an Electric SQL sync proxy, a Bun daemon host, and TanStack-powered web/native user interfaces.
* **Code Pointers**: [CLAUDE.md:13-16](), [README.md:3-15]()
* **Sources**: [CLAUDE.md:13-16](), [README.md:3-15]()

### RPI Workflow (Research-Plan-Implement)
The structured ticket-driven development workflow implemented via Claude plugin skills. It guides coding agents through distinct phases: research, design discussion, planning, worktree setup, implementation, and pull request description generation.
* **Code Pointers**: [CLAUDE.md:20](), [.agents/context-shards/auto-advance.md:3-4]()
* **Sources**: [CLAUDE.md:20](), [.agents/context-shards/auto-advance.md:3-4]()

### Auto-Advance
An automation engine that listens for completed RPI sessions reaching the `ready_for_input` state and automatically triggers the launch of the next logical session based on user settings and task configuration.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:1-12]()
* **Sources**: [.agents/context-shards/auto-advance.md:1-12]()

### Dedup Label
A uniqueness constraint check performed before launching an auto-advanced session. The engine checks whether an existing session with the target destination dedication label already exists to prevent duplicate session spawning.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:69-69]()
* **Sources**: [.agents/context-shards/auto-advance.md:69-69]()

### Worktree Timing
A task-level setting (`later`, `now`, or `never`) that dictates whether a plan phase flows through a deferred worktree setup session or routes directly to implementation.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:44-50]()
* **Sources**: [.agents/context-shards/auto-advance.md:44-50]()

### Artifact
Structured output (such as research notes, design docs, or plan files with YAML frontmatter) produced during specific RPI stages and attached to tasks or sessions.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:67-68]()
* **Sources**: [.agents/context-shards/auto-advance.md:67-68]()

### Context Shard
In-repo Markdown documentation files stored under `.agents/context-shards/` that capture subsystem architectures, design decisions, and state machine transitions for agents and developers.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:1-76]()
* **Sources**: [.agents/context-shards/auto-advance.md:1-76]()

---

## System & Architecture Jargon

### Electric Shape
A data query and synchronization construct provided by Electric SQL that streams Postgres database changes over HTTP shapes to client applications via authorization proxies.
* **Code Pointers**: [CLAUDE.md:16-17](), [README.md:14-14]()
* **Sources**: [CLAUDE.md:16-17](), [README.md:14-14]()

### oRPC Contract
Isomorphic TypeScript definitions located in `contracts/` that specify input/output schemas for API and daemon methods, from which OpenAPI-compatible routes are auto-generated.
* **Code Pointers**: [CLAUDE.md:23-24]()
* **Sources**: [CLAUDE.md:23-24]()

### Devstack
A local development stack manager that assigns isolated Docker containers, ports, database seed data, logs, and Caddy proxy routes to each git worktree in parallel.
* **Code Pointers**: [.claude/skills/test-it-locally/references/devstack.md:1-12](), [README.md:21-21]()
* **Sources**: [.claude/skills/test-it-locally/references/devstack.md:1-12](), [README.md:21-21]()

### Daemon Host
A background TypeScript process running on user machines via Bun that manages coding agent sub-processes (Claude Code, Codex, OpenCode, Pi) in response to database state changes synchronized through Electric SQL.
* **Code Pointers**: [CLAUDE.md:16-16](), [README.md:11-11]()
* **Sources**: [CLAUDE.md:16-16](), [README.md:11-11]()

### Session SDK
A family of shared packages (`session-sdk-*`) providing base session management, tool execution helpers, diff parsers, artifact renderers, and authentication utilities used across agents and plugins.
* **Code Pointers**: [README.md:22-22]()
* **Sources**: [README.md:22-22]()

### Oxlint Anti-Slop
Custom configuration and rule sets utilizing `oxlint` and `oxfmt` that enforce strict monorepo code quality gates, formatting, and lightweight error checking without emitting excessive warning output.
* **Code Pointers**: [CLAUDE.md:47-51]()
* **Sources**: [CLAUDE.md:47-51]()

---

## Architectural Mapping to Code Entities

The following diagrams bridge natural language concepts to their precise code entity implementations in the monorepo.

### Auto-Advance and Workflow Code Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SessionCompletion["SessionReadyForInput"]
        TaskWorktreeSetting["WorktreeTimingConfig"]
    end

    subgraph "Code_Entity_Space"
        CheckEngine["checkAutoAdvance(apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts)"]
        VisibilityLogic["getVisibleAutoAdvanceToggles(apps/riptide-ui/src/lib/workflow-auto-advance.ts)"]
        WidgetComponent["SidebarWidgetAutoAdvance(apps/riptide-ui/src/components/sidebar-widget/SidebarWidgetAutoAdvance.tsx)"]
    end

    SessionCompletion -->|Invokes| CheckEngine
    TaskWorktreeSetting -->|Resolves| VisibilityLogic
    VisibilityLogic -->|Renders| WidgetComponent
```
Sources: [.agents/context-shards/auto-advance.md:7-10]()

### Sync and Local Devstack Code Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DatabaseSync["PostgresToClientSync"]
        LocalEnvironment["PerWorktreeIsolation"]
    end

    subgraph "Code_Entity_Space"
        ElectricProxy["RiptideElectricProxy(apps/riptide-electric-proxy)"]
        DaemonManager["RiptideDaemon(apps/riptide-daemon)"]
        DevstackCli["DevstackRuntime(apps/devstack)"]
    end

    DatabaseSync -->|ProxiedBy| ElectricProxy
    ElectricProxy -->|Triggers| DaemonManager
    LocalEnvironment -->|ProvisionedBy| DevstackCli
```
Sources: [CLAUDE.md:16-17](), [README.md:14-21](), [.claude/skills/test-it-locally/references/devstack.md:1-12]()
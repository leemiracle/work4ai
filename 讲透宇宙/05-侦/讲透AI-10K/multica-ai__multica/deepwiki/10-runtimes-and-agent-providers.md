<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 10 Runtimes and Agent Providers · fetched 2026-11-19 -->

# Runtimes and Agent Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/daemon-runtimes.fr.mdx](apps/docs/content/docs/daemon-runtimes.fr.mdx)
- [apps/docs/content/docs/daemon-runtimes.ja.mdx](apps/docs/content/docs/daemon-runtimes.ja.mdx)
- [apps/docs/content/docs/daemon-runtimes.ko.mdx](apps/docs/content/docs/daemon-runtimes.ko.mdx)
- [apps/docs/content/docs/daemon-runtimes.mdx](apps/docs/content/docs/daemon-runtimes.mdx)
- [apps/docs/content/docs/daemon-runtimes.zh.mdx](apps/docs/content/docs/daemon-runtimes.zh.mdx)
- [packages/views/agents/create/choose-runtime-page.tsx](packages/views/agents/create/choose-runtime-page.tsx)
- [packages/views/agents/create/runtime-choice-list.test.tsx](packages/views/agents/create/runtime-choice-list.test.tsx)
- [packages/views/agents/create/runtime-choice-list.tsx](packages/views/agents/create/runtime-choice-list.tsx)
- [packages/views/runtimes/components/qoder-configuration.test.tsx](packages/views/runtimes/components/qoder-configuration.test.tsx)
- [packages/views/runtimes/components/runtimes-page.test.tsx](packages/views/runtimes/components/runtimes-page.test.tsx)
- [server/cmd/qoder-runtime/README.md](server/cmd/qoder-runtime/README.md)
- [server/internal/handler/runtime.go](server/internal/handler/runtime.go)
- [server/internal/handler/runtime_test.go](server/internal/handler/runtime_test.go)
- [server/internal/service/builtin_skills/multica-platform/references/runtimes.md](server/internal/service/builtin_skills/multica-platform/references/runtimes.md)
- [server/pkg/db/generated/runtime.sql.go](server/pkg/db/generated/runtime.sql.go)
- [server/pkg/db/generated/runtime_usage.sql.go](server/pkg/db/generated/runtime_usage.sql.go)
- [server/pkg/db/queries/runtime.sql](server/pkg/db/queries/runtime.sql)
- [server/pkg/db/queries/runtime_usage.sql](server/pkg/db/queries/runtime_usage.sql)

</details>



This section documents the **Runtime** system and provider abstraction layer, which bridges the gap between the Multica server and the local or cloud execution environments where AI agents operate. A Runtime represents a specific agent CLI installation (e.g., Claude Code, Codex, OpenClaw, Qoder, etc.) running on a user's machine via the Multica Daemon or managed via cloud bridges.

For detailed information on frontend UI components, see [Runtime Management UI](#10.1). For implementation details on individual coding agent clients, protocols, and backends, see [Agent Provider Implementations](#10.2).

---

## Overview

The Runtime system is built on a provider abstraction layer that allows Multica to support a wide variety of agent CLIs with a unified interface. Each runtime is registered in the `agent_runtime` table and associated with a workspace and a specific device (daemon) or profile [server/pkg/db/queries/runtime.sql:1-150](). 

### High-Level Architecture & Code Mapping

The following diagram bridges natural language concepts to concrete code entities in the backend and daemon architecture:

**Runtime Architecture to Code Entities**
```mermaid
graph TD
    subgraph "Server_API_Space [server/internal/handler/]"
        H["Handler [server/internal/handler/runtime.go:1-85]"] --> Q["Queries [server/pkg/db/queries/runtime.sql:1-150]"]
        Q --> DB[("PostgreSQL agent_runtime Table [server/pkg/db/generated/runtime.sql.go]")]
    end

    subgraph "Daemon_Execution_Space [server/internal/daemon/]"
        TS["TaskService [server/internal/service/task.go]"] --> B["agent.Backend Interface [server/pkg/agent/agent.go:17-23]"]
        
        subgraph "Concrete_Backends"
            B --- C1["claudeBackend [server/pkg/agent/claude.go]"]
            B --- C2["codexClient [server/pkg/agent/codex.go]"]
            B --- C3["codebuddyBackend [server/pkg/agent/codebuddy.go]"]
        end
    end

    subgraph "External_Process_Space"
        C1 --> P1["claude --output-format stream-json"]
        C2 --> P2["codex app-server --listen stdio://"]
        C3 --> P3["codebuddy run"]
    end
```
**Explanation:**
- API requests for runtimes are processed by `Handler` in `server/internal/handler/runtime.go` [server/internal/handler/runtime.go:1-85]().
- Database operations use sqlc-generated code from queries defined in `server/pkg/db/queries/runtime.sql` [server/pkg/db/queries/runtime.sql:1-150]().
- Task execution is delegated to the `agent.Backend` interface [server/pkg/agent/agent.go:17-23](), implemented by concrete providers like `claudeBackend` and `codexClient`.

Sources: [server/internal/handler/runtime.go:1-85](), [server/pkg/db/queries/runtime.sql:1-150](), [server/pkg/agent/agent.go:17-23]()

---

## The Runtime Entity and Database Model

A Runtime is tracked in the `agent_runtime` table. It maintains metadata about the agent's environment, status, provider type, ownership, and visibility [server/pkg/db/queries/runtime.sql:1-150]().

| Field           | Description                                                                                  |
|-----------------|----------------------------------------------------------------------------------------------|
| `id`            | Unique identifier of the runtime record                                                     |
| `workspace_id`  | Workspace to which the runtime belongs                                                      |
| `daemon_id`     | Identifier of the daemon/machine hosting the runtime                                        |
| `name`          | User-facing runtime name, automatically populated or customized                             |
| `custom_name`   | Optional user override for display name (MUL-4217)                                         |
| `runtime_mode`  | Mode string describing operational mode (`local`, etc.)                                    |
| `provider`      | Identifier of the runtime provider (e.g. `"claude"`, `"codex"`, `"qoder"`)                |
| `status`        | Current runtime health state (`online`, `offline`, etc.)                                  |
| `device_info`   | Technical details about the host device and tool version                                  |
| `owner_id`      | User ID who owns the runtime (for private runtimes)                                        |
| `visibility`    | `"private"` or `"public"` controlling access policy                                        |
| `profile_id`    | ID of a custom runtime profile, if any (MUL-3284)                                          |
| `last_seen_at`  | Timestamp of last runtime heartbeat seen                                                  |

### Usage and Analytics

The server aggregates daily and hourly runtime usage data derived from per-task reports captured by daemons and recorded in `task_usage` and `task_usage_hourly` [server/pkg/db/generated/runtime_usage.sql.go:56-175](). This powers usage dashboards and per-runtime token tracking accessible via `multica runtime usage <runtime-id>` [server/pkg/db/builtin_skills/multica-platform/references/runtimes.md:27-36]().

Sources: [server/internal/handler/runtime.go:88-164](), [server/pkg/db/queries/runtime.sql:1-150](), [server/pkg/db/generated/runtime_usage.sql.go:56-175]()

---

## Provider Abstraction Layer (`server/pkg/agent/`)

The core abstraction for executing AI tasks lives in the `agent` package. It defines the `Backend` interface that encapsulates the interaction with external coding agent CLIs [server/pkg/agent/agent.go:17-23]().

### Execution Flow and Code Mapping

The following diagram maps the execution sequence from task dispatch to backend invocation:

**Runtime Task Execution Flow**
```mermaid
sequenceDiagram
    participant TS as TaskService [server/internal/service/task.go]
    participant BE as agent.Backend [server/pkg/agent/agent.go:17-23]
    participant CB as claudeBackend [server/pkg/agent/claude.go:35-100]
    participant CLI as External CLI Process

    TS->>BE: Execute(ctx, prompt, ExecOptions)
    BE->>CB: invoke concrete backend implementation
    CB->>CLI: os/exec spawn (stream-json / JSON-RPC)
    CLI-->>CB: stdout stream & events
    CB-->>TS: stream Session messages & Result
```

Each backend manages process lifecycle, stream parsing (such as NDJSON or JSON-RPC over stdio), timeout handling, and graceful process termination (`SIGTERM` escalation to `SIGKILL`) [server/pkg/agent/claude.go:35-205](), [server/pkg/agent/codex.go:1-156]().

Sources: [server/pkg/agent/agent.go:17-23](), [server/pkg/agent/claude.go:35-205](), [server/pkg/agent/codex.go:1-156]()

---

## Runtime Management UI and Client Integration

The Multica frontend packages include comprehensive views for managing runtimes across web, desktop, and mobile clients:

- **RuntimesPage:** Renders machine-level grouping of connected daemons alongside cloud provider integrations (e.g., Qoder Cloud Agents, Claude Managed Agents) [packages/views/runtimes/components/runtimes-page.test.tsx:131-183]().
- **RuntimeDetail & Usage Charts:** Provides deep diagnostics, token consumption breakdown by model, cost calculations, and task activity heatmaps.
- **Local Skill Import & Association:** Allows associating specific agents with runtimes and importing local capabilities or custom runtime profiles [apps/docs/content/docs/daemon-runtimes.mdx:1-171]().

Sources: [packages/views/runtimes/components/runtimes-page.test.tsx:1-183](), [apps/docs/content/docs/daemon-runtimes.mdx:1-171]()

---

## Child Pages

- **[Runtime Management UI](#10.1)** — Detailed documentation on `RuntimesPage`, `RuntimeDetail`, usage charts, runtime machines grouping, remote/cloud connection dialogs, and runtime sweepers.
- **[Agent Provider Implementations](#10.2)** — In-depth technical coverage of `server/pkg/agent/`, `Backend` interface design, protocol handlers (`stream-json`, JSON-RPC), individual provider integrations, and redaction.

---

# Summary

The Runtimes and Agent Providers subsystem establishes a robust, decoupled architecture connecting Multica workspaces with heterogeneous local and cloud-based AI coding agents. Through clean database models (`agent_runtime`), rigorous backend abstractions (`agent.Backend`), and intuitive frontend management views, it ensures secure, scalable, and observable agent execution across distributed user hardware.

Sources:
- [server/internal/handler/runtime.go:1-164]()
- [server/pkg/db/queries/runtime.sql:1-150]()
- [server/pkg/agent/agent.go:1-23]()
- [server/pkg/agent/claude.go:1-205]()
- [packages/views/runtimes/components/runtimes-page.test.tsx:1-183]()
- [apps/docs/content/docs/daemon-runtimes.mdx:1-171]()

---


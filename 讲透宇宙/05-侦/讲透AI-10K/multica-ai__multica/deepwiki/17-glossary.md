<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/RELEASING.md](.github/RELEASING.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-smoke.yml](.github/workflows/desktop-smoke.yml)
- [.github/workflows/openclaw-config-smoke.yml](.github/workflows/openclaw-config-smoke.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev.sh](scripts/dev.sh)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



This page defines the core technical terms, domain concepts, abbreviations, and architectural components used throughout the Multica codebase. It serves as a reference for onboarding engineers to understand the mapping between abstract system concepts and concrete code entities, linking natural language domain models to exact structs, handlers, and service methods.

---

## Core Domain Entities

The following terms represent the primary data models and business objects in the system.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Actor** | A polymorphic reference to either a `User` (human) or an `Agent` (AI). Used for assignees, creators, and comment authors. | [server/pkg/db/generated/models.go:174-196]() |
| **Agent** | An AI-powered teammate configured with specific instructions, tools, MCP configurations, and skills. | [server/internal/handler/agent.go:49-136]() |
| **Issue** | The primary unit of work (task), containing status, priority, custom properties, and an assignee. | [server/pkg/db/generated/models.go:174-196]() |
| **Skill** | A reusable set of instructions and files injected into an Agent's execution environment. | [server/internal/handler/agent.go:128-128]() |
| **Workspace** | A multi-tenant container for issues, agents, projects, and members, providing data isolation. | [server/internal/handler/daemon.go:178-178]() |
| **Project** | A collection of issues used to organize work at a higher level, linking local directories and GitHub repos. | [server/pkg/db/generated/models.go:239-251]() |
| **Runtime** | A compute environment (local machine daemon or cloud node) capable of executing agent tasks. | [server/internal/daemon/daemon.go:42-52]() |
| **Squad** | A grouping of agents and humans under a leader agent for stable task routing and evaluations. | [packages/core/api/client.ts:216-217]() |
| **Autopilot** | Scheduled or webhook-triggered agent runs for recurring tasks like standups, audits, or issue generation. | [packages/core/api/client.ts:154-155]() |

**Sources:** [server/internal/handler/agent.go:49-136](), [server/pkg/db/generated/models.go:174-251](), [server/internal/handler/daemon.go:178-186](), [server/internal/daemon/daemon.go:42-52](), [packages/core/api/client.ts:154-217]().

---

## Agent System & Task Execution

These terms describe how AI agents interact with the system, claim work, and execute tasks on local or remote runtimes.

### Daemon, Runtime, and Prepare Lease
*   **Daemon**: A local background process (`multica daemon`) that connects the developer's machine to the Multica server via WebSockets and REST APIs, polling or receiving push hints for queued tasks [server/internal/daemon/daemon.go:1-40]().
*   **Runtime**: A registered instance of an agent provider (such as Claude Code, Codex, or OpenClaw) hosted by a daemon [server/internal/handler/daemon.go:92-111]().
*   **Prepare Lease**: A temporal reservation (`prepare_lease_expires_at`) assigned to a task when a daemon claims it, ensuring that task preparation timeouts or stalled network handshakes do not permanently lock out execution [server/pkg/db/generated/agent.sql.go:35-80](). The lease duration is defined by `taskPrepareLeaseRefresh` and `taskPrepareLeaseTimeout` [server/internal/daemon/daemon.go:147-149]().

### Execution Environment and Meta Skills
*   **Execution Environment (ExecEnv)**: An isolated temporary directory where the daemon clones or worktrees the repository, injecting runtime configuration files and environment variables. The root directory is resolved by `execenv.ResolveRootDir` [server/internal/daemon/execenv/execenv_test.go:77-78]() and prepared by `execenv.Prepare` [server/internal/daemon/execenv/execenv_test.go:107-115]().
*   **Meta Skill (CLAUDE.md / AGENTS.md)**: An auto-managed markdown file injected into the workdir (`execenv.InjectRuntimeConfig`) that teaches the agent about available `multica` CLI commands, task context, and reply protocols [server/internal/daemon/execenv/runtime_config.go:161-166](). The content is delimited by `runtimeMarkerBegin` and `runtimeMarkerEnd` [server/internal/daemon/execenv/runtime_config.go:32-33]().
*   **Task Kind / Review Gate**: Tasks carry execution metadata and status. A **Review Gate** represents the stage where an agent hands work back for human verification rather than merging directly into main. The `TaskKind` enum defines different types of tasks [server/pkg/protocol/messages.go:100-107]().

**Sources:** [server/internal/daemon/daemon.go:1-40](), [server/internal/handler/daemon.go:92-111](), [server/pkg/db/generated/agent.sql.go:35-80](), [server/internal/daemon/execenv/execenv_test.go:77-78](), [server/internal/daemon/execenv/execenv_test.go:107-115](), [server/internal/daemon/execenv/runtime_config.go:161-166](), [server/internal/daemon/execenv/runtime_config.go:32-33](), [server/pkg/protocol/messages.go:100-107](), [server/internal/daemon/daemon.go:147-149]().

---

## Plugins and External Integrations

### Channel Installations and Plugin Contributions
*   **Channel Installation**: A bridge connecting third-party chat platforms (such as Lark, Slack, WeCom, DingTalk, or Telegram) to workspace issues and agent sessions via inbound webhooks or socket modes. Handled by the `channel.Engine` and various integration handlers [server/cmd/server/router.go:32-39]().
*   **Plugin Contribution**: Extension definitions declared via `multica.plugin.json` manifests, providing UI surfaces, Action APIs, and Model Context Protocol (MCP) tools verified with Ed25519 signatures. The `PluginInstallation` type represents an installed plugin [packages/core/api/client.ts:172-172](). Plugin actions are routed via `registerPluginActionRoutes` [server/cmd/server/router.go:106-116]().

**Sources:** [server/cmd/server/router.go:32-39](), [packages/core/api/client.ts:172-172](), [server/cmd/server/router.go:106-116]().

---

## Architectural Diagrams

### Code Entity Mapping: Natural Language to Go Structs
This diagram associates high-level domain concepts with their concrete Go backend representations in `db` and handler packages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User[""User / Human Member""]
        Agent[""AI Agent Teammate""]
        Issue[""Issue / Task Item""]
        Daemon[""Local Daemon""]
        Runtime[""Agent Runtime""]
    end

    subgraph "CodeEntitySpace"
        DB_User[""db.User (server/pkg/db/generated/models.go)""]
        DB_Agent[""db.Agent / handler.AgentResponse (server/internal/handler/agent.go)""]
        DB_Issue[""db.Issue (server/pkg/db/generated/models.go)""]
        DB_AgentTaskQueue[""db.AgentTaskQueue (server/pkg/db/generated/models.go)""]
        Daemon_Struct[""daemon.Daemon (server/internal/daemon/daemon.go)""]
        DB_AgentRuntime[""db.AgentRuntime (server/pkg/db/generated/models.go)""]
    end

    User --> DB_User
    Agent --> DB_Agent
    Issue --> DB_Issue
    Issue --> DB_AgentTaskQueue
    Daemon --> Daemon_Struct
    Runtime --> DB_AgentRuntime

    DB_Agent -- "executes on" --> DB_AgentRuntime
    DB_AgentTaskQueue -- "managed by" --> Daemon_Struct
    DB_AgentRuntime -- "polled by" --> Daemon_Struct
```
**Sources:** [server/internal/handler/agent.go:49-136](), [server/pkg/db/generated/models.go:174-196](), [server/internal/daemon/daemon.go:1-40](), [server/pkg/db/generated/models.go:26-26]()

### Code Entity Mapping: Task Execution Flow
This diagram maps task lifecycle events from natural language triggers to service operations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Assign[""Assign Issue to Agent""]
        Claim[""Daemon Claims Work""]
        Execute[""Run Agent CLI in ExecEnv""]
        Review[""Human Review Gate""]
    end

    subgraph "CodeEntitySpace"
        Enqueue[""TaskService.EnqueueTaskForIssue (server/internal/service/task.go)""]
        ClaimAPI[""handler.ClaimAgentTask (server/internal/handler/daemon.go)""]
        PrepareEnv[""execenv.Prepare (server/internal/daemon/execenv/execenv.go)""]
        Complete[""TaskService.CompleteTask (server/internal/service/task.go)""]
    end

    Assign --> Enqueue
    Claim --> ClaimAPI
    Execute --> PrepareEnv
    Review --> Complete
```
**Sources:** [server/internal/service/task.go:39-121](), [server/internal/handler/daemon.go:114-166](), [server/internal/daemon/execenv/execenv.go:1-50]()

### Data Flow: Daemon Task Claiming and Execution
This sequence diagram illustrates how a local daemon communicates with the backend to claim, prepare, and execute a task.

```mermaid
sequenceDiagram
    participant D as "Daemon (daemon.go)"
    participant H as "Handler (handler/daemon.go)"
    participant TS as "TaskService (service/task.go)"
    participant DB as "PostgreSQL (agent.sql.go)"
    participant EE as "ExecEnv (execenv.go)"

    D->>H: "POST /api/daemon/runtimes/{id}/tasks/claim"
    H->>TS: "ClaimTask()"
    TS->>DB: "SELECT ... FOR UPDATE SKIP LOCKED (GetClaimableTask)"
    DB-->>TS: "db.AgentTaskQueue"
    TS-->>H: "Task Response"
    H-->>D: "JSON Task Payload"
    D->>EE: "execenv.Prepare() (Setup workdir & CLAUDE.md)"
    EE-->>D: "Isolated Environment Ready"
    D->>H: "POST /api/daemon/tasks/{id}/start"
    H->>TS: "Mark Task Running (StartTask)"
    TS->>DB: "UPDATE agent_task_queue SET status='running'"
```
**Sources:** [server/internal/daemon/daemon.go:1-150](), [server/internal/handler/daemon.go:114-166](), [server/internal/service/task.go:39-121](), [server/pkg/db/generated/agent.sql.go:14-113]()

---

## Abbreviations

| Abbreviation | Full Term | Context | Code Pointer |
|:---|:---|:---|:---|
| **PAT** | Personal Access Token | User-generated tokens for CLI and API authentication. | [server/internal/handler/daemon.go:70-77]() |
| **MDT** | Multica Daemon Token | Prefix (`mdt_`) for persistent daemon authentication. | [server/internal/handler/daemon.go:62-63]() |
| **MAT** | Multica Agent Token | Prefix (`mat_`) for task-scoped agent execution tokens. | [server/internal/daemon/types.go:10-10]() |
| **WS** | WebSocket | Real-time communication protocol used by `realtime.Hub`. | [server/internal/service/task.go:41-43]() |
| **CLI** | Command Line Interface | The `multica` binary used by human developers and daemon subprocesses. | [README.md:107-107]() |
| **MCP** | Model Context Protocol | Standard protocol for exposing tools and resources to AI agents. | [server/internal/service/task.go:62-73]() |

**Sources:** [server/internal/handler/daemon.go:62-77](), [server/internal/daemon/types.go:10-10](), [server/internal/service/task.go:41-73](), [README.md:107-107]()
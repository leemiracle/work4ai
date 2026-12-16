<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 7 CLI and Daemon Tool · fetched 2026-11-19 -->

# CLI and Daemon Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLI_AND_DAEMON.md](CLI_AND_DAEMON.md)
- [apps/docs/content/docs/cli.fr.mdx](apps/docs/content/docs/cli.fr.mdx)
- [apps/docs/content/docs/cli.ja.mdx](apps/docs/content/docs/cli.ja.mdx)
- [apps/docs/content/docs/cli.ko.mdx](apps/docs/content/docs/cli.ko.mdx)
- [apps/docs/content/docs/cli.mdx](apps/docs/content/docs/cli.mdx)
- [apps/docs/content/docs/cli.zh.mdx](apps/docs/content/docs/cli.zh.mdx)
- [docker-compose.yml](docker-compose.yml)
- [scripts/init-worktree-env.sh](scripts/init-worktree-env.sh)
- [scripts/local-env.sh](scripts/local-env.sh)
- [server/cmd/multica/cmd_agent.go](server/cmd/multica/cmd_agent.go)
- [server/cmd/multica/cmd_agent_test.go](server/cmd/multica/cmd_agent_test.go)
- [server/cmd/multica/cmd_attachment.go](server/cmd/multica/cmd_attachment.go)
- [server/cmd/multica/cmd_auth.go](server/cmd/multica/cmd_auth.go)
- [server/cmd/multica/cmd_auth_test.go](server/cmd/multica/cmd_auth_test.go)
- [server/cmd/multica/cmd_compat_test.go](server/cmd/multica/cmd_compat_test.go)
- [server/cmd/multica/cmd_config.go](server/cmd/multica/cmd_config.go)
- [server/cmd/multica/cmd_issue.go](server/cmd/multica/cmd_issue.go)
- [server/cmd/multica/cmd_issue_property_filter_test.go](server/cmd/multica/cmd_issue_property_filter_test.go)
- [server/cmd/multica/cmd_issue_resolve_properties_test.go](server/cmd/multica/cmd_issue_resolve_properties_test.go)
- [server/cmd/multica/cmd_issue_test.go](server/cmd/multica/cmd_issue_test.go)
- [server/cmd/multica/cmd_issue_timeline.go](server/cmd/multica/cmd_issue_timeline.go)
- [server/cmd/multica/cmd_issue_timeline_test.go](server/cmd/multica/cmd_issue_timeline_test.go)
- [server/cmd/multica/cmd_login.go](server/cmd/multica/cmd_login.go)
- [server/cmd/multica/cmd_login_test.go](server/cmd/multica/cmd_login_test.go)
- [server/cmd/multica/cmd_property.go](server/cmd/multica/cmd_property.go)
- [server/cmd/multica/cmd_property_test.go](server/cmd/multica/cmd_property_test.go)
- [server/cmd/multica/cmd_runtime.go](server/cmd/multica/cmd_runtime.go)
- [server/cmd/multica/cmd_runtime_test.go](server/cmd/multica/cmd_runtime_test.go)
- [server/cmd/multica/cmd_setup.go](server/cmd/multica/cmd_setup.go)
- [server/cmd/multica/cmd_setup_test.go](server/cmd/multica/cmd_setup_test.go)
- [server/cmd/multica/cmd_skill.go](server/cmd/multica/cmd_skill.go)
- [server/cmd/multica/cmd_skill_test.go](server/cmd/multica/cmd_skill_test.go)
- [server/cmd/multica/cmd_workspace.go](server/cmd/multica/cmd_workspace.go)
- [server/cmd/multica/cmd_workspace_test.go](server/cmd/multica/cmd_workspace_test.go)
- [server/cmd/multica/help.go](server/cmd/multica/help.go)
- [server/cmd/multica/main.go](server/cmd/multica/main.go)
- [server/internal/cli/config.go](server/internal/cli/config.go)
- [server/internal/cli/config_test.go](server/internal/cli/config_test.go)
- [server/internal/daemon/config.go](server/internal/daemon/config.go)
- [server/internal/daemon/config_test.go](server/internal/daemon/config_test.go)
- [server/internal/daemon/execenv/runtime_config_issue_status_legacy_test.go](server/internal/daemon/execenv/runtime_config_issue_status_legacy_test.go)
- [server/internal/daemon/execenv/runtime_config_issue_status_test.go](server/internal/daemon/execenv/runtime_config_issue_status_test.go)
- [server/internal/handler/daemon_claim_issue_status_test.go](server/internal/handler/daemon_claim_issue_status_test.go)
- [server/internal/handler/skill_import_duplicate_test.go](server/internal/handler/skill_import_duplicate_test.go)
- [server/internal/service/builtin_skills/multica-platform/SKILL.md](server/internal/service/builtin_skills/multica-platform/SKILL.md)
- [server/internal/service/builtin_skills/multica-platform/references/issues.md](server/internal/service/builtin_skills/multica-platform/references/issues.md)
- [server/internal/service/builtin_skills/multica-platform/references/projects.md](server/internal/service/builtin_skills/multica-platform/references/projects.md)

</details>



The purpose and scope of this section is to provide a high-level overview of the `multica` CLI binary, which acts as the primary interface between local developer machines and the Multica platform. It handles authentication, workspace configuration, issue CRUD operations, and controls the local Agent Daemon that executes assigned AI tasks. For deep technical reference, see [CLI Commands Reference](#7.1) and [Daemon Pairing and Token Authentication](#7.2).

## Overview and Architecture

Built using the Cobra framework, the `multica` binary organizes domain-specific functionality into subcommands (`rootCmd` defined in [server/cmd/multica/main.go:29-35]()). It communicates with the Multica backend via an `APIClient` that manages authentication tokens, workspace headers, and request routing [server/internal/cli/client.go:47-60]().

The Agent Daemon runs as a persistent background process controlled through `daemon` subcommands, orchestrating the local execution of configured AI provider CLIs [server/cmd/multica/cmd_daemon.go:30-97]().

### Diagram: CLI and Daemon Component Interaction

```mermaid
graph TD
    subgraph "LocalMachineCodeEntitySpace"
        CLI["multica_binary_cobra.Command"]
        Daemon["AgentDaemon_RunLoop"]
        Config["LocalCLIConfig_config.json"]
        Exec["AIProviderCLIs_claude_codex"]
    end

    subgraph "RemoteServerNaturalLanguageSpace"
        API["MulticaGoBackendAPI_ChiHandlers"]
        DB[("PostgreSQL_pgvector_DB")]
    end

    CLI -->|RESTAPICalls| API
    CLI -->|LoadSaveConfig| Config
    Daemon -->|RegisterAndClaim| API
    Daemon -->|SpawnAndControl| Exec
    API -->|QueriesAndUpdates| DB
```

Sources: [server/cmd/multica/main.go:29-35](), [server/internal/cli/client.go:47-60](), [server/cmd/multica/cmd_daemon.go:30-97]()

## Authentication and Profiles

Authentication is centralized within the CLI and supports browser-based OAuth flows (`multica login`), personal access token entry (`multica login --token`), and profile-based configuration isolation [server/cmd/multica/cmd_auth.go:25-42, 124-140]().

Profiles enable multiple independent CLI sessions and daemon states to run on the same machine without collisions, isolating workspace settings and daemon logs under distinct state directories (`~/.multica/` or `~/.multica/profiles/<profile>/`) [server/internal/cli/config.go:11-30]().

For detailed authentication mechanisms, token hashing, and pairing flows, see [Daemon Pairing and Token Authentication](#7.2).

Sources: [server/cmd/multica/cmd_auth.go:25-42, 124-140](), [server/internal/cli/config.go:11-30]()

## Workspace and Issue Management

The CLI provides comprehensive commands to manage workspaces, projects, issues, comments, tasks, and AI agents. API requests enforce strict multi-tenant workspace isolation using the `X-Workspace-ID` header.

Commands that consume large text payloads (such as issue descriptions or comments) support inline values, standard input streams (`--<name>-stdin`), and file paths (`--<name>-file`) [server/cmd/multica/cmd_issue.go:27-92](). A built-in workdir containment guard ensures that file flags resolve strictly within the current working directory unless `--allow-external-file` is explicitly provided, preventing accidental reading of stale files from shared machine directories like `/tmp` [server/cmd/multica/cmd_issue.go:94-129]().

For detailed command parameters, flags, and error handling, see [CLI Commands Reference](#7.1).

Sources: [server/cmd/multica/cmd_issue.go:27-129](), [server/cmd/multica/cmd_agent.go:159-174]()

## The Agent Daemon

The local Agent Daemon polls the backend for assigned AI tasks, claims them using prepare leases, and invokes local AI provider binaries (such as Claude Code, Codex, and others) inside isolated execution environments (`execenv`) [server/internal/daemon/gc.go:24-60]().

### Diagram: Daemon Task Execution Flow

```mermaid
sequenceDiagram
    participant CLI as User_CLI
    participant Daemon as Agent_Daemon_Process
    participant Backend as Multica_Backend_API
    participant Provider as AI_Agent_Provider_CLI

    CLI->>Daemon: "multica daemon start"
    Daemon->>Backend: /api/daemon/register
    loop Polling for tasks
        Daemon->>Backend: /api/daemon/runtimes/:id/tasks/claim
        Backend-->>Daemon: Assign task payload
        Daemon->>Daemon: Prepare execenv
        Provider-->>Daemon: Stream output and exit code
        Daemon->>Backend: Update task status
    end
```

Sources: [server/cmd/multica/cmd_daemon.go:30-135](), [server/internal/daemon/gc.go:24-60]()

## Summary Table of Primary CLI Command Groups

| Command Group | Functionality | Examples |
|---------------|---------------|----------|
| `auth` | Authentication management | `auth status`, `auth logout`, `login` |
| `workspace` | Workspace CRUD and member management | `workspace list`, `workspace switch` |
| `issue` | Issue CRUD, search, comments, and runs | `issue list`, `issue create`, `issue comment add` |
| `agent` | AI agent management and task runs | `agent list`, `agent create`, `agent tasks` |
| `skill` | Skill management (instruction sets) | `skill list`, `skill import` |
| `autopilot` | Automations and scheduled agent runs | `autopilot list`, `autopilot create` |
| `daemon` | Local daemon control and status | `daemon start`, `daemon stop`, `daemon logs` |
| `runtime` | Runtime and AI CLI management | `runtime list`, `runtime rename` |

For complete reference on flags, environment variables, workdir containment guards, and error handling across all commands, see [CLI Commands Reference](#7.1).

Sources: [server/cmd/multica/main.go:29-94]()

## Related Child Pages

- [CLI Commands Reference](#7.1) — Detailed documentation for all `multica` subcommands, flags, environment variables, workdir containment guards, and error handling.
- [Daemon Pairing and Token Authentication](#7.2) — Technical breakdown of daemon token generation (`mdt_`), pairing protocols, authentication middleware, and migration flows.

---


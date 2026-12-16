<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/adapters/package.json](packages/adapters/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/workflow-isolation.test.ts](packages/cli/src/commands/workflow-isolation.test.ts)
- [packages/cli/src/commands/workflow-launch-config.integration.spec.ts](packages/cli/src/commands/workflow-launch-config.integration.spec.ts)
- [packages/cli/src/commands/workflow-run-launch.ts](packages/cli/src/commands/workflow-run-launch.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/handlers/commands/worktree.test.ts](packages/core/src/handlers/commands/worktree.test.ts)
- [packages/core/src/handlers/commands/worktree.ts](packages/core/src/handlers/commands/worktree.ts)
- [packages/docs-web/package.json](packages/docs-web/package.json)
- [packages/docs-web/src/content/docs/guides/worktrees.md](packages/docs-web/src/content/docs/guides/worktrees.md)
- [packages/docs-web/src/content/docs/reference/architecture.md](packages/docs-web/src/content/docs/reference/architecture.md)
- [packages/git/package.json](packages/git/package.json)
- [packages/git/src/branch.test.ts](packages/git/src/branch.test.ts)
- [packages/git/src/branch.ts](packages/git/src/branch.ts)
- [packages/git/src/index.ts](packages/git/src/index.ts)
- [packages/git/src/worktree-operations.test.ts](packages/git/src/worktree-operations.test.ts)
- [packages/git/src/worktree.ts](packages/git/src/worktree.ts)
- [packages/isolation/package.json](packages/isolation/package.json)
- [packages/isolation/src/errors.test.ts](packages/isolation/src/errors.test.ts)
- [packages/isolation/src/errors.ts](packages/isolation/src/errors.ts)
- [packages/isolation/src/providers/worktree-real-git.test.ts](packages/isolation/src/providers/worktree-real-git.test.ts)
- [packages/isolation/src/providers/worktree/branches.ts](packages/isolation/src/providers/worktree/branches.ts)
- [packages/paths/package.json](packages/paths/package.json)
- [packages/providers/package.json](packages/providers/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/web/package.json](packages/web/package.json)
- [packages/workflows/package.json](packages/workflows/package.json)

</details>



Archon is engineered as a monorepo-based workflow engine designed to make AI coding deterministic and repeatable [package.json:1-8](). It bridges the gap between high-level natural language intent and low-level code execution by orchestrating AI agents through structured YAML-defined Directed Acyclic Graphs (DAGs) [packages/workflows/package.json:2-3]().

This page provides a high-level overview of the monorepo package structure, core architectural interfaces, and major subsystems. Detailed specifications are maintained in the child pages linked throughout.

Sources: [package.json:1-8](), [packages/workflows/package.json:2-3]()

## Monorepo Package Structure

Archon is structured as a Bun-powered monorepo utilizing workspaces [package.json:5-7](). Each package encapsulates a well-defined domain, separating low-level Git/isolation mechanics from core orchestration, provider integrations, and user interfaces across packages like `@archon/core` [packages/core/package.json:2-3](), `@archon/workflows` [packages/workflows/package.json:2-3](), and `@archon/isolation` [packages/isolation/package.json:1-8]().

For a comprehensive review of package responsibilities, exports, and dependency layering, see [Monorepo Package Structure](#2.1).

Sources: [package.json:5-7](), [packages/core/package.json:2-3](), [packages/workflows/package.json:2-3](), [packages/isolation/package.json:1-8]()

## Key Interfaces and Abstractions

To maintain extensibility and platform independence, Archon relies on three primary programmatic interfaces:

- **`IPlatformAdapter`**: Normalizes incoming messages and outgoing responses across chat interfaces and forge platforms [packages/adapters/package.json:21-39]().
- **`IAgentProvider`**: Encapsulates AI provider communication, session persistence, and model capability resolution via a shared registry and `ProviderCapabilities` matrix [packages/providers/package.json:1-40]().
- **`IWorkflowStore` / Database Adapters**: Manages persistence for workflow definitions, node execution runs, events, and conversation histories with dual-support for SQLite and PostgreSQL [packages/core/package.json:12-21]().

Sources: [packages/core/package.json:12-21](), [packages/providers/package.json:1-40](), [packages/adapters/package.json:21-39]()

## Request and Message Pipeline

Messages flow from external communication channels through platform adapters, entering the core orchestration layer where commands are parsed and dispatch loops initiate workflow executions.

Title: "Request and Message Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["UserMessageOrSlashCommand"]
    end

    subgraph "PlatformLayer"
        Adapter["IPlatformAdapter<br/>(WebAdapter,GitHubAdapter)"]
    end

    subgraph "OrchestrationLayer"
        Orchestrator["OrchestratorAgent<br/>(orchestrator-agent.ts)"]
        CmdHandler["CommandHandler<br/>(command-handler.ts)"]
    end

    subgraph "CodeEntitySpace"
        Executor["WorkflowExecutor<br/>(@archon/workflows)"]
        Isolation["IsolationResolver<br/>(@archon/isolation)"]
        AIProvider["IAgentProvider<br/>(ClaudeProvider,CodexProvider)"]
        Git["GitWorktree<br/>(@archon/git)"]
    end

    User --> Adapter
    Adapter --> Orchestrator
    Orchestrator --> CmdHandler
    
    Orchestrator -- "InvokeWorkflow" --> Executor
    Executor --> Isolation
    Isolation --> Git
    Executor --> AIProvider
    AIProvider -- "ToolsOrBash" --> Git
```
Sources: [packages/core/package.json:22-23](), [packages/adapters/package.json:21-39]()

For a detailed breakdown of slash command routing, approval gates, and the `manage-run` tool, see [Request and Message Pipeline](#2.2).

## Database Schema and Persistence

Archon uses a unified relational database schema to record conversation histories, message payloads, workflow runs, node execution events, and isolation environments.

Title: "Database Entity Relationships"
```mermaid
erDiagram
    remote_agent_users ||--o{ remote_agent_user_identities : owns
    remote_agent_users ||--o{ remote_agent_user_ai_prefs : has
    remote_agent_codebases ||--o{ remote_agent_conversations : has
    remote_agent_conversations ||--o{ remote_agent_messages : contains
    remote_agent_conversations ||--o{ remote_agent_workflow_runs : triggers
    remote_agent_workflow_runs ||--o{ remote_agent_workflow_events : emits
    remote_agent_workflow_runs }o--|| remote_agent_isolation_environments : "runs in"
    
    remote_agent_codebases {
        string id
        string path
        string remote_url
        boolean allow_env_keys
    }
    remote_agent_workflow_runs {
        string id
        string workflow_id
        string status
        string user_id
        jsonb inputs
    }
    remote_agent_users {
        string id
        string display_name
    }
```
Sources: [packages/core/package.json:15-18]()

For table definitions, migration handling, and dual SQLite/PostgreSQL adapter patterns, see [Database Schema and Persistence](#2.3).

## Paths, Logging and Telemetry

System path layouts, configuration directories, and logging mechanisms are centralized within `@archon/paths` [packages/paths/package.json:1-26](). This package handles runtime detection of compiled binaries versus source environments, workspace path sanitization, and structured logging.

Sources: [packages/paths/package.json:1-26]()

For details on `ARCHON_HOME` structure, workflow logging, keep-awake routines, and telemetry options, see [Paths, Logging and Telemetry](#2.4).

---


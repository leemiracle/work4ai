<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/adapters/package.json](packages/adapters/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/config/config-loader.test.ts](packages/core/src/config/config-loader.test.ts)
- [packages/core/src/config/config-loader.ts](packages/core/src/config/config-loader.ts)
- [packages/core/src/config/config-types.ts](packages/core/src/config/config-types.ts)
- [packages/docs-web/package.json](packages/docs-web/package.json)
- [packages/docs-web/src/content/docs/reference/configuration.md](packages/docs-web/src/content/docs/reference/configuration.md)
- [packages/docs-web/src/content/docs/reference/security.md](packages/docs-web/src/content/docs/reference/security.md)
- [packages/git/package.json](packages/git/package.json)
- [packages/isolation/package.json](packages/isolation/package.json)
- [packages/paths/package.json](packages/paths/package.json)
- [packages/paths/src/telemetry.test.ts](packages/paths/src/telemetry.test.ts)
- [packages/paths/src/telemetry.ts](packages/paths/src/telemetry.ts)
- [packages/providers/package.json](packages/providers/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/web/package.json](packages/web/package.json)
- [packages/workflows/package.json](packages/workflows/package.json)

</details>



## Purpose and Scope

Archon is a workflow engine and harness builder for AI coding agents [README.md:5-9](). It enables developers to encode multi-phase software development processes—such as codebase planning, iterative implementation loops, validation gates, review sequences, and pull request generation—as deterministic YAML Directed Acyclic Graphs (DAGs) [README.md:23-31](). By structuring execution into defined phases, Archon ensures that AI agents operate within predictable harnesses rather than relying on non-deterministic model behavior [README.md:27-31]().

Built on **Bun**, **TypeScript**, and **SQLite/PostgreSQL**, Archon supports single-tenant CLI operations as well as multi-tenant concurrent server deployments [CLAUDE.md:1](), [.env.example:1-6]().

This is a parent overview page. For deep technical specifications and usage instructions, refer to the child pages:
- **Getting Started** [Getting Started](#1.1) — Installation methods (binary, Homebrew, source), setup wizard, provider authentication (`archon provider add`), `archon doctor` diagnostics, and initial workflow execution from CLI or Web UI.
- **Core Concepts** [Core Concepts](#1.2) — YAML workflow DAGs, node kinds (`agent`, `exec`, `loop`, `loop_group`, `gate`, `wait`, `halt`), markdown prompt templates, worktree isolation, outcomes, and variable substitution.

Sources: [README.md:5-31](), [CLAUDE.md:1](), [.env.example:1-6]()

---

## Core Value Proposition

Archon bridges the gap between natural language user intent and reliable software execution, acting analogously to how Dockerfiles standardize infrastructure or GitHub Actions standardize CI/CD [README.md:23-26]().

- **Repeatable Workflows**: Encode multi-step engineering tasks into YAML workflows (`packages/workflows/src/executor.ts`) that execute identically across runs [README.md:31-33]().
- **Worktree Isolation**: Repository workflows run in dedicated git worktrees (`packages/isolation/src/index.ts`), allowing parallel background execution without branch conflicts [README.md:34-34]() [CHANGELOG.md:18]().
- **Composable Architecture**: Mix deterministic steps (`bash` validation scripts, test runners, git operations) with intelligent AI agent nodes (`prompt`, `loop`) [README.md:36-36]().
- **Platform Agnostic**: Access identical workflows from the standalone binary (`packages/cli/src/cli.ts`), the Hono REST API server (`packages/server/src/index.ts`), or platform chat adapters (Slack, Telegram, Discord, GitHub) [README.md:37-37]().

For detailed mechanics on workflow structures and node behaviors, see [Core Concepts](#1.2).

Sources: [README.md:23-37](), [packages/workflows/package.json:7-11](), [packages/isolation/package.json:2-10](), [packages/cli/package.json:5-7](), [packages/server/package.json:2-33]()

---

### Monorepo Architecture Overview

Archon is structured as a TypeScript monorepo managed via Bun workspaces [package.json:1-8](). Responsibility is partitioned across specialized packages to maintain clean dependency layering [package.json:79-81]().

### Monorepo Packages

| Package | Responsibility & Code Reference |
|:---|:---|
| `@archon/core` | Central orchestrator agent (`OrchestratorAgent`), database adapters, and command handling logic [packages/core/package.json:2-28]() |
| `@archon/workflows` | YAML parsing, DAG execution engine (`WorkflowExecutor`), validation schemas, and dry-run execution [packages/workflows/package.json:2-30]() |
| `@archon/isolation` | Isolation environment management and worktree lifecycle backends (`WorktreeProvider`) [packages/isolation/package.json:2-10]() |
| `@archon/adapters` | Platform adapters for Slack, Discord, Telegram, and GitHub webhooks [packages/adapters/package.json:30-33]() |
| `@archon/server` | Hono-based REST API server (`OpenAPIHono`), SSE transport, and background schedulers [packages/server/package.json:2-33]() |
| `@archon/web` | React dashboard, chat interface, and visual DAG builder [packages/web/package.json:2-63]() |
| `@archon/cli` | CLI command parser (`src/cli.ts`) and local binary bootstrap [packages/cli/package.json:2-14]() |
| `@archon/providers` | AI provider implementations (`ClaudeProvider`, `CodexProvider`, `PiProvider`, `CopilotProvider`, `OpencodeProvider`) [packages/providers/package.json:2-25]() |
| `@archon/git` | Git utility functions, worktree path resolution, and credential helpers [packages/git/package.json:2-10]() |
| `@archon/paths` | File layout management (`ARCHON_HOME`), environment loading, and anonymous telemetry [packages/paths/package.json:1-31]() |

Sources: [package.json:1-8](), [packages/core/package.json:2-28](), [packages/workflows/package.json:2-30](), [packages/isolation/package.json:2-10](), [packages/adapters/package.json:30-33](), [packages/server/package.json:2-33](), [packages/cli/package.json:2-14](), [packages/providers/package.json:2-25](), [packages/git/package.json:2-10](), [packages/paths/package.json:1-31]()

### System Interaction & Data Flow

The following diagrams illustrate how user requests bridge from Natural Language Space through platform adapters and CLI entrypoints into Code Entity Space components.

Title: "High-Level Request Pipeline"
```mermaid
graph TD
  User["User"] --> Intent["IntentText"]
  Intent --> WebAdapter["WebAdapter"]
  Intent --> CLIAdapter["CLIAdapter"]
  WebAdapter --> Orchestrator["OrchestratorAgent"]
  CLIAdapter --> Orchestrator
  Orchestrator --> CmdHandler["CommandHandler"]
  CmdHandler --> WorkflowStore["IWorkflowStore"]
  WorkflowStore --> DAG_Exec["WorkflowExecutor"]
  DAG_Exec --> WorktreeProvider["WorktreeProvider"]
  DAG_Exec --> AI_Provider["IAgentProvider"]
```

Sources: [README.md:23-37](), [packages/server/src/index.ts:63-111](), [packages/core/package.json:18-20]()

Title: "Execution Layer Mapping"
```mermaid
graph TD
  CommandPrompt["UserCommandPrompt"] --> CliEntry["packages/cli/src/cli.ts"]
  CommandPrompt --> ServerEntry["packages/server/src/index.ts"]
  CliEntry --> WorkflowEngine["packages/workflows/src/executor.ts"]
  ServerEntry --> WorkflowEngine
  WorkflowEngine --> IsolationLayer["packages/isolation/src/index.ts"]
  WorkflowEngine --> ProviderLayer["packages/providers/src/registry.ts"]
```

Sources: [package.json:10-13](), [packages/cli/package.json:5-7](), [packages/workflows/package.json:7-11]()

---

## Next Steps

To explore Archon further, proceed to the child pages:
- [Getting Started](#1.1)
- [Core Concepts](#1.2)

Sources: [README.md:96-104]()

---


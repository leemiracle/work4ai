# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homebrew/archon.rb](homebrew/archon.rb)
- [packages/cli/src/bundled-skill.ts](packages/cli/src/bundled-skill.ts)
- [packages/cli/src/commands/doctor.test.ts](packages/cli/src/commands/doctor.test.ts)
- [packages/cli/src/commands/doctor.ts](packages/cli/src/commands/doctor.ts)
- [packages/cli/src/commands/setup-spawn.test.ts](packages/cli/src/commands/setup-spawn.test.ts)
- [packages/cli/src/commands/setup-spawn.ts](packages/cli/src/commands/setup-spawn.ts)
- [packages/cli/src/commands/setup.test.ts](packages/cli/src/commands/setup.test.ts)
- [packages/cli/src/commands/setup.ts](packages/cli/src/commands/setup.ts)
- [packages/cli/src/commands/skill.test.ts](packages/cli/src/commands/skill.test.ts)
- [packages/cli/src/commands/skill.ts](packages/cli/src/commands/skill.ts)
- [packages/core/src/utils/commands.ts](packages/core/src/utils/commands.ts)
- [packages/docs-web/astro.config.mjs](packages/docs-web/astro.config.mjs)
- [packages/docs-web/src/content.config.ts](packages/docs-web/src/content.config.ts)
- [packages/docs-web/src/content/docs/getting-started/configuration.md](packages/docs-web/src/content/docs/getting-started/configuration.md)
- [packages/docs-web/src/content/docs/getting-started/installation.md](packages/docs-web/src/content/docs/getting-started/installation.md)
- [packages/docs-web/src/content/docs/getting-started/quick-start.md](packages/docs-web/src/content/docs/getting-started/quick-start.md)
- [packages/docs-web/src/content/docs/guides/index.md](packages/docs-web/src/content/docs/guides/index.md)
- [packages/docs-web/src/content/docs/guides/mcp-servers.md](packages/docs-web/src/content/docs/guides/mcp-servers.md)
- [packages/docs-web/src/content/docs/guides/skills.md](packages/docs-web/src/content/docs/guides/skills.md)
- [packages/docs-web/src/styles/custom.css](packages/docs-web/src/styles/custom.css)
- [packages/providers/src/claude/binary-resolver-dev.test.ts](packages/providers/src/claude/binary-resolver-dev.test.ts)
- [packages/providers/src/claude/binary-resolver.test.ts](packages/providers/src/claude/binary-resolver.test.ts)
- [packages/providers/src/claude/binary-resolver.ts](packages/providers/src/claude/binary-resolver.ts)
- [packages/providers/src/codex/binary-resolver-dev.test.ts](packages/providers/src/codex/binary-resolver-dev.test.ts)
- [packages/providers/src/codex/binary-resolver.test.ts](packages/providers/src/codex/binary-resolver.test.ts)
- [packages/providers/src/codex/binary-resolver.ts](packages/providers/src/codex/binary-resolver.ts)
- [packages/providers/src/mcp/config.ts](packages/providers/src/mcp/config.ts)
- [packages/providers/src/shared/binary-resolution.ts](packages/providers/src/shared/binary-resolution.ts)
- [packages/workflows/src/load-command-prompt-bundled.test.ts](packages/workflows/src/load-command-prompt-bundled.test.ts)
- [packages/workflows/src/load-command-prompt.test.ts](packages/workflows/src/load-command-prompt.test.ts)

</details>



## Purpose and Scope
This page covers installation of Archon across binary distributions, Homebrew, and source builds; the interactive setup wizard (`packages/cli/src/commands/setup.ts`); AI provider authentication and binary resolution; environment diagnostics via `archon doctor` (`packages/cli/src/commands/doctor.ts`); and running your first workflow from either the CLI or Web UI.

Sources: [packages/cli/src/commands/setup.ts:1-150](), [packages/cli/src/commands/doctor.ts:63-88](), [packages/docs-web/src/content/docs/getting-started/installation.md:10-50]()

---

## Installation Methods

Archon supports multiple installation modalities depending on your operating environment. Release binaries ship modularly, requiring explicit addition of desired AI providers.

### 1. Homebrew (macOS & Linux)
The recommended package manager installation for macOS and Linux uses the official formula (`homebrew/archon.rb`):
```bash
brew tap coleam00/archon
brew install archon
archon setup
```
The formula downloads pre-built, architecture-specific binaries directly from GitHub releases [homebrew/archon.rb:7-33](). Post-installation caveats guide users to run `archon setup` or `archon provider add <claude|codex|pi>` [homebrew/archon.rb:50-62]().

### 2. Quick Install Script
For shell-based installations without Homebrew:
```bash
curl -fsSL https://archon.diy/install | bash
```
The install script automatically detects system architecture (`darwin-arm64`, `darwin-x64`, `linux-arm64`, `linux-x64`), performs SHA256 checksum verification against published release manifests, and places the binary into `/usr/local/bin` (or a custom `INSTALL_DIR`).

### 3. From Source (Development)
For local development or source builds using [Bun](https://bun.sh):
```bash
git clone https://github.com/coleam00/Archon.git
cd Archon
bun install
```
Source installations execute providers directly from workspace dependencies without requiring separate binary asset downloads [packages/docs-web/src/content/docs/getting-started/installation.md:113-125]().

Sources: [homebrew/archon.rb:1-48](), [packages/docs-web/src/content/docs/getting-started/installation.md:10-50]()

---

## Initial Setup Wizard

Running `archon setup` invokes an interactive terminal wizard powered by `@clack/prompts` [packages/cli/src/commands/setup.ts:24-35]() to configure credentials, supported AI providers, and platform integrations.

### Configuration Scope and Data Mapping
The setup wizard writes environment variables to an archon-owned `.env` file based on the selected `--scope` flag:
- `'home'` (default) $\rightarrow$ `~/.archon/.env`
- `'project'` $\rightarrow$ `<repo>/.archon/.env`

The wizard never writes to project root `.env` files because `stripCwdEnv()` strips them at boot [packages/cli/src/commands/setup.ts:15-18](). Writes are merge-only by default, preserving existing custom configuration keys [packages/cli/src/commands/setup.ts:19-23]().

Title: Setup Wizard Data Flow
```mermaid
graph TD
    subgraph "CLI_Execution_Space"
        CLI_CMD["archon setup"] --> WIZARD_FN["setupCommand() in setup.ts"]
    end

    subgraph "Logic_And_Probing_Space"
        WIZARD_FN --> BOOT_CFG["bootstrapProjectConfig()"]
        WIZARD_FN --> GEN_ENV["generateEnvContent()"]
        WIZARD_FN --> SKILL_INST["copyArchonSkill() in skill.ts"]
    end

    subgraph "Filesystem_Output_Space"
        GEN_ENV --> GLOBAL_ENV["~/.archon/.env"]
        GEN_ENV --> PROJECT_ENV["<repo>/.archon/.env"]
        SKILL_INST --> SKILL_DIR["<repo>/.claude/skills/archon-cli"]
    end
```
Sources: [packages/cli/src/commands/setup.ts:97-150](), [packages/cli/src/commands/skill.ts:1-12]()

---

## Provider Authentication and Binary Resolution

Archon communicates with AI agents via modular providers. For Claude Code, compiled binary distributions (`bun --compile`) require pointing the runtime to the native CLI executable or SDK entry point.

### Binary Resolution Cascade
When operating in binary mode (`BUNDLED_IS_BINARY = true`), provider binary resolvers check candidates in a strict fallback order:
1. Environment variable override (e.g., `CLAUDE_BIN_PATH`, `CODEX_BIN_PATH`) [packages/docs-web/src/content/docs/getting-started/configuration.md:17-21]()
2. Configuration file settings (`assistants.claude.claudeBinaryPath`) [packages/docs-web/src/content/docs/getting-started/installation.md:146-152]()
3. Native installer autodetect path (`~/.local/bin/claude`) [packages/docs-web/src/content/docs/getting-started/installation.md:140-140]()
4. Throws a classified provider error with installation instructions if unresolvable.

Title: Provider Binary Resolution Cascade
```mermaid
graph TD
    subgraph "Resolution_Cascade"
        START["resolveBinaryPath()"] --> CHK_ENV["Environment Variable Override"]
        CHK_ENV -- "missing" --> CHK_CFG["Config File assistantPath"]
        CHK_CFG -- "missing" --> CHK_AUTO["Native Installer Path (~/.local/bin)"]
        CHK_AUTO -- "missing" --> THROW_ERR["Throw ClassifiedProviderError"]
        
        CHK_ENV -- "found" --> VALIDATE["Validate Path Kind"]
        CHK_CFG -- "found" --> VALIDATE
        CHK_AUTO -- "found" --> VALIDATE
        VALIDATE --> RETURN_PATH["Return Absolute Binary Path"]
    end
```
Sources: [packages/docs-web/src/content/docs/getting-started/configuration.md:17-23](), [packages/docs-web/src/content/docs/getting-started/installation.md:140-158]()

---

## Doctor Diagnostics

To verify system health, credential bindings, and binary execution paths, run:
```bash
archon doctor
```
The doctor suite (`packages/cli/src/commands/doctor.ts`) executes a series of diagnostic checks (`CheckResult`) via `doctorCommand()` [packages/cli/src/commands/doctor.ts:63-88]():
- `checkConfigFiles`: Validates global and repository `.archon/config.yaml` files [packages/cli/src/commands/doctor.ts:10-10]().
- `checkInstalledProviders`: Verifies loaded provider registry receipts and version bindings [packages/cli/src/commands/doctor.ts:11-11]().
- `checkProviderDiagnostics`: Tests connectivity and execution validity for enabled assistants [packages/cli/src/commands/doctor.ts:11-11]().
- `checkDatabase`: Verifies SQLite or PostgreSQL connectivity [packages/cli/src/commands/doctor.ts:13-13]().

Title: Doctor Diagnostics Execution Flow
```mermaid
graph TD
    subgraph "CLI_Surface"
        CLI_RUN["archon doctor"] --> DOC_CMD["doctorCommand() in doctor.ts"]
    end

    subgraph "Diagnostics_Engine"
        DOC_CMD --> RUN_CHECKS["runDefaultChecks()"]
        RUN_CHECKS --> CHK_CFG["checkConfigFiles()"]
        RUN_CHECKS --> CHK_PROV["checkInstalledProviders()"]
        RUN_CHECKS --> CHK_DB["checkDatabase()"]
    end

    subgraph "Outcome_Evaluation"
        RUN_CHECKS --> SETTLED["Promise.allSettled()"]
        SETTLED --> RENDER["renderResult()"]
        RENDER --> EXIT_CODE{"Failures > 0?"}
        EXIT_CODE -- "Yes" --> RET_ONE["Return Exit Code 1"]
        EXIT_CODE -- "No" --> RET_ZERO["Return Exit Code 0"]
    end
```
Sources: [packages/cli/src/commands/doctor.ts:22-88](), [packages/cli/src/commands/doctor.test.ts:30-77]()

---

## Running Your First Workflow

### Via CLI
List available workflow definitions discovered across your workspace layers:
```bash
archon workflow list
```
Execute a workflow run against the default assistant:
```bash
archon workflow run assist "Explain the architecture of this repository"
```

### Via Web UI
1. Start the HTTP server and API gateway:
   ```bash
   archon serve
   ```
2. Open the Mission Control UI in your browser at `http://localhost:5173` (development) or the bound server port [packages/docs-web/src/content/docs/getting-started/configuration.md:29-29]().
3. The dashboard connects via Server-Sent Events (SSE) to stream live DAG node execution states, real-time agent output logs, and human-in-the-loop gate approval requests.

Sources: [packages/docs-web/src/content/docs/getting-started/installation.md:160-173](), [packages/docs-web/src/content/docs/getting-started/configuration.md:28-30]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/db/workflows.resume-cas.integration.test.ts](packages/core/src/db/workflows.resume-cas.integration.test.ts)
- [packages/core/src/db/workflows.ts](packages/core/src/db/workflows.ts)
- [packages/core/src/workflows/store-adapter.test.ts](packages/core/src/workflows/store-adapter.test.ts)
- [packages/core/src/workflows/store-adapter.ts](packages/core/src/workflows/store-adapter.ts)
- [packages/docs-web/src/content/docs/guides/loop-nodes.md](packages/docs-web/src/content/docs/guides/loop-nodes.md)
- [packages/docs-web/src/content/docs/reference/variables.md](packages/docs-web/src/content/docs/reference/variables.md)
- [packages/workflows/src/condition-evaluator.test.ts](packages/workflows/src/condition-evaluator.test.ts)
- [packages/workflows/src/condition-evaluator.ts](packages/workflows/src/condition-evaluator.ts)
- [packages/workflows/src/dag-executor.test.ts](packages/workflows/src/dag-executor.test.ts)
- [packages/workflows/src/dag-executor.ts](packages/workflows/src/dag-executor.ts)
- [packages/workflows/src/executor.ts](packages/workflows/src/executor.ts)
- [packages/workflows/src/include-expander.test.ts](packages/workflows/src/include-expander.test.ts)
- [packages/workflows/src/include-expander.ts](packages/workflows/src/include-expander.ts)
- [packages/workflows/src/loader.test.ts](packages/workflows/src/loader.test.ts)
- [packages/workflows/src/loader.ts](packages/workflows/src/loader.ts)
- [packages/workflows/src/node-execution.ts](packages/workflows/src/node-execution.ts)
- [packages/workflows/src/node-record-serialization.test.ts](packages/workflows/src/node-record-serialization.test.ts)
- [packages/workflows/src/node-record-serialization.ts](packages/workflows/src/node-record-serialization.ts)
- [packages/workflows/src/output-ref.test.ts](packages/workflows/src/output-ref.test.ts)
- [packages/workflows/src/output-ref.ts](packages/workflows/src/output-ref.ts)
- [packages/workflows/src/schemas/dag-node.ts](packages/workflows/src/schemas/dag-node.ts)
- [packages/workflows/src/schemas/index.ts](packages/workflows/src/schemas/index.ts)
- [packages/workflows/src/schemas/node-execution.ts](packages/workflows/src/schemas/node-execution.ts)
- [packages/workflows/src/schemas/workflow-run.ts](packages/workflows/src/schemas/workflow-run.ts)
- [packages/workflows/src/schemas/workflow.ts](packages/workflows/src/schemas/workflow.ts)
- [packages/workflows/src/script-node-deps.test.ts](packages/workflows/src/script-node-deps.test.ts)
- [packages/workflows/src/store.ts](packages/workflows/src/store.ts)
- [packages/workflows/src/when-atom.ts](packages/workflows/src/when-atom.ts)
- [packages/workflows/src/workflow-discovery.ts](packages/workflows/src/workflow-discovery.ts)

</details>



## Purpose and Scope

This page explains Archon's foundational architecture and runtime semantics: YAML-based Directed Acyclic Graph (DAG) workflows, specialized node kinds (`agent`, `exec`, `loop`, `loop_group`, `gate`, `wait`, `halt`), markdown command prompt templates, execution isolation, workflow outcomes, and variable substitution.

Sources: `[packages/docs-web/src/content/docs/guides/authoring-workflows.md:14-23]()`, `[packages/workflows/src/dag-executor.ts:1-10]()`

---

## Workflows (YAML DAGs)

Workflows are authored as YAML files defining a Directed Acyclic Graph (DAG) of execution nodes. The engine parses these files via `parseWorkflow` in `[packages/workflows/src/loader.ts:135-147]`, validates graph structure in `[packages/workflows/src/loader.ts:108-130]`, resolves dependencies (`depends_on`), and executes independent nodes in topological layers concurrently using `runLayers` in `[packages/workflows/src/dag/run-layers.ts:1-30]()` (invoked by `executeDagWorkflow` in `[packages/workflows/src/dag-executor.ts:103-111]()`).

### Execution Logic & Trigger Rules
Node execution depends on upstream states governed by `trigger_rule` configurations defined in `[packages/workflows/src/schemas/dag-node-base.ts:1-35]()`:
*   `all_success`: All parent nodes must succeed (default).
*   `one_success`: At least one parent node must succeed.
*   `none_failed_min_one_success`: No parent can fail, and at least one must succeed.
*   `all_done`: Proceed regardless of parent success or failure.

Conditional branching is handled via `when` expressions evaluated against upstream outputs using condition evaluation utilities in `[packages/workflows/src/condition-evaluator.ts:1-40]()`.

Sources: `[packages/workflows/src/loader.ts:108-147]`, `[packages/workflows/src/dag-executor.ts:103-111]`, `[packages/workflows/src/schemas/dag-node-base.ts:1-35]`, `[packages/workflows/src/condition-evaluator.ts:1-40]()`

---

## Node Kinds

Archon defines a strict discriminated union of node types mapped to specific execution behaviors and Zod schemas in `[packages/workflows/src/schemas/dag-node.ts:14-151]()`:

| Node Kind | Discriminator / Field | Description |
| :--- | :--- | :--- |
| **`agent`** | `kind: 'agent'` | Executes an AI agent session using either an inline prompt or a command template (`agentNodeSchema`) `[packages/workflows/src/schemas/dag-node.ts:110-110]()`. |
| **`exec`** | `kind: 'exec'` | Executes a shell script (`bash:`) or script file (`runtime: 'bun'` / `'uv'`) without AI (`execNodeSchema`) `[packages/workflows/src/schemas/dag-node.ts:111-111]()`. |
| **`loop`** | `kind: 'loop'` | Iteratively runs an AI prompt or command until an `until` string, `until_bash` script, or `until_field` boolean is satisfied (`loopNodeSchema`) `[packages/workflows/src/schemas/dag-node.ts:112-112]()`. |
| **`loop_group`** | `kind: 'loop_group'` | Runs a composite multi-node subgraph block iteratively across collections or ranges (`loopGroupNodeSchema`) `[packages/workflows/src/schemas/dag-node.ts:98-129]()`. |
| **`gate`** | `kind: 'gate'` | Pauses workflow execution for human approval or decision via CLI or Web UI (`gateNodeSchema`) `[packages/workflows/src/schemas/dag-node.ts:113-118]()`. |
| **`wait`** | `kind: 'wait'` | Pauses execution for a duration, timestamp, event, or operator attention signal (`waitNodeSchema`) `[packages/workflows/src/schemas/dag-node.ts:120-127]()`. |
| **`halt`** | `kind: 'halt'` | Terminates workflow execution immediately with a specified reason (`haltNodeSchema`) `[packages/workflows/src/schemas/dag-node.ts:119-119]()`. |

Sources: `[packages/workflows/src/schemas/dag-node.ts:14-151]`, `[packages/workflows/src/dag-executor.ts:103-111]()`

---

## Commands as Markdown Prompt Templates

Commands are reusable markdown files acting as prompt templates for `agent` and `loop` nodes. 

### Resolution Hierarchy
Archon searches and loads command contents via discovery and loading utilities across three tiers:
1.  **Project-local**: `.archon/commands/` in the target repository.
2.  **Global**: `~/.archon/commands/` for cross-project utility.
3.  **Bundled**: Embedded inside the compiled binary.

Sources: `[packages/workflows/src/workflow-discovery.ts:1-30]`, `[packages/workflows/src/include-expander.ts:1-25]()`

---

## Isolation Environments

To protect project working directories during automated runs, Archon executes workflows within isolated boundaries:
*   **Git Worktrees**: Every run generates an isolated worktree under workspace directories on a dedicated branch managed by `WorktreeProvider` and `[packages/workflows/src/executor.ts:1-50]()`.
*   **Path Locking & Mutability**: Workflows defaulting to `mutates_checkout: true` take exclusive directory locks, ensuring non-conflicting concurrent writes and safe state management.

Sources: `[packages/workflows/src/executor.ts:1-50]`, `[packages/docs-web/src/content/docs/guides/authoring-workflows.md:135-146]()`

---

## Outcomes and Workflow Results

Archon separates execution status (`WorkflowRunStatus`: `pending`, `running`, `completed`, `failed`, `cancelled`, `paused`) from workflow-authored verdicts (`WorkflowRunOutcome`: `succeeded`, `failed`) defined in `[packages/workflows/src/schemas/workflow-run.ts:40-91]()`. An outcome represents the logical success or failure of the business objective defined by the workflow definition, stored and tracked independently of node execution states.

Sources: `[packages/workflows/src/schemas/workflow-run.ts:40-91]`, `[packages/workflows/src/dag-executor.ts:145-163]()`

---

## Variable Substitution

The substitution engine replaces variables in prompts, bash scripts, and configuration blocks prior to execution `[packages/docs-web/src/content/docs/reference/variables.md:11-34]()`.

### System Variables
*   `$ARGUMENTS` / `$USER_MESSAGE`: User input triggering the run `[packages/docs-web/src/content/docs/reference/variables.md:21-22]()`.
*   `$WORKFLOW_ID`: Unique ID for the current workflow run `[packages/docs-web/src/content/docs/reference/variables.md:23]()`.
*   `$ARTIFACTS_DIR`: External directory for run artifacts `[packages/docs-web/src/content/docs/reference/variables.md:24]()`.
*   `$BASE_BRANCH`: Target Git base branch with strict fail-fast rules `[packages/docs-web/src/content/docs/reference/variables.md:27]()`.

### Data Flow Substitution
Nodes reference upstream data via `$nodeId.output` or structured fields like `$nodeId.output.field` `[packages/docs-web/src/content/docs/reference/variables.md:11-34]()`.

Sources: `[packages/docs-web/src/content/docs/reference/variables.md:11-34]`, `[packages/docs-web/src/content/docs/guides/loop-nodes.md:110-125]()`

---

## System Data Flow Diagrams

### Workflow Execution Lifecycle Bridge

Title: "Workflow Execution Data Flow Bridge"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["workflow.yaml"] --> B["command.md"]
        B --> C["PromptTemplate"]
    end

    subgraph CodeEntitySpace
        D["parseWorkflow()loader.ts"] --> E["dagNodeSchema()dag-node.ts"]
        E --> F["executeDagWorkflow()dag-executor.ts"]
        F --> G["runLayers()run-layers.ts"]
    end

    A --> D
    C --> F
```
Sources: `[packages/workflows/src/loader.ts:135-147]`, `[packages/workflows/src/schemas/dag-node.ts:100-115]`, `[packages/workflows/src/dag-executor.ts:103-111]()`

### Node Resolution and Validation Bridge

Title: "Node Resolution and Validation Bridge"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        YAML["YAMLNodeDefinition"]
    end

    subgraph CodeEntitySpace
        V["parseWorkflow()loader.ts"]
        AI["agentNodeSchema()agent-node.ts"]
        EX["execNodeSchema()exec-node.ts"]
        LP["loopNodeSchema()loop-node.ts"]
        GT["gateNodeSchema()gate-node.ts"]
    end

    YAML --> V
    V --> AI
    V --> EX
    V --> LP
    V --> GT
```
Sources: `[packages/workflows/src/loader.ts:135-194]`, `[packages/workflows/src/schemas/dag-node.ts:37-55]()`

---

# Page: Architecture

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

# Page: Monorepo Package Structure

# Monorepo Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/adapters/package.json](packages/adapters/package.json)
- [packages/chat-contract/package.json](packages/chat-contract/package.json)
- [packages/chat-slack/package.json](packages/chat-slack/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/docs-web/package.json](packages/docs-web/package.json)
- [packages/forge/package.json](packages/forge/package.json)
- [packages/git/package.json](packages/git/package.json)
- [packages/isolation/package.json](packages/isolation/package.json)
- [packages/paths/package.json](packages/paths/package.json)
- [packages/plugin-manifest/package.json](packages/plugin-manifest/package.json)
- [packages/providers/package.json](packages/providers/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/web/package.json](packages/web/package.json)
- [packages/workflows/package.json](packages/workflows/package.json)

</details>



This page documents the internal architecture and package organization of the Archon monorepo [package.json:4-7](). Archon is structured as a TypeScript monorepo managed via Bun workspaces [package.json:4-7](), enforcing strict separation of concerns across core workflow orchestration, environment isolation, platform adapters, AI provider integrations, plugin manifests, and user interfaces.

---

## Package Dependency Graph

The following diagram maps the high-level functional concepts of Archon to their concrete workspace packages and module entry points, illustrating the strict layering of dependencies across the system.

```mermaid
graph TD
  subgraph "EntryPointsAndUI"
    CLI["packages/cli (@archon/cli)"]
    WEB["packages/web (@archon/web)"]
    DOCS["packages/docs-web (@archon/docs-web)"]
  end

  subgraph "ServersAndAdapters"
    SERVER["packages/server (@archon/server)"]
    ADAPTERS["packages/adapters (@archon/adapters)"]
    CHATSLACK["packages/chat-slack (@archon/chat-slack)"]
  end

  subgraph "CoreBusinessLogic"
    CORE["packages/core (@archon/core)"]
    WORKFLOWS["packages/workflows (@archon/workflows)"]
    PROVIDERS["packages/providers (@archon/providers)"]
    CONTRACT["packages/provider-contract (@archon/provider-contract)"]
    CHATCONTRACT["packages/chat-contract (@archon/chat-contract)"]
    FORGE["packages/forge (@archon/forge)"]
    MANIFEST["packages/plugin-manifest (@archon/plugin-manifest)"]
  end

  subgraph "InfrastructureAndUtilities"
    ISOLATION["packages/isolation (@archon/isolation)"]
    GIT["packages/git (@archon/git)"]
    PATHS["packages/paths (@archon/paths)"]
  end

  CLI --> CORE
  CLI --> WORKFLOWS
  CLI --> PROVIDERS
  CLI --> SERVER
  CLI --> ADAPTERS
  CLI --> FORGE
  CLI --> MANIFEST
  CLI --> CHATCONTRACT
  
  WEB --> SERVER
  SERVER --> ADAPTERS
  SERVER --> CORE
  SERVER --> WORKFLOWS
  SERVER --> PROVIDERS
  SERVER --> CONTRACT
  SERVER --> CHATCONTRACT
  
  ADAPTERS --> CORE
  ADAPTERS --> FORGE
  ADAPTERS --> GIT
  ADAPTERS --> ISOLATION
  ADAPTERS --> PROVIDERS
  ADAPTERS --> WORKFLOWS
  
  CHATSLACK --> CHATCONTRACT

  CORE --> WORKFLOWS
  CORE --> ISOLATION
  CORE --> GIT
  CORE --> PROVIDERS
  CORE --> PATHS
  CORE --> CONTRACT
  CORE --> CHATCONTRACT
  
  WORKFLOWS --> GIT
  WORKFLOWS --> PROVIDERS
  WORKFLOWS --> CONTRACT
  WORKFLOWS --> MANIFEST
  WORKFLOWS --> PATHS
  
  ISOLATION --> GIT
  ISOLATION --> PATHS
  ISOLATION --> PROVIDERS
  
  GIT --> PATHS
  CLI --> PATHS
  SERVER --> PATHS
  PROVIDERS --> PATHS
  PROVIDERS --> CONTRACT
  CHATCONTRACT --> CONTRACT
```
Sources: [package.json:4-7](), [bun.lock:24-103](), [packages/core/package.json:34-45](), [packages/cli/package.json:15-26](), [packages/server/package.json:15-28]()

---

## Package Definitions

### 1. `@archon/core`
The central hub of the system. It manages database persistence, conversation sessions, and orchestrates high-level system operations [packages/core/package.json:1-45]().

*   **Responsibilities:** 
    *   Database persistence and multi-dialect schema management (`SqliteAdapter`, `PostgresAdapter`) [packages/core/package.json:1-45]().
    *   Message routing and AI classification via `OrchestratorAgent` [packages/core/package.json:18]().
    *   Command handling for terminal and chat slash commands via `CommandHandler` [packages/core/package.json:19]().
    *   Per-user AI credential management and encryption vault services [packages/core/package.json:24]().
    *   Background lifecycle maintenance via `CleanupService` [packages/core/package.json:30]().
*   **Key Exports:** `./db`, `./operations`, `./workflows`, `./orchestrator`, `./handlers`, `./config` [packages/core/package.json:7-27]().

Sources: [packages/core/package.json:1-53]()

### 2. `@archon/workflows`
The workflow execution engine responsible for parsing, validating, and executing YAML-defined Directed Acyclic Graphs (DAGs) [packages/workflows/package.json:1-45]().

*   **Responsibilities:**
    *   Workflow execution logic via the core DAG `executor` [packages/workflows/package.json:7]().
    *   Three-tier workflow and script discovery across bundled defaults, global directories, and project-local paths [packages/workflows/package.json:15,18]().
    *   Schema validation of workflow YAML files and markdown prompt templates [packages/workflows/package.json:19,21]().
    *   Management and materialization of bundled default workflows and execution artifacts [packages/workflows/package.json:20]().
*   **Key Exports:** `./executor`, `./loader`, `./workflow-discovery`, `./store`, `./schemas/*`, `./defaults` [packages/workflows/package.json:5-30]().

Sources: [packages/workflows/package.json:1-45]()

### 3. `@archon/providers`
The abstraction layer for AI model providers, providing uniform integration across multiple coding agent runtimes [packages/providers/package.json:1-49]().

*   **Responsibilities:**
    *   Managing connections to AI provider SDKs (Claude, Codex, OpenCode, Copilot, Pi) [packages/providers/package.json:30-41]().
    *   Resolving local binary paths and CLI environments for agent runtimes [packages/providers/package.json:11-16]().
    *   Handling cross-provider structured output validation, JSON repair, and tool formatting [packages/providers/package.json:10,39,40]().
    *   Provider registry and dynamic capability mapping under protocol 3 contracts [packages/providers/package.json:24]().
*   **Key Exports:** `.`, `./types`, `./claude/provider`, `./codex/provider`, `./registry`, `./community/*` [packages/providers/package.json:7-25]().

Sources: [packages/providers/package.json:1-49]()

### 4. `@archon/provider-contract`
Defines the shared Zod schemas, types, and capability contracts enforced across AI providers [bun.lock:168-177]().

*   **Responsibilities:**
    *   Enforcing uniform schema definitions for model requests, responses, and tool calls.
    *   Providing standalone generation and validation checks for provider contracts.
*   **Key Exports:** Zod schema validators and TypeScript type definitions for provider interaction contracts [bun.lock:168-177]().

Sources: [bun.lock:168-177](), [packages/provider-contract/package.json:1-12]()

### 5. `@archon/git`
A thin, type-safe wrapper around the Git CLI providing repository operations, branch management, and path resolution [packages/git/package.json:1-21]().

*   **Responsibilities:**
    *   Managing Git worktrees, reference locks, and branch checkouts [packages/git/package.json:1-21]().
    *   Syncing workspaces between local directories and remote origins via `syncWorkspace` [packages/git/package.json:1-21]().
    *   Providing path sanitization and canonical repository root detection [packages/git/package.json:1-21]().
*   **Key Exports:** `./` (Core git utility functions and branded types) [packages/git/package.json:1-21]().

Sources: [packages/git/package.json:1-21]()

### 6. `@archon/isolation`
Manages the lifecycle of isolated execution environments used to run workflows safely without mutating the main workspace [packages/isolation/package.json:1-22]().

*   **Responsibilities:**
    *   Resolving the appropriate environment for a workflow run using `IsolationResolver` (supporting worktrees, containers, and folder copies) [packages/isolation/package.json:1-22]().
    *   Creating, configuring, and verifying isolated workspaces via `WorktreeProvider` [packages/isolation/package.json:1-22]().
    *   Tracking environment health, orphan identification, and automatic workspace cleanup [packages/isolation/package.json:1-22]().
*   **Key Exports:** `./` (Isolation resolvers, backends, and lifecycle services) [packages/isolation/package.json:1-22]().

Sources: [packages/isolation/package.json:1-22]()

### 7. `@archon/adapters`
Provides platform-specific transport adapters that connect Archon to external chat and forge services [packages/adapters/package.json:1-33]().

*   **Responsibilities:**
    *   Handling incoming webhooks and platform events from GitHub, Discord, and Telegram [packages/adapters/package.json:24-28]().
    *   Translating platform-specific message structures into Archon's internal message protocol [packages/adapters/package.json:1-33]().
    *   Providing community-contributed forge integrations for GitLab and Gitea [packages/adapters/package.json:10-11]().
*   **Key Exports:** `.`, `./community/forge/*`, and platform-specific transport entry points [packages/adapters/package.json:7-12]().

Sources: [packages/adapters/package.json:1-33]()

### 8. `@archon/server`
A high-performance Hono-based HTTP server providing the REST API, OpenAPI routing, and real-time event streaming for the Web UI [packages/server/package.json:1-33]().

*   **Responsibilities:**
    *   Exposing REST endpoints for workflow execution, conversation history, and codebase management [packages/server/package.json:25]().
    *   Integrating `better-auth` for multi-user authentication and session management [packages/server/package.json:23]().
    *   Handling Server-Sent Events (SSE) transport and PostgreSQL `LISTEN`/`NOTIFY` event bridges [packages/server/package.json:25]().
*   **Key Exports:** `./` (Server bootstrap, routers, and middleware) [packages/server/package.json:1-33]().

Sources: [packages/server/package.json:1-33]()

### 9. `@archon/cli`
The command-line interface entry point for running Archon locally or inside containerized CI environments [packages/cli/package.json:1-30]().

*   **Responsibilities:**
    *   Executing CLI commands for workflow invocation, management, diagnosis, and chat [packages/cli/package.json:5,11]().
    *   Providing interactive terminal wizards and prompts using `@clack/prompts` [packages/cli/package.json:24]().
    *   Managing detached runs, background process controls, and version reporting [packages/cli/package.json:1-30]().
*   **Key Exports:** `./src/cli.ts` (Binary executable entry point) [packages/cli/package.json:5-8]().

Sources: [packages/cli/package.json:1-30]()

### 10. `@archon/paths`
A zero-dependency foundation package responsible for consistent path resolution, home directory layout, and environment configuration across local and Docker runtimes [packages/paths/package.json:1-27]().

*   **Responsibilities:**
    *   Resolving standard `ARCHON_HOME` paths (`~/.archon`), project storage keys, and run artifacts [packages/paths/src/archon-paths.ts:5-19]().
    *   Path canonicalization via `canonicalizeProjectPath` to prevent duplicate workspace registrations [packages/paths/src/archon-paths.ts:34]().
    *   Distinguishing between dev-mode source execution and compiled binary runtime flags [packages/paths/src/index.ts:80-86]().
*   **Key Exports:** `./` (Path builders, env loader, logger, and anonymous telemetry hooks) [packages/paths/src/index.ts:1-120]().

Sources: [packages/paths/package.json:1-27](), [packages/paths/src/archon-paths.ts:1-34](), [packages/paths/src/index.ts:1-133]()

### 11. `@archon/web`
The React-based frontend single-page application powering the Mission Control dashboard, chat interface, execution DAG viewer, and Visual Workflow Builder [packages/web/package.json:1-63]().

*   **Responsibilities:**
    *   Visualizing workflow DAG execution graphs using `@xyflow/react` and `@dagrejs/dagre` [packages/web/package.json:15,20]().
    *   Managing client-side application state via Zustand stores and React Query data fetching [packages/web/package.json:18,48]().
    *   Providing real-time chat streaming and interactive workflow node inspection [packages/web/package.json:1-63]().
*   **Key Exports:** Vite-bundled React application assets [packages/web/package.json:1-63]().

Sources: [packages/web/package.json:1-63]()

### 12. `@archon/docs-web`
The public documentation site built using Astro and Starlight, hosting user guides, reference pages, and API specifications [packages/docs-web/package.json:1-26]().

*   **Responsibilities:**
    *   Compiling Markdown/MDX content collections into static documentation pages [packages/docs-web/package.json:18]().
    *   Generating `llms.txt` and raw documentation routes for AI consumption [packages/docs-web/package.json:18]().
*   **Key Exports:** Astro static site build outputs [packages/docs-web/package.json:1-26]().

Sources: [packages/docs-web/package.json:1-26]()

### 13. `@archon/forge`
Defines protocols, specifications, and client interfaces for interacting with external code forges (GitHub, GitLab, Gitea) [packages/forge/package.json:1-15]().

*   **Responsibilities:**
    *   Defining forge plugin lifecycle protocols and communication interfaces [packages/forge/package.json:1-15]().
    *   Standardizing pull request operations, review flows, and issue synchronization schemas [packages/forge/package.json:1-15]().
*   **Key Exports:** Plugin interface definitions and type contracts [packages/forge/package.json:1-15]().

Sources: [bun.lock:110-122](), [packages/forge/package.json:1-15]()

### 14. `@archon/plugin-manifest`
Defines the schema and validation rules for installable workflow packs and extension plugins [packages/plugin-manifest/package.json:1-15]().

*   **Responsibilities:**
    *   Validating `archon-plugin.json` descriptors for marketplace submissions and local plugin installations [packages/plugin-manifest/package.json:1-15]().
    *   Enforcing metadata rules for entrypoints, dependency constraints, and security scopes [packages/plugin-manifest/package.json:1-15]().
*   **Key Exports:** Zod schemas and validation helpers for plugin manifests [packages/plugin-manifest/package.json:1-15]().

Sources: [bun.lock:158-167](), [packages/plugin-manifest/package.json:1-15]()

### 15. `@archon/chat-contract`
Establishes the out-of-process chat plugin protocol, wire schemas, run events, run actions, and attention notice structures [bun.lock:44-54]().

*   **Responsibilities:**
    *   Defining wire serialization contracts for chat plugin IPC [bun.lock:44-54]().
    *   Exposing Zod schemas for conversation messages, attention notices, and interactive button answers [bun.lock:44-54]().
*   **Key Exports:** Message wire protocol definitions and validation schemas [bun.lock:44-54]().

Sources: [bun.lock:44-54](), [packages/chat-contract/package.json:1-15]()

### 16. `@archon/chat-slack`
Implements the out-of-process Slack chat plugin utilizing Socket Mode, interactive block kits, and workflow bridges [bun.lock:55-62]().

*   **Responsibilities:**
    *   Connecting to Slack via Socket Mode and routing events to the Archon chat bridge [bun.lock:55-62]().
    *   Rendering interactive cards, buttons, and attention modals for workflow gates and waits [bun.lock:55-62]().
*   **Key Exports:** Slack chat plugin runtime binary and connection helpers [bun.lock:55-62]().

Sources: [bun.lock:55-62](), [packages/chat-slack/package.json:1-15]()

---

## Code Entity Mapping Space (Part 1: Core Subsystems)

The following diagram bridges natural language functional concepts to concrete code classes, functions, and entry points across core monorepo packages.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    N1["DatabasePersistence"]
    N2["DAGWorkflowExecutor"]
    N3["AIProviderAbstraction"]
    N4["PathAndConfigResolution"]
  end

  subgraph "CodeEntitySpace"
    C1["packages/core/src/db/connection.ts"]
    C2["packages/workflows/src/executor.ts"]
    C3["packages/providers/src/registry.ts"]
    C4["packages/paths/src/archon-paths.ts"]
  end

  N1 --> C1
  N2 --> C2
  N3 --> C3
  N4 --> C4
```
Sources: [packages/core/package.json:11](), [packages/workflows/package.json:7](), [packages/providers/package.json:24](), [packages/paths/package.json:10]()

---

## Code Entity Mapping Space (Part 2: Adapters and Isolation)

The second bridging diagram links platform integrations, isolation subsystems, server routers, and CLI booting to their precise code implementation entry points.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    N5["GitHubForgeAdapter"]
    N6["WorktreeIsolationProvider"]
    N7["HTTPApiRoutingHono"]
    N8["CLIEntryPointAndBoot"]
  end

  subgraph "CodeEntitySpace"
    C5["packages/adapters/src/forge/github/adapter.ts"]
    C6["packages/isolation/src/providers/worktree.ts"]
    C7["packages/server/src/index.ts"]
    C8["packages/cli/src/cli.ts"]
  end

  N5 --> C5
  N6 --> C6
  N7 --> C7
  N8 --> C8
```
Sources: [packages/adapters/package.json:13](), [packages/isolation/package.json:5](), [packages/server/package.json:5](), [packages/cli/package.json:5]()

---

## Build and Distribution Flow

Archon compiles into standalone binaries where bundled workflows, default command templates, and scripts are embedded as static string resources during the build process [package.json:15-22]().

```mermaid
sequenceDiagram
    participant Build as "scripts/build-binaries.sh"
    participant Gen as "scripts/generate-bundled-defaults.ts"
    participant Workflows as "@archon/workflows"
    participant Bin as "archon (Binary)"

    Build->>Gen: "Invoke generation script"
    Gen->>Workflows: "Convert YAML and Markdown to TS strings in src/defaults/bundled-defaults.ts"
    Build->>Workflows: "bun build --compile"
    Workflows->>Bin: "Embed strings into standalone executable"
    Note over Bin: "Runtime Execution"
    Bin->>Workflows: "Access BUNDLED_WORKFLOWS from memory"
```
Sources: [package.json:15-22](), [packages/workflows/package.json:20](), [packages/paths/src/index.ts:80-86]()

---

## Runtime Environment Mapping

The system adapts its behavior depending on whether it runs from source code in development or from a compiled binary release.

| Feature | Dev Mode (Source) | Binary Mode (Compiled) |
| :--- | :--- | :--- |
| **Workflow Discovery** | Scans `.archon/workflows` on disk dynamically | Reads static definitions from `BUNDLED_WORKFLOWS` record |
| **Path Resolution** | Relative to local monorepo workspace roots | Relative to `ARCHON_HOME` (`~/.archon` or `/.archon`) |
| **AI Client Resolution** | Uses development search paths and environment variables | Uses autodetected system binaries and bundled resolver maps |
| **Credential Storage** | Uses environment secrets or local vault files | Encrypted via `~/.archon/credential-key` auto-provisioned vault |

Sources: [packages/paths/src/archon-paths.ts:1-34](), [packages/paths/src/index.ts:80-86]()

---

# Page: Request and Message Pipeline

# Request and Message Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/db/provider-events.reader-contract.ts](packages/core/src/db/provider-events.reader-contract.ts)
- [packages/core/src/handlers/command-handler.test.ts](packages/core/src/handlers/command-handler.test.ts)
- [packages/core/src/handlers/command-handler.ts](packages/core/src/handlers/command-handler.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/operations/workflow-operations.test.ts](packages/core/src/operations/workflow-operations.test.ts)
- [packages/core/src/operations/workflow-operations.ts](packages/core/src/operations/workflow-operations.ts)
- [packages/core/src/orchestrator/chat-turn.test.ts](packages/core/src/orchestrator/chat-turn.test.ts)
- [packages/core/src/orchestrator/chat-turn.ts](packages/core/src/orchestrator/chat-turn.ts)
- [packages/core/src/orchestrator/manage-run-tool.test.ts](packages/core/src/orchestrator/manage-run-tool.test.ts)
- [packages/core/src/orchestrator/manage-run-tool.ts](packages/core/src/orchestrator/manage-run-tool.ts)
- [packages/core/src/orchestrator/orchestrator-agent.test.ts](packages/core/src/orchestrator/orchestrator-agent.test.ts)
- [packages/core/src/orchestrator/orchestrator-agent.ts](packages/core/src/orchestrator/orchestrator-agent.ts)
- [packages/core/src/orchestrator/orchestrator.test.ts](packages/core/src/orchestrator/orchestrator.test.ts)
- [packages/core/src/orchestrator/prompt-builder.test.ts](packages/core/src/orchestrator/prompt-builder.test.ts)
- [packages/core/src/orchestrator/prompt-builder.ts](packages/core/src/orchestrator/prompt-builder.ts)
- [packages/core/src/providers/load-provider-plugins.ts](packages/core/src/providers/load-provider-plugins.ts)
- [packages/core/src/types/index.ts](packages/core/src/types/index.ts)
- [packages/core/src/workflows/continuation-resume.test.ts](packages/core/src/workflows/continuation-resume.test.ts)
- [packages/git/src/exec.ts](packages/git/src/exec.ts)
- [packages/paths/src/strip-cwd-env.ts](packages/paths/src/strip-cwd-env.ts)
- [packages/workflows/src/dag/nodes/gate/gate.test.ts](packages/workflows/src/dag/nodes/gate/gate.test.ts)
- [packages/workflows/src/dag/nodes/gate/gate.ts](packages/workflows/src/dag/nodes/gate/gate.ts)
- [packages/workflows/src/dag/pause.ts](packages/workflows/src/dag/pause.ts)
- [packages/workflows/src/deps.ts](packages/workflows/src/deps.ts)
- [packages/workflows/src/dry-run/nodes/loop.ts](packages/workflows/src/dry-run/nodes/loop.ts)
- [packages/workflows/src/loader/node-parse.ts](packages/workflows/src/loader/node-parse.ts)
- [packages/workflows/src/loader/parse-warnings.ts](packages/workflows/src/loader/parse-warnings.ts)

</details>



## Purpose and Scope
The Request and Message Pipeline governs how user inputs—whether natural language queries, deterministic slash commands, or human-in-the-loop approvals—are ingested via platform adapters (`IPlatformAdapter`), normalized into execution contexts (`HandleMessageContext`), routed through deterministic command handlers or AI orchestrators (`handleMessage`), and returned to users or executed as workflow DAGs (`InProcessWorkflowEngine`).

Sources: `[packages/core/src/types/index.ts:42-184]`, `[packages/core/src/orchestrator/orchestrator-agent.ts:79-110]`

---

## Pipeline Architecture Overview

Messages enter the system through concrete implementations of `IPlatformAdapter`, are wrapped in a `HandleMessageContext`, and are routed either to deterministic command handlers or AI-powered orchestrator agents.

### Core Subsystems
| Subsystem | Primary Code Entities | Responsibility |
| :--- | :--- | :--- |
| **Platform Adapters** | `IPlatformAdapter` `[packages/core/src/types/index.ts:109-182]()` | Normalizes chat, CLI, and web events into unified message flows. |
| **Command Handler** | `handleCommand()` `[packages/core/src/handlers/command-handler.ts:25-55]()` | Executes deterministic slash commands without invoking LLMs. |
| **Orchestrator Agent** | `handleMessage()` `[packages/core/src/orchestrator/orchestrator-agent.ts:79-110]()` | Routes requests, manages sessions, and coordinates background workflows. |
| **Prompt Builder** | `formatPausedGateSection()` `[packages/core/src/orchestrator/prompt-builder.ts:152-178]()`, `ManageRunContext` `[packages/core/src/orchestrator/manage-run-tool.ts:33-75]()` | Injects project registries, workflow summaries, and active gate states into system prompts. |
| **Workflow Engine** | `createWorkflowOperations()` `[packages/core/src/operations/workflow-operations.ts:148-175]()`, `resumeWorkflow()` `[packages/core/src/operations/workflow-operations.ts:102-102]()` | Manages DAG execution and resumption. |

### Message Flow Diagram: Natural Language Space to Code Entity Space

Title: "Message Ingress and Routing Flow"
```mermaid
graph TD
    User["UserInput"] --> Adapter["IPlatformAdapter"]
    Adapter --> HM["handleMessage() [orchestrator-agent.ts]"]
    
    subgraph Routing_Layer ["Routing Layer (Code Entity Space)"]
        HM --> PC["commandHandler.parseCommand() [command-handler.ts]"]
        PC -- "Is Slash Command" --> CH["handleCommand() [command-handler.ts]"]
        PC -- "Not a Command" --> AI["OrchestratorAgent [orchestrator-agent.ts]"]
    end
    
    subgraph Execution_Layer ["Execution Layer (Code Entity Space)"]
        CH -- "/approve" --> AW["approveWorkflow() [workflow-operations.ts]"]
        CH -- "/worktree" --> LW["handleWorktreeCommand() [command-handler.ts]"]
        
        AI -- "/invoke-workflow" --> DW["dispatchOrchestratorWorkflow() [workflow-dispatch.ts]"]
        AI -- "General Chat" --> AC["IAgentProvider.sendQuery() [@archon/provider-contract]"]
    end
    
    DW --> EW["executeWorkflow() [@archon/workflows]"]
    AW --> RW["resumeWorkflow() [workflow-operations.ts]"]
```
Sources: `[packages/core/src/orchestrator/orchestrator-agent.ts:79-110]`, `[packages/core/src/handlers/command-handler.ts:21-55]`, `[packages/core/src/operations/workflow-operations.ts:91-146]`, `[packages/core/src/types/index.ts:109-182]`

---

## Slash Command Routing

Slash commands are parsed and handled deterministically by the command handler without incurring LLM token costs or runtime latency.

### Command Parsing and Execution
Commands are dispatched to corresponding operational subroutines in workflow management or Git utilities via `handleCommand`:
* `/help` -> Invokes `helpCommand()` `[packages/core/src/handlers/command-handler.ts:35-36]`
* `/status` -> Invokes `handleStatusCommand()` `[packages/core/src/handlers/command-handler.ts:37-38]`
* `/reset` -> Invokes `handleResetCommand()` `[packages/core/src/handlers/command-handler.ts:41-42]`
* `/worktree` -> Invokes `handleWorktreeCommand()` `[packages/core/src/handlers/command-handler.ts:43-44]`
* `/workflow` -> Invokes `handleWorkflowCommand()` `[packages/core/src/handlers/command-handler.ts:45-46]`

Sources: `[packages/core/src/handlers/command-handler.ts:25-55]`, `[packages/core/src/operations/workflow-operations.ts:91-146]`

---

## Prompt Builder, Tools, and AI Orchestration

When a message requires AI reasoning, the orchestrator constructs system prompts via `prompt-builder.ts` `[packages/core/src/orchestrator/prompt-builder.ts:1-34]` and binds specialized management tools such as `buildManageRunTool()` `[packages/core/src/orchestrator/manage-run-tool.ts:33-75]()`.

### Prompt Construction and Tool Integration Diagram

Title: "Prompt Construction and Tool Integration Flow"
```mermaid
graph TD
    Context["ConversationAndCodebaseState"] --> PB["prompt-builder.ts"]
    Workflows["DiscoveredWorkflows"] --> PB
    Gates["PausedApprovalGates"] --> PB
    
    subgraph NaturalLanguageToCode ["Prompt and Tool Space"]
        PB --> SP["buildOrchestratorPrompt() / buildFullPrompt() [prompt-builder.ts]"]
        SP --> LLM["IAgentProvider.sendQuery() [@archon/provider-contract]"]
        LLM --> MRT["buildManageRunTool() [manage-run-tool.ts]"]
    end
    
    MRT --> Ops["Workflow Operations (approveWorkflow / rejectWorkflow / start) [workflow-operations.ts]"]
```
Sources: `[packages/core/src/orchestrator/prompt-builder.ts:1-178]`, `[packages/core/src/orchestrator/manage-run-tool.ts:33-160]`

---

## Approval Routing and Resumption

Workflows featuring approval gates pause execution until explicit human intervention or authorized tool calls occur `[packages/core/src/operations/workflow-operations.ts:91-146]`.

### The Approval Lifecycle
1. **Pause**: Workflow execution halts at an approval node, setting run status to `paused` and recording approval metadata.
2. **Notification**: Events are structured and emitted to connected adapters and the UI dashboard.
3. **Resolution**: Users invoke `/approve`, `/reject`, or utilize the `manage_run` native tool `[packages/core/src/orchestrator/manage-run-tool.ts:108-160]()`.
4. **Resumption**: `approveWorkflow()` or `resumeWorkflow()` clears the gate and re-triggers execution via the underlying store host `[packages/core/src/operations/workflow-operations.ts:102-130]()`.

Sources: `[packages/core/src/operations/workflow-operations.ts:91-146]`, `[packages/core/src/handlers/command-handler.ts:25-55]`, `[packages/core/src/orchestrator/manage-run-tool.ts:33-160]`

---

## Data Flow: Platform to AI Client

| Stage | Data Type | Key Function / Entity |
| :--- | :--- | :--- |
| **Ingress** | `Raw Platform Event` | `IPlatformAdapter.sendMessage` `[packages/core/src/types/index.ts:126-126]()` |
| **Contextualization** | `HandleMessageContext` | `getOrCreateConversation` `[packages/core/src/orchestrator/orchestrator-agent.ts:117-123]()` |
| **Routing** | `CommandResult` | `parseCommand` / `handleCommand` `[packages/core/src/handlers/command-handler.ts:21-31]()` |
| **AI Request** | `SendQueryOptions` | `IAgentProvider.sendQuery` `[packages/core/src/types/index.ts:27-27]()` |
| **Persistence** | `MessageRow` | `messageDb` operations `[packages/core/src/index.ts:62-62]()` |

Sources: `[packages/core/src/types/index.ts:109-182]`, `[packages/core/src/handlers/command-handler.ts:21-55]`, `[packages/core/src/orchestrator/orchestrator-agent.ts:79-123]`, `[packages/core/src/index.ts:62-62]`

---

# Page: Database Schema and Persistence

# Database Schema and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [migrations/000_combined.sql](migrations/000_combined.sql)
- [packages/cli/src/commands/isolation-completion-registration.test.ts](packages/cli/src/commands/isolation-completion-registration.test.ts)
- [packages/cli/src/test-support/workflow-harness-db.ts](packages/cli/src/test-support/workflow-harness-db.ts)
- [packages/core/src/db/adapters/postgres.test.ts](packages/core/src/db/adapters/postgres.test.ts)
- [packages/core/src/db/adapters/postgres.ts](packages/core/src/db/adapters/postgres.ts)
- [packages/core/src/db/adapters/sqlite.test.ts](packages/core/src/db/adapters/sqlite.test.ts)
- [packages/core/src/db/adapters/sqlite.ts](packages/core/src/db/adapters/sqlite.ts)
- [packages/core/src/db/adapters/types.ts](packages/core/src/db/adapters/types.ts)
- [packages/core/src/db/schema-convergence.postgres.integration.test.ts](packages/core/src/db/schema-convergence.postgres.integration.test.ts)
- [packages/core/src/db/schema-version.ts](packages/core/src/db/schema-version.ts)
- [packages/core/src/db/workflow-events.test.ts](packages/core/src/db/workflow-events.test.ts)
- [packages/core/src/db/workflow-events.ts](packages/core/src/db/workflow-events.ts)
- [packages/core/src/db/workflow-run-gates.test.ts](packages/core/src/db/workflow-run-gates.test.ts)
- [packages/core/src/db/workflow-run-gates.ts](packages/core/src/db/workflow-run-gates.ts)
- [packages/core/src/db/workflow-run-lists.test.ts](packages/core/src/db/workflow-run-lists.test.ts)
- [packages/core/src/db/workflow-run-lists.ts](packages/core/src/db/workflow-run-lists.ts)
- [packages/core/src/db/workflow-run-normalization.ts](packages/core/src/db/workflow-run-normalization.ts)
- [packages/core/src/db/workflow-run-reads.test.ts](packages/core/src/db/workflow-run-reads.test.ts)
- [packages/core/src/db/workflow-run-reads.ts](packages/core/src/db/workflow-run-reads.ts)
- [packages/core/src/db/workflow-run-shared.ts](packages/core/src/db/workflow-run-shared.ts)
- [packages/core/src/db/workflow-run-transitions.test.ts](packages/core/src/db/workflow-run-transitions.test.ts)
- [packages/core/src/db/workflow-run-transitions.ts](packages/core/src/db/workflow-run-transitions.ts)
- [packages/core/src/db/workflow-run-waits.test.ts](packages/core/src/db/workflow-run-waits.test.ts)
- [packages/core/src/db/workflow-run-waits.ts](packages/core/src/db/workflow-run-waits.ts)
- [packages/core/src/db/workflow-run-writes.ts](packages/core/src/db/workflow-run-writes.ts)
- [packages/core/src/db/workflow-store.conformance-harness.ts](packages/core/src/db/workflow-store.conformance-harness.ts)
- [packages/core/src/db/workflow-store.conformance.integration.test.ts](packages/core/src/db/workflow-store.conformance.integration.test.ts)
- [packages/core/src/db/workflow-store.conformance.postgres.integration.test.ts](packages/core/src/db/workflow-store.conformance.postgres.integration.test.ts)
- [packages/core/src/db/workflow-terminal-event.integration.test.ts](packages/core/src/db/workflow-terminal-event.integration.test.ts)
- [packages/core/src/operations/workflow/abandon.test.ts](packages/core/src/operations/workflow/abandon.test.ts)
- [packages/core/src/operations/workflow/abandon.ts](packages/core/src/operations/workflow/abandon.ts)
- [packages/core/src/operations/workflow/teardown.ts](packages/core/src/operations/workflow/teardown.ts)
- [packages/core/src/test/mocks/workflow-run.ts](packages/core/src/test/mocks/workflow-run.ts)
- [packages/docs-web/src/content/docs/reference/database.md](packages/docs-web/src/content/docs/reference/database.md)
- [packages/workflows/src/file-store/transaction-view.ts](packages/workflows/src/file-store/transaction-view.ts)
- [packages/workflows/src/schemas/workflow-run-listing.ts](packages/workflows/src/schemas/workflow-run-listing.ts)
- [packages/workflows/src/store-conformance.ts](packages/workflows/src/store-conformance.ts)

</details>



This page documents the Archon database architecture, focusing on the `remote_agent_*` tables, the dual-dialect support for SQLite and PostgreSQL, the migration strategy (`migrations/`), dual-mode file storage options, and key persistence patterns for workflow runs, events, conversations, messages, sessions, isolation environments, codebases, user AI preferences, and provider keys.

## Database Architecture Overview and Adapters

Archon uses a unified database interface (`IDatabase`) defined in `packages/core/src/db/adapters/types.ts` to support two relational backends: **SQLite** (via `bun:sqlite` for local development and standalone binaries) and **PostgreSQL** (via `pg` Pool for production and cloud deployments). Persistence is managed through dialect-aware adapters that handle query translation, connection queuing, and schema initialization.

Title: "Database Access and Adapters Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CBA["CodebasesDataModule"]
        CONV["ConversationsDataModule"]
        WF["WorkflowsDataModule"]
        SES["SessionsDataModule"]
        ISO["IsolationEnvironmentsModule"]
        MSG["MessagesDataModule"]
    end

    subgraph "CodeEntitySpace"
        Pool["ConnectionPool [packages/core/src/connection.ts:1-35]()"]
        Sqlite["SqliteAdapter [packages/core/src/db/adapters/sqlite.ts:45-92]()"]
        Postgres["PostgresAdapter [packages/core/src/db/adapters/postgres.ts:114-142]()"]
    end

    CBA & CONV & WF & SES & ISO & MSG --> Pool
    Pool --> Sqlite
    Pool --> Postgres
```
Sources: [packages/core/src/db/connection.ts:1-35](), [packages/core/src/db/adapters/sqlite.ts:45-92](), [packages/core/src/db/adapters/postgres.ts:114-142]()

### Dual-Dialect Support and Concurrency Control
- **SQLite Adapter (`SqliteAdapter`):** Implements automatic parameter translation from PostgreSQL positional markers (`$1`, `$2`) to SQLite's positional `?` placeholders [packages/core/src/db/adapters/sqlite.ts:119-122](). It handles busy timeouts using `retryWhileBusy` to back off when another process holds the database lock [packages/core/src/db/adapters/sqlite.ts:77-80](). Transaction serialization is enforced via a tail-promise queue (`txTail`) to prevent overlapping transactions from interleaving `BEGIN` statements under `bun:sqlite` [packages/core/src/db/adapters/sqlite.ts:58-58]().
- **PostgreSQL Adapter (`PostgresAdapter`):** Employs connection pooling (`max: 10`) and uses advisory locking (`SELECT pg_advisory_xact_lock(1796)`) to serialize schema convergence and migrations across concurrent application boots [packages/core/src/db/adapters/postgres.ts:15-160](). It records the application version vintage in `remote_agent_schema_version` inside a savepoint to ensure diagnostic tracking does not block boot on failure [packages/core/src/db/adapters/postgres.ts:12-80]().

Sources: [packages/core/src/db/adapters/sqlite.ts:45-122](), [packages/core/src/db/adapters/postgres.ts:15-160]()

## File Storage Option for CLI Workflows

For CLI-only installs that prefer file-based persistence over databases, Archon supports opt-in file storage configured in `~/.archon/config.yaml` [packages/docs-web/src/content/docs/reference/database.md:16-21]():

```yaml
store: files
```

File storage maintains structured JSON append-only run logs and snapshots under `$ARCHON_HOME/store` without requiring an `archon.db` file [packages/docs-web/src/content/docs/reference/database.md:28-50]():
- `head.json` tracks format version and commit sequence.
- `runs/<id>/log.jsonl` stores append-only run records, events, and event retractions.
- `runs/<id>/run.json` provides derived snapshots.
- `host/codebases.json` and `host/isolation.json` hold project and isolation records.

Every write uses a store-wide lock and a recoverable intent. The server refuses file storage if HTTP routes require SQL query capabilities [packages/docs-web/src/content/docs/reference/database.md:93-94]().

Sources: [packages/docs-web/src/content/docs/reference/database.md:14-94]()

## Core Schema and Migrations

The complete database schema is defined as an idempotent DDL script in `migrations/000_combined.sql`. For compiled binaries, the schema is bundled into an inline string literal so that fresh installs and upgrades apply automatically without filesystem access.

### Entity Relationship Diagram

Title: "Archon Database ERD"
```mermaid
erDiagram
    "remote_agent_codebases" ||--o{ "remote_agent_codebase_env_vars" : "has"
    "remote_agent_codebases" ||--o{ "remote_agent_conversations" : "context"
    "remote_agent_codebases" ||--o{ "remote_agent_isolation_environments" : "isolated_in"
    
    "remote_agent_conversations" ||--o{ "remote_agent_sessions" : "contains"
    "remote_agent_conversations" ||--o{ "remote_agent_messages" : "history"
    "remote_agent_conversations" ||--o| "remote_agent_isolation_environments" : "uses"
    
    "remote_agent_sessions" ||--o{ "remote_agent_sessions" : "parent_session"
    
    "remote_agent_workflow_runs" ||--o{ "remote_agent_workflow_events" : "emits"
    "remote_agent_workflow_runs" }|--|| "remote_agent_conversations" : "triggered_by"
    
    "remote_agent_users" ||--o{ "remote_agent_user_identities" : "maps"
    "remote_agent_users" ||--o{ "remote_agent_user_ai_prefs" : "preferences"
```
Sources: [migrations/000_combined.sql:17-153]()

### Table Definitions Reference

| Table Name | Purpose | Key Columns |
|:---|:---|:---|
| `remote_agent_codebases` | Registered repositories and local project roots. | `id`, `name`, `default_cwd`, `repository_url`, `ai_assistant_type`, `commands` (JSONB) [migrations/000_combined.sql:17-29]() |
| `remote_agent_codebase_env_vars` | Per-project environment variables injected into SDK calls. | `codebase_id`, `key`, `value` [migrations/000_combined.sql:38-46]() |
| `remote_agent_users` | Platform-agnostic internal user identities. | `id`, `display_name`, `email` [migrations/000_combined.sql:55-61]() |
| `remote_agent_user_identities` | Maps platform-native IDs (Slack/Telegram) to internal user UUIDs. | `platform`, `platform_user_id`, `user_id` [migrations/000_combined.sql:70-78]() |
| `remote_agent_conversations` | High-level chat threads from external platform adapters. | `platform_type`, `platform_conversation_id`, `isolation_env_id` [migrations/000_combined.sql:87-102]() |
| `remote_agent_sessions` | AI assistant context windows and session tokens. | `assistant_session_id`, `parent_session_id`, `active`, `transition_reason` [migrations/000_combined.sql:108-121]() |
| `remote_agent_isolation_environments`| Git worktree or container sandbox metadata. | `working_path`, `branch_name`, `workflow_id`, `status` [migrations/000_combined.sql:127-147]() |
| `remote_agent_workflow_runs` | Executing instances of YAML workflows and sub-runs. | `workflow_name`, `status` (running/paused/completed), `metadata`, `parent_run_id` |
| `remote_agent_workflow_events` | Granular step lifecycle events and audit trails. | `workflow_run_id`, `event_type`, `step_name`, `data` (JSONB) [packages/core/src/db/workflow-events.ts:93-104]() |
| `remote_agent_messages` | Individual chat messages, user input, and tool results. | `conversation_id`, `role`, `content`, `metadata` |
| `remote_agent_user_ai_prefs` | Per-user model tiers, provider preferences, and aliases. | `user_id`, `default_provider`, `model_tiers` (JSONB) |
| `remote_agent_user_provider_keys` | Encrypted provider API keys for individual users. | `user_id`, `provider`, `encrypted_key` |

Sources: [migrations/000_combined.sql:17-153](), [packages/core/src/db/workflow-events.ts:93-104]()

## Key Persistence Patterns and Query Flows

Title: "Workflow Run and Event Persistence Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InitRun["InitializeWorkflowRun"]
        ResumeRun["ResumeStaleOrphan"]
        EmitEvent["RecordNodeLifecycleEvent"]
    end

    subgraph "CodeEntitySpace"
        CreateSQL["insertWorkflowRun [packages/core/src/db/workflow-run-transitions.ts:52-75]()"]
        ResumeSQL["getWorkflowRun [packages/core/src/db/workflow-run-reads.ts:26-40]()"]
        PersistSQL["persistWorkflowEventIfRunning [packages/core/src/db/workflow-events.ts:168-170]()"]
        NotifyListener["archon_notify_workflow_event [packages/core/src/db/adapters/postgres.ts:26-37]()"]
    end

    InitRun --> CreateSQL
    ResumeRun --> ResumeSQL
    EmitEvent --> PersistSQL
    PersistSQL --> NotifyListener
```
Sources: [packages/core/src/db/workflow-run-transitions.ts:52-75](), [packages/core/src/db/workflow-run-reads.ts:26-40](), [packages/core/src/db/workflow-events.ts:168-170](), [packages/core/src/db/adapters/postgres.ts:26-37]()

### 1. Workflow Runs and Resume Logic
Workflow execution states are maintained in `remote_agent_workflow_runs`. 
- **Orphaned Run Detection:** Runs stuck in `running` status with no heartbeat activity become eligible for resume via dedicated workflow status checkers [packages/core/src/db/workflow-run-reads.ts:112-123]().
- **Path Locking:** Prevents overlapping workflows on the same working path by checking active statuses (`pending`, `running`, `paused`) [packages/docs-web/src/content/docs/reference/database.md:99-106](). Sub-runs share parent workspace checkouts and are exempted from self-contention checks.

Sources: [packages/core/src/db/workflow-run-reads.ts:112-123](), [packages/docs-web/src/content/docs/reference/database.md:99-106]()

### 2. Workflow Events and Live Streaming
Granular step events are recorded via `insertWorkflowEvent` [packages/core/src/db/workflow-events.ts:87-105]() and `persistWorkflowEvent` [packages/core/src/db/workflow-events.ts:154-158](). Observability events use `createWorkflowEvent` as a non-blocking, fire-and-forget wrapper [packages/core/src/db/workflow-events.ts:110-129]().
- **Real-Time Dashboard Push:** On PostgreSQL, an `AFTER INSERT` trigger calls `pg_notify` on `remote_agent_workflow_events` inserts, waking up the database listener to stream live telemetry to the Web UI without polling lag [packages/core/src/db/adapters/postgres.ts:26-37]().

Sources: [packages/core/src/db/workflow-events.ts:87-158](), [packages/core/src/db/adapters/postgres.ts:26-37]()

### 3. JSON Serialization and Robust Parsing
Because SQLite stores JSON structures as plain `TEXT` while PostgreSQL supports native `JSONB`, query modules implement robust parsing wrappers (such as `parseEventRow`) that safely handle malformed JSON strings by falling back to empty objects, ensuring polling loops and dashboards do not crash on corrupted audit records [packages/core/src/db/workflow-events.ts:55-66]().

Sources: [packages/core/src/db/workflow-events.ts:55-66]()

---

# Page: Paths, Logging and Telemetry

# Paths, Logging and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/prime-isolation.md](.claude/commands/prime-isolation.md)
- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [packages/cli/src/commands/inspect-chat-plugin.integration.test.ts](packages/cli/src/commands/inspect-chat-plugin.integration.test.ts)
- [packages/cli/src/commands/workflow-isolation.ts](packages/cli/src/commands/workflow-isolation.ts)
- [packages/core/src/config/config-loader.test.ts](packages/core/src/config/config-loader.test.ts)
- [packages/core/src/config/config-loader.ts](packages/core/src/config/config-loader.ts)
- [packages/core/src/config/config-types.ts](packages/core/src/config/config-types.ts)
- [packages/core/src/providers/inspect-provider-plugin.test.ts](packages/core/src/providers/inspect-provider-plugin.test.ts)
- [packages/docs-web/src/content/docs/reference/archon-directories.md](packages/docs-web/src/content/docs/reference/archon-directories.md)
- [packages/docs-web/src/content/docs/reference/configuration.md](packages/docs-web/src/content/docs/reference/configuration.md)
- [packages/docs-web/src/content/docs/reference/security.md](packages/docs-web/src/content/docs/reference/security.md)
- [packages/git/src/errors.ts](packages/git/src/errors.ts)
- [packages/paths/src/archon-paths.ts](packages/paths/src/archon-paths.ts)
- [packages/paths/src/fixtures/zombie-process-group.c](packages/paths/src/fixtures/zombie-process-group.c)
- [packages/paths/src/index.ts](packages/paths/src/index.ts)
- [packages/paths/src/logger.test.ts](packages/paths/src/logger.test.ts)
- [packages/paths/src/plugin-process.test.ts](packages/paths/src/plugin-process.test.ts)
- [packages/paths/src/plugin-process.ts](packages/paths/src/plugin-process.ts)
- [packages/paths/src/process-owner.test.ts](packages/paths/src/process-owner.test.ts)
- [packages/paths/src/process-owner.ts](packages/paths/src/process-owner.ts)
- [packages/paths/src/server-discovery.test.ts](packages/paths/src/server-discovery.test.ts)
- [packages/paths/src/server-discovery.ts](packages/paths/src/server-discovery.ts)
- [packages/paths/src/telemetry.test.ts](packages/paths/src/telemetry.test.ts)
- [packages/paths/src/telemetry.ts](packages/paths/src/telemetry.ts)
- [packages/paths/src/windows-process-identity.test.ts](packages/paths/src/windows-process-identity.test.ts)
- [packages/paths/src/windows-process-identity.ts](packages/paths/src/windows-process-identity.ts)
- [packages/server/src/app-version.ts](packages/server/src/app-version.ts)
- [packages/server/src/index.boot.test.ts](packages/server/src/index.boot.test.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/routes/api.health.ts](packages/server/src/routes/api.health.ts)
- [packages/server/src/services/server-discovery.integration.test.ts](packages/server/src/services/server-discovery.integration.test.ts)
- [packages/workflows/src/dag/container-gate.test.ts](packages/workflows/src/dag/container-gate.test.ts)
- [packages/workflows/src/dag/container-gate.ts](packages/workflows/src/dag/container-gate.ts)
- [packages/workflows/src/dag/loop-scope.ts](packages/workflows/src/dag/loop-scope.ts)
- [packages/workflows/src/dag/run-layers-when.test.ts](packages/workflows/src/dag/run-layers-when.test.ts)
- [packages/workflows/src/logger.test.ts](packages/workflows/src/logger.test.ts)
- [packages/workflows/src/logger.ts](packages/workflows/src/logger.ts)
- [packages/workflows/src/node-event-write.test.ts](packages/workflows/src/node-event-write.test.ts)
- [packages/workflows/src/node-event-write.ts](packages/workflows/src/node-event-write.ts)
- [packages/workflows/src/node-event-write.type-test.ts](packages/workflows/src/node-event-write.type-test.ts)
- [scripts/mock-module-baseline.json](scripts/mock-module-baseline.json)

</details>



This page documents the structural foundation of the Archon engine located in `@archon/paths` and its supporting subsystems: the `ARCHON_HOME` filesystem layout, project identity and storage key resolution, startup environment sanitization (`stripCwdEnv`), bundled-build detection, install manifests, workflow JSONL execution logging, keep-awake mechanisms, and anonymous telemetry reporting via PostHog.

---

## 1. The `@archon/paths` Subsystem & Directory Layout

Archon centralizes all path resolution, filesystem defaults, and directory structures inside the `@archon/paths` package (`packages/paths/src/archon-paths.ts`) [packages/paths/src/archon-paths.ts:1-25](). The filesystem layout adapts dynamically based on whether Archon runs natively on a local host or inside a Docker container.

### Directory Architecture

```
~/.archon/ (or /.archon/ in Docker)
├── workspaces/<project>/              # Project-centric layout container
│   ├── source/                        # Clone or symlink -> local path (repo kinds only)
│   ├── worktrees/                     # Git worktrees for this project (repo kinds only)
│   ├── artifacts/                     # Workflow run output — NEVER in git
│   │   ├── runs/<run-id>/             # $ARTIFACTS_DIR for a specific run
│   │   │   ├── .archon/node-output-spills/ # Engine-owned oversized shell handoffs
│   │   │   ├── .archon/scratch/        # Ephemeral checkouts and installs (removed post-run)
│   │   │   └── nodes/                 # Typed output sidecars (<id>.md + <id>.meta.json)
│   │   ├── scopes/<workflow>/<scope>/ # Cross-invocation persisted session state
│   │   └── uploads/<conv-id>/         # Web UI ephemeral file uploads
│   ├── logs/<run-id>.jsonl            # JSONL execution transcript per workflow run
│   ├── state/                         # $STATE_DIR — cross-run workflow memory, per-project
│   └── workflow-source/runs/<run-id>/ # Frozen workflow source YAML executed by run
├── workflows/  commands/  scripts/    # Home-scoped ("global") custom definitions
├── temp/                              # Ephemeral scratch dirs (removed when run ends)
├── worktrees/                         # Legacy global fallback worktrees
├── plugins/                           # Installed plugins, executables, and packs
├── install.json                       # Last compiled CLI binary discovery manifest
└── config.yaml                        # Global user configuration file
```

The Archon home directory is resolved dynamically by `getArchonHome()`, which detects containerization via `isDocker()` or falls back to `~/.archon` (or the `ARCHON_HOME` environment variable) [packages/paths/src/archon-paths.ts:1-26]().

### Diagram: Directory Resolution Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    NL1["ContainerEnvironment"] -->|Docker Check| NC1["DockerRootVolume"]
    NL2["LocalUserHome"] -->|Default Home| NC2["UserProfileDirectory"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CE1["isDocker()"] -->|true| CE2["/.archon"]
    CE1 -->|false| CE3["getArchonHome()"]
    CE3 -->|ARCHON_HOME set| CE4["expandTilde()"]
    CE3 -->|Default| CE5["join(homedir(), '.archon')"]
    CE2 --> CE6["getArchonWorkspacesPath()"]
    CE5 --> CE6
    CE6 --> CE7["resolveProjectStorageKey()"]
    CE7 --> CE8["getProjectStoragePaths()"]
    end

    NL1 ==> CE1
    NL2 ==> CE3

    classDef default stroke:#000,fill:none;
```
Sources: `packages/paths/src/archon-paths.ts`, `packages/docs-web/src/content/docs/reference/archon-directories.md`

---

## 2. Project Storage Keys & Canonical Path Resolution

To prevent collisions between different repositories and working directories, Archon maps codebases and local folders into deterministic workspace storage keys using `resolveProjectStorageKey()` and `getProjectStoragePaths()` [packages/paths/src/archon-paths.ts:28-34]().

### Project Storage Key Categories
The project storage key structure distinguishes four distinct project identities:
1. **Registered Repo with Remote**: `<owner>/<repo>`
2. **Local Git Repo (No Remote)**: `_local/<basename>`
3. **Folder Project (Non-Git)**: `_folder/<slug>`
4. **Unregistered Working Directory**: `@cwd/<basename>-<digest>`

### Path Canonicalization
To guarantee exact-string database lookups in database schemas, path strings are canonicalized via `canonicalizeProjectPath()`. This function expands tildes, resolves absolute paths, and invokes realpath resolution to normalize Windows 8.3 short-name components or symbolic link variations [packages/paths/src/archon-paths.ts:28-34]().

### Diagram: Project Identity to Workspace Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    NLS1["ProjectRootDirectory"] -->|Absolute Path| CES1["canonicalizeProjectPath()"]
    NLS2["GitRemoteIdentity"] -->|Repo Identifier| CES2["resolveRepoProjectIdentity()"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CES1 --> CES3["realpath()"]
    CES2 --> CES4["resolveProjectStorageKey()"]
    CES3 --> CES4
    CES4 -->|HasRemote| C["owner/repo"]
    CES4 -->|NoRemote| D["_local/basename"]
    CES4 -->|FolderProject| E["_folder/slug"]
    CES4 -->|Fallback| F["_cwd/basename-digest"]
    
    C --> G["getProjectStoragePaths()"]
    D --> G
    E --> G
    F --> G
    end

    NLS1 ==> CES1
    NLS2 ==> CES2

    classDef default stroke:#000,fill:none;
```
Sources: `packages/paths/src/archon-paths.ts`

---

## 3. Startup Boot Sanitization (`stripCwdEnv`) & Bundled Builds

Before any modules initialize or environment variables are read, server boots execute environment sanitization via `@archon/paths/strip-cwd-env-boot` [packages/server/src/index.ts:6-10]().

### `stripCwdEnv` Mechanics
1. **CWD `.env` Leak Prevention**: Bun automatically loads `.env`, `.env.local`, `.env.development`, and `.env.production` from the current working directory upon startup. When executing Archon inside a target repository, target repo environment variables can leak into the orchestrator. `stripCwdEnv` parses these files without injecting them into `process.env`, then explicitly purges those keys [packages/server/src/index.ts:6-10]().
2. **Nested Session Marker Stripping**: When launched from within a parent terminal session, markers such as `CLAUDECODE` and `CLAUDE_CODE_*` are cleaned from `process.env` to prevent nested-session deadlocks.
3. **Debugger Leak Suppression**: Environment variables like `NODE_OPTIONS`, `VSCODE_INSPECTOR_OPTIONS`, and `BUN_INSPECT_*` are purged to prevent spawned child processes from binding parent debug ports and causing port collision crash loops.

### Bundled Builds & Install Manifests
Build-time constants (`BUNDLED_IS_BINARY`, `BUNDLED_VERSION`, `BUNDLED_GIT_COMMIT`, `BUNDLED_WEB_DIST_SHA256`) are compiled in via build scripts and exported from `@archon/paths` [packages/paths/src/index.ts:108-115](). Additionally, `refreshCompiledInstallManifest()` maintains `install.json` inside `ARCHON_HOME` to track the absolute path and version of the currently active binary [packages/paths/src/index.ts:117-120]().

Sources: `packages/server/src/index.ts`, `packages/paths/src/index.ts`

---

## 4. Workflow Execution Logging (`@archon/workflows/logger`)

Every workflow execution emits structured JSONL events into `${ARCHON_HOME}/workspaces/<project>/logs/{workflow-id}.jsonl` via workflow loggers.

### The `WorkflowEvent` Schema
Each record in the JSONL log corresponds to a structured event:

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | string | Event kind (`workflow_start`, `workflow_complete`, `workflow_error`, `assistant`, `tool`, `node_start`, `node_complete`, `node_skipped`, `node_error`, `watchdog_reset`, `exec_output`) |
| `workflow_id` | string | Unique run identifier |
| `workflow_name` | string? | Human-readable workflow title |
| `step` | string? | Target node identifier in the DAG |
| `content` | string? | Message body or prompt payload |
| `tool_name` | string? | Invoked tool name (`tool` events) |
| `tokens` | object? | Token metrics (`input`, `output`, `cacheRead`, `cacheWrite`) |
| `cost_usd` | number? | Reported API cost in USD |
| `duration_ms` | number? | Execution duration in milliseconds |
| `ts` | string | ISO timestamp of event occurrence |

### Log Writing Pipeline
Event emitters ensure thread-safe directory creation and append serialized JSON strings followed by a newline. Write failures log a warning to the root logger once per session but never throw or block workflow progression.

### Diagram: Execution Logging Sink Pipeline
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
    A["logWorkflowEvent()"] --> B["mkdir(dirname(logPath))"]
    A --> C["JSON.stringify(fullEvent)"]
    C --> D["appendFile(logPath)"]
    D --> E["JSONLFile"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `packages/workflows/src/logger.ts`, `packages/paths/src/index.ts`

---

## 5. Keep-Awake & Execution Resiliency

During long-running AI code generation phases or subprocess invocations, operating systems may enter low-power sleep states. Archon integrates idle detection and watchdog mechanisms to prevent hung or unresponsive processes from freezing workflow DAG execution.

### Step Idle Timeout & Watchdog Resets
The execution engine tracks token and chunk streams via watchdog utilities (`WatchdogResetRecorder`), logging `watchdog_reset` events when message streams remain active past threshold periods without stalling. This ensures active operations are monitored while stalled child processes trigger clean exits and watchdog recovery events.

Sources: `packages/workflows/src/logger.ts`, `packages/server/src/index.ts`

---

## 6. Anonymous Telemetry & PostHog Integration

Archon collects a minimal set of anonymous telemetry events via PostHog to track active installations, feature usage, and aggregate run outcomes [packages/paths/src/index.ts:135-168]().

### Privacy Invariants
Every emitted event enforces strict privacy controls:
- `$process_person_profile: false` prevents the creation of PostHog person profiles.
- `$ip: ''` strips source IP addresses at ingest.
- **Categorical Data Only**: No code, prompts, message contents, conversation IDs, local file paths, or custom workflow names are ever transmitted. Workflow names for custom user DAGs are sanitized to `"custom"`.

### Captured Events
- `archon_started` (emitted once per process boot) [packages/paths/src/index.ts:138]().
- `archon_active` (daily server heartbeat) [packages/paths/src/index.ts:139]().
- `workflow_invoked` / `workflow_completed` / `workflow_failed` / `workflow_cancelled` [packages/paths/src/index.ts:137]().
- `chat_turn_handled` (direct AI chat interactions) [packages/paths/src/index.ts:140]().
- `workflow_approval_resolved` (human gate decision tracking) [packages/paths/src/index.ts:142]().
- `codebase_registered` (aggregate count only) [packages/paths/src/index.ts:143]().

### Opt-Out Sentinels
Telemetry is disabled automatically if any of the following conditions are met:
- `ARCHON_TELEMETRY_DISABLED=1`
- `DO_NOT_TRACK=1`
- `CI=true`
- `POSTHOG_API_KEY` set to `off`, `0`, `false`, `disabled`, or an empty string.

Sources: `packages/paths/src/index.ts`, `packages/server/src/index.ts`

---

# Page: Workflow Engine

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/db/workflows.resume-cas.integration.test.ts](packages/core/src/db/workflows.resume-cas.integration.test.ts)
- [packages/core/src/db/workflows.ts](packages/core/src/db/workflows.ts)
- [packages/core/src/workflows/store-adapter.test.ts](packages/core/src/workflows/store-adapter.test.ts)
- [packages/core/src/workflows/store-adapter.ts](packages/core/src/workflows/store-adapter.ts)
- [packages/workflows/src/dag-executor.test.ts](packages/workflows/src/dag-executor.test.ts)
- [packages/workflows/src/dag-executor.ts](packages/workflows/src/dag-executor.ts)
- [packages/workflows/src/executor.ts](packages/workflows/src/executor.ts)
- [packages/workflows/src/include-expander.test.ts](packages/workflows/src/include-expander.test.ts)
- [packages/workflows/src/include-expander.ts](packages/workflows/src/include-expander.ts)
- [packages/workflows/src/loader.test.ts](packages/workflows/src/loader.test.ts)
- [packages/workflows/src/loader.ts](packages/workflows/src/loader.ts)
- [packages/workflows/src/schemas/dag-node.ts](packages/workflows/src/schemas/dag-node.ts)
- [packages/workflows/src/schemas/index.ts](packages/workflows/src/schemas/index.ts)
- [packages/workflows/src/schemas/workflow-run.ts](packages/workflows/src/schemas/workflow-run.ts)
- [packages/workflows/src/script-node-deps.test.ts](packages/workflows/src/script-node-deps.test.ts)
- [packages/workflows/src/store.ts](packages/workflows/src/store.ts)
- [packages/workflows/src/workflow-discovery.ts](packages/workflows/src/workflow-discovery.ts)

</details>



The Archon Workflow Engine, located in the `@archon/workflows` package, is a Directed Acyclic Graph (DAG) execution system designed for AI-driven coding agents and deterministic task orchestration [packages/workflows/src/executor.ts:1-75](). It handles the discovery, parsing, validation, execution, and testing of multi-step workflows across isolated environments.

## System Overview

The workflow engine coordinates between YAML-defined specifications, the underlying AI provider adapters, and system storage ports. The following diagram illustrates how natural language workflow definitions translate into concrete code execution entities.

**Workflow Initialization and Dispatch**
```mermaid
graph TD
    YAML["Workflow YAML (.archon/workflows/*.yaml)"] -- "parseWorkflow()" --> WD["WorkflowDefinition"]
    WD -- "executeWorkflow()" --> WE["Workflow Engine (executor.ts)"]
    
    subgraph "Execution Context"
        WE -- "createWorkflowRun()" --> DB[("IWorkflowStore (store.ts)")]
        WE -- "prepareRunPaths()" --> Paths["Artifacts & Logs Paths"]
    end
    
    WE -- "executeDagWorkflow()" --> DAG["DAG Executor (dag-executor.ts)"]
    
    subgraph "Node Execution Loop"
        DAG -- "runLayers()" --> Layers["Execution Layers"]
        Layers -- "Promise.allSettled()" --> Exec["Node Execution"]
    end
    
    Exec -- "sendQuery()" --> AI["IAgentProvider (claude, codex, etc)"]
    Exec -- "execFileAsync()" --> Shell["System Shell (@archon/git)"]
```
Sources: [packages/workflows/src/executor.ts:1-75](), [packages/workflows/src/dag-executor.ts:1-124](), [packages/workflows/src/loader.ts:135-194](), [packages/workflows/src/store.ts:129-171]()

---

## Sub-Topics and Child Pages

### 3.1 DAG Executor
The DAG executor resolves workflow dependency graphs into topological layers and runs independent nodes concurrently using `Promise.allSettled` [packages/workflows/src/dag-executor.ts:4-55](). It manages trigger rules, condition evaluation, output-ref resolution (`$nodeId.output`), artifacts, idle timeouts, retries, resume semantics, sub-runs, and the store seam [packages/workflows/src/dag-executor.ts:50-120]().

For details, see [DAG Executor](#3.1).

Sources: [packages/workflows/src/dag-executor.ts:4-120](), [packages/workflows/src/dag-executor.test.ts:30-47]()

### 3.2 Node Types and Schemas
Every step in a workflow schema validates against strict Zod definitions implemented across node modules [packages/workflows/src/schemas/dag-node.ts:1-45](). The engine supports agent nodes, execution/script nodes, loops, loop groups, gate/approval nodes, waits, halts, and workflow sub-runs with model bindings and structured outputs [packages/workflows/src/schemas/dag-node.ts:135-151]().

For details, see [Node Types and Schemas](#3.2).

Sources: [packages/workflows/src/schemas/dag-node.ts:1-158](), [packages/workflows/src/loader.ts:135-194]()

### 3.3 Workflow Discovery, Includes and Bundled Defaults
Workflows are discovered via a three-tier system: bundled defaults embedded in binaries, global user workflows in `~/.archon/workflows/`, and project-specific `.archon/workflows/` directories [packages/workflows/src/workflow-discovery.ts:50-86](). The loader handles include expansion via `expandWorkflowIncludes` and workflow-source capture [packages/workflows/src/include-expander.ts:120-146]().

For details, see [Workflow Discovery, Includes and Bundled Defaults](#3.3).

Sources: [packages/workflows/src/workflow-discovery.ts:50-121](), [packages/workflows/src/include-expander.ts:120-146]()

### 3.4 Authoring Workflows and Commands
Workflows are authored in YAML with structural declarations, dependencies, inputs, variables, `when:` conditions, output formats, hooks, script nodes, and loops [packages/workflows/src/loader.test.ts:71-90](). Commands are markdown prompt templates that define agent tasks.

For details, see [Authoring Workflows and Commands](#3.4).

Sources: [packages/workflows/src/loader.test.ts:71-185](), [packages/workflows/src/loader.ts:71-116]()

### 3.5 Dry Run and Fixture Testing
The engine provides `dryRunWorkflow`, `DryRunStubs` scaffolding, and the `archon workflow test` fixture runner to validate workflow structures and execute test scenarios without invoking live AI models [packages/workflows/src/dag-executor.ts:100-130](). It handles exec-code workspaces and tolerated missing stubs on `all_done` joins.

For details, see [Dry Run and Fixture Testing](#3.5).

Sources: [packages/workflows/src/dag-executor.ts:100-130](), [packages/workflows/src/loader.test.ts:1-30]()

### 3.6 The SDLC Workflow Pack
Archon includes a built-in SDLC pack under `.archon/workflows/sdlc` covering plan, triage, investigate, implement, validate, review, deliver, ship, and upkeep queues [packages/workflows/src/executor.ts:1-75](). It incorporates specialist review lenses, gates, correction loops, outcome scripts, and fork-safe PR rules.

For details, see [The SDLC Workflow Pack](#3.6).

Sources: [packages/workflows/src/executor.ts:1-75](), [packages/workflows/src/workflow-discovery.ts:50-86]()

### 3.7 Workflow Packs, Plugins and Marketplace
Archon supports installable workflow packs and plugins managed via the `@archon/plugin-manifest` schema and store, the `archon plugin install` CLI command, the `plugins/` directory of bundled plugin binaries, and marketplace validation scripts [packages/workflows/src/workflow-discovery.ts:128-155]().

For details, see [Workflow Packs, Plugins and Marketplace](#3.7).

Sources: [packages/workflows/src/workflow-discovery.ts:128-155](), [packages/workflows/src/store.ts:60-72]()

### 3.8 Attention Queue, Triggers and Run Ownership
Archon manages paused runs through an attention queue (`attention-watch`, store conformance, file-store), a run-attention router, live-owner/process-tree tracking, run stop bounds, and workflow triggers (`archon trigger`, webhook source plugins) [packages/core/src/db/workflows.ts:34-43]().

For details, see [Attention Queue, Triggers and Run Ownership](#3.8).

Sources: [packages/core/src/db/workflows.ts:34-67](), [packages/workflows/src/dag-executor.ts:1-50]()

---

## AI Provider Integration

**Code Entity Mapping: AI Orchestration**
```mermaid
classDiagram
    class IAgentProvider {
        <<interface>>
        +sendQuery(options) AsyncGenerator
        +getCapabilities() ProviderCapabilities
    }
    class ExecuteDagWorkflowOptions {
        +workflow ResolvedWorkflow
        +deps WorkflowDeps
        +platform IWorkflowPlatform
    }
    class executeDagWorkflow {
        +executeDagWorkflow(options) Promise
    }
    class IWorkflowStore {
        <<interface>>
        +createWorkflowRun()
        +completeWorkflowRun()
    }

    executeDagWorkflow ..> ExecuteDagWorkflowOptions : accepts
    executeDagWorkflow ..> IAgentProvider : uses via deps.getAgentProvider()
    executeDagWorkflow ..> IWorkflowStore : updates run state via deps.store
    IAgentProvider <|-- ClaudeProvider : implements
    IAgentProvider <|-- CodexProvider : implements
```
Sources: [packages/workflows/src/dag-executor.ts:64-107](), [packages/workflows/src/store.ts:129-171]()

---

# Page: DAG Executor

# DAG Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/db/workflow-events.resume.integration.test.ts](packages/core/src/db/workflow-events.resume.integration.test.ts)
- [packages/core/src/db/workflow-events.sqlite.integration.test.ts](packages/core/src/db/workflow-events.sqlite.integration.test.ts)
- [packages/core/src/db/workflows.resume-cas.integration.test.ts](packages/core/src/db/workflows.resume-cas.integration.test.ts)
- [packages/core/src/db/workflows.ts](packages/core/src/db/workflows.ts)
- [packages/core/src/orchestrator/chat-context.test.ts](packages/core/src/orchestrator/chat-context.test.ts)
- [packages/core/src/orchestrator/chat-context.ts](packages/core/src/orchestrator/chat-context.ts)
- [packages/core/src/workflows/store-adapter.test.ts](packages/core/src/workflows/store-adapter.test.ts)
- [packages/core/src/workflows/store-adapter.ts](packages/core/src/workflows/store-adapter.ts)
- [packages/docs-web/src/content/docs/reference/node-execution.md](packages/docs-web/src/content/docs/reference/node-execution.md)
- [packages/git/src/remote-branches.ts](packages/git/src/remote-branches.ts)
- [packages/workflows/src/artifact-writes.test.ts](packages/workflows/src/artifact-writes.test.ts)
- [packages/workflows/src/artifact-writes.ts](packages/workflows/src/artifact-writes.ts)
- [packages/workflows/src/artifacts-index.test.ts](packages/workflows/src/artifacts-index.test.ts)
- [packages/workflows/src/artifacts-index.ts](packages/workflows/src/artifacts-index.ts)
- [packages/workflows/src/dag-executor.test.ts](packages/workflows/src/dag-executor.test.ts)
- [packages/workflows/src/dag-executor.ts](packages/workflows/src/dag-executor.ts)
- [packages/workflows/src/dag-resume-snapshot.ts](packages/workflows/src/dag-resume-snapshot.ts)
- [packages/workflows/src/dag-resume-usage.test.ts](packages/workflows/src/dag-resume-usage.test.ts)
- [packages/workflows/src/dag/loop-completion.ts](packages/workflows/src/dag/loop-completion.ts)
- [packages/workflows/src/dag/node-output.ts](packages/workflows/src/dag/node-output.ts)
- [packages/workflows/src/dag/nodes/agent/__tests__/agent-rate-limits.ts](packages/workflows/src/dag/nodes/agent/__tests__/agent-rate-limits.ts)
- [packages/workflows/src/dag/nodes/agent/sessions.test.ts](packages/workflows/src/dag/nodes/agent/sessions.test.ts)
- [packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out-instance.ts](packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out-instance.ts)
- [packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out-join.ts](packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out-join.ts)
- [packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out-recovery.test.ts](packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out-recovery.test.ts)
- [packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out.test.ts](packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out.test.ts)
- [packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out.ts](packages/workflows/src/dag/nodes/compose-fan-out/compose-fan-out.ts)
- [packages/workflows/src/dag/nodes/exec/bash.ts](packages/workflows/src/dag/nodes/exec/bash.ts)
- [packages/workflows/src/dag/nodes/exec/script.test.ts](packages/workflows/src/dag/nodes/exec/script.test.ts)
- [packages/workflows/src/dag/nodes/exec/script.ts](packages/workflows/src/dag/nodes/exec/script.ts)
- [packages/workflows/src/dag/nodes/loop-group/iteration.ts](packages/workflows/src/dag/nodes/loop-group/iteration.ts)
- [packages/workflows/src/dag/nodes/loop-group/loop-group-completion-resume.test.ts](packages/workflows/src/dag/nodes/loop-group/loop-group-completion-resume.test.ts)
- [packages/workflows/src/dag/nodes/loop-group/loop-group-interactive.test.ts](packages/workflows/src/dag/nodes/loop-group/loop-group-interactive.test.ts)
- [packages/workflows/src/dag/nodes/loop-group/loop-group-state.ts](packages/workflows/src/dag/nodes/loop-group/loop-group-state.ts)
- [packages/workflows/src/dag/nodes/loop-group/loop-group.test.ts](packages/workflows/src/dag/nodes/loop-group/loop-group.test.ts)
- [packages/workflows/src/dag/nodes/loop-group/loop-group.ts](packages/workflows/src/dag/nodes/loop-group/loop-group.ts)
- [packages/workflows/src/dag/nodes/loop-group/previous-iteration.test.ts](packages/workflows/src/dag/nodes/loop-group/previous-iteration.test.ts)
- [packages/workflows/src/dag/nodes/loop-group/resume.ts](packages/workflows/src/dag/nodes/loop-group/resume.ts)
- [packages/workflows/src/dag/nodes/loop-group/until-bash.ts](packages/workflows/src/dag/nodes/loop-group/until-bash.ts)
- [packages/workflows/src/dag/nodes/loop/iteration-stream.ts](packages/workflows/src/dag/nodes/loop/iteration-stream.ts)
- [packages/workflows/src/dag/nodes/loop/iteration.ts](packages/workflows/src/dag/nodes/loop/iteration.ts)
- [packages/workflows/src/dag/nodes/loop/loop-completion.test.ts](packages/workflows/src/dag/nodes/loop/loop-completion.test.ts)
- [packages/workflows/src/dag/nodes/loop/loop-interactive.test.ts](packages/workflows/src/dag/nodes/loop/loop-interactive.test.ts)
- [packages/workflows/src/dag/nodes/loop/loop-state.ts](packages/workflows/src/dag/nodes/loop/loop-state.ts)
- [packages/workflows/src/dag/nodes/loop/loop.test.ts](packages/workflows/src/dag/nodes/loop/loop.test.ts)
- [packages/workflows/src/dag/nodes/loop/loop.ts](packages/workflows/src/dag/nodes/loop/loop.ts)
- [packages/workflows/src/dag/nodes/workflow/workflow.ts](packages/workflows/src/dag/nodes/workflow/workflow.ts)
- [packages/workflows/src/dag/persisted-node-output.test.ts](packages/workflows/src/dag/persisted-node-output.test.ts)
- [packages/workflows/src/dag/references.test.ts](packages/workflows/src/dag/references.test.ts)
- [packages/workflows/src/dag/references.ts](packages/workflows/src/dag/references.ts)
- [packages/workflows/src/dag/retry.ts](packages/workflows/src/dag/retry.ts)
- [packages/workflows/src/dag/run-context.ts](packages/workflows/src/dag/run-context.ts)
- [packages/workflows/src/dag/run-layers-node-output.test.ts](packages/workflows/src/dag/run-layers-node-output.test.ts)
- [packages/workflows/src/dag/run-layers-resume.test.ts](packages/workflows/src/dag/run-layers-resume.test.ts)
- [packages/workflows/src/dag/run-layers.ts](packages/workflows/src/dag/run-layers.ts)
- [packages/workflows/src/dag/run-terminal.ts](packages/workflows/src/dag/run-terminal.ts)
- [packages/workflows/src/dag/shell-quote.ts](packages/workflows/src/dag/shell-quote.ts)
- [packages/workflows/src/dry-run/loop-completion.ts](packages/workflows/src/dry-run/loop-completion.ts)
- [packages/workflows/src/executor.ts](packages/workflows/src/executor.ts)
- [packages/workflows/src/include-expander.test.ts](packages/workflows/src/include-expander.test.ts)
- [packages/workflows/src/include-expander.ts](packages/workflows/src/include-expander.ts)
- [packages/workflows/src/loader.test.ts](packages/workflows/src/loader.test.ts)
- [packages/workflows/src/loader.ts](packages/workflows/src/loader.ts)
- [packages/workflows/src/node-record-reader.test.ts](packages/workflows/src/node-record-reader.test.ts)
- [packages/workflows/src/node-record-reader.ts](packages/workflows/src/node-record-reader.ts)
- [packages/workflows/src/run-terminal-telemetry.test.ts](packages/workflows/src/run-terminal-telemetry.test.ts)
- [packages/workflows/src/run-terminal-telemetry.ts](packages/workflows/src/run-terminal-telemetry.ts)
- [packages/workflows/src/schemas-loop.test.ts](packages/workflows/src/schemas-loop.test.ts)
- [packages/workflows/src/schemas/dag-node.ts](packages/workflows/src/schemas/dag-node.ts)
- [packages/workflows/src/schemas/index.ts](packages/workflows/src/schemas/index.ts)
- [packages/workflows/src/schemas/node-artifact.ts](packages/workflows/src/schemas/node-artifact.ts)
- [packages/workflows/src/schemas/workflow-run.ts](packages/workflows/src/schemas/workflow-run.ts)
- [packages/workflows/src/script-node-deps.test.ts](packages/workflows/src/script-node-deps.test.ts)
- [packages/workflows/src/store.ts](packages/workflows/src/store.ts)
- [packages/workflows/src/store/resume-snapshot.ts](packages/workflows/src/store/resume-snapshot.ts)
- [packages/workflows/src/utils/tool-formatter.ts](packages/workflows/src/utils/tool-formatter.ts)
- [packages/workflows/src/workflow-discovery.ts](packages/workflows/src/workflow-discovery.ts)

</details>



The DAG (Directed Acyclic Graph) Executor is the core workflow execution engine of Archon, located in `packages/workflows/src/dag-executor.ts`. Its primary responsibility is to process parsed workflow definitions, resolve node dependency graphs, orchestrate concurrent node execution within topological layers, evaluate trigger rules and `when` conditions, resolve variable and output references, enforce idle timeouts and retries, manage recursive sub-runs, and interface with the persistence layer through the `IWorkflowStore` storage seam.

Sources: [packages/workflows/src/dag-executor.ts:1-10]()

## Topological Layer Resolution

The executor processes workflow definitions by organizing nodes into discrete topological layers via the graph planning phase. This ensures that any node is executed strictly after all of its upstream dependencies (`depends_on`) have finished.

1. **Dependency Analysis**: The engine analyzes graph structures to detect cycles and validate that all `depends_on` declarations resolve correctly [packages/workflows/src/loader.ts:112-130]().
2. **Layering**: Nodes with zero unresolved dependencies form the initial layer. Subsequent layers are resolved iteratively as parent nodes complete [packages/workflows/src/dag-executor.ts:125-143]().
3. **Concurrency**: All independent nodes within a single topological layer execute concurrently via `runLayers` and settlement groups [packages/workflows/src/dag-executor.ts:43-43](), [packages/workflows/src/dag/run-layers.ts:1-25]().

### Diagram: Topological Layering and Execution Flow (Code Entity Mapping)

```mermaid
graph TD
    YAML["WorkflowDefinition"] -->|parseWorkflow| Loader["parseWorkflow() loader.ts"]
    Loader -->|expandWorkflowIncludes| Expander["expandWorkflowIncludes() include-expander.ts"]
    Expander -->|planGraph| Planner["planGraph() graph-plan.ts"]
    Planner -->|executeDagWorkflow| Executor["executeDagWorkflow() dag-executor.ts"]
    
    subgraph LayerExecution ["Topological Layer Execution"]
        Executor -->|runLayers| LayerRunner["runLayers() run-layers.ts"]
        LayerRunner -->|Parallel Execution| Settled["Promise.allSettled()"]
        Settled -->|Per-Node| NodeRunner["executeNodeInternal() dag-executor.ts"]
    end

    NodeRunner -->|Evaluate| Cond["evaluateCondition() condition-evaluator.ts"]
    NodeRunner -->|Resolve| OutputRef["resolveNodeOutputField() output-ref.ts"]
```
Sources: [packages/workflows/src/dag-executor.ts:103-143](), [packages/workflows/src/dag/run-layers.ts:1-30](), [packages/workflows/src/loader.ts:132-170](), [packages/workflows/src/include-expander.ts:125-146]()

## Trigger Rules and Conditions

The executor supports advanced conditional branching and completion aggregation via `trigger_rule` and `when` expressions.

| Trigger Rule | Description |
| :--- | :--- |
| `all_success` | (Default) Executes only if all dependencies finished with `state: 'completed'`. |
| `one_success` | Executes if at least one dependency finished with `state: 'completed'`. |
| `none_failed_min_one_success` | Executes if no dependencies failed and at least one succeeded. |
| `all_done` | Executes regardless of dependency success or failure, as long as all upstream nodes have finished. |

Before a node starts, the executor evaluates its `when` condition using conditional evaluation logic. This evaluates boolean logic, comparisons, and structured field accesses against upstream node results.

Sources: [packages/workflows/src/dag-executor.ts:1-50](), [packages/workflows/src/schemas/dag-node.ts:88-94]()

## Output-Ref Resolution and Substitution

The engine performs dynamic value substitution across two passes:
1. **Global Variables**: Replaces variables such as `$ARGUMENTS`, `$BASE_BRANCH`, `$WORKFLOW_ID`, `$ARTIFACTS_DIR`, and `$DOCS_DIR`.
2. **Node Output Refs**: Replaces references like `$node_id.output` or `$node_id.output.field` using `substituteNodeOutputRefs` [packages/workflows/src/dag-executor.ts:34-34]().

For typed outputs (`output_format`), `resolveNodeOutputField` enforces strict schema validation. Accessing an undeclared field throws an output reference error [packages/workflows/src/dag-executor.ts:34-34]().

Sources: [packages/workflows/src/dag-executor.ts:34-34](), [packages/workflows/src/output-ref.ts:1-20]()

## Artifacts and State Persistence

Every completed node writes its output artifacts, persisting them under run-scoped artifact directories. Downstream steps or operators can inspect inputs and outputs through the artifact index subsystem.

Sources: [packages/workflows/src/dag-executor.ts:64-97](), [packages/workflows/src/artifacts-index.ts:1-15]()

## Idle Timeouts and Retries

To prevent hanging tasks (such as stalled connections or non-responsive agent streams), node executions are wrapped with idle timeout monitors and provider limit deadline resolvers.
- **Reset Mechanics**: Timers reset upon receiving streamed message chunks. If the timeout threshold triggers, an abort signal terminates the execution context.
- **Error Classification**: Errors are classified into categories. Transient failures trigger automatic retries according to the node's retry policy.

Sources: [packages/workflows/src/dag-executor.ts:11-15](), [packages/workflows/src/dag-executor.ts:123-133]()

## Workflow Resume and Sub-Runs

### Resume Execution
When a paused or interrupted workflow resumes, `restoreRunState` queries the store for completed nodes and previously saved sessions to hydrate the execution snapshot [packages/workflows/src/dag-executor.ts:125-132](). Already-completed nodes are bypassed, while active or unstarted nodes continue from their saved execution state.

### Sub-Runs
The engine supports `workflow:` node types that trigger child workflow runs recursively [packages/workflows/src/schemas/workflow-node.ts:1-20](). The parent executor invokes `runChildWorkflow`, which provisions a child run via `IWorkflowStore`, stages source captures, and executes a nested instance of `executeDagWorkflow` [packages/workflows/src/executor.ts:1-13](), [packages/workflows/src/store.ts:78-92]().

### Diagram: Sub-Run and Store Seam Architecture (Code Entity Mapping)

```mermaid
sequenceDiagram
    participant Ex as "executeDagWorkflow() dag-executor.ts"
    participant St as "IWorkflowStore store.ts"
    participant Sub as "runChildWorkflow() child-runs.ts"
    
    Ex->>St: "findChildRuns(parentRunId)"
    St-->>Ex: "WorkflowRun[]"
    Ex->>Sub: "runChildWorkflow()"
    Sub->>St: "createWorkflowRun()"
    Sub->>Ex: "executeDagWorkflow() (Nested Sub-Run)"
    Ex-->>Sub: "ChildWorkflowOutcome"
    Sub->>St: "completeWorkflowRun()"
```
Sources: [packages/workflows/src/dag-executor.ts:103-133](), [packages/workflows/src/executor.ts:1-15](), [packages/workflows/src/store.ts:78-92]()

## The Executor/Store Seam

The workflow engine operates independently of concrete database implementations by depending entirely on the `IWorkflowStore` interface [packages/workflows/src/store.ts:129-150](). Concrete storage adapters handle run persistence, event logging, node sessions, and state recovery, allowing the DAG executor to remain pure and testable with in-memory mocks [packages/workflows/src/dag-executor.test.ts:10-28]().

Sources: [packages/workflows/src/dag-executor.test.ts:10-28](), [packages/workflows/src/store.ts:129-150]()

## Key Functions and Entities

| Entity / Function | Location | Responsibility |
| :--- | :--- | :--- |
| `executeDagWorkflow` | [packages/workflows/src/dag-executor.ts:103]() | Main entry point for executing a DAG workflow definition. |
| `runLayers` | [packages/workflows/src/dag/run-layers.ts:1]() | Groups workflow nodes into parallelizable execution tiers. |
| `restoreRunState` | [packages/workflows/src/dag/resume-state.ts:1]() | Rehydrates completed node outputs and session states on resume. |
| `evaluateCondition` | [packages/workflows/src/dag-executor.ts:1]() | Evaluates `when:` expressions for conditional execution branching. |
| `resolveNodeOutputField` | [packages/workflows/src/output-ref.ts:1]() | Enforces strict type checking and resolution for output references. |
| `runChildWorkflow` | [packages/workflows/src/child-runs.ts:1]() | Executes recursive child workflow runs under parent node contexts. |
| `IWorkflowStore` | [packages/workflows/src/store.ts:129]() | Storage trait interface defining workflow run and event persistence operations. |

Sources: [packages/workflows/src/dag-executor.ts:103](), [packages/workflows/src/dag/run-layers.ts:1](), [packages/workflows/src/dag/resume-state.ts:1](), [packages/workflows/src/output-ref.ts:1](), [packages/workflows/src/child-runs.ts:1](), [packages/workflows/src/store.ts:129]()

---

# Page: Node Types and Schemas

# Node Types and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config/run-config.test.ts](packages/core/src/config/run-config.test.ts)
- [packages/core/src/config/run-config.ts](packages/core/src/config/run-config.ts)
- [packages/core/src/services/attention-notices.ts](packages/core/src/services/attention-notices.ts)
- [packages/docs-web/src/content/docs/reference/workflow-language.md](packages/docs-web/src/content/docs/reference/workflow-language.md)
- [packages/git/src/refresh-worktree-index.test.ts](packages/git/src/refresh-worktree-index.test.ts)
- [packages/provider-contract/src/output-schema.test.ts](packages/provider-contract/src/output-schema.test.ts)
- [packages/provider-contract/src/output-schema.ts](packages/provider-contract/src/output-schema.ts)
- [packages/provider-contract/src/strict-output-schema.test.ts](packages/provider-contract/src/strict-output-schema.test.ts)
- [packages/provider-contract/src/strict-output-schema.ts](packages/provider-contract/src/strict-output-schema.ts)
- [packages/providers/src/claude/config.ts](packages/providers/src/claude/config.ts)
- [packages/providers/src/codex/config.ts](packages/providers/src/codex/config.ts)
- [packages/providers/src/codex/turn-params.ts](packages/providers/src/codex/turn-params.ts)
- [packages/providers/src/community/copilot/config.ts](packages/providers/src/community/copilot/config.ts)
- [packages/providers/src/community/copilot/registration.ts](packages/providers/src/community/copilot/registration.ts)
- [packages/providers/src/community/opencode/config.ts](packages/providers/src/community/opencode/config.ts)
- [packages/providers/src/community/opencode/registration.ts](packages/providers/src/community/opencode/registration.ts)
- [packages/providers/src/community/pi/config.test.ts](packages/providers/src/community/pi/config.test.ts)
- [packages/providers/src/community/pi/config.ts](packages/providers/src/community/pi/config.ts)
- [packages/providers/src/community/pi/registration.ts](packages/providers/src/community/pi/registration.ts)
- [packages/providers/src/shared/run-config.ts](packages/providers/src/shared/run-config.ts)
- [packages/providers/src/shared/structured-output.test.ts](packages/providers/src/shared/structured-output.test.ts)
- [packages/providers/src/shared/structured-output.ts](packages/providers/src/shared/structured-output.ts)
- [packages/workflows/src/checkout-observation.test.ts](packages/workflows/src/checkout-observation.test.ts)
- [packages/workflows/src/checkout-observation.ts](packages/workflows/src/checkout-observation.ts)
- [packages/workflows/src/dag/capability-preflight.test.ts](packages/workflows/src/dag/capability-preflight.test.ts)
- [packages/workflows/src/dag/capability-preflight.ts](packages/workflows/src/dag/capability-preflight.ts)
- [packages/workflows/src/dag/nodes/wait/attention-message.ts](packages/workflows/src/dag/nodes/wait/attention-message.ts)
- [packages/workflows/src/dag/nodes/wait/wait.ts](packages/workflows/src/dag/nodes/wait/wait.ts)
- [packages/workflows/src/model-validation.test.ts](packages/workflows/src/model-validation.test.ts)
- [packages/workflows/src/model-validation.ts](packages/workflows/src/model-validation.ts)
- [packages/workflows/src/schemas-run-state.test.ts](packages/workflows/src/schemas-run-state.test.ts)
- [packages/workflows/src/schemas/checkout-observation.ts](packages/workflows/src/schemas/checkout-observation.ts)
- [packages/workflows/src/schemas/model-binding.ts](packages/workflows/src/schemas/model-binding.ts)
- [packages/workflows/src/schemas/run-config.ts](packages/workflows/src/schemas/run-config.ts)
- [packages/workflows/src/schemas/workflow.ts](packages/workflows/src/schemas/workflow.ts)
- [packages/workflows/src/template-walker.test.ts](packages/workflows/src/template-walker.test.ts)
- [packages/workflows/src/template-walker.ts](packages/workflows/src/template-walker.ts)
- [packages/workflows/src/tool-call-attention.ts](packages/workflows/src/tool-call-attention.ts)
- [packages/workflows/src/validator.test.ts](packages/workflows/src/validator.test.ts)
- [packages/workflows/src/validator.ts](packages/workflows/src/validator.ts)
- [packages/workflows/src/validator/shell-output-refs.ts](packages/workflows/src/validator/shell-output-refs.ts)

</details>



Archon's workflow engine executes Directed Acyclic Graphs (DAGs) where each node represents a discrete unit of work, control flow instruction, or platform integration. This page documents the technical implementation of each node kind, its validation schema using Zod, model bindings, structured output compilation, and validation rules.

## Purpose and Scope

The scope of this document covers `@archon/workflows` node schema definitions (`packages/workflows/src/schemas/dag-node.ts`), loading/parsing logic (`packages/workflows/src/loader.ts`), and runtime execution routing (`packages/workflows/src/dag-executor.ts`). It details how raw YAML node declarations are validated, transformed into concrete TypeScript types, bound to AI providers, and executed within the DAG engine.

Sources: [packages/workflows/src/schemas/dag-node.ts:1-12](), [packages/workflows/src/loader.ts:1-12](), [packages/workflows/src/dag-executor.ts:25-30]()

---

## Overview and Base Configuration

Every node in an Archon workflow is defined within the `nodes` array of a `WorkflowDefinition` [packages/workflows/src/schemas/workflow.ts:1-12](). Nodes are parsed and validated by `parseWorkflow` and `dagNodeSchema` [packages/workflows/src/loader.ts:1-12](), [packages/workflows/src/schemas/dag-node.ts:1-12]() before execution.

All concrete node types inherit from `dagNodeBaseSchema`, which provides mandatory and optional orchestration fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier used for graph dependencies and `$id.output` referencing [packages/workflows/src/schemas/dag-node.ts:1-12](). |
| `depends_on` | `string[]` | Upstream node IDs that must complete before execution starts [packages/workflows/src/schemas/dag-node.ts:1-12](). |
| `when` | `string` | Condition expression evaluated before node execution (e.g. `"$classify.output.type == 'BUG'"`) [packages/workflows/src/schemas/dag-node.ts:1-12](). |
| `trigger_rule` | `TriggerRule` | Upstream join policy: `all_success`, `one_success`, `none_failed_min_one_success`, `all_done` [packages/workflows/src/schemas/dag-node.ts:54-59](). |
| `retry` | `StepRetryConfig` | Automatic retry policy for transient failures [packages/workflows/src/schemas/retry.ts:1-12](). |
| `hooks` | `WorkflowNodeHooks` | Lifecycle event hooks such as `on_start` and `on_completion` [packages/workflows/src/schemas/hooks.ts:20-26](). |

Sources: [packages/workflows/src/schemas/dag-node.ts:1-12](), [packages/workflows/src/loader.ts:1-12]()

---

## Node Kinds and Zod Schemas

Archon defines a closed set of node kinds handled by the DAG executor (`dag-executor.ts`) and validated via `dagNodeFlatSchema` and `dagNodeSchema` [packages/workflows/src/schemas/dag-node.ts:1-12]().

### 1. Agent Node (`agent` / `command` / `prompt`)
Executes an AI prompt using a registered `IAgentProvider` [packages/workflows/src/dag-executor.ts:1-12]().
*   **Schema**: `agentNodeSchema` [packages/workflows/src/schemas/dag-node.ts:93-93]()
*   **Source Variants**: Can be configured with `source: { kind: 'command', name: '...' }` pointing to a markdown file in `.archon/commands/` or `source: { kind: 'inline', prompt: '...' }` [packages/workflows/src/schemas/dag-node.ts:92-93]().
*   **Model Configuration**: Accepts per-node provider overrides, model tiers (`small`, `medium`, `large`), explicit model strings, reasoning effort (`effort`), web search modes, and MCP server configuration [packages/workflows/src/schemas/dag-node.ts:93-93]().

Sources: [packages/workflows/src/schemas/dag-node.ts:93-93](), [packages/workflows/src/dag-executor.ts:1-12]()

### 2. Execution Node (`exec` / `bash` / `script`)
Runs local shell commands or scripts [packages/workflows/src/schemas/dag-node.ts:94-94]().
*   **Schema**: `execNodeSchema` [packages/workflows/src/schemas/dag-node.ts:94-94]()
*   **Runtime Types**: 
    *   Bash execution (`runtime: 'sh'`, `script: '...'`) [packages/workflows/src/schemas.test.ts:74-74]()
    *   Script execution (`runtime: 'bun'` or `'uv'`, `script: 'filename.ts'`) [packages/workflows/src/validator.ts:1-10]()
*   **Environment**: Built using `buildExecNodeEnvironment()` which injects workspace paths and denies sensitive environment leakage [packages/workflows/src/dag-executor.ts:170-173]().

Sources: [packages/workflows/src/schemas/dag-node.ts:94-94](), [packages/workflows/src/dag-executor.ts:170-173]()

### 3. Loop Node (`loop`)
Iteratively executes an inner AI instruction until a termination condition is satisfied [packages/workflows/src/schemas/dag-node.ts:95-95]().
*   **Schema**: `loopNodeSchema` [packages/workflows/src/schemas/dag-node.ts:95-95]()
*   **Configuration**: Governed by `loopControlSchema` and `loopNodeConfigSchema`, featuring `until` (regex or field check), `max_iterations`, and iteration feedback loops via `$LOOP_USER_INPUT` and `$LOOP_PREV_OUTPUT` [packages/workflows/src/schemas/loop.ts:1-46]().

Sources: [packages/workflows/src/schemas/dag-node.ts:95-95](), [packages/workflows/src/schemas/loop.ts:1-46]()

### 4. Loop Group Node (`loop_group`)
Executes a multi-node block iteratively over a collection or condition [packages/workflows/src/schemas/dag-node.ts:96-97]().
*   **Schema**: `loopGroupNodeSchema` [packages/workflows/src/schemas/dag-node.ts:96-97]()
*   **Behavior**: Manages scoped sub-graphs where body nodes can reference previous iteration outputs via `$LOOP_PREV.<nodeId>.output` [packages/workflows/src/schemas/index.ts:120-125]().

Sources: [packages/workflows/src/schemas/dag-node.ts:96-97](), [packages/workflows/src/schemas/index.ts:120-125]()

### 5. Gate / Approval Node (`gate` / `approval`)
Pauses execution for human review or event signals [packages/workflows/src/schemas/dag-node.ts:99-99]().
*   **Schema**: `gateNodeSchema` [packages/workflows/src/schemas/dag-node.ts:99-99]()
*   **Features**: Supports approval prompts, `on_reject` handlers for automated AI rework, and response capture into node output [packages/workflows/src/schemas/dag-node.ts:100-101]().

Sources: [packages/workflows/src/schemas/dag-node.ts:99-101](), [packages/workflows/src/schemas/index.ts:117-120]()

### 6. Wait Node (`wait`)
Suspends workflow execution for a duration, until a timestamp, for an external event, or pending operator attention [packages/workflows/src/schemas/dag-node.ts:105-105]().
*   **Schema**: `waitNodeSchema` [packages/workflows/src/schemas/dag-node.ts:105-105]()
*   **Configuration**: Validated via `waitConfigSchema` supporting `duration_ms`, `until`, `event`, and `attention` [packages/workflows/src/schemas/dag-node.ts:103-106]().

Sources: [packages/workflows/src/schemas/dag-node.ts:103-106](), [packages/workflows/src/schemas.test.ts:124-165]()

### 7. Halt Node (`halt` / `cancel`)
Terminates workflow execution immediately with a declared reason [packages/workflows/src/schemas/dag-node.ts:101-101]().
*   **Schema**: `haltNodeSchema` [packages/workflows/src/schemas/dag-node.ts:101-101]()
*   **Usage**: Often combined with conditional `when` expressions to abort execution on unsatisfied preconditions [packages/workflows/src/schemas.test.ts:75-75]().

Sources: [packages/workflows/src/schemas/dag-node.ts:101-101](), [packages/workflows/src/schemas.test.ts:74-76]()

### 8. Workflow Sub-run Node (`workflow`)
Invokes another nested workflow as a child run [packages/workflows/src/schemas/dag-node.ts:110-110]().
*   **Schema**: `workflowNodeSchema` [packages/workflows/src/schemas/dag-node.ts:110-110]()
*   **Data Flow**: Passes inputs through its configuration and captures the child run's outcome as node output [packages/workflows/src/schemas/index.ts:125-130]().

Sources: [packages/workflows/src/schemas/dag-node.ts:110-110](), [packages/workflows/src/schemas/index.ts:125-130]()

---

## Model Bindings and Structured Outputs

AI-enabled nodes utilize model profiles and schema validation to guarantee reliable structured outputs.

### Model Resolution
Model bindings are resolved at runtime via `resolveModelSpec` and `buildAiProfile` [packages/workflows/src/dag-executor.ts:1-12](). Nodes can specify:
*   **Tier Aliases**: `tier: 'small' | 'medium' | 'large'` mapped to system or user-configured model defaults [packages/workflows/src/schemas/model-binding.ts:33-42]().
*   **Explicit Specs**: `provider: 'claude'`, `model: 'sonnet'`, and reasoning `effort` [packages/workflows/src/schemas/dag-node.ts:70-78]().

Sources: [packages/workflows/src/schemas/model-binding.ts:33-42](), [packages/workflows/src/schemas/dag-node.ts:70-78]()

### Structured Outputs
The `output_format` field allows authors to define JSON Schema requirements on node results [packages/workflows/src/loader.ts:34-35]().
*   **Compilation**: Validated and compiled using `compileOutputSchema` [packages/workflows/src/loader.ts:34-35]().
*   **Enforcement**: SDK-level structured outputs are enforced on supported providers to guarantee that outputs match the declared schema [packages/workflows/src/dag-executor.ts:100-102]().

Sources: [packages/workflows/src/loader.ts:34-35](), [packages/workflows/src/dag-executor.ts:100-102]()

---

## Validation Rules and Data Flow Architecture

Workflows undergo multi-level validation before execution via Zod schema refinements and graph static analysis [packages/workflows/src/loader.ts:1-189]().

### Natural Language Space to Code Entity Space Transformation

Title: "Workflow Parsing and Node Schema Validation Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        YAML["WorkflowYAMLFile"]
        CMD["CommandMarkdownTemplates"]
    end

    subgraph "CodeEntitySpace"
        subgraph "packages/workflows/src/loader.ts"
            PARSE["parseWorkflow"]
        end

        subgraph "packages/workflows/src/schemas/dag-node.ts"
            FLAT["dagNodeFlatSchema"]
            UNION["dagNodeSchema"]
        end

        subgraph "packages/workflows/src/dag-executor.ts"
            EXEC["executeDagWorkflow"]
            NODE_EXEC["startNodeExecution"]
        end
    end

    YAML --> PARSE
    CMD --> PARSE
    PARSE --> FLAT
    FLAT --> UNION
    UNION --> EXEC
    EXEC --> NODE_EXEC
```
Sources: [packages/workflows/src/loader.ts:1-189](), [packages/workflows/src/schemas/dag-node.ts:1-49](), [packages/workflows/src/dag-executor.ts:10-16]()

### AI Provider and Output Data Flow

Title: "AI Node Execution and Structured Output Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PROMPT["NodeInlinePrompt"]
        MCP_CFG["NodeMcpConfig"]
    end

    subgraph "CodeEntitySpace"
        subgraph "@archon/workflows"
            LOADER["parseWorkflow"]
            REF["outputRefText"]
        end

        subgraph "@archon/provider-contract"
            PROV["IAgentProvider"]
            SCHEMA["validateStructuredOutput"]
        end
    end

    PROMPT --> LOADER
    MCP_CFG --> LOADER
    LOADER --> REF
    REF --> PROV
    SCHEMA --> PROV
    PROV --> OUT["nodeOutputSchema"]
```
Sources: [packages/workflows/src/loader.ts:34-88](), [packages/workflows/src/dag-executor.ts:100-102](), [packages/workflows/src/schemas/workflow-run.ts:107]()

---

# Page: Workflow Discovery, Includes and Bundled Defaults

# Workflow Discovery, Includes and Bundled Defaults

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/workflows/sdlc/review/commands/review-scope.md](.archon/workflows/sdlc/review/commands/review-scope.md)
- [packages/cli/src/utils/detached-node-cli.integration.spec.ts](packages/cli/src/utils/detached-node-cli.integration.spec.ts)
- [packages/core/src/handlers/commands/workflow-runs.test.ts](packages/core/src/handlers/commands/workflow-runs.test.ts)
- [packages/core/src/handlers/commands/workflow-runs.ts](packages/core/src/handlers/commands/workflow-runs.ts)
- [packages/core/src/operations/workflow/cancel.test.ts](packages/core/src/operations/workflow/cancel.test.ts)
- [packages/core/src/operations/workflow/cancel.ts](packages/core/src/operations/workflow/cancel.ts)
- [packages/core/src/operations/workflow/test-harness.ts](packages/core/src/operations/workflow/test-harness.ts)
- [packages/core/src/services/cleanup/run-worktree.ts](packages/core/src/services/cleanup/run-worktree.ts)
- [packages/docs-web/src/content/docs/guides/script-nodes.md](packages/docs-web/src/content/docs/guides/script-nodes.md)
- [packages/workflows/src/bundled-script-materialization.test.ts](packages/workflows/src/bundled-script-materialization.test.ts)
- [packages/workflows/src/container-context.ts](packages/workflows/src/container-context.ts)
- [packages/workflows/src/dag/nodes/agent/dispatch.ts](packages/workflows/src/dag/nodes/agent/dispatch.ts)
- [packages/workflows/src/defaults/bundled-defaults.test.ts](packages/workflows/src/defaults/bundled-defaults.test.ts)
- [packages/workflows/src/defaults/bundled-defaults.ts](packages/workflows/src/defaults/bundled-defaults.ts)
- [packages/workflows/src/defaults/generate-bundled-defaults.test.ts](packages/workflows/src/defaults/generate-bundled-defaults.test.ts)
- [packages/workflows/src/executor-shared.test.ts](packages/workflows/src/executor-shared.test.ts)
- [packages/workflows/src/executor-shared.ts](packages/workflows/src/executor-shared.ts)
- [packages/workflows/src/graph-plan.test.ts](packages/workflows/src/graph-plan.test.ts)
- [packages/workflows/src/graph-plan.ts](packages/workflows/src/graph-plan.ts)
- [packages/workflows/src/loader/dag-structure.ts](packages/workflows/src/loader/dag-structure.ts)
- [packages/workflows/src/provider-events.test.ts](packages/workflows/src/provider-events.test.ts)
- [packages/workflows/src/provider-events.ts](packages/workflows/src/provider-events.ts)
- [packages/workflows/src/run-dispatch.ts](packages/workflows/src/run-dispatch.ts)
- [packages/workflows/src/script-discovery.test.ts](packages/workflows/src/script-discovery.test.ts)
- [packages/workflows/src/script-discovery.ts](packages/workflows/src/script-discovery.ts)
- [packages/workflows/src/workflow-source.test.ts](packages/workflows/src/workflow-source.test.ts)
- [packages/workflows/src/workflow-source.ts](packages/workflows/src/workflow-source.ts)
- [scripts/generate-bundled-defaults.ts](scripts/generate-bundled-defaults.ts)

</details>



Archon employs a multi-tiered discovery mechanism, load-time include expansion, executor-shared helpers, and static binary embedding to locate, compose, and execute workflows and command templates. This subsystem guarantees that default behaviours are always available inside compiled standalone binaries, while allowing users and projects to override or extend them deterministically.

Sources: [packages/workflows/src/workflow-discovery.ts:1-18](), [packages/workflows/src/include-expander.ts:1-33]()

---

## 1. Three-Tier Discovery Mechanism

The discovery engine follows a strict priority chain when searching for YAML workflow definitions, Markdown command templates, and scripts. This cascade ensures project-specific configurations override user-wide preferences, which in turn override the system-bundled defaults.

### Discovery Tiers and Precedence

| Tier | Path / Source | Purpose | Precedence |
| :--- | :--- | :--- | :--- |
| **1. Project** | `<cwd>/.archon/workflows/` | Repository-local workflows and commands committed to code. | Highest |
| **2. Global** | `~/.archon/workflows/` | User-wide custom workflows available across all projects. | Medium |
| **3. Bundled** | Embedded memory / binary | Built-in system defaults distributed with Archon. | Lowest |

### Implementation Details
Discovery is orchestrated by `discoverWorkflows` and helper routines in [packages/workflows/src/workflow-discovery.ts:1-18](). It aggregates search paths provided by `@archon/paths`, scans for `.yaml` or `.yml` files, enforces depth caps (`MAX_DISCOVERY_DEPTH`), and merges scope results. If filename collisions occur within the same tier, discovery emits a validation error.

Title: Workflow Discovery Flow and Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ProjectWorkflows["ProjectWorkflows(.archon/workflows)"]
        GlobalWorkflows["GlobalWorkflows(~/.archon/workflows)"]
        BundledDefaults["BundledDefaults(BinaryAssets)"]
    end

    subgraph "CodeEntitySpace (@archon/workflows)"
        Disc["discoverWorkflows"]
        Merge["mergeScopeResults"]
        Parser["parseWorkflow"]
        DiscAPI["resolveWorkflow"]
    end

    ProjectWorkflows -->|"Scanned at CWD"| Disc
    GlobalWorkflows -->|"Scanned at Home"| Disc
    BundledDefaults -->|"Embedded Record"| Disc
    
    Disc --> Merge
    Merge --> Parser
    Parser --> DiscAPI
```
Sources: [packages/workflows/src/workflow-discovery.ts:1-171]()

---

## 2. Include Expansion and Inlining (`include:`)

Workflow reuse is implemented via load-time inlining rather than dynamic runtime dispatch. When a workflow definition contains an `include:` directive, the include expander replaces it with the target workflow's nodes in a flattened, namespaced sub-DAG.

### Key Expansion Mechanics
* **Namespacing:** Included nodes are prefixed using a double-underscore joiner (`<includeId>__<nodeId>`). This preserves legal Zod ID characters while preventing collision [packages/workflows/src/include-expander.ts:29-33]().
* **Edge Rewiring:** Internal `depends_on` edges and `$nodeId.output` references are rewritten to point to the namespaced node identifiers [packages/workflows/src/include-expander.ts:7-14]().
* **Sink & Returns Resolution:** The include directive's upstream dependencies attach to the sub-DAG's entry nodes. Downstream nodes referencing the include ID resolve to the sub-DAG's primary sink (governed by the block's declared `returns:` node or its final step) [packages/workflows/src/include-expander.ts:15-19]().
* **Cycle Detection & Depth Caps:** Targets are resolved recursively up to `INCLUDE_MAX_DEPTH`, detecting circular dependencies at load time before execution begins [packages/workflows/src/include-expander.ts:24-28](). Composed suspension paths are validated via `collectComposedSuspensionPaths` [packages/workflows/src/include-expander.ts:119-122]().

Sources: [packages/workflows/src/include-expander.ts:1-84](), [packages/workflows/src/include-expander.test.ts:1-100]()

---

## 3. Bundled Defaults and Binary Embedding

To support standalone single-file binary distribution (such as via Homebrew or GitHub Releases), Archon embeds all default workflows, commands, and scripts directly into the compiled executable.

### Build-Time Generation
The build toolchain uses `scripts/generate-bundled-defaults.ts` to generate embedded string record dictionaries [scripts/generate-bundled-defaults.ts:1-93]():
* `BUNDLED_COMMANDS`: Maps command names to Markdown string contents [packages/workflows/src/defaults/bundled-defaults.ts:1-38]()
* `BUNDLED_WORKFLOWS`: Maps workflow names to YAML string contents [packages/workflows/src/defaults/bundled-defaults.ts:1-38]()
* `BUNDLED_WORKFLOW_OWNERS`: Tracks package metadata for pack-owned workflows [packages/workflows/src/defaults/bundled-defaults.ts:1-38]()

### Binary Build Detection
The helper `isBinaryBuild()` reads the build-time constant `BUNDLED_IS_BINARY` [packages/workflows/src/defaults/bundled-defaults.ts:36-38](). During local development and test execution, it returns `false`, allowing hot reload from disk [packages/workflows/src/defaults/bundled-defaults.test.ts:6-12](). Prior to running `bun build --compile`, the build harness rewrites the flag to `true`.

Title: Binary Compilation and Asset Embedding
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MarkdownSource["DefaultMarkdownCommands(.archon/commands/defaults/*.md)"]
        YamlSource["DefaultWorkflows(.archon/workflows/defaults/*.yaml)"]
    end

    subgraph "CodeEntitySpace (@archon/workflows)"
        GenScript["generate-bundled-defaults.ts"]
        GenFile["bundled-data.ts"]
        RuntimeGetter["isBinaryBuild"]
        BundledMap["BUNDLED_WORKFLOWS / BUNDLED_COMMANDS"]
    end

    MarkdownSource --> GenScript
    YamlSource --> GenScript
    GenScript --> GenFile
    GenFile --> BundledMap
    RuntimeGetter -->|"Checks BUNDLED_IS_BINARY"| BundledMap
```
Sources: [packages/workflows/src/defaults/bundled-defaults.ts:1-38](), [scripts/generate-bundled-defaults.ts:1-93](), [packages/workflows/src/defaults/generate-bundled-defaults.test.ts:1-156]()

---

## 4. Executor-Shared Helpers and Variable Substitution

Prompt construction, variable interpolation, and error classification logic are consolidated in [packages/workflows/src/executor-shared.ts:1-10]() to prevent duplication between execution runtimes.

### Variable Substitution
Before executing a prompt, script, or command node, the engine interpolates runtime context variables:
* `$WORKFLOW_ID`: Resolves to the unique run instance identifier [packages/workflows/src/executor-shared.test.ts:1-25]()
* `$ARTIFACTS_DIR`: Resolves to the run-specific file scratchpad directory [packages/workflows/src/executor-shared.test.ts:1-25]()
* `$STATE_DIR`: Resolves to the project/workspace persistence root [packages/workflows/src/executor-shared.test.ts:1-25]()
* `$ADOPTED_RUN_DIR`: Resolves to prior run artifacts during cross-run issue/PR adoption [packages/workflows/src/executor-shared.test.ts:1-25]()
* `$INPUTS.<name>`: Injects caller-supplied parameters [packages/workflows/src/executor-shared.test.ts:1-25]()
* `$BASE_BRANCH`: Resolves the target base branch name [packages/workflows/src/executor-shared.test.ts:1-25]()

### Error Classification
The engine classifies errors using typed failure mapping (`nodeFailureKindOf`) and retry classification (`retryClassOf`) to distinguish transient failures (eligible for retry backoff via `getRetryDelayMs`) from terminal defects [packages/workflows/src/executor-shared.ts:11-24]().
* **Fatal Classes:** Authentication, quota exhaustion, budget limits (`fatal`) [packages/workflows/src/executor-shared.ts:11-24]()
* **Rate Limit Classes:** Provider rate limiting and load shedding mapped to extended backoff windows (`rate_limited`, `overloaded`) [packages/workflows/src/executor-shared.ts:14-23]()
* **Transient Classes:** Timeouts and network drops (`transient`) [packages/workflows/src/executor-shared.ts:11-24]()

Sources: [packages/workflows/src/executor-shared.ts:1-153](), [packages/workflows/src/executor-shared.test.ts:1-181]()

---

## 5. Workflow-Source Capture and Integrity

To ensure auditability across distributed orchestrator nodes, every executed workflow retains proof of its origin source. The source-capture utilities in [packages/workflows/src/workflow-source.ts:1-50]() enforce that loaded definitions carry verified scope metadata (bundled, global, or project) and pass cryptographic or structural integrity validation via `WorkflowSourceAnchor` before execution [packages/workflows/src/workflow-source.ts:77-83]().

Sources: [packages/workflows/src/workflow-source.ts:1-83](), [packages/workflows/src/workflow-source.test.ts:1-172]()

---

# Page: Authoring Workflows and Commands

# Authoring Workflows and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/archon-cli/SKILL.md](.claude/skills/archon-cli/SKILL.md)
- [.claude/skills/archon-cli/authoring/authoring-workflows.md](.claude/skills/archon-cli/authoring/authoring-workflows.md)
- [.claude/skills/archon-cli/authoring/node-reference.md](.claude/skills/archon-cli/authoring/node-reference.md)
- [.claude/skills/archon-cli/authoring/prompting-mistakes.md](.claude/skills/archon-cli/authoring/prompting-mistakes.md)
- [.claude/skills/archon-cli/authoring/variables.md](.claude/skills/archon-cli/authoring/variables.md)
- [.claude/skills/archon-cli/operate/managing-runs.md](.claude/skills/archon-cli/operate/managing-runs.md)
- [.claude/skills/archon-cli/operate/running.md](.claude/skills/archon-cli/operate/running.md)
- [.claude/skills/archon-cli/operate/troubleshooting.md](.claude/skills/archon-cli/operate/troubleshooting.md)
- [.claude/skills/archon-cli/setup/setup-and-config.md](.claude/skills/archon-cli/setup/setup-and-config.md)
- [packages/docs-web/src/content/docs/guides/loop-nodes.md](packages/docs-web/src/content/docs/guides/loop-nodes.md)
- [packages/docs-web/src/content/docs/reference/variables.md](packages/docs-web/src/content/docs/reference/variables.md)
- [packages/git/src/exec-stdin.test.ts](packages/git/src/exec-stdin.test.ts)
- [packages/git/src/exec.test.ts](packages/git/src/exec.test.ts)
- [packages/workflows/src/bash-invocation.test.ts](packages/workflows/src/bash-invocation.test.ts)
- [packages/workflows/src/bash-invocation.ts](packages/workflows/src/bash-invocation.ts)
- [packages/workflows/src/condition-evaluator.test.ts](packages/workflows/src/condition-evaluator.test.ts)
- [packages/workflows/src/condition-evaluator.ts](packages/workflows/src/condition-evaluator.ts)
- [packages/workflows/src/dag/nodes/exec/bash.test.ts](packages/workflows/src/dag/nodes/exec/bash.test.ts)
- [packages/workflows/src/dag/nodes/exec/exec-output.test.ts](packages/workflows/src/dag/nodes/exec/exec-output.test.ts)
- [packages/workflows/src/node-execution.ts](packages/workflows/src/node-execution.ts)
- [packages/workflows/src/node-record-serialization.test.ts](packages/workflows/src/node-record-serialization.test.ts)
- [packages/workflows/src/node-record-serialization.ts](packages/workflows/src/node-record-serialization.ts)
- [packages/workflows/src/output-ref.test.ts](packages/workflows/src/output-ref.test.ts)
- [packages/workflows/src/output-ref.ts](packages/workflows/src/output-ref.ts)
- [packages/workflows/src/run-attention-resolution.ts](packages/workflows/src/run-attention-resolution.ts)
- [packages/workflows/src/run-source.ts](packages/workflows/src/run-source.ts)
- [packages/workflows/src/schemas/node-execution.ts](packages/workflows/src/schemas/node-execution.ts)
- [packages/workflows/src/subprocess.test.ts](packages/workflows/src/subprocess.test.ts)
- [packages/workflows/src/subprocess.ts](packages/workflows/src/subprocess.ts)
- [packages/workflows/src/when-atom.ts](packages/workflows/src/when-atom.ts)

</details>



This page serves as a practical guide to authoring Archon workflows and command markdown files. It details YAML structure, node schemas, command prompt templates, dependency resolution, variable substitution, conditional execution (`when:`), structured outputs (`output_format`), execution hooks, script nodes, loops, MCP server attachments, and authoring best practices.

---

## 1. Command Markdown Files (`.md`)

Commands act as atomic building blocks for AI workflow nodes. Each command file contains a YAML frontmatter metadata block followed by a multi-phase prompt template body.

### Structure and Metadata
Commands reside in project-scoped directories, home-scoped directories, or within workflow packages [packages/docs-web/src/content/docs/reference/variables.md:11-15](). 
- **Frontmatter**: Defines `description` (used by the AI router or `/commands` list) and `argument-hint`.
- **Body**: Structured instruction sets broken into logical phases (e.g., loading, analysis, generation) with self-verification checkpoints.

### Variable Injection and Artifacts
Archon interpolates runtime context into command templates before sending them to AI providers [packages/docs-web/src/content/docs/reference/variables.md:11-18](). Downstream AI agent nodes do not share conversational memory, making `$ARTIFACTS_DIR` the primary spec vehicle: agents write structured documents, code changes, and review findings to `$ARTIFACTS_DIR` so downstream nodes can consume them via `$nodeId.output` or file references [packages/docs-web/src/content/docs/reference/variables.md:24-25]().

Sources: [packages/docs-web/src/content/docs/reference/variables.md:11-36]()

---

## 2. Workflow YAML Structure and Node Schemas

Workflows orchestrate multiple commands and scripts into a Directed Acyclic Graph (DAG). They are discovered across bundled, global, and project-local tiers.

### Workflow-Level Fields
```yaml
name: my-workflow            # Unique identifier
description: |               # Human-readable summary for workflow discovery
  What this workflow does and when to use it.
model: large                 # Tier keyword or @alias
inputs:                      # Declared input signature
  work:
    default: ""
    description: Optional work description
returns: implement           # Node ID whose output becomes workflow terminal result
outcome_field: green         # Persists one authored boolean beside run status
worktree:
  enabled: true              # Pin worktree isolation
mutates_checkout: false      # Declare if the workflow never modifies the checkout
```

### Node Types
Every node specifies exactly one execution primitive:
1. `command`: References a markdown file in command search paths.
2. `prompt`: An inline AI prompt string.
3. `bash`: Deterministic shell command executed via `bash -c`, capturing stdout as `$nodeId.output`.
4. `script`: TypeScript (`bun`) or Python (`uv`) execution block.
5. `loop`: Iterative AI execution over a single node until a completion signal (`until_field`, `until_bash`, or `until`).
6. `loop_group`: Repeats an entire inner sub-DAG.
7. `approval`: Deprecated human-in-the-loop gate (replaced by `wait: { attention: ..., form: approval }`).
8. `cancel`: Terminates the workflow deliberately.
9. `wait`: Pauses execution for timed duration or events.
10. `workflow`: Invokes a sub-workflow run.
11. `include`: Composes an external workflow definition at load time.

Sources: [.claude/skills/archon-cli/SKILL.md:1-112]()

---

## 3. Variables, Data Flow, and Conditions (`when:`, `output_format`)

### Workflow Variables and Output References
Archon substitutes variables in command files, inline prompts, bash scripts, and `script:` node bodies before execution [packages/docs-web/src/content/docs/reference/variables.md:11-15](). Workflow variables include `$ARGUMENTS`, `$WORKFLOW_ID`, `$ARTIFACTS_DIR`, `$TYPED_ARTIFACTS_FILE`, `$STATE_DIR`, and `$BASE_BRANCH` [packages/docs-web/src/content/docs/reference/variables.md:21-27](). Node output references use `$nodeId.output` or structured fields like `$nodeId.output.field` [packages/workflows/src/condition-evaluator.ts:5-7]().

Sources: [packages/docs-web/src/content/docs/reference/variables.md:11-34]()

### Conditional Execution (`when:`)
Nodes can declare `when:` conditions to control execution based on parent outcomes or variable checks (e.g., `when: "$classify.output.type == 'BUG'"`). The engine parses atoms via `parseWhenAtom` in `packages/workflows/src/when-atom.ts` and evaluates expressions via `evaluateCondition` in `packages/workflows/src/condition-evaluator.ts` [packages/workflows/src/condition-evaluator.ts:1-54](). Unresolvable references or failed producers throw errors to satisfy the no-silent-drop contract [packages/workflows/src/condition-evaluator.ts:24-35]().

Sources: [packages/workflows/src/condition-evaluator.ts:1-138](), [packages/workflows/src/when-atom.ts:1-125]()

### Structured Outputs (`output_format`)
Producing nodes declare a JSON schema validated via `jsonValueSchema` [packages/workflows/src/output-ref.ts:94-96](). Downstream nodes or scripts consume validated fields via `$nodeId.output.field` or strict resolution routines (`resolveNodeOutputField`) that ensure missing mandatory keys or failed producers fail loudly [packages/workflows/src/output-ref.ts:1-46]().

Sources: [packages/workflows/src/output-ref.ts:1-115]()

---

## 4. Script Nodes, Loops, and Hooks

### Script Nodes
Script nodes execute isolated TypeScript (`bun`) or Python (`uv`) code blocks with access to workflow inputs and runtime environment variables, bypassing natural language ambiguity for complex transformations.

### Loop Nodes (`loop` and `loop_group`)
- `loop`: Repeats an AI prompt until completion criteria are met via `until_bash`, `until_field`, or `until` [packages/docs-web/src/content/docs/guides/loop-nodes.md:56-72](). Supports `fresh_context: true` and `$LOOP_PREV_OUTPUT` [packages/docs-web/src/content/docs/guides/loop-nodes.md:96-123]().
- `loop_group`: Repeats an inner sub-DAG, allowing cross-node iteration state access via `$LOOP_PREV.<nodeId>.output` [packages/docs-web/src/content/docs/output-ref.test.ts:110-117]().

Sources: [packages/docs-web/src/content/docs/guides/loop-nodes.md:1-149]()

---

## 5. Technical Implementation and Data Flow

The following diagrams bridge natural language workflow definitions to internal code entities in Archon's engine.

### Natural Language to Code Entity Space: Workflow Loading & Parsing

```mermaid
graph TD
    YAML["WorkflowFileYAML"] -->|Read by discoverWorkflows| Discovery["workflow-discovery.ts"]
    Discovery -->|Parsed by parseDagNode| Parser["loader.ts:parseDagNode"]
    Parser -->|Validated via dagNodeSchema| Zod["dag-node.ts:dagNodeSchema"]
    Zod -->|Checked by validateDagStructure| Struct["loader.ts:validateDagStructure"]
    
    subgraph "Structural_Validation"
        Struct --> UniqueID["ID Uniqueness Check"]
        Struct --> Cycles["Kahn's Algorithm Cycle Detection"]
        Struct --> Refs["$nodeId.output Reference Verification"]
    end
    
    Struct --> Result["WorkflowDefinition Ready"]

    style Discovery fill:none,stroke:#333,stroke-width:2px
    style Parser fill:none,stroke:#333,stroke-width:2px
    style Zod fill:none,stroke:#333,stroke-width:2px
    style Struct fill:none,stroke:#333,stroke-width:2px
```
*Figure 3.4.1: Natural language workflow parsing mapped to `workflow-discovery.ts` and `loader.ts` functions.*

Sources: [packages/workflows/src/loader.ts:1-187](), [packages/workflows/src/workflow-discovery.ts:1-36]()

### Natural Language to Code Entity Space: Condition Evaluation & Variable Resolution

```mermaid
graph LR
    Expr["when: Expression String"] -->|Parsed by parseWhenExpression| Atom["when-atom.ts:parseWhenAtom"]
    Atom --> Evaluator["condition-evaluator.ts:evaluateCondition"]
    Evaluator --> RefResolver["output-ref.ts:resolveNodeOutputField"]
    
    RefResolver --> StrictCheck["assertProducerNotFailed"]
    StrictCheck --> Result["Boolean Evaluation Result"]

    style Atom fill:none,stroke:#333,stroke-width:2px
    style Evaluator fill:none,stroke:#333,stroke-width:2px
    style RefResolver fill:none,stroke:#333,stroke-width:2px
    style StrictCheck fill:none,stroke:#333,stroke-width:2px
```
*Figure 3.4.2: Condition string evaluation mapped to `when-atom.ts`, `condition-evaluator.ts`, and `output-ref.ts` code entities.*

Sources: [packages/workflows/src/condition-evaluator.ts:1-138](), [packages/workflows/src/when-atom.ts:1-130](), [packages/workflows/src/output-ref.ts:1-50]()

---

## 6. Best Practices and MCP Integration

| Category | Best Practice Recommendation |
| :--- | :--- |
| **Isolation** | Use `worktree.enabled: false` only for read-only workflows (triage, reporting) to avoid modifying the live checkout. |
| **Context Control** | Use `context: fresh` for independent verification nodes that do not require prior conversation history. |
| **Script Nodes** | Prefer `script` nodes with `runtime: bun` or `uv` for complex JSON data transformations rather than error-prone shell scripts. |
| **MCP Servers** | Attach Model Context Protocol (MCP) servers via node bindings to grant AI nodes external tool access securely. |

Sources: [packages/workflows/src/node-record-serialization.ts:1-94](), [packages/docs-web/src/content/docs/reference/variables.md:11-34]()

---

# Page: Dry Run and Fixture Testing

# Dry Run and Fixture Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/workflows/sdlc/.shared/node-env.ts](.archon/workflows/sdlc/.shared/node-env.ts)
- [.archon/workflows/sdlc/validate/README.md](.archon/workflows/sdlc/validate/README.md)
- [.archon/workflows/sdlc/validate/archon-validate.yaml](.archon/workflows/sdlc/validate/archon-validate.yaml)
- [.archon/workflows/sdlc/validate/fixtures/ordinary.stubs.yaml](.archon/workflows/sdlc/validate/fixtures/ordinary.stubs.yaml)
- [.archon/workflows/sdlc/validate/scripts/result.ts](.archon/workflows/sdlc/validate/scripts/result.ts)
- [packages/workflows/src/dag/nodes/agent/agent-stream.ts](packages/workflows/src/dag/nodes/agent/agent-stream.ts)
- [packages/workflows/src/dag/nodes/agent/agent.ts](packages/workflows/src/dag/nodes/agent/agent.ts)
- [packages/workflows/src/dag/nodes/exec/exec-output-contract.test.ts](packages/workflows/src/dag/nodes/exec/exec-output-contract.test.ts)
- [packages/workflows/src/dry-run-exec.test.ts](packages/workflows/src/dry-run-exec.test.ts)
- [packages/workflows/src/dry-run-stubs.test.ts](packages/workflows/src/dry-run-stubs.test.ts)
- [packages/workflows/src/dry-run.test.ts](packages/workflows/src/dry-run.test.ts)
- [packages/workflows/src/dry-run.ts](packages/workflows/src/dry-run.ts)
- [packages/workflows/src/dry-run/nodes/exec.ts](packages/workflows/src/dry-run/nodes/exec.ts)
- [packages/workflows/src/dry-run/stubs.ts](packages/workflows/src/dry-run/stubs.ts)
- [packages/workflows/src/exec-environment.ts](packages/workflows/src/exec-environment.ts)
- [packages/workflows/src/exec-input-validation.ts](packages/workflows/src/exec-input-validation.ts)
- [packages/workflows/src/fixture-runner.test.ts](packages/workflows/src/fixture-runner.test.ts)
- [packages/workflows/src/fixture-runner.ts](packages/workflows/src/fixture-runner.ts)
- [packages/workflows/src/include-expander.contracts.test.ts](packages/workflows/src/include-expander.contracts.test.ts)
- [packages/workflows/src/loader/contracts.test.ts](packages/workflows/src/loader/contracts.test.ts)
- [packages/workflows/src/loader/contracts.ts](packages/workflows/src/loader/contracts.ts)
- [packages/workflows/src/loader/dag-references.test.ts](packages/workflows/src/loader/dag-references.test.ts)
- [packages/workflows/src/loader/dag-references.ts](packages/workflows/src/loader/dag-references.ts)
- [packages/workflows/src/loader/dag-structure.test.ts](packages/workflows/src/loader/dag-structure.test.ts)
- [packages/workflows/src/schemas/node-validation.ts](packages/workflows/src/schemas/node-validation.ts)
- [packages/workflows/src/stale-resume.test.ts](packages/workflows/src/stale-resume.test.ts)
- [packages/workflows/src/stale-resume.ts](packages/workflows/src/stale-resume.ts)
- [packages/workflows/src/unbound-exec-inputs.test.ts](packages/workflows/src/unbound-exec-inputs.test.ts)
- [packages/workflows/src/user-controlled-variables.ts](packages/workflows/src/user-controlled-variables.ts)
- [packages/workflows/src/workflow-variables.test.ts](packages/workflows/src/workflow-variables.test.ts)
- [packages/workflows/src/workflow-variables.ts](packages/workflows/src/workflow-variables.ts)
- [scripts/sdlc-validation-run.test.ts](scripts/sdlc-validation-run.test.ts)

</details>



## Purpose and Scope
This page documents Archon's workflow dry-run simulation engine (`packages/workflows/src/dry-run.ts`) and the declarative fixture testing harness (`packages/workflows/src/fixture-runner.ts`). Archon provides deterministic and repeatable workflow testing by simulating directed acyclic graph (DAG) execution without triggering side-effects, real AI provider calls, or mutating the operator's live working tree.

Sources: [packages/workflows/src/dry-run.ts:1-27](), [packages/workflows/src/fixture-runner.ts:1-30]()

---

## Side-Effect-Free Simulation (`dryRunWorkflow` and `DryRunStubs`)

The `dryRunWorkflow` function executes a side-effect-free simulation of a compiled workflow DAG. It uses caller-supplied node outputs (`DryRunStubs`) instead of invoking AI agents, execution scripts, or external APIs. 

`DryRunStubs` is a record mapping node identifiers (including flattened component IDs and loop group node members) to static or structured output values (`DryRunStubValue`), validated via `dryRunStubValueSchema` and `dryRunStubsSchema`.

```typescript
export const dryRunStubValueSchema = z.union([
  z.string(),
  z.record(z.string(), z.unknown()),
  z.array(z.unknown()),
  z.number(),
  z.boolean(),
  z.null(),
]);
export type DryRunStubValue = z.infer<typeof dryRunStubValueSchema>;
```

When loading stub files via `loadDryRunStubs`, Archon inspects the file contents. If reserved fixture metadata keys (`fixture` or `exec-code`, defined in `RESERVED_FIXTURE_KEYS`) are present, `loadDryRunStubs` rejects the file with a targeted error message instructing the operator to execute it via `archon workflow test` rather than misinterpreting it as plain stubs.

Sources: [packages/workflows/src/dry-run.ts:76-146](), [packages/workflows/src/dry-run/stubs.ts:23-64](), [packages/workflows/src/dry-run-stubs.test.ts:36-44]()

```mermaid
graph TD
    A["loadDryRunStubs"] --> B["Bun.YAML.parse"]
    B --> C{"Contains RESERVED_FIXTURE_KEYS"}
    C -- "Yes" --> D["ThrowError"]
    C -- "No" --> E["dryRunStubsSchema.safeParse"]
    E --> F["ReturnDryRunStubsMapping"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Stub file loading vs fixture file redirection.*
Sources: [packages/workflows/src/dry-run/stubs.ts:32-60](), [packages/workflows/src/dry-run-stubs.test.ts:36-44]()

---

## Stub Scaffolding and Schema Placeholders

When authoring workflows, operators can generate stub scaffolding using `createDryRunStubScaffold` or write it directly to disk via `writeDryRunStubScaffold`. For nodes defining an `output_format` JSON schema, the engine inspects the schema properties and recursively generates valid YAML-native placeholders via `schemaPlaceholder`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["Generate Workflow Stub Scaffolding"]
        NL2["Inspect Node JSON Schemas"]
    end

    subgraph CodeEntitySpace
        CE1["writeResolvedDryRunStubScaffold"] --> CE2["resolveWorkflow"]
        CE2 --> CE3["planGraph"]
        CE3 --> CE4["schemaPlaceholder"]
    end

    NL1 --> CE1
    NL2 --> CE4

    style NL1 fill:#fff,stroke:#333,stroke-width:2px
    style CE1 fill:#fff,stroke:#333,stroke-width:2px
    style CE4 fill:#fff,stroke:#333,stroke-width:2px
```
*Bridge Diagram 1: Mapping scaffolding requirements to `writeResolvedDryRunStubScaffold` and `schemaPlaceholder`.*
Sources: [packages/workflows/src/dry-run.ts:35-44](), [packages/workflows/src/dry-run/stubs.ts:73-165]()

---

## The Fixture Runner and Declaration Schema (`archon workflow test`)

The fixture testing runner (`runFixtures` in `packages/workflows/src/fixture-runner.ts`) discovers and executes `<name>.stubs.yaml` fixture files located inside `fixtures/` directories adjacent to workflow definitions.

Each fixture file declares execution expectations under a reserved `fixture` top-level block, validated by `fixtureDeclarationSchema`:

```typescript
export const fixtureDeclarationSchema = z
  .object({
    expect: z.enum(['completed', 'failed', 'paused', 'cancelled']).default('completed'),
    authored: workflowRunOutcomeSchema.optional(),
    'fail-node': z.union([z.string(), z.array(z.string()).nonempty()]).optional(),
    reached: z.array(z.string()).optional(),
    inputs: z.record(z.string(), z.string()).optional(),
    'resolved-text-contains': z.record(z.string(), z.string()).optional(),
  })
  .strict()
  .refine(decl => decl.expect !== 'failed' || decl['fail-node'] !== undefined, {
    message: "fail-node is required when expect is 'failed'",
  });
```

The runner parses fixture files using `parseFixtureFile`, which separates metadata keys (`fixture`, `exec-code`) from the underlying node output stubs.

Sources: [packages/workflows/src/fixture-runner.ts:70-87](), [packages/workflows/src/fixture-runner.test.ts:158-168]()

---

## Exec-Code Workspaces and Source Capture

Fixture runs reproduce both halves of Archon's source/target split:
1. **Source**: Named scripts and command files resolve through a frozen snapshot created via `captureWorkflowSource`, ensuring the test cannot pass on a workflow whose source tree would break a real execution.
2. **Target**: When `exec-code: true` is declared in the fixture, script and bash nodes execute against an isolated scratch worktree derived from the repository's HEAD (`withExecWorkspace`), preventing any modification or contamination of the operator's working tree.

Sources: [packages/workflows/src/fixture-runner.ts:24-30](), [packages/workflows/src/dry-run.ts:125-135]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL3["Freeze Workflow Source and Isolate Execution Target"]
    end

    subgraph CodeEntitySpace
        CE5["runFixtures"] --> CE6["captureWorkflowSource"]
        CE6 --> CE7["FrozenSourceSnapshot"]
        CE5 --> CE8{"execCode == true"}
        CE8 -- "Yes" --> CE9["withExecWorkspace"]
        CE7 --> CE10["dryRunWorkflow"]
        CE9 --> CE10
    end

    NL3 --> CE5

    style NL3 fill:#fff,stroke:#333,stroke-width:2px
    style CE5 fill:#fff,stroke:#333,stroke-width:2px
    style CE10 fill:#fff,stroke:#333,stroke-width:2px
```
*Bridge Diagram 2: Mapping test execution isolation to `captureWorkflowSource`, `withExecWorkspace`, and `dryRunWorkflow`.*
Sources: [packages/workflows/src/fixture-runner.ts:24-56](), [packages/workflows/src/dry-run.ts:109-146]()

---

## Tolerated Missing Stubs on `all_done` Joins and Condition Evaluation

During dry-run simulation and fixture execution, Archon handles nodes with conditional execution (`when` clauses) and convergence joins (`trigger_rule: 'all_done'`):
- **Condition evaluation**: `evaluateCondition` evaluates skip conditions against prior node outputs and workflow inputs. Nodes whose conditions evaluate to false are skipped with a designated reason.
- **Tolerated missing stubs**: When executing convergent branches or `all_done` join nodes (such as synthesis or cleanup aggregators following optional paths), nodes that are skipped or whose outputs are not strictly referenced by downstream dependencies do not cause fatal missing stub errors if they remain un-stubbed. Sparse fixtures need only declare values for nodes that actively steer conditional branching or provide required inputs.

Sources: [packages/workflows/src/dry-run.ts:76-107](), [packages/workflows/src/fixture-runner.test.ts:187-216]()

---

# Page: The SDLC Workflow Pack

# The SDLC Workflow Pack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/direction.md](.archon/direction.md)
- [.archon/scripts/__tests__/build-queue.test.ts](.archon/scripts/__tests__/build-queue.test.ts)
- [.archon/scripts/__tests__/deliver-checks-harness.test.ts](.archon/scripts/__tests__/deliver-checks-harness.test.ts)
- [.archon/scripts/__tests__/deliver-checks-harness.ts](.archon/scripts/__tests__/deliver-checks-harness.ts)
- [.archon/scripts/__tests__/fake-archon-cli.ts](.archon/scripts/__tests__/fake-archon-cli.ts)
- [.archon/scripts/__tests__/intake.test.ts](.archon/scripts/__tests__/intake.test.ts)
- [.archon/scripts/__tests__/merge-queue.test.ts](.archon/scripts/__tests__/merge-queue.test.ts)
- [.archon/scripts/__tests__/pr-writes.test.ts](.archon/scripts/__tests__/pr-writes.test.ts)
- [.archon/scripts/__tests__/review-eval-bench.test.ts](.archon/scripts/__tests__/review-eval-bench.test.ts)
- [.archon/scripts/__tests__/workitem-writes.test.ts](.archon/scripts/__tests__/workitem-writes.test.ts)
- [.archon/sdlc/policy/triage.md](.archon/sdlc/policy/triage.md)
- [.archon/workflow-language-constitution.md](.archon/workflow-language-constitution.md)
- [.archon/workflows/sdlc/.shared/forge.ts](.archon/workflows/sdlc/.shared/forge.ts)
- [.archon/workflows/sdlc/.shared/issue.ts](.archon/workflows/sdlc/.shared/issue.ts)
- [.archon/workflows/sdlc/.shared/labels.ts](.archon/workflows/sdlc/.shared/labels.ts)
- [.archon/workflows/sdlc/.shared/launch.ts](.archon/workflows/sdlc/.shared/launch.ts)
- [.archon/workflows/sdlc/.shared/merge.ts](.archon/workflows/sdlc/.shared/merge.ts)
- [.archon/workflows/sdlc/.shared/own-prs.ts](.archon/workflows/sdlc/.shared/own-prs.ts)
- [.archon/workflows/sdlc/.shared/policy-defaults.ts](.archon/workflows/sdlc/.shared/policy-defaults.ts)
- [.archon/workflows/sdlc/.shared/policy/discoveries.md](.archon/workflows/sdlc/.shared/policy/discoveries.md)
- [.archon/workflows/sdlc/.shared/policy/merge.md](.archon/workflows/sdlc/.shared/policy/merge.md)
- [.archon/workflows/sdlc/.shared/policy/rulings.md](.archon/workflows/sdlc/.shared/policy/rulings.md)
- [.archon/workflows/sdlc/.shared/policy/triage.md](.archon/workflows/sdlc/.shared/policy/triage.md)
- [.archon/workflows/sdlc/.shared/pr.ts](.archon/workflows/sdlc/.shared/pr.ts)
- [.archon/workflows/sdlc/.shared/review-item.ts](.archon/workflows/sdlc/.shared/review-item.ts)
- [.archon/workflows/sdlc/.shared/workitem.ts](.archon/workflows/sdlc/.shared/workitem.ts)
- [.archon/workflows/sdlc/CONSTITUTION.md](.archon/workflows/sdlc/CONSTITUTION.md)
- [.archon/workflows/sdlc/README.md](.archon/workflows/sdlc/README.md)
- [.archon/workflows/sdlc/build-queue/archon-build-queue.yaml](.archon/workflows/sdlc/build-queue/archon-build-queue.yaml)
- [.archon/workflows/sdlc/build-queue/commands/answer.md](.archon/workflows/sdlc/build-queue/commands/answer.md)
- [.archon/workflows/sdlc/build-queue/commands/route.md](.archon/workflows/sdlc/build-queue/commands/route.md)
- [.archon/workflows/sdlc/build-queue/fixtures/continue.stubs.yaml](.archon/workflows/sdlc/build-queue/fixtures/continue.stubs.yaml)
- [.archon/workflows/sdlc/build-queue/fixtures/route.stubs.yaml](.archon/workflows/sdlc/build-queue/fixtures/route.stubs.yaml)
- [.archon/workflows/sdlc/build-queue/fixtures/stop.stubs.yaml](.archon/workflows/sdlc/build-queue/fixtures/stop.stubs.yaml)
- [.archon/workflows/sdlc/build-queue/scripts/apply.ts](.archon/workflows/sdlc/build-queue/scripts/apply.ts)
- [.archon/workflows/sdlc/build-queue/scripts/facts.ts](.archon/workflows/sdlc/build-queue/scripts/facts.ts)
- [.archon/workflows/sdlc/build-queue/scripts/ruling.ts](.archon/workflows/sdlc/build-queue/scripts/ruling.ts)
- [.archon/workflows/sdlc/deliver/archon-deliver-block.yaml](.archon/workflows/sdlc/deliver/archon-deliver-block.yaml)
- [.archon/workflows/sdlc/deliver/commands/update-pr-body.md](.archon/workflows/sdlc/deliver/commands/update-pr-body.md)
- [.archon/workflows/sdlc/discoveries/commands/decide.md](.archon/workflows/sdlc/discoveries/commands/decide.md)
- [.archon/workflows/sdlc/discoveries/scripts/outcome.ts](.archon/workflows/sdlc/discoveries/scripts/outcome.ts)
- [.archon/workflows/sdlc/implement/archon-implement.yaml](.archon/workflows/sdlc/implement/archon-implement.yaml)
- [.archon/workflows/sdlc/implement/commands/implement.md](.archon/workflows/sdlc/implement/commands/implement.md)
- [.archon/workflows/sdlc/intake/archon-intake.yaml](.archon/workflows/sdlc/intake/archon-intake.yaml)
- [.archon/workflows/sdlc/intake/fixtures/idle.stubs.yaml](.archon/workflows/sdlc/intake/fixtures/idle.stubs.yaml)
- [.archon/workflows/sdlc/intake/fixtures/outside.stubs.yaml](.archon/workflows/sdlc/intake/fixtures/outside.stubs.yaml)
- [.archon/workflows/sdlc/intake/fixtures/trusted.stubs.yaml](.archon/workflows/sdlc/intake/fixtures/trusted.stubs.yaml)
- [.archon/workflows/sdlc/intake/scripts/facts.ts](.archon/workflows/sdlc/intake/scripts/facts.ts)
- [.archon/workflows/sdlc/intake/scripts/outcome.ts](.archon/workflows/sdlc/intake/scripts/outcome.ts)
- [.archon/workflows/sdlc/investigate/archon-investigate.yaml](.archon/workflows/sdlc/investigate/archon-investigate.yaml)
- [.archon/workflows/sdlc/investigate/commands/investigate.md](.archon/workflows/sdlc/investigate/commands/investigate.md)
- [.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml](.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml)
- [.archon/workflows/sdlc/merge-queue/commands/sweep.md](.archon/workflows/sdlc/merge-queue/commands/sweep.md)
- [.archon/workflows/sdlc/merge-queue/scripts/facts.ts](.archon/workflows/sdlc/merge-queue/scripts/facts.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/gate.ts](.archon/workflows/sdlc/merge-queue/scripts/gate.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/record.ts](.archon/workflows/sdlc/merge-queue/scripts/record.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/ruling.ts](.archon/workflows/sdlc/merge-queue/scripts/ruling.ts)
- [.archon/workflows/sdlc/plan/archon-plan-block.yaml](.archon/workflows/sdlc/plan/archon-plan-block.yaml)
- [.archon/workflows/sdlc/plan/commands/plan.md](.archon/workflows/sdlc/plan/commands/plan.md)
- [.archon/workflows/sdlc/pr/commands/pr.md](.archon/workflows/sdlc/pr/commands/pr.md)
- [.archon/workflows/sdlc/review-entry/archon-review.yaml](.archon/workflows/sdlc/review-entry/archon-review.yaml)
- [.archon/workflows/sdlc/review-eval-judge/archon-review-eval-judge.yaml](.archon/workflows/sdlc/review-eval-judge/archon-review-eval-judge.yaml)
- [.archon/workflows/sdlc/review-eval-judge/fixtures/judge.stubs.yaml](.archon/workflows/sdlc/review-eval-judge/fixtures/judge.stubs.yaml)
- [.archon/workflows/sdlc/review-eval-judge/scripts/read-item.ts](.archon/workflows/sdlc/review-eval-judge/scripts/read-item.ts)
- [.archon/workflows/sdlc/review-eval/scripts/bench.ts](.archon/workflows/sdlc/review-eval/scripts/bench.ts)
- [.archon/workflows/sdlc/review-eval/scripts/runs.ts](.archon/workflows/sdlc/review-eval/scripts/runs.ts)
- [.archon/workflows/sdlc/review/archon-review-block.yaml](.archon/workflows/sdlc/review/archon-review-block.yaml)
- [.archon/workflows/sdlc/review/commands/review-code.md](.archon/workflows/sdlc/review/commands/review-code.md)
- [.archon/workflows/sdlc/review/commands/review-docs.md](.archon/workflows/sdlc/review/commands/review-docs.md)
- [.archon/workflows/sdlc/review/commands/review-errors.md](.archon/workflows/sdlc/review/commands/review-errors.md)
- [.archon/workflows/sdlc/review/commands/review-seams.md](.archon/workflows/sdlc/review/commands/review-seams.md)
- [.archon/workflows/sdlc/review/commands/review-synthesize.md](.archon/workflows/sdlc/review/commands/review-synthesize.md)
- [.archon/workflows/sdlc/review/commands/review-tests.md](.archon/workflows/sdlc/review/commands/review-tests.md)
- [.archon/workflows/sdlc/review/scripts/publish-review.ts](.archon/workflows/sdlc/review/scripts/publish-review.ts)
- [.archon/workflows/sdlc/ship/fixtures/direct-delivered.stubs.yaml](.archon/workflows/sdlc/ship/fixtures/direct-delivered.stubs.yaml)
- [.archon/workflows/sdlc/simplify/commands/simplify.md](.archon/workflows/sdlc/simplify/commands/simplify.md)
- [.archon/workflows/sdlc/triage/archon-triage-block.yaml](.archon/workflows/sdlc/triage/archon-triage-block.yaml)
- [.archon/workflows/sdlc/triage/commands/triage.md](.archon/workflows/sdlc/triage/commands/triage.md)
- [.archon/workflows/sdlc/triage/scripts/verdict.ts](.archon/workflows/sdlc/triage/scripts/verdict.ts)
- [.archon/workflows/sdlc/upkeep/archon-upkeep.yaml](.archon/workflows/sdlc/upkeep/archon-upkeep.yaml)
- [.archon/workflows/sdlc/upkeep/fixtures/update-delivered.stubs.yaml](.archon/workflows/sdlc/upkeep/fixtures/update-delivered.stubs.yaml)
- [.claude/skills/archon-cli/operate/queues.md](.claude/skills/archon-cli/operate/queues.md)
- [packages/docs-web/src/content/docs/getting-started/sdlc-factory.md](packages/docs-web/src/content/docs/getting-started/sdlc-factory.md)
- [packages/docs-web/src/content/docs/reference/sdlc-workflows.md](packages/docs-web/src/content/docs/reference/sdlc-workflows.md)
- [scripts/sdlc-forge-delivery.test.ts](scripts/sdlc-forge-delivery.test.ts)
- [scripts/sdlc-output-conformance.test.ts](scripts/sdlc-output-conformance.test.ts)

</details>



## Purpose and Scope

The `.archon/workflows/sdlc` pack is Archon's canonical, production-grade suite of software development lifecycle (SDLC) workflows. It provides robust, deterministic automation for every phase of code delivery: planning, triaging, investigating, implementing, validating, reviewing, delivering, shipping, maintaining repositories, intake processing, and managing build/merge queues. 

This page documents the internal architecture, composition DAGs, specialist review lenses, gate-validation scripts, outcome scripts, benchmarking runners, queue controllers, and artifact handling contracts defined within the SDLC workflow pack.

Sources: [.archon/workflows/sdlc/README.md:1-120](), [.archon/workflows/sdlc/deliver/archon-deliver.yaml:1-64](), [.archon/workflows/sdlc/review/archon-review.yaml:1-50]()

---

## SDLC Workflows Catalog and Composition DAG

The SDLC pack consists of core workflows stored as packaged YAML files under `.archon/workflows/sdlc/`. Each workflow addresses a specific phase of software engineering and can be executed independently or composed as sub-runs within larger pipelines.

| Workflow Name | File Path | Core Responsibility |
| :--- | :--- | :--- |
| `archon-intake` | `.archon/workflows/sdlc/intake/archon-intake.yaml` | Records issue events, validates maintainer identity via `maintainers.json`, and triages waiting issues. |
| `archon-triage` | `.archon/workflows/sdlc/triage/archon-triage.yaml` | Classifies work items against the six-element contract and routes them to investigation, planning, or delivery. |
| `archon-plan` | `.archon/workflows/sdlc/plan/` | Translates requests into a structured implementation plan. |
| `archon-investigate` | `.archon/workflows/sdlc/investigate/archon-investigate.yaml` | Reproduces complex failures and isolates root causes with evidence. |
| `archon-implement` | `.archon/workflows/sdlc/implement/archon-implement.yaml` | Writes code, applies fixes, runs project checks in locked mode, and produces sidecar discoveries. |
| `archon-validate` | `.archon/workflows/sdlc/validate/archon-validate.yaml` | Runs verification suites (lint, type-check, tests) in isolated worktrees. |
| `archon-review` | `.archon/workflows/sdlc/review/archon-review.yaml` | Fans out across specialist lenses and synthesizes an evidence-based review verdict. |
| `archon-deliver` | `.archon/workflows/sdlc/deliver/archon-deliver.yaml` | Gates on green, opens/updates a draft PR, reviews, runs correction loops, and flips PR ready. |
| `archon-ship` | `.archon/workflows/sdlc/ship/archon-ship.yaml` | Orchestration wrapper running triage, plan, implement, and deliver chains. |
| `archon-upkeep` | `.archon/workflows/sdlc/upkeep/archon-upkeep.yaml` | Assesses and applies dependency updates or security patches safely. |
| `archon-build-queue` | `.archon/workflows/sdlc/build-queue/archon-build-queue.yaml` | Claims triaged items and takes them through ship/deliver rounds until review says Ready. |
| `archon-merge-queue` | `.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml` | Claims items finished by the build queue and merges them through the gate one by one. |

### Composition and Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
  UserPrompt["User Prompt / CLI"] --> IntakeNode["archon-intake [.archon/workflows/sdlc/intake/archon-intake.yaml]"]
  IntakeNode --> TriageNode["archon-triage [.archon/workflows/sdlc/triage/archon-triage.yaml]"]
  TriageNode --> BuildQueue["archon-build-queue [.archon/workflows/sdlc/build-queue/archon-build-queue.yaml]"]
  BuildQueue --> ImplNode["archon-implement [.archon/workflows/sdlc/implement/archon-implement.yaml]"]
  ImplNode --> GateGreenNode["gate-green [.archon/workflows/sdlc/deliver/scripts/gate-green.ts]"]
  GateGreenNode --> PrNode["archon-pr [.archon/workflows/sdlc/pr/archon-pr.yaml]"]
  PrNode --> ClassifyNode["classify-review-scope [.archon/workflows/sdlc/deliver/commands/classify-review-scope.md]"]
  ClassifyNode --> ReviewNode["archon-review [.archon/workflows/sdlc/review/archon-review.yaml]"]
  ReviewNode --> CorrectLoop{"Findings Open?"}
  CorrectLoop -->|Yes| ImplNode
  CorrectLoop -->|No| FlipReady["archon-deliver (flip-ready) [.archon/workflows/sdlc/deliver/archon-deliver.yaml]"]
  FlipReady --> MergeQueue["archon-merge-queue [.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml]"]
  MergeQueue --> Terminal["Terminal Outcome Script [.archon/workflows/sdlc/.shared/report.ts]"]

  sub-run1["sdlc/deliver/archon-deliver.yaml"] -.-> ImplNode
  sub-run2["sdlc/review/archon-review.yaml"] -.-> ReviewNode
```

Sources: [.archon/workflows/sdlc/deliver/archon-deliver.yaml:1-96](), [.archon/workflows/sdlc/review/archon-review.yaml:1-60](), [.claude/skills/archon-cli/operate/queues.md:1-20]()

---

## Specialist Review Lenses and Correction Loops

The `archon-review` workflow (`.archon/workflows/sdlc/review/archon-review.yaml`) executes a multi-lens architectural review. On initial review rounds, it fans out across parallel specialist commands, each targeting a specific class of software defect.

### Specialist Lenses

1. **`review-code`**: Inspects business logic correctness, algorithm validity, and idiom compliance [.archon/workflows/sdlc/review/archon-review.yaml:98-106]().
2. **`review-seams`**: Inspects module boundaries, API contracts, encapsulation, and architectural coupling [.archon/workflows/sdlc/review/archon-review.yaml:107-115]().
3. **`review-simplify`**: Judges structural complexity, dead code, and over-engineering [.archon/workflows/sdlc/review/archon-review.yaml:119-127]().
4. **`review-tests`**: Evaluates test quality, assertions, regression coverage, and mock validity [.archon/workflows/sdlc/review/archon-review.yaml:129-137]().
5. **`review-errors`**: Triggered conditionally or via explicit inputs (`errors: true`), hunting silent failure paths, swallowing exceptions, and missing recovery logic [.archon/workflows/sdlc/review/archon-review.yaml:138-146]().
6. **`review-docs`**: Evaluates documentation drift and whether shipped behavior changes warrant doc updates, gated by `classify-review-scope` [.archon/workflows/sdlc/review/archon-review.yaml:147-155]().

### Review Execution and Synthesis Flow (Code Entity Space)

```mermaid
graph TD
  Scope["review-scope [.archon/workflows/sdlc/review/commands/review-scope.md]"] --> Mode["mode script [.archon/workflows/sdlc/review/archon-review.yaml]"]
  Mode -->|First Round| FanOut[Parallel Specialist Lenses]
  FanOut --> Code["review-code [.archon/workflows/sdlc/review/commands/review-code.md]"]
  FanOut --> Seams["review-seams [.archon/workflows/sdlc/review/commands/review-seams.md]"]
  FanOut --> Simplify["review-simplify [.archon/workflows/sdlc/review/commands/review-simplify.md]"]
  FanOut --> Tests["review-tests [.archon/workflows/sdlc/review/commands/review-tests.md]"]
  FanOut --> Errors["review-errors [.archon/workflows/sdlc/review/commands/review-errors.md]"]
  FanOut --> Docs["review-docs [.archon/workflows/sdlc/review/commands/review-docs.md]"]
  
  Code --> Complete["review-complete [.archon/workflows/sdlc/review/archon-review.yaml]"]
  Seams --> Complete
  Simplify --> Complete
  Tests --> Complete
  Errors --> Complete
  Docs --> Complete

  Complete --> Synthesize["review-synthesize [.archon/workflows/sdlc/review/commands/review-synthesize.md]"]
  Mode -->|Continuation Round| Synthesize
  Synthesize --> Verdict["review-report [.archon/workflows/sdlc/review/archon-review.yaml]"]
```

Sources: [.archon/workflows/sdlc/review/archon-review.yaml:52-175](), [.archon/workflows/sdlc/review/commands/review-synthesize.md:1-49](), [.archon/workflows/sdlc/review/commands/review-scope.md:1-60]()

---

## Factory Queues and Operations

The SDLC pack coordinates work through four deterministic queues: intake, build, merge, and discoveries [.claude/skills/archon-cli/operate/queues.md:8-17](). Each queue operates independently or in concert, persisting state on tracked items and pausing as an attention item when encountering decisions it cannot automatically resolve.

### Queue Architecture

- **`archon-intake`**: Evaluates issue events against `.archon/sdlc/policy/maintainers.json`. Issues from unauthorized authors receive an `archon-needs-maintainer` label and require manual promotion. Authorized issues are triaged for route, type, and size [.claude/skills/archon-cli/operate/queues.md:81-107]().
- **`archon-build-queue`**: Claims triaged items or specific issue numbers, executing bounded implementation and review rounds until the pull request review verdict is `Ready` [.claude/skills/archon-cli/operate/queues.md:110-133]().
- **`archon-merge-queue`**: Periodically checks the default branch health, orders enrolled pull requests by risk, and merges them sequentially through the validation gate [.archon/workflows/sdlc/merge-queue/commands/sweep.md:1-29]().
- **`archon-discoveries`**: Drain service that processes out-of-scope discoveries recorded during execution runs, deciding whether to file, track, or drop them [.claude/skills/archon-cli/operate/queues.md:8-17]().

Sources: [.claude/skills/archon-cli/operate/queues.md:1-133](), [.archon/workflows/sdlc/merge-queue/commands/sweep.md:1-29]()

---

## Gate Validation and Forge Source Mechanics

Verification and interaction with code hosting platforms (forges) are governed by strict scripts and switchable configurations.

- **Forge Source Selection**: Controlled by `ARCHON_SDLC_FORGE`. When set to `forge`, operations route through `archon forge` and installed forge plugins. The default is `gh` using the GitHub CLI [.archon/workflows/sdlc/README.md:93-110]().
- **`gate-green`**: Executed after implementation (`.archon/workflows/sdlc/deliver/archon-deliver.yaml:69-89`), this script inspects boolean outputs (`$impl.output.green`, `$impl.output.red_cause`) to separate newly introduced test failures from inherited environment defects [.archon/workflows/sdlc/deliver/archon-deliver.yaml:58-150]().
- **Merge Gate Validation**: The merge queue gate verifies that the PR review verdict is `Ready` at the pinned head, CI checks are green, and branch conflicts are absent [.archon/scripts/__tests__/merge-queue.test.ts:130-152]().

Sources: [.archon/workflows/sdlc/README.md:93-115](), [.archon/workflows/sdlc/deliver/archon-deliver.yaml:58-150](), [.archon/scripts/__tests__/merge-queue.test.ts:130-152]()

---

## Outcome Scripts, Artifacts, and Reporting (`report.ts`, `score.ts`)

Terminal nodes across delivery tails execute reporting modules (such as `.archon/workflows/sdlc/.shared/report.ts`) to format terminal summaries, validate deliverable PR URLs, and aggregate sidecar discovery files.

### Key Functions in `.archon/workflows/sdlc/.shared/report.ts`

- `display(value: unknown): string`: Coerces unstructured fields safely without raising errors on non-string JSON values.
- `discoveries(artifacts: string, failed: boolean): string`: Reads `$ARTIFACTS_DIR/discoveries.json`, extracts validated discovery titles, formats markdown lists, and appends the mandatory `DISCOVERY_RELAY` warning.
- `rawDiscoveries(artifacts: string): string`: Falls back to individual producer sidecars under `$ARTIFACTS_DIR/discoveries/` when a run fails before consolidation, ensuring insights from failed executions are preserved.

Sources: [.archon/workflows/sdlc/.shared/report.ts:1-162](), [.archon/workflows/sdlc/intake/scripts/bench/score.ts:1-50]()

---

## Fork-Safe PR Rules and Artifact Contracts

The SDLC workflow pack enforces strict isolation and fork-safe boundaries when interacting with forge APIs:

1. **Read-Only Reviewer Constraint**: Reviewer nodes and synthesis scripts are strictly read-only (`mutates_checkout: false`), preventing modifications to project files or direct writes to live databases during review [.archon/workflows/sdlc/deliver/archon-deliver.yaml:113](), [.archon/workflows/sdlc/review/commands/review-synthesize.md:1-4].
2. **Explicit PR Target Resolution**: PR-based workflows derive repository owners and pull request numbers strictly from recorded inputs or deterministic forge CLI calls against origin, never relying on ambient branch mappings [.archon/workflows/sdlc/implement/commands/implement.md:33-36]().
3. **Artifact Isolation**: All intermediate review reports, specialist logs, raw diffs, and sidecar discoveries are stored exclusively inside the run-owned `$ARTIFACTS_DIR` path structure, ensuring complete isolation between concurrent workflow runs and safety against git pollution [.archon/workflows/sdlc/upkeep/commands/assess.md:34-45]().

Sources: [.archon/workflows/sdlc/deliver/archon-deliver.yaml:90-115](), [.archon/workflows/sdlc/review/commands/review-synthesize.md:1-15](), [.archon/workflows/sdlc/implement/commands/implement.md:33-36]()

---

# Page: Workflow Packs, Plugins and Marketplace

# Workflow Packs, Plugins and Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/plugin-binary.ts](packages/cli/src/commands/plugin-binary.ts)
- [packages/cli/src/commands/plugin-chat.test.ts](packages/cli/src/commands/plugin-chat.test.ts)
- [packages/cli/src/commands/plugin-install.ts](packages/cli/src/commands/plugin-install.ts)
- [packages/cli/src/commands/plugin-pack.test.ts](packages/cli/src/commands/plugin-pack.test.ts)
- [packages/cli/src/commands/plugin.test.ts](packages/cli/src/commands/plugin.test.ts)
- [packages/cli/src/commands/plugin.ts](packages/cli/src/commands/plugin.ts)
- [packages/cli/src/commands/provider-upgrade.test.ts](packages/cli/src/commands/provider-upgrade.test.ts)
- [packages/cli/src/commands/workflow-protocol-receipt.test.ts](packages/cli/src/commands/workflow-protocol-receipt.test.ts)
- [packages/docs-web/src/data/plugins.test.ts](packages/docs-web/src/data/plugins.test.ts)
- [packages/docs-web/src/pages/plugins/[...id].astro](packages/docs-web/src/pages/plugins/[...id].astro)
- [packages/forge/package.json](packages/forge/package.json)
- [packages/forge/src/discovery-inspection.test.ts](packages/forge/src/discovery-inspection.test.ts)
- [packages/forge/src/discovery.test.ts](packages/forge/src/discovery.test.ts)
- [packages/forge/src/discovery.ts](packages/forge/src/discovery.ts)
- [packages/forge/src/fixtures/discovery-plugin.ts](packages/forge/src/fixtures/discovery-plugin.ts)
- [packages/git/src/workspace-sync.test.ts](packages/git/src/workspace-sync.test.ts)
- [packages/plugin-manifest/package.json](packages/plugin-manifest/package.json)
- [packages/plugin-manifest/src/index.test.ts](packages/plugin-manifest/src/index.test.ts)
- [packages/plugin-manifest/src/index.ts](packages/plugin-manifest/src/index.ts)
- [packages/plugin-manifest/src/store-binary.test.ts](packages/plugin-manifest/src/store-binary.test.ts)
- [packages/plugin-manifest/src/store.test.ts](packages/plugin-manifest/src/store.test.ts)
- [packages/plugin-manifest/src/store.ts](packages/plugin-manifest/src/store.ts)
- [packages/workflows/src/utils/idle-timeout.test.ts](packages/workflows/src/utils/idle-timeout.test.ts)
- [packages/workflows/src/utils/idle-timeout.ts](packages/workflows/src/utils/idle-timeout.ts)
- [scripts/check-package-edges.ts](scripts/check-package-edges.ts)

</details>



## Purpose and Scope
This page documents the architecture, schemas, and automation workflows underlying Archon's installable workflow packs, plugins, and the community marketplace. It details the `@archon/plugin-manifest` package and store, the CLI plugin installation lifecycle (`archon plugin add` / `archon plugin install`), the bundled plugins directory, marketplace data/validation scripts, and maintainer marketplace review workflows.

---

## 1. Plugin and Workflow Pack Manifests (`@archon/plugin-manifest`)

The `@archon/plugin-manifest` package defines the distribution contracts for Archon extensions: the author-owned `archon-plugin.json` manifest and local installation receipts. Because the CLI installer, workflow discovery engine, documentation site index, and release pipelines require these schemas without cyclic dependencies, the package declares runtime and peer dependencies on `@archon/paths`, `@archon/provider-contract`, `@archon/chat-contract`, and `zod` [packages/plugin-manifest/package.json:1-24]().

### Manifest Types and Store Schema
Manifests are discriminated by the `kind` field (`forge`, `workflow-pack`, `provider`, or `chat`) via `pluginManifestSchema` [packages/plugin-manifest/src/index.ts](). Installation receipts managed in `packages/plugin-manifest/src/store.ts` record the resolved commit, installation timestamp, and tracked files or tree paths under `ARCHON_HOME/plugins/installed/` and `ARCHON_HOME/plugins/packs/` [packages/plugin-manifest/src/store.ts:1-50](). The `scanReceipts` and `readReceipts` functions validate receipts and handle broken receipts or incompatible protocol receipts (such as older provider plugin protocols) [packages/plugin-manifest/src/store.ts:58-119]().

```mermaid
title "Plugin Manifest Schema and Store Architecture (Code Entity Space)"
graph TD
  A["pluginManifestSchema"] -->|discriminator kind=forge| B["forgeManifestSchema"]
  A -->|discriminator kind=workflow-pack| C["workflowPackManifestSchema"]
  B --> D["pluginReceiptSchema"]
  C --> E["pluginReceiptSchema"]
  D --> F["isBinaryReceipt"]
  E --> G["scanReceipts"]
  G --> H["readReceipts"]
  H --> I["receiptPath"]
  H --> J["packTreePath"]

  sub5["@archon/plugin-manifest"]
  click A "packages/plugin-manifest/src/index.ts"
  click G "packages/plugin-manifest/src/store.ts"
  click H "packages/plugin-manifest/src/store.ts"
  click I "packages/plugin-manifest/src/store.ts"
  click J "packages/plugin-manifest/src/store.ts"
```
Sources: [packages/plugin-manifest/package.json:1-24](), [packages/plugin-manifest/src/index.ts:1-140](), [packages/plugin-manifest/src/store.ts:1-186]()

---

## 2. CLI Installation Engine (`archon plugin` Commands)

The CLI interface implemented in `packages/cli/src/commands/plugin.ts` handles remote fetching, version resolution, compatibility checking, and verification of plugins and workflow packs [packages/cli/src/commands/plugin.ts:1-74]().

### Installation Flow and Resolution
1. **Ref Parsing**: `parsePluginRef` validates input formats like `owner/repo[/path][@tag]` [packages/cli/src/commands/plugin.ts:50-50]().
2. **Repository & Tag Resolution**: Uses git commands (`git ls-remote`, `git fetch`) and release fetches rather than heavy GitHub APIs, avoiding rate limits [packages/cli/src/commands/plugin.ts:1-16]().
3. **Mutation Locking**: Mutations are guarded by `withPluginMutationLock` [packages/cli/src/commands/plugin.ts:55-64]().
4. **Execution Pipeline**: `installPlugin` in `packages/cli/src/commands/plugin-install.ts` scans receipts, checks `assertInstallAllowed`, resolves sources, and dispatches binary or pack installation routines [packages/cli/src/commands/plugin-install.ts:1-84]().

```mermaid
title "CLI Plugin Installation Pipeline (Code Entity Space)"
graph TD
  A["pluginCommand"] --> B["parsePluginRef"]
  B --> C["withPluginMutationLock"]
  C --> D["installPlugin"]
  D --> E["assertInstallAllowed"]
  D --> F["scanReceipts"]
  D --> G["resolveSource"]
  G --> H["installBinaryPlugin"]
  G --> I["installPack"]

  sub5["@archon/cli"]
  click A "packages/cli/src/commands/plugin.ts"
  click B "packages/cli/src/commands/plugin.ts"
  click C "packages/cli/src/commands/plugin.ts"
  click D "packages/cli/src/commands/plugin-install.ts"
  click E "packages/cli/src/commands/plugin-install.ts"
  click F "packages/plugin-manifest/src/store.ts"
```
Sources: [packages/cli/src/commands/plugin.ts:1-74](), [packages/cli/src/commands/plugin-install.ts:1-102](), [packages/plugin-manifest/src/store.ts:1-119]()

---

## 3. Bundled Plugins and the `plugins/` Directory

Archon maintains standalone plugin directories in the repository (such as `packages/chat-slack` or bundled forge binaries) which are packaged into binary distribution assets or loaded as out-of-process workers [packages/docs-web/src/content/docs/guides/publishing-plugins.md:114-132](). 

Plugin discovery across filesystem directories or configured paths is handled by `@archon/forge/discovery` via `discoverPlugins`, which scans candidate binaries matching naming patterns like `archon-forge-([a-z0-9-]+)(?:\.exe)?$` and performs metadata handshakes [packages/forge/src/discovery.ts:1-206](). Chat plugins communicate over out-of-process contracts using `@archon/chat-contract`, separating transport logic from the core workflow engine.

Sources: [packages/forge/src/discovery.ts:1-206](), [packages/docs-web/src/content/docs/guides/publishing-plugins.md:114-132]()

---

## 4. Marketplace Data and Validation Scripts

The community marketplace catalogs verified workflow packs and plugins hosted externally [packages/docs-web/src/data/marketplace.ts:1-41]().

### Marketplace Entry Structure and Validation
Each entry defines a `slug`, author attribution, secure repository `sourceUrl`, pinned commit `SHA`, and compatibility metadata [packages/docs-web/src/data/marketplace.ts:1-41](). Validation scripts inspect submitted workflow files inside `$ARTIFACTS_DIR/source/` using `@archon/workflows` parsing utilities to ensure complete runtime conformance before indexing [.archon/scripts/marketplace-validate-schema.ts:1-106]().

Sources: [packages/docs-web/src/data/marketplace.ts:1-41](), [.archon/scripts/marketplace-validate-schema.ts:1-106]()

---

## 5. Maintainer Marketplace Review Workflows

Marketplace submissions are inspected and vetted through automated GitHub Actions and Archon DAG workflows like `maintainer-review-pr.yaml` and marketplace auto-review pipelines [.github/workflows/marketplace-auto-review.yml:1-75](), [.archon/workflows/maintainer/maintainer-review-pr.yaml:1-177]().

### Review DAG Execution
1. **Metadata & Diff Extraction**: Retrieves PR details and diffs using `gh pr view` and `gh pr diff` [.archon/workflows/maintainer/maintainer-review-pr.yaml:52-80]().
2. **Aspect Classification**: Uses an LLM node (`review-classify`) with structured JSON outputs to determine which review aspects (code-review, error-handling, test-coverage, comment-quality, docs-impact) apply [.archon/workflows/maintainer/maintainer-review-pr.yaml:88-136]().
3. **Parallel Specialized Review Nodes**: Dispatches specialized command nodes conditionally based on classifier outcomes [.archon/workflows/maintainer/maintainer-review-pr.yaml:141-169]().
4. **Synthesis & Action**: Aggregates reviews and posts findings or performs automated merges.

Sources: [.github/workflows/marketplace-auto-review.yml:1-75](), [.archon/workflows/maintainer/maintainer-review-pr.yaml:1-177]()

---

# Page: Attention Queue, Triggers and Run Ownership

# Attention Queue, Triggers and Run Ownership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/trigger-poll.integration.spec.ts](packages/cli/src/commands/trigger-poll.integration.spec.ts)
- [packages/cli/src/commands/trigger-store.integration.spec.ts](packages/cli/src/commands/trigger-store.integration.spec.ts)
- [packages/cli/src/commands/trigger.integration.spec.ts](packages/cli/src/commands/trigger.integration.spec.ts)
- [packages/cli/src/commands/trigger.ts](packages/cli/src/commands/trigger.ts)
- [packages/cli/src/commands/workflow-attention-watch.integration.spec.ts](packages/cli/src/commands/workflow-attention-watch.integration.spec.ts)
- [packages/cli/src/commands/workflow-attention.integration.spec.ts](packages/cli/src/commands/workflow-attention.integration.spec.ts)
- [packages/cli/src/commands/workflow-attention.ts](packages/cli/src/commands/workflow-attention.ts)
- [packages/cli/src/commands/workflow-terminal-event.integration.spec.ts](packages/cli/src/commands/workflow-terminal-event.integration.spec.ts)
- [packages/cli/src/commands/workflow-transcript.integration.spec.ts](packages/cli/src/commands/workflow-transcript.integration.spec.ts)
- [packages/cli/src/commands/workflow-wait.integration.spec.ts](packages/cli/src/commands/workflow-wait.integration.spec.ts)
- [packages/cli/src/test-support/resource-start-store.ts](packages/cli/src/test-support/resource-start-store.ts)
- [packages/cli/src/utils/detached-run-control.integration.spec.ts](packages/cli/src/utils/detached-run-control.integration.spec.ts)
- [packages/cli/src/utils/detached-run-control.ts](packages/cli/src/utils/detached-run-control.ts)
- [packages/cli/src/utils/fixtures/detached-run-owner.ts](packages/cli/src/utils/fixtures/detached-run-owner.ts)
- [packages/core/src/db/provider-attempts.postgres.integration.test.ts](packages/core/src/db/provider-attempts.postgres.integration.test.ts)
- [packages/core/src/db/provider-attempts.ts](packages/core/src/db/provider-attempts.ts)
- [packages/core/src/db/resource-slots.ts](packages/core/src/db/resource-slots.ts)
- [packages/core/src/db/resource-starts.integration.test.ts](packages/core/src/db/resource-starts.integration.test.ts)
- [packages/core/src/db/resource-starts.ts](packages/core/src/db/resource-starts.ts)
- [packages/core/src/db/workflow-run-resume.test.ts](packages/core/src/db/workflow-run-resume.test.ts)
- [packages/core/src/db/workflow-run-resume.ts](packages/core/src/db/workflow-run-resume.ts)
- [packages/core/src/services/provider-admission.integration.test.ts](packages/core/src/services/provider-admission.integration.test.ts)
- [packages/core/src/services/run-live-owner.test.ts](packages/core/src/services/run-live-owner.test.ts)
- [packages/core/src/services/run-live-owner.ts](packages/core/src/services/run-live-owner.ts)
- [packages/core/src/services/run-owner-stop.test.ts](packages/core/src/services/run-owner-stop.test.ts)
- [packages/core/src/services/run-owner-stop.ts](packages/core/src/services/run-owner-stop.ts)
- [packages/core/src/workflows/resource-start-host.ts](packages/core/src/workflows/resource-start-host.ts)
- [packages/docs-web/src/content/docs/getting-started/operate.md](packages/docs-web/src/content/docs/getting-started/operate.md)
- [packages/docs-web/src/content/docs/guides/workflow-triggers.md](packages/docs-web/src/content/docs/guides/workflow-triggers.md)
- [packages/server/src/services/resource-start-hosting.integration.test.ts](packages/server/src/services/resource-start-hosting.integration.test.ts)
- [packages/server/src/services/webhook-source-plugins.ts](packages/server/src/services/webhook-source-plugins.ts)
- [packages/workflows/src/attention-queue.ts](packages/workflows/src/attention-queue.ts)
- [packages/workflows/src/attention-watch.test.ts](packages/workflows/src/attention-watch.test.ts)
- [packages/workflows/src/attention-watch.ts](packages/workflows/src/attention-watch.ts)
- [packages/workflows/src/engine-port.ts](packages/workflows/src/engine-port.ts)
- [packages/workflows/src/file-store/admission.test.ts](packages/workflows/src/file-store/admission.test.ts)
- [packages/workflows/src/file-store/admission.ts](packages/workflows/src/file-store/admission.ts)
- [packages/workflows/src/file-store/lock.integration.test.ts](packages/workflows/src/file-store/lock.integration.test.ts)
- [packages/workflows/src/file-store/lock.ts](packages/workflows/src/file-store/lock.ts)
- [packages/workflows/src/resource-start-store.ts](packages/workflows/src/resource-start-store.ts)
- [scripts/migrate-state-dir.test.ts](scripts/migrate-state-dir.test.ts)

</details>



## Purpose and Scope
This document details the architecture and implementation of Archon’s asynchronous workflow coordination subsystems located in `@archon/workflows`, `@archon/core`, and `@archon/cli`. It covers the attention queue model for paused runs, store conformance semantics, live execution ownership tracking via local IPC sockets, process-tree termination bounds, and external workflow triggers driven by schedules and webhook source plugins.

---

## 1. The Attention Queue and Paused Run Management
The attention queue surfaces workflow runs that require human intervention, administrative inspection, or resume after provider usage limits expire [packages/docs-web/src/content/docs/getting-started/operate.md:33-49](). Queue data is projected uniformly whether backed by SQLite or file-store adapters.

### Queue Item Kinds and Semantics
Items in the queue map to specific execution states defined in workflow run schemas:
- **`attention`**: Produced by `wait: attention` nodes [packages/docs-web/src/content/docs/getting-started/operate.md:43-45](). These accept structured responses according to a declared form and options list.
- **`awaiting_response`**: Triggered by approval gates [packages/docs-web/src/content/docs/getting-started/operate.md:43-46](). These accept binary approval, rejection, or text responses via CLI or API.
- **`usage_limit`**: Indicates a run paused because an AI provider hit rate limits or usage caps [packages/docs-web/src/content/docs/getting-started/operate.md:43-50](). These resume automatically once the provider reset timestamp passes or can be forced via `resume`.
- **`unreadable`**: Represents corrupted state or unresolvable sub-run trees where the engine lacks necessary context or frozen source configurations [packages/docs-web/src/content/docs/getting-started/operate.md:43-52]().

### Transaction View and Store Conformance
In file-store backends, transaction views provide transactional isolation over runs and event feeds, validating run states via `resumableRun()` and managing capacity limits and queue writes [packages/workflows/src/file-store/transaction-view.ts:52-73]().

Store conformance suites validate that database adapters and file stores behave identically under race conditions, such as concurrent run claims or gate resolutions [packages/workflows/src/store-conformance.ts:68]().

Title: Attention Queue and Store Conformance Seam
```mermaid
graph TD
  sub5[""IWorkflowStore""] -->|"implements"| storeConf[""store-conformance.ts""]
  sub5 -->|"queries"| transView[""createTransactionView""]
  transView -->|"validates"| resRun[""resumableRun""]
  resRun -->|"inspects"| runSchema[""WorkflowRun""]
  
  classDef default stroke:#000,fill:none;
```

Sources: `packages/workflows/src/file-store/transaction-view.ts:52-73](), `packages/workflows/src/store-conformance.ts:166-197](), `packages/docs-web/src/content/docs/getting-started/operate.md:12-83`()

---

## 2. Run-Attention Router and Live-Owner Process-Tree Tracking
To prevent split-brain execution and ensure responsiveness when runs pause or terminate unexpectedly, Archon couples durable database states with live process-owner tracking.

### Live-Owner IPC Endpoints
Each executing workflow run attempts to bind a local Unix domain socket or named pipe managed by `startRunLiveOwner` in `packages/core/src/services/run-live-owner.ts` [packages/core/src/workflows/resource-start-host.ts:72-72](). 
- **Ownership Verification**: `isRunOwnedByThisProcess` inspects whether the local process actively holds the socket file for a given `runId` [packages/cli/src/utils/detached-run-control.integration.spec.ts:9-13]().
- **Watchers and Doorbells**: Background routines attach listeners to the owner's liveness endpoint. When an owner disconnects or signals attention, watchers receive events (`attention`, `control_handoff`, or disconnect) [packages/workflows/src/attention-watch.ts:31-34]().

### Waiting on Run Attention
`waitForRunAttention` blocks until a run transitions to a state requiring attention, loses its live owner, or hits a deadline [packages/core/src/services/run-attention-watch.ts:94-100](). It relies on optional doorbells for immediate notification without relying solely on polling intervals:

```typescript
export async function waitForRunAttention(
  store: RunAttentionReadStore,
  runId: string,
  opts: RunAttentionWaitOptions = {}
): Promise<RunWaitResult>
```
*[packages/core/src/services/run-attention-watch.ts:94-98]*

Title: Run Attention and Live-Owner Watch Pipeline
```mermaid
graph TD
  waitForAtt[""waitForRunAttention""] -->|"registers"| doorbell[""WorkflowEventDoorbell""]
  waitForAtt -->|"polls or listens"| watchOwner[""watchRunLiveOwner""]
  watchOwner -->|"socket ping"| ipcSock[""runLiveOwnerPath""]
  ipcSock -->|"detects death"| ownerLost[""owner_lost result""]
  ipcSock -->|"detects pause"| attResult[""attention result""]
  
  classDef default stroke:#000,fill:none;
```

Sources: `packages/core/src/services/run-attention-watch.ts:94-170](), `packages/cli/src/utils/detached-run-control.integration.spec.ts:9-13](), `packages/workflows/src/attention-watch.ts:31-34`()

---

## 3. Run Stop Bounds and Graceful Termination
When runs are aborted, cancelled, or superseded, Archon enforces strict process-tree termination boundaries to clean up child worker processes and release resource locks.

### Grace Periods and Termination Windows
- **Stop Requests**: `requestDetachedRunStop` coordinates stopping running detached workflows by communicating with the active owner endpoint [packages/cli/src/commands/workflow-wait.integration.spec.ts:17-17]().
- **Process Tree Claims**: `claimDetachedRunProcessOwner` establishes process group or job object leadership on POSIX and Windows platforms respectively [packages/cli/src/utils/detached-run-control.ts:14-29]().

### Process Tree Cleanup
`terminateTree` and `terminateWindowsTree` handle cross-platform process group extermination [packages/paths/src/plugin-process.ts:18-46](). On POSIX systems, it targets process groups (`process.kill(-pid, posixSignal)`), while Windows implementations utilize `taskkill.exe /PID <pid> /T /F` coupled with liveness verification [packages/paths/src/plugin-process.ts:23-55](). File store locks also guard concurrent accesses with handle retry loops [packages/workflows/src/file-store/lock.ts:89-125]().

Sources: `packages/cli/src/commands/workflow-wait.integration.spec.ts:17-17](), `packages/cli/src/utils/detached-run-control.ts:14-29](), `packages/workflows/src/file-store/lock.ts:89-125`()

---

## 4. Workflow Triggers and Resource-Start Hosting
Triggers allow automated or scheduled entry points—such as cron schedules, GitHub events, or Standard Webhooks—to initiate governed workflow runs [packages/cli/src/commands/trigger.ts:35-44]().

### Resource-Start Hosting Architecture
Trigger receipts are prepared and admitted through the host-side infrastructure defined in `packages/core/src/workflows/resource-start-host.ts`.

Title: Workflow Trigger Admission and Hosting Flow
```mermaid
graph TD
  webhookOrSchedule[""Webhook or Schedule""] -->|"receives"| triggerCmd[""archon trigger fire""]
  triggerCmd -->|"invokes"| prepBinding[""prepareBinding""]
  prepBinding -->|"captures source"| capSrc[""withCapturedSource""]
  prepBinding -->|"validates inputs"| valInputs[""resolveDeclaredInputs""]
  prepBinding -->|"stores receipt"| admStore[""ResourceStartStore""]
  admStore -->|"drains via"| drainHost[""drainResourceStartHost""]
  drainHost -->|"spawns detached"| spawnAdmitted[""spawnAdmitted""]
  spawnAdmitted -->|"executes"| engineSubmit[""Engine submit""]
  
  classDef default stroke:#000,fill:none;
```

### Key Trigger Components
- **`prepareBinding`**: Freezes workflow source trees, validates input contracts (`resolveDeclaredInputs`), and commits admission intents [packages/core/src/workflows/resource-start-host.ts:100-164]().
- **`spawnAdmitted`**: Located in `packages/cli/src/commands/trigger.ts`, this function takes admitted request IDs and spawns detached CLI worker subprocesses (`archon trigger execute <requestId>`) with isolated logging in `ARCHON_HOME/logs/` [packages/cli/src/commands/trigger.ts:68-99]().
- **Overlap Policies**: Triggers support execution configuration validation via schemas such as `timerTriggerConfigSchema` to manage recurring schedules or event-driven hook processing [packages/cli/src/commands/trigger.ts:35-44]().

Sources: `packages/core/src/workflows/resource-start-host.ts:100-164](), `packages/cli/src/commands/trigger.ts:35-99](), `packages/cli/src/commands/trigger.integration.spec.ts:156-180`()

---

# Page: AI Providers and Orchestration

# AI Providers and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/workflows/sdlc/.shared/forge-check.ts](.archon/workflows/sdlc/.shared/forge-check.ts)
- [packages/adapters/src/chat/telegram/adapter.test.ts](packages/adapters/src/chat/telegram/adapter.test.ts)
- [packages/adapters/src/chat/telegram/adapter.ts](packages/adapters/src/chat/telegram/adapter.ts)
- [packages/docs-web/src/content/docs/adapters/telegram.md](packages/docs-web/src/content/docs/adapters/telegram.md)
- [packages/provider-contract/src/registration.ts](packages/provider-contract/src/registration.ts)
- [packages/providers/src/community/deprecation.ts](packages/providers/src/community/deprecation.ts)
- [packages/providers/src/index.ts](packages/providers/src/index.ts)
- [packages/providers/src/registry.test.ts](packages/providers/src/registry.test.ts)
- [packages/providers/src/registry.ts](packages/providers/src/registry.ts)

</details>



Archon connects to high-level AI providers and orchestrates agent sessions to execute autonomous coding workflows. This page provides a high-level overview of the `IAgentProvider` abstraction, message orchestration routing, and security boundaries.

For deep technical details, refer to the following child pages:
- **[AI Provider Implementations](#4.1)** — Details on `IAgentProvider` and `@archon/provider-contract`, the provider registry, the `ProviderCapabilities` matrix, built-in providers (`ClaudeProvider`, `CodexProvider`, `PiProvider`), community providers (`OpencodeProvider`, `CopilotProvider`), binary resolution, streaming chunks, and error formatting [packages/providers/src/index.ts:1-66](), [packages/providers/src/registry.ts:1-46](), [packages/provider-contract/src/registration.ts:1-35]().
- **[Orchestrator and Command Handler](#4.2)** — Details on `OrchestratorAgent` message routing, `parseOrchestratorCommands`, `dispatchBackgroundWorkflow`, command handler slash commands, workflow operations, adoption lanes, and user AI preferences [packages/providers/src/registry.ts:99-115]().
- **[Credentials, Auth and Security](#4.3)** — Details on the credential vault, user provider keys, OAuth bridge, GitHub App vs PAT routing, env-leak gating, per-node tool restrictions, and path validation [packages/providers/src/registry.ts:69-93]().

---

## AI Provider Abstraction and Capabilities

Archon abstracts AI models behind the `IAgentProvider` interface managed by the provider registry [packages/providers/src/registry.ts:69-115](). This design enables a uniform streaming interface via `AsyncGenerator<MessageChunk>` across different upstream SDKs and CLIs.

Maintained built-in providers include Claude, Codex, and Pi, while community-contributed integrations supply OpenCode and Copilot support [packages/providers/src/index.ts:37-60](), [packages/provider-contract/src/registration.ts:6-10](). Each provider registers its capabilities through `ProviderCapabilities` to inform the workflow engine about features like session resume, tool restrictions, and background execution [packages/providers/src/registry.test.ts:36-65]().

For implementation details, binary resolution, and streaming behavior, see [AI Provider Implementations](#4.1).

Title: "Provider Abstraction Bridge"
```mermaid
graph TD
    NLSpace[""NaturalLanguageRequestSpace""] --> Registry[""getAgentProvider()""]
    
    subgraph "Code Entity Space"
        Registry --> Claude[""ClaudeProvider""]
        Registry --> Codex[""CodexProvider""]
        Registry --> Pi[""PiProvider""]
    end
    
    Claude --> SDKClaude["""@anthropic-ai/claude-agent-sdk" "sendQuery()""]
    Codex --> SDKCodex["""CodexProvider" "sendQuery()""]
    Pi --> SDKPi["""PiProvider" "sendQuery()""]
```

Sources: [packages/providers/src/index.ts:37-60](), [packages/providers/src/registry.ts:69-115](), [packages/providers/src/registry.test.ts:36-65](), [packages/provider-contract/src/registration.ts:6-10]()

---

## Orchestration and Message Routing

The **Orchestrator** acts as the central entry point for incoming platform messages. It classifies user intent, routes slash commands via `parseOrchestratorCommands`, and manages background workflow dispatching through `dispatchBackgroundWorkflow` and command handlers [packages/providers/src/registry.ts:99-115]().

Incoming messages are evaluated to determine whether to trigger administrative commands, route through the agent loop for natural language intent classification, or execute DAG workflows according to user model tiers and preferences.

For detailed routing mechanics and preference handling, see [Orchestrator and Command Handler](#4.2).

Title: "Orchestration Pipeline Bridge"
```mermaid
graph TD
    NLMsg[""NaturalLanguageMessageSpace""] --> Orch[""OrchestratorAgent""]
    
    subgraph "Code Entity Space"
        Orch --> Reg[""getAgentProvider()""]
        Orch --> RegEntry[""getRegistration()""]
        Reg --> Prov[""IAgentProvider.sendQuery()""]
    end
    
    Prov --> Res[""AsyncGenerator<MessageChunk>""]
```

Sources: [packages/providers/src/registry.ts:99-115](), [packages/providers/src/registry.test.ts:36-65]()

---

## Credentials, Auth and Security

Archon enforces strict isolation and security controls to prevent environment leakage and unauthorized tool access during agent runs.

- **Credential Vault & Keys**: User-provided provider keys and OAuth tokens are stored securely and injected dynamically per run based on provider catalog requirements [packages/provider-contract/src/registration.ts:103-151]().
- **Environment Isolation & Gating**: Subprocesses and containers receive filtered environments to prevent secret leakage, gating execution based on allowlists and path validation rules [.archon/workflows/sdlc/.shared/forge-check.ts:59-76]().
- **Tool Restrictions**: Workflows can restrict tool availability (e.g., limiting Bash access on untrusted nodes) via `ProviderCapabilities` defined during provider registration [packages/providers/src/registry.test.ts:40-48]().

For credential vaulting, OAuth bridges, and webhook verification, see [Credentials, Auth and Security](#4.3).

Sources: [packages/provider-contract/src/registration.ts:103-151](), [packages/providers/src/registry.test.ts:40-48](), [.archon/workflows/sdlc/.shared/forge-check.ts:59-76]()

---

# Page: AI Provider Implementations

# AI Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/chat-slack/src/test/driver.ts](packages/chat-slack/src/test/driver.ts)
- [packages/core/src/providers/codex-process.test.ts](packages/core/src/providers/codex-process.test.ts)
- [packages/core/src/providers/fixtures/codex-process.ts](packages/core/src/providers/fixtures/codex-process.ts)
- [packages/core/src/providers/fixtures/process-provider-data.ts](packages/core/src/providers/fixtures/process-provider-data.ts)
- [packages/core/src/providers/fixtures/process-provider.ts](packages/core/src/providers/fixtures/process-provider.ts)
- [packages/core/src/providers/process-provider.test.ts](packages/core/src/providers/process-provider.test.ts)
- [packages/core/src/providers/process-provider.ts](packages/core/src/providers/process-provider.ts)
- [packages/core/src/providers/process-registration.test.ts](packages/core/src/providers/process-registration.test.ts)
- [packages/core/src/providers/process-registration.ts](packages/core/src/providers/process-registration.ts)
- [packages/core/src/test/conversation-detach.ts](packages/core/src/test/conversation-detach.ts)
- [packages/core/src/utils/error-formatter.test.ts](packages/core/src/utils/error-formatter.test.ts)
- [packages/core/src/utils/error-formatter.ts](packages/core/src/utils/error-formatter.ts)
- [packages/docs-web/src/content/docs/contributing/adding-a-community-provider.mdx](packages/docs-web/src/content/docs/contributing/adding-a-community-provider.mdx)
- [packages/docs-web/src/content/docs/getting-started/ai-assistants.md](packages/docs-web/src/content/docs/getting-started/ai-assistants.md)
- [packages/docs-web/src/content/docs/guides/publishing-plugins.md](packages/docs-web/src/content/docs/guides/publishing-plugins.md)
- [packages/docs-web/src/content/docs/reference/provider-capabilities.md](packages/docs-web/src/content/docs/reference/provider-capabilities.md)
- [packages/provider-contract/README.md](packages/provider-contract/README.md)
- [packages/provider-contract/schema/provider-contract.schema.json](packages/provider-contract/schema/provider-contract.schema.json)
- [packages/provider-contract/src/agent-provider.ts](packages/provider-contract/src/agent-provider.ts)
- [packages/provider-contract/src/fixtures/test-provider/main.ts](packages/provider-contract/src/fixtures/test-provider/main.ts)
- [packages/provider-contract/src/index.ts](packages/provider-contract/src/index.ts)
- [packages/provider-contract/src/plugin/compat.test.ts](packages/provider-contract/src/plugin/compat.test.ts)
- [packages/provider-contract/src/plugin/connect.ts](packages/provider-contract/src/plugin/connect.ts)
- [packages/provider-contract/src/plugin/index.ts](packages/provider-contract/src/plugin/index.ts)
- [packages/provider-contract/src/plugin/plugin.test.ts](packages/provider-contract/src/plugin/plugin.test.ts)
- [packages/provider-contract/src/plugin/rpc.test.ts](packages/provider-contract/src/plugin/rpc.test.ts)
- [packages/provider-contract/src/plugin/serve.ts](packages/provider-contract/src/plugin/serve.ts)
- [packages/provider-contract/src/plugin/wire.ts](packages/provider-contract/src/plugin/wire.ts)
- [packages/providers/src/claude/capabilities.ts](packages/providers/src/claude/capabilities.ts)
- [packages/providers/src/claude/failure.ts](packages/providers/src/claude/failure.ts)
- [packages/providers/src/claude/provider.test.ts](packages/providers/src/claude/provider.test.ts)
- [packages/providers/src/claude/provider.ts](packages/providers/src/claude/provider.ts)
- [packages/providers/src/codex/app-server.test.ts](packages/providers/src/codex/app-server.test.ts)
- [packages/providers/src/codex/app-server.ts](packages/providers/src/codex/app-server.ts)
- [packages/providers/src/codex/capabilities.ts](packages/providers/src/codex/capabilities.ts)
- [packages/providers/src/codex/credential-recheck.test.ts](packages/providers/src/codex/credential-recheck.test.ts)
- [packages/providers/src/codex/plugin.ts](packages/providers/src/codex/plugin.ts)
- [packages/providers/src/codex/provider.test.ts](packages/providers/src/codex/provider.test.ts)
- [packages/providers/src/codex/provider.ts](packages/providers/src/codex/provider.ts)
- [packages/providers/src/codex/scope.boundary.test.ts](packages/providers/src/codex/scope.boundary.test.ts)
- [packages/providers/src/codex/scope.ts](packages/providers/src/codex/scope.ts)
- [packages/providers/src/codex/turn-error.test.ts](packages/providers/src/codex/turn-error.test.ts)
- [packages/providers/src/codex/turn-error.ts](packages/providers/src/codex/turn-error.ts)
- [packages/providers/src/community/copilot/capabilities.ts](packages/providers/src/community/copilot/capabilities.ts)
- [packages/providers/src/community/opencode/capabilities.ts](packages/providers/src/community/opencode/capabilities.ts)
- [packages/providers/src/community/opencode/errors.ts](packages/providers/src/community/opencode/errors.ts)
- [packages/providers/src/community/opencode/multi-agent.ts](packages/providers/src/community/opencode/multi-agent.ts)
- [packages/providers/src/community/opencode/provider.test.ts](packages/providers/src/community/opencode/provider.test.ts)
- [packages/providers/src/community/opencode/runtime.ts](packages/providers/src/community/opencode/runtime.ts)
- [packages/providers/src/community/opencode/session.ts](packages/providers/src/community/opencode/session.ts)
- [packages/providers/src/community/pi/capabilities.ts](packages/providers/src/community/pi/capabilities.ts)
- [packages/providers/src/community/pi/event-bridge.test.ts](packages/providers/src/community/pi/event-bridge.test.ts)
- [packages/providers/src/community/pi/event-bridge.ts](packages/providers/src/community/pi/event-bridge.ts)
- [packages/providers/src/community/pi/options-translator.ts](packages/providers/src/community/pi/options-translator.ts)
- [packages/providers/src/community/pi/provider.test.ts](packages/providers/src/community/pi/provider.test.ts)
- [packages/providers/src/community/pi/provider.ts](packages/providers/src/community/pi/provider.ts)
- [packages/providers/src/community/pi/resource-loader.test.ts](packages/providers/src/community/pi/resource-loader.test.ts)
- [packages/providers/src/community/pi/resource-loader.ts](packages/providers/src/community/pi/resource-loader.ts)
- [packages/providers/src/community/pi/session-resolver.test.ts](packages/providers/src/community/pi/session-resolver.test.ts)
- [packages/providers/src/community/pi/session-resolver.ts](packages/providers/src/community/pi/session-resolver.ts)
- [packages/providers/src/test/codex-app-server-fake.ts](packages/providers/src/test/codex-app-server-fake.ts)
- [packages/providers/src/types.ts](packages/providers/src/types.ts)
- [scripts/fixtures/sdlc-fake-github.ts](scripts/fixtures/sdlc-fake-github.ts)
- [scripts/generate-capability-matrix.ts](scripts/generate-capability-matrix.ts)

</details>



This page documents the implementation of AI assistant clients in Archon (`@archon/providers`). Archon abstracts interaction with different AI providers through the `IAgentProvider` interface and `@archon/provider-contract`, providing specialized implementations for Claude, Codex, OpenCode, GitHub Copilot, and Pi.

Sources: [packages/providers/src/types.ts:1-56]()

---

## 1. `IAgentProvider` and Provider Contract (`@archon/provider-contract`)

The `IAgentProvider` interface defines a unified contract for sending queries and receiving streamed responses. This abstraction allows the workflow engine and orchestrator to remain agnostic of the underlying provider's specific SDK or transport mechanism.

| Method | Description |
|--------|-------------|
| `sendQuery` | Sends a prompt and returns an `AsyncGenerator<MessageChunk>` for streaming execution. [packages/providers/src/types.ts:14-16]() |
| `getCapabilities` | Returns `ProviderCapabilities` detailing supported features (e.g., MCP, skills, structured output tier). [packages/providers/src/types.ts:24-28]() |
| `getType` | Returns the client identifier string (e.g., `'claude'`, `'codex'`, `'pi'`, `'copilot'`, `'opencode'`). [packages/providers/src/types.ts:15-28]() |

The provider registry (`registry.ts`) manages singleton instances and resolves the appropriate provider implementation based on workflow or user configuration.

### Provider Capabilities Matrix

Each provider advertises its capabilities via `ProviderCapabilities`. This matrix determines whether a workflow node's requirements (such as `output_format` or `mcp`) can be fulfilled by the selected model tier.

| Feature | Claude | Codex | Opencode | Copilot | Pi |
|---------|--------|-------|----------|---------|----|
| **Structured Output** | Enforced | Enforced | Enforced | Best-effort | Best-effort [packages/docs-web/src/content/docs/getting-started/ai-assistants.md:38-43]() |
| **Session Resume** | Yes | Yes | Yes | No | Yes [packages/providers/src/community/pi/provider.test.ts:29-42]() |
| **MCP Support** | Yes | Yes | No | No | Yes [packages/providers/src/community/pi/provider.test.ts:29-42]() |
| **Thinking Blocks** | Yes | No | No | No | No [packages/providers/src/claude/capabilities.ts:1-20](), [packages/providers/src/codex/capabilities.ts:1-20]() |

Sources: [packages/providers/src/types.ts:1-28](), [packages/docs-web/src/content/docs/getting-started/ai-assistants.md:38-43](), [packages/providers/src/community/pi/provider.test.ts:29-42]()

---

## 2. Streaming Chunks and Token Usage

Providers stream responses back to the orchestrator using a uniform `MessageChunk` structure. Common chunk types include:
- `assistant`: Incremental text blocks produced during model reasoning [packages/providers/src/claude/provider.ts:150-176]().
- `tool_use`: Execution requests for native or MCP tools [packages/providers/src/types.ts:1-28]().
- `result`: Terminal chunk containing final token consumption, cost metrics, and stop reasons [packages/providers/src/community/pi/event-bridge.ts:112-121]().

Token usage is normalized across SDKs to track input, output, cache reads, and cache writes uniformly via `mergeTokenUsage` and `usageToTokens` [packages/providers/src/types.ts:33-34](), [packages/providers/src/community/pi/event-bridge.ts:112-121]().

Sources: [packages/providers/src/types.ts:1-34](), [packages/providers/src/claude/provider.ts:150-176](), [packages/providers/src/community/pi/event-bridge.ts:112-121]()

---

## 3. Concrete Provider Implementations

### ClaudeProvider
`ClaudeProvider` wraps the Anthropic Claude Agent SDK. It handles subprocess isolation, environment sanitization, and binary resolution [packages/providers/src/claude/provider.ts:1-53]().
- **Binary Resolution**: Resolves the executable via `CLAUDE_BIN_PATH`, `assistants.claude.claudeBinaryPath`, or default OS install paths (`~/.local/bin/claude`) [packages/providers/src/claude/provider.ts:21-29](), [packages/providers/src/claude/provider.ts:52]()
- **Environment Safety**: Sanitizes subprocess environment variables via `buildProviderSubprocessEnv` and supports global authentication flags (`CLAUDE_USE_GLOBAL_AUTH`) [packages/providers/src/claude/provider.ts:31-32](), [packages/providers/src/claude/provider.ts:81-129]()

Sources: [packages/providers/src/claude/provider.ts:1-129](), [packages/providers/src/claude/provider.test.ts:65-80]()

### CodexProvider
`CodexProvider` integrates with the OpenAI Codex SDK, managing persistent thread objects over the `codex app-server` JSON-RPC protocol and mapping event streams to Archon chunks [packages/providers/src/codex/provider.ts:1-65]().
- **Reasoning Controls**: Supports `modelReasoningEffort` and parameter translation via `resolveModelReasoningEffort` [packages/providers/src/codex/provider.ts:58-63]()
- **App-Server Connection**: Manages process lifecycle, JSON-RPC requests, notifications, and tool call routing via `AppServerConnection` [packages/providers/src/codex/app-server.ts:1-58]()

Sources: [packages/providers/src/codex/provider.ts:1-65](), [packages/providers/src/codex/app-server.ts:1-58]()

### OpencodeProvider (Community)
`OpencodeProvider` provides an embedded runtime for the `opencode-ai` SDK, featuring multi-agent support and grammar-constrained JSON schema decoding [packages/providers/src/types.ts:43-44]().

Sources: [packages/providers/src/types.ts:43-44]()

### CopilotProvider (Community)
`CopilotProvider` wraps the GitHub Copilot CLI, resolving binary paths via environment overrides and applying prompt augmentation for JSON schema validation when native structured outputs are unavailable [packages/docs-web/src/content/docs/getting-started/ai-assistants.md:38-43](), [packages/providers/src/types.ts:41-42]().

Sources: [packages/docs-web/src/content/docs/getting-started/ai-assistants.md:38-43](), [packages/providers/src/types.ts:41-42]()

### PiProvider (Community)
`PiProvider` wraps the `@earendil-works/pi-coding-agent` SDK [packages/providers/src/community/pi/provider.ts:1-66]().
- **Subprocess Shim**: Uses `ensurePiPackageDirShim` to write a temporary `package.json` and set `PI_PACKAGE_DIR`, avoiding `process.execPath` resolution failures inside compiled Archon binaries [packages/providers/src/community/pi/provider.ts:33-34](), [packages/providers/src/community/pi/provider.test.ts:44-72]().
- **Event Bridge**: Bridges Pi's callback-based subscription model into an async generator using a single-consumer `AsyncQueue` [packages/providers/src/community/pi/event-bridge.ts:21-35]().

Sources: [packages/providers/src/community/pi/provider.ts:1-66](), [packages/providers/src/community/pi/event-bridge.ts:21-35](), [packages/providers/src/community/pi/provider.test.ts:44-72]()

---

## 4. Binary Resolution

Archon providers resolve their underlying CLIs dynamically based on environment configuration (`CLAUDE_BIN_PATH`, `COPILOT_BIN_PATH`), user configs (`assistants.claude.claudeBinaryPath`), or fallback discovery on standard system paths (e.g. `~/.local/bin/claude`) [packages/providers/src/claude/provider.ts:21-29](), [packages/docs-web/src/content/docs/getting-started/ai-assistants.md:64-72](). In development mode (`bun run`), providers default to package-managed or SDK-bundled native binaries.

Sources: [packages/providers/src/claude/provider.ts:21-29](), [packages/docs-web/src/content/docs/getting-started/ai-assistants.md:64-72]()

---

## 5. Error Formatting and Classification

The error classification layer inspects provider exceptions and transforms low-level SDK stack traces or error strings into actionable user feedback via `formatProviderFailure` and `classifyAndFormatError` [packages/core/src/utils/error-formatter.ts:43-123](). It covers:
- **Authentication Failures**: Rejects stale credentials and directs users to reconnection settings [packages/core/src/utils/error-formatter.ts:47-48]().
- **Quota & Rate Limits**: Extracts usage limits and rate limit timeouts [packages/core/src/utils/error-formatter.ts:49-58]().
- **Transient Failures**: Handles temporary backend errors with retry advice [packages/core/src/utils/error-formatter.ts:59-62]().

Sources: [packages/core/src/utils/error-formatter.ts:43-123]()

---

## 6. Architectural Data Flow and Mappings

### Diagram: Natural Language Space to Code Entity Space (Provider Query Dispatch)
This diagram maps abstract workflow execution prompts down to concrete provider SDK query execution methods.

```mermaid
graph TD
    UserPrompt["Workflow YAML Prompt / Chat Message"] --> DE["executeDagNode() @archon/workflows"]
    DE --> PR["registry.ts getProvider(type)"]
    PR --> CP["claude/provider.ts ClaudeProvider.sendQuery()"]
    PR --> CX["codex/provider.ts CodexProvider.sendQuery()"]
    PR --> PI["pi/provider.ts PiProvider.sendQuery()"]
    PR --> OC["opencode/provider.ts OpencodeProvider.sendQuery()"]
```

Sources: [packages/providers/src/types.ts:1-56](), [packages/providers/src/claude/provider.ts:31-67](), [packages/providers/src/codex/provider.ts:1-65](), [packages/providers/src/community/pi/provider.ts:66-83]()

### Diagram: Natural Language Space to Code Entity Space (Configuration and Auth Mapping)
This diagram links provider configurations and settings in `.archon/config.yaml` to their corresponding TypeScript parsing logic and environment builders.

```mermaid
graph LR
    ConfigYAML["config.yaml assistants.<provider>"] --> ParseConf["parseClaudeConfig / parseCodexConfig / parsePiConfig"]
    ParseConf --> ProviderEnv["buildRequestSubprocessEnv() / piAuthEnv()"]
    ProviderEnv --> SubprocessSpawn["Subprocess / AppServerConnection"]
```

Sources: [packages/providers/src/claude/provider.ts:48](), [packages/providers/src/claude/provider.ts:81-129](), [packages/providers/src/codex/provider.ts:35](), [packages/providers/src/community/pi/provider.ts:22]()

### Diagram: Configuration to Implementation Mapping
This diagram maps configuration option types to their respective provider classes.

```mermaid
graph LR
    T_CLAUDE["ClaudeProviderDefaults"] --> I_CLAUDE["ClaudeProvider"]
    T_CODEX["CodexProviderDefaults"] --> I_CODEX["CodexProvider"]
    T_PI["PiProviderDefaults"] --> I_PI["PiProvider"]
    T_COPILOT["CopilotProviderDefaults"] --> I_COPILOT["CopilotProvider"]
    T_OPENCODE["OpencodeProviderDefaults"] --> I_OPENCODE["OpencodeProvider"]
```

Sources: [packages/providers/src/types.ts:36-44]()

---

# Page: Orchestrator and Command Handler

# Orchestrator and Command Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/ai-tier-output.ts](packages/cli/src/commands/ai-tier-output.ts)
- [packages/cli/src/commands/ai.test.ts](packages/cli/src/commands/ai.test.ts)
- [packages/cli/src/commands/ai.ts](packages/cli/src/commands/ai.ts)
- [packages/cli/src/commands/setup-ai.ts](packages/cli/src/commands/setup-ai.ts)
- [packages/cli/src/commands/setup-env.test.ts](packages/cli/src/commands/setup-env.test.ts)
- [packages/cli/src/commands/workflow-abandon-output.ts](packages/cli/src/commands/workflow-abandon-output.ts)
- [packages/cli/src/test-support/workflow-harness-checkout.ts](packages/cli/src/test-support/workflow-harness-checkout.ts)
- [packages/core/src/db/adapters/__tests__/sqlite-resources.ts](packages/core/src/db/adapters/__tests__/sqlite-resources.ts)
- [packages/core/src/db/adapters/postgres-retry.test.ts](packages/core/src/db/adapters/postgres-retry.test.ts)
- [packages/core/src/db/isolation-environments.removal-claim.integration.test.ts](packages/core/src/db/isolation-environments.removal-claim.integration.test.ts)
- [packages/core/src/db/sql-state.ts](packages/core/src/db/sql-state.ts)
- [packages/core/src/handlers/command-handler.test.ts](packages/core/src/handlers/command-handler.test.ts)
- [packages/core/src/handlers/command-handler.ts](packages/core/src/handlers/command-handler.ts)
- [packages/core/src/handlers/commands/status.test.ts](packages/core/src/handlers/commands/status.test.ts)
- [packages/core/src/handlers/commands/status.ts](packages/core/src/handlers/commands/status.ts)
- [packages/core/src/handlers/commands/test-harness.ts](packages/core/src/handlers/commands/test-harness.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/operations/workflow-operations.test.ts](packages/core/src/operations/workflow-operations.test.ts)
- [packages/core/src/operations/workflow-operations.ts](packages/core/src/operations/workflow-operations.ts)
- [packages/core/src/orchestrator/dispatch/background.test.ts](packages/core/src/orchestrator/dispatch/background.test.ts)
- [packages/core/src/orchestrator/orchestrator-agent.test.ts](packages/core/src/orchestrator/orchestrator-agent.test.ts)
- [packages/core/src/orchestrator/orchestrator-agent.ts](packages/core/src/orchestrator/orchestrator-agent.ts)
- [packages/core/src/orchestrator/orchestrator.test.ts](packages/core/src/orchestrator/orchestrator.test.ts)
- [packages/core/src/services/cleanup-status.integration.test.ts](packages/core/src/services/cleanup-status.integration.test.ts)
- [packages/core/src/services/cleanup/merged-sweep.test.ts](packages/core/src/services/cleanup/merged-sweep.test.ts)
- [packages/core/src/services/cleanup/status-diagnostic.ts](packages/core/src/services/cleanup/status-diagnostic.ts)
- [packages/core/src/services/cleanup/test-harness.ts](packages/core/src/services/cleanup/test-harness.ts)
- [packages/core/src/test/orchestrator-agent-harness.ts](packages/core/src/test/orchestrator-agent-harness.ts)
- [packages/core/src/types/index.ts](packages/core/src/types/index.ts)
- [packages/isolation/src/store.ts](packages/isolation/src/store.ts)
- [packages/workflows/src/deps.ts](packages/workflows/src/deps.ts)

</details>



## Purpose and Scope

The Orchestrator and Command Handler subsystems form the central message-processing pipeline for Archon [packages/core/src/orchestrator/orchestrator-agent.ts:1-8](), [packages/core/src/handlers/command-handler.ts:1-5](). They manage inbound messages from various platform adapters (`IPlatformAdapter`), performing deterministic routing for slash commands and natural-language routing for AI-driven workflows [packages/core/src/orchestrator/orchestrator-agent.ts:73-84](), [packages/core/src/handlers/command-handler.ts:25-31]().

Key architectural components covered:
- **`OrchestratorAgent`**: Message ingress, conversation state tracking, and intent classification for multi-project awareness [packages/core/src/orchestrator/orchestrator-agent.ts:1-8]().
- **`CommandHandler`**: Deterministic slash command parsing and execution without LLM overhead [packages/core/src/handlers/command-handler.ts:1-23]().
- **Workflow Operations**: Shared business logic for runtime control (`approveWorkflow`, `rejectWorkflow`, `resumeWorkflow`, `abandonWorkflow`) [packages/core/src/operations/workflow-operations.ts:91-146]().
- **Adoption Lanes**: Managing run continuity and cross-restart state transition [packages/core/src/operations/workflow-adoption.ts:1]().
- **Per-User AI Preferences & Model Tiers**: User-specific configuration layers for provider keys, model tiers (`small`, `medium`, `large`), and custom aliases [packages/cli/src/commands/ai.ts:35-57]().

Sources: [packages/core/src/orchestrator/orchestrator-agent.ts:1-8](), [packages/core/src/handlers/command-handler.ts:1-5](), [packages/core/src/operations/workflow-operations.ts:91-146](), [packages/cli/src/commands/ai.ts:35-57]()

---

## OrchestratorAgent: AI Message Routing and Model Tiers

The `handleMessage` function in `orchestrator-agent.ts` is the single entry point for all platform messages [packages/core/src/orchestrator/orchestrator-agent.ts:79-84](). It inspects inbound payloads to check if they represent direct slash commands, or if they require delegation to the AI orchestrator [packages/core/src/orchestrator/orchestrator-agent.ts:96-109]().

```
Inbound Message -> Trimmed Check -> Slash Command? 
                                    ├── Yes -> CommandHandler / Deterministic Handler
                                    └── No  -> Conversation Lookup -> Prompt Builder -> IAgentProvider
```

When handling natural-language requests, `OrchestratorAgent` interacts with codebases, builds full system contexts, and streams responses via `IAgentProvider` implementations [packages/core/src/orchestrator/orchestrator-agent.ts:117-175]().

Sources: [packages/core/src/orchestrator/orchestrator-agent.ts:79-175](), [packages/core/src/types/index.ts:109-156]()

---

## CommandHandler: Deterministic Slash Commands

The `CommandHandler` processes deterministic commands directly through `handleCommand` without invoking language models [packages/core/src/handlers/command-handler.ts:25-31](). It delegates commands to targeted handlers based on the parsed verb [packages/core/src/handlers/command-handler.ts:32-55]().

### Supported Commands and Operations

| Command | Action / Role | Key Code Entity |
| :--- | :--- | :--- |
| `/help` | Display registered help menus | `helpCommand` [packages/core/src/handlers/command-handler.ts:35-36]() |
| `/status` | Report current run timing and workspace progress | `handleStatusCommand` [packages/core/src/handlers/command-handler.ts:37-38]() |
| `/commands` | List available command definitions | `listRegisteredCommands` [packages/core/src/handlers/command-handler.ts:39-40]() |
| `/reset` | Reset state or sessions for an actor | `handleResetCommand` [packages/core/src/handlers/command-handler.ts:41-42]() |
| `/worktree` | Manage git worktree environments | `handleWorktreeCommand` [packages/core/src/handlers/command-handler.ts:43-44]() |
| `/workflow` | Execute or inspect workflow tasks | `handleWorkflowCommand` [packages/core/src/handlers/command-handler.ts:45-46]() |
| `/init` | Initialize workspace configuration | `handleInitCommand` [packages/core/src/handlers/command-handler.ts:47-48]() |

Sources: [packages/core/src/handlers/command-handler.ts:25-55]()

---

## Background Workflow Dispatch and Isolation

When workflows are triggered via chat or API routes, Archon provisions execution contexts and invokes graph runners while ensuring isolation boundaries [packages/core/src/orchestrator/orchestrator-agent.ts:66-69]().

Title: "Natural Language Space to Code Entity Space: Workflow Dispatch Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserChat["UserChatInput"]
        OrchAgent["OrchestratorAgent.handleMessage"]
        ParsedCmd["ParsedCommandOrWorkflow"]
    end

    subgraph "CodeEntitySpace"
        Dispatch["dispatchOrchestratorWorkflow"]
        ResolveIso["validateAndResolveIsolation"]
        SyncRepo["Git.syncWorkspace"]
        Exec["WorkflowExecutor.executeWorkflow"]
        Store["WorkflowDeps Store Adapter"]
    end

    UserChat --> OrchAgent
    OrchAgent --> ParsedCmd
    ParsedCmd --> Dispatch
    Dispatch --> ResolveIso
    ResolveIso --> SyncRepo
    SyncRepo --> Exec
    Exec --> Store
```
Sources: [packages/core/src/orchestrator/orchestrator-agent.ts:79-109](), [packages/core/src/orchestrator/workflow-dispatch.ts]()

Sources: [packages/core/src/orchestrator/orchestrator-agent.ts:79-109]()

---

## Workflow Operations and Adoption Lanes

Runtime control over active, suspended, or paused runs is managed by `WorkflowOperations` interface implementations [packages/core/src/operations/workflow-operations.ts:91-146](). 

Title: "Natural Language Space to Code Entity Space: Operations Execution"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SlashInput["UserChatSlashCommand"]
        Adapter["IPlatformAdapter.sendMessage"]
    end

    subgraph "CodeEntitySpace"
        Handler["CommandHandler.handleCommand"]
        Ops["WorkflowOperations.approveWorkflow"]
        DbWriter["WorkflowStore.updateWorkflowRun"]
    end

    SlashInput --> Adapter
    Adapter --> Handler
    Handler --> Ops
    Ops --> DbWriter
```
Sources: [packages/core/src/handlers/command-handler.ts:25-55](), [packages/core/src/operations/workflow-operations.ts:91-146]()

Key operations provided by `createWorkflowOperations`:
- **Approval Handling**: `approveWorkflow` validates run state and records CAS gate resolution [packages/core/src/operations/workflow-operations.ts:112-117]().
- **Rejection & Rework**: `rejectWorkflow` processes rejection reasons and triggers corrective workflows [packages/core/src/operations/workflow-operations.ts:118-123]().
- **Cancellation & Abandonment**: `cancelWorkflow` and `abandonWorkflow` safely terminate execution processes and reclaim isolated containers or worktrees [packages/core/src/operations/workflow-operations.ts:103-107]().

Sources: [packages/core/src/operations/workflow-operations.ts:91-146]()

---

## Per-User AI Preferences and Model Tiers

The user AI configuration and credential flow, exposed via `archon ai` CLI commands, manages individual provider configurations and model aliases [packages/cli/src/commands/ai.ts:3-12]().

Preferences such as small, medium, and large model tiers are resolved through user configuration scopes and persistence stores [packages/cli/src/commands/ai.ts:35-57](). This allows individual users on a shared server instance to execute workflows using their own model preferences or API credentials.

Sources: [packages/cli/src/commands/ai.ts:3-57]()

---

# Page: Credentials, Auth and Security

# Credentials, Auth and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/PRPs/issues/completed/issue-1168.md](.claude/PRPs/issues/completed/issue-1168.md)
- [Caddyfile.example](Caddyfile.example)
- [auth-service/server.js](auth-service/server.js)
- [packages/adapters/src/forge/github/source-plugin.test.ts](packages/adapters/src/forge/github/source-plugin.test.ts)
- [packages/adapters/src/forge/github/source-plugin.ts](packages/adapters/src/forge/github/source-plugin.ts)
- [packages/adapters/src/forge/github/workflow-signal.integration.test.ts](packages/adapters/src/forge/github/workflow-signal.integration.test.ts)
- [packages/cli/src/commands/doctor-connected-providers.ts](packages/cli/src/commands/doctor-connected-providers.ts)
- [packages/cli/src/commands/setup-env.ts](packages/cli/src/commands/setup-env.ts)
- [packages/cli/src/commands/setup-github.test.ts](packages/cli/src/commands/setup-github.test.ts)
- [packages/cli/src/commands/setup-github.ts](packages/cli/src/commands/setup-github.ts)
- [packages/cli/src/commands/setup-platform-selection.ts](packages/cli/src/commands/setup-platform-selection.ts)
- [packages/cli/src/commands/setup-platforms.ts](packages/cli/src/commands/setup-platforms.ts)
- [packages/cli/src/commands/setup-shared.ts](packages/cli/src/commands/setup-shared.ts)
- [packages/core/src/credentials/delivery.test.ts](packages/core/src/credentials/delivery.test.ts)
- [packages/core/src/credentials/delivery.ts](packages/core/src/credentials/delivery.ts)
- [packages/core/src/credentials/oauth-bridge.test.ts](packages/core/src/credentials/oauth-bridge.test.ts)
- [packages/core/src/credentials/oauth-bridge.ts](packages/core/src/credentials/oauth-bridge.ts)
- [packages/core/src/credentials/openai-oauth.test.ts](packages/core/src/credentials/openai-oauth.test.ts)
- [packages/core/src/db/subscription-oauth-store.test.ts](packages/core/src/db/subscription-oauth-store.test.ts)
- [packages/core/src/db/user-provider-key-store.postgres.integration.test.ts](packages/core/src/db/user-provider-key-store.postgres.integration.test.ts)
- [packages/core/src/db/user-provider-key-store.sqlite.integration.test.ts](packages/core/src/db/user-provider-key-store.sqlite.integration.test.ts)
- [packages/core/src/db/user-provider-key-store.test.ts](packages/core/src/db/user-provider-key-store.test.ts)
- [packages/core/src/db/user-provider-key-store.ts](packages/core/src/db/user-provider-key-store.ts)
- [packages/core/src/github-auth/credential-helper-install.test.ts](packages/core/src/github-auth/credential-helper-install.test.ts)
- [packages/core/src/github-auth/credential-helper-install.ts](packages/core/src/github-auth/credential-helper-install.ts)
- [packages/core/src/github-auth/git-credential-archon.sh](packages/core/src/github-auth/git-credential-archon.sh)
- [packages/core/src/handlers/forge-auth.ts](packages/core/src/handlers/forge-auth.ts)
- [packages/docs-web/src/content/docs/adapters/github-app-setup.md](packages/docs-web/src/content/docs/adapters/github-app-setup.md)
- [packages/docs-web/src/content/docs/deployment/cloud.md](packages/docs-web/src/content/docs/deployment/cloud.md)
- [packages/docs-web/src/content/docs/deployment/local.md](packages/docs-web/src/content/docs/deployment/local.md)
- [packages/docs-web/src/content/docs/deployment/reverse-proxy.md](packages/docs-web/src/content/docs/deployment/reverse-proxy.md)
- [packages/isolation/src/container/overlay-scripts.test.ts](packages/isolation/src/container/overlay-scripts.test.ts)
- [packages/isolation/src/container/overlay.ts](packages/isolation/src/container/overlay.ts)
- [packages/providers/src/community/pi/request-auth.test.ts](packages/providers/src/community/pi/request-auth.test.ts)
- [packages/providers/src/community/pi/request-auth.ts](packages/providers/src/community/pi/request-auth.ts)
- [packages/server/src/routes/webhooks.test.ts](packages/server/src/routes/webhooks.test.ts)
- [packages/server/src/routes/webhooks.ts](packages/server/src/routes/webhooks.ts)

</details>



This page documents Archon's security architecture, covering the credential vault and per-user provider keys, the OAuth bridge and OpenAI OAuth workflows, GitHub App versus PAT authentication models and git-credential integration, environment-leak gating, per-node tool restrictions, webhook signature verification and size limits, and path validation mechanisms.

---

## 1. Credential Vault and User Provider Keys

Archon supports multi-tenant and multi-user installations where individual users can register their own AI provider credentials (such as bearer API keys or OAuth tokens) rather than relying exclusively on global environment variables `[packages/core/src/db/user-provider-key-store.ts:1-16]()`.

### AES-256-GCM Encryption at Rest
All stored credentials are encrypted using AES-256-GCM via helper utilities defined in `packages/core/src/utils/token-crypto.ts`. The encryption key is derived from the `TOKEN_ENCRYPTION_KEY` environment variable `[packages/core/src/db/user-provider-key-store.test.ts:5-11]()`. Secrets are never logged or stored in plaintext `[packages/core/src/db/user-provider-key-store.ts:79-84]()`.

The storage model divides credentials into two primary categories (`kind: 'api_key'` and `kind: 'oauth'`) inside the `remote_agent_user_provider_keys` database table `[packages/core/src/db/user-provider-key-store.ts:40-49]()`.

```mermaid
graph TD
    UserRequest["User Request"] --> SaveFunc["saveUserProviderKey()"]
    SaveFunc --> EncryptUtil["encryptToken()"]
    EncryptUtil --> UserProviderKeysDB["remote_agent_user_provider_keys"]
    UserProviderKeysDB --> RetrieveFunc["getUserProviderKeyRecord()"]
    RetrieveFunc --> DecryptUtil["decryptToken()"]
    DecryptUtil --> ResolveFunc["getDecryptedProviderCredential()"]

    subgraph "Code Entity Space"
        SaveFunc["saveUserProviderKey"]
        EncryptUtil["encryptToken"]
        UserProviderKeysDB["remote_agent_user_provider_keys"]
        RetrieveFunc["getUserProviderKeyRecord"]
        DecryptUtil["decryptToken"]
        ResolveFunc["getDecryptedProviderCredential"]
    end
```
**Credential Vault and User Provider Keys Data Flow**
Sources: `[packages/core/src/db/user-provider-key-store.ts:40-167]()`, `[packages/core/src/db/user-provider-key-store.test.ts:104-146]()`

*   `saveUserProviderKey`: Validates input parameters against the credential kind, encrypts secrets, and upserts rows into the database `[packages/core/src/db/user-provider-key-store.ts:55-84]()`.
*   `listUserProviderKeys`: Returns metadata-only views (`provider`, `kind`, `label`), stripping out encrypted ciphertexts `[packages/core/src/db/user-provider-key-store.ts:99-117]()`.
*   `getDecryptedProviderCredential`: Fetches, decrypts, and automatically refreshes OAuth blobs if necessary before supplying them to provider invocation runtimes `[packages/core/src/db/user-provider-key-store.ts:135-167]()`.

Sources: `[packages/core/src/db/user-provider-key-store.ts:1-167]()`, `[packages/core/src/db/user-provider-key-store.test.ts:1-183]()`

---

## 2. OAuth Bridge and OpenAI OAuth

Subscription-based AI providers (such as Anthropic Claude via Pi, GitHub Copilot, and OpenAI Codex) require interactive or token-refreshed authentication flows. Archon implements a non-blocking OAuth bridge over Pi's `provider.login(callbacks)` and Archon-owned PKCE flows `[packages/core/src/credentials/oauth-bridge.ts:1-13]()`.

### Flow Architecture and Cancel Semantics
Because SDK login flows block on interactive callbacks (such as manual verification code entry or device code polling), the bridge maintains short-TTL server-side sessions bound to a `userId` `[packages/core/src/credentials/oauth-bridge.ts:19-39]()`.

```mermaid
sequenceDiagram
    participant WebClient as "Web Client / CLI"
    participant BridgeModule as "startOAuth() / pollOAuth()"
    participant ProviderSDK as "Pi SDK / OAuth Provider"

    WebClient->>BridgeModule: "startOAuth(userId, provider)"
    BridgeModule->>ProviderSDK: "login(callbacks)"
    ProviderSDK-->>BridgeModule: "onAuth(url) / onDeviceCode()"
    BridgeModule-->>WebClient: "Session pending (returns URL / code)"
    WebClient->>BridgeModule: "pollOAuth(sessionId, code?)"
    BridgeModule->>ProviderSDK: "Unblock codeDeferred / callback server"
    ProviderSDK-->>BridgeModule: "OAuthCredential blob"
    BridgeModule->>BridgeModule: "persistProviderOAuth()"
    BridgeModule-->>WebClient: "Connected successfully"
```
**OAuth Bridge Flow**
Sources: `[packages/core/src/credentials/oauth-bridge.ts:1-164]()`, `[packages/core/src/credentials/oauth-bridge.test.ts:80-145]()`

*   **Manual-Code vs Device-Code**: Anthropic and OpenAI Codex flows surface authorization URLs requiring user code submission via `poll(code)` `[packages/core/src/credentials/oauth-bridge.ts:9-13]()`. GitHub Copilot uses a built-in device-code polling mechanism `[packages/core/src/credentials/oauth-bridge.ts:14-18]()`.
*   **Port-Busy Protection**: Certain SDK login flows bind fixed localhost callback ports. If a previous login leaks its server, new attempts throw port busy errors, which HTTP routes map to retryable HTTP status codes `[packages/core/src/credentials/oauth-bridge.ts:74-97]()`.
*   **Abort Semantics**: `abortSession()` forcefully cleans up lingering connections by rejecting internal code deferreds, unblocking waiting loops, and executing cleanup routines `[packages/core/src/credentials/oauth-bridge.ts:160-163]()`.

Sources: `[packages/core/src/credentials/oauth-bridge.ts:1-379]`, `[packages/core/src/credentials/oauth-bridge.test.ts:1-559]()`

---

## 3. GitHub App vs. PAT and Git-Credential Integration

Archon supports two primary authentication modes for GitHub integration: Personal Access Tokens (PAT) and GitHub Apps `[packages/docs-web/src/content/docs/adapters/github-app-setup.md:12-19]()`.

### GitHub App Mode
Recommended for multi-user installations. It assigns bot actions to an official app identity (`<slug>[bot]`), enforces short-lived (~1h) rotating installation access tokens, and centralizes webhook management `[packages/docs-web/src/content/docs/adapters/github-app-setup.md:12-18]()`.
*   **Configuration**: Requires `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY_PATH` (or inline `GITHUB_APP_PRIVATE_KEY`), and `WEBHOOK_SECRET` `[packages/docs-web/src/content/docs/adapters/github-app-setup.md:92-104]()`.
*   **Mutually Exclusive**: Archon refuses to start if both `GITHUB_TOKEN` (PAT) and `GITHUB_APP_ID` are simultaneously defined `[packages/core/src/utils/github-auth-mode.ts:27-36]()`.

### Forge Auth and Git Credentials
When cloning or interacting with codebases, the system resolves forge-specific credentials dynamically. In GitHub App mode, Archon installs a managed git credential helper (`git-credential-archon`) into cloned worktrees to allow long-running workflows to refresh installation tokens without embedding secrets in remote URLs `[packages/core/src/github-auth/credential-helper-install.ts:1-17]()`.
*   `installCredentialHelper` registers `credential.https://github.com.helper` and strips any static credentials from repository remote URLs `[packages/core/src/github-auth/credential-helper-install.ts:75-104]()`.

Sources: `[packages/docs-web/src/content/docs/adapters/github-app-setup.md:1-113]()`, `[packages/core/src/github-auth/credential-helper-install.ts:1-179]()`, `[packages/core/src/utils/github-auth-mode.ts:1-40]()`

---

## 4. Env-Leak Gating and Sanitization

To protect host environments, Archon implements strict environment-leak gating. Because runtime environments automatically load `.env` files from working directories into `process.env`, AI agent subprocesses risk inheriting sensitive developer secrets.

### Boot-Time Sanitization (`stripCwdEnv`)
The application executes environment neutralization as its first side-effect during server and CLI boot `[packages/paths/src/archon-paths.ts:1-34]()`.
*   **Stripped Variables**: Automatically removes auto-loaded `.env` keys, nested session markers (`CLAUDE_CODE_*`), and debugger attachment configurations (`NODE_OPTIONS`, `VSCODE_INSPECTOR_OPTIONS`).
*   **Trusted Loading**: Explicitly reloads approved application scopes from `~/.archon/.env` and project-local `.archon/.env` files after the initial strip `[packages/paths/src/archon-paths.ts:34]()`.
*   **Protected-Env Contract**: Custom providers substitute protected `${VAR}` references with structurally valid but unresolvable placeholders (`${__ARCHON_BLOCKED_${VAR}__}`) to guarantee host-environment independence `[packages/providers/src/community/pi/request-auth.ts:15-36]()`.

Sources: `[packages/paths/src/archon-paths.ts:1-34]()`, `[packages/providers/src/community/pi/request-auth.ts:1-51]()`

---

## 5. Per-Node Tool Restrictions and AI Permission Model

Archon executes AI coding assistants with `bypassPermissions: true` to support asynchronous, unattended workflow runs. To mitigate security risks associated with unrestricted tool access:
*   **Worktree Isolation**: Every workflow run is executed in an isolated git worktree or container environment, preventing unintended modifications to the main branch.
*   **Tool Whitelisting / Blacklisting**: Workflow nodes support `allowed_tools` and `denied_tools` specifications, ensuring fine-grained boundary enforcement per execution step.

Sources: `[docker-entrypoint.sh:1-127]()`, `[Dockerfile:1-192]()`

---

## 6. Webhook Signature Verification and Size Limits

Forge webhooks (such as GitHub, GitLab, and Gitea event notifications) bypass general API authentication middleware but undergo rigorous cryptographic verification against the raw request payload `[packages/server/src/routes/webhooks.ts:1-7]()`.

```mermaid
sequenceDiagram
    participant GitHubWebhook as "GitHub Webhook"
    participant HonoRoute as "registerGithubWebhookRoute()"
    participant GitHubAdapterObj as "GitHubAdapter.receiveWebhook()"

    GitHubWebhook->>HonoRoute: "POST /webhooks/github (X-Hub-Signature-256)"
    HonoRoute->>HonoRoute: "Read bounded & signed body via readSignedBody()"
    HonoRoute->>GitHubAdapterObj: "receiveWebhook(payload, signature, deliveryId, eventType)"
    GitHubAdapterObj->>GitHubAdapterObj: "Compute HMAC-SHA256 with WEBHOOK_SECRET"
    GitHubAdapterObj->>GitHubAdapterObj: "timingSafeEqual(computed, signature)"
    alt Valid Signature
        GitHubAdapterObj-->>HonoRoute: "Process event / 200 OK"
    else Invalid Signature
        GitHubAdapterObj-->>HonoRoute: "Reject / 401 Unauthorized"
    end
```
**GitHub Webhook Signature Verification Flow**
Sources: `[packages/server/src/routes/webhooks.ts:105-133]()`, `[packages/server/src/routes/webhooks.test.ts:72-138]()`

*   **Raw Payload Preservation**: The Hono route accesses the unparsed request body using bounded stream readers to prevent JSON serialization discrepancies from invalidating cryptographic signatures `[packages/server/src/routes/webhooks.ts:51-100]()`. Payload sizes are capped at `MAX_WEBHOOK_BODY_BYTES` (32 MiB); larger bodies receive HTTP `413` responses immediately without processing `[packages/server/src/routes/webhooks.ts:27-29]()`, `[packages/docs-web/src/content/docs/adapters/github-app-setup.md:40-43]()`.
*   **Constant-Time Comparison**: Signatures passed via webhook headers are verified using constant-time string comparisons to prevent timing attacks.

Sources: `[packages/server/src/routes/webhooks.ts:1-239]()`, `[packages/server/src/routes/webhooks.test.ts:1-209]()`, `[packages/docs-web/src/content/docs/adapters/github-app-setup.md:40-43]()`

---

## 7. Path Validation and Telemetry Security

Path traversal and security boundaries are enforced across file-system operations using canonicalization utilities:
*   `canonicalizeProjectPath`: Resolves symbolic links and validates project roots against allowed directories via `fsPromises.realpath` `[packages/paths/src/archon-paths.ts:34]()`. This function ensures that all references to a project's working directory are consistent and secure, preventing silent failures in path lookups `[packages/paths/src/archon-paths.ts:34]()`.
*   **Telemetry Redaction**: Anonymous telemetry is keyed solely by an anonymous installation UUID. Code contents, prompts, user identities, and secrets are strictly excluded and scrubbed prior to dispatch `[packages/paths/src/telemetry.ts:1-136]()`. The `TELEMETRY_SCHEMA_VERSION` is incremented when the captured property set changes `[packages/paths/src/telemetry.ts:81-87]()`.

Sources: `[packages/paths/src/archon-paths.ts:34]()`, `[packages/paths/src/archon-paths.test.ts:116-139]()`, `[packages/paths/src/telemetry.ts:1-136]()`

---

# Page: Isolation System

# Isolation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/isolation.test.ts](packages/cli/src/commands/isolation.test.ts)
- [packages/cli/src/commands/isolation.ts](packages/cli/src/commands/isolation.ts)
- [packages/core/src/db/isolation-environments.live-run.integration.test.ts](packages/core/src/db/isolation-environments.live-run.integration.test.ts)
- [packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts](packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts)
- [packages/core/src/db/isolation-environments.test.ts](packages/core/src/db/isolation-environments.test.ts)
- [packages/core/src/db/isolation-environments.ts](packages/core/src/db/isolation-environments.ts)
- [packages/core/src/operations/isolation-operations.test.ts](packages/core/src/operations/isolation-operations.test.ts)
- [packages/core/src/operations/isolation-operations.ts](packages/core/src/operations/isolation-operations.ts)
- [packages/core/src/services/cleanup-service.test.ts](packages/core/src/services/cleanup-service.test.ts)
- [packages/core/src/services/cleanup-service.ts](packages/core/src/services/cleanup-service.ts)
- [packages/docs-web/src/content/docs/contributing/cli-internals.md](packages/docs-web/src/content/docs/contributing/cli-internals.md)
- [packages/isolation/src/index.ts](packages/isolation/src/index.ts)
- [packages/isolation/src/providers/worktree.ts](packages/isolation/src/providers/worktree.ts)
- [packages/isolation/src/resolver.test.ts](packages/isolation/src/resolver.test.ts)
- [packages/isolation/src/resolver.ts](packages/isolation/src/resolver.ts)
- [packages/isolation/src/types.ts](packages/isolation/src/types.ts)

</details>



The **Isolation System** is a core architectural component of Archon that ensures every workflow run operates in a clean, dedicated, and safe environment. By supporting multiple backends—including Git worktree copies, in-place folders, and containerized environments—Archon provides safe filesystem and runtime isolation that allows multiple agents or workflows to run concurrently on the same codebase without interfering with each other's files, build artifacts, or git state [packages/isolation/src/types.ts:1-7]().

For details on specific subsystems, see the child pages:
- [IsolationResolver and WorktreeProvider](#5.1) — Document the resolution cascade (existing env, folder short-circuit, workflow reuse, issue/PR adoption, new creation), WorktreeProvider.create pipeline, ownership guards, destroy and healthCheck.
- [Git Utilities (@archon/git)](#5.2) — Document syncWorkspace, getCanonicalRepoPath, worktree base layouts, findWorktreeByBranch, clone/sync with credential helpers, ref-lock retries, checkout observation, and branded types.
- [Worktree Lifecycle and Cleanup](#5.3) — Full lifecycle: creation, worktree-setup hooks, adoption, stale/orphan detection, CleanupService, isolation-operations, and the `archon isolation` CLI commands.
- [Container Isolation Backend](#5.4) — Document the container backend: backend routing for folder/repo projects, overlay scripts, runner.Dockerfile, docker-exec, and exec context plumbing into provider turns.

Sources: [packages/isolation/src/types.ts:1-7]()

---

## High-Level Overview

Archon treats isolation as a prerequisite for execution. When a workflow is triggered, the system resolves an environment before any code is executed. This process involves identifying the target codebase, determining if an existing environment can be reused, selecting the appropriate backend (e.g., worktree vs. folder vs. container), or creating a new isolated instance via `WorktreeProvider` or container runtimes [packages/isolation/src/resolver.ts:193-204](), [packages/isolation/src/types.ts:24-28]().

### System Architecture

The following diagram illustrates how the Isolation System bridges the gap between high-level workflow requests and low-level code entities.

**Diagram: "Isolation System Entity Mapping"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WorkflowRun["WorkflowRun"] --> IsolationRequest["IsolationRequest"]
        IssuePrTask["Issue_PR_Task"] --> IsolationRequest["IsolationRequest"]
    end

    subgraph "CodeEntitySpace"
        IsolationResolver["IsolationResolver"]
        WorktreeProvider["WorktreeProvider"]
        IIsolationStore["IIsolationStore"]
        classifyIsolationError["classifyIsolationError"]
    end

    subgraph "GitUtilitySpace"
        syncWorkspace["syncWorkspace"]
        listWorktrees["listWorktrees"]
        getCanonicalRepoPath["getCanonicalRepoPath"]
        execFileAsync["execFileAsync"]
        toRepoPath["toRepoPath"]
        toBranchName["toBranchName"]
        toWorktreePath["toWorktreePath"]
    end

    IsolationRequest --> IsolationResolver
    IsolationResolver -->|Consults| IIsolationStore
    IsolationResolver -->|DelegatesCreation| WorktreeProvider
    WorktreeProvider -->|PreparesSource| syncWorkspace
    WorktreeProvider -->|ExecutesGitAdd| execFileAsync
    IsolationResolver -->|HandlesGitFailures| classifyIsolationError
    listWorktrees -.->|Discovers| WorktreeProvider
    getCanonicalRepoPath -.->|Verifies| IsolationResolver
    toRepoPath -.->|Branded Type| IsolationResolver
    toBranchName -.->|Branded Type| IsolationResolver
    toWorktreePath -.->|Branded Type| IsolationResolver
```
Sources: [packages/isolation/src/types.ts:33-130](), [packages/isolation/src/resolver.ts:73-111](), [packages/git/src/types.ts:1-20](), [packages/git/src/index.ts:1-50]()

---

## Key Components

### IsolationResolver
The `IsolationResolver` determines which isolation environment to use via a structured resolution cascade (existing environment, folder short-circuit, workflow reuse, issue/PR adoption, or new creation) [packages/isolation/src/resolver.ts:193-204](). It returns rich discriminated union results that guide subsequent execution [packages/isolation/src/types.ts:124-130]().
For details, see [IsolationResolver and WorktreeProvider](#5.1).

### WorktreeProvider
The `WorktreeProvider` implements the `IIsolationProvider` interface using Git worktrees [packages/isolation/src/providers/worktree.ts:38-44](). It manages worktree creation pipelines, branch naming strategies, ownership guards, health checks, and destruction.
For details, see [IsolationResolver and WorktreeProvider](#5.1).

### Git Utilities (`@archon/git`)
The `@archon/git` package provides repository synchronization, canonical path resolution, worktree base layouts, credential helpers, and ref-lock retry mechanisms [packages/git/src/index.ts:1-50](). It also defines branded types like `RepoPath`, `BranchName`, and `WorktreePath` for type-level safety [packages/git/src/types.ts:1-20]().
For details, see [Git Utilities (@archon/git)](#5.2).

### Worktree Lifecycle and Cleanup
Manages full environment lifecycles, creation worktree-setup hooks, adoption, stale/orphan detection, CleanupService sweeps, and management via the `archon isolation` CLI commands [packages/cli/src/commands/isolation.ts:48-81](), [packages/core/src/services/cleanup-service.ts:166-179]().
For details, see [Worktree Lifecycle and Cleanup](#5.3).

### Container Isolation Backend
Routes projects between folder and container backends, manages overlay scripts and runner definitions (`runner.Dockerfile`), executes docker commands via `dockerCli`, and plumbs execution contexts into provider turns [packages/isolation/src/index.ts:59-68]().
For details, see [Container Isolation Backend](#5.4).

Sources: [packages/isolation/src/resolver.ts:193-204](), [packages/isolation/src/providers/worktree.ts:38-44](), [packages/git/src/index.ts:1-50](), [packages/git/src/types.ts:1-20](), [packages/cli/src/commands/isolation.ts:48-81](), [packages/core/src/services/cleanup-service.ts:166-179](), [packages/isolation/src/index.ts:59-68]()

---

## Workflow-to-Code Mapping

The following table describes how different workflow types map to specific isolation behaviors and code entities.

| Workflow Type | Branch Naming Convention | Adoption Logic | Code Reference |
| :--- | :--- | :--- | :--- |
| **Issue** | `archon/issue-{identifier}` | Reuses active worktree for same issue ID | [packages/isolation/src/types.ts:85-88]() |
| **PR** | `{prBranch}` or `pr-{identifier}-review` | Adopts same-repo PR branches or creates review branch | [packages/isolation/src/types.ts:90-99](), [packages/isolation/src/providers/worktree.ts:187-190]() |
| **Review** | `archon/review-{identifier}` | Specifically for review workflows | [packages/isolation/src/types.ts:101-104]() |
| **Thread** | `archon/thread-{identifier}` | Unique per conversation thread identifier | [packages/isolation/src/types.ts:106-110]() |
| **Task** | slugified task or existing branch | Creates new branch or uses existing one based on `TaskBranchSelection` | [packages/isolation/src/types.ts:112-122]() |

Sources: [packages/isolation/src/types.ts:85-122](), [packages/isolation/src/providers/worktree.ts:187-190]()

---

## Error Handling and Safety

Archon implements several safety checks to prevent data loss and infrastructure failure:
*   **Uncommitted Changes:** The system refuses to destroy or overwrite a worktree if it detects uncommitted changes [packages/git/src/branch.ts:180-195]().
*   **Base Branch Validation:** When reusing an environment, verification ensures the worktree's branch remains valid relative to target base branches [packages/isolation/src/resolver.ts:193-204]().
*   **Fail-Fast Config:** Malformed settings throw immediately during environment creation, such as strict path validations [packages/isolation/src/providers/worktree.ts:51-56]().
*   **Ownership Verification:** Worktrees are verified against expected repository roots to prevent cross-clone contamination [packages/isolation/src/resolver.ts:19-22]().
*   **Classified Errors:** Known isolation errors are classified and presented to the user with actionable messages, preventing crashes for common infrastructure issues [packages/isolation/src/errors.ts:75-83]().

**Diagram: "Creation Pipeline"**
```mermaid
sequenceDiagram
    participant R as "IsolationResolver"
    participant P as "WorktreeProvider"
    participant G as "@archon/git"
    participant FS as "Filesystem"

    R->>P: "create(request)"
    P->>G: "syncWorkspace(canonicalPath)"
    G-->>P: "Synced"
    P->>G: "exec(git worktree add)"
    G->>FS: "CreateDirectoryAndGitFile"
    P->>FS: "copyWorktreeFiles"
    P-->>R: "WorktreeEnvironment"
```
Sources: [packages/isolation/src/resolver.ts:193-204](), [packages/git/src/branch.ts:180-195](), [packages/isolation/src/providers/worktree.ts:51-56](), [packages/isolation/src/errors.ts:75-83]()

---

## Child Pages

- [IsolationResolver and WorktreeProvider](#5.1) — Document the resolution cascade (existing env, folder short-circuit, workflow reuse, issue/PR adoption, new creation), WorktreeProvider.create pipeline, ownership guards, destroy and healthCheck.
- [Git Utilities (@archon/git)](#5.2) — Document syncWorkspace, getCanonicalRepoPath, worktree base layouts, findWorktreeByBranch, clone/sync with credential helpers, ref-lock retries, checkout observation, and branded types.
- [Worktree Lifecycle and Cleanup](#5.3) — Full lifecycle: creation, worktree-setup hooks, adoption, stale/orphan detection, CleanupService, isolation-operations, and the `archon isolation` CLI commands.
- [Container Isolation Backend](#5.4) — Document the container backend: backend routing for folder/repo projects, overlay scripts, runner.Dockerfile, docker-exec, and exec context plumbing into provider turns.

---

# Page: IsolationResolver and WorktreeProvider

# IsolationResolver and WorktreeProvider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/isolation.test.ts](packages/cli/src/commands/isolation.test.ts)
- [packages/cli/src/commands/isolation.ts](packages/cli/src/commands/isolation.ts)
- [packages/cli/src/commands/workflow-isolation.test.ts](packages/cli/src/commands/workflow-isolation.test.ts)
- [packages/cli/src/commands/workflow-launch-config.integration.spec.ts](packages/cli/src/commands/workflow-launch-config.integration.spec.ts)
- [packages/cli/src/commands/workflow-run-launch.ts](packages/cli/src/commands/workflow-run-launch.ts)
- [packages/core/src/db/isolation-environments.live-run.integration.test.ts](packages/core/src/db/isolation-environments.live-run.integration.test.ts)
- [packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts](packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts)
- [packages/core/src/db/isolation-environments.test.ts](packages/core/src/db/isolation-environments.test.ts)
- [packages/core/src/db/isolation-environments.ts](packages/core/src/db/isolation-environments.ts)
- [packages/core/src/handlers/commands/worktree.test.ts](packages/core/src/handlers/commands/worktree.test.ts)
- [packages/core/src/handlers/commands/worktree.ts](packages/core/src/handlers/commands/worktree.ts)
- [packages/core/src/operations/isolation-operations.test.ts](packages/core/src/operations/isolation-operations.test.ts)
- [packages/core/src/operations/isolation-operations.ts](packages/core/src/operations/isolation-operations.ts)
- [packages/core/src/services/cleanup-service.test.ts](packages/core/src/services/cleanup-service.test.ts)
- [packages/core/src/services/cleanup-service.ts](packages/core/src/services/cleanup-service.ts)
- [packages/docs-web/src/content/docs/contributing/cli-internals.md](packages/docs-web/src/content/docs/contributing/cli-internals.md)
- [packages/docs-web/src/content/docs/guides/worktrees.md](packages/docs-web/src/content/docs/guides/worktrees.md)
- [packages/docs-web/src/content/docs/reference/architecture.md](packages/docs-web/src/content/docs/reference/architecture.md)
- [packages/git/src/branch.test.ts](packages/git/src/branch.test.ts)
- [packages/git/src/branch.ts](packages/git/src/branch.ts)
- [packages/git/src/index.ts](packages/git/src/index.ts)
- [packages/git/src/worktree-operations.test.ts](packages/git/src/worktree-operations.test.ts)
- [packages/git/src/worktree.ts](packages/git/src/worktree.ts)
- [packages/isolation/src/errors.test.ts](packages/isolation/src/errors.test.ts)
- [packages/isolation/src/errors.ts](packages/isolation/src/errors.ts)
- [packages/isolation/src/index.ts](packages/isolation/src/index.ts)
- [packages/isolation/src/providers/worktree-real-git.test.ts](packages/isolation/src/providers/worktree-real-git.test.ts)
- [packages/isolation/src/providers/worktree.ts](packages/isolation/src/providers/worktree.ts)
- [packages/isolation/src/providers/worktree/branches.ts](packages/isolation/src/providers/worktree/branches.ts)
- [packages/isolation/src/resolver.test.ts](packages/isolation/src/resolver.test.ts)
- [packages/isolation/src/resolver.ts](packages/isolation/src/resolver.ts)
- [packages/isolation/src/types.ts](packages/isolation/src/types.ts)

</details>



The isolation system ensures that every AI workflow run executes in a deterministic, repeatable, and isolated environment. This is primarily achieved through the use of **Git Worktrees**, which allow multiple branches of a single repository to be checked out simultaneously in separate directories. The `IsolationResolver` [packages/isolation/src/resolver.ts:204-209]() manages the logic of finding or creating these environments, while the `WorktreeProvider` [packages/isolation/src/providers/worktree.ts:38-44]() handles the low-level filesystem and Git operations required to maintain them.

## IsolationResolver Priority Chain

The `IsolationResolver` [packages/isolation/src/resolver.ts:204-209]() determines which isolation environment to use without platform-specific messaging. It returns rich discriminated union results (`IsolationResolution`), and callers handle downstream database persistence and user notifications.

### Resolution Cascade

When `IsolationResolver.resolve()` [packages/isolation/src/resolver.ts:204-209]() is invoked with a `ResolveRequest` [packages/isolation/src/types.ts:124-130](), it evaluates the following sequence:

1.  **Existing Environment Reference**: If `request.existingEnvId` is provided, the resolver checks whether the worktree remains functional on disk [packages/isolation/src/resolver.ts:1-1](). If missing, it returns `{ status: 'stale_cleaned', previousEnvId: request.existingEnvId }`.
2.  **No Codebase / Folder Short-Circuit**: If no codebase is present, isolation is skipped [packages/isolation/src/resolver.ts:1-1](). If the codebase has `kind === 'folder'`, it routes through the folder backend via `resolveFolderBackend()` [packages/isolation/src/resolver.ts:48-48]() to run in-place without a worktree.
3.  **Workflow Reuse**: Searches the database for an active environment matching `codebase_id`, `workflow_type`, and `workflow_id` [packages/isolation/src/resolver.ts:1-1]().
4.  **Linked Issue / Workflow Adoption**: Checks for active environments linked across conversations or via issue identifiers.
5.  **PR Branch Adoption**: Attempts to adopt existing Git worktrees or branches (e.g., external PR branches) via branch matching.
6.  **New Creation**: Invokes the underlying provider (`WorktreeProvider.create()`) [packages/isolation/src/providers/worktree.ts:51-56]() when no reusable or adopted environment matches.

### Isolation Resolution Flow

Title: "IsolationResolutionCascade"
```mermaid
graph TD
    Request["ResolveRequest"] --> Resolver["IsolationResolver.resolve()"]
    Resolver --> CheckExisting["checkExisting()"]
    CheckExisting -- "Valid" --> Success["status: 'resolved'"]
    CheckExisting -- "Missing" --> Stale["status: 'stale_cleaned'"]
    Resolver --> CheckFolder["codebase.kind === 'folder'"]
    CheckFolder -- "True" --> FolderBackend["resolveFolderBackend()"]
    FolderBackend --> NoneStatus["status: 'none' (in-place)"]
    Resolver --> FindReusable["findActiveByWorkflow()"]
    FindReusable -- "Match" --> Success
    Resolver --> Adoption["tryBranchAdoption()"]
    Adoption -- "Found" --> Success
    Resolver --> CreateNew["createNewEnvironment()"]
    CreateNew --> Provider["WorktreeProvider.create()"]
```
Sources: [packages/isolation/src/resolver.ts:204-209](), [packages/isolation/src/types.ts:124-130](), [packages/isolation/src/providers/worktree.ts:51-56]()

## WorktreeProvider Pipeline

The `WorktreeProvider` [packages/isolation/src/providers/worktree.ts:38-44]() implements the `IIsolationProvider` interface, orchestrating physical directory layout and git actions.

### The `create` Pipeline

When `WorktreeProvider.create()` executes, it follows these operational stages:

1.  **Config Loading**: Loads repository-specific configuration via the injected `RepoConfigLoader` [packages/isolation/src/providers/worktree.ts:42-42](). Fails fast if configuration is malformed.
2.  **Branch & Path Resolution**: Generates a standardized branch name and resolves the worktree filesystem path using `getWorktreeBase()` [packages/git/src/worktree.ts:111-124](). Archon supports two primary layouts: `repo-local` (opt-in override inside the repo root) and `workspace-scoped` (`~/.archon/workspaces/<owner>/<repo>/worktrees/`) [packages/git/src/worktree.ts:24-37]().
3.  **Workspace Sync**: Updates the canonical repository using `syncWorkspace()` [packages/git/src/index.ts:78-80]() and bounded retry logic via `fetchWithRetry()` [packages/git/src/index.ts:81-81]() to handle concurrent ref-lock collisions.
4.  **Git Worktree Add**: Executes `git worktree add` and handles submodule initialization with timeout bounds.
5.  **File Copying**: Copies authorized `.archon/config.yaml` and environment files (`.env`) into the new isolation workspace.
6.  **Database Record**: Creates a new `IsolationEnvironmentRow` in the database to track the created environment [packages/core/src/db/isolation-environments.ts:171-171]().

### Worktree Creation Pipeline

Title: "WorktreeCreationPipeline"
```mermaid
sequenceDiagram
    participant WTP as "WorktreeProvider"
    participant GIT as "@archon/git"
    participant DB as "IIsolationStore"
    participant FS as "Filesystem"

    WTP->>GIT: "syncWorkspace(canonicalPath, baseBranch)"
    GIT->>GIT: "fetchWithRetry()"
    GIT->>GIT: "execFileAsync('git', ['worktree', 'add', ...])"
    GIT->>FS: "create directory and .git pointer"
    WTP->>FS: "copyWorktreeFiles()"
    WTP->>DB: "create(envParams)"
```
Sources: [packages/isolation/src/providers/worktree.ts:38-56](), [packages/git/src/worktree.ts:111-124](), [packages/git/src/index.ts:78-86](), [packages/core/src/db/isolation-environments.ts:171-171]()

## Ownership Guards and Database Normalization

Archon maintains strict boundaries around isolation environments to prevent cross-project pollution or state desynchronization.

### Error Classification and Known Failures
Isolation failures are filtered through `classifyIsolationError()` [packages/isolation/src/errors.ts:1-1](). Recognized infrastructure failures (such as permission denied, missing Docker daemons, or mismatched clones) trigger an isolation error with actionable user guidance rather than unexpected crashes.

### Ownership Verification
Before adopting an existing worktree or branch, the resolver executes `verifyWorktreeOwnership()` [packages/git/src/index.ts:35-35]() to guarantee that the target checkout belongs to the correct repository root and has not been repurposed by an external process or different local clone.

Sources: [packages/isolation/src/errors.ts:1-1](), [packages/git/src/index.ts:35-35]()

## Destroy and Health Check Operations

### Destroy Operation
The `destroy()` function performs cleanup across multiple phases:
1.  **Existence Check**: Uses `access()` to check if the worktree path exists on disk [packages/git/src/worktree.ts:151-162]().
2.  **Worktree Removal**: Invokes `removeWorktree()` [packages/git/src/index.ts:28-28](), respecting uncommitted change guards via `hasUncommittedChangesStrict()` [packages/git/src/index.ts:59-59]() unless `force` is specified.
3.  **Directory Purge**: Runs recursive filesystem removal to clean up untracked artifacts.
4.  **Branch Deletion**: Performs best-effort local and remote branch cleanup [packages/isolation/src/providers/worktree.ts:73-79]().

### Health Check
The `healthCheck()` method evaluates the physical existence of the worktree by delegating to `worktreeExists()` [packages/isolation/src/providers/worktree.ts:177-179](), verifying both directory presence and a valid `.git` pointer file or directory [packages/git/src/worktree.ts:151-164](). This identifies "ghost" environments whose database rows remain active after filesystem removal.

Sources: [packages/isolation/src/providers/worktree.ts:38-179](), [packages/git/src/index.ts:24-28](), [packages/git/src/worktree.ts:151-164]()

## Summary of Key Classes and Functions

| Class or Module | Symbol | Responsibility |
| :--- | :--- | :--- |
| `IsolationResolver` | `resolve` | Determines isolation strategy via priority cascade [packages/isolation/src/resolver.ts:204-209]() |
| `WorktreeProvider` | `create` | Orchestrates workspace sync, git worktree creation, and file copying [packages/isolation/src/providers/worktree.ts:38-56]() |
| `WorktreeProvider` | `destroy` | Cleans up worktrees, directories, and associated branches [packages/isolation/src/providers/worktree.ts:38-84]() |
| `@archon/git` | `getWorktreeBase` | Resolves `repo-local` or `workspace-scoped` worktree layouts [packages/git/src/worktree.ts:111-124]() |
| `@archon/git` | `fetchWithRetry` | Handles transient Git ref-lock failures during concurrent fetches [packages/git/src/index.ts:81-81]() |
| `errors` | `classifyIsolationError` | Translates infrastructure errors into user-facing block messages [packages/isolation/src/errors.ts:1-1]() |

Sources: [packages/isolation/src/resolver.ts:204-209](), [packages/isolation/src/providers/worktree.ts:38-84](), [packages/git/src/worktree.ts:111-124](), [packages/git/src/index.ts:24-86](), [packages/isolation/src/errors.ts:1-1]()

---

# Page: Git Utilities (@archon/git)

# Git Utilities (@archon/git)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/workflow-codebase-resolution.integration.spec.ts](packages/cli/src/commands/workflow-codebase-resolution.integration.spec.ts)
- [packages/cli/src/commands/workflow-isolation.test.ts](packages/cli/src/commands/workflow-isolation.test.ts)
- [packages/cli/src/commands/workflow-launch-config.integration.spec.ts](packages/cli/src/commands/workflow-launch-config.integration.spec.ts)
- [packages/cli/src/commands/workflow-run-launch.ts](packages/cli/src/commands/workflow-run-launch.ts)
- [packages/cli/src/commands/workflow-run-owned.ts](packages/cli/src/commands/workflow-run-owned.ts)
- [packages/cli/src/test-support/workflow-command-harness.ts](packages/cli/src/test-support/workflow-command-harness.ts)
- [packages/core/src/db/codebase-registration.integration.test.ts](packages/core/src/db/codebase-registration.integration.test.ts)
- [packages/core/src/db/codebases.test.ts](packages/core/src/db/codebases.test.ts)
- [packages/core/src/db/codebases.ts](packages/core/src/db/codebases.ts)
- [packages/core/src/handlers/clone-security.integration.test.ts](packages/core/src/handlers/clone-security.integration.test.ts)
- [packages/core/src/handlers/clone.test.ts](packages/core/src/handlers/clone.test.ts)
- [packages/core/src/handlers/clone.ts](packages/core/src/handlers/clone.ts)
- [packages/core/src/handlers/commands/worktree.test.ts](packages/core/src/handlers/commands/worktree.test.ts)
- [packages/core/src/handlers/commands/worktree.ts](packages/core/src/handlers/commands/worktree.ts)
- [packages/core/src/handlers/register-storage-collisions.integration.test.ts](packages/core/src/handlers/register-storage-collisions.integration.test.ts)
- [packages/core/src/services/codebase-checkout-resolver.ts](packages/core/src/services/codebase-checkout-resolver.ts)
- [packages/core/src/services/project-registration-identity.ts](packages/core/src/services/project-registration-identity.ts)
- [packages/core/src/workflows/file-host.test.ts](packages/core/src/workflows/file-host.test.ts)
- [packages/core/src/workflows/file-host.ts](packages/core/src/workflows/file-host.ts)
- [packages/core/src/workflows/host-store.ts](packages/core/src/workflows/host-store.ts)
- [packages/docs-web/src/content/docs/guides/worktrees.md](packages/docs-web/src/content/docs/guides/worktrees.md)
- [packages/docs-web/src/content/docs/reference/architecture.md](packages/docs-web/src/content/docs/reference/architecture.md)
- [packages/git/src/branch.test.ts](packages/git/src/branch.test.ts)
- [packages/git/src/branch.ts](packages/git/src/branch.ts)
- [packages/git/src/index.ts](packages/git/src/index.ts)
- [packages/git/src/repo.ts](packages/git/src/repo.ts)
- [packages/git/src/worktree-operations.test.ts](packages/git/src/worktree-operations.test.ts)
- [packages/git/src/worktree.ts](packages/git/src/worktree.ts)
- [packages/isolation/src/errors.test.ts](packages/isolation/src/errors.test.ts)
- [packages/isolation/src/errors.ts](packages/isolation/src/errors.ts)
- [packages/isolation/src/providers/worktree-real-git.test.ts](packages/isolation/src/providers/worktree-real-git.test.ts)
- [packages/isolation/src/providers/worktree/branches.ts](packages/isolation/src/providers/worktree/branches.ts)

</details>



The `@archon/git` package provides a robust, type-safe abstraction layer over the Git CLI [packages/git/src/index.ts:1-68](). It is specifically designed to support Archon's isolation system [packages/isolation/src/providers/worktree.ts:1-5](), providing utilities for worktree management, repository synchronization, branch state validation, ref-lock retries, and forge-aware credential handling [packages/git/src/repo.ts:130-178]().

Sources: [packages/git/src/index.ts:1-68](), [packages/isolation/src/providers/worktree.ts:1-5](), [packages/git/src/repo.ts:130-178]()

---

## Branded Types

To prevent common errors where different types of filesystem paths or Git identifiers are mixed up, `@archon/git` utilizes **Branded Types** [packages/git/src/types.ts:1-26](). These are compile-time markers that ensure a `RepoPath` (main repository) cannot be accidentally used where a `WorktreePath` (isolated environment) or `BranchName` is expected [packages/git/src/types.ts:1-26]().

| Type | Description | Cast Function |
| :--- | :--- | :--- |
| `RepoPath` | Absolute path to the primary `.git` repository or valid git anchor. | `toRepoPath(str)` [packages/git/src/types.ts:1-26]() |
| `BranchName` | A Git branch identifier (e.g., `main`, `archon/issue-42`). | `toBranchName(str)` [packages/git/src/types.ts:1-26]() |
| `WorktreePath` | Absolute path to a Git worktree directory. | `toWorktreePath(str)` [packages/git/src/types.ts:1-26]() |

Sources: [packages/git/src/types.ts:1-26](), [packages/git/src/index.ts:1-13]()

---

## Workspace Synchronization and Ref-Lock Retries

The `syncWorkspace` function is critical for maintaining Archon-managed clones. It ensures that the local repository is up-to-date with the remote origin before any isolation environments are branched from it [packages/git/src/repo.ts:180-230](). Concurrently, `fetchWithRetry` manages transient race conditions during concurrent updates [packages/git/src/repo.ts:43-65]().

### Ref-Lock Retries (`fetchWithRetry`)
When multiple workflows or concurrent tasks fetch updates against the same repository, they can collide on Git's shared lock files, triggering transient errors like `cannot lock ref ... unable to update local ref` [packages/git/src/repo.ts:43-65](). The `fetchWithRetry` helper in `packages/git/src/repo.ts` intercepts these specific failures, applying a bounded exponential backoff strategy (up to 3 attempts with 250ms scaling) before surfacing unrecoverable errors [packages/git/src/repo.ts:43-65]().

Sources: [packages/git/src/repo.ts:43-65]()

### Logic Flow: syncWorkspace
1. **Branch Resolution**: If no `baseBranch` is provided, it auto-detects the default branch via `getDefaultBranch` (querying `refs/remotes/<remote>/HEAD`) [packages/git/src/repo.ts:180-210](), [packages/git/src/branch.ts:15-26]().
2. **Remote Fetch**: Executes `fetchWithRetry` to safely pull the latest remote references [packages/git/src/repo.ts:43-65]().
3. **State Capture**: Records the current `HEAD` SHA [packages/git/src/repo.ts:180-230]().
4. **Sync Modes**:
   - `fast-forward` (default): Performs `git merge --ff-only origin/<branch>` if lagging [packages/git/src/repo.ts:180-250]().
   - `fetch-only`: Fetches without modifying the working tree [packages/git/src/repo.ts:180-250]().
   - `reset`: Performs `git reset --hard origin/<branch>` for Archon-managed workspaces [packages/git/src/repo.ts:180-250]().
5. **Result Reporting**: Returns a `WorkspaceSyncResult` indicating whether the `HEAD` moved (`updated` flag) [packages/git/src/repo.ts:180-250]().

Sources: [packages/git/src/repo.ts:43-250](), [packages/git/src/branch.ts:15-26]()

---

## Worktree Base Layouts and Path Resolution

Archon relies heavily on `git worktree` to isolate workflow execution [packages/git/src/worktree.ts:24-124](). The base directory where worktrees reside is determined by `getWorktreeBase()`, which supports two exclusive layouts defined by `WorktreeLayout` [packages/git/src/worktree.ts:37-124]():

- **`workspace-scoped` (Default)**: Located at `~/.archon/workspaces/<owner>/<repo>/worktrees/` [packages/git/src/worktree.ts:30-34](). Identity resolution is delegated to `resolveOwnerRepo()` which parses explicit codebase names or derives `_local/<basename>` identifiers safely via `@archon/paths` [packages/git/src/worktree.ts:68-97]().
- **`repo-local` (Opt-in)**: Located at `<repoRoot>/<override.repoLocal>/` when configured via `.archon/config.yaml` worktree overrides [packages/git/src/worktree.ts:30-49]().

Sources: [packages/git/src/worktree.ts:24-124]()

---

## Worktree Management Functions

The package exposes several core utilities to query and maintain worktree health [packages/git/src/worktree.ts:150-350]():

- **`getCanonicalRepoPath(path)`**: Resolves a given path back to its primary repository checkout [packages/git/src/index.ts:32-34](). If invoked on a worktree, it reads the `.git` file pointer to locate the main `.git` directory structure [packages/git/src/index.ts:32-34](). Throws `CanonicalRepoPathUnavailableError` if the primary checkout cannot be resolved [packages/git/src/index.ts:34]().
- **`findWorktreeByBranch(repoPath, branch)`**: Parses `git worktree list --porcelain` to locate an existing worktree associated with a specific branch name [packages/git/src/index.ts:26]().
- **`verifyWorktreeOwnership(worktreePath, repoPath)`**: Ensures a worktree at a given path actually belongs to the specified repository clone to prevent cross-clone corruption [packages/git/src/index.ts:35]().
- **`listWorktrees(repoPath)`**: Enumerates active worktrees into structured `WorktreeInfo` records [packages/git/src/index.ts:25]().

Sources: [packages/git/src/index.ts:25-46](), [packages/git/src/worktree.ts:150-350]()

---

## Clone and Forge Credential Helpers

When registering or cloning repositories, Archon integrates platform-specific authentication handlers via `resolveForgeAuth` and `cloneRepository` [packages/core/src/handlers/clone.ts:113-123](), [packages/git/src/repo.ts:82-84]().

- **`resolveForgeAuth(url)`**: Inspects repository URLs against known host patterns or self-hosted environment variables to build appropriate `CloneCredentials` (username/password pairs or OAuth2 bearer tokens) without embedding secrets directly into URLs [packages/core/src/handlers/clone.ts:113-123]().
- **`cloneRepository`**: Wraps `git clone` with robust URL validation (`validateCloneUrl`) and credential helper injection [packages/git/src/repo.ts:82-84]().

Sources: [packages/core/src/handlers/clone.ts:113-123](), [packages/git/src/repo.ts:82-84]()

---

Title: "Code-Entity to Isolation Mapping"
```mermaid
graph TD
    IR["IsolationRequest"] -->|"Identifier '42'"| BN["toBranchName()"]
    BN -->|"archon/issue-42"| WP["toWorktreePath()"]
    WP -->|"worktreeExists()"| CG["CheckDotGitFile"]
    CG -->|"getCanonicalRepoPath()"| RP["RepoPath"]
    RP -->|"syncWorkspace()"| FW["fetchWithRetry()"]
    FW -->|"git worktree add"| FS["FilesystemBaseWorkspace"]
```

Sources: [packages/git/src/worktree.ts:151-164](), [packages/git/src/repo.ts:43-65]()

---

## Safety, State Checks and Checkout Observation

Archon implements strict fail-safe logic to guard against accidental data loss and monitor checkouts [packages/git/src/branch.ts:58-60](), [packages/git/src/worktree.ts:151-164]():

- **`hasUncommittedChanges(workingPath)`**: Runs `git status --porcelain`. As a fail-safe measure, if the command fails due to an unexpected filesystem error, it conservatively assumes changes exist (`true`) to prevent destroying AI-generated artifacts [packages/git/src/branch.ts:58-60]().
- **`worktreeExists(worktreePath)`**: Performs a two-step validation checking both directory accessibility (`fs.access`) and the presence of a valid `.git` file or directory pointer [packages/git/src/worktree.ts:151-164]().
- **Checkout Observation (`ObservedWorktreeMetadata`)**: Classifies worktrees that are detected externally or adopted without full creation provenance (`provenance: 'observed'`), allowing Archon to safely track pre-existing checkouts.

Sources: [packages/git/src/branch.ts:58-60](), [packages/git/src/worktree.ts:151-164]()

---

Title: "WorktreeProvider Lifecycle Sequence"
```mermaid
sequenceDiagram
    participant P as "WorktreeProvider"
    participant G as "@archon/git"
    participant FS as "FilesystemOrGitCLI"

    Note over P,FS: "Create Phase"
    P->>G: "toBranchName()"
    P->>G: "worktreeExists()"
    G->>FS: "fs.access()"
    alt "Does Not Exist"
        P->>G: "syncWorkspace()"
        G->>G: "fetchWithRetry()"
        G->>FS: "git fetch"
        P->>FS: "git worktree add"
    else "Exists"
        P->>P: "Adopt"
    end

    Note over P,FS: "Destroy Phase"
    P->>G: "hasUncommittedChanges()"
    G->>FS: "git status"
    alt "Dirty and Force=false"
        P-->>P: "Abort"
    else "Clean or Force=true"
        P->>G: "removeWorktree()"
        G->>FS: "git worktree remove"
    end
```

Sources: [packages/git/src/branch.ts:58-60](), [packages/git/src/worktree.ts:151-164]()

---

# Page: Worktree Lifecycle and Cleanup

# Worktree Lifecycle and Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/isolation.test.ts](packages/cli/src/commands/isolation.test.ts)
- [packages/cli/src/commands/isolation.ts](packages/cli/src/commands/isolation.ts)
- [packages/cli/src/commands/publish-plugin.test.ts](packages/cli/src/commands/publish-plugin.test.ts)
- [packages/cli/src/commands/publish-plugin.ts](packages/cli/src/commands/publish-plugin.ts)
- [packages/cli/src/commands/validate.test.ts](packages/cli/src/commands/validate.test.ts)
- [packages/cli/src/commands/validate.ts](packages/cli/src/commands/validate.ts)
- [packages/cli/src/commands/workflow-list.test.ts](packages/cli/src/commands/workflow-list.test.ts)
- [packages/cli/src/commands/workflow-provider-plugin.integration.spec.ts](packages/cli/src/commands/workflow-provider-plugin.integration.spec.ts)
- [packages/cli/src/commands/workflow-query.ts](packages/cli/src/commands/workflow-query.ts)
- [packages/cli/src/commands/workflow-runs.test.ts](packages/cli/src/commands/workflow-runs.test.ts)
- [packages/core/src/db/adapters/postgres-retry.test.ts](packages/core/src/db/adapters/postgres-retry.test.ts)
- [packages/core/src/db/isolation-environments.live-run.integration.test.ts](packages/core/src/db/isolation-environments.live-run.integration.test.ts)
- [packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts](packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts)
- [packages/core/src/db/isolation-environments.test.ts](packages/core/src/db/isolation-environments.test.ts)
- [packages/core/src/db/isolation-environments.ts](packages/core/src/db/isolation-environments.ts)
- [packages/core/src/db/sql-state.ts](packages/core/src/db/sql-state.ts)
- [packages/core/src/handlers/commands/status.test.ts](packages/core/src/handlers/commands/status.test.ts)
- [packages/core/src/handlers/commands/status.ts](packages/core/src/handlers/commands/status.ts)
- [packages/core/src/operations/isolation-operations.test.ts](packages/core/src/operations/isolation-operations.test.ts)
- [packages/core/src/operations/isolation-operations.ts](packages/core/src/operations/isolation-operations.ts)
- [packages/core/src/services/cleanup-service.test.ts](packages/core/src/services/cleanup-service.test.ts)
- [packages/core/src/services/cleanup-service.ts](packages/core/src/services/cleanup-service.ts)
- [packages/core/src/services/cleanup-status.integration.test.ts](packages/core/src/services/cleanup-status.integration.test.ts)
- [packages/core/src/services/cleanup/merged-sweep.test.ts](packages/core/src/services/cleanup/merged-sweep.test.ts)
- [packages/core/src/services/cleanup/status-diagnostic.ts](packages/core/src/services/cleanup/status-diagnostic.ts)
- [packages/core/src/workflows/worktree-setup.ts](packages/core/src/workflows/worktree-setup.ts)
- [packages/docs-web/src/content/docs/contributing/cli-internals.md](packages/docs-web/src/content/docs/contributing/cli-internals.md)
- [packages/isolation/src/index.ts](packages/isolation/src/index.ts)
- [packages/isolation/src/providers/worktree.ts](packages/isolation/src/providers/worktree.ts)
- [packages/isolation/src/resolver.test.ts](packages/isolation/src/resolver.test.ts)
- [packages/isolation/src/resolver.ts](packages/isolation/src/resolver.ts)
- [packages/isolation/src/types.ts](packages/isolation/src/types.ts)
- [packages/web/src/experiments/console/components/RunActionBar.test.tsx](packages/web/src/experiments/console/components/RunActionBar.test.tsx)
- [packages/web/src/experiments/console/components/RunActionBar.tsx](packages/web/src/experiments/console/components/RunActionBar.tsx)

</details>



Archon utilizes Git worktrees and container environments to provide strict isolation for every workflow execution. This page documents the full lifecycle of these environments—from their programmatic creation via `WorktreeProvider.create()` [packages/isolation/src/providers/worktree.ts:51-56]() and worktree-setup hooks, to cross-run adoption, stale/orphan detection, `CleanupService` sweeps [packages/core/src/services/cleanup-service.ts:1-8](), isolation operations, and the `archon isolation` CLI commands [packages/cli/src/commands/isolation.ts:1-3]().

## Overview and Scope

The isolation system ensures that AI agents operate within a dedicated directory that mirrors the target repository but remains independent of other concurrent tasks. The lifecycle is managed by a combination of the `@archon/isolation` provider (`WorktreeProvider`) [packages/isolation/src/providers/worktree.ts:38-44](), the cleanup service in `packages/core/src/services/cleanup-service.ts` [packages/core/src/services/cleanup-service.ts:1-8](), the `isolation-operations` module [packages/core/src/operations/isolation-operations.ts:1-11](), and the `IsolationResolver` [packages/isolation/src/resolver.ts:204-209]().

### Key Thresholds & Configuration
*   **Stale Threshold**: Environments with no activity for **14 days** (configurable via `STALE_THRESHOLD_DAYS`) are considered stale and eligible for automated removal [packages/core/src/services/cleanup-service.ts:49-49]().
*   **Cleanup Interval**: The background scheduler runs periodically based on `CLEANUP_INTERVAL_HOURS` [packages/core/src/services/cleanup-service.ts:51-55]().
*   **Session Retention**: Session data is retained for **30 days** before being purged (`SESSION_RETENTION_DAYS`) [packages/core/src/services/cleanup-service.ts:56-56]().

Sources: [packages/core/src/services/cleanup-service.ts:32-60](), [packages/isolation/src/providers/worktree.ts:38-44]()

---

## Worktree Lifecycle Flow

The following diagram illustrates the transition of a worktree from creation through active use, adoption, and destruction, mapping natural language user actions to underlying code entities.

### Logic Flow: Worktree State Transitions
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User triggers workflow"]
        B["Agent performs work"]
        C["PR Merged / Task Done"]
        D["Inactivity / Stale"]
        E["Between-run continuation / --adopt"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        Step1["IsolationResolver.resolve()"]
        Step2["WorktreeProvider.create()"]
        Step3["remote_agent_isolation_environments (DB: active)"]
        Step4["resolveWorkflowAdoption()"]
        Step5["CleanupService.onConversationClosed()"]
        Step6["CleanupService.runScheduledCleanup()"]
        Step7["WorktreeProvider.destroy()"]
        Step8["remote_agent_isolation_environments (DB: destroyed)"]
    end

    A --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> B
    B --> C
    B --> D
    E --> Step4
    Step4 --> Step3
    C --> Step5
    D --> Step6
    Step5 --> Step7
    Step6 --> Step7
    Step7 --> Step8
```
Sources: [packages/core/src/services/cleanup-service.ts:76-174](), [packages/isolation/src/resolver.ts:194-208](), [packages/isolation/src/providers/worktree.ts:51-56](), [packages/cli/src/commands/isolation.ts:46-180]()

---

## Active Use, Database Boundary, and Ghost Reconciliation

While a worktree is active, it is tracked in the `remote_agent_isolation_environments` table. The system performs strict database normalization and "Ghost Reconciliation" to ensure the database accurately reflects the physical filesystem.

### Dialect Boundary and Metadata Normalization
SQLite stores `metadata` as TEXT (a JSON string) while Postgres returns a parsed JSONB object [packages/core/src/db/isolation-environments.ts:60-68](). The store boundary automatically normalizes environment rows via `normalizeEnvironmentRow` [packages/core/src/db/isolation-environments.ts:60-70](), parsing JSON strings into objects and handling zone-less UTC timestamps (`created_at`) into real `Date` instances using `toHydratedTimestamp` [packages/core/src/db/isolation-environments.ts:69-69](). This ensures that downstream consumers, such as the container `destroy()` function, correctly read metadata fields [packages/core/src/db/isolation-environments.ts:60-70]().

### Ghost Reconciliation
A "Ghost" environment is a database entry marked as `active` whose corresponding directory has been deleted from disk (e.g., via manual removal).
*   **Implementation**: `listEnvironments` [packages/core/src/operations/isolation-operations.ts:1-11]() iterates through active environments and validates physical paths.
*   **Action**: If the path is missing and no live run owns the environment, the status is updated to `destroyed` in the database, reconciling the ghost count. Environments with a live run are kept active even if the directory is missing, signaling to the operator that action is needed [packages/cli/src/commands/isolation.ts:46-73]().

### Code-to-System Mapping: Monitoring and Listing
```mermaid
sequenceDiagram
    participant CLI as "isolationListCommand()"
    participant Ops as "listEnvironments()"
    participant DB as "isolation-environments.ts"
    participant Git as "@archon/git"

    CLI->>Ops: listEnvironments()
    Ops->>DB: listActive()
    DB-->>Ops: List of Envs
    loop For each environment
        Ops->>Git: worktreeExists(workingPath)
        alt Path Missing AND No Live Run
            Ops->>DB: updateStatus(id, 'destroyed')
        else Path Missing BUT Live Run
            Ops->>Ops: Log "ghost_kept_for_live_run"
        end
    end
    Ops-->>CLI: { codebases, totalEnvironments, ghostsReconciled }
```
Sources: [packages/cli/src/commands/isolation.ts:46-73](), [packages/core/src/db/isolation-environments.ts:60-97](), [packages/core/src/db/timestamps.ts:1-10](), [packages/core/src/operations/isolation-operations.ts:1-50]()

---

## Workflow Adoption and Between-Run Continuation

Archon supports between-run continuation, allowing an operator to explicitly adopt a prior terminal run's estate via CLI flags or API parameters [packages/isolation/src/providers/worktree.ts:165-167]().

### Adoption Resolution Contract
The adoption resolver operates on a fail-loud contract. Every refusal names the operator's next action and never degrades silently to a fresh start [packages/isolation/src/resolver.ts:194-203]():
1.  **Existence & Terminal Status**: The adopted run must exist and be terminal; a live run refuses with a pointer to respond/resume/abandon first.
2.  **Project Alignment**: The adopted run must share the new run's codebase ID [packages/isolation/src/types.ts:35-38]().
3.  **Container Restriction**: Container-backend runs enforce specific backend isolation boundaries.
4.  **Lane Selection**:
    *   `reuse-worktree`: Reuses the live worktree path if it still exists on disk and matches the historical branch.
    *   `checkout-branch`: Checks out the historical branch in a new worktree if the worktree was cleaned up but the branch survives.
    *   `in-place`: Used for folder projects running in place.

Sources: [packages/isolation/src/providers/worktree.ts:165-167](), [packages/isolation/src/resolver.ts:194-208](), [packages/isolation/src/types.ts:35-60]()

---

## Cleanup Mechanisms

Archon provides three distinct cleanup paths: Event-driven, Scheduled, and Manual.

### 1. Event-Driven: Conversation and PR Closure
Triggered when a platform event or conversation lifecycle action finishes.
*   **Logic**: `removeEnvironment` verifies active sessions and ensures no other conversations are bound to the environment before triggering teardown [packages/core/src/services/cleanup-service.ts:76-148]().
*   **Container Reclaiming**: Abandoned container runs call `cleanupContainerEnvironments()` to immediately purge containers and upper volumes [packages/core/src/services/cleanup-service.ts:65-69]().

### 2. Scheduled: `CleanupService`
A background loop managed by scheduler intervals.
*   **Stale Worktrees**: Removes worktrees with no activity exceeding `STALE_THRESHOLD_DAYS` [packages/core/src/services/cleanup-service.ts:49-49]().
*   **Merged Worktrees**: Identifies branches merged into the repository base ref and deletes them. This involves resolving the repository's Git context and checking if a branch is merged (`isBranchMerged`) [packages/core/src/services/cleanup-service.ts:10-12]().
*   **Container Cleanup**: `cleanupContainerEnvironments` reaps orphaned container environments (finished/unresumable or run-less) older than the stale threshold. Containers for paused runs are explicitly skipped [packages/core/src/services/cleanup-service.ts:65-69]().

### 3. Manual: CLI `isolation` Commands
Users can manage the lifecycle directly via the CLI [packages/cli/src/commands/isolation.ts:48-81]():

| Command | Function | Code Reference |
| :--- | :--- | :--- |
| `isolation list` | Lists all active worktrees and container environments, reconciling ghosts. | [packages/cli/src/commands/isolation.ts:48-81]() |
| `isolation cleanup` | Batch removes stale environments older than specified days (default 7). Uses `isolationDb.findStaleEnvironments` [packages/cli/src/commands/isolation.ts:131-131](). | [packages/cli/src/commands/isolation.ts:133-180]() |
| `isolation cleanup-merged` | Removes worktrees whose branches have been merged into the default branch. | [packages/cli/src/commands/isolation.ts:32-36]() |

Sources: [packages/cli/src/commands/isolation.ts:48-180](), [packages/core/src/services/cleanup-service.ts:49-148](), [packages/core/src/operations/isolation-operations.ts:32-36]()

---

## Safety, Ownership Guards, and Locks

To prevent data loss and split-brain execution, the cleanup and deletion services enforce strict safety rules:
*   **Live Run Lock**: `getCleanupRunLock` checks if an active run currently owns or references the environment. If a live run exists, cleanup skips the environment even if its last activity timestamp exceeds the stale threshold [packages/cli/src/commands/isolation.ts:145-154]().
*   **Uncommitted Changes**: Before destroying a worktree, `hasUncommittedChangesStrict` is checked. If changes exist and `force` is not specified, the removal is skipped to prevent data loss [packages/cli/src/commands/isolation.ts:13-13]().
*   **Provider Destruction**: Calls `provider.destroy()`, which handles the physical removal of directories, local branches (`git worktree remove`, `git branch -D`), and optionally remote refs [packages/isolation/src/providers/worktree.ts:82-84]().

Sources: [packages/cli/src/commands/isolation.ts:13-19](), [packages/cli/src/commands/isolation.ts:145-154](), [packages/isolation/src/providers/worktree.ts:82-84]()

---

# Page: Container Isolation Backend

# Container Isolation Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/prime-isolation.md](.claude/commands/prime-isolation.md)
- [packages/adapters/src/forge/github/source-plugin.test.ts](packages/adapters/src/forge/github/source-plugin.test.ts)
- [packages/adapters/src/forge/github/source-plugin.ts](packages/adapters/src/forge/github/source-plugin.ts)
- [packages/cli/src/commands/setup-env.ts](packages/cli/src/commands/setup-env.ts)
- [packages/cli/src/commands/setup-github.test.ts](packages/cli/src/commands/setup-github.test.ts)
- [packages/cli/src/commands/setup-github.ts](packages/cli/src/commands/setup-github.ts)
- [packages/cli/src/commands/setup-platform-selection.ts](packages/cli/src/commands/setup-platform-selection.ts)
- [packages/cli/src/commands/setup-platforms.ts](packages/cli/src/commands/setup-platforms.ts)
- [packages/cli/src/commands/setup-shared.ts](packages/cli/src/commands/setup-shared.ts)
- [packages/cli/src/commands/workflow-container-resume.integration.spec.ts](packages/cli/src/commands/workflow-container-resume.integration.spec.ts)
- [packages/cli/src/commands/workflow-isolation.ts](packages/cli/src/commands/workflow-isolation.ts)
- [packages/cli/src/commands/workflow-run-capture.test.ts](packages/cli/src/commands/workflow-run-capture.test.ts)
- [packages/cli/src/commands/workflow-run-credentials.test.ts](packages/cli/src/commands/workflow-run-credentials.test.ts)
- [packages/cli/src/commands/workflow-run-execution.ts](packages/cli/src/commands/workflow-run-execution.ts)
- [packages/cli/src/test-support/workflow-harness-workflows.ts](packages/cli/src/test-support/workflow-harness-workflows.ts)
- [packages/git/src/errors.ts](packages/git/src/errors.ts)
- [packages/isolation/src/container/overlay-scripts.test.ts](packages/isolation/src/container/overlay-scripts.test.ts)
- [packages/isolation/src/container/overlay.ts](packages/isolation/src/container/overlay.ts)
- [packages/workflows/src/dag/container-gate.test.ts](packages/workflows/src/dag/container-gate.test.ts)
- [packages/workflows/src/dag/container-gate.ts](packages/workflows/src/dag/container-gate.ts)
- [packages/workflows/src/dag/loop-scope.ts](packages/workflows/src/dag/loop-scope.ts)
- [packages/workflows/src/dag/run-layers-when.test.ts](packages/workflows/src/dag/run-layers-when.test.ts)
- [packages/workflows/src/engine-contract-tests.ts](packages/workflows/src/engine-contract-tests.ts)
- [packages/workflows/src/in-process-engine.test.ts](packages/workflows/src/in-process-engine.test.ts)
- [packages/workflows/src/in-process-engine.ts](packages/workflows/src/in-process-engine.ts)
- [packages/workflows/src/logger.test.ts](packages/workflows/src/logger.test.ts)
- [packages/workflows/src/logger.ts](packages/workflows/src/logger.ts)
- [packages/workflows/src/node-event-write.test.ts](packages/workflows/src/node-event-write.test.ts)
- [packages/workflows/src/node-event-write.ts](packages/workflows/src/node-event-write.ts)
- [packages/workflows/src/node-event-write.type-test.ts](packages/workflows/src/node-event-write.type-test.ts)
- [packages/workflows/src/terminal-status-write.test.ts](packages/workflows/src/terminal-status-write.test.ts)
- [packages/workflows/src/terminal-status-write.ts](packages/workflows/src/terminal-status-write.ts)

</details>



The container isolation backend provides isolated execution environments for `folder`-kind projects using Docker containers backed by an overlay filesystem (`overlayfs`) configuration. This page documents backend routing, container provisioning, overlay management scripts, the runner environment configuration, execution context plumbing into provider turns, and security trade-offs.

---

### 1. Purpose and Scope

Archon uses isolation backends to ensure that workflow execution does not corrupt the host filesystem or leak state between runs. While `repo`-kind projects utilize git worktrees (`WorktreeProvider`), `folder`-kind projects route to `ContainerBackend` [packages/cli/src/commands/workflow-isolation.ts:1-20]().

The container isolation system isolates file modifications within a named Docker volume (`/mnt/upper`) merged over a read-only bind mount of the project root (`/mnt/lower`) [packages/cli/src/commands/workflow-isolation.ts:1-20](). Execution contexts (`{ kind: 'container', containerId }`) are plumbed through the workflow engine to spawn both agent CLI processes and script nodes inside the container via `docker exec` [packages/cli/src/commands/workflow-isolation.ts:1-20]().

Title: Container Backend Architecture and Flow
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Request"] --> B["Workflow Engine"]
    B --> C["Isolation Resolver"]
  end

  subgraph "Code Entity Space"
    C --> D["ContainerBackend.prepare()"]
    D --> E["dockerCli()"]
    E --> F["Overlay Manager"]
    F --> G["summarizeOverlayChanges()"]
    F --> H["applyOverlayChanges()"]
  end
```

Sources:
- `packages/cli/src/commands/workflow-isolation.ts:1-20`

---

### 2. Backend Routing for Folder vs. Repo Projects

Archon evaluates the codebase kind (`folder` or `repo`) during the isolation resolution phase.

*   **Repo Projects**: Routed to git worktree management via `WorktreeProvider`, creating distinct branches and working trees.
*   **Folder Projects**: Routed to `ContainerBackend` [packages/cli/src/commands/workflow-isolation.ts:1-20](). The container backend does not require git branches; instead, it uses an empty branch sentinel and initializes an isolation environment row in the isolation store.

Configuration options for containers are validated via `resolveContainerBackendConfig` [packages/cli/src/commands/workflow-isolation.ts:61-91](), which parses user settings from `.archon/config.yaml` (such as `image`, `network`, `memoryMb`, and `pidsLimit`) and applies secure defaults (e.g., bridge network, 4 GiB memory, 512 pids limit) while rejecting dangerous values like host networking [packages/cli/src/commands/workflow-isolation.ts:61-91]().

Sources:
- `packages/cli/src/commands/workflow-isolation.ts:1-160`

---

### 3. Overlay Architecture and Walk Scripts

Container isolation implements an overlay model where the project root is bind-mounted read-only at `/mnt/lower`, and a per-run Docker volume is mounted read-write at `/mnt/upper` [packages/isolation/src/container/overlay.ts:1-38](). These layers are merged inside the container via entrypoint scripts.

#### Overlay Modes
`ContainerBackend` supports mounting strategies attempted in order of privilege [packages/cli/src/commands/workflow-isolation.ts:66-67]:
1.  **`fuse` (Preferred)**: Runs with FUSE device mapping and strict capabilities reduction to minimize container escape vectors.
2.  **`native` (Fallback)**: Grants `CAP_SYS_ADMIN` to perform standard kernel `overlay` mounts when FUSE is unavailable.

#### Overlay Walk Scripts
Because the upper layer captures all filesystem diffs relative to the read-only lower layer, change summaries and write-backs are performed by walking the upperdir via `summarizeOverlayChanges` and `applyOverlayChanges` [packages/isolation/src/container/overlay.ts:1-38]().

Title: Overlay Summary and Write-Back Flow
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Workflow Execution Complete"] --> B["Change Inspection"]
    B --> C["Write-Back Decision"]
  end

  subgraph "Code Entity Space"
    B --> D["summarizeOverlayChanges()"]
    C --> E["applyOverlayChanges()"]
    D --> F["dockerCli()"]
    E --> G["buildApplyScript()"]
  end
```

The overlay helper scripts are hardened against adversarial content (e.g., a compromised agent writing malicious overlay contents) [packages/isolation/src/container/overlay-scripts.test.ts:1-54](). Symlink targets and whiteout-name traversals are validated to ensure files cannot escape the project root directory [packages/isolation/src/container/overlay-scripts.test.ts:108-144]().

Sources:
- `packages/isolation/src/container/overlay.ts:1-38`
- `packages/isolation/src/container/overlay-scripts.test.ts:1-144`

---

### 4. Runner Environment and Execution Context Plumbing

The container runs an image configured via `ContainerBackendConfig` (defaulting to the Archon runner image `archon-runner:latest`) [packages/cli/src/commands/workflow-isolation.ts:44-50]().

#### Ready Sentinel
Once the container initializes its internal entrypoint script and completes the overlay mount, it touches a ready sentinel file at `/mnt/upper/.ready`. `ContainerBackend.prepare()` polls this path using `docker exec` until availability is confirmed or timeout occurs.

#### Exec Context Plumbing
The resulting execution context returned takes the form:
```ts
{ kind: 'container', containerId: string }
```
This context is plumbed through the execution engine into:
1.  **AI Provider Turns**: Intercepted by providers to spawn CLI interfaces within the container using `docker exec`.
2.  **Exec and Script Nodes**: Bash and script execution nodes wrap their commands via `docker exec` targeting the active container ID, preserving workspace paths, environment variables, and artifact directories.

Sources:
- `packages/cli/src/commands/workflow-isolation.ts:44-90`
- `packages/workflows/src/dag/container-gate.ts:1-53`

---

### 5. Container Run Lifecycle & Write-Back Gate

Container runs feature distinct lifecycle phases managed by `suspendContainerForPause`, `reportContainerSuspension`, and the write-back gate [packages/workflows/src/dag/container-gate.ts:78-183]().

Title: Container Run Lifecycle and Write-Back
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Container Run Start"] --> B["Node Execution"]
    B --> C["Pause / Review"]
    C --> D["Write-Back Gate"]
  end

  subgraph "Code Entity Space"
    A --> E["ContainerBackend.prepare()"]
    C --> F["suspendContainerForPause()"]
    D --> G["renderWriteBackSummary()"]
    G --> H["applyOverlayChanges()"]
  end
```

*   **Suspension on Pause**: When a run pauses (e.g., at an approval gate), `suspendContainerForPause` stops the container to release resources while persisting the container ID and overlay state [packages/workflows/src/dag/container-gate.ts:78-89]().
*   **Write-Back Gate**: Before final completion, change summaries are rendered and presented to the user for approval via `renderWriteBackSummary` [packages/workflows/src/dag/container-gate.ts:165-183](). If approved, changes are merged back to the project root.

Sources:
- `packages/workflows/src/dag/container-gate.ts:78-183`

---

# Page: Interfaces: CLI, Server and Platform Adapters

# Interfaces: CLI, Server and Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/args.ts](packages/cli/src/args.ts)
- [packages/cli/src/cli.test.ts](packages/cli/src/cli.test.ts)
- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/src/commands/workflow.test.ts](packages/cli/src/commands/workflow.test.ts)
- [packages/cli/src/commands/workflow.ts](packages/cli/src/commands/workflow.ts)
- [packages/cli/src/help.test.ts](packages/cli/src/help.test.ts)
- [packages/cli/src/help.ts](packages/cli/src/help.ts)
- [packages/docs-web/src/content/docs/reference/api.md](packages/docs-web/src/content/docs/reference/api.md)
- [packages/docs-web/src/content/docs/reference/cli.md](packages/docs-web/src/content/docs/reference/cli.md)
- [packages/docs-web/src/content/docs/reference/commands.md](packages/docs-web/src/content/docs/reference/commands.md)
- [packages/server/src/routes/api.ts](packages/server/src/routes/api.ts)
- [packages/server/src/routes/api.workflow-runs.test.ts](packages/server/src/routes/api.workflow-runs.test.ts)
- [packages/server/src/routes/api.workflows.test.ts](packages/server/src/routes/api.workflows.test.ts)
- [packages/server/src/routes/schemas/workflow.schemas.ts](packages/server/src/routes/schemas/workflow.schemas.ts)
- [packages/web/src/lib/api.generated.d.ts](packages/web/src/lib/api.generated.d.ts)

</details>



## Purpose and Scope

Archon exposes its functionality through multiple interface surfaces: the command-line interface (`archon` binary), the Hono-based HTTP server and REST API, and platform adapters that integrate chat channels and version control forges. This page provides a high-level overview of these surfaces and how they map to underlying code entities.

**Sources:** [packages/cli/src/cli.ts:1-20](), [packages/server/src/routes/api.ts:42-117]()

---

## Architectural Overview of Interfaces

Archon's surfaces decouple user input and external events from core business logic (`@archon/core`) and the workflow engine (`@archon/workflows`).

Title: Archon Interface Architecture

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLIUser["Terminal_User"]
        ChatUser["Chat_Participant"]
        Dev["Developer_or_Web_UI_User"]
        Forge["Forge_Event"]
    end

    subgraph "Code_Entity_Space"
        CLIBinary["packages/cli/src/cli.ts: main"]
        Server["packages/server/src/routes/api.ts: registerApiRoutes"]
        ChatAdapters["packages/server/src/index.ts: ChatAdapters"]
        ForgeAdapters["packages/server/src/index.ts: ForgeAdapters"]
        Orch["packages/core/src/handlers/command-handler.ts: handleMessage"]
    end

    CLIUser --> CLIBinary
    ChatUser --> ChatAdapters
    Dev --> Server
    Forge --> ForgeAdapters

    CLIBinary --> Orch
    ChatAdapters --> Orch
    Server --> Orch
    ForgeAdapters --> Orch
```

**Sources:** [packages/cli/src/cli.ts:1-45](), [packages/server/src/routes/api.ts:42-52]()

---

## 6.1 CLI Reference and Internals

The Archon CLI (`packages/cli`) provides a command-line interface for running workflows, managing isolation environments, executing diagnostics, and inspecting run statuses. It handles boot sequencing, environment variable isolation via `strip-cwd-env-boot`, and strict argument parsing [packages/cli/src/cli.ts:1-66](). The `workflow` command module [packages/cli/src/commands/workflow.ts:1-4]() is central, offering subcommands like `run`, `list`, `status`, `runs`, `resume`, `approve`, `reject`, `respond`, `wait`, `cancel`, and `abandon`. It also supports detached runs and run control, skill/plugin/version commands, and provides help and safe-console utilities [packages/cli/src/cli.ts:50-52](). 

For details, see [CLI Reference and Internals](#6.1).

**Sources:** [packages/cli/src/cli.ts:1-66](), [packages/cli/src/commands/workflow.ts:1-4]()

---

## 6.2 HTTP Server and REST API

The HTTP server (`packages/server`) provides the backend API for Archon, built on `OpenAPIHono` routes [packages/server/src/routes/api.ts:1-43](). It exposes endpoints for workflow management, run operations, conversation histories, codebase registrations, provider configurations, and health checks [packages/server/src/routes/api.ts:88-116](). The server uses middleware for authentication, CORS, and API gating. Key services include workflow resume handlers and OpenAPI spec generation.

For details, see [HTTP Server and REST API](#6.2).

**Sources:** [packages/server/src/routes/api.ts:42-117]()

---

## 6.3 Web/SSE Adapter and Event Bridge

The Web Adapter transport layer bridges HTTP clients and real-time dashboard updates using Server-Sent Events (SSE). It coordinates state through `WorkflowEventEmitter`, `pg-notify` listeners, and the `ConversationLockManager`. Events emitted by running workflows are broadcast across active client connections, ensuring dashboards and web consoles remain synchronized with backend execution state.

For details, see [Web/SSE Adapter and Event Bridge](#6.3).

**Sources:** [packages/server/src/routes/api.ts:3-8]()

---

## 6.4 GitHub and Forge Adapters

Forge adapters enable Archon to react to events on version control platforms. The GitHub adapter processes webhooks, detects `@mention` signals, and injects pull request or issue contexts. Community forge adapters (e.g., GitLab, Gitea) provide parallel verification and clone security allowlists. These adapters translate forge webhook payloads into internal message structures understood by the orchestrator.

For details, see [GitHub and Forge Adapters](#6.4).

**Sources:** [packages/server/src/routes/api.ts:48-49]()

---

## 6.5 Chat Adapters (Slack, Telegram, Discord)

Chat adapters connect Archon to collaborative messaging platforms. They handle platform-specific socket modes or polling loops, translate markdown and block formats, manage message splitting for character limits, and enforce user access allowlists.

Title: Chat Adapter Integration Pipeline

```mermaid
graph TD
    subgraph "Chat_Systems"
        SlackAPI["Slack_Socket_Mode"]
        TelegramAPI["Telegram_Bot_API"]
        DiscordAPI["Discord_Gateway"]
    end

    subgraph "Code_Entity_Space"
        SlackAdpt["packages/server/src/index.ts: SlackAdapter"]
        TelegramAdpt["packages/server/src/index.ts: TelegramAdapter"]
        DiscordAdpt["packages/server/src/index.ts: DiscordAdapter"]
        Bridge["packages/server/src/index.ts: SlackWorkflowBridge"]
    end

    SlackAPI --> SlackAdpt
    TelegramAPI --> TelegramAdpt
    DiscordAPI --> DiscordAdpt

    SlackAdpt --> Bridge
```

For details, see [Chat Adapters (Slack, Telegram, Discord)](#6.5).

**Sources:** [packages/server/src/routes/api.ts:46-47]()

---

## 6.6 Forge Plugin Protocol (@archon/forge)

The `@archon/forge` package defines the protocol for Archon's forge plugins. This includes mechanisms for plugin discovery and lifecycle management, spawning plugin processes, dispatching operations, and performing capabilities/conformance checks. It also handles event bindings, plugin configuration, and bundles plugin binary execution. This protocol ensures secure and extensible integration with various forge platforms.

For details, see [Forge Plugin Protocol (@archon/forge)](#6.6).

**Sources:** [packages/cli/src/cli.test.ts:45-60]()

---

## 6.7 Chat Plugin Protocol (@archon/chat-contract)

The `@archon/chat-contract` package standardizes out-of-process chat plugins. It defines descriptor and wire schemas, run events, run actions, attention notices, serve/connect helpers, conformance suites, and concrete implementations such as `@archon/chat-slack`.

For details, see [Chat Plugin Protocol (@archon/chat-contract)](#6.7).

**Sources:** [packages/server/src/routes/api.ts:50-51]()

---

# Page: CLI Reference and Internals

# CLI Reference and Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/args.ts](packages/cli/src/args.ts)
- [packages/cli/src/cli.test.ts](packages/cli/src/cli.test.ts)
- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/src/commands/workflow-continuations.test.ts](packages/cli/src/commands/workflow-continuations.test.ts)
- [packages/cli/src/commands/workflow-continuations.ts](packages/cli/src/commands/workflow-continuations.ts)
- [packages/cli/src/commands/workflow-detach.test.ts](packages/cli/src/commands/workflow-detach.test.ts)
- [packages/cli/src/commands/workflow-detach.ts](packages/cli/src/commands/workflow-detach.ts)
- [packages/cli/src/commands/workflow-file-store.integration.spec.ts](packages/cli/src/commands/workflow-file-store.integration.spec.ts)
- [packages/cli/src/commands/workflow-inspect.test.ts](packages/cli/src/commands/workflow-inspect.test.ts)
- [packages/cli/src/commands/workflow-inspect.ts](packages/cli/src/commands/workflow-inspect.ts)
- [packages/cli/src/commands/workflow-node-summaries.ts](packages/cli/src/commands/workflow-node-summaries.ts)
- [packages/cli/src/commands/workflow-run-admission.ts](packages/cli/src/commands/workflow-run-admission.ts)
- [packages/cli/src/commands/workflow-run-output.test.ts](packages/cli/src/commands/workflow-run-output.test.ts)
- [packages/cli/src/commands/workflow-run-output.ts](packages/cli/src/commands/workflow-run-output.ts)
- [packages/cli/src/commands/workflow-run-owned.test.ts](packages/cli/src/commands/workflow-run-owned.test.ts)
- [packages/cli/src/commands/workflow-run-preflight.test.ts](packages/cli/src/commands/workflow-run-preflight.test.ts)
- [packages/cli/src/commands/workflow-wait-continuation.test.ts](packages/cli/src/commands/workflow-wait-continuation.test.ts)
- [packages/cli/src/commands/workflow-wake.integration.spec.ts](packages/cli/src/commands/workflow-wake.integration.spec.ts)
- [packages/cli/src/commands/workflow.test.ts](packages/cli/src/commands/workflow.test.ts)
- [packages/cli/src/commands/workflow.ts](packages/cli/src/commands/workflow.ts)
- [packages/cli/src/dispatch-guards.ts](packages/cli/src/dispatch-guards.ts)
- [packages/cli/src/help.test.ts](packages/cli/src/help.test.ts)
- [packages/cli/src/help.ts](packages/cli/src/help.ts)
- [packages/cli/src/routes/workflow-run.test.ts](packages/cli/src/routes/workflow-run.test.ts)
- [packages/cli/src/routes/workflow-run.ts](packages/cli/src/routes/workflow-run.ts)
- [packages/cli/src/test-support/cli-test-scope.ts](packages/cli/src/test-support/cli-test-scope.ts)
- [packages/cli/src/utils/exit-with-drain.ts](packages/cli/src/utils/exit-with-drain.ts)
- [packages/cli/src/utils/safe-console.test.ts](packages/cli/src/utils/safe-console.test.ts)
- [packages/cli/src/utils/safe-console.ts](packages/cli/src/utils/safe-console.ts)
- [packages/cli/src/utils/stdout.test.ts](packages/cli/src/utils/stdout.test.ts)
- [packages/core/src/workflows/continuation-host-base-branch.test.ts](packages/core/src/workflows/continuation-host-base-branch.test.ts)
- [packages/core/src/workflows/continuation-host.test.ts](packages/core/src/workflows/continuation-host.test.ts)
- [packages/core/src/workflows/continuation-host.ts](packages/core/src/workflows/continuation-host.ts)
- [packages/core/src/workflows/continuation-resume.ts](packages/core/src/workflows/continuation-resume.ts)
- [packages/docs-web/src/content/docs/reference/cli.md](packages/docs-web/src/content/docs/reference/cli.md)
- [packages/server/src/services/workflow-continuation-scheduler.test.ts](packages/server/src/services/workflow-continuation-scheduler.test.ts)
- [packages/workflows/src/executor.lifecycle.test.ts](packages/workflows/src/executor.lifecycle.test.ts)
- [packages/workflows/src/run-scratch.ts](packages/workflows/src/run-scratch.ts)
- [packages/workflows/src/terminal-artifact-manifest.ts](packages/workflows/src/terminal-artifact-manifest.ts)
- [packages/workflows/src/terminal-record.test.ts](packages/workflows/src/terminal-record.test.ts)

</details>



This page documents section 6.1 of the Archon codebase: the CLI reference and internals. It covers the `packages/cli/src/cli.ts` boot sequence, strict argument parsing via `packages/cli/src/args.ts`, workflow operations (`run`, `list`, `status`, `runs`, `resume`, `approve`, `reject`, `respond`, `wait`, `cancel`, `abandon`), detached runs, run control, safe-console/exit-with-drain mechanisms, and skill/plugin/version commands.

---

## 1. CLI Architecture and Boot Sequence

The Archon CLI boot sequence is orchestrated in `packages/cli/src/cli.ts` [packages/cli/src/cli.ts:1-171](). Before any command logic runs, it strips Bun-auto-loaded CWD `.env` keys using `@archon/paths/strip-cwd-env-boot` to prevent target repositories from overriding host infrastructure variables [packages/cli/src/cli.ts:10-12]().

Title: CLI Boot and Routing Architecture
```mermaid
graph TD
    subgraph "Entry Point [packages/cli/src/cli.ts]"
        A[ProcessStart] --> B[stripCwdEnvBoot]
        B --> C[loadCliEnv]
        C --> D[installPipeSafeConsole]
        D --> E[parseArgs]
        E --> F{isVersionRequest}
        F -- Yes --> G[runVersionRequest]
        F -- No --> H[runParsedCommand]
    end

    subgraph "Command Subsystems [packages/cli/src/commands/]"
        H --> I[workflowRunCommand]
        H --> J[workflowResumeCommand]
        H --> K[workflowApproveCommand]
        H --> L[workflowWaitCommand]
        H --> M[workflowStatusCommand]
    end

    subgraph "Utilities [packages/cli/src/utils/]"
        D --> N[safeConsole.ts]
        H --> O[exitWithDrain.ts]
    end
```

**Sources:** [packages/cli/src/cli.ts:1-171](), [packages/cli/src/utils/safe-console.ts:1-48]()

---

## 2. Strict Argument Parsing and Safe Console

The CLI uses Node's `util.parseArgs` with `strict: true` defined by `cliArgOptions` in `packages/cli/src/args.ts` [packages/cli/src/args.ts:8-103](). Every accepted flag, including repeatable options like `input` and `model`, is strictly declared to prevent silent malformations.

```typescript
export const cliArgOptions: CliArgOptions = {
  cwd: { type: 'string', default: process.cwd() },
  help: { type: 'boolean', short: 'h' },
  'workflow-source': { type: 'string' },
  'no-worktree': { type: 'boolean' },
  folder: { type: 'boolean' },
  container: { type: 'boolean' },
  resume: { type: 'boolean' },
  adopt: { type: 'string' },
  detach: { type: 'boolean' },
  input: { type: 'string', multiple: true },
  model: { type: 'string', multiple: true },
  // ...
};
```

To prevent EPIPE crashes and lost data when piping output to slow consumers (e.g., `archon workflow logs <id> | head`), `installPipeSafeConsole()` wraps `console.log` via `packages/cli/src/utils/safe-console.ts` [packages/cli/src/cli.ts:40-58](). It routes writes through `writeStdout`, queuing short writes and handling `EAGAIN` retries. The termination layer (`packages/cli/src/utils/exit-with-drain.ts`) awaits pending writes before executing `process.exit()` [packages/cli/src/utils/safe-console.test.ts:1-78]().

**Sources:** [packages/cli/src/args.ts:8-103](), [packages/cli/src/utils/safe-console.ts:1-48](), [packages/cli/src/utils/exit-with-drain.ts:1-50](), [packages/cli/src/utils/safe-console.test.ts:1-78]()

---

## 3. Workflow Operations and Subcommands

Managed across `packages/cli/src/commands/workflow.ts` [packages/cli/src/commands/workflow.ts:1-155]() and query/control modules, workflow commands handle lifecycle management, status inspection, and user interaction.

Title: Workflow Command Execution Flow
```mermaid
graph TD
    subgraph "CLI Command Router [packages/cli/src/cli.ts]"
        A[runParsedCommand] --> B{commandType}
    end

    subgraph "Workflow Operations [packages/cli/src/commands/workflow.ts]"
        B -- "run" --> C[runWorkflowRun]
        B -- "resume" --> D[workflowResumeCommand]
        B -- "approve" --> E[workflowApproveCommand]
        B -- "wait" --> F[workflowWaitCommand]
        B -- "status" --> G[workflowStatusCommand]
    end

    subgraph "Host / Store Layer [@archon/workflows]"
        C --> H[WorkflowHost]
        D --> H
        E --> H
        F --> I[runAttention]
        G --> J[DashboardWorkflowRun]
    end
```

### Key Workflow Subcommands
*   **`archon workflow list [name]`**: Discovers workflows across bundled defaults, `~/.archon/workflows/`, and `.archon/workflows/`. Supports `--full` and `--json` [packages/help.test.ts:93-97]().
*   **`archon workflow run <name> [msg]`**: Executes a DAG workflow. Supports `--branch`, `--no-worktree`, `--detach`, `--dry-run`, and repeatable `--model <name>=<spec>` overrides [packages/help.test.ts:47-60, 108-119]().
*   **`archon workflow status`**: Queries active or paused workflow runs for the project (or install-wide via `--all`) [packages/help.test.ts:84-91]().
*   **`archon workflow resume <run-id>`**: Resumes a failed or paused run from completed nodes [packages/help.test.ts:73-76]().
*   **`archon workflow approve <run-id>` / `reject` / `respond`**: Handles interaction points at `ApprovalNode` or `WaitNode` gates [packages/cli/src/commands/workflow.ts:28-36]().
*   **`archon workflow wait <run-id>`**: Blocks until a run reaches a terminal state or requires attention, using `waitForRunAttention` [packages/cli/src/commands/workflow-inspect.ts:90-120]().
*   **`archon workflow cancel <run-id>` / `abandon`**: Stops running workflows and terminates backing process owners [packages/help.test.ts:99-106]().
*   **`archon workflow reset-sessions <workflow-name>`**: Clears persisted per-node provider sessions, requiring `--scope <key>` or `--yes` confirmation [packages/cli/src/commands/workflow.ts:41-83]().
*   **`archon workflow event emit <run-id> <type>`**: Explicitly writes custom workflow events to storage [packages/cli/src/commands/workflow.ts:120-155]().

**Sources:** [packages/cli/src/commands/workflow.ts:1-155](), [packages/cli/src/commands/workflow-inspect.ts:38-175](), [packages/help.test.ts:33-145]()

---

## 4. Detached Runs and Run Control

When invoked with `--detach`, `workflow run` spawns an independent background process [packages/help.test.ts:50](). 

Detached runs register an active live owner (`startRunLiveOwner`), writing socket or PID control metadata into the run storage root. The `requestDetachedRunStop` utility acquires an IPC termination lease, executing safe process tree teardown (`taskkill /T` on Windows or `SIGTERM`/`SIGKILL` on POSIX process groups) to avoid orphaned worker processes.

**Sources:** [packages/cli/src/commands/workflow.ts:1-37](), [packages/cli/src/commands/workflow-file-store.integration.spec.ts:1-50]()

---

## 5. Skill, Plugin, Version, and Help Commands

*   **Skill Commands (`skill add`, `skill list`, `skill run`)**: Registers and executes modular agent capabilities within `.claude/skills` and `.agents/skills` [packages/help.test.ts:125-128]().
*   **Plugin Commands (`plugin add`, `plugin list`, `plugin update`, `plugin remove`)**: Manages external plugin manifests and execution binaries [packages/cli/src/cli.test.ts:45-60]().
*   **Version Command**: Reports binary compilation status (`BUNDLED_IS_BINARY`), bundled release versions (`BUNDLED_VERSION`), and manifest paths [packages/cli/src/cli.ts:86-93]().
*   **Help Generation (`renderHelp`)**: Implemented in `packages/cli/src/help.ts` [packages/cli/src/help.ts:1-155](). It dynamically filters command tables, options, and examples based on positional arguments (e.g., `archon workflow run --help`), formatting option specs into column-aligned descriptions [packages/help.test.ts:23-45]().

**Sources:** [packages/cli/src/cli.ts:86-93](), [packages/cli/src/cli.test.ts:45-60](), [packages/cli/src/help.ts:1-155](), [packages/help.test.ts:23-45]()

---

# Page: HTTP Server and REST API

# HTTP Server and REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/serve-web-archive.test.ts](packages/cli/src/commands/serve-web-archive.test.ts)
- [packages/cli/src/commands/serve-web-archive.ts](packages/cli/src/commands/serve-web-archive.ts)
- [packages/cli/src/commands/serve.test.ts](packages/cli/src/commands/serve.test.ts)
- [packages/cli/src/commands/serve.ts](packages/cli/src/commands/serve.ts)
- [packages/cli/src/test-support/web-tarball.ts](packages/cli/src/test-support/web-tarball.ts)
- [packages/core/src/orchestrator/dispatch/request.ts](packages/core/src/orchestrator/dispatch/request.ts)
- [packages/core/src/orchestrator/workflow-dispatch.test.ts](packages/core/src/orchestrator/workflow-dispatch.test.ts)
- [packages/core/src/orchestrator/workflow-dispatch.ts](packages/core/src/orchestrator/workflow-dispatch.ts)
- [packages/docs-web/src/content/docs/reference/api.md](packages/docs-web/src/content/docs/reference/api.md)
- [packages/docs-web/src/content/docs/reference/commands.md](packages/docs-web/src/content/docs/reference/commands.md)
- [packages/server/src/routes/api-message-dispatch.ts](packages/server/src/routes/api-message-dispatch.ts)
- [packages/server/src/routes/api-preset-entry.ts](packages/server/src/routes/api-preset-entry.ts)
- [packages/server/src/routes/api-request-auth.ts](packages/server/src/routes/api-request-auth.ts)
- [packages/server/src/routes/api-route-kit.ts](packages/server/src/routes/api-route-kit.ts)
- [packages/server/src/routes/api-serializers.ts](packages/server/src/routes/api-serializers.ts)
- [packages/server/src/routes/api.auth.test.ts](packages/server/src/routes/api.auth.test.ts)
- [packages/server/src/routes/api.codebases.test.ts](packages/server/src/routes/api.codebases.test.ts)
- [packages/server/src/routes/api.conversations.test.ts](packages/server/src/routes/api.conversations.test.ts)
- [packages/server/src/routes/api.health.test.ts](packages/server/src/routes/api.health.test.ts)
- [packages/server/src/routes/api.messages.test.ts](packages/server/src/routes/api.messages.test.ts)
- [packages/server/src/routes/api.provider-keys.test.ts](packages/server/src/routes/api.provider-keys.test.ts)
- [packages/server/src/routes/api.providers.test.ts](packages/server/src/routes/api.providers.test.ts)
- [packages/server/src/routes/api.ts](packages/server/src/routes/api.ts)
- [packages/server/src/routes/api.user-ai-prefs.test.ts](packages/server/src/routes/api.user-ai-prefs.test.ts)
- [packages/server/src/routes/api.workflow-run-launch.test.ts](packages/server/src/routes/api.workflow-run-launch.test.ts)
- [packages/server/src/routes/api.workflow-run-launch.ts](packages/server/src/routes/api.workflow-run-launch.ts)
- [packages/server/src/routes/api.workflow-runs.test.ts](packages/server/src/routes/api.workflow-runs.test.ts)
- [packages/server/src/routes/api.workflows.test.ts](packages/server/src/routes/api.workflows.test.ts)
- [packages/server/src/routes/schemas/conversation.schemas.ts](packages/server/src/routes/schemas/conversation.schemas.ts)
- [packages/server/src/routes/schemas/workflow-run-launch.schemas.ts](packages/server/src/routes/schemas/workflow-run-launch.schemas.ts)
- [packages/server/src/routes/schemas/workflow.schemas.ts](packages/server/src/routes/schemas/workflow.schemas.ts)
- [packages/server/src/scripts/generate-api-types.test.ts](packages/server/src/scripts/generate-api-types.test.ts)
- [packages/server/src/scripts/generate-api-types.ts](packages/server/src/scripts/generate-api-types.ts)
- [packages/server/src/services/workflow-resume-service.test.ts](packages/server/src/services/workflow-resume-service.test.ts)
- [packages/server/src/services/workflow-resume-service.ts](packages/server/src/services/workflow-resume-service.ts)
- [packages/web/src/experiments/console/skills/conversations.ts](packages/web/src/experiments/console/skills/conversations.ts)
- [packages/web/src/lib/api-conversation-message.type-test.ts](packages/web/src/lib/api-conversation-message.type-test.ts)
- [packages/web/src/lib/api-workflow-run-launch.type-test.ts](packages/web/src/lib/api-workflow-run-launch.type-test.ts)
- [packages/web/src/lib/api.generated.d.ts](packages/web/src/lib/api.generated.d.ts)

</details>



This page documents Archon's HTTP server bootstrap (`startServer`), `OpenAPIHono` routing architecture [packages/server/src/routes/api.ts:7](), API gate middleware, core REST endpoint domains (workflow, run, conversation, codebase, provider, and health), the workflow-resume service (`resumeWorkflowRunFromServer`) [packages/server/src/services/workflow-resume-service.ts:10](), and generated OpenAPI types [packages/web/src/lib/api.generated.d.ts:1]().

---

## 1. Server Bootstrap and `OpenAPIHono` Routing

Archon exposes a REST API via a [Hono](https://hono.dev/) server using `@hono/zod-openapi` for typed request validation, schema generation, and automatic OpenAPI specification rendering [packages/server/src/routes/api.ts:7]().

The HTTP server bootstraps via CLI commands like `serveCommand` [packages/cli/src/commands/serve.ts:47]() which dynamically imports and invokes `startServer`. The server configures database bindings, attaches platform adapters like `WebAdapter` [packages/server/src/routes/api.ts:7](), and registers routing domains onto an `OpenAPIHono` router instance via `registerApiRoutes` [packages/server/src/routes/api.ts:42](). Validation errors are captured by a centralized error hook (`validationErrorHook`) that formats malformed payloads into standard JSON error objects [packages/server/src/routes/openapi-defaults.ts:10]().

Diagram: Natural Language to Code Entity Space - Server Boot
```mermaid
graph TD
  A["CLI Command Entry (serveCommand)"] -->|Spawns Bun Subprocess| B["Server Entry (startServer)"]
  B --> C["Hono Router (OpenAPIHono)"]
  C --> D["Route Registrar (registerApiRoutes)"]
  D --> E["Database Persistence Layer (createSqlWorkflowOperations)"]

  subclassDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/server/src/routes/api.ts:7](), [packages/server/src/routes/api.ts:42](), [packages/cli/src/commands/serve.ts:47](), [packages/server/src/routes/openapi-defaults.ts:10]()

---

## 2. API Gate Middleware and Request Validation

The server applies cross-origin resource sharing (CORS) policies [packages/server/src/routes/api.ts:59](), optional authentication layers, and strict routing guards. Request bodies and query parameters are validated strictly against Zod schemas defined across `packages/server/src/routes/schemas/`.

The `OpenAPIHono` instance ensures that every incoming request matches its declared OpenAPI path and query parameters before hitting business logic handlers [packages/server/src/routes/api.ts:7](). Failed validations trigger the `validationErrorHook` which returns structured error objects detailing schema violations [packages/server/src/routes/openapi-defaults.ts:10]().

When web authentication is enabled, the API gate middleware intercepts requests to `/api/*` [packages/server/src/routes/api.ts:77](). Public paths such as `/api/auth/` and `/api/health` bypass the gate [packages/server/src/routes/api.ts:80](), while other routes require a valid identity resolved via `resolveAuthContext` or `requireWebUser` [packages/server/src/routes/api.ts:81]().

```mermaid
graph TD
  A["Incoming HTTP Request"] --> B["CORS Middleware packages/server/src/routes/api.ts:59"]
  B --> C["API Gate Middleware packages/server/src/routes/api.ts:77"]
  C -->|Public Route| D["Route Handler"]
  C -->|Protected Route| E{Auth Resolved?}
  E -->|Yes| D
  E -->|No| F["401 Unauthorized / 503 Service Unavailable"]
  D --> G{Schema Validation Check}
  G -->|Pass| H["Business Logic Controller"]
  G -->|Fail| I["validationErrorHook packages/server/src/routes/openapi-defaults.ts:10"]

  subclassDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/server/src/routes/api.ts:7](), [packages/server/src/routes/api.ts:59](), [packages/server/src/routes/api.ts:77](), [packages/server/src/routes/openapi-defaults.ts:10]()

---

## 3. Core REST Endpoints

The REST API organizes operations into distinct functional domains, all prefixed under `/api/` [packages/server/src/routes/api.ts:2]() and registered sequentially in `registerApiRoutes` [packages/server/src/routes/api.ts:42]():

### Health Endpoints
- `GET /health` — Basic liveness probe returning system status [packages/docs-web/src/content/docs/reference/api.md:51]().
- `GET /api/health` — Detailed system health check exposing active adapters, concurrency counters (`active`, `queuedTotal`), running workflow counts, database types, and schema version info [packages/docs-web/src/content/docs/reference/api.md:51]().

### Conversation Endpoints
- `GET /api/conversations` — Lists conversations with optional filtering [packages/docs-web/src/content/docs/reference/api.md:72]().
- `POST /api/conversations` — Instantiates new conversation records and platform bindings [packages/docs-web/src/content/docs/reference/api.md:72]().
- `GET /api/conversations/{id}/messages` — Paginated message retrieval for thread history [packages/docs-web/src/content/docs/reference/api.md:72]().
- `POST /api/conversations/{id}/message` — Dispatches user prompts or file attachments asynchronously to the orchestrator [packages/docs-web/src/content/docs/reference/api.md:72]().

### Workflow and Run Endpoints
- `GET /api/workflows` — Discovers available workflows across project, home, and bundled tiers [packages/server/src/routes/api.ts:100]() [packages/server/src/routes/api.workflows.test.ts:155]().
- `GET /api/workflows/runs` — Lists execution runs and status metrics [packages/server/src/routes/api.workflow-runs.test.ts:85]().
- `POST /api/workflows/runs/{runId}/cancel` — Terminates active execution runs via control routes [packages/server/src/routes/api.ts:105]().
- `POST /api/workflows/runs/{runId}/approve` — Resolves gate or approval suspension nodes [packages/server/src/routes/api.ts:106]().

### Codebase Endpoints
- `GET /api/codebases` — Lists registered project repositories and paths [packages/docs-web/src/content/docs/reference/api.md:153]().
- `POST /api/codebases` — Registers repositories via remote URL cloning or local folder paths [packages/docs-web/src/content/docs/reference/api.md:153]().
- `GET /api/codebases/{id}/environments` — Lists active isolation worktrees linked to a codebase [packages/docs-web/src/content/docs/reference/api.md:153]().

### Provider Endpoints
- `GET /api/providers` — Enumerates available AI providers, supported capabilities, and model options [packages/server/src/routes/api.ts:113]().

```mermaid
graph TD
  A["HTTP Request /api/*"] --> B["registerApiRoutes packages/server/src/routes/api.ts:42"]
  B -->|"/api/health"| C["registerHealthRoutes packages/server/src/routes/api.ts:116"]
  B -->|"/api/conversations"| D["registerConversationRoutes packages/server/src/routes/api.ts:91"]
  B -->|"/api/workflows"| E["registerWorkflowListRoute packages/server/src/routes/api.ts:100"]
  B -->|"/api/codebases"| F["registerCodebaseRoutes packages/server/src/routes/api.ts:93"]
  B -->|"/api/providers"| G["registerProviderRoutes packages/server/src/routes/api.ts:113"]

  subclassDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/server/src/routes/api.ts:42](), [packages/server/src/routes/api.ts:91](), [packages/server/src/routes/api.ts:93](), [packages/server/src/routes/api.ts:100](), [packages/server/src/routes/api.ts:113](), [packages/server/src/routes/api.ts:116](), [packages/docs-web/src/content/docs/reference/api.md:1](), [packages/server/src/routes/api.workflow-runs.test.ts:85]()

---

## 4. Workflow-Resume Service

The workflow-resume service (`packages/server/src/services/workflow-resume-service.ts`) handles asynchronous resumption of paused or failed workflow runs [packages/server/src/services/workflow-resume-service.ts:10](). It implements background scanning routines (`wakeDueWorkflowContinuations`) and targeted resumption triggers (`resumeWorkflowRunFromServer`) invoked from API control endpoints [packages/server/src/services/workflow-resume-service.ts:114](). 

The `resumeWorkflowRunFromServer` function coordinates fetching the run, resolving its workflow source definition, starting a live owner session, and re-initiating execution through the workflow engine.

Diagram: Natural Language to Code Entity Space - Workflow Resumption
```mermaid
graph TD
  A["User / Cron Trigger Resume"] -->|Calls API Endpoint| B["resumeWorkflowRunFromServer packages/server/src/services/workflow-resume-service.ts:114"]
  B --> C["wakeDueWorkflowContinuations packages/server/src/services/workflow-resume-service.ts:15"]
  C --> D["startRunLiveOwner packages/core/src/services/run-live-owner.ts"]
  D --> E["executeWorkflow packages/workflows/src/executor.ts"]

  subclassDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/server/src/services/workflow-resume-service.ts:10](), [packages/server/src/services/workflow-resume-service.ts:15](), [packages/server/src/services/workflow-resume-service.ts:114]()

---

## 5. Generated OpenAPI Types and Client Integration

Archon ensures end-to-end type safety between the server API routes and frontend client consumption via generated OpenAPI type definitions [packages/web/src/lib/api.generated.d.ts:1]().

The backend defines schemas using `@hono/zod-openapi` [packages/server/src/routes/api.ts:7](), enabling the build pipeline to generate TypeScript component definitions (`api.generated.d.ts`) via `openapi-typescript` [packages/server/src/scripts/generate-api-types.ts:10](). Frontend clients import TypeScript component shapes directly from `components['schemas']` [packages/web/src/lib/api.generated.d.ts:6](), ensuring strict parity between Zod validations and client payloads without runtime drift.

```mermaid
graph TD
  A["Zod Route Schemas packages/server/src/routes/schemas/"] --> B["OpenAPIHono Registry packages/server/src/routes/api.ts:7"]
  B --> C["generate-api-types script packages/server/src/scripts/generate-api-types.ts:10"]
  C --> D["openapi-typescript Engine"]
  D --> E["api.generated.d.ts packages/web/src/lib/api.generated.d.ts:1"]
  E --> F["Frontend Web UI Components packages/web/src/"]

  subclassDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/web/src/lib/api.generated.d.ts:1](), [packages/web/src/lib/api.generated.d.ts:6](), [packages/server/src/routes/api.ts:7](), [packages/server/src/scripts/generate-api-types.ts:10]()

---

# Page: Web/SSE Adapter and Event Bridge

# Web/SSE Adapter and Event Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/adapters/web.test.ts](packages/server/src/adapters/web.test.ts)
- [packages/server/src/adapters/web.ts](packages/server/src/adapters/web.ts)
- [packages/server/src/adapters/web/dashboard-event-poller.test.ts](packages/server/src/adapters/web/dashboard-event-poller.test.ts)
- [packages/server/src/adapters/web/dashboard-event-poller.ts](packages/server/src/adapters/web/dashboard-event-poller.ts)
- [packages/server/src/adapters/web/persistence.test.ts](packages/server/src/adapters/web/persistence.test.ts)
- [packages/server/src/adapters/web/persistence.ts](packages/server/src/adapters/web/persistence.ts)
- [packages/server/src/adapters/web/sse-writer.ts](packages/server/src/adapters/web/sse-writer.ts)
- [packages/server/src/adapters/web/transport.test.ts](packages/server/src/adapters/web/transport.test.ts)
- [packages/server/src/adapters/web/transport.ts](packages/server/src/adapters/web/transport.ts)
- [packages/server/src/adapters/web/workflow-bridge.test.ts](packages/server/src/adapters/web/workflow-bridge.test.ts)
- [packages/server/src/adapters/web/workflow-bridge.ts](packages/server/src/adapters/web/workflow-bridge.ts)
- [packages/server/src/chat-host/run-events.ts](packages/server/src/chat-host/run-events.ts)
- [packages/server/src/routes/api.artifacts.test.ts](packages/server/src/routes/api.artifacts.test.ts)
- [packages/server/src/routes/api.artifacts.ts](packages/server/src/routes/api.artifacts.ts)
- [packages/server/src/routes/api.codebases.ts](packages/server/src/routes/api.codebases.ts)
- [packages/server/src/routes/api.messages.ts](packages/server/src/routes/api.messages.ts)
- [packages/server/src/services/attention-router.integration.test.ts](packages/server/src/services/attention-router.integration.test.ts)
- [packages/server/src/services/web-push.ts](packages/server/src/services/web-push.ts)
- [packages/workflows/src/event-emitter.test.ts](packages/workflows/src/event-emitter.test.ts)
- [packages/workflows/src/event-emitter.ts](packages/workflows/src/event-emitter.ts)

</details>



## Purpose and Scope

The Web/SSE Adapter and Event Bridge system delivers real-time communication between the Archon workflow engine and the React-based frontend (`@archon/web`). It implements the `IPlatformAdapter` interface via a Hono-based server, leveraging **Server-Sent Events (SSE)** for streaming execution progress, DAG node transitions, tool calls, and AI responses. This leaf page documents `WebAdapter` transport and persistence mechanics, the `WorkflowEventBridge`, `WorkflowEventEmitter`, dashboard event polling, database notification listeners (`pg-notify`), and the `ConversationLockManager`.

Sources: [packages/server/src/adapters/web.ts:1-20](), [packages/server/src/adapters/web/transport.ts:1-15](), [packages/server/src/adapters/web/persistence.ts:1-15]()

---

## 1. WebAdapter Transport and Persistence

The `WebAdapter` class [packages/server/src/adapters/web.ts:21-41]() coordinates real-time delivery via `SSETransport` [packages/server/src/adapters/web/transport.ts:54-65]() and synchronizes chat history and metadata through `MessagePersistence` [packages/server/src/adapters/web/persistence.ts:38-43]().

### Component Architecture (Code Entity Mapping)

```mermaid
graph TB
    subgraph "WebAdapter Subsystem [@archon/server]"
        WebAdapter["WebAdapter<br/>packages/server/src/adapters/web.ts"]
        SSETransport["SSETransport<br/>packages/server/src/adapters/web/transport.ts"]
        MessagePersistence["MessagePersistence<br/>packages/server/src/adapters/web/persistence.ts"]
        WorkflowEventBridge["WorkflowEventBridge<br/>packages/server/src/adapters/web/workflow-bridge.ts"]
    end

    subgraph "Core and UI"
        OrchestratorAgent["OrchestratorAgent<br/>@archon/core"]
        ReactFrontend["React Frontend<br/>@archon/web"]
    end

    OrchestratorAgent -->|sendMessage| WebAdapter
    WebAdapter -->|registerStream| SSETransport
    WebAdapter -->|appendText| MessagePersistence
    WebAdapter -->|emitOutput| WorkflowEventBridge
    SSETransport -->|SSE Stream| ReactFrontend
```
Sources: [packages/server/src/adapters/web.ts:21-41](), [packages/server/src/adapters/web/transport.ts:54-65](), [packages/server/src/adapters/web/persistence.ts:38-43]()

### Transport and Reconnection
`SSETransport` manages active client streams (`SSEWriter`). Because clients frequently disconnect due to network interruptions or tab switching, the transport maintains an event buffer (TTL: 60 seconds, Max: 500 events) [packages/server/src/adapters/web/transport.ts:32-35](). When a client reconnects, missed events are automatically replayed [packages/server/src/adapters/web/transport.ts:96-120](). If no reconnection occurs within `RECONNECT_GRACE_MS` (5 seconds), cleanup routines fire [packages/server/src/adapters/web/transport.ts:18-19]().

### Message Persistence and Segmentation
`MessagePersistence` buffers assistant output and tool calls into segments before committing them to the database [packages/server/src/adapters/web/persistence.ts:38-102](). Segmentation rules ensure that tool calls and workflow status messages form independent message bubbles [packages/server/src/adapters/web/persistence.ts:75-92]().

| Method / Class | Responsibility | Source File |
| :--- | :--- | :--- |
| `WebAdapter` | Implements `IPlatformAdapter`, routing tool calls and text chunks. | [packages/server/src/adapters/web.ts:21-41]() |
| `SSETransport` | Manages SSE streams, buffering, client heartbeats, and grace periods. | [packages/server/src/adapters/web/transport.ts:54-65]() |
| `MessagePersistence` | Batches assistant segments, tool inputs/outputs, and flushes to DB. | [packages/server/src/adapters/web/persistence.ts:38-102]() |

Sources: [packages/server/src/adapters/web.ts:21-102](), [packages/server/src/adapters/web/transport.ts:54-133](), [packages/server/src/adapters/web/persistence.ts:38-102]()

---

## 2. Workflow-Bridge and WorkflowEventEmitter

The workflow engine executes independently of HTTP requests, emitting typed events via `WorkflowEventEmitter` [packages/workflows/src/event-emitter.ts:4-13](). The `WorkflowEventBridge` listens to these events and translates them into SSE payloads using `mapWorkflowEvent` [packages/server/src/adapters/web/workflow-bridge.ts:25-191]().

### Event Mapping Pipeline (Code Entity Mapping)

```mermaid
graph LR
    subgraph "Execution Space"
        WorkflowEventEmitter["WorkflowEventEmitter<br/>packages/workflows/src/event-emitter.ts"]
    end

    subgraph "Bridge Space"
        WorkflowEventBridge["WorkflowEventBridge<br/>packages/server/src/adapters/web/workflow-bridge.ts"]
        mapWorkflowEvent["mapWorkflowEvent()<br/>packages/server/src/adapters/web/workflow-bridge.ts"]
    end

    subgraph "Transport Space"
        SSETransport["SSETransport<br/>packages/server/src/adapters/web/transport.ts"]
        ReactFrontend["React Frontend<br/>@archon/web"]
    end

    WorkflowEventEmitter -->|WorkflowEmitterEvent| WorkflowEventBridge
    WorkflowEventBridge --> mapWorkflowEvent
    mapWorkflowEvent -->|JSON SSE Payload| SSETransport
    SSETransport -->|Server-Sent Events| ReactFrontend
```
Sources: [packages/workflows/src/event-emitter.ts:4-13](), [packages/server/src/adapters/web/workflow-bridge.ts:25-191](), [packages/server/src/adapters/web/transport.ts:54-65]()

### Key Event Transformations

| Workflow Emitter Event | SSE Event Type | Payload Attributes | Source |
| :--- | :--- | :--- | :--- |
| `workflow_started` / `workflow_completed` | `workflow_status` | `runId`, `workflowName`, `status`, `error` | [packages/server/src/adapters/web/workflow-bridge.ts:35-50]() |
| `node_started` / `node_completed` | `dag_node` | `nodeId`, `name`, `status`, `duration`, `reason` | [packages/server/src/adapters/web/workflow-bridge.ts:107-133]() |
| `loop_iteration_started` | `workflow_step` | `runId`, `nodeId`, `step`, `total`, `iteration` | [packages/server/src/adapters/web/workflow-bridge.ts:52-63]() |
| `provider_event` | `workflow_provider_event` | `runId`, `stepName`, `attemptId`, `event` | [packages/server/src/adapters/web/workflow-bridge.ts:145-148]() |
| `container_lifecycle` | `workflow_container_lifecycle` | `runId`, `phase`, `containerId` | [packages/server/src/adapters/web/workflow-bridge.ts:173-181]() |

Sources: [packages/workflows/src/event-emitter.ts:182-214](), [packages/server/src/adapters/web/workflow-bridge.ts:25-191]()

---

## 3. Dashboard Event Poller and pg-notify Listener

To keep Mission Control dashboards and multi-replica server deployments synchronized, Archon combines client-side event polling with database-level notification listeners.

### Dashboard Event Poller
The frontend and backend workers periodically reconcile run statuses. The frontend workflow store implements polling fallbacks that query workflow runs to catch terminal statuses if SSE connection drops occur [packages/web/src/experiments/console/lib/sse-endpoints.ts:1]().

### PostgreSQL pg-notify Integration
In clustered or multi-instance deployments, backend services use PostgreSQL's `LISTEN`/`NOTIFY` infrastructure (`pg-notify`) to broadcast workflow state changes across processes [packages/server/src/adapters/web/dashboard-event-poller.test.ts:1-46](). When an orchestrator node updates a run state or emits a workflow event, a notification payload is published, enabling sibling server instances to synchronize their in-memory emitter mappings and dispatch real-time events to connected clients.

Sources: [packages/web/src/experiments/console/lib/sse-endpoints.ts:1](), [packages/server/src/adapters/web/dashboard-event-poller.test.ts:1-46]()

---

## 4. ConversationLockManager and Request Concurrency

To prevent race conditions where concurrent user messages or background workflow steps modify conversation state simultaneously, the server uses concurrency locks.

### Concurrency Sequence

```mermaid
sequenceDiagram
    participant Client as "Web Frontend"
    participant API as "REST API Handler"
    participant Lock as "ConversationLockManager"
    participant Engine as "OrchestratorAgent"

    Client->>API: "POST /api/conversations/:id/message"
    API->>Lock: "acquireLock(conversationId)"
    alt Lock Available
        Lock-->>API: "Acquired"
        API->>Engine: "handleMessage()"
        Engine-->>API: "Response"
        API->>Lock: "releaseLock()"
        Lock-->>API: "Freed"
        API-->>Client: "202 Accepted"
    else Lock Busy
        Note over Lock: "Queues request until active turn settles"
        Lock-->>API: "Wait / Queue"
    end
```
Sources: [packages/server/src/adapters/web.ts:21-41]()

---

## 5. Frontend Integration (`useSSE` & `useWorkflowStore`)

The `@archon/web` package consumes adapter outputs through specialized hooks and stores.

### `useSSE` Hook
The `useSSE` hook establishes the EventSource connection and manages buffering to prevent UI stuttering during high-velocity token streaming [packages/web/src/experiments/console/lib/sse-endpoints.ts:1](). It guarantees that buffered text flushes before tool calls or state transitions occur.

Sources: [packages/web/src/experiments/console/lib/sse-endpoints.ts:1]()

---

# Page: GitHub and Forge Adapters

# GitHub and Forge Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/PRPs/issues/completed/issue-1168.md](.claude/PRPs/issues/completed/issue-1168.md)
- [Caddyfile.example](Caddyfile.example)
- [packages/adapters/src/community/chat/discord/adapter.test.ts](packages/adapters/src/community/chat/discord/adapter.test.ts)
- [packages/adapters/src/community/chat/discord/adapter.ts](packages/adapters/src/community/chat/discord/adapter.ts)
- [packages/adapters/src/community/forge/gitea/adapter.test.ts](packages/adapters/src/community/forge/gitea/adapter.test.ts)
- [packages/adapters/src/community/forge/gitea/adapter.ts](packages/adapters/src/community/forge/gitea/adapter.ts)
- [packages/adapters/src/community/forge/gitlab/adapter.test.ts](packages/adapters/src/community/forge/gitlab/adapter.test.ts)
- [packages/adapters/src/community/forge/gitlab/adapter.ts](packages/adapters/src/community/forge/gitlab/adapter.ts)
- [packages/adapters/src/community/forge/gitlab/auth.test.ts](packages/adapters/src/community/forge/gitlab/auth.test.ts)
- [packages/adapters/src/community/forge/gitlab/auth.ts](packages/adapters/src/community/forge/gitlab/auth.ts)
- [packages/adapters/src/community/forge/gitlab/index.ts](packages/adapters/src/community/forge/gitlab/index.ts)
- [packages/adapters/src/community/forge/gitlab/types.ts](packages/adapters/src/community/forge/gitlab/types.ts)
- [packages/adapters/src/forge/github/adapter.test.ts](packages/adapters/src/forge/github/adapter.test.ts)
- [packages/adapters/src/forge/github/adapter.ts](packages/adapters/src/forge/github/adapter.ts)
- [packages/adapters/src/forge/github/context.test.ts](packages/adapters/src/forge/github/context.test.ts)
- [packages/adapters/src/forge/github/types.ts](packages/adapters/src/forge/github/types.ts)
- [packages/adapters/src/forge/github/workflow-signal.integration.test.ts](packages/adapters/src/forge/github/workflow-signal.integration.test.ts)
- [packages/adapters/src/index.ts](packages/adapters/src/index.ts)
- [packages/cli/src/commands/workflow-codebase-resolution.integration.spec.ts](packages/cli/src/commands/workflow-codebase-resolution.integration.spec.ts)
- [packages/cli/src/commands/workflow-run-owned.ts](packages/cli/src/commands/workflow-run-owned.ts)
- [packages/cli/src/test-support/workflow-command-harness.ts](packages/cli/src/test-support/workflow-command-harness.ts)
- [packages/core/src/db/codebase-registration.integration.test.ts](packages/core/src/db/codebase-registration.integration.test.ts)
- [packages/core/src/db/codebases.test.ts](packages/core/src/db/codebases.test.ts)
- [packages/core/src/db/codebases.ts](packages/core/src/db/codebases.ts)
- [packages/core/src/github-auth/credential-helper-install.test.ts](packages/core/src/github-auth/credential-helper-install.test.ts)
- [packages/core/src/github-auth/credential-helper-install.ts](packages/core/src/github-auth/credential-helper-install.ts)
- [packages/core/src/github-auth/git-credential-archon.sh](packages/core/src/github-auth/git-credential-archon.sh)
- [packages/core/src/handlers/clone-security.integration.test.ts](packages/core/src/handlers/clone-security.integration.test.ts)
- [packages/core/src/handlers/clone.test.ts](packages/core/src/handlers/clone.test.ts)
- [packages/core/src/handlers/clone.ts](packages/core/src/handlers/clone.ts)
- [packages/core/src/handlers/forge-auth.ts](packages/core/src/handlers/forge-auth.ts)
- [packages/core/src/handlers/register-storage-collisions.integration.test.ts](packages/core/src/handlers/register-storage-collisions.integration.test.ts)
- [packages/core/src/services/codebase-checkout-resolver.ts](packages/core/src/services/codebase-checkout-resolver.ts)
- [packages/core/src/services/project-registration-identity.ts](packages/core/src/services/project-registration-identity.ts)
- [packages/core/src/utils/delivery-dedup.test.ts](packages/core/src/utils/delivery-dedup.test.ts)
- [packages/core/src/utils/delivery-dedup.ts](packages/core/src/utils/delivery-dedup.ts)
- [packages/core/src/workflows/file-host.test.ts](packages/core/src/workflows/file-host.test.ts)
- [packages/core/src/workflows/file-host.ts](packages/core/src/workflows/file-host.ts)
- [packages/core/src/workflows/host-store.ts](packages/core/src/workflows/host-store.ts)
- [packages/docs-web/src/content/docs/adapters/github-app-setup.md](packages/docs-web/src/content/docs/adapters/github-app-setup.md)
- [packages/docs-web/src/content/docs/deployment/cloud.md](packages/docs-web/src/content/docs/deployment/cloud.md)
- [packages/docs-web/src/content/docs/deployment/local.md](packages/docs-web/src/content/docs/deployment/local.md)
- [packages/docs-web/src/content/docs/deployment/reverse-proxy.md](packages/docs-web/src/content/docs/deployment/reverse-proxy.md)
- [packages/server/src/routes/webhooks.test.ts](packages/server/src/routes/webhooks.test.ts)
- [packages/server/src/routes/webhooks.ts](packages/server/src/routes/webhooks.ts)

</details>



Forge adapters bridge Archon's workflow engine with code hosting platforms. They enable Archon to act as a GitHub App or GitLab/Gitea bot, responding to issue comments, pull request reviews, check runs, and lifecycle events. Unlike chat adapters which often use polling or WebSockets, Forge adapters are primarily **webhook-driven** and handle complex repository context injection and event deduplication.

---

## 1. Overview and Interface

All forge adapters implement the `IPlatformAdapter` interface from `@archon/core` [packages/adapters/src/forge/github/adapter.ts:10-12](). They are responsible for:
1. **Webhook Ingestion**: Receiving HTTP POST payloads from platform webhooks via server endpoints [packages/server/src/routes/webhooks.ts:105-180](), verifying HMAC or token signatures, and routing them.
2. **Context Injection**: Extracting repository metadata (base branches, PR numbers, issue descriptions) to populate workflow variables.
3. **Authentication & Allowlists**: Verifying webhook tokens and enforcing user authorization lists (`parseAllowedUsers`) [packages/adapters/src/forge/github/adapter.ts:50-50]().
4. **Message Routing**: Detecting `@mentions` and routing messages to the `handleMessage` orchestrator pipeline [packages/adapters/src/forge/github/adapter.ts:15-18]().

### Forge Webhook Pipeline (Code Entity Space)
The following diagram links natural-language webhook operations to their concrete TypeScript code entities across server routes and adapters.

Title: Forge Webhook Pipeline Execution
```mermaid
graph TD
    subgraph "Server Route Layer"
        A["HTTP POST /webhooks/github"] --> B["registerGithubWebhookRoute() \n packages/server/src/routes/webhooks.ts"]
    end

    subgraph "Adapter Layer (@archon/adapters)"
        B -- "payload, signature, deliveryId" --> C["GitHubAdapter.handleWebhook() \n packages/adapters/src/forge/github/adapter.ts"]
        C --> D["DeliveryDeduplicator.dedup()"]
        D -- "Unique" --> E["Parse Event (Issue/PR/Note/CheckRun)"]
        E --> F{"isCheckRunCompletedEvent()?"}
        F -- "Yes" --> G["candidateMatchesPullRequest() \n signalWorkflowWait()"]
        F -- "No" --> H["handleMessage() \n @archon/core"]
    end
```

Sources: [packages/server/src/routes/webhooks.ts:105-133](), [packages/adapters/src/forge/github/adapter.ts:15-18]()

---

## 2. GitHub Adapter Implementation

The `GitHubAdapter` is the primary reference implementation for forge integrations. It utilizes `@octokit/rest` for API interactions [packages/adapters/src/forge/github/adapter.ts:7-7]() and incorporates robust delivery deduplication.

### Delivery Deduplication
Because webhooks can be redelivered by GitHub or duplicated via dual repo/App subscriptions, the adapter uses a `DeliveryDeduplicator` instance to drop repeat deliveries of the same logical event before hitting conversation locks [packages/adapters/src/forge/github/adapter.ts:175-180]().

### Context Injection (`github_context`)
When a message triggers a workflow, the adapter injects repository metadata into the `handleMessage` context:
- `repo_owner` and `repo_name`
- `issue_number` or `pr_number`
- `base_branch` and `head_branch`
- `sender_username`

Referenced via `$CONTEXT` or `$ISSUE_CONTEXT` during workflow execution [packages/docs-web/src/content/docs/reference/variables.md:29-31]().

### Implementation Summary
| Feature | Implementation Details |
| :--- | :--- |
| **Signature Verification** | Uses HMAC-SHA256 with `x-hub-signature-256` [packages/adapters/src/forge/github/adapter.ts:9-9](). |
| **Streaming Mode** | Always `'batch'` (comments post after the full response generation). |
| **Message Splitting** | Chunks messages at paragraph boundaries if they exceed 65,000 characters [packages/adapters/src/forge/github/adapter.ts:61-61](). |

Sources: [packages/adapters/src/forge/github/adapter.ts:5-180](), [packages/docs-web/src/content/docs/reference/variables.md:29-31]()

---

## 3. GitHub App Setup & Multi-Installation Routing

Teams sharing an Archon instance typically deploy the GitHub integration in **App mode** rather than using a shared Personal Access Token (PAT).

### App Mode Advantages
- **Bot Attribution**: Comments appear as `<slug>[bot]` with the official GitHub App badge.
- **Short-Lived Tokens**: Installation access tokens automatically rotate every hour.
- **Multi-Installation Routing**: Archon automatically resolves `owner/repo → installation_id` via `GET /repos/{owner}/{repo}/installation`.
- **Per-User Identity Linking**: When environment variables are configured, individual team members can link their personal GitHub accounts via CLI (`archon auth github`), Slack, or Web UI, causing actions to attribute to the human developer rather than the bot.

Sources: [packages/adapters/src/forge/github/adapter.ts:147-155]()

---

## 4. Workflow Signaling & Check-Run Integration

In addition to conversational interactions, the GitHub adapter processes `check_run` events to wake up paused workflow runs waiting on CI completion.

### Check-Run Signal Data Flow (Code Entity Space)
The following diagram details how completed check-run webhooks match against persisted workflow wait states.

Title: Check-Run Workflow Signaling Data Flow
```mermaid
graph TD
    subgraph "Webhook Ingestion"
        A["GitHub Webhook (Event: check_run, Action: completed)"] --> B["GitHubAdapter.handleWebhook() \n packages/adapters/src/forge/github/adapter.ts"]
    end

    subgraph "Signal Matching & Database"
        B --> C["isCheckRunCompletedEvent() \n packages/adapters/src/forge/github/types.ts"]
        C -- "True" --> D["listWorkflowEventSignalCandidates() \n packages/core/src/db/workflows.ts"]
        D --> E["candidateMatchesPullRequest() \n packages/adapters/src/forge/github/adapter.ts"]
        E -- "Matches repo & PR#" --> F["signalWorkflowWait() \n packages/core/src/db/workflows.ts"]
        F --> G["Resume Workflow Run \n table: workflow_runs"]
    end
```

Sources: [packages/adapters/src/forge/github/adapter.ts:44-53](), [packages/adapters/src/forge/github/adapter.ts:97-111]()

---

## 5. Community Forge Adapters (GitLab & Gitea)

Community forge adapters provide equivalent issue and merge-request bot capabilities for self-hosted or alternative code hosting platforms. They rely on shared credential resolution utilities like `resolveForgeAuth` in core clone handlers [packages/core/src/handlers/clone.ts:126-194]().

### GitLab Adapter
- **REST API v4**: Communicates via `fetch` calls injecting `PRIVATE-TOKEN` headers [packages/adapters/src/community/forge/gitlab/adapter.ts:165-182]().
- **Token Verification**: Validates webhook signatures securely using `verifyWebhookToken` against the `X-Gitlab-Token` header [packages/adapters/src/community/forge/gitlab/adapter.ts:38-38]().
- **Error Retry Policy**: Automatically retries transient network errors (timeouts, connection resets) with backoff logic [packages/adapters/src/community/forge/gitlab/adapter.ts:188-197]().

### Gitea Adapter
- **REST API v1**: Maps issue and PR comment operations through the `/issues/{index}/comments` endpoint [packages/adapters/src/community/forge/gitea/adapter.ts:185-186]().
- **Webhook Security**: Verifies HMAC signatures from request headers using `createHmac` and `timingSafeEqual` [packages/adapters/src/community/forge/gitea/adapter.ts:9-9]().
- **Whitelist Enforcement**: Parses `GITEA_ALLOWED_USERS` environment variables to restrict interactions [packages/adapters/src/community/forge/gitea/adapter.ts:86-91]().

Sources: [packages/core/src/handlers/clone.ts:126-194](), [packages/adapters/src/community/forge/gitlab/adapter.ts:38-197](), [packages/adapters/src/community/forge/gitea/adapter.ts:9-186]()

---

## 6. Clone Security, Allowlists, and Testing

Forge adapters enforce strict security boundaries when cloning and syncing repositories.

### Repository Clone Security & Allowlists
- **Safe Directory Registration**: Before performing git operations in shared environments, adapters register repositories using `addSafeDirectory` to prevent ownership warnings [packages/adapters/src/forge/github/adapter.ts:37-37]().
- **User Authorization**: Both GitHub and community forge adapters evaluate incoming event senders against configured allowlists (`GITLAB_ALLOWED_USERS`, `GITEA_ALLOWED_USERS`) to reject unauthorized triggers early [packages/adapters/src/community/forge/gitlab/adapter.ts:88-93](), [packages/adapters/src/community/forge/gitea/adapter.ts:86-91]().

### Testing and Mock Isolation
- **Process-Global Mocks**: Because Bun's `mock.module()` is process-global, forge adapter test suites run in isolated batches to prevent mock pollution [packages/adapters/src/community/forge/gitlab/adapter.test.ts:1-5]().
- **Lazy Logger Pattern**: All adapters employ a deferred `getLog()` pattern to allow unit test frameworks to intercept `createLogger` before initialization [packages/adapters/src/forge/github/adapter.ts:54-59](), [packages/adapters/src/community/forge/gitlab/adapter.ts:42-47](), [packages/adapters/src/community/forge/gitea/adapter.ts:43-48]().

Sources: [packages/adapters/src/forge/github/adapter.ts:37-37](), [packages/adapters/src/community/forge/gitlab/adapter.ts:88-93](), [packages/adapters/src/community/forge/gitea/adapter.ts:86-91](), [packages/adapters/src/community/forge/gitlab/adapter.test.ts:1-5](), [packages/adapters/src/forge/github/adapter.ts:54-59](), [packages/adapters/src/community/forge/gitlab/adapter.ts:42-47](), [packages/adapters/src/community/forge/gitea/adapter.ts:43-48]()

---

# Page: Chat Adapters (Slack, Telegram, Discord)

# Chat Adapters (Slack, Telegram, Discord)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/workflows/sdlc/.shared/forge-check.ts](.archon/workflows/sdlc/.shared/forge-check.ts)
- [packages/adapters/src/chat/telegram/adapter.test.ts](packages/adapters/src/chat/telegram/adapter.test.ts)
- [packages/adapters/src/chat/telegram/adapter.ts](packages/adapters/src/chat/telegram/adapter.ts)
- [packages/adapters/src/community/chat/discord/adapter.test.ts](packages/adapters/src/community/chat/discord/adapter.test.ts)
- [packages/adapters/src/community/chat/discord/adapter.ts](packages/adapters/src/community/chat/discord/adapter.ts)
- [packages/adapters/src/community/forge/gitea/adapter.test.ts](packages/adapters/src/community/forge/gitea/adapter.test.ts)
- [packages/adapters/src/community/forge/gitea/adapter.ts](packages/adapters/src/community/forge/gitea/adapter.ts)
- [packages/adapters/src/community/forge/gitlab/adapter.test.ts](packages/adapters/src/community/forge/gitlab/adapter.test.ts)
- [packages/adapters/src/community/forge/gitlab/adapter.ts](packages/adapters/src/community/forge/gitlab/adapter.ts)
- [packages/adapters/src/community/forge/gitlab/auth.test.ts](packages/adapters/src/community/forge/gitlab/auth.test.ts)
- [packages/adapters/src/community/forge/gitlab/auth.ts](packages/adapters/src/community/forge/gitlab/auth.ts)
- [packages/adapters/src/community/forge/gitlab/index.ts](packages/adapters/src/community/forge/gitlab/index.ts)
- [packages/adapters/src/community/forge/gitlab/types.ts](packages/adapters/src/community/forge/gitlab/types.ts)
- [packages/adapters/src/forge/checkout-ownership.integration.test.ts](packages/adapters/src/forge/checkout-ownership.integration.test.ts)
- [packages/adapters/src/forge/github/adapter.test.ts](packages/adapters/src/forge/github/adapter.test.ts)
- [packages/adapters/src/forge/github/adapter.ts](packages/adapters/src/forge/github/adapter.ts)
- [packages/adapters/src/forge/github/checkout-readiness.ts](packages/adapters/src/forge/github/checkout-readiness.ts)
- [packages/adapters/src/forge/github/context.test.ts](packages/adapters/src/forge/github/context.test.ts)
- [packages/adapters/src/forge/github/types.ts](packages/adapters/src/forge/github/types.ts)
- [packages/adapters/src/index.ts](packages/adapters/src/index.ts)
- [packages/core/src/utils/delivery-dedup.test.ts](packages/core/src/utils/delivery-dedup.test.ts)
- [packages/core/src/utils/delivery-dedup.ts](packages/core/src/utils/delivery-dedup.ts)
- [packages/docs-web/src/content/docs/adapters/community/discord.md](packages/docs-web/src/content/docs/adapters/community/discord.md)
- [packages/docs-web/src/content/docs/adapters/community/gitea.md](packages/docs-web/src/content/docs/adapters/community/gitea.md)
- [packages/docs-web/src/content/docs/adapters/community/gitlab.md](packages/docs-web/src/content/docs/adapters/community/gitlab.md)
- [packages/docs-web/src/content/docs/adapters/github.md](packages/docs-web/src/content/docs/adapters/github.md)
- [packages/docs-web/src/content/docs/adapters/index.md](packages/docs-web/src/content/docs/adapters/index.md)
- [packages/docs-web/src/content/docs/adapters/slack.md](packages/docs-web/src/content/docs/adapters/slack.md)
- [packages/docs-web/src/content/docs/adapters/telegram.md](packages/docs-web/src/content/docs/adapters/telegram.md)
- [packages/docs-web/src/content/docs/contributing/index.md](packages/docs-web/src/content/docs/contributing/index.md)
- [packages/docs-web/src/content/docs/contributing/new-developer-guide.md](packages/docs-web/src/content/docs/contributing/new-developer-guide.md)
- [packages/docs-web/src/content/docs/deployment/index.md](packages/docs-web/src/content/docs/deployment/index.md)
- [packages/docs-web/src/content/docs/guides/multi-repo-projects.md](packages/docs-web/src/content/docs/guides/multi-repo-projects.md)
- [packages/docs-web/src/content/docs/reference/index.md](packages/docs-web/src/content/docs/reference/index.md)
- [packages/docs-web/src/reverse-proxy.test.ts](packages/docs-web/src/reverse-proxy.test.ts)
- [packages/provider-contract/src/registration.ts](packages/provider-contract/src/registration.ts)
- [packages/providers/src/community/deprecation.ts](packages/providers/src/community/deprecation.ts)
- [packages/providers/src/index.ts](packages/providers/src/index.ts)
- [packages/providers/src/registry.test.ts](packages/providers/src/registry.test.ts)
- [packages/providers/src/registry.ts](packages/providers/src/registry.ts)

</details>



This page documents Archon's chat platform adapters (`SlackAdapter`, `TelegramAdapter`, and `DiscordAdapter`), which implement the `IPlatformAdapter` interface to bridge external communication channels with Archon's core orchestrator.

## Common Architecture and Message Lifecycle

All chat adapters follow a consistent lifecycle for ingesting messages, evaluating authorization whitelists, and delivering responses back to the user [packages/adapters/src/chat/telegram/adapter.ts:166-183]().

### Message Splitting and Chunking
Because AI outputs frequently exceed protocol character limits (e.g., 2,000 characters for Discord, 4,096 for Telegram [packages/adapters/src/chat/telegram/adapter.ts:22](), or 12,000 for Slack Blocks), adapters use the shared `splitIntoParagraphChunks` utility [packages/adapters/src/chat/telegram/adapter.ts:12]().
*   **Logic**: Splits text first on paragraph boundaries (`\n\n`). If a single paragraph exceeds the threshold, it falls back to line-break or character-level splitting.
*   **Footer Annotation**: Adapters annotate multi-part messages with part indicators where necessary to preserve context.

### Streaming vs. Batch Modes
Adapters accept a streaming configuration mode via environment variables (`SLACK_STREAMING_MODE`, `TELEGRAM_STREAMING_MODE`, `DISCORD_STREAMING_MODE`) [packages/adapters/src/chat/telegram/adapter.ts:35-38]():
1.  **Stream**: Updates the message dynamically as tokens or tool outputs stream in.
2.  **Batch**: Buffers the response until a terminal state or block completion occurs before sending a consolidated reply.

### Data Flow: Platform to Code Entity
The following diagram bridges natural language space to code entity space for incoming chat messages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserInChatPlatform"]
        Raw["InboundPayloadJSON"]
    end

    subgraph "CodeEntitySpace"
        Adapter["TelegramAdapter / SlackAdapter / DiscordAdapter"]
        Auth["isUserAuthorized()"]
        Mention["stripBotMention()"]
        Conv["getConversationId()"]
    end

    subgraph "CoreOrchestration"
        Handler["handleMessage()"]
    end

    User -->|"Sends message"| Raw
    Raw --> Adapter
    Adapter --> Auth
    Auth -->|"Authorized"| Mention
    Mention --> Conv
    Conv -->|"Normalized metadata"| Handler
```
Sources: [packages/adapters/src/chat/telegram/adapter.ts:166-183]()

---

## Slack Adapter and Workflow Bridge

The Slack adapter leverages the `@slack/bolt` SDK in **Socket Mode**, allowing secure bidirectional streaming without public webhook ingress points.

### Key Implementation Details
*   **Bolt App Integration**: Uses `App` from `@slack/bolt` configured with a bot token (`xoxb-`) and an app token (`xapp-`).
*   **Threading**: Maps conversations to thread timestamps. `getConversationId` extracts `channel:thread_ts` (or falls back to `channel:ts`), ensuring multi-turn interactions stay isolated within the same Slack thread.
*   **Block Kit UI**: Renders rich UI components using Block Kit layouts.
*   **`SlackWorkflowBridge`**: Subscribes to workflow event emitters (`WorkflowEventEmitter`) to reflect execution progress in-thread.
    *   **Status Updates**: Uses a leading-edge debounce timer to coalesce rapid DAG node transitions into single `chat.update` calls.
    *   **Interactive Controls**: Injects **Approve**, **Reject**, and **Cancel** buttons directly into Slack message blocks. Button clicks trigger stateless action handlers that call `workflowOperations`.

### Data Flow: Slack Natural Language to Bridge Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SlackUser["SlackUserClickOrMention"]
        BoltEvent["SocketModePayload"]
    end

    subgraph "CodeEntitySpace"
        Bridge["SlackWorkflowBridge"]
        ActionHandler["registerActionHandlers()"]
        Emitter["WorkflowEventEmitter"]
        Blocks["buildApprovalBlocks()"]
    end

    subgraph "CoreOperations"
        WorkflowOps["workflowOperations.respondToWorkflow()"]
    end

    SlackUser --> BoltEvent
    BoltEvent --> Bridge
    Bridge --> Emitter
    Emitter -->|"WorkflowEmitterEvent"| Bridge
    Bridge --> Blocks
    Blocks --> ActionHandler
    ActionHandler --> WorkflowOps
```
Sources: [packages/adapters/src/chat/telegram/adapter.ts:1-263]()

---

## Telegram Adapter

The Telegram adapter uses the `grammY` bot framework and supports long-polling [packages/adapters/src/chat/telegram/adapter.ts:37-38]().

### Technical Specifications
*   **MarkdownV2 Formatting**: Translates standard Markdown into Telegram's strict `MarkdownV2` syntax using a dedicated formatting helper [packages/adapters/src/chat/telegram/adapter.ts:93-95]().
*   **Plain-Text Fallback**: If Telegram rejects a message due to formatting errors, the adapter catches the exception, strips markdown markers via `stripMarkdown()`, and resends as plain text [packages/adapters/src/chat/telegram/adapter.ts:97-100]().
*   **Conflict Recovery**: On startup, handles `409 Conflict` errors gracefully by retrying polling initialization when an older bot instance is still connected [packages/adapters/src/chat/telegram/adapter.ts:174-179]().

```mermaid
graph TD
    subgraph "TelegramAdapter"
        Send["sendMessage()"]
        Format["convertToTelegramMarkdown()"]
        Post["bot.api.sendMessage()"]
        Fallback["stripMarkdown()"]
    end

    Send --> Format
    Format -->|"MarkdownV2"| Post
    Post -.->|"Bad Request"| Fallback
    Fallback -->|"Plain Text"| Post
```
Sources: [packages/adapters/src/chat/telegram/adapter.ts:63-115]()

---

## Discord Adapter (Community)

Contributed as a community adapter, the Discord integration relies on `discord.js` v14 to connect via WebSocket gateway intents.

### Key Implementation Details
*   **Intent Requirements**: Requires explicit enablement of privileged gateway intents (`Guilds`, `GuildMessages`, `MessageContent`, `DirectMessages`).
*   **Thread Management**: Automatically creates or joins threads on incoming messages to maintain conversation context without cluttering public guild channels.
*   **Deduplication & Mentions**: Checks bot mention requirements in guild channels while allowing unconstrained DMs.

Sources: [packages/adapters/src/community/chat/discord/adapter.ts:1-218]()

---

## Authentication and Security Whitelists

To prevent unauthorized token consumption, all chat adapters enforce user ID whitelisting before forwarding payloads to the orchestrator [packages/adapters/src/chat/telegram/adapter.ts:42-44]().

| Platform | Whitelist Environment Variable | Authorization Helper |
| :--- | :--- | :--- |
| **Slack** | `SLACK_ALLOWED_USER_IDS` | `isSlackUserAuthorized` |
| **Telegram** | `TELEGRAM_ALLOWED_USER_IDS` / `TELEGRAM_ALLOWED_USERS` | `isUserAuthorized` [packages/adapters/src/chat/telegram/adapter.ts:10-10]() |
| **Discord** | `DISCORD_ALLOWED_USER_IDS` | `isDiscordUserAuthorized` |

If a sender's user ID is missing from the configured whitelist, the adapter performs a silent rejection, logs an anonymized security notice, and drops the event.

Sources: [packages/adapters/src/chat/telegram/adapter.ts:42-49]()

---

# Page: Forge Plugin Protocol (@archon/forge)

# Forge Plugin Protocol (@archon/forge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/adapters/src/forge/github/api.ts](packages/adapters/src/forge/github/api.ts)
- [packages/adapters/src/forge/github/lifecycle.test.ts](packages/adapters/src/forge/github/lifecycle.test.ts)
- [packages/adapters/src/forge/github/operations.test.ts](packages/adapters/src/forge/github/operations.test.ts)
- [packages/adapters/src/forge/github/pull-requests.ts](packages/adapters/src/forge/github/pull-requests.ts)
- [packages/cli/src/commands/inspect-chat-plugin.integration.test.ts](packages/cli/src/commands/inspect-chat-plugin.integration.test.ts)
- [packages/cli/src/commands/plugin-chat.test.ts](packages/cli/src/commands/plugin-chat.test.ts)
- [packages/cli/src/commands/plugin-pack.test.ts](packages/cli/src/commands/plugin-pack.test.ts)
- [packages/cli/src/commands/plugin.test.ts](packages/cli/src/commands/plugin.test.ts)
- [packages/cli/src/commands/plugin.ts](packages/cli/src/commands/plugin.ts)
- [packages/core/src/providers/inspect-provider-plugin.test.ts](packages/core/src/providers/inspect-provider-plugin.test.ts)
- [packages/docs-web/src/content/docs/reference/forge.md](packages/docs-web/src/content/docs/reference/forge.md)
- [packages/docs-web/src/data/plugins.test.ts](packages/docs-web/src/data/plugins.test.ts)
- [packages/docs-web/src/pages/plugins/[...id].astro](packages/docs-web/src/pages/plugins/[...id].astro)
- [packages/forge/src/discovery-inspection.test.ts](packages/forge/src/discovery-inspection.test.ts)
- [packages/forge/src/discovery.test.ts](packages/forge/src/discovery.test.ts)
- [packages/forge/src/discovery.ts](packages/forge/src/discovery.ts)
- [packages/forge/src/dispatch.test.ts](packages/forge/src/dispatch.test.ts)
- [packages/forge/src/dispatch.ts](packages/forge/src/dispatch.ts)
- [packages/forge/src/fixtures/discovery-plugin.ts](packages/forge/src/fixtures/discovery-plugin.ts)
- [packages/forge/src/fixtures/test-plugin.ts](packages/forge/src/fixtures/test-plugin.ts)
- [packages/forge/src/identity.ts](packages/forge/src/identity.ts)
- [packages/forge/src/index.ts](packages/forge/src/index.ts)
- [packages/forge/src/outbound-conformance.ts](packages/forge/src/outbound-conformance.ts)
- [packages/forge/src/remote-url.ts](packages/forge/src/remote-url.ts)
- [packages/forge/src/response-match.test.ts](packages/forge/src/response-match.test.ts)
- [packages/forge/src/response-match.ts](packages/forge/src/response-match.ts)
- [packages/forge/src/workitems.test.ts](packages/forge/src/workitems.test.ts)
- [packages/git/src/workspace-sync.test.ts](packages/git/src/workspace-sync.test.ts)
- [packages/paths/src/fixtures/zombie-process-group.c](packages/paths/src/fixtures/zombie-process-group.c)
- [packages/paths/src/logger.test.ts](packages/paths/src/logger.test.ts)
- [packages/paths/src/plugin-process.test.ts](packages/paths/src/plugin-process.test.ts)
- [packages/paths/src/plugin-process.ts](packages/paths/src/plugin-process.ts)
- [packages/paths/src/process-owner.test.ts](packages/paths/src/process-owner.test.ts)
- [packages/paths/src/process-owner.ts](packages/paths/src/process-owner.ts)
- [packages/paths/src/windows-process-identity.test.ts](packages/paths/src/windows-process-identity.test.ts)
- [packages/paths/src/windows-process-identity.ts](packages/paths/src/windows-process-identity.ts)
- [packages/plugin-manifest/src/index.test.ts](packages/plugin-manifest/src/index.test.ts)
- [packages/plugin-manifest/src/index.ts](packages/plugin-manifest/src/index.ts)
- [packages/workflows/src/utils/idle-timeout.test.ts](packages/workflows/src/utils/idle-timeout.test.ts)
- [packages/workflows/src/utils/idle-timeout.ts](packages/workflows/src/utils/idle-timeout.ts)
- [scripts/check-package-edges.ts](scripts/check-package-edges.ts)
- [scripts/mock-module-baseline.json](scripts/mock-module-baseline.json)

</details>



The `@archon/forge` package defines the protocol, discovery mechanisms, and execution architecture for Archon to interact with external forge plugins [packages/docs-web/src/content/docs/reference/forge.md:1-3](). These plugins extend Archon's capabilities to integrate with code hosting platforms (such as GitHub, GitLab, or Gitea) independently of the engine core or local git adapter [packages/docs-web/src/content/docs/reference/forge.md:10-14](). This page details plugin discovery and lifecycle, process spawning and termination, dispatch operations and request routing, package layering conformance, event bindings, and the bundled `forge-github` plugin binary [packages/docs-web/src/content/docs/reference/forge.md:1-3]().

Sources:
- [packages/docs-web/src/content/docs/reference/forge.md:1-14]()
- [scripts/check-package-edges.ts:46-46]()

## 1. Plugin Discovery and Lifecycle

Archon discovers forge plugins by scanning configured directories and the designated plugins directory under `ARCHON_HOME` using `discoverPlugins` defined in [packages/forge/src/discovery.ts:200-206](). Executables are identified via the `executableName` helper matching `archon-forge-<name>` patterns [packages/forge/src/discovery.ts:62-67]().

Once a candidate executable is located and verified for execution permissions, Archon performs a metadata handshake by spawning the plugin process with the `metadata` argument [packages/forge/src/discovery.ts:167-171](). The returned JSON is validated against `pluginMetadataSchema` to ensure protocol version compatibility (`protocol: 1`) and name matching [packages/forge/src/discovery.ts:184-196]().

The package lifecycle is managed via CLI commands such as `archon plugin add`, `archon plugin list`, `archon plugin update`, and `archon plugin remove` [packages/docs-web/src/content/docs/reference/forge.md:31-37](), implemented in [packages/cli/src/commands/plugin.ts:26-74](). Plugin references are parsed using `parsePluginRef`, validating repository paths and tags [packages/cli/src/commands/plugin.ts:50]().

**Diagram: Plugin Discovery to Code Execution Space**
```mermaid
graph TD
    A["UserCommand:archonPluginAdd"] --> B["parsePluginRef(target)"];
    B --> C["ResolvedBinarySource"];
    C --> D["installPlugin(ref, mode, env)"];
    D --> E["discoverPlugins(options)"];
    E --> F["scanDirectory(directory, source)"];
    F --> G["runPluginProcess(candidate, [metadata])"];
    G --> H["pluginMetadataSchema.safeParse(raw)"];

    style A fill:#fff,stroke:#333,stroke-width:2px;
    style B fill:#fff,stroke:#333,stroke-width:2px;
    style C fill:#fff,stroke:#333,stroke-width:2px;
    style D fill:#fff,stroke:#333,stroke-width:2px;
    style E fill:#fff,stroke:#333,stroke-width:2px;
    style F fill:#fff,stroke:#333,stroke-width:2px;
    style G fill:#fff,stroke:#333,stroke-width:2px;
    style H fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- [packages/cli/src/commands/plugin.ts:26-74]()
- [packages/forge/src/discovery.ts:62-67]()
- [packages/forge/src/discovery.ts:167-196]()
- [packages/forge/src/discovery.ts:200-206]()

## 2. Plugin-Process Spawning and CLI Surface

Forge operations load only when a caller invokes `archon forge` [packages/docs-web/src/content/docs/reference/forge.md:10-11](). Local workflows and SDK execution do not discover plugins or require forge credentials [packages/docs-web/src/content/docs/reference/forge.md:10-11]().

Process spawning and management utilities are housed in [packages/paths/src/plugin-process.ts:1-184](). The host validates that plugin commands use absolute executable paths via `validateCommand` [packages/paths/src/plugin-process.ts:58-66](). Process cleanup and tree termination across platforms are managed by `terminateTree`, which handles POSIX process groups and Windows process trees via `terminateWindowsTree` and `runTaskkill` [packages/paths/src/plugin-process.ts:86-184](). Liveness and process group inspection helpers (`inspectProcessGroups`, `confirmProcessGroupsGone`) ensure dangling background processes are reaped [packages/paths/src/plugin-process.ts:23-56]().

The CLI surface supports explicit subcommands passing JSON request payloads via `--data` or `--data-file` [packages/docs-web/src/content/docs/reference/forge.md:46-67](). Sensitive authored content (such as pull-request bodies or review comments) must be supplied via `--data-file` to prevent leaking secrets into process argument lists [packages/docs-web/src/content/docs/reference/forge.md:79-79]().

**Diagram: Forge Subprocess Invocation Flow**
```mermaid
graph TD
    A["CLIInvoke:archonForgeCmd"] --> B["dispatchForge(input, options)"];
    B --> C["runPluginProcess(candidate, args, opts)"];
    C --> D["validateCommand(command)"];
    D --> E["ChildProcessSpawn"];
    E --> F{"ExitCodeCheck"};
    F -- "Exit 0" --> G["SuccessResponseJson"];
    F -- "Exit 1/Error" --> H["ErrorResponseHandling"];

    style A fill:#fff,stroke:#333,stroke-width:2px;
    style B fill:#fff,stroke:#333,stroke-width:2px;
    style C fill:#fff,stroke:#333,stroke-width:2px;
    style D fill:#fff,stroke:#333,stroke-width:2px;
    style E fill:#fff,stroke:#333,stroke-width:2px;
    style F fill:#fff,stroke:#333,stroke-width:2px;
    style G fill:#fff,stroke:#333,stroke-width:2px;
    style H fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- [packages/docs-web/src/content/docs/reference/forge.md:10-11]()
- [packages/docs-web/src/content/docs/reference/forge.md:46-67]()
- [packages/docs-web/src/content/docs/reference/forge.md:79-79]()
- [packages/paths/src/plugin-process.ts:58-184]()

## 3. Dispatch and Operations

The core dispatch logic is implemented in [packages/forge/src/dispatch.ts:168-381]() via `dispatchForge` [packages/forge/src/dispatch.ts:168-179](). Requests are validated against `forgeRequestSchema` [packages/forge/src/dispatch.ts:173]().

1. **Host Resolution**: The target host is extracted from remotes or repository configurations (`remoteHost`, `requestRepo`, `selectHost`) [packages/forge/src/dispatch.ts:66-110]().
2. **Plugin Matching**: Discovered plugins are queried from the discovery map (`discovery.byHost.get`) [packages/forge/src/dispatch.ts:203]().
3. **Credential Selection**: Credentials are dynamically selected via `selectCredential` [packages/forge/src/dispatch.ts:24]().
4. **Execution**: The plugin process runs via `runPluginProcess`, returning a structured `ForgeResponse` and `ForgeOperationAudit` [packages/forge/src/dispatch.ts:29-35]() wrapped in a `ForgeDispatchResult`.

Operations include `resolve`, `checks`, `workitem.view`, `pr.view`, `workitem.create`, `pr.create`, and comment/label modifications [packages/docs-web/src/content/docs/reference/forge.md:46-71](). Specifically, `pr.view` accepts number selectors or head selectors, resolving open pull requests and handling multiple matches as conflicts [packages/docs-web/src/content/docs/reference/forge.md:77-78]().

Sources:
- [packages/docs-web/src/content/docs/reference/forge.md:46-78]()
- [packages/forge/src/dispatch.ts:24-35]()
- [packages/forge/src/dispatch.ts:66-110]()
- [packages/forge/src/dispatch.ts:168-203]()

## 4. Capabilities and Conformance Checks

The `@archon/forge` package adheres to strict package layering rules defined in [scripts/check-package-edges.ts:46](). Specifically, the `forge` package runtime dependencies are strictly restricted to `paths`:

```typescript
forge: { runtime: ['paths'] }
```[scripts/check-package-edges.ts:46-46]()

This ensures that outbound forge logic remains lightweight, testable, and completely decoupled from heavy orchestrator or server dependencies. Conformance checks (such as `runForgeReadConformance` in [packages/forge/src/outbound-conformance.ts]()) verify that plugin responses match expected structures and handle read/write states consistently.

Sources:
- [packages/forge/src/outbound-conformance.ts:1-1]()
- [scripts/check-package-edges.ts:46-46]()

## 5. Event Bindings and Write Reporting

Mutation requests (`isMutationRequest(request)`) carry explicit mutation metadata tracking operations, targets, and outcomes (`applied`, `refused`, `outcome_unknown`) [packages/forge/src/dispatch.ts:7-9](). 

When host credentials are resolved during a dispatch operation, the `credentialSource` metadata is injected into the response envelope to aid diagnostics without exposing secret tokens [packages/forge/src/dispatch.ts:34](). Error responses are normalized via `errorResponse` to ensure consistent failure auditing [packages/forge/src/dispatch.ts:44-64]().

Sources:
- [packages/forge/src/dispatch.ts:7-9]()
- [packages/forge/src/dispatch.ts:34-34]()
- [packages/forge/src/dispatch.ts:44-64]()

## 6. Plugin Configuration and Bundled `forge-github` Binary

GitHub is implemented as an optional, independently executable plugin located under `packages/adapters/src/forge/github` [packages/docs-web/src/content/docs/reference/forge.md:12-14](). Its entry point imports the public forge contract and vendor code independently of Archon's engine [packages/docs-web/src/content/docs/reference/forge.md:12-14]().

Each release publishes the plugin as a native executable. Installation via `archon plugin add coleam00/Archon/plugins/forge-github` performs the following steps [packages/docs-web/src/content/docs/reference/forge.md:16-26]():
- Resolves the release tag to a commit via `git ls-remote` and reads `plugins/forge-github/archon-plugin.json` [packages/docs-web/src/content/docs/reference/forge.md:24]().
- Downloads the matching OS/arch binary and verifies it against `checksums.txt` [packages/docs-web/src/content/docs/reference/forge.md:25]().
- Writes the executable to `ARCHON_HOME/plugins/` and records an installation receipt under `ARCHON_HOME/plugins/installed/` [packages/docs-web/src/content/docs/reference/forge.md:26]().

Sources:
- [packages/docs-web/src/content/docs/reference/forge.md:12-26]()

---

# Page: Chat Plugin Protocol (@archon/chat-contract)

# Chat Plugin Protocol (@archon/chat-contract)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/chat-contract/package.json](packages/chat-contract/package.json)
- [packages/chat-slack/package.json](packages/chat-slack/package.json)
- [packages/cli/src/commands/plugin-binary.ts](packages/cli/src/commands/plugin-binary.ts)
- [packages/cli/src/commands/plugin-install.ts](packages/cli/src/commands/plugin-install.ts)
- [packages/cli/src/commands/provider-upgrade.test.ts](packages/cli/src/commands/provider-upgrade.test.ts)
- [packages/cli/src/commands/workflow-protocol-receipt.test.ts](packages/cli/src/commands/workflow-protocol-receipt.test.ts)
- [packages/plugin-manifest/src/store-binary.test.ts](packages/plugin-manifest/src/store-binary.test.ts)
- [packages/plugin-manifest/src/store.test.ts](packages/plugin-manifest/src/store.test.ts)
- [packages/plugin-manifest/src/store.ts](packages/plugin-manifest/src/store.ts)
- [packages/server/src/adapters/web.test.ts](packages/server/src/adapters/web.test.ts)
- [packages/server/src/adapters/web/dashboard-event-poller.test.ts](packages/server/src/adapters/web/dashboard-event-poller.test.ts)
- [packages/server/src/adapters/web/dashboard-event-poller.ts](packages/server/src/adapters/web/dashboard-event-poller.ts)
- [packages/server/src/adapters/web/workflow-bridge.test.ts](packages/server/src/adapters/web/workflow-bridge.test.ts)
- [packages/server/src/adapters/web/workflow-bridge.ts](packages/server/src/adapters/web/workflow-bridge.ts)
- [packages/server/src/chat-host/run-events.ts](packages/server/src/chat-host/run-events.ts)
- [packages/server/src/routes/api.artifacts.test.ts](packages/server/src/routes/api.artifacts.test.ts)
- [packages/server/src/routes/api.artifacts.ts](packages/server/src/routes/api.artifacts.ts)
- [packages/server/src/routes/api.codebases.ts](packages/server/src/routes/api.codebases.ts)
- [packages/server/src/services/attention-router.integration.test.ts](packages/server/src/services/attention-router.integration.test.ts)
- [packages/server/src/services/web-push.ts](packages/server/src/services/web-push.ts)
- [packages/workflows/src/event-emitter.test.ts](packages/workflows/src/event-emitter.test.ts)
- [packages/workflows/src/event-emitter.ts](packages/workflows/src/event-emitter.ts)

</details>



The `@archon/chat-contract` package and its companion implementations define Archon's out-of-process chat plugin protocol. This architecture decouples chat platform integrations (such as Slack, Telegram, or Discord) from the core engine process. Chat plugins operate as independent child processes communicating over structured JSON-RPC or byte streams, utilizing workflow bridges to translate event streams into platform-specific interactive elements, reactions, and thread updates.

---

## 1. Descriptors, Wire Schemas, and Plugin Manifests

Chat plugins declare their capabilities, supported command routes, and metadata through a strict JSON manifest and protocol descriptor. Unlike built-in platform adapters, out-of-process chat plugins are packaged as distribution assets containing an executable binary and a plugin descriptor.

The protocol schema and exports are managed via `packages/chat-contract/package.json`, exposing descriptor validators and wire protocol definitions `[packages/chat-contract/package.json:1-11]()`. The host validates these descriptors upon installation through plugin scanning utilities `[packages/plugin-manifest/src/store.ts:82-86]()`.

```mermaid
graph TD
    A["ArchonHostCore"] -->|"Spawns Process"| B["ChatPluginExecutable"]
    B -->|"Returns Descriptor"| C["scanReceipts(pluginsDir)"]
    C -->|"Validates Schema"| D["PluginReceipt"]

    subsource[Sources]
    style subsource fill:none,stroke:none
```
*Sources: `packages/chat-contract/package.json:1-11`, `packages/plugin-manifest/src/store.ts:82-86`*

---

## 2. Run-Events, Run-Actions, and Attention-Notices

The protocol standardizes the exchange of three primary message classes between the core engine and the chat plugin:
1. **Run-Events**: Asynchronous lifecycle signals (`workflow_started`, `node_started`, `node_suspended`, `node_completed`) emitted by the workflow event emitter `[packages/workflows/src/event-emitter.ts:30-195]()`.
2. **Run-Actions**: Interactive user inputs originating from chat UI widgets routed back to workflow execution handlers.
3. **Attention-Notices**: Escalations when a workflow run halts awaiting human intervention or capacity, triggering chat notifications with inline actions.

Events flow from the workflow engine through `WorkflowEventEmitter` and are mapped via transformation functions like `mapWorkflowEvent` `[packages/server/src/adapters/web/workflow-bridge.ts:29-163]()`.

```mermaid
graph TD
    A["WorkflowEventEmitter"] -->|"Dispatches WorkflowEmitterEvent"| B["mapWorkflowEvent()"]
    B -->|"Projects Payload"| C["WorkflowStatusSsePayload"]
    C -->|"Delivers Event"| D["WorkflowEventBridge"]
    D -->|"Updates Run State"| E["WorkflowDatabase"]

    subsource[Sources]
    style subsource fill:none,stroke:none
```
*Sources: `packages/workflows/src/event-emitter.ts:30-195`, `packages/server/src/adapters/web/workflow-bridge.ts:29-163`*

---

## 3. Serve/Connect Helpers and Conformance Suite

The chat contract supplies duplex transport helpers operating over standard input/output streams. The package defines explicit script entrypoints and test groups in its configuration `[packages/chat-contract/package.json:12-29]()`. 

The protocol layer handles:
- **Process Lifecycle Management**: Spawning, signal propagation, graceful shutdown, and timeout handling for unresponsive plugin binaries.
- **Credential & Output Reduration**: Stripping environment tokens and withholding unverified stderr excerpts to prevent credential leaks across process boundaries.
- **Conformance Testing**: Automated test suites verifying that a chat plugin correctly translates wire events, respects strict schema boundaries, and handles abnormal disconnects cleanly.

```
Sources: `packages/chat-contract/package.json:12-29`
```

---

## 4. Slack Plugin Implementation (`@archon/chat-slack`) & Binary

The in-repository implementation `@archon/chat-slack` (published under `packages/chat-slack`) serves as the reference implementation of the chat plugin contract using Slack Bolt and Socket Mode `[packages/chat-slack/package.json:1-15]()`.

The package defines conformance test scripts such as `test:conformance` pointing to validation harnesses `[packages/chat-slack/package.json:9-10]()`. It subscribes to engine events, maintains debounced message edit queues to respect Slack API rate limits, and maps workflow outcomes to block kit elements.

```mermaid
graph TD
    A["SlackAdapter"] -->|"Socket Mode Event"| B["WorkflowEventEmitter"]
    B -->|"Fires Emitter Event"| C["WorkflowEventBridge"]
    C -->|"Invokes Operations"| D["SqlWorkflowOperationsHost"]
    D -->|"Persists State"| E["WorkflowDatabase"]

    subsource[Sources]
    style subsource fill:none,stroke:none
```
*Sources: `packages/chat-slack/package.json:1-15`, `packages/workflows/src/event-emitter.ts:224-235`, `packages/server/src/adapters/web/workflow-bridge.ts:29-45`*

---

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/web/src/experiments/console/ConsoleApp.tsx](packages/web/src/experiments/console/ConsoleApp.tsx)
- [packages/web/src/experiments/console/README.md](packages/web/src/experiments/console/README.md)
- [packages/web/src/experiments/console/lib/sse.ts](packages/web/src/experiments/console/lib/sse.ts)
- [packages/web/src/experiments/console/routes/SettingsPage.tsx](packages/web/src/experiments/console/routes/SettingsPage.tsx)
- [packages/web/src/experiments/console/skills/github.test.ts](packages/web/src/experiments/console/skills/github.test.ts)
- [packages/web/src/experiments/console/skills/github.ts](packages/web/src/experiments/console/skills/github.ts)
- [packages/web/src/experiments/console/skills/index.ts](packages/web/src/experiments/console/skills/index.ts)
- [packages/web/src/experiments/console/store/cache.test.ts](packages/web/src/experiments/console/store/cache.test.ts)
- [packages/web/src/experiments/console/store/cache.ts](packages/web/src/experiments/console/store/cache.ts)
- [packages/web/src/experiments/console/store/keys.ts](packages/web/src/experiments/console/store/keys.ts)

</details>



## Purpose and Scope

The Web Frontend (`@archon/web`) is a modern React application built with Vite that provides a visual interface for interacting with the Archon workflow engine. It serves as the primary "Mission Control" for managing AI agents, monitoring workflow executions, and visually authoring new automation DAGs [packages/web/src/experiments/console/README.md:1-17]().

The application is structured around a central navigation layout providing access to the Chat interface, Execution Dashboard, Workflow Library, and System Settings [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-18]() [packages/web/src/experiments/console/ConsoleApp.tsx:22-149](). It uses a reactive caching architecture combined with Server-Sent Events (SSE) for real-time streaming of logs and messages [packages/web/src/experiments/console/lib/sse.ts:1-12]() [packages/web/src/experiments/console/store/cache.ts:1-20]().

As a parent page, this section provides a high-level overview of the frontend architecture, routing, and state management. For deep technical details, refer to the child pages linked below.

Sources: [packages/web/src/experiments/console/README.md:1-17](), [packages/web/src/experiments/console/ConsoleApp.tsx:22-149](), [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-18](), [packages/web/src/experiments/console/lib/sse.ts:1-12](), [packages/web/src/experiments/console/store/cache.ts:1-20]()

---

## Technical Stack and Architecture

The frontend is a Single Page Application (SPA) leveraging a robust ecosystem of libraries:

| Category | Library/Tool | Role |
|----------|--------------|------|
| **Framework** | React 19 | Component-based UI library |
| **Routing** | React Router 7 | Client-side navigation and URL state [packages/web/src/experiments/console/ConsoleApp.tsx:2-2](). |
| **State Management** | Custom Cache & Zustand | Server-state caching (`store/cache.ts`) and global UI state [packages/web/src/experiments/console/README.md:20-21]() [packages/web/src/experiments/console/store/cache.ts:1-20](). |
| **Styling** | Tailwind CSS v4 | Utility-first styling via `theme.css` [packages/web/src/experiments/console/ConsoleApp.tsx:20-20](). |
| **Components** | Radix UI + Lucide | Accessible primitives and iconography |
| **Workflow Visualization** | @xyflow/react | ReactFlow integration for DAG rendering and node inspection |

### Project Structure

The codebase is organized under `packages/web/src/`:
- `components/`: Reusable UI primitives and feature-specific settings panels [packages/web/src/experiments/console/routes/SettingsPage.tsx:2-8]().
- `lib/`: API clients, SSE stream handlers, and utility functions [packages/web/src/experiments/console/lib/sse.ts:1-24]().
- `routes/`: Top-level page components mapped to application routes [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-18]().
- `experiments/console/`: The experimental Console UI encompassing routes, skills, and store cache keys (`store/keys.ts`) [packages/web/src/experiments/console/store/keys.ts:1-40]() [packages/web/src/experiments/console/skills/index.ts:1-23]().

Sources: [packages/web/src/experiments/console/ConsoleApp.tsx:2-20](), [packages/web/src/experiments/console/README.md:20-24](), [packages/web/src/experiments/console/store/keys.ts:1-40](), [packages/web/src/experiments/console/store/cache.ts:1-20](), [packages/web/src/experiments/console/routes/SettingsPage.tsx:2-18](), [packages/web/src/experiments/console/lib/sse.ts:1-24](), [packages/web/src/experiments/console/skills/index.ts:1-23]()

---

## Routing and Navigation

The application uses `BrowserRouter` and React Router `<Routes>` to manage client-side navigation. The experimental Console UI (`ConsoleApp`) coordinates primary routes such as `/console`, `/console/settings`, `/console/builder`, and project-scoped views under `/console/p/:projectId` [packages/web/src/experiments/console/ConsoleApp.tsx:107-118]().

Title: Application Route Map
```mermaid
graph TD
    Root["/"] -- "Redirect" --> ConsoleApp["ConsoleApp"]
    
    subgraph "Console Routes (ConsoleApp.tsx)"
        ConsoleApp --> RunsPage["RunsPage (/console)"]
        ConsoleApp --> SettingsPage["SettingsPage (/console/settings)"]
        ConsoleApp --> BuilderConnected["BuilderConnected (/console/builder)"]
        ConsoleApp --> RunDetailPage["RunDetailPage (/console/r/:runId)"]
        ConsoleApp --> ChatPage["ChatPage (/console/p/:projectId/chat)"]
    end
    
    subgraph "Global State & API"
        Store["store/cache.ts & keys.ts"] --> Keys["K (store/keys.ts)"]
    end
```

For details on specific views, see [Mission Control Dashboard](#7.1), [Chat Interface and SSE Streaming](#7.2), [Workflow Execution Viewer and Lists](#7.3), [Visual Workflow Builder](#7.4), and [Console Experiment (Archon Studio)](#7.5).

Sources: [packages/web/src/experiments/console/ConsoleApp.tsx:107-118](), [packages/web/src/experiments/console/store/keys.ts:1-40](), [packages/web/src/experiments/console/store/cache.ts:1-20]()

---

## State Management and Data Strategy

Archon uses a custom reactive server-state cache combined with skill-based mutation surfaces:

1.  **Server-State Cache (`store/cache.ts`):** Manages keyed entities, subscription primitives (`useEntity`), and stale-while-revalidate flows. The UI never writes directly; server pushes truth via SSE or refetches on miss [packages/web/src/experiments/console/store/cache.ts:1-20]().
2.  **Centralized Keys (`store/keys.ts`):** Defines immutable cache key constructors (e.g., `K.config`, `K.runs`, `K.run(id)`, `K.messages`) to prevent key collisions across scopes [packages/web/src/experiments/console/store/keys.ts:1-40]().
3.  **Skill API Mutation Surface (`skills/`):** All UI actions trigger mutations through standardized skill verbs rather than ad-hoc fetch calls [packages/web/src/experiments/console/skills/index.ts:1-23]() [packages/web/src/experiments/console/skills/github.ts:1-50]().

Title: Code Entity Data Flow
```mermaid
sequenceDiagram
    participant UI as "SettingsPage.tsx"
    participant Cache as "subscribeKey / cache.ts"
    participant Keys as "K (store/keys.ts)"
    participant Skill as "skills/* (Mutation API)"
    participant SVR as "Archon Server"

    UI->>Cache: "useEntity(K.config, loader)"
    Cache->>Keys: "Resolve key 'config'"
    UI->>Skill: "Execute mutation verb (e.g. github.ts)"
    Skill->>SVR: "HTTP Request /api/auth/github"
    SVR-->>Skill: "JSON Response"
    Skill-->>Cache: "invalidate(key) / patch()"
    Cache-->>UI: "Trigger React re-render"
```

Sources: [packages/web/src/experiments/console/store/cache.ts:1-20](), [packages/web/src/experiments/console/store/keys.ts:1-40](), [packages/web/src/experiments/console/skills/index.ts:1-23](), [packages/web/src/experiments/console/skills/github.ts:1-50](), [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-37]()

---

## Child Pages

The Web Frontend is documented across the following child pages:

- [Mission Control Dashboard](#7.1) — Document DashboardPage, WorkflowRunCard/Group/HistoryTable, StatusSummaryBar, hybrid polling+SSE data strategy, workflow-store hydration, and run approval/cancellation from the UI.
- [Chat Interface and SSE Streaming](#7.2) — Document ChatInterface, MessageList, MessageBubble, MessageInput, useSSE buffering, tool call cards, message cache, and REST+SSE merging.
- [Workflow Execution Viewer and Lists](#7.3) — Document WorkflowExecution tabs, WorkflowLogs, DagNodeProgress/ExecutionDagNode/WorkflowDagViewer, artifacts viewing, WorkflowList/Card, sidebar project detail and WorkflowInvoker.
- [Visual Workflow Builder](#7.4) — Document WorkflowBuilder, WorkflowCanvas (ReactFlow/dagre), DagNodeComponent, NodeInspector, NodeLibrary, QuickAddPicker, YamlCodeView, node-ref helpers, and builder hooks (validation/keyboard/undo).
- [Console Experiment (Archon Studio)](#7.5) — Document the experimental /console UI: four primitives (Project, Run, Workflow, Worktree), console routes, the Skill API mutation surface, settings panels, and the builder subtree with variant registry and YAML round-trip.

Sources: [packages/web/src/experiments/console/README.md:1-57]()

---

# Page: Mission Control Dashboard

# Mission Control Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/adapters/web.test.ts](packages/server/src/adapters/web.test.ts)
- [packages/server/src/adapters/web/dashboard-event-poller.test.ts](packages/server/src/adapters/web/dashboard-event-poller.test.ts)
- [packages/server/src/adapters/web/dashboard-event-poller.ts](packages/server/src/adapters/web/dashboard-event-poller.ts)
- [packages/server/src/adapters/web/workflow-bridge.test.ts](packages/server/src/adapters/web/workflow-bridge.test.ts)
- [packages/server/src/adapters/web/workflow-bridge.ts](packages/server/src/adapters/web/workflow-bridge.ts)
- [packages/server/src/chat-host/run-events.ts](packages/server/src/chat-host/run-events.ts)
- [packages/server/src/routes/api.artifacts.test.ts](packages/server/src/routes/api.artifacts.test.ts)
- [packages/server/src/routes/api.artifacts.ts](packages/server/src/routes/api.artifacts.ts)
- [packages/server/src/routes/api.codebases.ts](packages/server/src/routes/api.codebases.ts)
- [packages/server/src/services/attention-router.integration.test.ts](packages/server/src/services/attention-router.integration.test.ts)
- [packages/server/src/services/web-push.ts](packages/server/src/services/web-push.ts)
- [packages/web/src/experiments/console/components/ActiveRunCard.test.tsx](packages/web/src/experiments/console/components/ActiveRunCard.test.tsx)
- [packages/web/src/experiments/console/components/RunDetailHeader.test.tsx](packages/web/src/experiments/console/components/RunDetailHeader.test.tsx)
- [packages/web/src/experiments/console/components/WorkflowDock.test.tsx](packages/web/src/experiments/console/components/WorkflowDock.test.tsx)
- [packages/web/src/experiments/console/lib/run-attention.test.ts](packages/web/src/experiments/console/lib/run-attention.test.ts)
- [packages/web/src/experiments/console/lib/run-status.ts](packages/web/src/experiments/console/lib/run-status.ts)
- [packages/web/src/experiments/console/primitives/run.test-fixtures.ts](packages/web/src/experiments/console/primitives/run.test-fixtures.ts)
- [packages/web/src/experiments/console/primitives/run.test.ts](packages/web/src/experiments/console/primitives/run.test.ts)
- [packages/web/src/experiments/console/primitives/run.ts](packages/web/src/experiments/console/primitives/run.ts)
- [packages/web/src/experiments/console/routes/PreviewPage.tsx](packages/web/src/experiments/console/routes/PreviewPage.tsx)
- [packages/web/src/experiments/console/routes/RunsPage.test.tsx](packages/web/src/experiments/console/routes/RunsPage.test.tsx)
- [packages/web/src/experiments/console/routes/RunsPage.tsx](packages/web/src/experiments/console/routes/RunsPage.tsx)
- [packages/web/src/experiments/console/skills/runs.ts](packages/web/src/experiments/console/skills/runs.ts)
- [packages/workflows/src/event-emitter.test.ts](packages/workflows/src/event-emitter.test.ts)
- [packages/workflows/src/event-emitter.ts](packages/workflows/src/event-emitter.ts)

</details>



The **Mission Control Dashboard** (`RunsPage`) serves as the central observability and governance hub for the Archon platform [packages/web/src/experiments/console/routes/RunsPage.tsx:1-22](). It provides a real-time, unified view of all workflow executions across different projects and platforms (CLI, Web, GitHub, Slack, Telegram, Discord). The dashboard implements a hybrid data strategy combining high-frequency REST polling with Server-Sent Events (SSE) to guarantee UI responsiveness and eventual data consistency.

Sources: [packages/web/src/experiments/console/routes/RunsPage.tsx:1-22]()

## Data Synchronization Strategy

Archon uses a dual-track synchronization mechanism to manage workflow run state, ensuring immediate UI updates via live event streams while maintaining consistency with persistent database records.

1.  **REST Polling**: The dashboard queries current run sets using `listRuns` via `packages/web/src/experiments/console/skills/runs.ts` [packages/web/src/experiments/console/skills/runs.ts:30-45](). This acts as the source of truth for counts, historical runs, and initial states of active runs.
2.  **SSE Stream**: Real-time events are published by `WorkflowEventEmitter` in `packages/workflows/src/event-emitter.ts` [packages/workflows/src/event-emitter.ts:224-240]() and mapped into wire frames by `mapWorkflowEvent` in `packages/server/src/adapters/web/workflow-bridge.ts` [packages/server/src/adapters/web/workflow-bridge.ts:25-191]().
3.  **Store Hydration & Normalization**: Raw responses from API endpoints are normalized into frontend `Run` primitives using `toRun` in `packages/web/src/experiments/console/primitives/run.ts` [packages/web/src/experiments/console/primitives/run.ts:21-97](), preventing visual flickering where active runs appear without proper progress states.

### Data Flow Architecture

```mermaid
graph TD
    DB["DatabaseWorkflowStore"] --> APIList["listRuns() in packages/web/src/experiments/console/skills/runs.ts"]
    WE["WorkflowEventEmitter in packages/workflows/src/event-emitter.ts"] --> WB["mapWorkflowEvent() in packages/server/src/adapters/web/workflow-bridge.ts"]
    APIList --> RQ["ReactQueryCache"]
    WB --> SSE["SSEStreamEndpoint"]
    SSE --> Hook["useDashboardSSE"]
    RQ --> Store["ConsoleCacheStore"]
    Hook --> Store
    Store --> UI["RunsPage in packages/web/src/experiments/console/routes/RunsPage.tsx"]
```
Sources: [packages/web/src/experiments/console/routes/RunsPage.tsx:1-22](), [packages/web/src/experiments/console/skills/runs.ts:30-45](), [packages/workflows/src/event-emitter.ts:224-240](), [packages/server/src/adapters/web/workflow-bridge.ts:25-191]()

## Core Components

### ActiveRunCard and Workflow Groups
The `ActiveRunCard` component represents active or paused runs [packages/web/src/experiments/console/components/ActiveRunCard.tsx:48-53](). It merges REST-polled run metadata with live event data to display active tool execution, elapsed times, and attention requirements.

*   **Status Indicators**: Renders a pulsing live dot for running executions and an amber indicator for paused runs [packages/web/src/experiments/console/components/ActiveRunCard.tsx:122-129]().
*   **Action Bindings**: Exposes inline buttons to resolve attention requirements by calling `resumeRun` or `abandonRun` via `packages/web/src/experiments/console/skills/runs.ts` [packages/web/src/experiments/console/components/ActiveRunCard.tsx:65-80]().
*   **IDE Integration**: When valid worktree paths are present (`workingPath`), users can jump directly into their local development environment [packages/web/src/experiments/console/components/ActiveRunCard.tsx:153-168]().

### StatusSummaryBar and Filtering
`RunsPage` calculates aggregate counts (`all`, `running`, `paused`, `failed`, `completed`, `cancelled`) through `countsFromRuns` and filters them using `filterRuns` [packages/web/src/experiments/console/routes/RunsPage.tsx:164-188](). Users can filter runs dynamically by status chips and search strings matching workflow names or project identifiers.

Sources: [packages/web/src/experiments/console/routes/RunsPage.tsx:164-188](), [packages/web/src/experiments/console/components/ActiveRunCard.tsx:48-168]()

## Run Interaction and Approvals

The dashboard exposes control bindings to modify workflow run lifecycles through API mutations defined in `packages/web/src/experiments/console/skills/runs.ts` [packages/web/src/experiments/console/skills/runs.ts:70-123]().

| Action | Function | API Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Approve/Respond** | `respondRun` | `POST /api/workflows/runs/{id}/respond` | Answers a gate or interactive loop with decisions [packages/web/src/experiments/console/skills/runs.ts:79-90](). |
| **Answer Attention** | `answerRun` | `POST /api/workflows/runs/{id}/answer` | Resolves a paused durable wait cursor with payload [packages/web/src/experiments/console/skills/runs.ts:98-109](). |
| **Cancel** | `cancelRun` | `POST /api/workflows/runs/{id}/cancel` | Transmits a termination signal to the DAG executor [packages/web/src/experiments/console/skills/runs.ts:70-75](). |
| **Resume** | `resumeRun` | `POST /api/workflows/runs/{id}/resume` | Restarts a paused or interrupted workflow run [packages/web/src/experiments/console/skills/runs.ts:111-116](). |
| **Abandon** | `abandonRun` | `POST /api/workflows/runs/{id}/abandon` | Abandons an active run needing attention [packages/web/src/experiments/console/skills/runs.ts:118-123](). |

### Run Control Sequence

```mermaid
sequenceDiagram
    participant User as "ActiveRunCard.tsx"
    participant Skill as "runs.ts in packages/web/src/experiments/console/skills/runs.ts"
    participant Route as "api.ts in packages/server/src/routes/api.ts"
    participant Store as "ConsoleCacheStore"
    User->>Skill: "resumeRun(id)"
    Skill->>Route: "POST /api/workflows/runs/{id}/resume"
    Route-->>Skill: "200 OK"
    Skill->>Store: "invalidate('runs')"
```
Sources: [packages/web/src/experiments/console/components/ActiveRunCard.tsx:65-80](), [packages/web/src/experiments/console/skills/runs.ts:70-123]()

---

# Page: Chat Interface and SSE Streaming

# Chat Interface and SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/adapters/web.ts](packages/server/src/adapters/web.ts)
- [packages/server/src/adapters/web/persistence.test.ts](packages/server/src/adapters/web/persistence.test.ts)
- [packages/server/src/adapters/web/persistence.ts](packages/server/src/adapters/web/persistence.ts)
- [packages/server/src/adapters/web/sse-writer.ts](packages/server/src/adapters/web/sse-writer.ts)
- [packages/server/src/adapters/web/transport.test.ts](packages/server/src/adapters/web/transport.test.ts)
- [packages/server/src/adapters/web/transport.ts](packages/server/src/adapters/web/transport.ts)
- [packages/server/src/routes/api.messages.ts](packages/server/src/routes/api.messages.ts)
- [packages/web/src/experiments/console/ConsoleApp.tsx](packages/web/src/experiments/console/ConsoleApp.tsx)
- [packages/web/src/experiments/console/README.md](packages/web/src/experiments/console/README.md)
- [packages/web/src/experiments/console/lib/sse.ts](packages/web/src/experiments/console/lib/sse.ts)
- [packages/web/src/experiments/console/routes/SettingsPage.tsx](packages/web/src/experiments/console/routes/SettingsPage.tsx)
- [packages/web/src/experiments/console/skills/github.test.ts](packages/web/src/experiments/console/skills/github.test.ts)
- [packages/web/src/experiments/console/skills/github.ts](packages/web/src/experiments/console/skills/github.ts)
- [packages/web/src/experiments/console/skills/index.ts](packages/web/src/experiments/console/skills/index.ts)
- [packages/web/src/experiments/console/store/cache.test.ts](packages/web/src/experiments/console/store/cache.test.ts)
- [packages/web/src/experiments/console/store/cache.ts](packages/web/src/experiments/console/store/cache.ts)
- [packages/web/src/experiments/console/store/keys.ts](packages/web/src/experiments/console/store/keys.ts)

</details>



Archon's web frontend and server backend provide a real-time, reactive chat experience powered by Server-Sent Events (SSE). The system coordinates high-frequency text streaming, structured tool execution visualization, and background workflow progress updates simultaneously via a dual-channel data strategy combining canonical REST history with volatile SSE live streams.

Sources: [packages/server/src/adapters/web.ts:1-37]()

## Data Flow and Merging Strategy

The chat interface maintains message consistency by combining two primary data sources:
1. **REST API**: Fetches the persistent history of a conversation from the database using standard message retrieval endpoints `listMessages` [packages/server/src/routes/api.messages.ts:86-98]().
2. **SSE Stream (`SSETransport`)**: Invalidation-based live updates that push events to the client or handle immediate lock state changes when the server modifies conversation state [packages/server/src/adapters/web/transport.ts:73-99]().

### Logic Entity Bridge: Chat Data Flow and Persistence
This diagram maps high-level user concepts to specific code entities and data stores.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Persistent Message History"]
        L["Real-time Streaming Live Updates"]
        S["Client Entity Cache"]
    end

    subgraph "Code Entity Space"
        API["listMessages() @api.messages.ts"]
        SSE["SSETransport @transport.ts"]
        CACHE["subscribeKey() @cache.ts"]
        PERS["MessagePersistence @persistence.ts"]
    end

    H --> API
    API --> PERS
    L --> SSE
    SSE --> CACHE
```

Sources: [packages/server/src/adapters/web/transport.ts:55-169](), [packages/server/src/adapters/web/persistence.ts:38-102](), [packages/server/src/routes/api.messages.ts:86-98]()

## SSE Transport and Persistence Engine

The server-side implementation handles stream routing and buffering through `SSETransport` and `MessagePersistence` within the `@archon/server` package.

### SSETransport Implementation
`SSETransport` manages active SSE connections per conversation ID, handles automatic reconnection cleanup gracing, and buffers events if a client temporarily disconnects [packages/server/src/adapters/web/transport.ts:55-163]().
- **Event Buffer TTL (`EVENT_BUFFER_TTL_MS`)**: Set to 60,000ms to hold unacknowledged events during network drops or laptop sleep [packages/server/src/adapters/web/transport.ts:32-32]().
- **Buffer Cap (`EVENT_BUFFER_MAX`)**: Limits per-conversation buffers to 500 events to bound memory usage [packages/server/src/adapters/web/transport.ts:35-35]().
- **Zombie Reaper**: A background interval runs every 5 minutes to clean up closed or stale streams [packages/server/src/adapters/web/transport.ts:170-179]().

### MessagePersistence Buffering
`MessagePersistence` buffers assistant segments and tool calls in memory before writing them to the database [packages/server/src/adapters/web/persistence.ts:38-102]().
- **Segment-Based Buffering**: Text chunks are grouped into `BufferedSegment` structures that separate normal prose from tool calls and workflow status messages [packages/server/src/adapters/web/persistence.ts:28-36](). The `appendText` method determines when a new segment is needed based on existing tool calls, workflow status messages, or explicit `segment: 'new'` metadata [packages/server/src/adapters/web/persistence.ts:68-83]().
- **Overflow Protection**: If a buffer exceeds 50 segments without a flush, a warning is logged and a forced flush is triggered [packages/server/src/adapters/web/persistence.ts:95-102]().
- **Tool Result Matching**: Tool results are matched back to their initiating tool calls by searching backwards through the buffer segments to ensure multi-tool-same-name correctness [packages/server/src/adapters/web/persistence.ts:137-167]().
- **Atomic Flush**: The `flush` method atomically clears the buffer before performing asynchronous database writes, preventing race conditions where new messages might be appended to a buffer that is already being flushed [packages/web/src/experiments/console/store/cache.test.ts:54-76](). If a conversation's database ID is not yet set, the buffer is restored after a flush attempt to prevent data loss [packages/web/src/experiments/console/store/cache.test.ts:78-91]().

### Sequence: Server-Side SSE Event Emission and Persistence
```mermaid
sequenceDiagram
    participant O as "Orchestrator"
    participant WA as "WebAdapter"
    participant MP as "MessagePersistence"
    participant DB as "Database"
    participant T as "SSETransport"

    O->>WA: "sendMessage(conversationId, message, metadata)"
    WA->>MP: "appendText(conversationId, message, metadata)"
    Note over MP: "Buffers text into segments"
    WA->>T: "emit(conversationId, JSON_event)"
    Note over T: "Checks active stream, buffers if none"
    T->>Client: "Sends SSE event"

    O->>WA: "sendStructuredEvent(conversationId, chunk)"
    alt Tool Call
        WA->>MP: "appendToolCall(conversationId, tool)"
        Note over MP: "Buffers tool call, finalizes previous tool duration"
        WA->>T: "emit(conversationId, JSON_tool_call_event)"
        T->>Client: "Sends SSE tool_call event"
    else Tool Result
        WA->>MP: "appendToolResult(conversationId, toolCallId, output, duration)"
        Note over MP: "Matches and updates buffered tool call"
        WA->>T: "emit(conversationId, JSON_tool_result_event)"
        T->>Client: "Sends SSE tool_result event"
    end

    MP->>DB: "flush() (periodically or on demand)"
    Note over DB: "Persists buffered segments as individual messages"
```

Sources: [packages/server/src/adapters/web.ts:66-132](), [packages/server/src/adapters/web/persistence.ts:38-189](), [packages/server/src/adapters/web/transport.ts:55-163]()

## Component Architecture and Message Cache

The frontend and console application layers maintain high-performance rendering via a minimal server-state cache (`useEntity`, `subscribeKey`, `invalidate`) located in `@archon/web` [packages/web/src/experiments/console/store/cache.ts:1-40]().

### Key Reactive Store Functions
- **`subscribeKey`**: Subscribes a listener to a cache key, running an asynchronous loader on the first subscriber while subsequent subscribers read directly from warm cache [packages/web/src/experiments/console/store/cache.ts:170-183]().
- **`revalidate`**: Re-runs loaders in place under a stale-while-revalidate strategy to prevent UI flicker or flashing to `undefined` during chat polling or SSE updates [packages/web/src/experiments/console/store/cache.ts:113-127]().
- **`invalidate`**: Purges or re-triggers keys matching exact strings or prefixes when mutations occur [packages/web/src/experiments/console/store/cache.ts:129-152]().

### Logic Entity Bridge: Frontend Cache Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        MSGS["Conversation Messages"]
        RUNS["Workflow Execution Status"]
    end

    subgraph "Code Entity Space"
        SUB["subscribeKey() @cache.ts"]
        REV["revalidate() @cache.ts"]
        INV["invalidate() @cache.ts"]
        KEYS["K (Cache Keys) @keys.ts"]
    end

    MSGS --> SUB
    RUNS --> KEYS
    SUB --> REV
    REV --> INV
```

Sources: [packages/web/src/experiments/console/store/cache.ts:1-183](), [packages/web/src/experiments/console/store/keys.ts:1-40]()

Sources: [packages/server/src/adapters/web.ts:1-37](), [packages/web/src/experiments/console/store/cache.ts:1-40]()

---

# Page: Workflow Execution Viewer and Lists

# Workflow Execution Viewer and Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/user-title-generator.ts](packages/core/src/services/user-title-generator.ts)
- [packages/forge/src/bindings.ts](packages/forge/src/bindings.ts)
- [packages/web/src/experiments/console/components/ActiveRunCard.tsx](packages/web/src/experiments/console/components/ActiveRunCard.tsx)
- [packages/web/src/experiments/console/components/ConsoleWorkflowResultCard.tsx](packages/web/src/experiments/console/components/ConsoleWorkflowResultCard.tsx)
- [packages/web/src/experiments/console/components/NodeDivider.test.tsx](packages/web/src/experiments/console/components/NodeDivider.test.tsx)
- [packages/web/src/experiments/console/components/NodeDivider.tsx](packages/web/src/experiments/console/components/NodeDivider.tsx)
- [packages/web/src/experiments/console/components/RecentRunRow.tsx](packages/web/src/experiments/console/components/RecentRunRow.tsx)
- [packages/web/src/experiments/console/components/RunDetailHeader.tsx](packages/web/src/experiments/console/components/RunDetailHeader.tsx)
- [packages/web/src/experiments/console/components/RunLifecycle.tsx](packages/web/src/experiments/console/components/RunLifecycle.tsx)
- [packages/web/src/experiments/console/components/RunStream.test.tsx](packages/web/src/experiments/console/components/RunStream.test.tsx)
- [packages/web/src/experiments/console/components/RunStream.tsx](packages/web/src/experiments/console/components/RunStream.tsx)
- [packages/web/src/experiments/console/primitives/event.test.ts](packages/web/src/experiments/console/primitives/event.test.ts)
- [packages/web/src/experiments/console/primitives/event.ts](packages/web/src/experiments/console/primitives/event.ts)
- [packages/workflows/src/artifact-writes.test.ts](packages/workflows/src/artifact-writes.test.ts)
- [packages/workflows/src/artifact-writes.ts](packages/workflows/src/artifact-writes.ts)
- [packages/workflows/src/artifacts-index.test.ts](packages/workflows/src/artifacts-index.test.ts)
- [packages/workflows/src/artifacts-index.ts](packages/workflows/src/artifacts-index.ts)
- [packages/workflows/src/dag/node-output.ts](packages/workflows/src/dag/node-output.ts)
- [packages/workflows/src/dag/nodes/exec/bash.ts](packages/workflows/src/dag/nodes/exec/bash.ts)
- [packages/workflows/src/dag/nodes/exec/script.test.ts](packages/workflows/src/dag/nodes/exec/script.test.ts)
- [packages/workflows/src/dag/nodes/exec/script.ts](packages/workflows/src/dag/nodes/exec/script.ts)
- [packages/workflows/src/dag/nodes/loop-group/loop-group.test.ts](packages/workflows/src/dag/nodes/loop-group/loop-group.test.ts)
- [packages/workflows/src/dag/nodes/loop-group/until-bash.ts](packages/workflows/src/dag/nodes/loop-group/until-bash.ts)
- [packages/workflows/src/dag/nodes/loop/loop-completion.test.ts](packages/workflows/src/dag/nodes/loop/loop-completion.test.ts)
- [packages/workflows/src/dag/persisted-node-output.test.ts](packages/workflows/src/dag/persisted-node-output.test.ts)
- [packages/workflows/src/dag/references.test.ts](packages/workflows/src/dag/references.test.ts)
- [packages/workflows/src/dag/run-layers-node-output.test.ts](packages/workflows/src/dag/run-layers-node-output.test.ts)
- [packages/workflows/src/dag/run-layers-resume.test.ts](packages/workflows/src/dag/run-layers-resume.test.ts)
- [packages/workflows/src/dag/shell-quote.ts](packages/workflows/src/dag/shell-quote.ts)
- [packages/workflows/src/schemas/node-artifact.ts](packages/workflows/src/schemas/node-artifact.ts)

</details>



The **Workflow Execution Viewer and Lists** subsystem forms the primary user-facing interface for inspecting, managing, and triggering DAG-based workflows in Archon's React frontend (`@archon/web`). It provides real-time multi-execution monitoring, event log reconciliation, graph visualization, artifact inspection, workflow discovery and filtering (`RunsPage`, `ActiveRunCard`, `RecentRunRow`), and run control operations.

---

## 1. Workflow Execution Detail and Toolbar Tabs

The run detail view (`packages/web/src/experiments/console/routes/RunDetailPage.tsx`) acts as the container and controller for a specific workflow run identified by `runId`. It coordinates state synchronization across execution views, leveraging a stream toolbar (`packages/web/src/experiments/console/components/StreamToolbar.tsx`) to toggle between views.

### Implementation Mechanics
- **Data Fetching**: Queries run metadata and workflow events via `skill.getRun(runId)` [packages/web/src/experiments/console/routes/RunDetailPage.tsx:150-153]() and fetches conversation messages using `skill.listMessages(conversationPlatformId)` [packages/web/src/experiments/console/routes/RunDetailPage.tsx:167-175]().
- **Detail Views (`DetailView`)**: The toolbar supports switching between execution modes, notably `log` and `graph` [packages/web/src/experiments/console/routes/RunDetailPage.tsx:77-84]().
- **State Persistence & Toggles**: View preferences, tool-call visibility (`showToolCalls`), system event filtering (`showSystem`), and node filters (`selectedNodeId`) are persisted across sessions in `localStorage` [packages/web/src/experiments/console/routes/RunDetailPage.tsx:50-108]().

Sources: `[packages/web/src/experiments/console/routes/RunDetailPage.tsx:1-183]`, `[packages/web/src/experiments/console/components/StreamToolbar.tsx:1-15]`

---

## 2. Run Event Stream and Primitives

Run execution events are modeled client-side via normalized event primitives (`packages/web/src/experiments/console/primitives/event.ts`) that flatten server-side `workflow_events` rows into distinct typed event variants.

### Event Normalization (`toRunEvent`)
The function `toRunEvent` translates raw workflow event rows into typed `RunEvent` objects (`text`, `tool_call`, `artifact`, `node_transition`, `approval`, `error`, `system`) [packages/web/src/experiments/console/primitives/event.ts:11-18, 168-208]().
- **Node Transitions**: Maps `node_started`, `node_completed`, `node_failed`, `node_skipped`, and `node_skipped_prior_success` to uniform lifecycle transitions while correctly reading snake_case fields like `duration_ms` and `cost_usd` [packages/web/src/experiments/console/primitives/event.ts:155-195]().
- **Tool Calls**: Pairs tool invocation events with execution results, duration metrics, and argument summaries [packages/web/src/experiments/console/primitives/event.ts:198-210]().

### Diagram: Event Normalization and Rendering Bridge
Title: "Event Normalization and Rendering Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DB_ROW["RawWorkflowEvent workflow_events"]
    end

    subgraph "CodeEntitySpace"
        NORM["toRunEvent(raw: RawWorkflowEvent)"]
        KIND["NODE_TRANSITION_BY_EVENT map"]
        TRANS["NodeTransitionEvent"]
        TOOL["ToolCallEvent"]
        SYS["SystemEvent / ApprovalEvent"]
    end

    subgraph "UISpace"
        STREAM["RunStream component"]
    end

    DB_ROW --> NORM
    NORM --> KIND
    KIND -->|"node_*"| TRANS
    KIND -->|"tool_*"| TOOL
    KIND -->|"approval_/workflow_"| SYS
    TRANS --> STREAM
    TOOL --> STREAM
    SYS --> STREAM
```
Sources: `[packages/web/src/experiments/console/primitives/event.ts:1-208]`

---

## 3. Run Primitives and Normalization

Run records are normalized from server payloads in `packages/web/src/experiments/console/primitives/run.ts`.

### Key Run Properties and Routing
- **`Run` Interface**: Captures execution metadata including `id`, `projectId`, `workflow`, `origin` (`web`, `cli`, `slack`, etc.), `status`, `outcome`, `costUsd`, active nodes (`activeNodes`), and pending human approvals (`approval`) [packages/web/src/experiments/console/primitives/run.ts:21-97]().
- **`runDetailPath`**: Computes project-scoped versus projectless routes for navigation (`/console/p/:projectId/r/:runId` vs `/console/r/:runId`) [packages/web/src/experiments/console/primitives/run.ts:99-104]().
- **Conversation Resolution**: `runMessageConversationId` handles picking between `conversationPlatformId` (CLI runs) and `workerPlatformId` (chat-dispatched web runs) to fetch associated conversation messages correctly [packages/web/src/experiments/console/primitives/run.ts:175-200]().

Sources: `[packages/web/src/experiments/console/primitives/run.ts:1-236]`

---

## 4. Run Cards and Active States (`ActiveRunCard`)

The dashboard and list views render runs differently depending on their active status versus terminal states (`ActiveRunCard.tsx`, `RecentRunRow.tsx`).

- **`ActiveRunCard`**: Rich interactive cards for `running` and `paused` workflows featuring pulsing live dots (`LiveDot`), active node details, cost tracking (`costUsd`), elapsed time counters, and inline approval resolution (`ApprovalPanel`) [packages/web/src/experiments/console/components/ActiveRunCard.tsx:48-80]().
- **Recent Run Rows**: Terminal runs render via `RecentRunRow` providing compact monospace rows with status glyphs, duration metrics, reported costs, and quick rerun actions [packages/web/src/experiments/console/components/RecentRunRow.tsx:29-135]().
- **Keyboard and Navigation**: Handles click and keyboard accessibility (Enter/Space) to route to `runDetailPath(run)` [packages/web/src/experiments/console/components/ActiveRunCard.tsx:82-106](), [packages/web/src/experiments/console/components/RecentRunRow.tsx:138-158]().

Sources: `[packages/web/src/experiments/console/components/ActiveRunCard.tsx:1-170]`, `[packages/web/src/experiments/console/components/RecentRunRow.tsx:1-189]`

---

## 5. SSE Integration and Event Handling

Real-time updates leverage Server-Sent Events to invalidate caches and trigger refetches without full page reloads.

- **`useRunStreamSSE`**: Subscribes to conversation and run SSE endpoints in `RunDetailPage`, automatically handling reconnections and invalidating queries when state mutations occur [packages/web/src/experiments/console/routes/RunDetailPage.tsx:181]().
- **Safety-Net Polling**: Acts alongside SSE to ensure data consistency for long-running workflows experiencing network interruptions.

Sources: `[packages/web/src/experiments/console/routes/RunDetailPage.tsx:180-186]`

---

## 6. Workflow Logs (`RunStream` and `NodeDivider`)

The `RunStream` component (`packages/web/src/experiments/console/components/RunStream.tsx`) merges and renders conversation messages and workflow events into a single chronological timeline.

### Timeline Construction and Tool Pairing
- **`pairProviderToolCalls`**: Pairs `tool_call` and `tool_call_update` records by `toolCallId` within execution attempts, calculating `durationMs` and status [packages/web/src/experiments/console/components/RunStream.tsx:92-131]().
- **`runToolCalls`**: Determines whether to show provider event tool calls or fallback to message-inline tool calls [packages/web/src/experiments/console/components/RunStream.tsx:138-151]().
- **`NodeDivider`**: Separates workflow node transitions in the log timeline, displaying node name, status (`completed`, `failed`, `running`, `skipped`), duration, cost, turns, and tokens [packages/web/src/experiments/console/components/NodeDivider.tsx:56-161]().

### Diagram: RunStream Timeline Pipeline
Title: "RunStream Timeline and Tool Pairing Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MSGS["messages: Message[]"]
        EVENTS["events: RunEvent[]"]
        PROV["providerEvents: RunProviderEvents"]
    end

    subgraph "CodeEntitySpace"
        PAIR["pairProviderToolCalls(providerEvents)"]
        FOLD["foldNodeRuns(events, nodes)"]
    end

    subgraph "UISpace"
        NODE_DIV["NodeDivider component"]
        TOOL_ITEM["ToolCallItem component"]
        MSG_ITEM["MessageItem component"]
    end

    PROV --> PAIR
    EVENTS --> FOLD
    PAIR --> TOOL_ITEM
    FOLD --> NODE_DIV
    MSGS --> MSG_ITEM
```
Sources: `[packages/web/src/experiments/console/components/RunStream.tsx:1-433]`, `[packages/web/src/experiments/console/components/NodeDivider.tsx:1-162]`

---

## 7. DagNodeProgress / ExecutionDagNode / WorkflowDagViewer

Graph-based execution monitoring is managed by `RunGraphPanel` and associated view components.

- **Scroll Anchoring**: The `RunDetailPage` provides `scrollToNode(nodeId)` which locates target DOM nodes (`node-transition-${nodeId}`) rendered by `NodeDivider` and smoothly scrolls them into view [packages/web/src/experiments/console/routes/RunDetailPage.tsx:124-144]().
- **Node Status Integration**: Consumes the engine's node states (`nodes`) to coordinate graph node highlighting and progression state.

Sources: `[packages/web/src/experiments/console/routes/RunDetailPage.tsx:124-144]`, `[packages/web/src/experiments/console/components/NodeDivider.tsx:106-110]`

---

## 8. Artifacts Viewing (`ArtifactPanel` & `artifacts-index.ts`)

The `ArtifactPanel` provides an interface for inspecting files and data assets generated during workflow execution, supported by backend indexing utilities (`packages/workflows/src/artifacts-index.ts`).
- **`ArtifactEvent`**: Modeled in `packages/web/src/experiments/console/primitives/event.ts`, carrying `artifactType`, `label`, `url`, and `path` properties [packages/web/src/experiments/console/primitives/event.ts:41-47]().
- **Artifact Indexing**: `writeNodeArtifact` and listing readers persist typed output files and metadata sidecars (`.meta.json`) under `nodes/`, guarding against ID collisions across loop iterations and parallel steps [packages/workflows/src/artifacts-index.ts:108-153]().

Sources: `[packages/web/src/experiments/console/primitives/event.ts:41-47]`, `[packages/workflows/src/artifacts-index.ts:1-153]`

---

## 9. WorkflowList / WorkflowCard (`RunsPage`)

The `RunsPage` component (`packages/web/src/experiments/console/routes/RunsPage.tsx`) lists and filters workflow runs across projects.

- **`FilterChips`**: Permits filtering runs by execution status (`all`, `running`, `paused`, `failed`, `completed`, `cancelled`) [packages/web/src/experiments/console/routes/RunsPage.tsx:6]().
- **`buildDemoRuns`**: Injects mock run fixtures when `?demo=1` is present in the query string, facilitating UI testing without an active live backend [packages/web/src/experiments/console/routes/RunsPage.tsx:39-150]().
- **`filterRuns`**: Evaluates status filtering and text-based search queries against workflow names and run IDs [packages/web/src/experiments/console/routes/RunsPage.tsx:177-188]().

Sources: `[packages/web/src/experiments/console/routes/RunsPage.tsx:1-216]`

---

## 10. Sidebar Project Detail and WorkflowInvoker

Project-scoped execution context and workflow invocation utilities coordinate via project views.
- **Project Entity Retrieval**: `RunDetailPage` fetches associated project details using `skill.getProject(projectId)` [packages/web/src/experiments/console/routes/RunDetailPage.tsx:155-158]().
- **Workflow Invocation**: Initiates new runs and supplies necessary input parameters from the console interface.

Sources: `[packages/web/src/experiments/console/routes/RunDetailPage.tsx:155-158]`

---

# Page: Visual Workflow Builder

# Visual Workflow Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/web/src/experiments/console/builder/BuilderConnected.tsx](packages/web/src/experiments/console/builder/BuilderConnected.tsx)
- [packages/web/src/experiments/console/builder/BuilderPage.tsx](packages/web/src/experiments/console/builder/BuilderPage.tsx)
- [packages/web/src/experiments/console/builder/CONTEXT.md](packages/web/src/experiments/console/builder/CONTEXT.md)
- [packages/web/src/experiments/console/builder/README.md](packages/web/src/experiments/console/builder/README.md)
- [packages/web/src/experiments/console/builder/components/BuilderNodeView.tsx](packages/web/src/experiments/console/builder/components/BuilderNodeView.tsx)
- [packages/web/src/experiments/console/builder/components/Inspector.test.tsx](packages/web/src/experiments/console/builder/components/Inspector.test.tsx)
- [packages/web/src/experiments/console/builder/components/Inspector.tsx](packages/web/src/experiments/console/builder/components/Inspector.tsx)
- [packages/web/src/experiments/console/builder/components/inspector/LoopFields.tsx](packages/web/src/experiments/console/builder/components/inspector/LoopFields.tsx)
- [packages/web/src/experiments/console/builder/connect/BuilderBody.tsx](packages/web/src/experiments/console/builder/connect/BuilderBody.tsx)
- [packages/web/src/experiments/console/builder/connect/BuilderHeader.tsx](packages/web/src/experiments/console/builder/connect/BuilderHeader.tsx)
- [packages/web/src/experiments/console/builder/connect/save-logic.test.ts](packages/web/src/experiments/console/builder/connect/save-logic.test.ts)
- [packages/web/src/experiments/console/builder/connect/use-builder-actions.ts](packages/web/src/experiments/console/builder/connect/use-builder-actions.ts)
- [packages/web/src/experiments/console/builder/connect/use-builder-editor.ts](packages/web/src/experiments/console/builder/connect/use-builder-editor.ts)
- [packages/web/src/experiments/console/builder/connect/use-builder-load.ts](packages/web/src/experiments/console/builder/connect/use-builder-load.ts)
- [packages/web/src/experiments/console/builder/connect/use-builder-project.ts](packages/web/src/experiments/console/builder/connect/use-builder-project.ts)
- [packages/web/src/experiments/console/builder/editor/state.test.ts](packages/web/src/experiments/console/builder/editor/state.test.ts)
- [packages/web/src/experiments/console/builder/editor/state.ts](packages/web/src/experiments/console/builder/editor/state.ts)
- [packages/web/src/experiments/console/builder/model/from-workflow.ts](packages/web/src/experiments/console/builder/model/from-workflow.ts)
- [packages/web/src/experiments/console/builder/model/round-trip.test.ts](packages/web/src/experiments/console/builder/model/round-trip.test.ts)
- [packages/web/src/experiments/console/builder/model/to-workflow.ts](packages/web/src/experiments/console/builder/model/to-workflow.ts)
- [packages/web/src/experiments/console/builder/types/index.ts](packages/web/src/experiments/console/builder/types/index.ts)
- [packages/web/src/experiments/console/builder/types/variant.ts](packages/web/src/experiments/console/builder/types/variant.ts)
- [packages/web/src/experiments/console/builder/validation/content.test.ts](packages/web/src/experiments/console/builder/validation/content.test.ts)
- [packages/web/src/experiments/console/builder/validation/content.ts](packages/web/src/experiments/console/builder/validation/content.ts)
- [packages/web/src/experiments/console/builder/validation/structural.test.ts](packages/web/src/experiments/console/builder/validation/structural.test.ts)
- [packages/web/src/experiments/console/builder/validation/structural.ts](packages/web/src/experiments/console/builder/validation/structural.ts)
- [packages/web/src/experiments/console/builder/variants/loop.ts](packages/web/src/experiments/console/builder/variants/loop.ts)
- [packages/web/src/experiments/console/builder/variants/registry.test.ts](packages/web/src/experiments/console/builder/variants/registry.test.ts)
- [packages/web/src/experiments/console/builder/variants/registry.ts](packages/web/src/experiments/console/builder/variants/registry.ts)
- [packages/web/src/experiments/console/builder/yaml/serialize.ts](packages/web/src/experiments/console/builder/yaml/serialize.ts)
- [packages/web/src/experiments/console/skills/workflows.test.ts](packages/web/src/experiments/console/skills/workflows.test.ts)
- [packages/web/src/experiments/console/skills/workflows.ts](packages/web/src/experiments/console/skills/workflows.ts)
- [packages/web/src/lib/node-ref.test.ts](packages/web/src/lib/node-ref.test.ts)
- [packages/web/src/lib/node-ref.ts](packages/web/src/lib/node-ref.ts)
- [scripts/node-ref-parity.test.ts](scripts/node-ref-parity.test.ts)

</details>



The Visual Workflow Builder is a React-based interactive environment for designing, validating, and managing Archon's Directed Acyclic Graph (DAG) workflows. It provides a drag-and-drop canvas powered by `@xyflow/react` and `dagre`, a real-time YAML preview, and comprehensive validation logic to ensure workflow integrity before execution.

## Core Architecture

The builder follows a unidirectional data flow where the visual state (ReactFlow nodes and edges) serves as the source of truth during editing, which is then serialized into workflow definitions for persistence and execution `[packages/web/src/experiments/console/builder/model/to-workflow.ts:1-41]()`.

### Component Hierarchy and Data Flow

The `BuilderConnected` component orchestrates the workflow lifecycle, managing existing definition retrieval via `loadWorkflow` and saving updates via `saveWorkflow` `[packages/web/src/experiments/console/skills/workflows.ts:165-175]()`.

#### Visual Builder Entity Map
```mermaid
graph TD
    subgraph "UI Shell [BuilderConnected.tsx]"
        BC["BuilderConnected"]
        BP["BuilderPage"]
    end

    subgraph "Canvas Core [BuilderPage.tsx]"
        WC["WorkflowCanvas"]
        DNC["DagNodeComponent"]
        QAP["QuickAddPicker"]
    end

    subgraph "State and Logic [builder/]"
        UV["validation/content.ts::validateContent"]
        US["validation/structural.ts::validateStructural"]
        UK["hooks/useBuilderKeyboard"]
        UU["hooks/useBuilderUndo"]
        DL["flow/dag-layout"]
    end

    BC -->|Loads/Saves Workflow| BP
    BP -->|Renders| WC
    WC -->|Renders Nodes| DNC
    WC -->|Opens on Double-Click| QAP
    WC -->|Layouts Graph| DL
    WC -->|Triggers Validation| UV
    WC -->|Triggers Validation| US
    WC -->|Manages History| UU
    UK -->|Dispatches Actions| WC
    UV -->|Displays Issues| BP
    US -->|Displays Issues| BP
```
Sources: `[packages/web/src/experiments/console/builder/BuilderConnected.tsx:27-57]()`, `[packages/web/src/experiments/console/builder/BuilderPage.tsx:27-33]()`, `[packages/web/src/experiments/console/builder/validation/content.ts:114-115]()`, `[packages/web/src/experiments/console/builder/validation/structural.ts:35-36]()`

---

## Workflow Canvas and Graph Management

The `WorkflowCanvas` leverages ReactFlow to render the DAG and integrates with `dagre` for automated node positioning and topological layer calculations `[packages/web/src/experiments/console/builder/flow/dag-layout.ts:9-12]()`.

### Node and Edge Representation

Nodes are rendered using `DagNodeComponent`, which visualizes different node types (`command`, `prompt`, `bash`, `loop`, `approval`, `wait`, `script`, `cancel`) with distinct color stripes and metadata pills for configurations like `model`, `output_format`, or `trigger_rule` `[packages/web/src/experiments/console/builder/components/BuilderNodeView.tsx:1-40]()`.

Edges are styled dynamically: standard dependencies use solid lines, while conditional dependencies (nodes containing a `when` clause) are rendered as dashed lines using `strokeDasharray: '6 4'` `[packages/web/src/experiments/console/builder/flow/WorkflowCanvas.tsx:121-135]()`.

### Data Conversion Bridge

The builder maintains a bidirectional bridge between ReactFlow's graph state and Archon's `DagNode` schema:
* **`dagNodesToReactFlow`**: Converts a flat array of `DagNode` definitions into positioned ReactFlow nodes and edges via `layoutWithDagre` `[packages/web/src/experiments/console/builder/flow/dag-layout.ts:77-105]`.
* **`reactFlowToDagNodes`**: Serializes canvas state back into Archon's YAML-compatible format by evaluating incoming edge connections as `depends_on` relationships `[packages/web/src/experiments/console/builder/flow/WorkflowCanvas.tsx:31-75]`.

Sources: `[packages/web/src/experiments/console/builder/flow/WorkflowCanvas.tsx:121-135]()`, `[packages/web/src/experiments/console/builder/flow/dag-layout.ts:77-105]()`, `[packages/web/src/experiments/console/builder/components/BuilderNodeView.tsx:20-51]()`

---

## Component Subsystems

### Node Library and Resizable Panel
The `NodeLibrary` provides a searchable directory of commands and primitive node types `[packages/web/src/experiments/console/builder/editor/NodeLibrary.tsx:38-115]()`. Dragging items from the library onto the canvas calculates drop coordinates using `screenToFlowPosition` and generates a new node with a unique UUID `[packages/web/src/experiments/console/builder/flow/WorkflowCanvas.tsx:150-181]()`.

### QuickAddPicker and Command Picker
Double-clicking the canvas opens the `QuickAddPicker` context menu at the targeted cursor position `[packages/web/src/experiments/console/builder/flow/WorkflowCanvas.tsx:229-231]()`. It interfaces with workspace command entries to quickly inject new nodes.

### Node Inspector
The `Inspector` panel enables fine-grained configuration of selected node parameters `[packages/web/src/experiments/console/builder/components/Inspector.tsx:131-184]()`:
* **General Tab**: Identifier, node type, and core text/prompt bodies `[packages/web/src/experiments/console/builder/components/Inspector.tsx:185-211]()`.
* **AI Settings**: Model assignments, provider bindings, and tool permissions.
* **Advanced Configuration**: Trigger rules (`all_success`, `one_success`, `none_failed_min_one_success`, `all_done`), execution timeouts, and retry policies.

Sources: `[packages/web/src/experiments/console/builder/flow/WorkflowCanvas.tsx:150-181]`, `[packages/web/src/experiments/console/builder/components/Inspector.tsx:131-184]()`

---

## YamlCodeView and Serialization

The `YamlCodeView` component provides a read-only, real-time serialization of the visual graph into YAML format `[packages/web/src/experiments/console/builder/yaml/serialize.ts:1-50]()`. It implements custom serialization logic handling multi-line strings, recursive maps, lists, and engine-specific primitives such as `retry`, `idle_timeout`, and `trigger_rule`.

Sources: `[packages/web/src/experiments/console/builder/yaml/serialize.ts:1-50]()`

---

## Node-Ref Helpers and Parity Checks

The frontend builder validates `$<nodeId>.output` references against known graph nodes `[packages/web/src/experiments/console/builder/validation/content.ts:126-139]()`. To prevent drift between server-side workflow loading (`packages/workflows`) and the web interface, repository-level parity checks in `scripts/node-ref-parity.test.ts` verify that web regex patterns (`OUTPUT_REF_SOURCE`, `NODE_ID_SOURCE`) remain byte-identical to their engine counterparts `[scripts/node-ref-parity.test.ts:1-136]()`.

The `findOutputRefs` function extracts all distinct node IDs referenced as `$<id>.output` within a given text, excluding the reserved `INPUTS` scope `[packages/web/src/lib/node-ref.ts:44-53]()`. The `NODE_ID_SOURCE` regex allows letters, digits, underscores, and hyphens, ensuring compatibility with bundled workflows that use hyphenated IDs `[packages/web/src/lib/node-ref.ts:21-25]()`.

The `when-grammar.ts` module provides a pure parser and formatter for `when:` expressions, ensuring the builder's conditional logic matches the engine `[packages/web/src/experiments/console/builder/validation/when-grammar.ts:1-75]()`.

Sources: `[packages/web/src/experiments/console/builder/validation/content.ts:126-139]()`, `[scripts/node-ref-parity.test.ts:1-136]()`, `[packages/web/src/lib/node-ref.ts:21-53]()`, `[packages/web/src/experiments/console/builder/validation/when-grammar.ts:1-75]()`

---

## Builder Hooks: Validation, Undo, and Keyboard Shortcuts

### Validation Engine (`validateContent`, `validateStructural`)
The builder employs two main validation functions:
* `validateStructural`: Performs instant checks for node ID hygiene (non-empty, unique) and per-variant required-field checks `[packages/web/src/experiments/console/builder/validation/structural.ts:1-65]()`. It also validates `wait` node timestamps and `loop` completion channels `[packages/web/src/experiments/console/builder/validation/structural.ts:154-169]()`.
* `validateContent`: Scans text bodies for `$<nodeId>.output` references that point outside the node's transitive upstream set and verifies `when:` expressions `[packages/web/src/experiments/console/builder/validation/content.ts:1-28]()`.

| Check Category | Description | Severity |
| :--- | :--- | :--- |
| **Structural: ID Hygiene** | Ensures node IDs are non-empty and unique `[packages/web/src/experiments/console/builder/validation/structural.ts:35-74]()` | Error |
| **Structural: Required Fields** | Verifies variant-specific required fields `[packages/web/src/experiments/console/builder/validation/structural.ts:107-131]()` | Error |
| **Structural: Loop Channels** | Validates loop completion channels (`until`, `until_bash`, `until_field`) `[packages/web/src/experiments/console/builder/validation/structural.ts:167-182]()` | Error |
| **Structural: Wait Conditions** | Ensures `wait` nodes specify valid conditions and timestamp formats `[packages/web/src/experiments/console/builder/validation/structural.ts:24-40]()` | Error |
| **Content: Output References** | Flags `$nodeId.output` references to non-upstream nodes `[packages/web/src/experiments/console/builder/validation/content.ts:129-146]()` | Warning |
| **Content: When Expressions** | Checks `when:` expressions for parse errors and valid upstream targets `[packages/web/src/experiments/console/builder/validation/content.ts:149-195]()` | Error |

Sources: `[packages/web/src/experiments/console/builder/validation/structural.ts:1-182]()`, `[packages/web/src/experiments/console/builder/validation/content.ts:1-195]()`

### State History and Keyboard Shortcuts
* State history and snapshots are maintained for undo/redo workflows.
* Keyboard shortcut hooks map global and contextual hotkeys (e.g. `Cmd+S`, `Cmd+Z`, `Delete`) while utilizing input target guards to prevent interference during text input.

Sources: `[packages/web/src/experiments/console/builder/BuilderConnected.tsx:1-175]()`

---

## Natural Language Space to Code Entity Space Bridges

### Bridge Diagram: User Interaction to ReactFlow Execution
```mermaid
graph TD
    NL_Drag[""Drag Node from Library""] --> CE_Drop["WorkflowCanvas.tsx:onDrop"]
    NL_Select[""Select Node in Inspector""] --> CE_Inspect["Inspector.tsx:Inspector"]
    NL_Serialize[""Export YAML Code View""] --> CE_Yaml["serialize.ts:serializeToYaml"]
    NL_Validate[""Run Graph Validation""] --> CE_ValContent["content.ts:validateContent"]
    NL_Validate --> CE_ValStructural["structural.ts:validateStructural"]
```
Sources: `[packages/web/src/experiments/console/builder/flow/WorkflowCanvas.tsx:150-181]()`, `[packages/web/src/experiments/console/builder/components/Inspector.tsx:131-184]()`, `[packages/web/src/experiments/console/builder/yaml/serialize.ts:1-50]()`, `[packages/web/src/experiments/console/builder/validation/content.ts:114-115]()`, `[packages/web/src/experiments/console/builder/validation/structural.ts:35-36]()`

### Bridge Diagram: Layout and Reference Resolution
```mermaid
graph TD
    NL_Layout[""Automatic Dagre Layout""] --> CE_Layout["dag-layout.ts:layoutWithDagre"]
    NL_RefCheck[""Node Output Parity Check""] --> CE_Parity["node-ref-parity.test.ts:node-ref parity"]
    NL_Shortcuts[""Keyboard Action Dispatch""] --> CE_Keys["BuilderConnected.tsx:BuilderConnected"]
```
Sources: `[packages/web/src/experiments/console/builder/flow/dag-layout.ts:9-44]()`, `[scripts/node-ref-parity.test.ts:1-136]()`, `[packages/web/src/experiments/console/builder/BuilderConnected.tsx:27-57]()`

---

# Page: Console Experiment (Archon Studio)

# Console Experiment (Archon Studio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/user-title-generator.ts](packages/core/src/services/user-title-generator.ts)
- [packages/forge/src/bindings.ts](packages/forge/src/bindings.ts)
- [packages/web/src/experiments/console/ConsoleApp.tsx](packages/web/src/experiments/console/ConsoleApp.tsx)
- [packages/web/src/experiments/console/README.md](packages/web/src/experiments/console/README.md)
- [packages/web/src/experiments/console/components/ActiveRunCard.test.tsx](packages/web/src/experiments/console/components/ActiveRunCard.test.tsx)
- [packages/web/src/experiments/console/components/ActiveRunCard.tsx](packages/web/src/experiments/console/components/ActiveRunCard.tsx)
- [packages/web/src/experiments/console/components/ConsoleWorkflowResultCard.tsx](packages/web/src/experiments/console/components/ConsoleWorkflowResultCard.tsx)
- [packages/web/src/experiments/console/components/NodeDivider.test.tsx](packages/web/src/experiments/console/components/NodeDivider.test.tsx)
- [packages/web/src/experiments/console/components/NodeDivider.tsx](packages/web/src/experiments/console/components/NodeDivider.tsx)
- [packages/web/src/experiments/console/components/RecentRunRow.tsx](packages/web/src/experiments/console/components/RecentRunRow.tsx)
- [packages/web/src/experiments/console/components/RunDetailHeader.test.tsx](packages/web/src/experiments/console/components/RunDetailHeader.test.tsx)
- [packages/web/src/experiments/console/components/RunDetailHeader.tsx](packages/web/src/experiments/console/components/RunDetailHeader.tsx)
- [packages/web/src/experiments/console/components/RunLifecycle.tsx](packages/web/src/experiments/console/components/RunLifecycle.tsx)
- [packages/web/src/experiments/console/components/RunStream.test.tsx](packages/web/src/experiments/console/components/RunStream.test.tsx)
- [packages/web/src/experiments/console/components/RunStream.tsx](packages/web/src/experiments/console/components/RunStream.tsx)
- [packages/web/src/experiments/console/components/WorkflowDock.test.tsx](packages/web/src/experiments/console/components/WorkflowDock.test.tsx)
- [packages/web/src/experiments/console/lib/run-attention.test.ts](packages/web/src/experiments/console/lib/run-attention.test.ts)
- [packages/web/src/experiments/console/lib/run-status.ts](packages/web/src/experiments/console/lib/run-status.ts)
- [packages/web/src/experiments/console/lib/sse.ts](packages/web/src/experiments/console/lib/sse.ts)
- [packages/web/src/experiments/console/primitives/event.test.ts](packages/web/src/experiments/console/primitives/event.test.ts)
- [packages/web/src/experiments/console/primitives/event.ts](packages/web/src/experiments/console/primitives/event.ts)
- [packages/web/src/experiments/console/primitives/run.test-fixtures.ts](packages/web/src/experiments/console/primitives/run.test-fixtures.ts)
- [packages/web/src/experiments/console/primitives/run.test.ts](packages/web/src/experiments/console/primitives/run.test.ts)
- [packages/web/src/experiments/console/primitives/run.ts](packages/web/src/experiments/console/primitives/run.ts)
- [packages/web/src/experiments/console/routes/PreviewPage.tsx](packages/web/src/experiments/console/routes/PreviewPage.tsx)
- [packages/web/src/experiments/console/routes/RunsPage.test.tsx](packages/web/src/experiments/console/routes/RunsPage.test.tsx)
- [packages/web/src/experiments/console/routes/RunsPage.tsx](packages/web/src/experiments/console/routes/RunsPage.tsx)
- [packages/web/src/experiments/console/routes/SettingsPage.tsx](packages/web/src/experiments/console/routes/SettingsPage.tsx)
- [packages/web/src/experiments/console/skills/github.test.ts](packages/web/src/experiments/console/skills/github.test.ts)
- [packages/web/src/experiments/console/skills/github.ts](packages/web/src/experiments/console/skills/github.ts)
- [packages/web/src/experiments/console/skills/index.ts](packages/web/src/experiments/console/skills/index.ts)
- [packages/web/src/experiments/console/skills/runs.ts](packages/web/src/experiments/console/skills/runs.ts)
- [packages/web/src/experiments/console/store/cache.test.ts](packages/web/src/experiments/console/store/cache.test.ts)
- [packages/web/src/experiments/console/store/cache.ts](packages/web/src/experiments/console/store/cache.ts)
- [packages/web/src/experiments/console/store/keys.ts](packages/web/src/experiments/console/store/keys.ts)

</details>



The Console (codenamed **Archon Studio**) is an experimental, greenfield spike of the Archon web interface mounted under `/console/*` [packages/web/src/experiments/console/README.md:1-7](). It is designed around a refined four-primitive mental model and serves as a testing ground for a streamlined UX before migrating production surfaces.

## The Four-Primitive Mental Model

The Console collapses the complexity of the existing dashboard into four core concepts:

1.  **Project**: A logical grouping of work, typically tied to a specific repository or codebase.
2.  **Run**: A single execution instance of a workflow, tracked via `Run` primitives and normalized metadata [packages/web/src/experiments/console/primitives/run.ts:20-102]().
3.  **Workflow**: A YAML-defined Directed Acyclic Graph (DAG) of nodes.
4.  **Worktree**: The isolated git environment where a run executes.

This vocabulary replaces production terms like "Deployment", "Infrastructure", or "Pipeline" [packages/web/src/experiments/console/README.md:3-5]().

Sources: [packages/web/src/experiments/console/README.md:1-7](), [packages/web/src/experiments/console/primitives/run.ts:20-102]()

## Architecture and Isolation

The Console experiment is strictly isolated from the production codebase to prevent regression and ensure a clean slate for UI experimentation.

*   **Import Restrictions**: ESLint rules prevent the Console from importing components, stores, or hooks from main production directories (`packages/web/src/{components,stores,contexts,routes,hooks}`) and `@tanstack/react-query` or `@/lib/api` function exports. Type-only imports from `@/lib/api.generated` are permitted [packages/web/src/experiments/console/README.md:23-26]().
*   **Skill API as Mutation Surface**: Every UI action calls a single skill verb in `skills/` [packages/web/src/experiments/console/README.md:20-20]().
*   **Design Tokens**: Reuses semantic `oklch` design tokens from `packages/web/src/index.css` (`bg-surface`, `text-text-primary`, `bg-success`, etc.).

### Natural Language Space to Code Entity Space: Chat and Messaging Pipeline

The following diagram bridges natural language inputs from the chat operator interface to concrete code entities and server endpoints in the codebase.

```mermaid
graph TD
    UserChatInput[""UserChatInput""] -->|Triggers| ChatComposer[""ChatComposer""]
    ChatComposer -->|Calls| SkillMsg[""packages/web/src/experiments/console/skills/messages.ts""]
    SkillMsg -->|Issues HTTP POST| ServerRoute[""/api/conversations/:id/messages""]
    ServerRoute -->|Invokes| OrchestratorAgent[""OrchestratorAgent""]
    OrchestratorAgent -->|Streams via SSE| SSEReader[""useRunStreamSSE()""]
    SSEReader -->|Normalizes via| EventMapper[""toRunEvent()""]
    EventMapper -->|Renders| StreamUI[""RunStream / ChatStream""]
```

Sources: [packages/web/src/experiments/console/primitives/event.ts:150-200](), [packages/web/src/experiments/console/README.md:20-27]()

## Console Routes

The Console UI is structured around specific task-oriented views mapped in `ConsoleApp.tsx` and documented in the experiment README [packages/web/src/experiments/console/README.md:8-17]():

| Route | View | Scope |
| :--- | :--- | :--- |
| `/console` | Runs View | Global (all runs across projects) [packages/web/src/experiments/console/README.md:8-8]() |
| `/console/settings` | Global Settings | Installation-wide AI/System config [packages/web/src/experiments/console/README.md:9-9]() |
| `/console/builder` | Workflow Builder | Project picker + workflow editor [packages/web/src/experiments/console/README.md:10-10]() |
| `/console/builder/:name` | Workflow Builder | Editing specific workflow (`?project=<id>`) [packages/web/src/experiments/console/README.md:11-12]() |
| `/console/r/:runId` | Run Detail | Run detail without requiring a project URL [packages/web/src/experiments/console/README.md:13-13]() |
| `/console/p/:projectId` | Project Runs | Project-scoped runs [packages/web/src/experiments/console/README.md:14-14]() |
| `/console/p/:projectId/chat` | Project Chat | Project operator chat [packages/web/src/experiments/console/README.md:15-15]() |
| `/console/p/:projectId/r/:runId` | Run Detail | Project-scoped run detail [packages/web/src/experiments/console/README.md:16-16]() |

Sources: [packages/web/src/experiments/console/README.md:8-17]()

## Skill API and Mutation Surface

The Skill API provides a typed interface for all mutations, abstracting underlying HTTP requests (`packages/web/src/experiments/console/lib/http.ts`) to the Archon server.

*   **`skills/settings.ts`**: Manages installation-wide configuration via cache keys (`K.config`) [packages/web/src/experiments/console/store/keys.ts:1-30](). It includes functions like `getConfig`, `updateTiers`, `updateAliases`, `updateAssistantConfig`, and `updateUserTiers`.
*   **`skills/providerKeys.ts`**: Handles per-user API key management and OAuth flows, including `listProviderKeys` and `updateProviderKey`.
*   **`skills/workflows.ts`**: Handles workflow discovery (`listWorkflows`), graph introspection (`getWorkflowGraph`), and CRUD mutations (`loadWorkflow`, `saveWorkflow`, `deleteWorkflow`).

Sources: [packages/web/src/experiments/console/skills/index.ts:1-10](), [packages/web/src/experiments/console/store/keys.ts:1-30]()

## Settings Panels and AI Identity

The `SettingsPage` organizes configuration into discrete panels supporting installation-wide and per-user settings [packages/web/src/experiments/console/routes/SettingsPage.tsx:1-37]():

*   **Model Tiers**: Maps `small`, `medium`, and `large` abstract tiers to provider models via `ModelTiersPanel`. It uses `seedTiers` to initialize the form state and `buildTiersUpdate` to prepare data for saving.
*   **Aliases**: Manages custom `@name` refs for workflows via `AliasesPanel`. It uses `seedAliasRows` and `buildAliasesUpdate` for form management and saving.
*   **Agents**: Manages per-agent credentials and subscription logins through `AgentsPanel`.
*   **Assistant Config & System / GitHub Identity**: Configures default assistant behaviours, system diagnostics, and GitHub integration via `AssistantConfigPanel`, `SystemPanel`, and `GithubIdentityPanel`.

```mermaid
erDiagram
    UserAiPrefs ||--o{ ModelTiersPanel : "overrides"
    UserAiPrefs ||--o{ AliasesPanel : "overrides"
    SafeConfigTiers ||--o{ ModelTiersPanel : "configures"
    SystemPanel ||--o{ HealthCache : "reads K.health"
```

Sources: [packages/web/src/experiments/console/routes/SettingsPage.tsx:1-37]()

## Archon Studio Builder (Variant Registry & YAML Round-Trip)

The `builder/` subtree provides a visual workflow editor designed around a strict round-trip model where YAML definitions can be loaded into state and serialized back without data loss.

*   **Variant Registry (`builder/variants/registry.ts`)**: Categorizes workflow nodes into variants (e.g., `prompt`, `loop`, `approval`, `wait`, `script`, `bash`, `command`) to provide specific editor components and schema validation rules.
*   **Round-trip Converters (`from-workflow.ts` & `to-workflow.ts`)**: Parse wire workflow definitions (`WireWorkflowDefinition`) into internal builder models and serialize them back, ensuring optional keys like `until`, `until_field`, or sub-block properties are strictly preserved.
*   **Connected Builder (`BuilderConnected.tsx`)**: Resolves project CWD, loads real workflows via `loadWorkflow`, renders `BuilderPage`, and persists edits through `saveWorkflow`.

Sources: [packages/web/src/experiments/console/README.md:25-27]()

## Run Event Normalization and Execution Primitives

The Console normalizes raw server payloads and event streams into structured types via `toRun` (`primitives/run.ts`) [packages/web/src/experiments/console/primitives/run.ts:143-176]() and `toRunEvent` (`primitives/event.ts`) [packages/web/src/experiments/console/primitives/event.ts:155-200]().

*   **`Run` Primitives**: Standardizes run status, origin, active nodes, cost tracking (`costUsd`), and approval/wait metadata [packages/web/src/experiments/console/primitives/run.ts:20-102](). The `normalizeOrigin` function handles mapping various platform types to a `RunOrigin` [packages/web/src/experiments/console/primitives/run.ts:161-175](). The `runDetailPath` helper constructs the correct URL for a run's detail page, handling both project-scoped and projectless runs [packages/web/src/experiments/console/primitives/run.ts:104-110]().
*   **`RunEvent` Primitives**: Flattens raw `workflow_events` table rows into distinct event types (`text`, `tool_call`, `artifact`, `node_transition`, `approval`, `error`, `system`) [packages/web/src/experiments/console/primitives/event.ts:11-18](). For instance, `node_completed` events extract `duration_ms`, `cost_usd`, and usage metrics [packages/web/src/experiments/console/primitives/event.ts:175-200](). The `NODE_TRANSITION_BY_EVENT` map handles various node transition event types [packages/web/src/experiments/console/primitives/event.ts:155-161]().

### Natural Language Space to Code Entity Space: Event Stream Normalization

The following diagram maps raw database events to the client-side event primitives and UI rendering boundaries.

```mermaid
graph TD
    RawWorkflowEvent[""RawWorkflowEvent (workflow_events DB table)""] -->|Passed to| ToRunEvent[""toRunEvent() in primitives/event.ts""]
    ToRunEvent -->|Matches et === node_completed| NodeTransitionEvent[""NodeTransitionEvent (transition: completed)""]
    ToRunEvent -->|Matches et === tool_called| ToolCallEvent[""ToolCallEvent (tool: name, args)""]
    NodeTransitionEvent -->|Fed into| RunStreamComp[""RunStream component in RunStream.tsx""]
    ToolCallEvent -->|Fed into| RunStreamComp
```

Sources: [packages/web/src/experiments/console/primitives/event.ts:11-200](), [packages/web/src/experiments/console/primitives/run.ts:20-110,161-175](), [packages/web/src/experiments/console/components/RunStream.tsx:1-34]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [packages/core/src/config/config-loader.test.ts](packages/core/src/config/config-loader.test.ts)
- [packages/core/src/config/config-loader.ts](packages/core/src/config/config-loader.ts)
- [packages/core/src/config/config-types.ts](packages/core/src/config/config-types.ts)
- [packages/docs-web/src/content/docs/reference/configuration.md](packages/docs-web/src/content/docs/reference/configuration.md)
- [packages/docs-web/src/content/docs/reference/security.md](packages/docs-web/src/content/docs/reference/security.md)
- [packages/paths/src/telemetry.test.ts](packages/paths/src/telemetry.test.ts)
- [packages/paths/src/telemetry.ts](packages/paths/src/telemetry.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)

</details>



The Configuration page serves as an overview of Archon's layered configuration system, which balances global user preferences, project-specific requirements, run-scoped overrides, and environment variables. This system ensures that AI agents operate with the correct context, model tiers, credentials, and constraints across various execution environments.

For detailed information on specific configuration subsystems, see the child pages:
- [Project and Run Configuration](#8.1) — Document the config schema, `RepoConfigLoader`, run-config sparse layers, and inheritance into worktrees [packages/docs-web/src/content/docs/reference/configuration.md:1-127]().
- [Codebase Registration and Environment Variables](#8.2) — Document codebase registration, codebases table, env management endpoints, `allow_env_keys`, and per-user AI prefs [packages/docs-web/src/content/docs/reference/configuration.md:1-127]().

## Configuration Hierarchy and Priority

Settings are evaluated through a strict priority cascade where later layers override earlier ones. The core merge logic is managed by configuration loading utilities [packages/core/src/config/config-loader.ts:1-18]().

1. **Built-in Defaults**: Sensible built-in defaults [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
2. **Global Config**: User-wide preferences stored at `~/.archon/config.yaml` [packages/docs-web/src/content/docs/reference/configuration.md:16-31]().
3. **Repo Config**: Project-specific settings defined in `.archon/config.yaml` [packages/docs-web/src/content/docs/reference/configuration.md:35-43]().
4. **Environment Variables**: Process-level overrides [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
5. **Per-user AI Preferences**: Personal assistant selections, tiers, and custom aliases for the acting user [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
6. **Run-scoped Config**: Sparse configuration layers supplied via `--config` files for a single invocation [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
7. **Explicit Model Bindings**: Direct CLI flags or API parameters like `--model` [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().

**Diagram: Configuration Resolution and Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        DEFAULTS["Built-in Defaults"]
        GLOBAL["Global YAML ~/.archon/config.yaml"]
        REPO["Repo YAML .archon/config.yaml"]
        ENV_VARS["Environment Variables"]
        USER_AI_PREFS["Per-user AI preferences"]
        RUN_CONFIG["Run config --config"]
        EXPLICIT_MODEL["Explicit run model bindings --model"]
    end

    subgraph "Code Entity Space"
        LOADER["packages/core/src/config/config-loader.ts: loadConfig()"]
        TYPES["packages/core/src/config/config-types.ts: MergedConfig"]
        VALIDATOR["packages/workflows/src/model-validation.ts: buildAiProfile()"]
    end

    DEFAULTS --> LOADER
    GLOBAL --> LOADER
    REPO --> LOADER
    ENV_VARS --> LOADER
    USER_AI_PREFS --> LOADER
    RUN_CONFIG --> LOADER
    EXPLICIT_MODEL --> LOADER
    LOADER --> TYPES
    TYPES --> VALIDATOR
```

Sources: [packages/core/src/config/config-loader.ts:1-18](), [packages/docs-web/src/content/docs/reference/configuration.md:45-56]()

## Configuration Layers and Layouts

Archon divides persistent configuration between user-level home directories and repository roots.

### User-Level Configuration (~/.archon/)
The user home directory contains global defaults, active workspaces, workflow definitions, logs, and SQLite state when PostgreSQL is not configured. Global settings such as `defaultAssistant`, streaming modes for chat adapters, and default concurrency limits reside in `~/.archon/config.yaml` [packages/core/src/config/config-types.ts:143-199](). Credentials and environment variables are also managed here via `~/.archon/.env` [.env.example:1-40]().

### Repository-Level Configuration (.archon/)
Repositories self-document their operational boundaries via `.archon/config.yaml`, specifying worktree parameters, documentation paths, and project-specific execution rules [packages/docs-web/src/content/docs/reference/configuration.md:35-43]().

### Run-Scoped Configuration
For individual workflow executions, temporary or sparse config layers can be injected without altering persistent files. Using flags like `--config <path>` or explicit model options merges runtime options directly into the execution context [packages/docs-web/src/content/docs/reference/configuration.md:45-57]().

Sources: [packages/core/src/config/config-types.ts:143-199](), [packages/docs-web/src/content/docs/reference/configuration.md:35-57](), [.env.example:1-40]()

## Model Aliases, Tiers, and User Preferences

Workflows decouple model strings by referencing abstract tiers (`small`, `medium`, `large`) or custom aliases (`@mini`, `@reasoning`) [packages/core/src/config/config-types.ts:162-174](). These configurations are validated and normalized into runtime profiles by model validation layers [packages/core/src/config/config-loader.ts:18](), specifically via `buildAiProfile()` [packages/core/src/config/config-loader.ts:18]().

User-specific preferences override static files by storing personalized tiers and aliases within database models. The `tiers:` block in `~/.archon/config.yaml` can be configured globally or per user [packages/core/src/config/config-types.ts:162-174]().

**Diagram: Model Tier Resolution Architecture**

```mermaid
graph LR
    subgraph "Natural Language Space"
        WFLOW_REF["Workflow model ref: 'large' or '@mini'"]
        USER_AI_SETTINGS["User AI Settings Panel / CLI"]
        GLOBAL_CONFIG_YAML["~/.archon/config.yaml"]
        REPO_CONFIG_YAML[".archon/config.yaml"]
        RUN_CONFIG_FILE["Run-scoped --config file"]
        CLI_MODEL_FLAG["CLI --model flag"]
    end

    subgraph "Code Entity Space"
        LOADER["packages/core/src/config/config-loader.ts: loadConfig()"]
        MODEL_VALIDATION["packages/workflows/src/model-validation.ts: buildAiProfile()"]
        PROVIDER_REGISTRY["packages/core/src/providers/register-host-providers.ts: registerHostProviders()"]
    end

    GLOBAL_CONFIG_YAML --> LOADER
    REPO_CONFIG_YAML --> LOADER
    USER_AI_SETTINGS --> LOADER
    RUN_CONFIG_FILE --> LOADER
    CLI_MODEL_FLAG --> LOADER
    LOADER --> MODEL_VALIDATION
    WFLOW_REF --> MODEL_VALIDATION
    MODEL_VALIDATION --> PROVIDer_REGISTRY["packages/core/src/providers/register-host-providers.ts"]
```

Sources: [packages/core/src/config/config-loader.ts:18](), [packages/core/src/config/config-types.ts:162-174]()

## Related Child Pages

- For detailed configuration schemas, validation rules, and worktree inheritance, see [Project and Run Configuration](#8.1).
- For database tables, environment variable allowlists (`allow_env_keys`), and codebase registration flows, see [Codebase Registration and Environment Variables](#8.2).

Sources: [packages/docs-web/src/content/docs/reference/configuration.md:1-127]()

---

# Page: Project and Run Configuration

# Project and Run Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [packages/cli/src/bundled-skill.ts](packages/cli/src/bundled-skill.ts)
- [packages/cli/src/commands/setup-spawn.test.ts](packages/cli/src/commands/setup-spawn.test.ts)
- [packages/cli/src/commands/setup-spawn.ts](packages/cli/src/commands/setup-spawn.ts)
- [packages/cli/src/commands/setup.test.ts](packages/cli/src/commands/setup.test.ts)
- [packages/cli/src/commands/setup.ts](packages/cli/src/commands/setup.ts)
- [packages/cli/src/commands/skill.test.ts](packages/cli/src/commands/skill.test.ts)
- [packages/cli/src/commands/skill.ts](packages/cli/src/commands/skill.ts)
- [packages/core/src/config/config-loader.test.ts](packages/core/src/config/config-loader.test.ts)
- [packages/core/src/config/config-loader.ts](packages/core/src/config/config-loader.ts)
- [packages/core/src/config/config-types.ts](packages/core/src/config/config-types.ts)
- [packages/core/src/config/run-config.test.ts](packages/core/src/config/run-config.test.ts)
- [packages/core/src/config/run-config.ts](packages/core/src/config/run-config.ts)
- [packages/docs-web/src/content/docs/guides/mcp-servers.md](packages/docs-web/src/content/docs/guides/mcp-servers.md)
- [packages/docs-web/src/content/docs/guides/skills.md](packages/docs-web/src/content/docs/guides/skills.md)
- [packages/docs-web/src/content/docs/reference/configuration.md](packages/docs-web/src/content/docs/reference/configuration.md)
- [packages/docs-web/src/content/docs/reference/security.md](packages/docs-web/src/content/docs/reference/security.md)
- [packages/paths/src/telemetry.test.ts](packages/paths/src/telemetry.test.ts)
- [packages/paths/src/telemetry.ts](packages/paths/src/telemetry.ts)
- [packages/providers/src/claude/config.ts](packages/providers/src/claude/config.ts)
- [packages/providers/src/codex/config.ts](packages/providers/src/codex/config.ts)
- [packages/providers/src/community/copilot/config.ts](packages/providers/src/community/copilot/config.ts)
- [packages/providers/src/community/copilot/registration.ts](packages/providers/src/community/copilot/registration.ts)
- [packages/providers/src/community/opencode/config.ts](packages/providers/src/community/opencode/config.ts)
- [packages/providers/src/community/opencode/registration.ts](packages/providers/src/community/opencode/registration.ts)
- [packages/providers/src/community/pi/config.test.ts](packages/providers/src/community/pi/config.test.ts)
- [packages/providers/src/community/pi/config.ts](packages/providers/src/community/pi/config.ts)
- [packages/providers/src/community/pi/registration.ts](packages/providers/src/community/pi/registration.ts)
- [packages/providers/src/mcp/config.ts](packages/providers/src/mcp/config.ts)
- [packages/providers/src/shared/run-config.ts](packages/providers/src/shared/run-config.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/workflows/src/model-validation.test.ts](packages/workflows/src/model-validation.test.ts)
- [packages/workflows/src/model-validation.ts](packages/workflows/src/model-validation.ts)
- [packages/workflows/src/schemas/model-binding.ts](packages/workflows/src/schemas/model-binding.ts)
- [packages/workflows/src/schemas/run-config.ts](packages/workflows/src/schemas/run-config.ts)

</details>



## Purpose and Scope

Archon uses a layered configuration system to manage project-specific settings, user preferences, and environment overrides. The primary configuration files are `~/.archon/config.yaml` for global settings and `.archon/config.yaml` for repository-specific settings [packages/docs-web/src/content/docs/reference/configuration.md:16-43](). This system dictates how AI agents interact with codebases, specifying base branches for git worktrees, documentation paths, allowed environment keys (`allow_env_keys`), Model Context Protocol (MCP) servers, and assistant tier/alias mappings [packages/docs-web/src/content/docs/reference/configuration.md:1-127]().

Sources:
- [packages/docs-web/src/content/docs/reference/configuration.md:1-127]()

---

## Configuration Hierarchy and Loading

Configuration is aggregated across multiple ordered layers through `config-loader.ts`, where later sources override earlier ones [packages/core/src/config/config-loader.ts:1-18]():

1. **Defaults**: Built-in system defaults [packages/docs-web/src/content/docs/reference/configuration.md:46-49]().
2. **Global Config**: User-wide preferences stored at `~/.archon/config.yaml` [packages/docs-web/src/content/docs/reference/configuration.md:30-49]().
3. **Repository Config**: Project-specific settings at `.archon/config.yaml` [packages/docs-web/src/content/docs/reference/configuration.md:42-51]().
4. **Environment Variables**: Process-level overrides [packages/docs-web/src/content/docs/reference/configuration.md:52-52]().
5. **Per-user AI preferences**: Personal assistant selections, tiers, and aliases stored per user [packages/docs-web/src/content/docs/reference/configuration.md:53-53]().
6. **Run config**: Sparse layers supplied for a single run via `--config` [packages/docs-web/src/content/docs/reference/configuration.md:54-54]().
7. **Explicit run model bindings**: Repeatable `--model` flags or HTTP `tiers`/`aliases` parameters [packages/docs-web/src/content/docs/reference/configuration.md:55-55]().

### Config Loading & Resolution Pipeline

```mermaid
graph TD
    subgraph "Code Entity Space"
        Defaults["Internal Defaults"]
        Global["loadGlobalConfig()"]
        Repo["loadRepoConfig()"]
        Merge["loadConfig()"]
        RunConfig["parseWorkflowRunConfig()"]
        Profile["buildAiProfile()"]
    end

    Defaults --> Merge
    Global --> Merge
    Repo --> Merge
    Merge --> RunConfig
    RunConfig --> Profile
```

Sources:
- [packages/core/src/config/config-loader.ts:1-18]()
- [packages/docs-web/src/content/docs/reference/configuration.md:45-56]()

---

## Schema Definition (`GlobalConfig` and `RepoConfig`)

The configuration structure is strongly typed using Zod and TypeScript interfaces in `config-types.ts` and validated via `RepoConfigLoader` [packages/core/src/config/config-types.ts:1-320]().

### Repository Configuration (`RepoConfig`)
Located at `.archon/config.yaml`, it defines project parameters:
- `assistant`: Default assistant for the repo [packages/core/src/config/config-types.ts:204-204]().
- `assistants`: Assistant-specific parameter defaults [packages/core/src/config/config-types.ts:209-209]().
- `worktree`: Git worktree provisioning options, including `baseBranch`, `copyFiles`, and `path` [packages/core/src/config/config-types.ts:251-293]().
- `docs.path`: Location of documentation files [packages/core/src/config/config-types.ts:304-304]().
- `allow_env_keys`: Whitelist of environment variables permitted to pass to subprocesses [packages/core/src/config/config-types.ts:314-314]().
- `mcpServers`: Map of Model Context Protocol server definitions [packages/core/src/config/config-types.ts:320-320]().
- `tiers` & `aliases`: Model tier overrides (`small`, `medium`, `large`) and custom `@` aliases [packages/core/src/config/config-types.ts:212-215]().

### Global Configuration (`GlobalConfig`)
Located at `~/.archon/config.yaml`, it defines operator-wide preferences:
- `store`: Workflow storage backend (`database` or `files`) [packages/core/src/config/config-types.ts:144-144]()
- `botName`: Display name for agent interactions [packages/core/src/config/config-types.ts:147-147]()
- `defaultAssistant`: Fallback provider ID [packages/core/src/config/config-types.ts:153-153]()
- `streaming`: Platform-specific output modes (`stream` vs `batch`) [packages/core/src/config/config-types.ts:178-178]()
- `concurrency`: Global limits like `maxConversations` [packages/core/src/config/config-types.ts:189-195]()

Sources:
- [packages/core/src/config/config-types.ts:1-320]()
- [packages/docs-web/src/content/docs/reference/configuration.md:65-127]()

---

## AI Profile and Model Resolution

Model selection maps abstract identifiers (such as tier keywords `small`, `medium`, `large` or custom aliases like `@cheap`) to concrete provider/model configurations. This is handled by `model-validation.ts` [packages/workflows/src/model-validation.ts:1-23]().

### Model Resolution & Validation Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        ProfileBuilder["buildAiProfile()"]
        Resolver["resolveModelSpec()"]
        Validator["normalizeStrictRunModelPreset()"]
        ErrorClass["RunModelPresetValidationError"]
    end

    subgraph "Data Sources"
        TierDefaults["tier-defaults.json"]
        GlobalTiers["GlobalConfig.tiers"]
        RepoTiers["RepoConfig.tiers"]
    end

    TierDefaults --> ProfileBuilder
    GlobalTiers --> ProfileBuilder
    RepoTiers --> ProfileBuilder
    ProfileBuilder --> Resolver
    Resolver --> Validator
    Validator -->|Failure| ErrorClass
    Validator -->|Success| ValidPreset["ModelAliasPreset"]
```

The function `buildAiProfile()` builds a unified AI profile by layering built-in tier defaults (`tier-defaults.json`), global tiers/aliases, repo tiers/aliases, and user overrides from the database [packages/workflows/src/model-validation.test.ts:41-178](). Strict validation guards against invalid models or unsupported effort settings using `normalizeStrictRunModelPreset()` [packages/workflows/src/model-validation.ts:167-195]().

Sources:
- [packages/workflows/src/model-validation.ts:1-195]()
- [packages/workflows/src/model-validation.test.ts:41-178]()

---

## Run-Config Sparse Layers

Archon supports sparse, per-run configuration overrides passed via `--config <path>` or API parameters [packages/docs-web/src/content/docs/reference/configuration.md:54-57](). The function `parseWorkflowRunConfig` in `run-config.ts` processes these ephemeral layers, rejecting process-scoped or early-bound keys (such as `commands`, `worktree`, `container`, or `concurrency`) which cannot be mutated at run invocation time [packages/core/src/config/run-config.ts:28-73]().

Semantic checks performed by `normalizeRunConfigSemantics()` ensure that specified assistant providers are registered in the global `ProviderRegistry` and that model presets conform to provider capabilities [packages/core/src/config/run-config.ts:98-183]().

Sources:
- [packages/core/src/config/run-config.ts:28-183]()
- [packages/docs-web/src/content/docs/reference/configuration.md:54-57]()

---

## Inheritance and Overrides in Worktrees

When a workflow initializes an isolated worktree environment, configuration properties are inherited to configure the runtime workspace:
- `worktree.baseBranch` is evaluated to determine the base commit reference or git branch.
- `worktree.copyFiles` specifies git-ignored paths (such as `.env` or local configuration overrides) that must be manually copied from the source repository into the newly created worktree so that runtime tools and agents have access to necessary local context [.archon/config.yaml:1-10]().

Sources:
- [.archon/config.yaml:1-10]()
- [packages/core/src/config/config-types.ts:251-258]()

---

# Page: Codebase Registration and Environment Variables

# Codebase Registration and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/ai-tier-output.ts](packages/cli/src/commands/ai-tier-output.ts)
- [packages/cli/src/commands/ai.test.ts](packages/cli/src/commands/ai.test.ts)
- [packages/cli/src/commands/ai.ts](packages/cli/src/commands/ai.ts)
- [packages/cli/src/commands/setup-ai.ts](packages/cli/src/commands/setup-ai.ts)
- [packages/cli/src/commands/setup-env.test.ts](packages/cli/src/commands/setup-env.test.ts)
- [packages/cli/src/commands/workflow-abandon-output.ts](packages/cli/src/commands/workflow-abandon-output.ts)
- [packages/cli/src/commands/workflow-codebase-resolution.integration.spec.ts](packages/cli/src/commands/workflow-codebase-resolution.integration.spec.ts)
- [packages/cli/src/commands/workflow-run-owned.ts](packages/cli/src/commands/workflow-run-owned.ts)
- [packages/cli/src/test-support/workflow-command-harness.ts](packages/cli/src/test-support/workflow-command-harness.ts)
- [packages/cli/src/utils/detached-node-cli.integration.spec.ts](packages/cli/src/utils/detached-node-cli.integration.spec.ts)
- [packages/core/src/db/codebase-registration.integration.test.ts](packages/core/src/db/codebase-registration.integration.test.ts)
- [packages/core/src/db/codebases.test.ts](packages/core/src/db/codebases.test.ts)
- [packages/core/src/db/codebases.ts](packages/core/src/db/codebases.ts)
- [packages/core/src/handlers/clone-security.integration.test.ts](packages/core/src/handlers/clone-security.integration.test.ts)
- [packages/core/src/handlers/clone.test.ts](packages/core/src/handlers/clone.test.ts)
- [packages/core/src/handlers/clone.ts](packages/core/src/handlers/clone.ts)
- [packages/core/src/handlers/commands/workflow-runs.test.ts](packages/core/src/handlers/commands/workflow-runs.test.ts)
- [packages/core/src/handlers/commands/workflow-runs.ts](packages/core/src/handlers/commands/workflow-runs.ts)
- [packages/core/src/handlers/register-storage-collisions.integration.test.ts](packages/core/src/handlers/register-storage-collisions.integration.test.ts)
- [packages/core/src/operations/workflow/cancel.test.ts](packages/core/src/operations/workflow/cancel.test.ts)
- [packages/core/src/operations/workflow/cancel.ts](packages/core/src/operations/workflow/cancel.ts)
- [packages/core/src/operations/workflow/test-harness.ts](packages/core/src/operations/workflow/test-harness.ts)
- [packages/core/src/services/cleanup/run-worktree.ts](packages/core/src/services/cleanup/run-worktree.ts)
- [packages/core/src/services/codebase-checkout-resolver.ts](packages/core/src/services/codebase-checkout-resolver.ts)
- [packages/core/src/services/project-registration-identity.ts](packages/core/src/services/project-registration-identity.ts)
- [packages/core/src/workflows/file-host.test.ts](packages/core/src/workflows/file-host.test.ts)
- [packages/core/src/workflows/file-host.ts](packages/core/src/workflows/file-host.ts)
- [packages/core/src/workflows/host-store.ts](packages/core/src/workflows/host-store.ts)
- [packages/workflows/src/bundled-script-materialization.test.ts](packages/workflows/src/bundled-script-materialization.test.ts)
- [packages/workflows/src/container-context.ts](packages/workflows/src/container-context.ts)
- [packages/workflows/src/dag/nodes/agent/dispatch.ts](packages/workflows/src/dag/nodes/agent/dispatch.ts)
- [packages/workflows/src/graph-plan.test.ts](packages/workflows/src/graph-plan.test.ts)
- [packages/workflows/src/graph-plan.ts](packages/workflows/src/graph-plan.ts)
- [packages/workflows/src/loader/dag-structure.ts](packages/workflows/src/loader/dag-structure.ts)
- [packages/workflows/src/provider-events.test.ts](packages/workflows/src/provider-events.test.ts)
- [packages/workflows/src/provider-events.ts](packages/workflows/src/provider-events.ts)
- [packages/workflows/src/run-dispatch.ts](packages/workflows/src/run-dispatch.ts)
- [packages/workflows/src/script-discovery.test.ts](packages/workflows/src/script-discovery.test.ts)
- [packages/workflows/src/script-discovery.ts](packages/workflows/src/script-discovery.ts)

</details>



## Purpose and Scope

This page documents the lifecycle of codebase registration in Archon, the underlying database schema for repository management (`remote_agent_codebases`), checkout and path resolution mechanisms (`findCodebaseForCheckoutPath`), environment variable management, `allow_env_keys` configuration, `cwd` validation rules, and per-user AI preferences and credential vaults.

---

## Codebase Registration Flow

Archon supports registration of both local host directories and remote Git repositories. Registration logic is centralized in `packages/core/src/handlers/clone.ts` and database persistence is handled in `packages/core/src/db/codebases.ts`.

### Registration Mechanisms

1. **Local Path Registration**: Links an existing local directory or non-Git folder on the host machine. If a path starts with `~`, `/`, or `.`, it is normalized and registered in place via `registerRepository` or `registerFolder` [packages/core/src/handlers/clone.ts:135-139]().
2. **Remote Clone (`cloneRepository`)**: Clones a remote Git repository into the structured Archon workspaces directory (`~/.archon/workspaces/[owner]/[repo]/source`) [packages/core/src/handlers/clone.ts:15-29]().
3. **Project Identity & Name Allocation**: Project names are allocated and claimed via `claimProjectName` and `allocateProjectName` to prevent namespace collisions [packages/core/src/handlers/clone.ts:157-162]().

Diagram: Codebase Registration Code Entity Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["CLI Registration Command"]
        WEB["Web UI Register Form"]
    end

    subgraph "CodeEntitySpace"
        API_CLONE["packages/core/src/handlers/clone.ts:cloneRepository"]
        API_FOLDER["packages/core/src/handlers/clone.ts:registerFolder"]
        API_REPO["packages/core/src/handlers/clone.ts:registerRepository"]
        DB_CREATE["packages/core/src/db/codebases.ts:createCodebase"]
        DB_INSERT["packages/core/src/db/codebases.ts:insertCodebase"]
    end

    CLI -->| "URL or Path" | API_CLONE
    CLI -->| "Folder Path" | API_FOLDER
    WEB -->| "Project Path" | API_REPO
    API_CLONE --> DB_CREATE
    API_FOLDER --> DB_CREATE
    API_REPO --> DB_CREATE
    DB_CREATE --> DB_INSERT
```
Sources: [packages/core/src/handlers/clone.ts:135-162](), [packages/core/src/db/codebases.ts:61-122]()

### Path Validation and Security

Archon enforces strict path absolute checks and canonicalization before any write or read operation:
- **`assertAbsoluteDefaultCwd`**: Validates that every registered codebase default working directory is an absolute path [packages/core/src/db/codebases.ts:37-40](). If a relative or invalid path is passed, an `InvalidCodebaseDefaultCwdError` is thrown [packages/core/src/db/codebases.test.ts:83-88]().
- **`canonicalizeProjectPath`**: Resolves symbolic links and absolute paths [packages/core/src/handlers/clone.ts:49]().

Sources: [packages/core/src/db/codebases.ts:37-40](), [packages/core/src/db/codebases.test.ts:83-88](), [packages/core/src/handlers/clone.ts:47-49]()

---

## Database Schema: `remote_agent_codebases`

The `remote_agent_codebases` table tracks registered projects. Database operations are managed via `packages/core/src/db/codebases.ts`.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | UUID | Primary key. |
| `name` | TEXT | Project name (e.g., `owner/repo`) [packages/core/src/db/codebases.ts:49](). |
| `repository_url` | TEXT | Remote repository URL [packages/core/src/db/codebases.ts:103](). |
| `default_cwd` | TEXT | Canonical absolute local path [packages/core/src/db/codebases.ts:103](). |
| `default_branch` | TEXT | Primary branch for the repo [packages/core/src/db/codebases.ts:103](). |
| `ai_assistant_type` | TEXT | Default AI assistant (e.g., `claudes`, `codex`) [packages/core/src/db/codebases.ts:109](). |
| `kind` | TEXT | `'repo'` for Git repositories, `'folder'` for local directories [packages/core/src/db/codebases.ts:110](). |
| `commands` | JSONB/TEXT | Serialized map of discovered slash commands [packages/core/src/db/codebases.ts:155-162](). |

Administrative functions like `listCodebaseRegistrations` query stored metadata safely even when paths are malformed, allowing inspection and repair [packages/core/src/db/codebases.ts:47-52]().

Sources: [packages/core/src/db/codebases.ts:47-52](), [packages/core/src/db/codebases.ts:103-110](), [packages/core/src/db/codebases.ts:155-162]()

---

## Checkout Resolution and Path Mapping

When workflows execute or commands target a specific working path, Archon uses checkout resolution services (`packages/core/src/services/codebase-checkout-resolver.ts`) to map host directories back to their registered codebase entity.

- **`findCodebaseForCheckoutPath`**: Resolves a checkout without remote or branch inference [packages/core/src/services/codebase-checkout-resolver.ts:33-43](). Exact registrations match first. Linked worktrees are resolved via primary checkout pointers or shared common Git directories [packages/core/src/services/codebase-checkout-resolver.ts:53-88]().
- **`resolveCodebaseForPath`**: Inspects parent directory path prefixes and Git root boundaries (`findRepoRoot`) to return both the owning codebase and repository root [packages/core/src/services/codebase-checkout-resolver.ts:106-139]().

Sources: [packages/core/src/services/codebase-checkout-resolver.ts:33-139]()

---

## Environment and Credential Management

Archon manages environment variables, project configuration flags (`allow_env_keys`), and per-user AI preferences.

### Environment Management and Security Gates

- **`allow_env_keys`**: A project-level configuration key in `.archon/config.yaml` that controls which custom environment keys are permitted to pass into execution sandboxes and agent environments.
- **Environment Loading & Isolation**: Environment files are loaded securely, refusing to overwrite protected host environment keys (such as `PATH`, `HOME`, and `ARCHON_HOME`) from untrusted repository scopes.

### Per-User AI Preferences and Vaults (`archon ai`)

The CLI interface `packages/cli/src/commands/ai.ts` provides management for per-user provider API keys and model preferences:
- **`aiKeySetCommand`**: Reads an API key securely from a masked prompt or piped stdin (never from argv) and stores it in the encrypted user credential vault [packages/cli/src/commands/ai.ts:130-174]().
- **Configuration vs Credentials**: Tier presets, model aliases, and default assistant choices (`aiTierSetCommand`, `aiAliasSetCommand`, `aiDefaultCommand`) configure user preferences or global `~/.archon/config.yaml` settings without storing raw secrets [packages/cli/src/commands/ai.ts:7-12]().

Diagram: AI Credential and Preference Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_AI["archon ai key set / tier set"]
    end

    subgraph "CodeEntitySpace"
        CLI_HANDLER["packages/cli/src/commands/ai.ts:aiKeySetCommand"]
        RESOLVE_USER["packages/cli/src/commands/ai.ts:resolveUser"]
        PERSIST_KEY["packages/core/src/services/vault (persistProviderApiKey)"]
    end

    CLI_AI --> CLI_HANDLER
    CLI_HANDLER --> RESOLVE_USER
    RESOLVE_USER --> PERSIST_KEY
```
Sources: [packages/cli/src/commands/ai.ts:7-174](), [packages/core/src/db/codebases.ts:1-122]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.user.example](Dockerfile.user.example)
- [deploy/.env.example](deploy/.env.example)
- [deploy/Dockerfile.user.example](deploy/Dockerfile.user.example)
- [deploy/cloud-init.yml](deploy/cloud-init.yml)
- [deploy/docker-compose.override.example.yml](deploy/docker-compose.override.example.yml)
- [deploy/docker-compose.yml](deploy/docker-compose.yml)
- [docker-compose.override.example.yml](docker-compose.override.example.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [packages/docs-web/src/content/docs/deployment/docker.md](packages/docs-web/src/content/docs/deployment/docker.md)
- [scripts/docker-entrypoint.test.ts](scripts/docker-entrypoint.test.ts)

</details>



Archon provides flexible deployment options ranging from single-binary local execution to multi-container cloud deployments with automatic HTTPS, secure authentication, and non-root execution boundaries. This page serves as a high-level overview of the deployment ecosystem, linking to specialized child pages for technical implementation details.

## Deployment Ecosystem Overview

Archon can be operated in three primary modes depending on the environment and use case:

| Mode | Target Environment | Database | Key Components |
| :--- | :--- | :--- | :--- |
| **Local Binary** | Developer Workstation | SQLite | Single `archon` binary compiled via `bun build --compile` |
| **Docker (Local)** | Workstation / Home Lab | SQLite / Postgres | `docker-compose.yml` (default profile) [docker-compose.yml:39-64]() |
| **Cloud / VPS** | Production Server | PostgreSQL | Docker Compose, Caddy (HTTPS), Auth Service [docker-compose.yml:69-128]() |

### 9.1. Docker and Cloud Deployment
For production-grade hosting, Archon utilizes a multi-container architecture managed by Docker Compose. The deployment is orchestrated via profiles in `docker-compose.yml`:
- `with-db`: Launches a PostgreSQL 17 container bound to `remote_coding_agent` [docker-compose.yml:69-89]().
- `cloud`: Provisions a Caddy reverse proxy for automatic Let's Encrypt TLS and HTTP/3 QUIC [docker-compose.yml:94-111]().
- `auth`: Enables the standalone authentication gateway [docker-compose.yml:119-128]().

A `cloud-init.yml` script is provided in `deploy/` to automate the setup of a fresh Ubuntu/Debian VPS, including Docker installation, UFW firewall rules, swapfile allocation, and repository cloning [deploy/cloud-init.yml:35-88]().

For details, see [Docker and Cloud Deployment](#9.1).

### 9.2. Auth Service
When exposed to the public internet, the Web UI and API routes can be protected by a dedicated `auth-service` sidecar. This service handles form-based login and cookie signing using HMAC secrets. It integrates with Caddy's `forward_auth` directive to intercept incoming requests and verify session tokens before they reach the main Archon HTTP server [docker-compose.yml:119-128]().

For details, see [Auth Service](#9.2).

### 9.3. Binary Distribution and Release
Archon is distributed as a standalone, zero-dependency binary for macOS, Linux, and Windows. These binaries are compiled using Bun's compilation target (`bun build --compile`). The distribution includes automated shell scripts for Unix (`install.sh`) and PowerShell (`install.ps1`), alongside an official Homebrew formula.

For details, see [Binary Distribution and Release](#9.3).

## System Component Mapping

The following diagram bridges high-level deployment concepts to specific code entities and services defined in the repository.

```mermaid
graph TD
    subgraph "External Access"
        User["User Browser / CLI"]
        Caddy["Caddy Proxy<br/>(Caddyfile.example)"]
    end

    subgraph "Docker Stack (docker-compose.yml)"
        App["Main App<br/>(Dockerfile)"]
        Auth["Auth Service<br/>(auth-service/server.js)"]
        DB[("PostgreSQL 17<br/>(postgres)")]
    end

    subgraph "Local Execution"
        Bin["Archon Binary<br/>(bun build --compile)"]
        SQLite[("SQLite DB<br/>(archon.db)")]
    end

    User --> Caddy
    Caddy -- "forward_auth" --> Auth
    Caddy -- "proxy" --> App
    App --> DB
    
    User -- "CLI Commands" --> Bin
    Bin --> SQLite
```
Sources: [docker-compose.yml:39-128](), [packages/docs-web/src/content/docs/deployment/docker.md:39-41]()

## Environment Security and Container Boot Sequence

The Archon container is engineered for secure execution, utilizing a non-root `appuser` (UID 1001) to satisfy security requirements enforced by upstream agent toolkits like Claude Code [Dockerfile:143-147](). 

```mermaid
graph TD
    subgraph "Container Boot Sequence (docker-entrypoint.sh)"
        UID["Check UID<br/>(gosu drop to appuser)"]
        Perms["Fix Permissions<br/>(chown /.archon & /home/appuser)"]
        GitSafe["Register safe.directory<br/>(git config --global)"]
        ClaudeBin["Pin CLAUDE_BIN_PATH<br/>(glibc variant)"]
        AuthSetup["Setup Auth & Provision<br/>(bun run setup-auth)"]
    end

    subgraph "Application Runtime"
        Server["Hono Server<br/>(packages/server)"]
    end

    UID --> Perms
    Perms --> GitSafe
    GitSafe --> ClaudeBin
    ClaudeBin --> AuthSetup
    AuthSetup --> Server
```
Sources: [docker-entrypoint.sh:10-127]()

- **Privilege Management**: The `docker-entrypoint.sh` script checks if execution starts as root, fixes permissions across mounted volumes using `gosu appuser`, and registers repository paths as Git safe directories to circumvent `dubious ownership` blocks [docker-entrypoint.sh:13-78]().
- **Volume Persistence**: Two primary volumes are configured: `archon_data` mapped to `/.archon` for databases and worktrees, and `archon_user_home` mapped to `/home/appuser` to preserve AI credentials and Git configuration across container rebuilds [docker-compose.yml:47-49]().
- **Extensibility**: Operators can extend the base image locally by providing a `docker-compose.override.yml` and a custom `Dockerfile.user` to install auxiliary system packages without altering the core monorepo [docker-compose.override.example.yml:1-17](), [Dockerfile.user.example:1-37]().

Sources: [docker-entrypoint.sh:1-127](), [docker-compose.yml:47-58](), [docker-compose.override.example.yml:1-17](), [Dockerfile.user.example:1-37]()

---

# Page: Docker and Cloud Deployment

# Docker and Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/PRPs/issues/completed/issue-1168.md](.claude/PRPs/issues/completed/issue-1168.md)
- [.dockerignore](.dockerignore)
- [Caddyfile.example](Caddyfile.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.user.example](Dockerfile.user.example)
- [deploy/.env.example](deploy/.env.example)
- [deploy/Dockerfile.user.example](deploy/Dockerfile.user.example)
- [deploy/cloud-init.yml](deploy/cloud-init.yml)
- [deploy/docker-compose.override.example.yml](deploy/docker-compose.override.example.yml)
- [deploy/docker-compose.yml](deploy/docker-compose.yml)
- [docker-compose.override.example.yml](docker-compose.override.example.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [packages/adapters/src/forge/github/workflow-signal.integration.test.ts](packages/adapters/src/forge/github/workflow-signal.integration.test.ts)
- [packages/core/src/github-auth/credential-helper-install.test.ts](packages/core/src/github-auth/credential-helper-install.test.ts)
- [packages/core/src/github-auth/credential-helper-install.ts](packages/core/src/github-auth/credential-helper-install.ts)
- [packages/core/src/github-auth/git-credential-archon.sh](packages/core/src/github-auth/git-credential-archon.sh)
- [packages/core/src/handlers/forge-auth.ts](packages/core/src/handlers/forge-auth.ts)
- [packages/docs-web/src/content/docs/adapters/github-app-setup.md](packages/docs-web/src/content/docs/adapters/github-app-setup.md)
- [packages/docs-web/src/content/docs/deployment/cloud.md](packages/docs-web/src/content/docs/deployment/cloud.md)
- [packages/docs-web/src/content/docs/deployment/docker.md](packages/docs-web/src/content/docs/deployment/docker.md)
- [packages/docs-web/src/content/docs/deployment/local.md](packages/docs-web/src/content/docs/deployment/local.md)
- [packages/docs-web/src/content/docs/deployment/reverse-proxy.md](packages/docs-web/src/content/docs/deployment/reverse-proxy.md)
- [packages/server/src/routes/webhooks.test.ts](packages/server/src/routes/webhooks.test.ts)
- [packages/server/src/routes/webhooks.ts](packages/server/src/routes/webhooks.ts)
- [scripts/docker-entrypoint.test.ts](scripts/docker-entrypoint.test.ts)

</details>



Archon is designed for high-availability deployment using Docker and modern cloud-native patterns. It supports multiple deployment profiles ranging from local SQLite-based setups to full cloud environments featuring PostgreSQL, automatic HTTPS via Caddy, and a dedicated authentication service. This page documents the container build pipeline, runtime entrypoint mechanics, Docker Compose profiles, cloud-init provisioning, Caddy reverse proxy configuration, and database setup.

Sources: [packages/docs-web/src/content/docs/deployment/docker.md:1-13]()

## Docker Architecture and Compose Profiles

The Archon deployment model uses a multi-stage Docker build to produce a lean production image. The architecture is modular, allowing components like the database and reverse proxy to be toggled via Docker Compose profiles defined in `docker-compose.yml`.

| Profile | Services Included | Purpose |
| :--- | :--- | :--- |
| **(default)** | `app` | Local testing with SQLite. No database container or proxy. |
| `with-db`     | `app`, `postgres` | Uses a local PostgreSQL container for persistence. |
| `cloud`       | `app`, `caddy`    | Production-ready with automatic TLS and reverse proxying. |
| `auth`        | `auth-service`    | Adds a form-based login layer for Caddy `forward_auth`. |

### Service Interaction and Entity Mapping
The following diagram illustrates how the Docker services interact within the `archon-network` bridge, mapping natural language infrastructure components to their concrete configuration entities.

Title: Service Interaction and Entity Mapping
```mermaid
graph TD
    subgraph "Public_Internet"
        User["UserBrowserClient"]
    end

    subgraph "Docker_Host_archon_network"
        Caddy["CaddyReverseProxy<br/>Image:_caddy:2-alpine"]
        Auth["AuthService<br/>auth-service/server.js"]
        App["ArchonAppServer<br/>packages/server/src/index.ts"]
        Postgres["PostgreSQLDB<br/>Image:_postgres:17-alpine"]
    end

    User -- "HTTPS Port 443" --> Caddy
    Caddy -- "forward_auth" --> Auth
    Caddy -- "Proxy api and api/stream" --> App
    App -- "SQL pg driver" --> Postgres
    
    subgraph "Data_Persistence"
        AppVol["archon_data_vol<br/>/.archon"]
        UserVol["archon_user_home_vol<br/>/home/appuser"]
        DBVol["postgres_data_vol<br/>/var/lib/postgresql/data"]
    end
    
    App --> AppVol
    App --> UserVol
    Postgres --> DBVol
```
Sources: [docker-compose.yml:35-140](), [deploy/Caddyfile.example:10-74]()

## Dockerfile Build Process

The `Dockerfile` implements a multi-stage build to optimize image size and ensure that the React web frontend is correctly bundled into the final Bun-based server image.

1. **Stage 1 (deps):** Installs all workspace dependencies using `bun install --linker=hoisted`. The hoisted linker is required so that Vite can resolve symlinks during the web build [Dockerfile:32-47]().
2. **Stage 2 (web-build):** Runs `bun run build:web` to generate static assets in `packages/web/dist/` [Dockerfile:63-72]().
3. **Stage 3 (production):**
   - Installs system dependencies: `curl`, `git`, `bash`, `ca-certificates`, `gnupg`, `gosu`, `postgresql-client`, `ripgrep`, `jq`, and `chromium` (for agent-browser E2E testing) [Dockerfile:89-104]().
   - Installs the `agent-browser` native Rust binary and purges Node.js to save ~60MB [Dockerfile:114-134]().
   - Creates a non-root `appuser` (UID 1001) because Claude Code refuses to run as root for security [Dockerfile:141-147]().
   - Copies pre-built web assets and package layout into the runtime container [Dockerfile:1-206]().

Sources: [Dockerfile:1-206]()

## Runtime Initialization (`docker-entrypoint.sh`)

The `docker-entrypoint.sh` script handles runtime initialization before launching the main server process.

### Runtime Boot and Request Flow
Title: Runtime Boot and Request Flow
```mermaid
graph TD
    Entry["ContainerBoot<br/>docker-entrypoint.sh"] --> Dirs["EnsureDirs<br/>/.archon/workspaces /.archon/worktrees"]
    Dirs --> CheckUser["CheckRootUser<br/>id -u = 0"]
    
    CheckUser -- "Is Root" --> Chown["FixOwnership<br/>find chown appuser:appuser"]
    Chown -- "Success" --> Drop["DropPrivileges<br/>gosu appuser"]
    Chown -- "Failure & Opt-in" --> Fallback["AllowRootFallback<br/>export IS_SANDBOX=1"]
    
    CheckUser -- "Already Non-Root" --> Direct["RunAsCurrent"]
    
    Drop --> SafeDir["RegisterGitSafeDirs<br/>addSafeDirectory"]
    Fallback --> SafeDir
    Direct --> SafeDir
    
    SafeDir --> CredHelper["ConfigureGitCredHelper<br/>credential.helper"]
    CredHelper --> ClaudeBin["PinClaudeBinPath<br/>CLAUDE_BIN_PATH"]
    ClaudeBin --> StartApp["ExecuteServer<br/>bun run start"]
```
Sources: [docker-entrypoint.sh:1-127]()

## Cloud-Init and VPS Deployment

For rapid deployment on VPS providers (DigitalOcean, AWS, Hetzner, Vultr, Linode), Archon provides a `cloud-init.yml` configuration. This script automates server hardening and installation.

1. **System Prep:** Installs Docker, Docker Compose, and `ufw` [deploy/cloud-init.yml:35-42]().
2. **Swap Allocation:** Creates a 2GB swapfile to prevent Out-Of-Memory (OOM) errors during container image builds on small VPS instances [deploy/cloud-init.yml:51-60]().
3. **Security:** Configures `ufw` to allow ports 22 (SSH), 80 (HTTP), 443 (TCP/UDP for HTTP/3 QUIC) [deploy/cloud-init.yml:83-87]().
4. **Cloning & Setup:** Clones the repository to `/opt/archon`, copies `.env.example` to `.env` and `Caddyfile.example` to `Caddyfile`, builds images, and writes a completion flag to `/opt/archon/SETUP_COMPLETE` [deploy/cloud-init.yml:90-147]().

Sources: [deploy/cloud-init.yml:1-148]()

## Caddy Reverse Proxy and Authentication

Caddy acts as the entry point, handling TLS certificates automatically via Let's Encrypt. The `Caddyfile` is configured to handle standard HTTP requests and long-lived SSE (Server-Sent Events) connections by setting `flush_interval -1` for `/api/stream/*` paths [deploy/Caddyfile.example:40-43](). It also defines public paths like `/webhooks/*` and `/api/health` that bypass authentication [deploy/Caddyfile.example:16-21]().

When the `auth` profile is enabled, Caddy uses `forward_auth` to verify requests against a standalone service (`auth-service`) [docker-compose.yml:119-130](), [deploy/Caddyfile.example:35-39]().

Sources: [docker-compose.yml:94-130](), [deploy/Caddyfile.example:1-83]()

## PostgreSQL Setup and Persistence

While Archon supports SQLite for local use, PostgreSQL is recommended for cloud deployments to handle concurrent workflow runs and long-term persistence.

- **Initialization:** The `postgres` service uses the `17-alpine` image and automatically runs initialization scripts from `./migrations` on first boot via the `docker-entrypoint-initdb.d` volume mount [docker-compose.yml:69-79]().
- **Connection:** To use PostgreSQL, the `DATABASE_URL` in `.env` must be set to `postgresql://postgres:postgres@postgres:5432/remote_coding_agent` [docker-compose.yml:13-14]().
- **Persistence:** Database data is persisted in the `postgres_data` Docker volume [docker-compose.yml:77-77](), [docker-compose.yml:134-134]().

Sources: [docker-compose.yml:69-89](), [packages/docs-web/src/content/docs/deployment/docker.md:12-51]()

---

# Page: Auth Service

# Auth Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auth-service/server.js](auth-service/server.js)
- [packages/core/src/credentials/delivery.test.ts](packages/core/src/credentials/delivery.test.ts)
- [packages/core/src/credentials/delivery.ts](packages/core/src/credentials/delivery.ts)
- [packages/core/src/credentials/oauth-bridge.test.ts](packages/core/src/credentials/oauth-bridge.test.ts)
- [packages/core/src/credentials/oauth-bridge.ts](packages/core/src/credentials/oauth-bridge.ts)
- [packages/core/src/credentials/openai-oauth.test.ts](packages/core/src/credentials/openai-oauth.test.ts)
- [packages/providers/src/community/pi/request-auth.test.ts](packages/providers/src/community/pi/request-auth.test.ts)
- [packages/providers/src/community/pi/request-auth.ts](packages/providers/src/community/pi/request-auth.ts)
- [packages/server/src/routes/api.auth.test.ts](packages/server/src/routes/api.auth.test.ts)
- [packages/server/src/routes/api.codebases.test.ts](packages/server/src/routes/api.codebases.test.ts)
- [packages/server/src/routes/api.conversations.test.ts](packages/server/src/routes/api.conversations.test.ts)
- [packages/server/src/routes/api.health.test.ts](packages/server/src/routes/api.health.test.ts)
- [packages/server/src/routes/api.messages.test.ts](packages/server/src/routes/api.messages.test.ts)
- [packages/server/src/routes/api.provider-keys.test.ts](packages/server/src/routes/api.provider-keys.test.ts)
- [packages/server/src/routes/api.providers.test.ts](packages/server/src/routes/api.providers.test.ts)
- [packages/server/src/routes/api.user-ai-prefs.test.ts](packages/server/src/routes/api.user-ai-prefs.test.ts)

</details>



The Auth Service is a standalone Node.js microservice (`auth-service/server.js`) designed to provide form-based authentication for Archon deployments. It acts as a `forward_auth` backend for the Caddy reverse proxy, enabling secure access to the Web UI and API without requiring complex OAuth infrastructure. Additionally, for PostgreSQL-backed multi-user installs, Archon supports **Better Auth** integrated directly into the server [packages/server/src/routes/api.auth.test.ts:38-50]().

Sources: [packages/docs-web/src/content/docs/deployment/docker.md:1-12]()

## Overview

In a production or cloud environment, Archon is typically exposed via a public domain. To prevent unauthorized access, the system supports three primary authentication methods:
1.  **Basic Auth**: A simple browser-native popup managed directly by Caddy [packages/docs-web/src/content/docs/deployment/docker.md:60-62]().
2.  **Form-based Auth (Sidecar)**: A custom login page managed by the standalone `auth-service` container [packages/docs-web/src/content/docs/deployment/docker.md:59-69]().
3.  **Better Auth (Integrated)**: A full-featured authentication framework for multi-user PostgreSQL installs [packages/server/src/routes/api.auth.test.ts:38-50]().

The sidecar Auth Service handles credential verification using `bcryptjs` and issues signed session cookies using `HMAC-SHA256`.

### Authentication Flow and Code Mapping

The following diagram bridges natural language concepts to concrete code entities involved in the Caddy `forward_auth` and login cycle.

**Caddy forward_auth and Sidecar Code Architecture**
```mermaid
sequenceDiagram
    participant User as "UserBrowser"
    participant Caddy as "CaddyProxy"
    participant Auth as "authServiceServer"
    participant App as "ArchonServer"

    User->>Caddy: "GET /api/dashboard"
    Caddy->>Auth: "GET /verify (with Cookie)"
    
    Note over Auth: "verifyCookie()"
    
    alt Cookie Valid (HMAC matches)
        Auth-->>Caddy: "HTTP 200 (OK) + X-Auth-User"
        Caddy->>App: "Proxy request to Archon API"
        App-->>User: "Dashboard Data"
    else Cookie Missing/Invalid
        Auth-->>Caddy: "HTTP 302 (Redirect)"
        Caddy->>User: "Redirect to /login?rd=..."
    end

    User->>Caddy: "POST /login (Credentials)"
    Caddy->>Auth: "Proxy to /login"
    Note over Auth: "bcrypt.compare()"
    Auth-->>User: "Set-Cookie: archon_auth (Signed)"
```
Sources: [packages/docs-web/src/content/docs/deployment/docker.md:60-69](), [packages/server/src/routes/api.auth.test.ts:38-50]()

## Implementation Details (Sidecar Service)

The sidecar service is implemented as a lightweight Node.js server using native HTTP primitives and cryptographic modules for optimal performance and a minimal footprint.

### Key Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Verification** | `verifyCookie` | Validates the `archon_auth` cookie signature using constant-time comparisons (`timingSafeEqual`). |
| **Login Logic** | `POST /login` | Validates `AUTH_USERNAME` and `AUTH_PASSWORD_HASH` using `bcrypt.compare`. |
| **Cookie Signing** | `signCookie` | Generates a signature using `HMAC-SHA256` and the configured `COOKIE_SECRET`. |
| **Body Parsing** | `readBody` | Reads incoming POST payloads with a strict size limit to prevent denial of service. |

### Endpoints

*   **`GET /verify`**: Utilized by Caddy's `forward_auth` directive. It extracts the `archon_auth` cookie, separates the payload from the signature, and verifies data integrity. If valid, it responds with `200 OK` and appends the user context.
*   **`POST /login`**: Accepts `application/x-www-form-urlencoded` credentials. Upon successful validation via `bcrypt`, it attaches a `Set-Cookie` header containing the signed session value.
*   **`GET /login`**: Renders the styled HTML form for browser-based authentication.

Sources: [packages/docs-web/src/content/docs/deployment/docker.md:1-12]()

## Multi-User Auth (Better Auth)

For complex deployments leveraging PostgreSQL, Archon includes an integrated authentication layer powered by Better Auth. This is automatically enabled when both `DATABASE_URL` and `BETTER_AUTH_SECRET` are supplied in the environment.

### Configuration and Gating State Machine

The server executes a fail-fast validation check at boot to guarantee that `BETTER_AUTH_SECRET` meets security length requirements (`>= 32` characters).

**Integrated Auth Boot and Gating Flow**
```mermaid
graph TD
    subgraph "BootSequence [packages/server/src/index.ts]"
        START["startServer"] --> CHECK_ENV["isWebAuthEnabled"]
        CHECK_ENV -- "No DB or No Secret" --> SOLO["SoloMode (No Auth)"]
        CHECK_ENV -- "Postgres + Secret" --> ASSERT["assertWebAuthAtBoot"]
        ASSERT -- "Secret < 32 chars" --> FAIL["Throw Configuration Error"]
        ASSERT -- "Valid" --> ENABLED["Better Auth Active"]
    end

    subgraph "ApiGate [isApiGateEnabled]"
        ENABLED --> GATE["isApiGateEnabled"]
        GATE -- "ARCHON_WEB_AUTH_REQUIRED=false" --> UI_ONLY["UI Auth Only"]
        GATE -- "Default" --> FULL_GATE["401 Unauthorized on /api/*"]
    end
```
Sources: [packages/server/src/routes/api.auth.test.ts:38-50]()

### Signup Postures
Integrated authentication supports three signup modes governed by `getSignupMode`:
*   **`allowlist`**: Restricts registration strictly to email addresses defined in `ARCHON_AUTH_ALLOWED_EMAILS`.
*   **`open`**: Permits open registration when `ARCHON_AUTH_OPEN_SIGNUP=true`.
*   **`disabled`**: Rejects all new registration attempts (default safe posture).

Sources: [packages/server/src/routes/api.auth.test.ts:38-50]()

## Configuration

### Sidecar Service Environment Variables

| Variable | Description | Requirement |
| :--- | :--- | :--- |
| `AUTH_USERNAME` | The administrative username for Web UI login. | Required |
| `AUTH_PASSWORD_HASH` | A pre-computed `bcrypt` hash of the user password. | Required |
| `COOKIE_SECRET` | A high-entropy random string used for HMAC-SHA256 signing. | Required |
| `AUTH_PORT` | The network port the service listens on (default: `9000`). | Optional |

### Integrated Auth Environment Variables

| Variable | Description | Requirement |
| :--- | :--- | :--- |
| `BETTER_AUTH_SECRET` | 32+ character cryptographic signing secret. | Required for Integrated Auth |
| `ARCHON_AUTH_ALLOWED_EMAILS` | Comma-separated list of permitted registration emails. | Optional |
| `ARCHON_WEB_AUTH_REQUIRED` | Set to `false` to disable server-side API gating. | Optional |

Sources: [packages/docs-web/src/content/docs/deployment/docker.md:14-70]()

### Password Hash Generation

Generate a `bcrypt` password hash for the sidecar service via Docker:

```bash
docker compose --profile auth run --rm auth-service \
  node -e "require('bcryptjs').hash('YOUR_PASSWORD', 12).then(h => console.log(h))"
```

> **Note**: When defining the hash inside `.env`, ensure you escape literal dollar signs (`$`) as double-dollar signs (`$$`) to prevent unintended Docker Compose environment interpolation.

Sources: [packages/docs-web/src/content/docs/deployment/docker.md:60-65]()

## Docker Integration

The sidecar Auth Service container is activated via the `auth` compose profile alongside the main proxy configurations.

**Docker Container Composition Mapping**
```mermaid
graph TD
    subgraph "CaddyProxyContainer"
        CF["Caddyfile"]
    end

    subgraph "AuthServiceContainer"
        SJS["server.js"]
        BC["bcryptjs"]
        CRY["node:crypto"]
    end

    subgraph "ArchonServerContainer"
        API["/api/* routes"]
        BA["BetterAuth [packages/server/src/auth]"]
    end

    CF -- "forward_auth /verify" --> SJS
    SJS -- "bcrypt.compare" --> BC
    SJS -- "createHmac" --> CRY
    
    BA -- "PostgreSQL Persistence" --> DB[(PostgreSQLDatabase)]
```
Sources: [packages/docs-web/src/content/docs/deployment/docker.md:60-69](), [packages/server/src/routes/api.auth.test.ts:38-50]()

---

# Page: Binary Distribution and Release

# Binary Distribution and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/workflows/sdlc/review/commands/review-scope.md](.archon/workflows/sdlc/review/commands/review-scope.md)
- [.claude/PRPs/issues/completed/issue-986.md](.claude/PRPs/issues/completed/issue-986.md)
- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.claude/skills/test-release/SKILL.md](.claude/skills/test-release/SKILL.md)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/e2e-smoke.yml](.github/workflows/e2e-smoke.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [homebrew/archon.rb](homebrew/archon.rb)
- [packages/cli/src/commands/version.test.ts](packages/cli/src/commands/version.test.ts)
- [packages/cli/src/commands/version.ts](packages/cli/src/commands/version.ts)
- [packages/core/src/db/fixtures/sqlite-vintages/v0.12.0.sql](packages/core/src/db/fixtures/sqlite-vintages/v0.12.0.sql)
- [packages/core/src/test/provider-plugin-smoke.ts](packages/core/src/test/provider-plugin-smoke.ts)
- [packages/docs-web/astro.config.mjs](packages/docs-web/astro.config.mjs)
- [packages/docs-web/public/install](packages/docs-web/public/install)
- [packages/docs-web/public/install.ps1](packages/docs-web/public/install.ps1)
- [packages/docs-web/src/content.config.ts](packages/docs-web/src/content.config.ts)
- [packages/docs-web/src/content/docs/getting-started/configuration.md](packages/docs-web/src/content/docs/getting-started/configuration.md)
- [packages/docs-web/src/content/docs/getting-started/installation.md](packages/docs-web/src/content/docs/getting-started/installation.md)
- [packages/docs-web/src/content/docs/getting-started/quick-start.md](packages/docs-web/src/content/docs/getting-started/quick-start.md)
- [packages/docs-web/src/content/docs/guides/index.md](packages/docs-web/src/content/docs/guides/index.md)
- [packages/docs-web/src/styles/custom.css](packages/docs-web/src/styles/custom.css)
- [packages/paths/src/bundled-build.test.ts](packages/paths/src/bundled-build.test.ts)
- [packages/paths/src/bundled-build.ts](packages/paths/src/bundled-build.ts)
- [packages/workflows/src/defaults/bundled-defaults.test.ts](packages/workflows/src/defaults/bundled-defaults.test.ts)
- [packages/workflows/src/defaults/bundled-defaults.ts](packages/workflows/src/defaults/bundled-defaults.ts)
- [packages/workflows/src/defaults/generate-bundled-defaults.test.ts](packages/workflows/src/defaults/generate-bundled-defaults.test.ts)
- [scripts/build-binaries.sh](scripts/build-binaries.sh)
- [scripts/generate-bundled-defaults.ts](scripts/generate-bundled-defaults.ts)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/release-checksums.test.ts](scripts/release-checksums.test.ts)
- [scripts/sync-versions.sh](scripts/sync-versions.sh)
- [scripts/test-install.sh](scripts/test-install.sh)

</details>



Archon is distributed as a standalone CLI binary for macOS, Linux, and Windows. This distribution model ensures that users can run AI-powered workflows without needing to install Node.js, Bun, or clone the source repository. The release process is automated via GitHub Actions and an AI-powered release workflow that handles versioning, changelog generation, and Homebrew updates.

Sources: [scripts/build-binaries.sh:1-26](), [homebrew/archon.rb:1-12]()

---

## 1. Binary Build Process

Archon uses `bun build --compile` to generate self-contained executable binaries. These binaries include the Bun runtime, the compiled TypeScript code, and all necessary assets (default workflows, commands, and plugins) embedded as static data.

### Build Script (`scripts/build-binaries.sh`)

The `scripts/build-binaries.sh` script is the core of the build pipeline. It supports two modes:
1. **Multi-target (Local):** Builds for all primary targets (`bun-darwin-arm64`, `bun-darwin-x64`, `bun-linux-x64`, `bun-linux-arm64`) into `dist/binaries/` [scripts/build-binaries.sh:9-11](), [scripts/build-binaries.sh:113-120]().
2. **Single-target (CI):** Builds a specific target requested by the GitHub Actions matrix using the `TARGET` and `OUTFILE` environment variables [scripts/build-binaries.sh:10-10](), [scripts/build-binaries.sh:105-107]().

**Key Implementation Details:**
- **Regenerating Bundled Defaults:** The script runs `scripts/generate-bundled-defaults.ts` to ensure the latest YAML/Markdown files are ready for embedding [scripts/build-binaries.sh:31-43]().
- **Build-time Constants:** Before compilation, the script rewrites `packages/paths/src/bundled-build.ts` to set `BUNDLED_IS_BINARY = true` and embed the version, git commit, and web dist SHA-256 [scripts/build-binaries.sh:37-97]().
- **Atomic Restoration:** An `EXIT` trap ensures the source file is restored via `git checkout` immediately after the build, preventing the working tree from remaining dirty [scripts/build-binaries.sh:37-39]().
- **Integrity Checks:** The script verifies that the output binary exists and meets a minimum size requirement (`MIN_BINARY_SIZE=1000000`) to catch silent build failures [scripts/build-binaries.sh:124-124]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["Release Build Request"]
        N2["Local Development Build"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SBS["scripts/build-binaries.sh"] --> |"writes constants"| BBT["packages/paths/src/bundled-build.ts"]
        GEN["scripts/generate-bundled-defaults.ts"] --> |"collects YAML/Markdown"| BDT["packages/workflows/src/defaults/bundled-data.ts"]
        BBT --> |"passes BUNDLED_IS_BINARY"| CLI["packages/cli/src/cli.ts"]
        BDT --> |"embeds defaults"| CLI
        CLI --> |"bun build --compile"| BIN["dist/archon-*"]
    end

    N1 --> SBS
    N2 --> SBS

    style SBS fill:#fff,stroke:#333,stroke-width:2px
    style BBT fill:#fff,stroke:#333,stroke-width:2px
    style CLI fill:#fff,stroke:#333,stroke-width:2px
    style BIN fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural language compilation requests mapped to code compilation entities (`scripts/build-binaries.sh`, `bundled-build.ts`, `cli.ts`).*

Sources: [scripts/build-binaries.sh:1-151](), [packages/paths/src/bundled-build.ts:1-12]()

---

## 2. Bundled Defaults, Workflows and Skill Embedding

To remain functional as a standalone binary without access to the source repository, Archon embeds its default library of workflows, commands, and plugin binaries directly into the executable package set.

### Bundled Defaults and Untracked File Guards

The `scripts/generate-bundled-defaults.ts` script collects default workflows and commands from `.archon/workflows/` and generates data structures consumed by `packages/workflows/src/defaults/bundled-defaults.ts` [packages/workflows/src/defaults/bundled-defaults.ts:1-38](). 

To prevent local uncommitted edits from accidentally shipping inside locally built binaries while remaining absent from CI builds, the generator includes untracked file guards that verify all packaged files are tracked by git.

Additionally, compiled binaries bundle external plugin processes such as the GitHub forge plugin (`packages/adapters/src/forge/github/plugin.ts`) and the Slack chat plugin (`packages/chat-slack/src/main.ts`) during CI execution [:.github/workflows/release.yml:115-167]().

Sources: [packages/workflows/src/defaults/bundled-defaults.ts:1-38](), [.github/workflows/release.yml:115-167]()

---

## 3. Installation Channels and Distribution Scripts

Archon is distributed via several channels, all consuming the binaries produced by the build pipeline.

### Install Scripts (`install.sh` and `install.ps1`)

- **`install.sh`**: Detects the host operating system and architecture via platform detection helpers, checks CPU capabilities for AVX2 requirements on x64 architectures, downloads the appropriate binary, and verifies its integrity against `checksums.txt` [packages/docs-web/src/content/docs/getting-started/installation.md:16-28]().
- **`install.ps1`**: The PowerShell equivalent for Windows environments, incorporating equivalent verification and architecture guards [packages/docs-web/src/content/docs/getting-started/installation.md:29-37]().

### Install Manifest (`install.json`)

Each compiled invocation records its absolute path and version in `<ARCHON_HOME>/install.json` [packages/docs-web/src/content/docs/getting-started/installation.md:88-96]():
```json
{
  "binary": "/usr/local/bin/archon",
  "version": "0.9.0"
}
```
GUIs and external services read this manifest as a discovery hint to launch Archon without relying on hardcoded system paths [packages/docs-web/src/content/docs/getting-started/installation.md:98-108]().

### Homebrew Formula (`homebrew/archon.rb`)

The Homebrew formula defines multi-arch URLs and SHA-256 hashes for macOS and Linux distribution [homebrew/archon.rb:7-33](). The `install` method copies the appropriate binary into Homebrew's `bin` path [homebrew/archon.rb:35-48]().

Sources: [homebrew/archon.rb:1-68](), [packages/docs-web/src/content/docs/getting-started/installation.md:1-112]()

---

## 4. AI-Powered Release Workflow and CI Pipeline

Archon uses an automated release workflow to manage tagging, building, and publishing.

### Release Automation Pipeline

The release process is governed by `.claude/skills/release/SKILL.md` and executed via GitHub Actions (`.github/workflows/release.yml`) [ [.claude/skills/release/SKILL.md:1-16](), [.github/workflows/release.yml:1-21]()].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NPR["'/release' Command"]
        NTAG["Release Tag 'v*'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RSK[".claude/skills/release/SKILL.md"] --> |"triggers workflow"| GHA[".github/workflows/release.yml"]
        GHA --> |"compiles binaries"| SBB["scripts/build-binaries.sh"]
        SBB --> |"generates checksums.txt"| CHK["Release Artifacts"]
        RSK --> |"updates formula"| HBF["homebrew/archon.rb"]
    end

    NPR --> RSK
    NTAG --> GHA

    style RSK fill:#fff,stroke:#333,stroke-width:2px
    style GHA fill:#fff,stroke:#333,stroke-width:2px
    style SBB fill:#fff,stroke:#333,stroke-width:2px
    style HBF fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Natural language release triggers mapped to release automation workflows and formula update routines.*

Sources: [.claude/skills/release/SKILL.md:1-30](), [.github/workflows/release.yml:1-114](), [homebrew/archon.rb:7-33]()

---

## 5. Version Reporting and Binary Environment Detection

When running inside a compiled binary, version queries and capability checks rely on constants injected at compile time via `bundled-build.ts` [packages/paths/src/bundled-build.ts:1-12](). 

- **`isBinaryBuild()`**: Evaluates `BUNDLED_IS_BINARY` to determine whether module resolution should look to embedded literals or runtime source directories [packages/workflows/src/defaults/bundled-defaults.ts:36-38]().
- **Version and Commit Metadata**: `archon version` reports `BUNDLED_VERSION` and `BUNDLED_GIT_COMMIT` when compiled, falling back to workspace package manifests during development [packages/workflows/src/defaults/bundled-defaults.ts:11-19]().

Sources: [packages/workflows/src/defaults/bundled-defaults.ts:1-38](), [packages/paths/src/bundled-build.ts:1-12]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/engineering.md](.archon/engineering.md)
- [.github/workflows/docs-build.yml](.github/workflows/docs-build.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/docs-web/src/content/docs/contributing/dx-quirks.md](packages/docs-web/src/content/docs/contributing/dx-quirks.md)
- [scripts/package-test-groups.test.ts](scripts/package-test-groups.test.ts)
- [scripts/package-test-groups.ts](scripts/package-test-groups.ts)
- [scripts/package-tests.test.ts](scripts/package-tests.test.ts)
- [scripts/package-tests.ts](scripts/package-tests.ts)
- [scripts/repo-tests.test.ts](scripts/repo-tests.test.ts)
- [scripts/repo-tests.ts](scripts/repo-tests.ts)
- [scripts/should-run-test-suite.test.ts](scripts/should-run-test-suite.test.ts)
- [scripts/should-run-test-suite.ts](scripts/should-run-test-suite.ts)
- [scripts/test-suite-outcome.test.ts](scripts/test-suite-outcome.test.ts)
- [scripts/test-suite-outcome.ts](scripts/test-suite-outcome.ts)
- [scripts/update-test-weights.ts](scripts/update-test-weights.ts)
- [scripts/validate.test.ts](scripts/validate.test.ts)
- [scripts/validate.ts](scripts/validate.ts)

</details>



This page provides an overview of contributing to Archon: monorepo tooling, lint and test conventions, CI/CD pipelines, documentation site generation, and the AI skills Archon uses on itself. 

For detailed information, refer to the child pages:
- **[Testing Infrastructure and CI](#10.1)** — Document the Bun test runner setup, mock isolation strategy, test inventory and cleanup-drift guards, integration/postgres tests, and GitHub Actions workflows (`test.yml`, `e2e-smoke.yml`, `marketplace-lint.yml`, `docs-build.yml`).
- **[Claude Skills and Self-Development](#10.2)** — Document the `.claude/` directory: skills (`archon-cli`, `rulecheck`, `triage`, `release`, `playwright-cli`), agents, commands, PRPs, workshop guides, and maintainer workflows.
- **[Contributing and Extending Archon](#10.3)** — Guide to lint/format conventions, engineering rules (`.archon/engineering.md`), adding platform adapters and AI providers, community adapter patterns, dev tooling (`scripts/dev.ts`), and workflow marketplace submission.
- **[Documentation Site (@archon/docs-web)](#10.4)** — Document the Astro/Starlight docs site: content collections and structure, `astro.config` sidebar, raw markdown/llms.txt routes, marketplace and roadmap pages, and the `deploy-docs` workflow.

---

## Monorepo Tooling and Workflow

Archon is managed as a TypeScript monorepo using **Bun** for package management, script execution, and test running [CONTRIBUTING.md:1-10](). Dependencies are installed at the root via `bun install --frozen-lockfile` [.github/workflows/test.yml:136-136](). Local quality enforcement relies on Biome (`biome.jsonc`) and custom validation scripts orchestrated by `scripts/validate.ts` [CONTRIBUTING.md:37-37](), [scripts/validate.ts:16-109]().

Pre-commit hooks managed by Husky execute lint-staged and automatically regenerate embedded workflow/skill bundles if files under `.archon/` or `.claude/` change [.husky/pre-commit:1]().

Diagram: Monorepo Pre-Commit Hook and Bundling Pipeline
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MD["MarkdownFiles"]
        SkillDir[".claude/skills/archon-cli"]
    end

    subgraph "CodeEntitySpace"
        Hook[".husky/pre-commit"]
        GenScript["bun run generate:bundled"]
        BundledFiles["packages/cli/src/bundled-skill.ts"]
        EmbeddedMap["BUNDLED_SKILL_FILES"]
    end

    MD --> Hook
    SkillDir --> Hook
    Hook --> GenScript
    GenScript --> BundledFiles
    BundledFiles --> EmbeddedMap
```
Sources:
- [.husky/pre-commit:1]()
- [packages/cli/src/bundled-skill.ts:1-44]()
- [CONTRIBUTING.md:1-50]()
- [scripts/validate.ts:16-109]()

---

## Testing Infrastructure and CI

The continuous integration architecture validates code changes across multiple OS runners (`ubuntu-latest`, `windows-latest`) using GitHub Actions [.github/workflows/test.yml:100-111](). To optimize CI duration, change detection scripts (`scripts/should-run-test-suite.ts`) selectively execute test suites or fixture validations based on file paths [scripts/should-run-test-suite.ts:71-78](), and workspace execution steps are planned via `scripts/repo-tests.ts` [scripts/repo-tests.ts:47-53]().

Diagram: CI Pipeline Decision and Validation Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PullRequest["PullRequestEvent"]
        PushEvent["PushEvent"]
    end

    subgraph "CodeEntitySpace"
        DecisionScript["scripts/should-run-test-suite.ts"]
        CheckFunc["shouldRunTestSuite()"]
        TestWorkflow[".github/workflows/test.yml"]
        ValidateScript["scripts/validate.ts"]
    end

    PullRequest --> DecisionScript
    PushEvent --> DecisionScript
    DecisionScript --> CheckFunc
    CheckFunc --> TestWorkflow
    TestWorkflow --> ValidateScript
```
Sources:
- [.github/workflows/test.yml:1-69]()
- [scripts/should-run-test-suite.ts:71-78]()
- [scripts/repo-tests.ts:47-53]()
- [scripts/validate.ts:16-109]()

For detailed coverage of test runners, mock isolation, and postgres integration tests, see [Testing Infrastructure and CI](#10.1).

---

## Claude Skills and Self-Development

Archon incorporates AI-driven self-development workflows via configuration in the `.claude/` directory [AGENTS.md:1-5](). Custom skills, agent prompts, and automated rule-checking scripts (`rulecheck`) enable AI coding agents to evaluate codebase integrity against project constraints [AGENTS.md:1-16](). Maintainer workflows coordinate standups, pull request reviews, and marketplace submissions through structured markdown instructions.

For detailed information, see [Claude Skills and Self-Development](#10.2).

Sources:
- [AGENTS.md:1-16]()

---

## Contributing and Extending Archon

Engineering standards prioritize a small, robust core with clean extension seams [.archon/engineering.md:19-31](). Contributions adhere to strict Biome linting and formatting rules (`biome.jsonc`) [CONTRIBUTING.md:37-44](). Adding platform adapters, AI providers, or workflow plugins relies on typed contracts rather than core modifications [.archon/engineering.md:26-30]().

For detailed guidelines on code styles, provider integration, and marketplace submission, see [Contributing and Extending Archon](#10.3).

Sources:
- [.archon/engineering.md:19-31]()
- [CONTRIBUTING.md:37-44]()

---

## Documentation Site (@archon/docs-web)

The public documentation site is powered by Astro and Starlight under `packages/docs-web/` [.github/workflows/docs-build.yml:1-21](). Automated pull request checks verify API reference coverage and build integrity before changes reach `main` and trigger `deploy-docs.yml` [.github/workflows/docs-build.yml:12-21]().

For detailed information on content collections, raw markdown routing, and deployment workflows, see [Documentation Site (@archon/docs-web)](#10.4).

Sources:
- [.github/workflows/docs-build.yml:1-56]()

---

# Page: Testing Infrastructure and CI

# Testing Infrastructure and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/engineering.md](.archon/engineering.md)
- [.github/workflows/docs-build.yml](.github/workflows/docs-build.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/cli/src/commands/workflow-resume-conversation.integration.spec.ts](packages/cli/src/commands/workflow-resume-conversation.integration.spec.ts)
- [packages/cli/src/commands/workflow-shared.test.ts](packages/cli/src/commands/workflow-shared.test.ts)
- [packages/cli/src/commands/workflow-store.integration.spec.ts](packages/cli/src/commands/workflow-store.integration.spec.ts)
- [packages/cli/src/test-support/workflow-store.ts](packages/cli/src/test-support/workflow-store.ts)
- [packages/core/src/db/workflow-terminal-event.ts](packages/core/src/db/workflow-terminal-event.ts)
- [packages/docs-web/src/content/docs/contributing/dx-quirks.md](packages/docs-web/src/content/docs/contributing/dx-quirks.md)
- [packages/workflows/src/child-runs/test-store.ts](packages/workflows/src/child-runs/test-store.ts)
- [packages/workflows/src/dag/test-utils.ts](packages/workflows/src/dag/test-utils.ts)
- [packages/workflows/src/executor/test-utils.ts](packages/workflows/src/executor/test-utils.ts)
- [packages/workflows/src/file-store/admission-transaction.ts](packages/workflows/src/file-store/admission-transaction.ts)
- [packages/workflows/src/file-store/index.ts](packages/workflows/src/file-store/index.ts)
- [packages/workflows/src/file-store/mutation.test.ts](packages/workflows/src/file-store/mutation.test.ts)
- [packages/workflows/src/file-store/store.ts](packages/workflows/src/file-store/store.ts)
- [packages/workflows/src/file-store/terminal-walk.test.ts](packages/workflows/src/file-store/terminal-walk.test.ts)
- [packages/workflows/src/file-store/transaction-reads.ts](packages/workflows/src/file-store/transaction-reads.ts)
- [packages/workflows/src/scripts/generate-node-execution-reference.ts](packages/workflows/src/scripts/generate-node-execution-reference.ts)
- [packages/workflows/src/terminal-record.ts](packages/workflows/src/terminal-record.ts)
- [scripts/check-mock-modules.test.ts](scripts/check-mock-modules.test.ts)
- [scripts/check-mock-modules.ts](scripts/check-mock-modules.ts)
- [scripts/check-ratchet.test.ts](scripts/check-ratchet.test.ts)
- [scripts/check-ratchet.ts](scripts/check-ratchet.ts)
- [scripts/check-sdk-type-drift.ts](scripts/check-sdk-type-drift.ts)
- [scripts/check-test-cleanup-drift.test.ts](scripts/check-test-cleanup-drift.test.ts)
- [scripts/check-test-cleanup-drift.ts](scripts/check-test-cleanup-drift.ts)
- [scripts/check-workflow-persistence.test.ts](scripts/check-workflow-persistence.test.ts)
- [scripts/check-workflow-persistence.ts](scripts/check-workflow-persistence.ts)
- [scripts/generate-pi-vendor-map.ts](scripts/generate-pi-vendor-map.ts)
- [scripts/lens-yield.test.ts](scripts/lens-yield.test.ts)
- [scripts/lens-yield.ts](scripts/lens-yield.ts)
- [scripts/migrate-state-dir.ts](scripts/migrate-state-dir.ts)
- [scripts/package-test-groups.test.ts](scripts/package-test-groups.test.ts)
- [scripts/package-test-groups.ts](scripts/package-test-groups.ts)
- [scripts/package-tests.test.ts](scripts/package-tests.test.ts)
- [scripts/package-tests.ts](scripts/package-tests.ts)
- [scripts/repo-tests.test.ts](scripts/repo-tests.test.ts)
- [scripts/repo-tests.ts](scripts/repo-tests.ts)
- [scripts/should-run-test-suite.test.ts](scripts/should-run-test-suite.test.ts)
- [scripts/should-run-test-suite.ts](scripts/should-run-test-suite.ts)
- [scripts/test-inventory.test.ts](scripts/test-inventory.test.ts)
- [scripts/test-suite-outcome.test.ts](scripts/test-suite-outcome.test.ts)
- [scripts/test-suite-outcome.ts](scripts/test-suite-outcome.ts)
- [scripts/update-test-weights.ts](scripts/update-test-weights.ts)
- [scripts/validate.test.ts](scripts/validate.test.ts)
- [scripts/validate.ts](scripts/validate.ts)

</details>



## Purpose and Scope

This page documents Archon's testing infrastructure, execution strategy, mock isolation patterns, test inventory checks, cleanup-drift guards, integration test suites, and GitHub Actions CI pipelines. The testing architecture relies on the **Bun test runner** for native speed, enforces strict process and mock isolation across monorepo packages, and utilizes declared-data workflow fixtures to test DAG execution without external dependencies.

Sources: [.github/workflows/test.yml:1-146](), [CONTRIBUTING.md:1-45]()

---

## Test Runner and Execution Strategy

Archon uses `bun test` as its primary test engine. Because Bun's module mocking (`mock.module()`) can persist across tests within the same process, the project mandates executing tests via workspace scripts (e.g., `bun run test`) rather than invoking root-level global `bun test` commands [CONTRIBUTING.md:17-25]().

The test orchestration across workspaces is driven by `scripts/repo-tests.ts`, which evaluates a predefined `ROOT_TEST_PLAN` when invoked without arguments or forwards targeted selectors directly to workspace test runners [scripts/repo-tests.test.ts:1-120]().

### Test Command Reference

| Command | Scope | Description |
|---------|-------|-------------|
| `bun run test` | Root | Executes all monorepo tests with per-package isolation [CONTRIBUTING.md:20-25]() |
| `bun run validate` | Root | Runs the complete validation suite (type-check, lint, format, tests) [CONTRIBUTING.md:26-35]() |
| `bun run validate --only workflow-fixtures` | Root | Runs declared-data workflow dry-run fixture tests [CONTRIBUTING.md:69-74]() |
| `bun run test --plan pack` | Root | Executes SDLC pack script tests and workflow fixture suites [CONTRIBUTING.md:94-100]() |

Sources: [.github/workflows/test.yml:80-115](), [CONTRIBUTING.md:17-74](), [scripts/validate.ts:16-110]()

---

## Mock Isolation and Utilities

To test the workflow engine reliably, Archon utilizes process isolation and strict mock boundaries. Packages using the shared test runner discover tests under `src` automatically (`*.test.ts`, `*.spec.ts`) [CONTRIBUTING.md:17-18](). A test utilizing `mock.module()` must include the exact directive `// @archon-test-isolated` to ensure discovery forces a fresh process [CONTRIBUTING.md:19-21]().

In-memory stores like `createInMemoryWorkflowStore` provide fast, isolated test implementations of the database interface layers without hitting disk or live databases [packages/cli/src/test-support/workflow-store.ts:136-147]().

### Natural Language to Code Entity Space Bridge: Mock Isolation & Test Routing

```mermaid
graph TD
    subgraph "Natural Language Space"
        IsolateProcess[""Run test in isolated process to avoid mock leakage""]
        MemoryStore[""Simulate database operations without persistence overhead""]
    end

    subgraph "Code Entity Space"
        IsolatedDirective["""// @archon-test-isolated"""]
        TestRunnerScript[""scripts/repo-tests.ts""]
        MemStore[""createInMemoryWorkflowStore() in packages/cli/src/test-support/workflow-store.ts""]
    end

    IsolateProcess --> IsolatedDirective
    IsolateProcess --> TestRunnerScript
    MemoryStore --> MemStore
```

Sources: [CONTRIBUTING.md:17-25](), [packages/cli/src/test-support/workflow-store.ts:136-147]()

---

## Test Inventory and Cleanup-Drift Guards

Archon maintains automated static guards to prevent missing test registrations and resource leaks.

### Test Inventory Check
The script `scripts/test-inventory.test.ts` scans all tracked test files (`*.test.ts`, `*.spec.ts`, etc.) and verifies that every test file is explicitly covered by a workspace test script selector or runner inventory [scripts/test-inventory.test.ts:31-46]().

### Cleanup-Drift Guard
The script `scripts/check-test-cleanup-drift.ts` inspects test files for improper temporary file deletion patterns using TypeScript AST traversal [scripts/check-test-cleanup-drift.ts:1-27](). It flags:
- `rm` or `rmSync` options containing Bun-inert keys such as `maxRetries` or `retryDelay` (`retry-options` rule) [scripts/check-test-cleanup-drift.ts:9-17]().
- Bare recursive `rm` calls inside test lifecycle hooks (`afterEach`, `beforeEach`, etc.) that must use managed helpers like `trackTempRoots` or `removeTempTree` (`recursive-cleanup` rule) [scripts/check-test-cleanup-drift.ts:136-144]().

### Natural Language to Code Entity Space Bridge: Guard Enforcement

```mermaid
graph TD
    subgraph "Natural Language Space"
        DetectInert[""Reject Bun-inert rm retry options in test files""]
        EnforceInventory[""Ensure every test file is tracked by inventory checks""]
    end

    subgraph "Code Entity Space"
        DriftCheck[""checkSource() in scripts/check-test-cleanup-drift.ts""]
        InventoryTest[""trackedTests() in scripts/test-inventory.test.ts""]
    end

    DetectInert --> DriftCheck
    EnforceInventory --> InventoryTest
```

Sources: [scripts/check-test-cleanup-drift.ts:1-27](), [scripts/check-test-cleanup-drift.test.ts:40-66](), [scripts/test-inventory.test.ts:31-46]()

---

## Integration and PostgreSQL Tests

Postgres integration test suites validate database parity, migrations, and concurrency control against live PostgreSQL instances [CONTRIBUTING.md:87-88]().

Schema upgrades and database migrations are verified across versions to ensure schema durability. These tests execute in CI via dedicated validation jobs or database service containers [scripts/validate.ts:40-44]().

Sources: [CONTRIBUTING.md:87-88](), [scripts/validate.ts:40-44]()

---

## GitHub Actions Workflows

Archon's automation pipeline is split across specialized GitHub Actions workflows:

1. **Test Suite (`test.yml`)**: Handles path-filtered change detection via `scripts/should-run-test-suite.ts`, parallelized OS test legs (`ubuntu-latest`, `windows-latest`), schema upgrades, and workflow fixture execution [.github/workflows/test.yml:23-115]().
2. **E2E Smoke Tests (`e2e-smoke.yml`)**: Runs deterministic workflow smoke tests, container isolation tests, and optional AI-credentialed provider tiers [.github/workflows/e2e-smoke.yml:59-162]().
3. **Marketplace Linting (`marketplace-lint.yml`)**: Validates marketplace registry entries against required schemas [CONTRIBUTING.md:49]().
4. **Docs Build (`docs-build.yml`)**: Compiles the Astro/Starlight documentation site to catch build and link errors [.github/workflows/docs-build.yml:1-52]().

Sources: [.github/workflows/test.yml:23-115](), [.github/workflows/e2e-smoke.yml:59-162](), [CONTRIBUTING.md:49](), [.github/workflows/docs-build.yml:1-52]()

---

# Page: Claude Skills and Self-Development

# Claude Skills and Self-Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/direction.md](.archon/direction.md)
- [.archon/sdlc/policy/triage.md](.archon/sdlc/policy/triage.md)
- [.archon/workflow-language-constitution.md](.archon/workflow-language-constitution.md)
- [.archon/workflows/sdlc/.shared/policy-defaults.ts](.archon/workflows/sdlc/.shared/policy-defaults.ts)
- [.archon/workflows/sdlc/.shared/policy/discoveries.md](.archon/workflows/sdlc/.shared/policy/discoveries.md)
- [.archon/workflows/sdlc/.shared/policy/rulings.md](.archon/workflows/sdlc/.shared/policy/rulings.md)
- [.archon/workflows/sdlc/.shared/policy/triage.md](.archon/workflows/sdlc/.shared/policy/triage.md)
- [.archon/workflows/sdlc/CONSTITUTION.md](.archon/workflows/sdlc/CONSTITUTION.md)
- [.archon/workflows/sdlc/discoveries/commands/decide.md](.archon/workflows/sdlc/discoveries/commands/decide.md)
- [.claude/agents/rulecheck-agent.md](.claude/agents/rulecheck-agent.md)
- [.claude/agents/triage-agent.md](.claude/agents/triage-agent.md)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/archon-cli/SKILL.md](.claude/skills/archon-cli/SKILL.md)
- [.claude/skills/archon-cli/authoring/authoring-workflows.md](.claude/skills/archon-cli/authoring/authoring-workflows.md)
- [.claude/skills/archon-cli/authoring/node-reference.md](.claude/skills/archon-cli/authoring/node-reference.md)
- [.claude/skills/archon-cli/authoring/prompting-mistakes.md](.claude/skills/archon-cli/authoring/prompting-mistakes.md)
- [.claude/skills/archon-cli/authoring/variables.md](.claude/skills/archon-cli/authoring/variables.md)
- [.claude/skills/archon-cli/operate/managing-runs.md](.claude/skills/archon-cli/operate/managing-runs.md)
- [.claude/skills/archon-cli/operate/running.md](.claude/skills/archon-cli/operate/running.md)
- [.claude/skills/archon-cli/operate/troubleshooting.md](.claude/skills/archon-cli/operate/troubleshooting.md)
- [.claude/skills/archon-cli/setup/setup-and-config.md](.claude/skills/archon-cli/setup/setup-and-config.md)
- [.claude/skills/rulecheck/SKILL.md](.claude/skills/rulecheck/SKILL.md)
- [.claude/skills/rulecheck/hooks/block-dangerous.sh](.claude/skills/rulecheck/hooks/block-dangerous.sh)
- [.claude/skills/rulecheck/hooks/slack-notify.sh](.claude/skills/rulecheck/hooks/slack-notify.sh)
- [.claude/skills/rulecheck/rules-guide.md](.claude/skills/rulecheck/rules-guide.md)
- [.claude/skills/rulecheck/workshop-guide.md](.claude/skills/rulecheck/workshop-guide.md)
- [.claude/skills/triage/SKILL.md](.claude/skills/triage/SKILL.md)
- [.claude/skills/triage/workshop-guide.md](.claude/skills/triage/workshop-guide.md)
- [.claude/workshop/combined-workshop-rundown.md](.claude/workshop/combined-workshop-rundown.md)
- [.claude/workshop/feature-coverage-matrix.md](.claude/workshop/feature-coverage-matrix.md)
- [.claude/workshop/part2-guide.md](.claude/workshop/part2-guide.md)

</details>



Archon implements a "self-hosting" philosophy where the agentic workflows and skills provided to end-users are concurrently utilized to develop, maintain, and evolve the Archon codebase itself. These capabilities reside in the `.claude/` directory, encompassing custom skills, specialist agents, lifecycle hooks, settings integrations, and maintainer automation pipelines that extend the core Claude Code platform.

Sources: `[.claude/skills/archon-cli/SKILL.md:1-13]()`, `[.claude/agents/rulecheck-agent.md:1-11]()`, `[.claude/settings.json:1-52]()`

---

## 1. The .claude Directory Structure

The `.claude/` directory operates as the primary configuration and extensibility hub for the project repository. It defines how Claude interacts with Archon's monorepo architecture, binding domain-specific knowledge and automated guardrails to execution contexts.

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `skills/` | Entry points for complex agentic workflows, declaring triggers, arguments, and lifecycle hooks. | `[.claude/skills/archon-cli/SKILL.md:1-13](), [.claude/skills/rulecheck/SKILL.md:1-10](), [.claude/skills/triage/SKILL.md:1-10]()` |
| `agents/` | Specialist agent personas with isolated system prompts, toolsets, and persistent memory configurations. | `[.claude/agents/rulecheck-agent.md:1-11](), [.claude/agents/triage-agent.md]()` |
| `commands/` | Markdown-based prompt templates invoked directly by command nodes or maintainer workflows. | `[.archon/commands/maintainer-standup.md](), [.claude/commands/commit.md]()` |
| `agent-memory/` | Persistent state storage for autonomous agents across distinct session executions. | `[.claude/agent-memory/rulecheck-agent/MEMORY.md]()` |
| `workshop/` | Guides, rundowns, and scripts demonstrating platform features and extensibility. | `[.claude/workshop/combined-workshop-rundown.md:1-126](), [.claude/workshop/part2-guide.md]()` |

Sources: `[.claude/skills/archon-cli/SKILL.md:1-13]()`, `[.claude/agents/rulecheck-agent.md:1-11]()`, `[.claude/skills/rulecheck/SKILL.md:1-10]()`, `[.archon/commands/maintainer-standup.md]()`, `[.claude/workshop/combined-workshop-rundown.md:1-126]()`

---

## 2. Core Self-Development Skills

Archon utilizes several core skills to manage its own development lifecycle. These skills leverage isolation features like `context: fork` and specialist agent delegations to prevent intermediate tool outputs and verbose logs from polluting primary conversation contexts.

### Archon CLI Skill (`archon-cli`)
The primary interface for driving Archon through its command-line interface. This skill routes user intents to sub-documentation files handling workflow execution, run management, setup, authoring, and prompting `[.claude/skills/archon-cli/SKILL.md:3-38]()`.

Title: Archon CLI Skill Routing and Sub-Skill Dispatch
```mermaid
graph TD
    UserRequest["User Request"]
    ArchonCLISkill[".claude/skills/archon-cli/SKILL.md"]
    RunWorkflows[".claude/skills/archon-cli/operate/running.md"]
    ManageRuns[".claude/skills/archon-cli/operate/managing-runs.md"]
    SetupConfig[".claude/skills/archon-cli/setup/setup-and-config.md"]
    AuthorWorkflows[".claude/skills/archon-cli/authoring/authoring-workflows.md"]
    ImprovePrompts[".claude/skills/archon-cli/authoring/prompting-mistakes.md"]

    UserRequest --> ArchonCLISkill
    ArchonCLISkill -->|"User wants to Run"| RunWorkflows
    ArchonCLISkill -->|"User wants to Manage"| ManageRuns
    ArchonCLISkill -->|"User wants to Set up"| SetupConfig
    ArchonCLISkill -->|"User wants to Author"| AuthorWorkflows
    ArchonCLISkill -->|"User wants to Improve prompts"| ImprovePrompts
```
Sources: `[.claude/skills/archon-cli/SKILL.md:1-112]()`, `[.claude/skills/archon-cli/operate/running.md]()`, `[.claude/skills/archon-cli/operate/managing-runs.md:1-133]()`

- **Purpose**: Drive Archon through its CLI for tasks like workflow execution, run inspection, configuration management, workflow authoring, and prompt refinement `[.claude/skills/archon-cli/SKILL.md:3-10]()`.
- **Routing**: Employs strict routing criteria to map user inputs to specific subsystem guides `[.claude/skills/archon-cli/SKILL.md:23-38]()`.
- **Workflow Invocation**: Outlines workflow discovery, input contracts, and detached execution flags `[.claude/skills/archon-cli/SKILL.md:40-74]()`.
- **Run Management**: Details control verbs (`approve`, `reject`, `cancel`, `abandon`, `resume`) and JSON output contracts `[.claude/skills/archon-cli/operate/managing-runs.md:46-72]()`.

Sources: `[.claude/skills/archon-cli/SKILL.md:1-112]()`, `[.claude/skills/archon-cli/operate/running.md]()`, `[.claude/skills/archon-cli/operate/managing-runs.md:1-133]()`

### Rulecheck Skill (`rulecheck`)
An autonomous quality assurance agent that scans for rule violations, fixes them inside an isolated worktree, validates changes, and submits a pull request `[.claude/skills/rulecheck/SKILL.md:1-10]()`.

Title: Rulecheck Agent Execution Flow and Meta-Judge Oversight
```mermaid
graph TD
    User["User /rulecheck"]
    Skill[".claude/skills/rulecheck/SKILL.md"]
    Agent[".claude/agents/rulecheck-agent.md"]
    Worktree["Isolated Git Worktree"]
    Rules["AGENTS.md"]
    Memory["Agent Memory"]
    Validation["bun run lint:fix"]
    PR["gh pr create"]
    MetaJudge["Meta-Judge Stop Hook"]

    User --> Skill
    Skill -->|"Launches rulecheck-agent"| Agent
    Agent -->|"isolation: worktree"| Worktree
    Agent -->|"Reads rules"| Rules
    Agent -->|"Reads memory"| Memory
    Agent -->|"Scans and fixes"| Worktree
    Worktree -->|"Validates"| Validation
    Validation -->|"Passes"| PR
    PR -->|"Updates memory"| Memory
    Agent -- "Stops" --> MetaJudge
    MetaJudge -->|"Writes feedback"| Memory
```
Sources: `[.claude/skills/rulecheck/SKILL.md:1-37]()`, `[.claude/agents/rulecheck-agent.md:1-187]()`, `[.claude/skills/rulecheck/hooks/block-dangerous.sh]()`

- **Implementation**: Utilizes `disable-model-invocation: true` in `[.claude/skills/rulecheck/SKILL.md:7-8]()`, forcing the skill to act purely as an orchestrator that invokes `[.claude/agents/rulecheck-agent.md:1-11]()`.
- **Autonomy**: Instructed to iterate continuously until a pull request is created and state is persisted `[.claude/agents/rulecheck-agent.md:73-187]()`.
- **Safety**: Employs a `PreToolUse` hook executing `[.claude/skills/rulecheck/hooks/block-dangerous.sh]()` to block destructive shell commands `[.claude/agents/rulecheck-agent.md:19-24]()`.
- **Self-Correction**: Triggers a meta-judge evaluation on stop, writing structured feedback to `.claude/agent-memory/rulecheck-agent/meta-judge-feedback.md` via `[.claude/agents/rulecheck-agent.md:25-70]()`.

Sources: `[.claude/skills/rulecheck/SKILL.md:1-37]()`, `[.claude/agents/rulecheck-agent.md:1-187]()`, `[.claude/skills/rulecheck/hooks/block-dangerous.sh]()`

### Triage Skill (`triage`)
A dedicated classification skill for GitHub issues and incoming work items `[.claude/skills/triage/SKILL.md:1-10]()`.

- **Agent Delegation**: Delegates classification workloads to `[.claude/agents/triage-agent.md]()`.
- **Context Forking**: Executes with `context: fork`, ensuring that verbose tool outputs remain isolated and only concise summaries return to the primary chat context `[.claude/skills/triage/workshop-guide.md:41-58]()`.
- **Tool Restrictions**: Enforces restricted toolsets (e.g., `Bash(gh *)`, `Read`, `Glob`, `Grep`) as documented in `[.claude/skills/triage/workshop-guide.md:112-127]()`.

Sources: `[.claude/skills/triage/SKILL.md:1-10]()`, `[.claude/agents/triage-agent.md]()`, `[.claude/skills/triage/workshop-guide.md:1-157]()`

### Release Skill (`release`)
Automates the binary compilation, smoke testing, and distribution release pipeline.

- **Pre-flight Smoke Test**: Compiles native binaries using `bun build --compile` and executes `--help` diagnostics to verify module initialization.
- **Changelog Generation**: Assembles human-readable release notes derived from `git log main..dev`.
- **Homebrew Formula Updates**: Atomically updates formula versions and SHA256 checksums subsequent to CI artifact generation.

Sources: `[.claude/skills/release/SKILL.md]()`

---

## 3. Specialist Agents and Persistent Memory

Specialist agents defined within `.claude/agents/` provide narrow, highly optimized execution personas.

| Agent Name | Role | Key Configuration Parameters |
|------------|------|------------------------------|
| `rulecheck-agent` | Autonomous rule enforcement & PR creation | `isolation: worktree`, `memory: project`, `maxTurns: 500`, `model: sonnet` `[.claude/agents/rulecheck-agent.md:7-11]()` |
| `triage-agent` | Issue and PR categorization | Restricted tool permissions (`Bash(gh *)`, `Read`, `Glob`, `Grep`) `[.claude/skills/triage/workshop-guide.md:112-127]()` |

Persistent memory structures within `.claude/agent-memory/` allow agents to retain backlogs, architectural insights, and recurring failure patterns across distinct sessions.

Sources: `[.claude/agents/rulecheck-agent.md:1-11]()`, `[.claude/agents/triage-agent.md]()`, `[.claude/skills/triage/workshop-guide.md:1-157]()`

---

## 4. Commands, Prompt Templates & PRPs

Prompt templates housed in `.claude/commands/` supply structured prose for specific execution contexts, frequently bound to `command:` nodes inside workflow definitions. Examples include `[.archon/commands/maintainer-standup.md]()`, `[.claude/commands/commit.md]()`, and subsystem review scripts.

Prompting rules and practices (PRPs) are enforced via `[.claude/skills/archon-cli/authoring/prompting-mistakes.md]()` and workflow design guides like `[.claude/skills/archon-cli/authoring/authoring-workflows.md]()`, guarding against common AI reasoning pitfalls such as ambiguous output contracts or ungrounded assumptions.

Sources: `[.archon/commands/maintainer-standup.md]()`, `[.claude/commands/commit.md]()`, `[.claude/skills/archon-cli/authoring/prompting-mistakes.md]()`, `[.claude/skills/archon-cli/authoring/authoring-workflows.md]()`

---

## 5. Workshop Guides

The `.claude/workshop/` directory provides comprehensive walkthroughs and teaching scripts for demonstrating Archon's capabilities.

- **`combined-workshop-rundown.md`**: Outlines workshop structure, covering platform features and extensibility `[.claude/workshop/combined-workshop-rundown.md:1-126]()`.
- **`part2-guide.md`**: Focuses on custom skills, agents, hooks, and memory architecture `[.claude/workshop/part2-guide.md:1-187]()`.
- **Specific Guides**: Subdirectory guides like `[.claude/skills/triage/workshop-guide.md]()` and `[.claude/skills/rulecheck/workshop-guide.md]()` detail hands-on demonstrations of autonomy and safety hooks.

Sources: `[.claude/workshop/combined-workshop-rundown.md:1-126]()`, `[.claude/workshop/part2-guide.md:1-187]()`, `[.claude/skills/triage/workshop-guide.md]()`, `[.claude/skills/rulecheck/workshop-guide.md]()`

---

## 6. Maintainer Workflows

Maintainers orchestrate project development and PR reviews using dedicated workflow definitions and automation scripts.

### Maintainer Standup (`maintainer-standup.yaml`)
Automates the compilation of daily maintainer briefings by synthesizing GitHub activity, project direction, and historical state.

Title: Natural Language Space to Code Entity Space - Maintainer Standup Pipeline
```mermaid
graph TD
    NaturalIntent["Natural Intent: /invoke maintainer-standup"] --> YamlConfig[".archon/workflows/maintainer/maintainer-standup.yaml"]
    YamlConfig --> ReadContext["maintainer-standup-read-context.ts"]
    YamlConfig --> FetchData["maintainer-standup-gh-data.ts"]
    ReadContext & FetchData --> PromptTemplate[".archon/commands/maintainer-standup.md"]
    PromptTemplate --> Logger["packages/workflows/src/logger.ts:logWorkflowEvent"]
    Logger --> PersistState[".archon/scripts/maintainer-standup-persist.ts"]
```
Sources: `[.archon/workflows/maintainer/maintainer-standup.yaml]()`, `[.archon/scripts/maintainer-standup-read-context.ts]()`, `[.archon/scripts/maintainer-standup-gh-data.ts]()`, `[.archon/scripts/maintainer-standup-persist.ts]()`

- **Purpose**: Generates status briefings by inspecting project trajectory, maintainer profiles, and open GitHub issues `[.archon/workflows/maintainer/maintainer-standup.yaml]()`.
- **Context Gathering**: Invokes `[.archon/scripts/maintainer-standup-read-context.ts]()` to load local direction files and prior run state.
- **GitHub Integration**: Queries GitHub APIs via `[.archon/scripts/maintainer-standup-gh-data.ts]()`.
- **Persistence**: Persists updated state and review records using `[.archon/scripts/maintainer-standup-persist.ts]()`.

Sources: `[.archon/workflows/maintainer/maintainer-standup.yaml]()`, `[.archon/scripts/maintainer-standup-read-context.ts]()`, `[.archon/scripts/maintainer-standup-gh-data.ts]()`, `[.archon/scripts/maintainer-standup-persist.ts]()`

### PR Review Pipeline (`maintainer-review-pr.yaml`)
Demonstrates multi-stage, parallelized code review execution.

Title: Natural Language Space to Code Entity Space - PR Review Execution Pipeline
```mermaid
graph TD
    Trigger["Natural Intent: Review PR #N"] --> WorkflowDef[".archon/workflows/maintainer/maintainer-review-pr.yaml"]
    WorkflowDef --> Extract["extract-pr-number"]
    Extract --> Fetch["fetch-pr & fetch-diff"]
    Fetch --> Classify["review-classify"]
    Classify --> ParallelReviews["Parallel Command Nodes:<br/>code-review.md<br/>error-handling.md<br/>test-coverage.md"]
    ParallelReviews --> Synthesize["synthesize-review"]
    Synthesize --> Logger["packages/workflows/src/logger.ts:logWorkflowEvent"]
    Logger --> Post["post-review & record-review"]
```
Sources: `[.archon/workflows/maintainer/maintainer-review-pr.yaml]()`, `[packages/workflows/src/logger.ts]()`

- **Execution Steps**: Extracts PR metadata, fetches diffs using `gh`, classifies review scope, and dispatches parallel analytical nodes `[.archon/workflows/maintainer/maintainer-review-pr.yaml]()`.
- **Logging Integration**: Streams node execution and token usage through workflow logging utilities `[packages/workflows/src/logger.ts]()`.

Sources: `[.archon/workflows/maintainer/maintainer-review-pr.yaml]()`, `[packages/workflows/src/logger.ts]()`

---

## 7. Lifecycle Hooks and Safety

Archon integrates with Claude Code's hook architecture (`.claude/settings.json`) to enforce validation constraints and maintain audit trails across sessions.

- **Command Hooks**: Execute external shell scripts, such as `[.claude/skills/rulecheck/hooks/block-dangerous.sh]()` for pre-tool safety checks and `[.claude/skills/rulecheck/hooks/slack-notify.sh]()` for notification dispatch `[.claude/agents/rulecheck-agent.md:19-29]()`.
- **Prompt & Agent Hooks**: Utilize meta-judge agents during lifecycle events (such as `Stop`) to evaluate agent output quality and write structured feedback `[.claude/agents/rulecheck-agent.md:30-70]()`.
- **Settings Integration**: Global lifecycle hooks configured in `[.claude/settings.json:5-51]()` track status changes (e.g., calling `kild agent-status` on `UserPromptSubmit`, `Stop`, and `Notification` events).

Sources: `[.claude/agents/rulecheck-agent.md:12-70]()`, `[.claude/skills/rulecheck/hooks/block-dangerous.sh]()`, `[.claude/skills/rulecheck/hooks/slack-notify.sh]()`, `[.claude/settings.json:1-52]()`

---

# Page: Contributing and Extending Archon

# Contributing and Extending Archon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/engineering.md](.archon/engineering.md)
- [.github/workflows/docs-build.yml](.github/workflows/docs-build.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/adapters/src/forge/checkout-ownership.integration.test.ts](packages/adapters/src/forge/checkout-ownership.integration.test.ts)
- [packages/adapters/src/forge/github/checkout-readiness.ts](packages/adapters/src/forge/github/checkout-readiness.ts)
- [packages/chat-slack/src/test/driver.ts](packages/chat-slack/src/test/driver.ts)
- [packages/core/src/providers/fixtures/process-provider-data.ts](packages/core/src/providers/fixtures/process-provider-data.ts)
- [packages/core/src/providers/fixtures/process-provider.ts](packages/core/src/providers/fixtures/process-provider.ts)
- [packages/core/src/providers/process-provider.test.ts](packages/core/src/providers/process-provider.test.ts)
- [packages/core/src/providers/process-provider.ts](packages/core/src/providers/process-provider.ts)
- [packages/core/src/providers/process-registration.test.ts](packages/core/src/providers/process-registration.test.ts)
- [packages/core/src/providers/process-registration.ts](packages/core/src/providers/process-registration.ts)
- [packages/core/src/test/conversation-detach.ts](packages/core/src/test/conversation-detach.ts)
- [packages/docs-web/src/content/docs/adapters/community/discord.md](packages/docs-web/src/content/docs/adapters/community/discord.md)
- [packages/docs-web/src/content/docs/adapters/community/gitea.md](packages/docs-web/src/content/docs/adapters/community/gitea.md)
- [packages/docs-web/src/content/docs/adapters/community/gitlab.md](packages/docs-web/src/content/docs/adapters/community/gitlab.md)
- [packages/docs-web/src/content/docs/adapters/github.md](packages/docs-web/src/content/docs/adapters/github.md)
- [packages/docs-web/src/content/docs/adapters/index.md](packages/docs-web/src/content/docs/adapters/index.md)
- [packages/docs-web/src/content/docs/adapters/slack.md](packages/docs-web/src/content/docs/adapters/slack.md)
- [packages/docs-web/src/content/docs/contributing/adding-a-community-provider.mdx](packages/docs-web/src/content/docs/contributing/adding-a-community-provider.mdx)
- [packages/docs-web/src/content/docs/contributing/dx-quirks.md](packages/docs-web/src/content/docs/contributing/dx-quirks.md)
- [packages/docs-web/src/content/docs/contributing/index.md](packages/docs-web/src/content/docs/contributing/index.md)
- [packages/docs-web/src/content/docs/contributing/new-developer-guide.md](packages/docs-web/src/content/docs/contributing/new-developer-guide.md)
- [packages/docs-web/src/content/docs/deployment/index.md](packages/docs-web/src/content/docs/deployment/index.md)
- [packages/docs-web/src/content/docs/guides/multi-repo-projects.md](packages/docs-web/src/content/docs/guides/multi-repo-projects.md)
- [packages/docs-web/src/content/docs/guides/publishing-plugins.md](packages/docs-web/src/content/docs/guides/publishing-plugins.md)
- [packages/docs-web/src/content/docs/reference/index.md](packages/docs-web/src/content/docs/reference/index.md)
- [packages/docs-web/src/reverse-proxy.test.ts](packages/docs-web/src/reverse-proxy.test.ts)
- [packages/provider-contract/README.md](packages/provider-contract/README.md)
- [packages/provider-contract/schema/provider-contract.schema.json](packages/provider-contract/schema/provider-contract.schema.json)
- [packages/provider-contract/src/agent-provider.ts](packages/provider-contract/src/agent-provider.ts)
- [packages/provider-contract/src/fixtures/test-provider/main.ts](packages/provider-contract/src/fixtures/test-provider/main.ts)
- [packages/provider-contract/src/index.ts](packages/provider-contract/src/index.ts)
- [packages/provider-contract/src/plugin/compat.test.ts](packages/provider-contract/src/plugin/compat.test.ts)
- [packages/provider-contract/src/plugin/connect.ts](packages/provider-contract/src/plugin/connect.ts)
- [packages/provider-contract/src/plugin/index.ts](packages/provider-contract/src/plugin/index.ts)
- [packages/provider-contract/src/plugin/plugin.test.ts](packages/provider-contract/src/plugin/plugin.test.ts)
- [packages/provider-contract/src/plugin/rpc.test.ts](packages/provider-contract/src/plugin/rpc.test.ts)
- [packages/provider-contract/src/plugin/serve.ts](packages/provider-contract/src/plugin/serve.ts)
- [packages/provider-contract/src/plugin/wire.ts](packages/provider-contract/src/plugin/wire.ts)
- [scripts/fixtures/sdlc-fake-github.ts](scripts/fixtures/sdlc-fake-github.ts)
- [scripts/package-test-groups.test.ts](scripts/package-test-groups.test.ts)
- [scripts/package-test-groups.ts](scripts/package-test-groups.ts)
- [scripts/package-tests.test.ts](scripts/package-tests.test.ts)
- [scripts/package-tests.ts](scripts/package-tests.ts)
- [scripts/repo-tests.test.ts](scripts/repo-tests.test.ts)
- [scripts/repo-tests.ts](scripts/repo-tests.ts)
- [scripts/should-run-test-suite.test.ts](scripts/should-run-test-suite.test.ts)
- [scripts/should-run-test-suite.ts](scripts/should-run-test-suite.ts)
- [scripts/test-suite-outcome.test.ts](scripts/test-suite-outcome.test.ts)
- [scripts/test-suite-outcome.ts](scripts/test-suite-outcome.ts)
- [scripts/update-test-weights.ts](scripts/update-test-weights.ts)
- [scripts/validate.test.ts](scripts/validate.test.ts)
- [scripts/validate.ts](scripts/validate.ts)

</details>



## Purpose and Scope
This page serves as the comprehensive technical guide for contributing to and extending Archon. It details code quality and lint conventions, engineering rules under `CONTRIBUTING.md` and `AGENTS.md`, the implementation patterns for adding AI providers and platform adapters, out-of-process plugin protocols, development tooling, port allocation mechanics, test isolation rules, and the workflow marketplace submission process.

---

## 1. Contributing Guidelines and Engineering Rules

Archon maintains strict standards for code quality, architectural purity, and maintainability, governed by `CONTRIBUTING.md` and `AGENTS.md`.

### Code Quality, Biome, and Testing Conventions
- **Test Discovery & Isolation**: Packages using the shared test runner automatically discover tests under `src` (`*.test.ts`, `*.spec.ts`, and their `.tsx` equivalents) [CONTRIBUTING.md:17-18](). Tests utilizing `mock.module()` must be prefixed with the exact line `// @archon-test-isolated` [CONTRIBUTING.md:19-21](). Always execute tests via `bun run test` from the root to preserve process isolation and prevent mock pollution [CONTRIBUTING.md:23-28, 75]().
- **Validation Suite**: `scripts/validate.ts` orchestrates local checks [CONTRIBUTING.md:62](). Running `bun run validate` executes static checks, Biome linting/formatting (`biome.jsonc`), SDK type conformance, and tests [CONTRIBUTING.md:31-34]().
- **SDK Type Exceptions**: External SDK types must be imported directly rather than restated [CONTRIBUTING.md:43-44](). Inevitable boundary copies or independent same-name types must be recorded in `scripts/sdk-type-exceptions.ts` and validated via `scripts/sdk-type-conformance.test.ts` [CONTRIBUTING.md:45-50]().
- **Formatting**: Formatting enforces 2 spaces, single quotes, semicolons, 100-column width, and LF line endings across all operating systems via Biome [CONTRIBUTING.md:36-38]().
- **Ratchet**: The complexity ratchet (`bun run check:ratchet`) prevents functions from exceeding cognitive complexity 15 and source files from exceeding 800 lines relative to `origin/dev` [CONTRIBUTING.md:46-50]().

#### Diagram: Validation and Lint Pipeline
Title: "Validation and Lint Pipeline Architecture"
```mermaid
graph TD
    Developer["DeveloperCodeChange"] --> ValidateScript["scripts/validate.ts"];
    ValidateScript --> BiomeLint["BiomeLintingEngine biome.jsonc"];
    ValidateScript --> TypeCheck["TypeScriptAPIAnalyzer"];
    ValidateScript --> SDKConformance["scripts/sdk-type-conformance.test.ts"];
    ValidateScript --> UnitTests["BunTestRunner bun-test"];
    BiomeLint -->|Check| Formatted["FormattedCode"];
    TypeCheck -->|Check| SoundTypes["StrictTypes"];
    SDKConformance -->|Check| ValidSDK["ValidSDKCopies"];
    UnitTests -->|Check| PassingSuites["PassingTests"];
    Formatted --> PipelineSuccess["PipelineSuccessGate"];
    SoundTypes --> PipelineSuccess;
    ValidSDK --> PipelineSuccess;
    PassingSuites --> PipelineSuccess;
```
Sources: [CONTRIBUTING.md:31-50](), [scripts/validate.ts:16-109]()

---

## 2. Adding Platform Adapters

Platform adapters bridge external messaging surfaces (Slack, Telegram, Discord, GitHub, Web UI) to the core orchestrator (`OrchestratorAgent`).

### IPlatformAdapter Interface and Implementation
Every platform adapter implements `IPlatformAdapter`, exposing methods for transmission (`sendMessage`), threading (`ensureThread`), and streaming modes (`getStreamingMode`).
- **Lazy Logger Pattern**: To prevent uninitialized or mocked logger races during test boots, modules use lazy loggers like `createLogger()` [packages/core/src/providers/process-provider.ts:84-86]().
- **Webhook Verification**: Forge webhooks enforce signature verification (e.g., GitHub HMAC-SHA256 headers).
- **Message Splitting**: Adapters handling chat transport must split messages to comply with platform character limits (e.g., Discord or Telegram).

#### Diagram: Platform Adapter Request Flow
Title: "Platform Adapter Natural Language to Orchestrator Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMessage["UserChatOrIssueComment"]
        PlatformWebhook["ExternalPlatformWebhookPayload"]
    end

    subgraph "Code Entity Space"
        Adapter["IPlatformAdapter Implementation"]
        Verify["verifyWebhookSignature"]
        Lock["ConversationLockManager"]
        Orchestrator["OrchestratorAgent"]
    end

    UserMessage --> PlatformWebhook
    PlatformWebhook -->|POST /api/webhooks| Adapter
    Adapter --> Verify
    Verify -->|Valid| Lock
    Lock -->|AcquireLock| Orchestrator
```
Sources: [packages/core/src/providers/process-provider.ts:84-86]()

---

## 3. Adding AI Providers and Community Plugins

Archon supports native AI providers (Claude, Codex) and out-of-process process-isolated provider plugins via `@archon/provider-contract`.

### IAgentProvider and Provider Capabilities
`IAgentProvider` defines the agent interaction boundary: `sendQuery`, capability declarations (`ProviderCapabilities`), credential resolution, and diagnostic reporting [packages/provider-contract/src/index.ts:78-97]().

### Out-of-Process Provider Plugins
Community providers can be packaged independently as binary plugins using `@archon/provider-contract/plugin` [packages/provider-contract/README.md:26-41]().
- **Plugin Protocol**: The host and plugin communicate over UTF-8 byte streams (`ReadableStream<Uint8Array>` and `WritableStream<Uint8Array>`) using `serveProvider` and `connectProvider` [packages/provider-contract/README.md:28-41]().
- **Process Spawning**: `startProcess` in `packages/core/src/providers/process-provider.ts` manages subprocess lifecycle, argument validation, and credential environment injection [packages/core/src/providers/process-provider.ts:70-110]().

#### Diagram: Provider Plugin Handshake and Execution
Title: "Out-of-Process Provider Plugin Handshake"
```mermaid
graph TD
    subgraph "Natural Language Space"
        PromptText["AgentPromptQueryText"]
    end

    subgraph "Code Entity Space"
        HostProcess["startProcess ProcessProviderRegistration"]
        PluginClient["connectProvider PluginClient"]
        PluginServer["serveProvider ExampleProvider"]
        StreamPipe["ReadableWritableStreamChannel"]
    end

    PromptText --> HostProcess
    HostProcess --> PluginClient
    PluginClient -->|RPC Request| StreamPipe
    StreamPipe --> PluginServer
    PluginServer -->|ProviderChunk Stream| StreamPipe
    StreamPipe --> PluginClient
    PluginClient -->|yield ProviderChunk| HostProcess
```
Sources: [packages/provider-contract/README.md:26-41](), [packages/core/src/providers/process-provider.ts:70-138]()

---

## 4. Community Forge and Chat Adapters and Workflow Marketplace

Community forge and chat integrations implement standardized extension protocols.

### Workflow Marketplace Submission Process
Developers can publish workflow packs, forge plugins, provider plugins, or chat plugins on GitHub and list them on the Archon marketplace [packages/docs-web/src/content/docs/contributing/adding-a-community-provider.mdx:6-10]().
1. **Repository & Manifest**: Place `archon-plugin.json` in the plugin root (repository root or subdirectory).
2. **Commit SHA Pinning**: Pin installations to specific 40-character commit SHAs or release tags.
3. **Marketplace Listing**: Add entries to `packages/docs-web/src/data/marketplace.ts` with valid slugs, authors, tags, and semver compatibility ranges.

Sources: [packages/docs-web/src/content/docs/contributing/adding-a-community-provider.mdx:1-99]()

---

## 5. Development Tooling and Port Allocation

Archon provides specific tooling for local development orchestration via `scripts/dev.ts` and automated port allocation.

### Port Allocation Mechanics
Port allocation uses utility functions to resolve preferred ports for development servers:
1. **Explicit Environment Variable**: Respects `PORT` or `ARCHON_DEV_SERVER_PORT` without probing.
2. **Worktree Isolation**: Calculates deterministic port offsets based on a hash of the Git worktree path (yielding predictable ranges).
3. **Availability Probing**: Tests port binding via temporary socket creation to avoid collision conflicts.

Sources: [scripts/repo-tests.ts:1-162]()

---

## 6. Test Isolation and Mocking

Testing asynchronous and global state in Archon requires careful adherence to isolation conventions.
- **`mock.module()` Rules**: Because Bun's `mock.module()` is process-global, files employing it must be isolated using the `// @archon-test-isolated` directive [CONTRIBUTING.md:19-21]().
- **Command Invocation**: Always execute tests via `bun run test` from the root to preserve per-package test execution boundaries governed by `scripts/repo-tests.ts` [scripts/repo-tests.ts:1-27]().

Sources: [CONTRIBUTING.md:17-28](), [scripts/repo-tests.ts:1-27]()

---

## 7. Summary Table: Where to Extend

| Extension Goal | Target Directory | Key Interface / Entity |
| :--- | :--- | :--- |
| **New Chat Platform** | `packages/adapters/` | `IPlatformAdapter` |
| **New Git Forge** | `packages/adapters/` | `IPlatformAdapter` + Webhook route |
| **New AI Provider** | `packages/providers/` | `IAgentProvider` + `registerProvider` |
| **Out-of-Process Plugin** | External Repository | `serveProvider` / `archon-plugin.json` |
| **Marketplace Entry** | `packages/docs-web/src/data/` | `MarketplaceEntry` in `marketplace.ts` |

Sources: [packages/docs-web/src/content/docs/contributing/adding-a-community-provider.mdx:1-40]()

---

# Page: Documentation Site (@archon/docs-web)

# Documentation Site (@archon/docs-web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homebrew/archon.rb](homebrew/archon.rb)
- [packages/adapters/src/forge/checkout-ownership.integration.test.ts](packages/adapters/src/forge/checkout-ownership.integration.test.ts)
- [packages/adapters/src/forge/github/checkout-readiness.ts](packages/adapters/src/forge/github/checkout-readiness.ts)
- [packages/docs-web/astro.config.mjs](packages/docs-web/astro.config.mjs)
- [packages/docs-web/src/content.config.ts](packages/docs-web/src/content.config.ts)
- [packages/docs-web/src/content/docs/adapters/community/discord.md](packages/docs-web/src/content/docs/adapters/community/discord.md)
- [packages/docs-web/src/content/docs/adapters/community/gitea.md](packages/docs-web/src/content/docs/adapters/community/gitea.md)
- [packages/docs-web/src/content/docs/adapters/community/gitlab.md](packages/docs-web/src/content/docs/adapters/community/gitlab.md)
- [packages/docs-web/src/content/docs/adapters/github.md](packages/docs-web/src/content/docs/adapters/github.md)
- [packages/docs-web/src/content/docs/adapters/index.md](packages/docs-web/src/content/docs/adapters/index.md)
- [packages/docs-web/src/content/docs/adapters/slack.md](packages/docs-web/src/content/docs/adapters/slack.md)
- [packages/docs-web/src/content/docs/contributing/index.md](packages/docs-web/src/content/docs/contributing/index.md)
- [packages/docs-web/src/content/docs/contributing/new-developer-guide.md](packages/docs-web/src/content/docs/contributing/new-developer-guide.md)
- [packages/docs-web/src/content/docs/deployment/index.md](packages/docs-web/src/content/docs/deployment/index.md)
- [packages/docs-web/src/content/docs/getting-started/configuration.md](packages/docs-web/src/content/docs/getting-started/configuration.md)
- [packages/docs-web/src/content/docs/getting-started/installation.md](packages/docs-web/src/content/docs/getting-started/installation.md)
- [packages/docs-web/src/content/docs/getting-started/quick-start.md](packages/docs-web/src/content/docs/getting-started/quick-start.md)
- [packages/docs-web/src/content/docs/guides/index.md](packages/docs-web/src/content/docs/guides/index.md)
- [packages/docs-web/src/content/docs/guides/multi-repo-projects.md](packages/docs-web/src/content/docs/guides/multi-repo-projects.md)
- [packages/docs-web/src/content/docs/reference/index.md](packages/docs-web/src/content/docs/reference/index.md)
- [packages/docs-web/src/reverse-proxy.test.ts](packages/docs-web/src/reverse-proxy.test.ts)
- [packages/docs-web/src/styles/custom.css](packages/docs-web/src/styles/custom.css)

</details>



The `@archon/docs-web` package hosts the Archon documentation site, built using Astro [packages/docs-web/astro.config.mjs:1-51]() with the Starlight theme [packages/docs-web/astro.config.mjs:3-3](). This site serves as the primary source of truth for Archon's features, usage, architecture, and deployment options. It includes structured Starlight content collections, a project roadmap, custom redirects and registry management, and specialized raw markdown and `llms.txt` routes designed for AI agent and LLM consumption via the `starlight-llms-txt` plugin [packages/docs-web/astro.config.mjs:4-4]().

Sources:
- [packages/docs-web/astro.config.mjs:1-51]()

## Content Collections and Structure

The documentation content is managed using Astro's content collections feature via Starlight loaders and schemas in `packages/docs-web/src/content.config.ts`. This validates frontmatter fields including category, area, audience, and status across all documentation pages.

The directory layout inside `src/content/docs` maps directly to Starlight sidebar sections and URL paths:
*   `getting-started/`: Installation, configuration, and quick-start guides [packages/docs-web/astro.config.mjs:93-95]()
*   `guides/`: How-to workflows, commands, and node configurations [packages/docs-web/astro.config.mjs:97-99]()
*   `adapters/`: Platform and integration guides [packages/docs-web/astro.config.mjs:101-103]()
*   `deployment/`: Production deployment and setup guides [packages/docs-web/astro.config.mjs:105-107]()
*   `reference/`: Technical references for CLI, configuration, and workflows [packages/docs-web/astro.config.mjs:109-111]()
*   `contributing/`: Contributor guidelines [packages/docs-web/astro.config.mjs:113-115]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CC["MarkdownDocs"] --> SC["ContentCollectionLoader"]
    end
    subgraph "CodeEntitySpace"
        SC -->|Loads| TS["packages/docs-web/src/content.config.ts"]
        TS --> AC["packages/docs-web/astro.config.mjs"]
        AC --> ST["StarlightPluginRuntime"]
    end
```
**Diagram: Content Collection Architecture and Runtime Binding**

Sources:
- [packages/docs-web/astro.config.mjs:93-115]()

## Astro Configuration and Sidebar

The core configuration resides in `packages/docs-web/astro.config.mjs`, which initializes Starlight with custom metadata, custom CSS (`packages/docs-web/src/styles/custom.css`), retired registry slug redirects [packages/docs-web/astro.config.mjs:8-29](), folded page redirects [packages/docs-web/astro.config.mjs:32-49](), and the `starlightLlmsTxt` plugin [packages/docs-web/astro.config.mjs:4-4]().

The sidebar navigation uses explicit links and autogenerated sections defined in `astro.config.mjs`:

```mermaid
graph TD
    subgraph "ConfigSpace"
        CFG["packages/docs-web/astro.config.mjs::defineConfig"] --> SB["starlight::sidebar"]
        SB --> RM["{ label: '🗺️ Roadmap', link: '/roadmap/' }"]
        SB --> PL["{ label: 'Plugins', link: '/plugins/' }"]
        SB --> GS["{ label: 'Getting Started', autogenerate: getting-started }"]
        SB --> GD["{ label: 'Guides', autogenerate: guides }"]
    end
```
**Diagram: Sidebar Navigation Configuration Mapping**

Styling overrides are applied via `packages/docs-web/src/styles/custom.css`, customizing CSS variables for dark mode surfaces, custom typography, and hero block spacing [packages/docs-web/src/styles/custom.css:1-35]().

Sources:
- [packages/docs-web/astro.config.mjs:8-116]()
- [packages/docs-web/src/styles/custom.css:1-35]()

## Raw Markdown and LLMs.txt Routes

To support AI consumption, Archon provides dedicated raw Markdown routes and `llms.txt` generation via the `starlight-llms-txt` plugin initialized in `packages/docs-web/astro.config.mjs` [packages/docs-web/astro.config.mjs:120-174]().

The plugin configures:
*   Project description and detailed summaries for LLM agents [packages/docs-web/astro.config.mjs:120-124]()
*   `customSets` categorizing paths into logical subsets such as Getting Started, Guides, Adapters, Deployment, Reference, and Contributing [packages/docs-web/astro.config.mjs:129-160]()
*   `optionalLinks` mapping external pages like the homepage and roadmap into the LLM sitemap [packages/docs-web/astro.config.mjs:163-174]()
*   `promote` entries ensuring critical documentation pages rank first in ingestion indices [packages/docs-web/astro.config.mjs:177-177]()

Sources:
- [packages/docs-web/astro.config.mjs:120-177]()

## Marketplace and Roadmap Pages

The site includes custom routing configurations for plugins and workflows. Legacy workflow registry slugs are automatically redirected to guide references or plugin listings via `retiredRegistryRedirects` and `foldedPageRedirects` defined in `packages/docs-web/astro.config.mjs` [packages/docs-web/astro.config.mjs:8-49](), ensuring backward compatibility for shared bookmarks and external links.

Sources:
- [packages/docs-web/astro.config.mjs:8-49]()

## Deploy-Docs Workflow

The documentation site deployment process is managed via GitHub Actions workflows and local build scripts. It ensures that Astro builds static assets, generates the `llms.txt` artifacts via `starlight-llms-txt`, and publishes the documentation site correctly.

Sources:
- [packages/docs-web/astro.config.mjs:1-51]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.archon/scripts/__tests__/merge-queue.test.ts](.archon/scripts/__tests__/merge-queue.test.ts)
- [.archon/workflows/sdlc/.shared/launch.ts](.archon/workflows/sdlc/.shared/launch.ts)
- [.archon/workflows/sdlc/.shared/merge.ts](.archon/workflows/sdlc/.shared/merge.ts)
- [.archon/workflows/sdlc/.shared/own-prs.ts](.archon/workflows/sdlc/.shared/own-prs.ts)
- [.archon/workflows/sdlc/.shared/policy/merge.md](.archon/workflows/sdlc/.shared/policy/merge.md)
- [.archon/workflows/sdlc/README.md](.archon/workflows/sdlc/README.md)
- [.archon/workflows/sdlc/build-queue/scripts/ruling.ts](.archon/workflows/sdlc/build-queue/scripts/ruling.ts)
- [.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml](.archon/workflows/sdlc/merge-queue/archon-merge-queue.yaml)
- [.archon/workflows/sdlc/merge-queue/commands/sweep.md](.archon/workflows/sdlc/merge-queue/commands/sweep.md)
- [.archon/workflows/sdlc/merge-queue/scripts/facts.ts](.archon/workflows/sdlc/merge-queue/scripts/facts.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/gate.ts](.archon/workflows/sdlc/merge-queue/scripts/gate.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/record.ts](.archon/workflows/sdlc/merge-queue/scripts/record.ts)
- [.archon/workflows/sdlc/merge-queue/scripts/ruling.ts](.archon/workflows/sdlc/merge-queue/scripts/ruling.ts)
- [.archon/workflows/sdlc/review/commands/review-synthesize.md](.archon/workflows/sdlc/review/commands/review-synthesize.md)
- [.claude/skills/archon-cli/operate/queues.md](.claude/skills/archon-cli/operate/queues.md)
- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/adapters/package.json](packages/adapters/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/db/workflows.resume-cas.integration.test.ts](packages/core/src/db/workflows.resume-cas.integration.test.ts)
- [packages/core/src/db/workflows.ts](packages/core/src/db/workflows.ts)
- [packages/core/src/workflows/store-adapter.test.ts](packages/core/src/workflows/store-adapter.test.ts)
- [packages/core/src/workflows/store-adapter.ts](packages/core/src/workflows/store-adapter.ts)
- [packages/docs-web/package.json](packages/docs-web/package.json)
- [packages/docs-web/src/content/docs/getting-started/sdlc-factory.md](packages/docs-web/src/content/docs/getting-started/sdlc-factory.md)
- [packages/docs-web/src/content/docs/reference/sdlc-workflows.md](packages/docs-web/src/content/docs/reference/sdlc-workflows.md)
- [packages/git/package.json](packages/git/package.json)
- [packages/isolation/package.json](packages/isolation/package.json)
- [packages/paths/package.json](packages/paths/package.json)
- [packages/providers/package.json](packages/providers/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/web/package.json](packages/web/package.json)
- [packages/workflows/package.json](packages/workflows/package.json)
- [packages/workflows/src/dag-executor.test.ts](packages/workflows/src/dag-executor.test.ts)
- [packages/workflows/src/dag-executor.ts](packages/workflows/src/dag-executor.ts)
- [packages/workflows/src/executor.ts](packages/workflows/src/executor.ts)
- [packages/workflows/src/include-expander.test.ts](packages/workflows/src/include-expander.test.ts)
- [packages/workflows/src/include-expander.ts](packages/workflows/src/include-expander.ts)
- [packages/workflows/src/loader.test.ts](packages/workflows/src/loader.test.ts)
- [packages/workflows/src/loader.ts](packages/workflows/src/loader.ts)
- [packages/workflows/src/schemas/dag-node.ts](packages/workflows/src/schemas/dag-node.ts)
- [packages/workflows/src/schemas/index.ts](packages/workflows/src/schemas/index.ts)
- [packages/workflows/src/schemas/workflow-run.ts](packages/workflows/src/schemas/workflow-run.ts)
- [packages/workflows/src/script-node-deps.test.ts](packages/workflows/src/script-node-deps.test.ts)
- [packages/workflows/src/store.ts](packages/workflows/src/store.ts)
- [packages/workflows/src/workflow-discovery.ts](packages/workflows/src/workflow-discovery.ts)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout Archon. It serves as a technical reference for onboarding engineers to understand how high-level concepts map to specific implementation details in the code.

## Core Domain Concepts

### Workflow
A **Workflow** is a Directed Acyclic Graph (DAG) of execution nodes defined in a YAML file. It codifies a development process (e.g., `fix-github-issue`, `plan-to-pr`) into discrete, repeatable steps.
*   **Implementation**: Defined by the `WorkflowDefinition` type [packages/workflows/src/schemas/workflow.ts:36-39]() and parsed by the `parseWorkflow` function [packages/workflows/src/loader.ts:48-48]().
*   **Storage**: Workflows are discovered from bundled defaults, global user config (`~/.archon`), or project-local `.archon/workflows/` directories [packages/workflows/src/dag-executor.ts:14-15]().

Sources: [packages/workflows/src/schemas/workflow.ts:36-39](), [packages/workflows/src/loader.ts:48-48](), [packages/workflows/src/dag-executor.ts:14-15]()

### DAG Node
The fundamental unit of execution within a workflow. Each node represents a specific action, such as running a bash command, prompting an AI, or seeking human approval.
*   **Types**: `AgentNode`, `ExecNode`, `LoopNode`, `LoopGroupNode`, `GateNode`, `WaitNode`, `HaltNode`, `WorkflowNode`, `ComposeFanOutNode` [packages/workflows/src/schemas/index.ts:30-36]().
*   **Execution**: Handled by `executeDagWorkflow` which resolves the graph into topological layers for concurrent execution [packages/workflows/src/dag-executor.ts:94-94]().

Sources: [packages/workflows/src/schemas/index.ts:30-36](), [packages/workflows/src/dag-executor.ts:94-94]()

### Isolation Environment (Worktree)
A dedicated, isolated directory where a workflow run executes. Archon uses **Git Worktrees** to ensure that parallel workflow runs do not interfere with each other or the user's main working directory.
*   **Implementation**: Managed by the `WorktreeProvider` [packages/isolation/src/providers/worktree.ts:84-84]() and the `IsolationResolver` [packages/isolation/src/resolver.ts:20-20]().
*   **Lifecycle**: Includes branch synchronization via `syncWorkspace` [packages/git/src/index.ts:68](), creation, and eventual cleanup.

Sources: [packages/isolation/src/providers/worktree.ts:84-84](), [packages/isolation/src/resolver.ts:20-20](), [packages/git/src/index.ts:68]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DAG node** | The fundamental unit of execution in a workflow, representing an action like an AI prompt, script, or human approval. | [packages/workflows/src/schemas/index.ts:30-36]() |
| **Trigger Rule** | Defines the conditions under which a DAG node will execute based on the outcomes of its upstream dependencies. Options include `all_success`, `one_success`, `none_failed_min_one_success`, `all_done`. | [packages/workflows/src/schemas/dag-node.ts:49-54]() |
| **`loop_group`** | A workflow node type that executes a sub-workflow multiple times, often in parallel, for each item in a collection. It manages the fan-out and aggregation of results. | [packages/workflows/src/schemas/index.ts:33-33]() |
| **`gate`** | A workflow node type that pauses execution, requiring explicit human approval or rejection to proceed. | [packages/workflows/src/schemas/index.ts:34-34]() |
| **Outcome vs Status** | `status` (`pending`, `running`, `completed`, `failed`, `cancelled`, `paused`) describes the engine's lifecycle state of a workflow run or node. `outcome` (`succeeded`, `failed`) is a workflow-authored verdict, independent of the engine's lifecycle, indicating the workflow's intended result. | [packages/workflows/src/schemas/workflow-run.ts:20-27](), [packages/workflows/src/schemas/workflow-run.ts:34-42]() |
| **Workflow Source Capture** | The process of copying the workflow definition and its associated resources (commands, scripts) into the run's artifact directory at the start of execution, ensuring determinism and reproducibility. | [packages/workflows/src/workflow-source.ts:17-21]() |
| **Adoption Lane** | A mechanism for a workflow run to "adopt" an existing isolation environment (worktree) rather than creating a new one, typically for resuming a previous run or working on a specific branch/issue. | [packages/core/src/operations/workflow-adoption.ts:15-15]() |
| **Dry-Run Stubs** | Mock implementations used during workflow dry runs to simulate external interactions (e.g., AI responses, script outputs) without actually executing them. | [packages/workflows/src/dry-run.ts:15-15]() |
| **Fixture Declaration** | Configuration within a workflow test that defines expected inputs and outputs for nodes, allowing for deterministic testing of workflow logic. | [packages/workflows/src/fixture-runner.ts:15-15]() |
| **Model Tier/Alias** | A user-defined or system-defined label (e.g., `small`, `medium`, `large`) that maps to a specific AI model and its associated reasoning effort level, allowing users to control cost and performance. | [packages/workflows/src/model-validation.ts:15-15](), [packages/workflows/src/schemas/effort.ts:18-18]() |
| **Isolation Environment** | A dedicated, isolated directory where a workflow run executes, typically a Git worktree. | [packages/isolation/src/types.ts:15-15]() |
| **Worktree Layouts** | Different organizational structures for Git worktrees, such as `flat` (all worktrees in one directory) or `nested` (worktrees organized by owner/repo). | [packages/git/src/worktree.ts:11-11]() |
| **ProviderCapabilities** | A feature matrix (boolean flags) describing what an AI provider supports (e.g., `mcp`, `hooks`, `thinkingControl`). | [packages/provider-contract/src/index.ts:10-25]() |
| **Skill API** | The single mutation surface used by the experimental Console UI to interact with the Archon backend. | [packages/web/src/experiments/console/skills/index.ts:1-5]() |
| **Four Primitives** | The core entities in the Console experiment's mental model: Project, Run, Workflow, and Worktree. | [packages/docs-web/src/content/docs/book/quick-reference.md:10-15]() |
| **SDLC Pack** | A collection of bundled workflows (`implement`, `validate`, `review`, `deliver`, `ship`, `upkeep`, `plan`, `triage`, `investigate`) designed to automate common Software Development Lifecycle tasks. | [packages/docs-web/src/content/docs/guides/sdlc-pack.md:1-1]() |
| **Specialist Lenses** | Specific review criteria or perspectives applied during the `review` phase of the SDLC pack, often implemented as separate AI prompts or tools. | [packages/docs-web/src/content/docs/guides/sdlc-pack.md:1-1]() |
| **API Gate** | Middleware in the HTTP server that enforces authentication, authorization, and other cross-cutting concerns for API endpoints. | [packages/server/src/index.ts:100-100]() |
| **Detached Run** | A workflow run initiated from the CLI that continues execution in the background, independent of the CLI process. | [packages/cli/src/cli.ts:100-100]() |
| **Path-Lock** | A mechanism to prevent multiple concurrent workflow runs from modifying the same working directory, ensuring data integrity. | [packages/workflows/src/dag-executor.ts:144-146]() |
| **Sub-run** | A workflow node type that executes another workflow as a child process, allowing for modularity and reuse. | [packages/workflows/src/schemas/index.ts:35-35]() |
| **Attention Queue** | A queue tracking paused runs awaiting human attention or input, supporting streaming observation via `--watch`. | [packages/workflows/src/attention-queue.ts:1-20]() |
| **Run Budget** | A run-level spending and execution cap (`max_work_units`, `max_spend_usd`) enforced before each node execution attempt. | [packages/workflows/src/run-budget.ts:1-30]() |
| **Workflow Pack/Plugin** | A collection of related workflows, commands, and scripts packaged together and managed via the CLI or marketplace. | [packages/workflows/src/packaged-workflow.ts:1-1]() |
| **Forge Plugin** | An installable out-of-process plugin providing platform integration with code hosting services like GitHub or GitLab. | [packages/forge/src/index.ts:1-6]() |
| **Chat Plugin Contract** | The wire schema and protocol definition (`@archon/chat-contract`) governing out-of-process chat platform integrations (e.g., Slack). | [packages/chat-contract/src/index.ts:1-7]() |

Sources: [packages/workflows/src/schemas/index.ts:30-36](), [packages/workflows/src/schemas/dag-node.ts:49-54](), [packages/workflows/src/schemas/workflow-run.ts:20-42](), [packages/workflows/src/workflow-source.ts:17-21](), [packages/core/src/operations/workflow-adoption.ts:15-15](), [packages/workflows/src/dry-run.ts:15-15](), [packages/workflows/src/fixture-runner.ts:15-15](), [packages/workflows/src/model-validation.ts:15-15](), [packages/isolation/src/types.ts:15-15](), [packages/git/src/worktree.ts:11-11](), [packages/provider-contract/src/index.ts:10-25](), [packages/web/src/experiments/console/skills/index.ts:1-5](), [packages/server/src/index.ts:100-100](), [packages/cli/src/cli.ts:100-100](), [packages/workflows/src/dag-executor.ts:144-146](), [packages/workflows/src/attention-queue.ts:1-20](), [packages/workflows/src/run-budget.ts:1-30](), [packages/workflows/src/packaged-workflow.ts:1-1](), [packages/forge/src/index.ts:1-6](), [packages/chat-contract/src/index.ts:1-7]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping (Orchestration)
The following diagram illustrates how a user's natural language request is transformed into code entities that trigger workflow execution.

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph TD
    User["UserMessage"] -- "handleMessage()" --> Orchestrator["OrchestratorAgent"]
    
    subgraph "LogicSpace"
        Orchestrator -- "parseOrchestratorCommands()" --> Intent{"Intent?"}
        Intent -- "/invoke-workflow" --> AIAgent["OrchestratorAgent (LLM)"]
        Intent -- "Slash Command" --> CommandHandler["command-handler.ts"]
    end

    subgraph "CodeEntitySpace"
        CommandHandler -- "resumeWorkflow()" --> WorkflowExecutor["executor.ts"]
        AIAgent -- "dispatchBackgroundWorkflow()" --> WorkflowExecutor
        WorkflowExecutor -- "executeDagWorkflow()" --> DAGExecutor["dag-executor.ts"]
        DAGExecutor -- "updates" --> RunTable[("remote_agent_workflow_runs")]
    end
```
Sources: [packages/core/src/orchestrator/orchestrator-agent.ts:82-87](), [packages/core/src/handlers/command-handler.ts:33-35](), [packages/workflows/src/dag-executor.ts:94-94](), [packages/core/src/orchestrator/orchestrator-agent.ts:34-36](), [packages/workflows/src/executor.ts:166-174]()

---

### Execution Environment Mapping
This diagram bridges the concept of "Isolation" to the specific Git and Database entities that manage it.

Title: "Isolation Environment Mapping"
```mermaid
graph LR
    subgraph "DomainConcept"
        Run["WorkflowRun"]
        Env["IsolatedEnv"]
    end

    subgraph "CodeImplementation"
        Run --> WorkflowRun["WorkflowRun (Schema)"]
        WorkflowRun -- "working_path" --> FS["FileSystemPath"]
        Env --> IsolationResolver["IsolationResolver.ts"]
        IsolationResolver -- "calls" --> WorktreeProvider["WorktreeProvider.ts"]
        WorktreeProvider -- "creates" --> GitWT["git worktree add"]
    end

    subgraph "Persistence"
        WorkflowRun -- "FK: codebase_id" --> CodebaseTable[("remote_agent_codebases")]
        WorkflowRun -- "FK: isolation_env_id" --> EnvTable[("remote_agent_isolation_environments")]
    end
```
Sources: [packages/workflows/src/schemas/workflow-run.ts:11-15](), [packages/isolation/src/resolver.ts:20-20](), [packages/isolation/src/providers/worktree.ts:84-84](), [packages/git/src/worktree.ts:11-11](), [packages/core/src/db/workflows.ts:90]()

---

## Database Entities

Archon uses a set of core tables prefixed with `remote_agent_` to manage state.

*   **`remote_agent_workflow_runs`**: Tracks the lifecycle, status, and metadata of every workflow execution [packages/core/src/db/workflows.ts:90]().
*   **`remote_agent_conversations`**: Stores the session state for chat-based interactions [packages/core/src/db/conversations.ts:20-20]().
*   **`remote_agent_codebases`**: Registers repositories that Archon is authorized to manage [packages/core/src/db/codebases.ts:21-21]().
*   **`remote_agent_isolation_environments`**: Tracks active and stale git worktrees to prevent resource leaks [packages/core/src/db/isolation-environments.ts:13-13]().
*   **`remote_agent_workflow_node_sessions`**: Persists session identifiers (e.g., AI thread IDs) for individual nodes within a run [packages/core/src/db/workflows.ts:90]().

Sources: [packages/core/src/db/workflows.ts:90](), [packages/core/src/db/conversations.ts:20-20](), [packages/core/src/db/codebases.ts:21-21](), [packages/core/src/db/isolation-environments.ts:13-13](), [packages/core/src/db/workflows.ts:90]()

---

## Workflow Execution States

Nodes and Workflow Runs progress through a specific state machine:

| State | Description |
| :--- | :--- |
| `pending` | Initial state before execution begins. |
| `running` | Actively executing logic (AI query, bash script, etc.). |
| `paused` | Waiting for human intervention (e.g., an `ApprovalNode` or `WaitNode` with `attention`). |
| `completed` | Finished successfully. |
| `failed` | Terminated due to an error. Includes `error_type` (FATAL vs TRANSIENT). |
| `cancelled` | Terminated by the user or a `CancelNode`. |

Sources: [packages/workflows/src/schemas/workflow-run.ts:20-27](), [packages/workflows/src/schemas/workflow-run.ts:107]()
# Page: Sandcastle Overview

# Sandcastle Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/standard-schema-dependency.md](.changeset/standard-schema-dependency.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/prompts.md](docs/guide/prompts.md)
- [docs/guide/sandbox-providers.md](docs/guide/sandbox-providers.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)
- [tests/docs-guide.test.ts](tests/docs-guide.test.ts)
- [tests/publicTypeDependencies.test.ts](tests/publicTypeDependencies.test.ts)

</details>



Sandcastle is a TypeScript library and CLI tool designed to orchestrate AI coding agents within isolated sandbox environments [README.md:9-17](). It manages the complexities of git lifecycle management—specifically creating worktrees, handling branch transitions, and syncing or merging results—allowing developers to run autonomous agents against repositories with a simple programmatic API call [README.md:46]().

By using a provider-agnostic architecture, Sandcastle supports OS-native process sandboxes (`bwrap`, `seatbelt`), local container runtimes (`docker`, `podman`), and cloud-based isolated environments (`vercel`, `e2b`, `modal`, `sprites`, `daytona`) [README.md:17](), [docs/guide/getting-started.md:11](). It handles the mapping between the host filesystem and the agent's environment, ensuring code changes made by agents are correctly persisted or merged back [README.md:14-15]().

Sources: [README.md:9-17](), [docs/guide/getting-started.md:11]()

---

## Core Architecture and Major Subsystems

Sandcastle is built on a layered architecture separating orchestration (the AI iteration loop), sandbox infrastructure (containers, VMs, or OS process sandboxes), and workspace management (Git worktrees).

### System Component Mapping

```mermaid
graph TD
  subgraph "HostProcess"
    A["run() (src/index.ts)"] --> B["orchestrate() (src/Orchestrator.ts)"]
    B --> C["withSandboxLifecycle() (src/SandboxLifecycle.ts)"]
    C --> D["WorktreeManager (src/WorktreeManager.ts)"]
    
    subgraph "Filesystem"
      E["worktrees/ (src/WorktreeManager.ts)"] 
      F["logs/ (src/run.ts)"]
    end
  end

  subgraph "SandboxContainerOrProcess"
    G["SandboxProvider (src/SandboxProvider.ts)"]
    H["AgentProvider (src/AgentProvider.ts)"]
    I["SANDBOX_WORKSPACE_DIR (src/SandboxLifecycle.ts)"]
  end

  D -- "git worktree add" --> E
  E -- "bind-mount or sync" --> I
  B -- "exec / interactiveExec" --> G
  G -- "spawns agent process" --> H
  H -- "modifies files in" --> I
```
Sources: [src/index.ts:1-34](), [src/SandboxProvider.ts:84-105](), [README.md:9-17]()

---

## Primary APIs

Sandcastle exposes its core programmatic capabilities via top-level functions exported from `src/index.ts`:

1. **`run()`**: One-shot execution of an agent with automated branch creation, prompt injection, and result merging [README.md:13-15]().
2. **`createSandbox()`**: Long-lived session management providing reusable sandbox handles for sequential commands or interactive sessions [CHANGELOG.md:8-9]().
3. **`createWorktree()`**: Host-side git worktree administration independent of sandbox lifecycles [CHANGELOG.md:73-77]().
4. **`interactive()`**: Launches a TTY-enabled agent session with optional argument collection via `@clack/prompts` [src/index.ts:11-12](), [package.json:128]().

Sources: [src/index.ts:1-34](), [README.md:13-15](), [package.json:128]()

---

## Workflow Overview

The execution lifecycle of a Sandcastle run typically follows this sequence:

1. **Initialization**: The workspace manager creates a dedicated git worktree [docs/guide/getting-started.md:8]().
2. **Sandbox Setup**: A sandbox provider initializes the environment. Bind-mount providers mount the worktree directly, while isolated providers sync files in [docs/guide/sandbox-providers.md:5-16]().
3. **Prompt Resolution**: Host-side argument substitution and sandbox-side shell expressions are evaluated [docs/guide/prompts.md:38-46]().
4. **Iteration Loop**: The agent executes within the sandbox while the orchestrator parses the output stream and tracks token usage [src/AgentProvider.ts:36-53]().
5. **Sync and Cleanup**: Changes are reconciled, branches are merged back according to the branch strategy, and the sandbox closes [README.md:13-16]().

### Agent Iteration Loop Flow

```mermaid
flowchart TD
    Start["run() (src/index.ts)"] --> Init["withSandboxLifecycle() (src/SandboxLifecycle.ts)"]
    Init --> Expand["substitutePromptArgs() (src/PromptArgumentSubstitution.ts)"]
    Expand --> Invoke["orchestrate() (src/Orchestrator.ts)"]
    Invoke --> Stream["parseStreamLine() (src/AgentProvider.ts)"]
    Stream --> Detect{"Completion Signal?"}
    Detect -- "No" --> Invoke
    Detect -- "Yes" --> Sync["Sync and Merge (src/SandboxLifecycle.ts)"]
    Sync --> End["RunResult (src/run.ts)"]
```
Sources: [src/index.ts:1-10](), [src/AgentProvider.ts:36-53](), [README.md:13-16]()

---

## Subsystems and Child Pages

To explore specific subsystems in depth, refer to the following child pages:

- [Getting Started](#1.1) — Step-by-step installation instructions, `sandcastle init` scaffolding, configuration of `.sandcastle/`, and prerequisites [README.md:28-33]().
- [Key Concepts and Ubiquitous Language](#1.2) — Domain vocabulary definitions including Sandbox, Worktree, Agent, Iteration, Completion Signal, Branch Strategy, and Session Management [README.md:24-33]().

Sources: [README.md:24-33]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sandcastle/.env.example](.sandcastle/.env.example)
- [.sandcastle/.gitignore](.sandcastle/.gitignore)
- [.sandcastle/Dockerfile](.sandcastle/Dockerfile)
- [CLAUDE.md](CLAUDE.md)
- [docs/adr/0014-docker-uid-alignment-via-build-arg.md](docs/adr/0014-docker-uid-alignment-via-build-arg.md)
- [docs/guide/agent-sessions.md](docs/guide/agent-sessions.md)
- [docs/guide/core-concepts.md](docs/guide/core-concepts.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/hooks.md](docs/guide/hooks.md)
- [docs/guide/init.md](docs/guide/init.md)
- [docs/guide/iterations.md](docs/guide/iterations.md)
- [docs/guide/prompts.md](docs/guide/prompts.md)
- [docs/guide/run-logs.md](docs/guide/run-logs.md)
- [docs/guide/run.md](docs/guide/run.md)
- [docs/guide/sandbox-providers.md](docs/guide/sandbox-providers.md)
- [tests/docs-guide.test.ts](tests/docs-guide.test.ts)

</details>



## Purpose and Scope

This page provides a technical guide for setting up and running Sandcastle. It covers host prerequisites, package installation, repository initialization via `sandcastle init`, building container images with UID/GID alignment (`AGENT_UID` and `AGENT_GID`), environment variable resolution, and executing the first workflow run using both the CLI and programmatic APIs `[src/cli.ts:1-50]()`, `[src/InitService.ts:1-50]().`

Sources: `[src/cli.ts:1-50]()`, `[src/InitService.ts:1-50]()`

## Prerequisites

Before installing Sandcastle, verify that the host environment satisfies the required dependencies:

*   **Node.js**: Version 22 or higher to support the runtime environment `[src/InitService.ts:207]()`.
*   **Docker or Podman**: Required for isolated container execution `[src/cli.ts:10-14]()`.
*   **Git**: Required for worktree management, branch discovery, and commit tracking `[src/InitService.ts:211]()`.
*   **API Keys**: Required agent credentials (e.g., `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY`) `[src/InitService.ts:197]()`, `[src/InitService.test.ts:68-78]()`.
*   **GH_TOKEN**: Required when using the `github-issues` tracker for issue and pull request interactions `[src/InitService.ts:254-257]`, `[src/InitService.test.ts:123-139]()`.

Sources: `[src/cli.ts:10-14]()`, `[src/InitService.ts:197-257]()`, `[src/InitService.test.ts:68-139]()`

## Installation

Install Sandcastle as a local development dependency within the project repository `[README.md:30-34]()`:

```bash
npm install --save-dev @ai-hero/sandcastle
```

Sources: `[README.md:30-34]()`

## Initialization (`sandcastle init`)

The `init` command bootstraps the repository by creating the `.sandcastle/` configuration directory and generating scaffolding files `[src/cli.ts:65-82]()`.

```bash
npx @ai-hero/sandcastle init
```

During interactive initialization, choices are gathered for:
1.  **Agent Provider**: Built-in agents (`claude-code`, `pi`, `codex`, `opencode`, `cursor`, `copilot`) `[src/cli.ts:161]()`, `[src/InitService.ts:190-205]()`.
2.  **Sandbox Provider**: Container or isolated backends (`docker`, `podman`, `vercel`, `daytona`) `[src/cli.ts:163]()`, `[src/InitService.ts:316-335]()`.
3.  **Issue Tracker**: Task discovery mechanism (`github-issues`, `beads`, `custom`) `[src/cli.ts:164]`, `[src/InitService.ts:232-258]()`.
4.  **Template**: Workflow pattern (`blank`, `simple-loop`, `sequential-reviewer`, `parallel-planner`, `parallel-planner-with-review`) `[src/cli.ts:160]()`, `[src/InitService.ts:32-58]()`.

The `scaffold` function implemented in `[src/InitService.ts:32-350]()` manages directory creation and throws an error if `.sandcastle/` already exists `[src/InitService.test.ts:164-172]()`.

Sources: `[src/cli.ts:65-164]()`, `[src/InitService.ts:32-258]`, `[src/InitService.test.ts:164-172]()`

## The `.sandcastle/` Directory Layout

Scaffolding produces the following file structure inside `.sandcastle/`:

| File / Directory | Purpose |
| :--- | :--- |
| `Dockerfile` / `Containerfile` | Defines the containerized agent environment (Node, Git, Agent CLI) `[src/InitService.ts:207-230]()`. |
| `prompt.md` | Base instruction template passed to the agent `[src/InitService.ts:340]()`. |
| `.env.example` | Template for required API keys and tokens `[src/InitService.ts:341]()`. |
| `.gitignore` | Excludes local build logs, temporary worktrees, and environment secrets `[src/InitService.ts:7-10]()`. |
| `main.mts` (or `main.ts`) | Programmatic entry point for executing Sandcastle `[src/InitService.ts:342]()`. |
| `config.json` | Template-specific orchestration configuration `[src/InitService.ts:343]()`. |
| `logs/` | Generated storage for execution and iteration logs `[src/InitService.ts:8]()`. |
| `worktrees/` | Generated storage for isolated git worktrees `[src/InitService.ts:9]()`. |

Sources: `[src/InitService.ts:7-10]()`, `[src/InitService.ts:337-350]`, `[src/InitService.test.ts:174-186]()`

## Building the Sandbox Image

Before executing containerized agents, build the container image. Sandcastle injects host user identifiers at build time via `AGENT_UID` and `AGENT_GID` build arguments to prevent bind-mount permission errors (`EACCES`) `[docs/adr/0014-docker-uid-alignment-via-build-arg.md:1-35]()`.

```bash
# For Docker
npx sandcastle docker build-image

# For Podman
npx sandcastle podman build-image
```
`[src/cli.ts:41-44]()`, `[src/cli.ts:150]()`

### Image Building Data Flow

Title: Sandcastle Image Construction
```mermaid
graph TD
    HostEnv["Host_Environment"]
    CliLayer["CLI_Layer"]
    LifecycleLogic["Lifecycle_Logic"]
    ContainerRuntime["Container_Runtime"]

    DockerfileFile[".sandcastle/Dockerfile"]
    GetUid("process.getuid/getgid")
    InitCliCmd("sandcastle_docker_build-image")
    PodmanCliCmd("sandcastle_podman_build-image")
    Uga["defaultUidBuildArgs"]
    DockerLifeFn["DockerLifecycle.buildImage"]
    PodmanLifeFn["PodmanLifecycle.buildImage"]
    DockerEng["Docker_Engine"]
    PodmanEng["Podman_Engine"]

    GetUid --> Uga
    Uga --> InitCliCmd
    Uga --> PodmanCliCmd
    InitCliCmd --> DockerLifeFn
    PodmanCliCmd --> PodmanLifeFn
    DockerfileFile --> DockerLifeFn
    DockerfileFile --> PodmanLifeFn
    DockerLifeFn -->|"AGENT_UID/GID"| DockerEng
    PodmanLifeFn -->|"AGENT_UID/GID"| PodmanEng
```

Sources: `[src/cli.ts:10-61]()`, `[src/InitService.test.ts:199-221]()`, `[docs/adr/0014-docker-uid-alignment-via-build-arg.md:9-31]()`

## Executing the First Run

1. Copy the example environment file and populate necessary credentials `[README.md:42-45]()`:
   ```bash
   cp .sandcastle/.env.example .sandcastle/.env
   ```
   The `resolveEnv` utility parses `.sandcastle/.env` and falls back to `process.env` for declared keys while ignoring repository-root `.env` files `[src/EnvResolver.ts:50-73]()`.

2. Execute the workflow via `npx tsx` pointing to the scaffolded entry point `[README.md:46]()`:
   ```bash
   npx tsx .sandcastle/main.mts
   ```

### Getting Started Lifecycle

Title: Getting Started Lifecycle
```mermaid
sequenceDiagram
    actor User
    participant CLI as "src/cli.ts"
    participant InitSvc as "src/InitService.ts"
    participant DockerLife as "src/DockerLifecycle.ts"
    participant RunApi as "src/index.ts"

    User->>CLI: "sandcastle init"
    CLI->>InitSvc: "scaffold(cwd, options)"
    InitSvc-->>User: "Creates .sandcastle/ config"
    User->>CLI: "sandcastle docker build-image"
    CLI->>DockerLife: "buildImage(imageName, buildArgs)"
    DockerLife-->>User: "Image built with UID/GID alignment"
    User->>RunApi: "npx tsx .sandcastle/main.mts"
    RunApi->>RunApi: "orchestrate() iteration loop"
```

Sources: `[README.md:42-46]()`, `[src/cli.ts:156-241]()`, `[src/InitService.ts:302-350]()`, `[src/EnvResolver.ts:50-73]()`

---

# Page: Key Concepts and Ubiquitous Language

# Key Concepts and Ubiquitous Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GLOSSARY.md](GLOSSARY.md)
- [docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md](docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md)
- [docs/agents/domain.md](docs/agents/domain.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/guide/agent-sessions.md](docs/guide/agent-sessions.md)
- [docs/guide/branch-strategies.md](docs/guide/branch-strategies.md)
- [docs/guide/core-concepts.md](docs/guide/core-concepts.md)
- [docs/guide/hooks.md](docs/guide/hooks.md)
- [docs/guide/init.md](docs/guide/init.md)
- [docs/guide/iterations.md](docs/guide/iterations.md)
- [docs/guide/run-logs.md](docs/guide/run-logs.md)
- [docs/guide/run.md](docs/guide/run.md)
- [src/protectGitMounts.ts](src/protectGitMounts.ts)
- [tests/hostGitGuard.mounts.test.ts](tests/hostGitGuard.mounts.test.ts)

</details>



This page defines the domain vocabulary, architectural terminology, and technical concepts used throughout the Sandcastle codebase. It serves as a comprehensive reference for onboarding engineers to ensure consistent terminology across the CLI, programmatic API, and internal orchestration engine [`GLOSSARY.md:1-5]`.

## Purpose and Scope

Sandcastle is a TypeScript library and CLI toolkit designed to orchestrate AI coding agents within isolated sandbox environments [`GLOSSARY.md:1-3`](). Understanding the ubiquitous language defined here is essential for navigating the codebase, implementing custom providers, and extending orchestration workflows [`GLOSSARY.md:5-8`]().

Sources: [`GLOSSARY.md:1-8`]()

## Core Domain Entities

The architecture models several core actors, boundaries, and execution units.

| Term | Definition | Code Entity / Reference |
| :--- | :--- | :--- |
| **Sandcastle** | The TypeScript CLI tool and orchestration engine managing agents inside sandboxes. | `src/index.ts` [`GLOSSARY.md:9-12`](). |
| **Host** | The developer's local machine where Sandcastle runs and the real git repository resides. | `process.cwd()` [`GLOSSARY.md:17-20`](). |
| **Sandbox** | The isolation boundary (container, microVM, or host process) constraining agent access. | `SandboxProvider` [`GLOSSARY.md:13-16`](). |
| **Agent** | The AI coding tool invoked inside the sandbox (e.g., Claude Code, Codex, Pi). | `AgentProvider` [`GLOSSARY.md:21-24`](). |
| **Worktree** | A git worktree created in `.sandcastle/worktrees/` used as the source/destination for agent changes. | `Worktree` [`GLOSSARY.md:65-68`](). |
| **Iteration** | A single invocation of the agent inside the sandbox producing at most one commit against a task. | `Iteration` [`GLOSSARY.md:89-92`](). |
| **Task** | A work item from an issue tracker selected by the agent during an iteration. | `Task` [`GLOSSARY.md:93-96`](). |

Sources: [`GLOSSARY.md:9-96`]()

## Execution and Orchestration Concepts

Sandcastle drives agents through iterative execution loops, handling timeouts, completion signals, and structured output parsing.

*   **Completion Signal**: A marker (such as `<promise>COMPLETE</promise>`) emitted in the agent's output indicating all actionable tasks are finished [`GLOSSARY.md:97-100`]().
*   **Hanging Process**: An agent invocation that has emitted its completion signal but whose underlying process fails to exit due to inherited stdout pipes (e.g., long-lived MCP servers or subprocesses) [`GLOSSARY.md:101-104`]().
*   **Completion Timeout**: A silence-based grace window (`completionTimeoutSeconds`) taking over from the idle timeout once a completion signal is detected, allowing trailing data collection without failing the run [`GLOSSARY.md:105-108`](), [`docs/guide/iterations.md:43-48`]().
*   **Structured Output**: A schema-validated JSON payload emitted by the agent inside caller-specified XML tags and parsed via Standard Schema validators (e.g., Zod) [`GLOSSARY.md:109-116`]().

Sources: [`GLOSSARY.md:97-116`](), [`docs/guide/iterations.md:43-48`]()

## Prompt Processing Pipeline

Prompts undergo a multi-stage transformation pipeline before reaching the agent provider.

1.  **Prompt Argument Substitution**: Replaces `{{KEY}}` placeholders in prompt templates with values derived from `PromptArguments`.
2.  **Prompt Expansion (Shell Expressions)**: Evaluates `` !`command` `` markers inside the sandbox environment and replaces them with command `stdout`.
3.  **Inline Prompt**: A raw string passed directly via the `prompt` option, bypassing substitution and expansion [`GLOSSARY.md:117-119`]().

### Natural Language to Code Entity Mapping: Prompt Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Prompt["PromptArgumentSubstitution"]
        NL_Expr["ShellExpressionExpansion"]
        NL_Inline["InlinePromptPassthrough"]
    end

    subgraph "CodeEntitySpace"
        CE_Sub["substitutePromptArgs"]
        CE_Pre["preprocessPrompt"]
        CE_Run["run"]
    end

    NL_Prompt --> CE_Sub
    NL_Expr --> CE_Pre
    NL_Inline --> CE_Run

    style NL_Prompt fill:none
    style NL_Expr fill:none
    style NL_Inline fill:none
    style CE_Sub fill:none
    style CE_Pre fill:none
    style CE_Run fill:none
```
Sources: [`GLOSSARY.md:117-119`](), [`src/protectGitMounts.ts:1-24`]()

## Sandbox Providers and Branch Strategies

Infrastructure behavior is governed by the chosen sandbox provider implementation and branch strategy.

*   **Bind-Mount Sandbox Provider**: Shares the host filesystem directly via volume mounts (e.g., Docker, Podman), ensuring direct filesystem edits [`GLOSSARY.md:31-34`]().
*   **Isolated Sandbox Provider**: Uses an isolated filesystem requiring explicit sync mechanisms (`syncIn`/`syncOut`) to transfer files and git bundles (e.g., Vercel microVMs, remote providers) [`GLOSSARY.md:39-42`]().
*   **Native / No-Sandbox Provider**: Runs agents directly on the host using process sandboxing (Bubblewrap, Seatbelt) or without containerization [`GLOSSARY.md:35-46`]().
*   **Branch Strategy**: Configuration controlling how agent commits relate to branches (`head`, `merge-to-head`, `branch`). Under `head`, the agent writes directly to the host working directory without a worktree [`docs/guide/branch-strategies.md:21-25`]().
*   **Git Mount Protection**: For bind-mount providers, control files like `.git/config`, hooks, and worktree commondir pointers are mounted read-only to prevent sandbox-side escapes or configuration corruption [`src/protectGitMounts.ts:199-203`](), [`tests/hostGitGuard.mounts.test.ts:77-87`]().

Sources: [`GLOSSARY.md:25-72`](), [`docs/guide/branch-strategies.md:19-34`](), [`src/protectGitMounts.ts:199-203`](), [`tests/hostGitGuard.mounts.test.ts:77-87`]()

## Session Capture, Resume, and Fork

Sandcastle supports preserving and branching agent session histories across iterations.

*   **Session Capture**: Recording agent session logs per iteration when `captureSessions` is enabled on the agent provider, mapping files to host-side storage directories [`docs/guide/agent-sessions.md:22-26`]().
*   **Resume**: Continuing an existing agent session via session ID and state transfer into a newly initialized sandbox environment [`docs/guide/agent-sessions.md:30-39`]().
*   **Fork**: Creating a new independent agent session from a parent session using native CLI flags (e.g., `claude --resume <id> --fork-session`) while leaving the parent session JSONL record unmodified [`docs/guide/agent-sessions.md:76-79`]().
*   **Sync-In / Sync-Out**: Two-phase synchronization mechanisms used by isolated providers to push git bundles into the sandbox and extract modified work trees using sync-base references.

### Natural Language to Code Entity Mapping: Session Operations

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Capture["SessionCapture"]
        NL_Resume["SessionResume"]
        NL_Fork["SessionFork"]
    end

    subgraph "CodeEntitySpace"
        CE_Storage["AgentSessionStorage"]
        CE_RunFn["run"]
        CE_ForkFn["RunResult.fork"]
    end

    NL_Capture --> CE_Storage
    NL_Resume --> CE_RunFn
    NL_Fork --> CE_ForkFn

    style NL_Capture fill:none
    style NL_Resume fill:none
    style NL_Fork fill:none
    style CE_Storage fill:none
    style CE_RunFn fill:none
    style CE_ForkFn fill:none
```
Sources: [`docs/guide/agent-sessions.md:22-39`](), [`docs/guide/agent-sessions.md:76-95`]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/build-image-missing-dockerfile.md](.changeset/build-image-missing-dockerfile.md)
- [src/InitService.test.ts](src/InitService.test.ts)
- [src/InitService.ts](src/InitService.ts)
- [src/cli.ts](src/cli.ts)
- [tests/cli.test.ts](tests/cli.test.ts)

</details>



The `sandcastle` command-line tool provides a suite of commands for scaffolding projects, managing containerized environments (`docker` and `podman`), and executing sandbox or local sessions. It is built using the `@effect/cli` library [src/cli.ts:1-217]() and leverages the `Display` Effect service [src/Display.ts:1-50]() for an interactive, spinner-driven terminal experience.

The CLI serves as the primary entry point for users to initialize the `.sandcastle/` configuration directory, build container images, and execute diagnostic or interactive tasks.

### Command Composition and Execution

The CLI entry point is wired in `src/main.ts`, combining the `NodeContext`, `ClackDisplay` layer, and error-handling middleware via `withFriendlyErrors`. A terminal cleanup hook ensures state restoration on exit.

Diagram: CLI Command Composition Architecture
```mermaid
---
title: "CLI Command Composition Architecture"
---
graph TD
    subgraph "Natural Language Space"
        CmdInit["sandcastle init"]
        CmdDocker["sandcastle docker build-image"]
        CmdPodman["sandcastle podman build-image"]
    end

    subgraph "Code Entity Space"
        CLI["cli [src/cli.ts:1-217]"]
        InitCmd["scaffold [src/InitService.ts:1-60]"]
        DockerBuild["buildImage [src/DockerLifecycle.ts:1-100]"]
        PodmanBuild["buildImage [src/PodmanLifecycle.ts:1-100]"]
    end

    CmdInit --> CLI
    CmdDocker --> CLI
    CmdPodman --> CLI
    CLI --> InitCmd
    CLI --> DockerBuild
    CLI --> PodmanBuild
```
Sources: [src/cli.ts:1-217](), [src/InitService.ts:1-60](), [src/DockerLifecycle.ts:1-100](), [src/PodmanLifecycle.ts:1-68]()

---

### Core Subcommands

The CLI is organized into functional groups that manage the lifecycle of the Sandcastle environment.

#### Project Initialization and Container Management (`init`, `docker`, `podman`)
The `init` command scaffolds the `.sandcastle/` directory interactively or via non-interactive flags [src/cli.ts:120-168](). The `docker` and `podman` namespaces provide commands to build and remove local container images [src/cli.ts:165-217](), including UID/GID host alignment build-args [src/cli.ts:62-73]().

For details, options, flags, and scaffolding internals, see [CLI Commands: init, docker, podman](#2.1).
Sources: [src/cli.ts:62-73](), [src/cli.ts:120-217](), [src/InitService.ts:1-60]()

#### Debugging and Exploration (`interactive`)
The `interactive` command drops developers into a live sandbox or host session (`--no-sandbox`) with a TTY-enabled agent process, handling prompt argument collection via `@clack/prompts` [src/cli.ts:4-4]() and syncing back changes.

For details, see [CLI Command: interactive](#2.2).
Sources: [src/cli.ts:4-4]()

---

### Error Handling and Terminal Stability

Sandcastle uses a specialized error handling pipeline to ensure that internal typed errors are presented with actionable hints [src/cli.ts:43-44]().

Diagram: Error Flow and Friendly Message Mapping
```mermaid
---
title: "Error Flow and Friendly Message Mapping"
---
graph LR
    subgraph "Code Entity Space"
        CDE["ConfigDirError [src/errors.ts:1-50]"]
        InitErr["InitError [src/errors.ts:1-50]"]
        WFE["withFriendlyErrors [src/ErrorHandler.ts:1-100]"]
        CD["ClackDisplay [src/Display.ts:1-50]"]
    end

    subgraph "Natural Language Space"
        Reason["'No .sandcastle/ found'"]
        Hint["'Run sandcastle init first'"]
    end

    CDE -- "contains" --> Reason
    WFE -- "catches" --> CDE
    WFE -- "returns string" --> CD
    CD -- "renders" --> Terminal["Red Error Status Line"]
```
Sources: [src/cli.ts:43-44](), [src/errors.ts:1-50](), [src/ErrorHandler.ts:1-100](), [src/Display.ts:1-50]()

#### Terminal Cleanup
Because the CLI uses raw mode for interactive prompts, abrupt exits trigger cleanup handlers to restore normal terminal mode and show the cursor.

For details on error taxonomies and terminal recovery, see [Error Handling and Terminal Cleanup](#2.3).
Sources: [src/cli.ts:43-44](), [src/errors.ts:1-50]()

---

# Page: CLI Commands: init, docker, podman

# CLI Commands: init, docker, podman

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/modern-pi-package.md](.changeset/modern-pi-package.md)
- [src/InitService.sandboxProviders.test.ts](src/InitService.sandboxProviders.test.ts)
- [src/InitService.test.ts](src/InitService.test.ts)
- [src/InitService.ts](src/InitService.ts)
- [src/cli.ts](src/cli.ts)
- [tests/helpers/runCli.ts](tests/helpers/runCli.ts)
- [tests/init.test.ts](tests/init.test.ts)
- [tests/initAgents.test.ts](tests/initAgents.test.ts)

</details>



This page provides a detailed technical reference for the Sandcastle CLI commands responsible for project initialization and container image lifecycle management. These commands establish the `.sandcastle/` configuration directory and ensure the underlying environment is prepared for the orchestration engine using either Docker or Podman [src/cli.ts:77-93](), [src/cli.ts:156-179]().

## sandcastle init

The `init` command scaffolds the necessary configuration files and directory structure into the current working directory. It supports both interactive configuration via `@clack/prompts` and a fully non-interactive mode via CLI flags for use in CI/CD pipelines [src/cli.ts:153-168](), [tests/helpers/runCli.ts:48-52]().

### Options and Flags

The `init` command accepts the following options:
*   `--image-name <name>`: Custom Docker/Podman image name [src/cli.ts:49-52]().
*   `--template <name>`: Template to scaffold (e.g., `blank`, `simple-loop`, `parallel-planner`) [src/cli.ts:172-177]().
*   `--agent <name>`: Agent to use (e.g., `claude-code`, `pi`, `codex`) [src/cli.ts:179-182]().
*   `--model <model>`: Model to use for the agent. Defaults to the agent's default model [src/cli.ts:184-189]().
*   `--sandbox <provider>`: Sandbox provider to use (e.g., `bwrap`, `seatbelt`, `docker`, `podman`) [src/cli.ts:191-196]().
*   `--issue-tracker <tracker>`: Issue tracker to use (e.g., `github-issues`, `beads`, `custom`) [src/cli.ts:198-203]().
*   `--create-label <true|false>`: Whether to create the "Sandcastle" GitHub label (meaningful with `github-issues`) [src/cli.ts:208-216]().

### Interactive Prompts vs. Non-Interactive Mode

When flags are omitted, Sandcastle uses tri-state parsing and `selectName` to determine whether to launch interactive prompts using `@clack/prompts` [src/cli.ts:148-168](). If flags are fully specified or stdin is not a TTY, interactive prompts are bypassed, failing fast if mandatory flags are missing [src/cli.ts:119-121](), [tests/helpers/runCli.ts:48-52]().

### Internal Logic and Flow

1.  **Early Validation**: CLI arguments for template, sandbox provider, and issue tracker are validated against registry lookup functions (`listTemplates`, `getSandboxProvider`, `getIssueTracker`) [src/cli.ts:134-140]().
2.  **Agent Selection**: Resolves the `AgentEntry` metadata from the agent registry, which provides `defaultModel` and `dockerfileTemplate` [src/InitService.test.ts:30-41]().
3.  **Scaffolding (`InitService`)**: The `scaffold` function executes the file generation [src/InitService.test.ts:48-56]():
    *   Creates `.sandcastle/` and subdirectories [src/InitService.test.ts:194-202]().
    *   Writes `Dockerfile` or `Containerfile` using the agent's template and injecting issue tracker tools via `{{ISSUE_TRACKER_TOOLS}}` [src/InitService.test.ts:63-75]().
    *   Generates `.env.example` containing agent-specific keys (e.g., `CLAUDE_CODE_OAUTH_TOKEN`, `CODEX_API_KEY`) and issue tracker requirements [src/InitService.test.ts:79-142]().
    *   Writes `.gitignore` excluding `logs/`, `.env`, and `worktrees/` [src/InitService.test.ts:204]().
    *   Copies template files (`main.mts`, `prompt.md`) [src/InitService.test.ts:63-75]().
4.  **Dependency Installation**: Detects host package manager (`npm`, `pnpm`, `yarn`, `bun`) using `detectPackageManager` and manages optional package dependencies [src/InitService.ts:128-155]().

### Scaffolding Data Flow

Title: "Init Command Code Entity Data Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["initCommand (src/cli.ts)"]
        B["listAgents (src/InitService.ts)"]
        C["scaffold (src/InitService.ts)"]
        D["AgentEntry (src/InitService.ts)"]
        E["TemplateMetadata (src/InitService.ts)"]
        REG["AGENT_REGISTRY (src/InitService.ts)"]
    end

    subgraph "Filesystem (.sandcastle/)"
        F[".sandcastle/Dockerfile"]
        G[".sandcastle/.env.example"]
        H[".sandcastle/main.mts"]
        I[".sandcastle/prompt.md"]
        J[".sandcastle/.gitignore"]
    end

    A -- "1. Fetches" --> B
    B -- "Reads" --> REG
    REG -- "Returns" --> D
    A -- "2. Validates" --> E
    A -- "3. Calls" --> C
    D -- "dockerfileTemplate" --> C
    E -- "Template Files" --> C
    
    C -- "Writes" --> F
    C -- "Writes" --> G
    C -- "Copies" --> H
    C -- "Copies" --> I
    C -- "Writes" --> J
```
Sources: [src/cli.ts:153-216](), [src/InitService.ts:35-73](), [src/InitService.test.ts:43-75]()

---

## sandcastle docker build-image / remove-image

The `docker` namespace manages Docker container images.

### Options and Flags
*   `build-image`: Accepts optional `--dockerfile <path>` and `--image-name <name>` flags [src/cli.ts:49-52](), [src/DockerLifecycle.ts:48-57]().
*   `remove-image`: Accepts `--image-name <name>` [src/cli.ts:49-52](), [src/DockerLifecycle.ts:189-194]().

### Implementation Details
*   **build-image**: Executes `docker build`. If `--dockerfile` is provided, it uses `-f <file>` with the current working directory as context [src/DockerLifecycle.ts:48-57](). Otherwise, it builds from the `.sandcastle/` directory [src/DockerLifecycle.ts:59-65]().
*   **UID/GID Alignment**: Automatically computes host user UID and GID via `defaultUidBuildArgs()` using `process.getuid()` and `process.getgid()` [src/cli.ts:62-73](). These are passed as build arguments (`AGENT_UID`, `AGENT_GID`) to align container user identity with the host [src/cli.ts:62-73]().
*   **remove-image**: Executes `docker rmi <imageName>` [src/DockerLifecycle.ts:189-194]().

### Error Handling
Commands verify that the `.sandcastle/` directory exists via `requireConfigDir` before executing [src/cli.ts:79-93](). Docker daemon errors are intercepted and wrapped in `DockerError` [src/cli.ts:43-44]().

Sources: [src/cli.ts:49-93](), [src/DockerLifecycle.ts:48-65]()

---

## sandcastle podman build-image / remove-image

The `podman` namespace provides equivalent lifecycle controls for Podman environments [src/cli.ts:10-14]().

### Options and Flags
*   `build-image`: Accepts `--containerfile <path>` and `--image-name <name>` [src/cli.ts:49-52](), [src/InitService.sandboxProviders.test.ts:18-23]().
*   `remove-image`: Accepts `--image-name <name>` [src/cli.ts:49-52]().

### Implementation Details
*   **build-image**: Executes `podman build` referencing the appropriate `Containerfile` [src/InitService.sandboxProviders.test.ts:18-23](). Paths are resolved via absolute path resolution [src/cli.ts:6]().
*   **User Namespaces**: Designed to operate with Podman's `--userns=keep-id` mapping to avoid recursive host-side `chown` calls at container startup.
*   **remove-image**: Executes `podman rmi <imageName>`.

### Container Lifecycle Mapping

Title: "Container Lifecycle Code Entity Mapping"
```mermaid
graph LR
    subgraph "CLI Command Namespaces"
        DOCKER["sandcastle docker"]
        PODMAN["sandcastle podman"]
    end

    subgraph "Lifecycle Logic"
        DL["src/DockerLifecycle.ts"]
        PL["src/PodmanLifecycle.ts"]
    end

    subgraph "System Binaries"
        DBIN["docker"]
        PBIN["podman"]
    end

    subgraph "Functions"
        DBUILD["buildImage (src/DockerLifecycle.ts)"]
        DRMI["removeImage (src/DockerLifecycle.ts)"]
        PBUILD["buildImage (src/PodmanLifecycle.ts)"]
        PRMI["removeImage (src/PodmanLifecycle.ts)"]
    end

    DOCKER -- "calls" --> DBUILD
    DOCKER -- "calls" --> DRMI
    PODMAN -- "calls" --> PBUILD
    PODMAN -- "calls" --> PRMI
    
    DL -- "contains" --> DBUILD
    DL -- "contains" --> DRMI
    PL -- "contains" --> PBUILD
    PL -- "contains" --> PRMI
    
    DL -- "execFile" --> DBIN
    PL -- "execFile" --> PBIN
```
Sources: [src/cli.ts:10-14](), [src/InitService.sandboxProviders.test.ts:18-23]()

---

## Error Handling and Validation

The CLI leverages Effect error management to catch and report misconfigurations cleanly:
*   `requireConfigDir`: Fails with `ConfigDirError` if `.sandcastle/` is absent when running container lifecycle commands [src/cli.ts:79-93]().
*   `InitError`: Raised on invalid template/agent/sandbox inputs or interactive prompt cancellations [src/cli.ts:124-140]().

| Command | Primary Function | Key Dependencies | Error Types |
| :--- | :--- | :--- | :--- |
| `init` | Scaffolds `.sandcastle/` config | `InitService`, `@clack/prompts` | `InitError` |
| `docker build-image` | Compiles Docker image | `DockerLifecycle`, `docker` CLI | `ConfigDirError` |
| `podman build-image` | Compiles Podman image | `PodmanLifecycle`, `podman` CLI | `ConfigDirError` |

Sources: [src/cli.ts:43-44](), [src/cli.ts:79-140]()

---

# Page: CLI Command: interactive

# CLI Command: interactive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sandcastle/test-interactive.ts](.sandcastle/test-interactive.ts)
- [src/createSandbox.test.ts](src/createSandbox.test.ts)
- [src/createSandbox.ts](src/createSandbox.ts)
- [src/createWorktree.test.ts](src/createWorktree.test.ts)
- [src/createWorktree.ts](src/createWorktree.ts)
- [src/interactive.test.ts](src/interactive.test.ts)
- [src/interactive.ts](src/interactive.ts)
- [src/interactiveArgCollection.test.ts](src/interactiveArgCollection.test.ts)

</details>



## Purpose and Scope

This page documents the `sandcastle interactive` command-line surface and the underlying programmatic `interactive()` API (`[src/interactive.ts:114-116]()`). Unlike the automated iteration loop (`run()`), `interactive()` spawns a TTY-enabled session where a human operator interacts directly with an agent's TUI (Text User Interface) or an interactive shell inside a managed sandbox (`[src/interactive.ts:104-107]()`). 

Topics covered include sandbox or no-sandbox session setup, prompt argument collection via `@clack/prompts`, branch strategy selection, TTY process spawning via `interactiveExec`, change synchronization back to the host, and CLI options such as `--image-name` and `--model`.

Sources: `[src/interactive.ts:47-116]()`

---

## Implementation and Data Flow

The `interactive()` function orchestrates the lifecycle of an interactive session. It coordinates prompt preprocessing, argument gathering, sandbox provisioning, TTY execution, and change reconciliation.

### Execution Pipeline

```mermaid
sequenceDiagram
    participant User as "UserTerminal"
    participant API as "interactiveFn[src/interactive.ts]"
    participant PAS as "PromptArgumentSubstitution[src/PromptArgumentSubstitution.ts]"
    participant SP as "SandboxProvider[src/SandboxProvider.ts]"
    participant Agent as "AgentProvider[src/AgentProvider.ts]"

    User->>API: "sandcastle interactive --prompt Fix {{BUG}}"
    API->>PAS: "findMissingPromptArgKeys(rawPrompt)"
    PAS-->>API: "['BUG']"
    API->>User: "clack.text(Enter value for {{BUG}})"
    User-->>API: "Login Crash"
    API->>PAS: "substitutePromptArgs(...)"
    API->>Agent: "buildInteractiveArgs({ prompt: Fix Login Crash })"
    Agent-->>API: "['claude', 'Fix Login Crash', ...]"
    API->>SP: "interactiveExec(args, { stdin, stdout, stderr })"
    Note over User,SP: "TTY Session Active"
    SP-->>API: "{ exitCode }"
    API->>API: "syncOut() / merge changes"
    API-->>User: "InteractiveResult"
```

Sources: `[src/interactive.ts:114-266]()`, `[src/PromptArgumentSubstitution.ts:66-85]()`, `[src/AgentProvider.ts:1-20]()`

---

## Prompt Argument Collection via `@clack/prompts`

If a prompt template contains `{{KEY}}` placeholders that are not satisfied by the provided `promptArgs` map, `interactive()` automatically prompts the user interactively using `@clack/prompts` (`[src/interactive.ts:35-41]()`, `[src/interactive.ts:187-200]()`).

* **Placeholder Detection**: `findMissingPromptArgKeys` scans the prompt for placeholders matching `{{KEY}}` (`[src/PromptArgumentSubstitution.ts:66-85]()`).
* **Built-in Exclusions**: Built-in arguments like `SOURCE_BRANCH` and `TARGET_BRANCH` are excluded from interactive collection and validated via `validateNoBuiltInArgOverride` (`[src/PromptArgumentSubstitution.ts:47-60]()`).
* **Clack Prompt Integration**: For each missing key, `interactive()` invokes `clack.text()` to gather input before performing string substitution (`[src/interactive.ts:187-200]()`).

Sources: `[src/PromptArgumentSubstitution.ts:24-85]()`, `[src/interactive.ts:187-200]()`

---

## Sandbox Types, Branching, and Execution

The behavior of `interactive()` varies based on the chosen `SandboxProvider` and `BranchStrategy` (`[src/interactive.ts:58-60]()`, `[src/interactive.ts:124-129]()`).

| Provider Tag | Default Branch Strategy | Filesystem Behavior |
| :--- | :--- | :--- |
| `no-sandbox` | `head` | Runs directly on host via `noSandbox()` (`[src/sandboxes/no-sandbox.ts:8-11]()`) |
| `bind-mount` | `head` | Mounts host worktree into container (`[src/interactive.ts:128-129]()`) |
| `isolated` | `merge-to-head` | Uses snapshot extraction and `syncOut` (`[src/interactive.ts:126-128]()`) |

### Domain to Code Association

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        Prompt["PromptTemplate: Refactor {{COMPONENT}}"]
        Arg["UserInput: COMPONENT=LoginForm"]
    end

    subgraph CodeEntitySpace
        FnInteractive["interactive.ts: interactive()"]
        ModPAS["PromptArgumentSubstitution.ts: substitutePromptArgs()"]
        ModNoSandbox["no-sandbox.ts: noSandbox()"]
        ModAgent["AgentProvider.ts: buildInteractiveArgs()"]
    end

    subgraph ExecutionSpace
        Proc["SpawnedAgentProcessTTY"]
        Host["HostFilesystemOrGitWorktree"]
    end

    Prompt --> FnInteractive
    Arg --> FnInteractive
    FnInteractive --> ModPAS
    ModPAS -->|substitute| FnInteractive
    FnInteractive --> ModNoSandbox
    FnInteractive --> ModAgent
    ModAgent -->|args| Proc
    ModNoSandbox -->|interactiveExec| Proc
    Proc -->|modifies| Host
```

Sources: `[src/interactive.ts:114-240]()`, `[src/sandboxes/no-sandbox.ts:106-126]()`, `[src/PromptArgumentSubstitution.ts:87-147]()`

---

## CLI Options and Configuration

The `interactive()` options interface (`InteractiveOptions`) exposes several parameters for configuring the session (`[src/interactive.ts:47-90]()`):

* **`agent`**: Required `AgentProvider` instance (e.g. `claudeCode("claude-opus-4-8")`, `pi()`, `codex()`, `opencode()`) (`[src/interactive.ts:47-49]()`).
* **`sandbox`**: Optional `AnySandboxProvider`. Defaults to `noSandbox()` if omitted (`[src/interactive.ts:50-51]()`).
* **`prompt` / `promptFile`**: Mutually exclusive inline string or file path pointing to the prompt template (`[src/interactive.ts:52-55]()`).
* **`branchStrategy`**: Controls branch handling (`head`, `merge-to-head`, or `branch`) (`[src/interactive.ts:58-60]()`).
* **`copyToWorktree`**: Array of paths relative to the host repo root to copy into the worktree before starting. Incompatible with `head` strategy (`[src/interactive.ts:63-64]()`, `[src/interactive.ts:138-148]()`).
* **`signal`**: An `AbortSignal` that immediately terminates the agent subprocess and rejects the promise upon abortion (`[src/interactive.ts:77-87]()`).
* **`cwd`**: Optional host repository directory override (`[src/interactive.ts:76-76]()`).
* **`timeouts`**: Optional lifecycle step timeout overrides (`[src/interactive.ts:88-89]()`).

CLI flags map directly to these options, including `--image-name` (configuring docker/podman provider parameters) and `--model` (passed to the underlying `AgentProvider`).

Sources: `[src/interactive.ts:47-90]()`, `[src/cli.ts:40-103]()`

---

## Synchronization and Cleanup

Sandcastle preserves Git integrity around interactive sessions by wrapping execution in lifecycle utilities (`[src/interactive.ts:213-266]()`):

1. **Pre-Session Setup**: Records `baseHead` and ensures a clean working state via `withSandboxLifecycle` (`[src/interactive.ts:213-213]()`).
2. **Post-Session Collection**: Captures commits made during the interactive session into `InteractiveResult.commits` (`[src/interactive.ts:92-94]()`, `[src/interactive.ts:251-253]()`).
3. **Sync-Out**: For isolated environments, extracts changes via `syncOut()` and applies them back to the host (`[src/interactive.ts:257-259]()`).
4. **Handle Closure**: Closes the sandbox handle via `handle.close()` (`[src/interactive.ts:265-265]()`).

### Lifecycle and Cleanup Flow

```mermaid
graph TD
    subgraph LifecycleSpace
        Start["interactiveEntry"]
        Lifecycle["SandboxLifecycle.ts: withSandboxLifecycle"]
        Exec["interactiveExecSession"]
        Sync["syncOut.ts / CommitCollection"]
        Close["SandboxHandle.close()"]
    end

    Start --> Lifecycle
    Lifecycle -->|Provision| Exec
    Exec -->|ExitCode| Sync
    Sync -->|ReconcileChanges| Close
    Close --> Result["ReturnInteractiveResult"]
```

Sources: `[src/interactive.ts:213-266]()`, `[src/SandboxLifecycle.ts:1-50]()`, `[src/syncOut.ts:1-30]()`

---

# Page: Error Handling and Terminal Cleanup

# Error Handling and Terminal Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/README.md](.changeset/README.md)
- [.changeset/config.json](.changeset/config.json)
- [.gitignore](.gitignore)
- [.sandcastle/test-vercel.ts](.sandcastle/test-vercel.ts)
- [src/ErrorHandler.test.ts](src/ErrorHandler.test.ts)
- [src/ErrorHandler.ts](src/ErrorHandler.ts)
- [src/RecoveryMessage.test.ts](src/RecoveryMessage.test.ts)
- [src/RecoveryMessage.ts](src/RecoveryMessage.ts)
- [src/errors.ts](src/errors.ts)
- [src/main.ts](src/main.ts)
- [src/resumePrecheck.ts](src/resumePrecheck.ts)
- [src/terminalCleanup.ts](src/terminalCleanup.ts)

</details>



This page details Sandcastle's error handling architecture, user-friendly error formatting via `withFriendlyErrors` and `ErrorHandler`, terminal state restoration via `setupTerminalCleanup`, error taxonomies defined in `src/errors.ts`, and recovery message generation via `RecoveryMessage`.

## Error Handling Architecture

Sandcastle uses `Effect`'s `TaggedError` system to define a comprehensive hierarchy of typed errors. These errors are caught at the CLI boundary and transformed into user-friendly messages.

### SandboxError Types

All internal errors that can occur during a sandbox run are unified under the `SandboxError` union type [src/errors.ts:1-205](). Each error extends `Data.TaggedError`, allowing for precise pattern matching and discrimination within the error handler [src/ErrorHandler.ts:10-58]().

| Error Tag | Description | Key Metadata |
| :--- | :--- | :--- |
| `ExecError` | Command failed inside the sandbox. | `command`, `message`, `exitCode` [src/errors.ts:5-11]() |
| `ExecHostError` | Command failed on the host machine. | `command`, `message` [src/errors.ts:14-17]() |
| `CopyError` | File copy between host and sandbox failed. | `message` [src/errors.ts:20-22]() |
| `DockerError` | Docker infrastructure operation failed. | `message` [src/errors.ts:35-37]() |
| `PodmanError` | Podman infrastructure operation failed. | `message` [src/errors.ts:40-42]() |
| `SyncError` | Git sync-in or sync-out operation failed. | `message` [src/errors.ts:50-52]() |
| `WorktreeError` | Git worktree operation failed. | `message` [src/errors.ts:101-103]() |
| `PromptError` | Prompt resolution or preprocessing failed. | `message`, `exitCode` [src/errors.ts:106-112]() |
| `AgentError` | Agent invocation failed. | `message`, `preservedWorktreePath` [src/errors.ts:115-119]() |
| `ConfigDirError` | `.sandcastle/` config directory missing. | `message` [src/errors.ts:122-124]() |
| `InitError` | Initialization or setup operation failed. | `message` [src/errors.ts:127-129]() |
| `AgentIdleTimeoutError` | Run exceeded the configured agent idle timeout. | `message`, `timeoutMs` [src/errors.ts:132-139]() |
| `WorktreeTimeoutError` | Git worktree create or prune timed out. | `timeoutMs`, `operation` [src/errors.ts:142-149]() |
| `ContainerStartTimeoutError`| Sandbox container start timed out. | `timeoutMs` [src/errors.ts:152-157]() |
| `CopyToWorktreeTimeoutError` | Copying files to worktree timed out. | `timeoutMs`, `paths` [src/errors.ts:160-166]() |
| `CopyToWorktreeError` | Fallback file copy to host worktree failed. | `path`, `stderr`, `exitCode` [src/errors.ts:169-176]() |
| `SyncInTimeoutError` | Git sync-in for isolated providers timed out. | `timeoutMs` [src/errors.ts:179-182]() |
| `HookTimeoutError` | `onSandboxReady` hook command timed out. | `timeoutMs`, `command` [src/errors.ts:185-189]() |
| `GitSetupTimeoutError` | Git config setup command timed out. | `timeoutMs`, `command` [src/errors.ts:192-198]() |
| `PromptExpansionTimeoutError` | Shell expression expansion in prompts timed out. | `timeoutMs`, `expression` [src/errors.ts:201-205]() |

Sources: [src/errors.ts:1-205](), [src/ErrorHandler.test.ts:1-134]()

### Friendly Error Conversion

The CLI manages error presentation via two principal functions located in `src/ErrorHandler.ts`:

1.  **`formatErrorMessage`**: A pure function that maps a tagged `SandboxError` into a formatted string containing context-specific hints (e.g., appending "Is Docker running?" to `DockerError` messages) [src/ErrorHandler.ts:9-58]().
2.  **`withFriendlyErrors`**: An Effect wrapper utility applied at the top-level entrypoint in `src/main.ts` [src/main.ts:18-20](). It intercepts all `SandboxError` variants via `Effect.catchTags`, converts them using `formatErrorMessage`, outputs the status through the `Display` service, and terminates the process with `process.exit(1)` [src/ErrorHandler.ts:72-102]().

### Data Flow: Error to Terminal

The following diagram maps natural-language expectations to the concrete code entities responsible for error capture, formatting, and termination, bridging natural language expectations to `src/errors.ts` and `src/ErrorHandler.ts`.

Title: "Error Propagation and Formatting"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Err["UserFacingErrorDescription"]
        Hint["ContextualRecoveryHint"]
    end

    subgraph "Code_Entity_Space"
        DockerProvider -- "throws" --> DockerError
        Orchestrator -- "timeout" --> AgentIdleTimeoutError
        
        DockerError & AgentIdleTimeoutError --> withFriendlyErrors
        withFriendlyErrors --> showErrorAndExit
        showErrorAndExit --> formatErrorMessage
        formatErrorMessage --> DisplayStatus["Display.status"]
        DisplayStatus --> ProcessExit["process.exit(1)"]
    end

    DockerError -.-> Err
    formatErrorMessage -.-> Hint
```
Sources: [src/ErrorHandler.ts:9-102](), [src/main.ts:18-20](), [src/errors.ts:35-37](), [src/errors.ts:132-139]()

---

## Recovery Messages (`RecoveryMessage`)

When synchronization or patch application fails during git sync-out operations (especially for isolated sandbox providers), Sandcastle builds actionable copy-pastable recovery commands via `buildRecoveryMessage` in `src/RecoveryMessage.ts` [src/RecoveryMessage.ts:51-96]().

### RecoveryInput and Failure Steps

`buildRecoveryMessage` accepts a `RecoveryInput` object containing the patch directory, the failing step (`"commits"`, `"diff"`, or `"untracked"`), boolean flags indicating artifact presence (`hasCommits`, `hasDiff`, `hasUntracked`), and an optional `branch` name [src/RecoveryMessage.ts:3-10]().

*   **Committed Changes (`git am`)**: If application fails at the commit step, git's built-in resolution flow (`git am --continue`) is suggested, followed by remaining diff/untracked application commands [src/RecoveryMessage.ts:29-39]() [src/RecoveryMessage.ts:81-89]().
*   **Uncommitted Changes & Untracked Files**: Generates `git apply` and `cp -r` commands relative to the repository root or worktree path [src/RecoveryMessage.ts:41-45]() [src/RecoveryMessage.ts:98-116]().
*   **Worktree Preamble**: If a `--branch` is provided, instructions to initialize a local worktree under `.sandcastle/worktree` are prepended, adjusting relative patch paths accordingly [src/RecoveryMessage.ts:56-57]() [src/RecoveryMessage.ts:68-78]().

Sources: [src/RecoveryMessage.ts:1-126](), [src/RecoveryMessage.test.ts:1-224]()

---

## Terminal Cleanup

When utilizing `ClackDisplay` (powered by `@clack/prompts`), the terminal is placed into raw mode for spinners/task logs and the cursor is hidden via DECTCEM escape sequences (`\x1b[?25h`) [src/terminalCleanup.ts:4-15](). If the process encounters an abrupt termination (such as a signal handler bypassing library cleanup hooks), the terminal risks remaining unresponsive [src/terminalCleanup.ts:4-12]().

### Implementation

Sandcastle registers a synchronous process exit listener via `setupTerminalCleanup`, invoked at startup in `src/main.ts` [src/main.ts:7-14]() [src/terminalCleanup.ts:37-39]().

*   **`makeTerminalCleanupHandler`**: A pure factory returning an exit listener that resets `stdin.setRawMode(false)` (when `stdin.isTTY` is true) and writes `SHOW_CURSOR` to `stdout` [src/terminalCleanup.ts:21-31]().
*   **Robustness**: Handles TTY status checks safely before restoring state [src/terminalCleanup.ts:27-29]().

Title: "Terminal State Restoration"
```mermaid
sequenceDiagram
    participant main as "src/main.ts"
    participant setupTerminalCleanup as "src/terminalCleanup.ts"
    participant Terminal as "Terminal (TTY)"

    main->>setupTerminalCleanup: "setupTerminalCleanup()"
    Note over main, Terminal: "Clack Spinner active (Cursor Hidden, Raw Mode ON)"
    
    main->>main: "Unexpected Exit / SIGINT"
    setupTerminalCleanup->>setupTerminalCleanup: "process.on('exit') -> makeTerminalCleanupHandler"
    
    rect rgb(240, 240, 240)
        setupTerminalCleanup->>Terminal: "stdin.setRawMode(false)"
        setupTerminalCleanup->>Terminal: "stdout.write(SHOW_CURSOR)"
    end
    
    Note over Terminal: "Terminal State Restored"
```
Sources: [src/terminalCleanup.ts:1-39](), [src/main.ts:7-14]()

---

## Timeout Management

Sandcastle utilizes specialized timeout error variants across asynchronous infrastructure operations to enforce explicit time boundaries [src/errors.ts:1-205]().

| Timeout Error Type | Triggering Operation | Source Location |
| :--- | :--- | :--- |
| `WorktreeTimeoutError` | Git worktree `create` or `prune` | [src/errors.ts:142-149]() |
| `ContainerStartTimeoutError` | Sandbox container start sequence | [src/errors.ts:152-157]() |
| `CopyToWorktreeTimeoutError` | Copying files to worktree | [src/errors.ts:160-166]() |
| `SyncInTimeoutError` | Git bundle sync-in for isolated providers | [src/errors.ts:179-182]() |
| `HookTimeoutError` | `onSandboxReady` hook execution | [src/errors.ts:185-189]() |
| `GitSetupTimeoutError` | Git config setup commands | [src/errors.ts:192-198]() |
| `PromptExpansionTimeoutError` | Shell expression expansion in prompts | [src/errors.ts:201-205]() |

Sources: [src/errors.ts:1-205]()

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/codex-effort-max.md](.changeset/codex-effort-max.md)
- [README.md](README.md)
- [api-report/index.api.md](api-report/index.api.md)
- [docs/guide/agent-providers.md](docs/guide/agent-providers.md)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)

</details>



The programmatic API consists of four top-level functions exported from `src/index.ts`: `run()`, `createSandbox()`, `createWorktree()`, and `interactive()` [src/index.ts:1-24](). These functions allow developers to embed Sandcastle's agent orchestration logic into custom scripts, CI/CD pipelines, or multi-agent workflows.

## Overview

Sandcastle provides multiple levels of abstraction for managing the lifecycle of AI agents and their environments. While `run()` is the simplest "one-shot" entry point, `createSandbox()` and `createWorktree()` provide handles for long-lived sessions and manual resource management [src/index.ts:1-34]().

### The Four Primary APIs

| Function | Purpose | Typical Use Case |
| :--- | :--- | :--- |
| `run()` | One-shot execution. | CI/CD tasks, automated bug fixing, or single-task scripts. |
| `createSandbox()` | Long-lived sandbox handle. | Multi-step agent workflows where the container must persist between tasks. |
| `createWorktree()` | Worktree-first management. | Managing host-side git worktrees independently of container lifecycles. |
| `interactive()` | TTY-enabled session. | Launching a TUI for a human to interact with an agent in a sandbox. |

Sources: [src/index.ts:1-34]()

### High-Level Execution Flow

The diagram below illustrates how the programmatic API bridges high-level user intent to the internal execution engine.

**Programmatic API Bridge**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt"] --> Options
        PromptArgs["Prompt Args"] --> Options
    end

    subgraph "Code_Entity_Space"
        Options --> API_LAYER["run() / createSandbox() / createWorktree()"]
        API_LAYER --> PromptResolver["PromptResolver"]
        API_LAYER -- "substitutes" --> PromptSub["substitutePromptArgs"]
        API_LAYER -- "manages" --> Lifecycle["withSandboxLifecycle"]
        API_LAYER -- "triggers" --> Orchestrator["orchestrate()"]
    end

    API_LAYER --> ResultObject["Result Object"]
```
Sources: [src/index.ts:1-34](), [src/AgentProvider.ts:1-50]()

## API Selection Guide

### One-Shot Execution: `run()`
The `run()` function encapsulates the entire lifecycle: environment resolution, sandbox creation, prompt preprocessing, and the iteration loop. It is designed to be infrastructure-aware, automatically handling container management and Git worktree isolation. It returns a `RunResult` containing iterations run, commits made, and the target branch. It also supports structured output via the `Output` API and session continuity via `RunResult.resume()` and `RunResult.fork()` [src/index.ts:1-10]().

For complete details on options, validation constraints, timeouts, and structured output, see [run() — One-Shot Execution](#3.1).

### Long-Lived Sessions: `createSandbox()` and `createWorktree()`
These functions return handles that allow for finer control over resources across multiple operations:
- **`createSandbox()`**: Creates a reusable `Sandbox` handle, allowing callers to execute multiple runs, interactive sessions, or arbitrary shell commands within the same container environment via methods like `sandbox.run()` and `sandbox.exec()` [src/index.ts:13-24](). Supports `await using` for automatic resource cleanup via `[Symbol.asyncDispose]` [src/index.ts:13-24]().
- **`createWorktree()`**: Manages host-side Git worktrees independently of container lifecycles, returning a `Worktree` handle that can spawn multiple sandboxes using `WorktreeBranchStrategy` [src/index.ts:25-34]().

For complete details on session lifecycles, handle methods, and worktree branch strategies, see [createSandbox() and createWorktree() — Long-Lived Sessions](#3.2).

### Interactive Sessions: `interactive()`
Used to launch an agent in a mode that supports TTY/interactive input. This is the programmatic equivalent of the `sandcastle interactive` CLI command, defaulting to the `noSandbox()` provider when no container sandbox is explicitly requested [src/index.ts:11-12]().

Sources: [src/index.ts:1-34]()

## System Integration Diagram

The following diagram maps the top-level API entities to the internal services they configure.

**API to Service Mapping**
```mermaid
graph LR
    subgraph "Public_API"
        RUN["run()"]
        CS["createSandbox()"]
        CW["createWorktree()"]
    end

    subgraph "Internal_Services"
        PR["PromptResolver"]
        PAS["PromptArgumentSubstitution"]
        DS["Display"]
        WM["WorktreeManager"]
        SL["withSandboxLifecycle"]
    end

    RUN --> PR
    RUN --> PAS
    RUN --> DS
    CS --> WM
    CS --> SL
    CW --> WM
```
Sources: [src/index.ts:1-34]()

## Core Pillars of the API

1. **Prompt Processing**: All programmatic entry points utilize prompt resolution and argument substitution to transform prompt templates and arguments into final executable strings [src/index.ts:35-35](). For details, see [Prompt Processing Pipeline](#3.3).
2. **Logging and Observability**: Execution progress and streaming events are managed via the `Display` service and event emitters [src/index.ts:36-36](). For details, see [Logging, Display, and Stream Events](#3.4).
3. **Environment Management**: Sandcastle automatically merges provider-specific environment variables with local configuration via environment resolvers [src/index.ts:1-34]().
4. **Session Persistence**: The API supports resuming or forking prior agent sessions via `resumeSession` and `forkSession` options using session storage helpers [src/index.ts:38-46](). For details, see [Session Capture and Resume](#3.5).

Sources: [src/index.ts:1-46]()

## Related Pages
- [run() — One-Shot Execution](#3.1) — Detailed field reference for `RunOptions`, `RunResult`, and structured outputs.
- [createSandbox() and createWorktree() — Long-Lived Sessions](#3.2) — Managing handles, resource cleanup, and branch strategies.
- [Prompt Processing Pipeline](#3.3) — How prompts and arguments are transformed and validated.
- [Logging, Display, and Stream Events](#3.4) — Configuring output streams, display services, and agent events.
- [Session Capture and Resume](#3.5) — Persisting and transferring agent session state across iterations.

---

# Page: run() — One-Shot Execution

# run() — One-Shot Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/structured-output-continuations.md](.changeset/structured-output-continuations.md)
- [docs/adr/0010-structured-output.md](docs/adr/0010-structured-output.md)
- [docs/adr/0011-resume-is-one-iteration.md](docs/adr/0011-resume-is-one-iteration.md)
- [docs/adr/0012-agent-provider-owned-session-storage.md](docs/adr/0012-agent-provider-owned-session-storage.md)
- [docs/guide/structured-output.md](docs/guide/structured-output.md)
- [src/Output.ts](src/Output.ts)
- [src/run.test.ts](src/run.test.ts)
- [src/run.ts](src/run.ts)
- [src/validateTimeouts.ts](src/validateTimeouts.ts)
- [tests/structuredOutput.test.ts](tests/structuredOutput.test.ts)
- [tests/structuredOutputContinuation.test.ts](tests/structuredOutputContinuation.test.ts)
- [tests/timeoutValidation.test.ts](tests/timeoutValidation.test.ts)

</details>



The `run()` function is the primary high-level programmatic entry point for Sandcastle [src/run.ts:251](). It executes a "one-shot" workflow: initializing a sandbox, running an agent through a defined number of iterations, handling structured outputs or completion signals, and tearing down the infrastructure upon completion. This page details the configuration options, validation constraints, the `Output` structured-output API with automated retries, session continuity via `resume()` and `fork()`, and internal orchestration mechanics.

---

## Data Flow: Options to Result

When `run()` is called, it composes multiple subsystems: prompt resolution via `resolvePrompt()`, environment resolution via `resolveEnv()`, sandbox setup through the sandbox lifecycle manager, and iteration execution via `orchestrate()`.

### Run Execution Architecture
The following diagram bridges user-facing configuration options in Natural Language Space to the internal functions and classes in Code Entity Space.

"Run Execution Data Flow"
```mermaid
graph TD
    subgraph "InputRunOptions"
        RO_P["prompt / promptFile"]
        RO_A["promptArgs"]
        RO_S["sandbox: SandboxProvider"]
        RO_G["agent: AgentProvider"]
        RO_B["branchStrategy"]
        RO_T["timeouts: Timeouts"]
        RO_O["output: OutputDefinition"]
    end

    subgraph "CodeEntitySpaceInternal"
        PR["resolvePrompt()"]
        PSA["substitutePromptArgs()"]
        ER["resolveEnv()"]
        VTO["validateTimeoutOptions()"]
        SL["withSandboxLifecycle()"]
        OR["orchestrate()"]
        EXO["extractStructuredOutput()"]
    end

    subgraph "OutputRunResult"
        RR_C["commits: {sha, message}[]"]
        RR_S["stdout: string"]
        RR_B["branch: string"]
        RR_I["iterationsRun: number"]
        RR_L["logFilePath?: string"]
        RR_IT["iterations: IterationResult[]"]
        RR_OUT["output: T (Structured)"]
    end

    RO_P --> PR
    RO_A --> PSA
    PR --> PSA
    RO_G --> ER
    RO_S --> SL
    RO_B --> SL
    RO_T --> VTO
    VTO --> SL
    RO_T --> OR
    PSA --> OR
    ER --> OR
    SL --> OR
    OR --> RR_C
    OR --> RR_S
    OR --> RR_B
    OR --> RR_I
    OR --> RR_IT
    RO_O --> EXO
    RR_S --> EXO
    EXO --> RR_OUT
    RO_S -.-> RR_L
```
Sources: [src/run.ts:150-244](), [src/run.ts:251-403](), [src/validateTimeouts.ts:41-51](), [src/extractStructuredOutput.ts:26-39]()

---

## RunOptions Reference

The `RunOptions` interface [src/run.ts:150-244]() configures the agent, sandbox provider, execution timeouts, and behavioral constraints.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `agent` | `AgentProvider` | (Required) | The agent implementation (e.g., `claudeCode()`) [src/run.ts:152](). |
| `sandbox` | `SandboxProvider` | (Required) | The sandbox provider (e.g., `docker()`, `podman()`) [src/run.ts:154](). |
| `prompt` | `string` | - | Inline prompt string. Skips substitution [src/run.ts:156](). |
| `promptFile` | `string` | - | Path to a prompt file (e.g., `./.sandcastle/prompt.md`) [src/run.ts:158](). |
| `maxIterations` | `number` | `1` | Maximum agent loops before stopping [src/run.ts:160](). |
| `branchStrategy` | `BranchStrategy` | Provider-dependent | Controls branch creation (e.g., `head`, `merge-to-head`) [src/run.ts:184](). |
| `promptArgs` | `PromptArgs` | `{}` | Key-value map for `{{KEY}}` substitution [src/run.ts:170](). |
| `logging` | `LoggingOption` | `{type: 'file'}` | Output destination: `"file"`, `"stdout"`, or `"silent"` [src/run.ts:172](). |
| `completionSignal`| `string \| string[]` | `"<promise>COMPLETE</promise>"` | String(s) that trigger early loop exit [src/run.ts:175](). |
| `idleTimeoutSeconds`| `number` | `600` | Fails if agent produces no output for this duration [src/run.ts:177](). |
| `copyToWorktree` | `string[]` | `[]` | Host paths to copy into worktree before start [src/run.ts:181](). |
| `hooks` | `SandboxHooks` | - | Lifecycle hooks like `onSandboxReady` [src/run.ts:162-168](). |
| `timeouts` | `Timeouts` | - | Overrides for lifecycle and hook timeouts [src/run.ts:187](). |
| `onAgentStreamEvent`| `Function` | - | Callback for real-time stream observability [src/run.ts:204](). |
| `output` | `OutputDefinition` | - | Schema for extracting structured JSON from agent stdout [src/run.ts:179](). |
| `resumeSession` | `string` | - | Resume a previous agent session by ID [src/run.ts:198](). |
| `name` | `string` | - | Custom name for the run, used in logs and display [src/run.ts:200](). |

### Timeouts and Validation
Timeout constraints are validated upfront via `validateTimeoutOptions()` before any sandbox resources or worktrees are provisioned [src/validateTimeouts.ts:41-51](). Zero, negative, or `NaN` values trigger an immediate error naming the offending property [tests/timeoutValidation.test.ts:102-137]().

The `Timeouts` interface [src/run.ts:210-220]() controls fine-grained limits:
*   `idleTimeoutSeconds`: Fails if no output is received for the given duration [src/run.ts:177]().
*   `completionTimeoutSeconds`: Grace period for the agent to exit after emitting a completion signal [src/run.ts:219]().
*   `copyToWorktreeMs`: Timeout for copying initial host assets into the worktree [src/validateTimeouts.ts:12]().
*   `gitSetupMs`: Timeout for git repository configuration and branch discovery [src/validateTimeouts.ts:13]().
*   `commitCollectionMs`: Timeout for gathering commits made during the run [src/validateTimeouts.ts:14]().
*   `mergeToHostMs`: Timeout for merging worktree changes back to the host branch [src/validateTimeouts.ts:15]().

Sources: [src/run.ts:150-220](), [src/validateTimeouts.ts:1-51](), [tests/timeoutValidation.test.ts:1-153]()

---

## Validation and Constraints

1.  **Prompt Exclusivity**: `run()` enforces that exactly one of `prompt` or `promptFile` is provided via `resolvePrompt()` [src/PromptResolver.ts:28-34]().
2.  **Inline Prompt Passthrough**: When an inline `prompt` string is supplied, it bypasses the host-side substitution pipeline. `run()` validates that no custom `promptArgs` are passed alongside inline prompts [src/PromptArgumentSubstitution.ts:38-42]().
3.  **Sandbox/Strategy Alignment**: Bind-mount providers (Docker, Podman) default to `{ type: "head" }`, whereas isolated remote providers default to `{ type: "merge-to-head" }` [src/run.ts:264-268]().
4.  **Structured Output Constraint**: When `output` is specified, `maxIterations` must be exactly `1` [docs/adr/0010-structured-output.md:9]().

Sources: [src/PromptResolver.ts:23-61](), [src/PromptArgumentSubstitution.ts:38-45](), [docs/adr/0010-structured-output.md:9-14]()

---

## RunResult Reference and Continuity

The `RunResult` object [src/run.ts:222-244]() encapsulates the outcome of a one-shot execution.

| Field | Type | Description |
| :--- | :--- | :--- |
| `iterationsRun` | `number` | Total agent iterations completed [src/run.ts:224](). |
| `iterations` | `IterationResult[]` | Per-iteration metadata including `sessionId` and token usage [src/run.ts:225](). |
| `completionSignal` | `string \| undefined` | The specific signal that triggered completion, if any [src/run.ts:227](). |
| `stdout` | `string` | Combined agent output across all iterations [src/run.ts:229](). |
| `commits` | `Commit[]` | List of git commits created during the run [src/run.ts:231](). |
| `branch` | `string` | The final branch name where work was performed [src/run.ts:233](). |
| `logFilePath` | `string` (optional) | Absolute path to the log file when `logging.type` is `"file"` [src/run.ts:235](). |
| `output` | `T` (optional) | Structured data extracted from `stdout` when `RunOptions.output` is provided [src/run.ts:243](). |

### Continuity: `.resume()` and `.fork()`
`RunResult` exposes instance methods for session continuation [src/run.ts:423-438]():
*   **`resume(options)`**: Resumes the agent session from the last iteration of the result. By design, `.resume()` performs exactly **one iteration** and cannot accept `maxIterations > 1` [docs/adr/0011-resume-is-one-iteration.md:1-7]().
*   **`fork(options)`**: Forks the agent session record into a new conversation context, enabling fan-out execution paths [src/run.ts:434-438]().

"Entity Mapping: Internal to Result"
```mermaid
graph LR
    subgraph "SandboxLifecycleResultSandboxLifecycle"
        SLR_C["commits"]
        SLR_B["branch"]
    end

    subgraph "OrchestrateResultOrchestrator"
        OR_I["iterations"]
        OR_S["completionSignal"]
        OR_L["stdout"]
    end

    subgraph "RunResult"
        RR_C["commits"]
        RR_B["branch"]
        RR_I["iterationsRun"]
        RR_W["completionSignal"]
        RR_S["stdout"]
        RR_IT["iterations"]
        RR_OUT["output"]
    end

    SLR_C --> RR_C
    SLR_B --> RR_B
    OR_I -- "length" --> RR_I
    OR_I --> RR_IT
    OR_S --> RR_W
    OR_L --> RR_S
    OR_L -.-> RR_OUT
```
Sources: [src/run.ts:222-244](), [src/run.ts:423-438](), [docs/adr/0011-resume-is-one-iteration.md:1-7]()

---

## Structured Output API and Retries

Sandcastle provides a typed extraction API via the `Output` namespace [src/Output.ts:67-108]() to parse machine-readable results from agent output streams.

### Definitions
*   **`Output.object({ tag, schema, maxRetries })`**: Scans stdout for the specified XML tag, extracts its contents, unwraps markdown fences (e.g., ` ```json ... ``` `) [src/extractStructuredOutput.ts:60-88](), and validates the parsed JSON against a **Standard Schema** validator [src/Output.ts:11]().
*   **`Output.string({ tag, maxRetries })`**: Extracts raw text from an XML tag, applying whitespace trimming without JSON parsing or validation [src/Output.ts:97-104]().

### Automatic Retries
When `maxRetries` is configured, `run()` intercepts extraction or validation failures and automatically resumes the agent session, injecting a token-efficient feedback prompt generated by `buildStructuredOutputRetryFeedback()` [src/run.ts:59-92](). This allows the agent to correct its emitted tag without repeating prior tool execution work [docs/guide/structured-output.md:33-46](). This requires an agent provider with session storage support (`claudeCode`, `codex`, `pi`, `copilot`, `cursor`, `opencode`) [src/Output.ts:18-22]().

### Multi-Message Stream Continuity
Agents like Claude Code often split long responses across multiple assistant stream messages, repeating only the final snapshot in their terminal result event. Sandcastle aggregates ordered assistant stream events so that tags split across messages are correctly recovered [docs/guide/structured-output.md:29]().

### Error Handling: `StructuredOutputError`
When retries are exhausted or unconfigured, `run()` rejects with a `StructuredOutputError` [src/Output.ts:154-178](). This error carries `tag`, `rawMatched`, validation `cause`, git `commits`, `branch`, and the failed iteration's `sessionId` and `sessionFilePath` to support manual consumer-side recovery [src/Output.ts:111-120]().

Sources: [src/Output.ts:1-178](), [src/extractStructuredOutput.ts:26-139](), [src/run.ts:59-92](), [docs/guide/structured-output.md:1-46](), [docs/adr/0010-structured-output.md:1-40]()

---

## Implementation Details

### Logging and Display
Sandcastle routes execution logging through the `Display` effect service:
- **File Logging**: Uses `FileDisplay` to write structured execution logs to `.sandcastle/logs/`. Log filenames are generated via `buildLogFilename()`, incorporating the sanitized branch name and optional custom run `name` [src/run.ts:135-157](). Startup messages print an actionable `tail -f` command hint using `printFileDisplayStartup()` [src/run.ts:116-132]().
- **Stdout Logging**: Uses `ClackDisplay` for interactive terminal displays with live spinners.
- **Silent Mode**: Suppresses all display output when configured [src/run.ts:19]().

### Branch Sanitization
To prevent filesystem errors caused by illegal characters in branch names (such as `/`, `:`, or `*`), `sanitizeBranchForFilename()` replaces them with dashes before constructing log paths [src/run.ts:98-99]().

Sources: [src/run.ts:11-157](), [src/Display.ts:19-20]()

---

# Page: createSandbox() and createWorktree() — Long-Lived Sessions

# createSandbox() and createWorktree() — Long-Lived Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/createSandbox-windowsMounts.test.ts](src/createSandbox-windowsMounts.test.ts)
- [src/createSandbox.test.ts](src/createSandbox.test.ts)
- [src/createSandbox.ts](src/createSandbox.ts)
- [src/createWorktree-windowsMounts.test.ts](src/createWorktree-windowsMounts.test.ts)
- [src/createWorktree.test.ts](src/createWorktree.test.ts)
- [src/createWorktree.ts](src/createWorktree.ts)
- [src/interactive-windowsMounts.test.ts](src/interactive-windowsMounts.test.ts)
- [src/interactive.test.ts](src/interactive.test.ts)
- [src/interactive.ts](src/interactive.ts)
- [tests/worktree-reuse.test.ts](tests/worktree-reuse.test.ts)

</details>



This page covers `createSandbox()` for reusable sandbox handles (`sandbox.run()`, `.interactive()`, `.exec()`, `.close()`, `await using`), `SandboxRunResult.resume()` and `.fork()` for session persistence, and `createWorktree()` for host-side worktree management. It details the ownership split between worktrees and sandboxes, `WorktreeBranchStrategy`, `baseBranch` configuration, and stale-worktree refresh.

Sources: [src/createSandbox.ts:1-1278](), [src/createWorktree.ts:1-916]()

---

## `createSandbox()` — Reusable Sandbox Handles

`createSandbox()` initializes a sandbox environment (such as a Docker or Podman container) and returns a persistent `Sandbox` handle. This handle allows multiple `run()`, `interactive()`, or `exec()` invocations within the same container instance, avoiding container teardown and re-creation overhead across agent tasks.

### The Sandbox Handle Interface
The `Sandbox` handle returned by `createSandbox()` exposes methods and symbols configured via `CreateSandboxOptions`:
- `run(options)`: Executes an agent loop inside the sandbox container [src/createSandbox.ts:136-157]() [src/createSandbox.ts:174]().
- `interactive(options)`: Spawns an interactive TTY agent session [src/createSandbox.ts:176-178]().
- `exec(command, options)`: Runs arbitrary shell commands directly inside the sandbox between agent iterations [src/createSandbox.ts:180-184]().
- `close()`: Tears down the underlying container and host git worktree [src/createSandbox.ts:186]().
- `[Symbol.asyncDispose]`: Enables `await using` syntax for automatic resource cleanup [src/createSandbox.ts:192]().

### Implementation and Lifecycle
`createSandbox()` relies on `withSandboxLifecycle` to configure the environment, propagate git identities, discover branches, run `onSandboxReady` hooks, and record base heads [src/createSandbox.ts:271-292](), [src/SandboxLifecycle.ts:34-37](). It requires an explicit `branch` name [src/createSandbox.ts:64-66]() and supports `copyToWorktree` to seed host-side directories into the worktree prior to container startup [src/createSandbox.ts:85-86]().

### Session Continuity: resume() and fork()
The `SandboxRunResult` returned by `sandbox.run()` provides `resume()` and `fork()` methods [src/createSandbox.ts:159-188](). These enable callers to continue or branch a captured agent session while preserving LLM conversation context inside the same sandbox handle. `resume()` mutates the existing session, whereas `fork()` duplicates the session state under a new ID [src/createSandbox.ts:144-156]().

Diagram: Natural Language Space to Code Entity Space for `createSandbox()`
```mermaid
graph TD
    UserCode["Call createSandbox()"] --> CreateSandboxFn["createSandbox() in src/createSandbox.ts"]
    CreateSandboxFn --> WorktreeCreate["WorktreeManager.create() in src/WorktreeManager.ts"]
    CreateSandboxFn --> StartSandbox["startSandbox() in src/startSandbox.ts"]
    StartSandbox --> SandboxLifecycle["withSandboxLifecycle() in src/SandboxLifecycle.ts"]
    SandboxLifecycle --> SandboxHandle["Sandbox Handle in src/createSandbox.ts"]
    SandboxHandle -- "sandbox.run()" --> Orchestrate["orchestrate() in src/Orchestrator.ts"]
    SandboxHandle -- "sandbox.exec()" --> SandboxServiceExec["sandbox.exec() in src/SandboxFactory.ts"]
    SandboxHandle -- "sandbox.close()" --> CloseHandle["Container & Worktree Cleanup"]
```
Sources: [src/createSandbox.ts:64-193](), [src/WorktreeManager.ts:1-250](), [src/startSandbox.ts:1-120](), [src/SandboxLifecycle.ts:1-100]()

---

## `createWorktree()` — Host-Side Worktree Management

`createWorktree()` manages git worktrees as independent, first-class entities on the host filesystem under `.sandcastle/worktrees/`, decoupling them from container lifecycles [src/createWorktree.ts:1-250]().

### Ownership Split
Sandcastle divides resource ownership between worktrees and sandboxes:
1.  **Worktree (`Worktree` handle)**: Owns the host-side git worktree directory and branch. Calling `close()` removes the worktree directory and prunes git metadata via `WorktreeManager.remove()`.
2.  **Sandbox (`Sandbox` handle)**: Created via `wt.createSandbox()`. It owns the container lifecycle. Closing a sandbox created from a worktree tears down only the container, leaving the underlying worktree intact for subsequent runs [src/createSandbox.ts:159-163]().

### `WorktreeBranchStrategy` and `baseBranch`
Unlike `createSandbox()`, `createWorktree()` accepts a `WorktreeBranchStrategy` union type [src/createWorktree.ts:61-64]():
- `merge-to-head`: Generates a temporary branch that merges back to the host's `HEAD` upon successful completion.
- `branch`: Uses a specified named branch (`NamedBranchStrategy`).
- *Note*: The `head` strategy (operating directly in the root working directory) is disallowed for worktrees to enforce isolation [src/createWorktree.ts:61-64]().

`createWorktree()` also supports a `baseBranch` option, allowing worktree creation from a specific commit SHA, tag, or reference instead of the current `HEAD` [src/createWorktree.test.ts:160-193]().

### Stale-Worktree Refresh
`WorktreeManager` handles stale worktree cleanup and refresh logic. When re-using an existing worktree path, it executes a `git fetch` followed by a fast-forward-only merge to synchronize the worktree with remote changes [src/WorktreeManager.ts:1-250]().

Diagram: Natural Language Space to Code Entity Space for `createWorktree()`
```mermaid
graph TD
    CallCreateWorktree["Call createWorktree()"] --> CreateWorktreeFn["createWorktree() in src/createWorktree.ts"]
    CreateWorktreeFn --> WorktreeManagerCreate["WorktreeManager.create() in src/WorktreeManager.ts"]
    WorktreeManagerCreate --> GitExec["execGit() in src/WorktreeManager.ts"]
    CreateWorktreeFn --> CopyToWorktree["copyToWorktree() in src/CopyToWorktree.ts"]
    CreateWorktreeFn --> WorktreeHandle["Worktree Handle in src/createWorktree.ts"]
    WorktreeHandle -- "wt.createSandbox()" --> CreateSandboxFromWorktree["createSandboxFromWorktree() in src/createSandbox.ts"]
    WorktreeHandle -- "wt.run()" --> RunInWorktree["Orchestration Engine"]
    WorktreeHandle -- "wt.close()" --> WorktreeManagerRemove["WorktreeManager.remove() in src/WorktreeManager.ts"]
```
Sources: [src/createWorktree.ts:61-230](), [src/WorktreeManager.ts:1-250](), [src/CopyToWorktree.ts:1-50]()

---

## Technical Comparison and Interactive Sessions

| Feature | `createSandbox()` | `createWorktree()` |
| :--- | :--- | :--- |
| **Primary Entity** | Container Handle [src/createSandbox.ts:168]() | Git Worktree Handle [src/createWorktree.ts:200]() |
| **Cleanup Scope** | Container + Worktree [src/createSandbox.ts:186]() | Worktree Only [src/createWorktree.ts:206]() |
| **Branch Strategy** | Explicit `branch` required [src/createSandbox.ts:64-66]() | `branch` or `merge-to-head` [src/createWorktree.ts:61-64]() |
| **Persistence** | Tied to container lifecycle | Persists across multiple container sessions |
| **Raw Shell Exec** | `sandbox.exec()` [src/createSandbox.ts:180-184]() | Indirect via spawned sandboxes |

Sources: [src/createSandbox.ts:64-186](), [src/createWorktree.ts:61-206]()

### Interactive Sessions and Signal Handling
Both `Sandbox` and `Worktree` handles support interactive TTY sessions via `.interactive()` [src/createSandbox.ts:176-178](), [src/createWorktree.ts:88-116](). `Worktree` interactive sessions default to the `noSandbox()` provider if omitted, executing directly against the host worktree [src/createWorktree.ts:91-92](). Conversely, `sandbox.interactive()` always executes inside the configured container provider [src/createSandbox.ts:176-178]().

Execution methods across both APIs accept an `AbortSignal` to cancel long-running operations. Aborting mid-iteration terminates the active agent subprocess while preserving the worktree on disk, leaving the handle reusable for subsequent commands [src/createSandbox.ts:127-134](), [src/createWorktree.ts:106-115]().

Sources: [src/createSandbox.ts:127-178](), [src/createWorktree.ts:88-156](), [src/sandboxes/no-sandbox.ts:1-50]()

---

# Page: Prompt Processing Pipeline

# Prompt Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PromptArgumentSubstitution.test.ts](src/PromptArgumentSubstitution.test.ts)
- [src/PromptArgumentSubstitution.ts](src/PromptArgumentSubstitution.ts)
- [src/PromptPreprocessor.test.ts](src/PromptPreprocessor.test.ts)
- [src/PromptPreprocessor.ts](src/PromptPreprocessor.ts)
- [src/PromptResolver.ts](src/PromptResolver.ts)
- [src/hostShell.ts](src/hostShell.ts)

</details>



The Prompt Processing Pipeline is a two-stage transformation sequence that prepares a raw prompt for agent execution. It handles the transition from static templates to dynamic, data-rich instructions by first resolving host-side variables (including interactive collection) and then executing sandbox-side shell expressions for real-time data retrieval.

## Pipeline Overview

The pipeline operates in three distinct phases: **Resolution**, **Host-side Substitution**, and **Sandbox-side Preprocessing**. A critical safety rule applies: prompts provided as inline strings bypass the processing pipeline to prevent accidental interpolation of user-generated content [docs/adr/0008-inline-prompts-skip-processing.md:1-12]().

### Data Flow and Entity Mapping

The following diagram illustrates how the prompt travels through different code entities and transformations, bridging the "Natural Language Space" of the prompt text to the "Code Entity Space" of the processing logic.

**Prompt Transformation Lifecycle**
```mermaid
graph TD
    subgraph HostSpace ["Host-Side (Node.js)"]
        RunOpts["RunOptions"] --> ResolvePrompt["PromptResolver.ts:resolvePrompt"]
        ResolvePrompt --> SubArgs["PromptArgumentSubstitution.ts:substitutePromptArgs"]
        
        subgraph InteractiveCollection ["Interactive Arg Collection"]
            ClackPrompts["@clack/prompts"] --> SubArgs
            SubArgs --> MissingKeys["PromptArgumentSubstitution.ts:findMissingPromptArgKeys"]
            MissingKeys --> ClackPrompts
        end
        
        UserArgs["promptArgs (Record)"] --> SubArgs
        SubArgs --> SubstitutedString["Substituted Prompt String"]
    end

    subgraph SandboxSpace ["Sandbox-Side (Container)"]
        SubstitutedString --> Preprocess["PromptPreprocessor.ts:preprocessPrompt"]
        Preprocess --> SandboxExec["SandboxService:exec"]
        SandboxExec --> Stdout["Command stdout"]
        Stdout --> Preprocess
        Preprocess --> FinalPrompt["Final Expanded Prompt"]
        FinalPrompt --> Agent["AgentProvider"]
    end

    style RunOpts stroke-dasharray: 5 5
    style Agent stroke-width:4px
```
Sources: [src/PromptResolver.ts:23-61](), [src/PromptArgumentSubstitution.ts:19-22](), [src/PromptArgumentSubstitution.ts:75-102](), [src/PromptArgumentSubstitution.ts:174-202](), [src/PromptPreprocessor.ts:81-123](), [docs/adr/0008-inline-prompts-skip-processing.md:1-18]()

---

## 1. Prompt Resolution

Before processing begins, the `resolvePrompt` function in `src/PromptResolver.ts` determines the source of the prompt text and assigns a source type that dictates downstream processing [src/PromptResolver.ts:18-21]().

- **`prompt` (Source: `inline`)**: A raw string passed directly via the `prompt` option in `run()` or `interactive()`. These are delivered to the agent verbatim, skipping `{{KEY}}` substitution and shell expansion [src/PromptResolver.ts:13-16]().
- **`promptFile` (Source: `template`)**: A path to a file (typically `.sandcastle/prompt.md`). These are eligible for the full processing pipeline [src/PromptResolver.ts:15-17]().

If both or neither option are provided, the system raises a `PromptError` [src/PromptResolver.ts:28-47](). The `FileSystem` service is used to read file contents when `promptFile` is specified [src/PromptResolver.ts:50-61]().

Sources: [src/PromptResolver.ts:5-61](), [docs/adr/0008-inline-prompts-skip-processing.md:1-18]()

---

## 2. Host-side Substitution (`{{KEY}}`)

The first transformation stage occurs on the host machine using `substitutePromptArgs`. This stage replaces static placeholders with values from `promptArgs`.

### The Inline Passthrough Rule
To prevent injection errors where forwarded content (like GitHub issue bodies) contains literal `{{` characters, Sandcastle enforces a strict rule: **inline prompts skip all substitution** [docs/adr/0008-inline-prompts-skip-processing.md:3-7](). Providing `promptArgs` alongside an inline `prompt` string results in a `PromptError` via `validateNoArgsWithInlinePrompt` [src/PromptArgumentSubstitution.ts:42-54]().

### Built-in Arguments
Sandcastle automatically manages two built-in keys that cannot be overridden by user configuration [src/PromptArgumentSubstitution.ts:19-22](), [src/PromptArgumentSubstitution.ts:56-69]():
- `SOURCE_BRANCH`: The branch the agent is currently working on [src/PromptArgumentSubstitution.ts:20]().
- `TARGET_BRANCH`: The base branch (e.g., `main`) the work will eventually target [src/PromptArgumentSubstitution.ts:21]().

### Interactive Argument Collection
When running via the `interactive()` API, Sandcastle uses `@clack/prompts` to fill in missing arguments:
1. **Detection**: `findMissingPromptArgKeys` scans the prompt for `{{KEY}}` placeholders [src/PromptArgumentSubstitution.ts:75-102]().
2. **Filtering**: It excludes built-in keys and any keys already provided in `promptArgs` [src/PromptArgumentSubstitution.ts:75-102]().
3. **Collection**: For each missing key, the user is prompted in the terminal via `@clack/prompts`.

### Implementation Details
- **Function**: `substitutePromptArgs(prompt, args, silentKeys)` [src/PromptArgumentSubstitution.ts:174-178]().
- **Pattern**: Uses `PLACEHOLDER_PATTERN` (`/\{\{\s*(?<key>[A-Za-z_][A-Za-z0-9_]*)\s*\}\}/gu`) which supports optional whitespace inside braces [src/PromptArgumentSubstitution.ts:24]().
- **Validation**: Missing keys trigger a `PromptError` [src/PromptArgumentSubstitution.ts:133-151](). Unused keys trigger a warning via `Display.status`, unless they are present in `silentKeys` (like built-ins) [src/PromptArgumentSubstitution.ts:157-172]().

Sources: [src/PromptArgumentSubstitution.ts:1-207](), [docs/adr/0008-inline-prompts-skip-processing.md:1-18]()

---

## 3. Sandbox-side Preprocessing (`!`command``)

The second stage, `preprocessPrompt`, executes shell expressions inside the sandbox environment. This allows prompts to incorporate real-time data from the repository (e.g., git logs or file contents).

### Shell Block Protection
To maintain security, the preprocessor only executes shell blocks that were present in the **original template**. 
1. `substitutePromptArgs` marks template-authored blocks with a hidden `SHELL_BLOCK_MARKER` (`\x01`) [src/PromptPreprocessor.ts:16](), [src/PromptArgumentSubstitution.ts:179-187]().
2. Any `!`command`` patterns arriving via `promptArgs` (user input) have any forged markers stripped and are treated as literal data [src/PromptArgumentSubstitution.ts:117-126](), [src/PromptArgumentSubstitution.ts:179-187]().

### Execution Logic and Error Handling
Prompt expansion is strictly fail-fast to ensure the agent receives a complete and valid instruction set [docs/adr/0020-prompt-expansion-fails-fast.md:24-26]().

1. **Detection**: It identifies marked blocks using `MARKED_SHELL_BLOCK_PATTERN` [src/PromptPreprocessor.ts:18-21]().
2. **Parallel Execution**: All commands are executed in parallel using `Effect.all` with `{ concurrency: "unbounded" }` [src/PromptPreprocessor.ts:108-111]().
3. **Timeouts**: Each shell expression has a strict 30-second timeout (`PROMPT_EXPANSION_TIMEOUT_MS`) [src/PromptPreprocessor.ts:7](). Exceeding this triggers a `PromptExpansionTimeoutError` containing `elapsedMs` for diagnostics [src/PromptPreprocessor.ts:44-51]().
4. **Exit Codes**: If a command exits with a non-zero code, it fails with a `PromptError` carrying the `exitCode` [src/PromptPreprocessor.ts:54-59]().
5. **Replacement**: The `stdout` of the command replaces the expression via `spliceOutputs` [src/PromptPreprocessor.ts:67-79]().
6. **Token Logging**: After resolution, the pipeline logs estimated token counts for each command output to the `Display` service [src/PromptPreprocessor.ts:113-117]().

**Sandbox Execution Logic**
```mermaid
sequenceDiagram
    participant Preprocessor as "PromptPreprocessor.ts:preprocessPrompt"
    participant Sandbox as "SandboxService:exec"
    participant DisplaySvc as "Display:taskLog"

    Note over Preprocessor: Match ! + SHELL_BLOCK_MARKER + `command`
    alt Matches Found
        Preprocessor->>DisplaySvc: taskLog("Expanding shell expressions")
        Preprocessor->>Sandbox: Parallel sandbox.exec(command)
        Sandbox-->>Preprocessor: Array of { stdout, exitCode }
        loop Each Result
            alt exitCode != 0
                Preprocessor-->>Preprocessor: Fail(PromptError { exitCode })
            else timeout
                Preprocessor-->>Preprocessor: Fail(PromptExpansionTimeoutError { elapsedMs })
            else success
                Preprocessor->>DisplaySvc: Log command + token count
            end
        end
        Preprocessor->>Preprocessor: Replace matches via spliceOutputs
    end
    Preprocessor-->>Preprocessor: Return Processed Prompt
```
Sources: [src/PromptPreprocessor.ts:1-123](), [src/PromptArgumentSubstitution.ts:117-187](), [docs/adr/0020-prompt-expansion-fails-fast.md:1-73](), [src/PromptPreprocessor.test.ts:142-160]()

---

## Summary Table: Substitution vs. Preprocessing

| Feature | Host Substitution (`{{KEY}}`) | Sandbox Preprocessing (`!`cmd``) |
| :--- | :--- | :--- |
| **Execution Environment** | Host (Node.js) | Sandbox (Container/VM) |
| **Logic Entity** | `substitutePromptArgs` | `preprocessPrompt` |
| **Primary Use Case** | Metadata (Issue ID, Branches) | Repo State (git log, cat file) |
| **Trigger Syntax** | `{{VARIABLE_NAME}}` | `!`any shell command`` |
| **Interactive Support** | Yes (via `@clack/prompts`) | No (Non-interactive execution) |
| **Execution Mode** | Sequential Regex Replace | Parallel Shell Execution |
| **Errors** | `PromptError` (missing key) | `PromptExpansionTimeoutError`, `PromptError` |
| **Security** | Replaces static strings | Executes only marked template blocks |

Sources: [src/PromptArgumentSubstitution.ts:1-207](), [src/PromptPreprocessor.ts:1-123](), [src/PromptResolver.ts:23-61](), [docs/adr/0020-prompt-expansion-fails-fast.md:44-48]()

---

# Page: Logging, Display, and Stream Events

# Logging, Display, and Stream Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AgentStreamEmitter.ts](src/AgentStreamEmitter.ts)
- [src/ClackDisplay.test.ts](src/ClackDisplay.test.ts)
- [src/ContextWindow.test.ts](src/ContextWindow.test.ts)
- [src/Display.test.ts](src/Display.test.ts)
- [src/Display.ts](src/Display.ts)
- [src/DisplayService.ts](src/DisplayService.ts)
- [src/SessionStore.windowsPath.test.ts](src/SessionStore.windowsPath.test.ts)
- [src/clackDisplayService.ts](src/clackDisplayService.ts)
- [src/createSandbox.agentEnv.test.ts](src/createSandbox.agentEnv.test.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/extractStructuredOutput.ts](src/extractStructuredOutput.ts)
- [src/mergeProviderEnv.test.ts](src/mergeProviderEnv.test.ts)
- [src/shutdownRegistry.test.ts](src/shutdownRegistry.test.ts)

</details>



This page covers Sandcastle's unified logging, display, and stream event architecture. Sandcastle relies on the Effect-based `Display` service [src/Display.ts:15-18]() to decouple core orchestration and agent execution logic from the underlying terminal environment, filesystem log destination, or test assertion harness. Additionally, it documents external observability via `AgentStreamEmitter` [src/AgentStreamEmitter.ts:41-43]().

---

## The Display Effect Service and Types

Core operations interact with user interfaces purely through the `Display` Effect service [src/Display.ts:15-18](). This context tag wraps a `DisplayService` interface [src/DisplayService.ts:31-64](), allowing effects to request visual updates without direct coupling to `@clack/prompts` or `node:fs`.

### Severity and DisplayEntry
Log severity levels and structured entry types govern how events are categorized and rendered across different display targets [src/DisplayService.ts:3-29]():

- **`Severity`**: `"info" | "success" | "warn" | "error"` [src/DisplayService.ts:3]().
- **`DisplayEntry`**: A tagged union representing discrete UI actions or log records [src/DisplayService.ts:5-29]() (`intro`, `status`, `spinner`, `summary`, `taskLog`, `text`, `textChunk`, `toolCall`).

| Entry Tag | Purpose / Shape |
| :--- | :--- |
| `intro` | Initial branding or title display (`{ _tag: "intro", title }`) [src/DisplayService.ts:6]() |
| `status` | Single-line status update with severity (`{ _tag: "status", message, severity }`) [src/DisplayService.ts:7-11]() |
| `spinner` | Wraps a running effect with a loading indicator (`{ _tag: "spinner", message }`) [src/DisplayService.ts:12]() |
| `summary` | Titled block of key-value pairs (`{ _tag: "summary", title, rows }`) [src/DisplayService.ts:13-17]() |
| `taskLog` | Block of messages captured during an asynchronous task (`{ _tag: "taskLog", title, messages }`) [src/DisplayService.ts:18-22]() |
| `text` | Standard text output (`{ _tag: "text", message }`) [src/DisplayService.ts:23]() |
| `textChunk` | Streaming chunk for contiguous prose without implicit newlines (`{ _tag: "textChunk", message }`) [src/DisplayService.ts:24]() |
| `toolCall` | Specialized logging for agent tool invocations (`{ _tag: "toolCall", name, formattedArgs }`) [src/DisplayService.ts:25-29]() |

Sources: [src/DisplayService.ts:3-29]()

---

## Display Implementations

Sandcastle provides three main implementations of the `DisplayService`:

### 1. ClackDisplay (Interactive Terminal)
Used when logging is configured for interactive terminal usage. It utilizes `@clack/prompts` to deliver a rich terminal experience [src/clackDisplayService.ts:4-158]().
- **Spinners**: Wraps execution using Effect acquisition patterns (`Effect.acquireUseRelease`) to guarantee terminal spinners spin down cleanly even if the underlying effect fails [src/clackDisplayService.ts:72-88]().
- **Styling**: Applies terminal styling (bold, dim) via `terminalStyle` helpers [src/clackDisplayService.ts:17-23]().
- **Text Buffering**: Uses `makeTextBuffer` to buffer streamed chunks until a whole line or sentence boundary is ready, preventing word fragmentation across individual prompt messages [src/clackDisplayService.ts:48-67]().

### 2. FileDisplay (Log-to-File)
The default mode for programmatic execution (`run()`). It writes structured and streaming output to files in `.sandcastle/logs/` [src/Display.ts:150-168]().
- **Initialization**: Creates target log directories recursively via `fs.makeDirectory` and stamps an execution header (`--- Run started: ISO_DATE ---`) [src/Display.ts:157-164]().
- **Mid-Line Tracking (`midLine`)**: Tracks whether the prior write left the cursor mid-line (e.g., an unterminated `appendRaw` chunk). Line-oriented entries consult `midLine` to prepend a newline if needed, keeping structured records (tool calls, status updates) off the tail of streamed prose [src/Display.ts:68-93]().

### 3. SilentDisplay (Testing)
Used during unit testing to inspect display output in-memory without polluting `stdout` or disk [src/Display.ts:20-55]().
- **Ref Storage**: Accepts a `Ref.Ref<ReadonlyArray<DisplayEntry>>` and appends every emitted entry [src/Display.ts:20-24]().
- **Assertion**: Tests read the reference using `Ref.get` to verify correct log sequences [src/Display.test.ts:22]().

Sources: [src/Display.ts:20-172](), [src/clackDisplayService.ts:4-158](), [src/Display.test.ts:22]()

---

## Agent Stream Events and Observability

When running in log-to-file mode, Sandcastle can broadcast raw agent execution events to external observability systems via an `onAgentStreamEvent` callback [src/AgentStreamEmitter.ts:4-8]().

### AgentStreamEmitter Service
The `AgentStreamEmitter` context tag manages event dispatching [src/AgentStreamEmitter.ts:41-43]().
- **`agentStreamEmitterLayer`**: Wraps the user-provided callback inside an `Effect.sync` block with a `try-catch` wrapper. This ensures that any exception thrown by external observability code is swallowed and cannot crash the agent run [src/AgentStreamEmitter.ts:54-68]().
- **No-Op Mode**: If no callback is supplied, it returns a no-op layer that discards events efficiently [src/AgentStreamEmitter.ts:48-49](), [src/AgentStreamEmitter.ts:67]().

### AgentStreamEvent Types
Events emitted to the callback include [src/AgentStreamEmitter.ts:16-35]():
- **`text`**: Parsed text message from the agent, tagged with `iteration` and `timestamp`.
- **`toolCall`**: Invoked tool name and `formattedArgs`, tagged with `iteration` and `timestamp`.
- **`raw`**: Verbatim stdout lines before parsing, useful for debugging provider stream parsing anomalies.

Sources: [src/AgentStreamEmitter.ts:1-68]()

---

## Data Flow and Architecture

### Diagram: Display and Observability Resolution
The following diagram maps configuration options to their respective Effect layers and system handlers (`ClackDisplay`, `FileDisplay`, `AgentStreamEmitter`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LoggingOptionStdout" ] -->| "Selects" | B["ClackDisplay.layer"]
        C["LoggingOptionFile"] -->| "Selects" | D["FileDisplay.layer"]
        E["onAgentStreamEventCallback"] -->| "Provided" | F["agentStreamEmitterLayer"]
        G["NoStreamCallback"] -->| "Omitted" | H["agentStreamEmitterLayer"]
    end

    subgraph "CodeEntitySpace"
        B --> I["makeClackDisplayService"]
        D --> J["fileDisplayService"]
        F --> K["AgentStreamEmitterService"]
        H --> L["NoOpEmitter"]
        
        M["Orchestrator"] -->| "Effect.provide" | N["Display"]
        M -->| "Effect.provide" | O["AgentStreamEmitter"]
    end

    N -.->| "Dispatches" | B
    N -.->| "Dispatches" | D
    O -.->| "Dispatches" | F
    O -.->| "Dispatches" | H
```
Sources: [src/Display.ts:15-18](), [src/Display.ts:52-55](), [src/Display.ts:150-172](), [src/AgentStreamEmitter.ts:41-68](), [src/clackDisplayService.ts:113-117]()

### Diagram: Logging and Buffering Architecture
This diagram illustrates how raw output streams flow through text buffers and log writers into display and file storage targets.

```mermaid
graph LR
    subgraph "StreamProcessing"
        A["AgentStream"] --> B["makeTextBuffer"]
        B -->| "FlushCompleteLines" | C["Display.textChunk"]
        D["SandboxExecStream"] --> E["makeLogWriter"]
        E -->| "AppendToLog" | F["FileSystemWrite"]
    end

    subgraph "StorageAndDisplayTargets"
        C --> G["FileDisplay"]
        C --> H["ClackDisplay"]
        I["AgentStreamEmitter"] --> J["ExternalCallback"]
    end
```
Sources: [src/Display.ts:57-93](), [src/clackDisplayService.ts:33-67](), [src/AgentStreamEmitter.ts:37-68]()

---

# Page: Session Capture and Resume

# Session Capture and Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/real-path-session-capture.md](.changeset/real-path-session-capture.md)
- [docs/adr/0016-resume-requires-filesystem-backed-sessions.md](docs/adr/0016-resume-requires-filesystem-backed-sessions.md)
- [docs/adr/0018-fork-is-session-only.md](docs/adr/0018-fork-is-session-only.md)
- [docs/adr/0022-opencode-resume-via-export-import.md](docs/adr/0022-opencode-resume-via-export-import.md)
- [ideas/opencode-example-output.jsonl](ideas/opencode-example-output.jsonl)
- [src/RecoveryMessage.test.ts](src/RecoveryMessage.test.ts)
- [src/RecoveryMessage.ts](src/RecoveryMessage.ts)
- [src/SessionStore.test.ts](src/SessionStore.test.ts)
- [src/SessionStore.ts](src/SessionStore.ts)
- [src/resolveCwd.test.ts](src/resolveCwd.test.ts)
- [src/resolveCwd.ts](src/resolveCwd.ts)
- [src/resumePrecheck.ts](src/resumePrecheck.ts)
- [tests/resume-session.test.ts](tests/resume-session.test.ts)
- [tests/session-capture-symlink.test.ts](tests/session-capture-symlink.test.ts)

</details>



This page documents the agent session persistence system in Sandcastle, which enables conversation history and tool-use state (stored as JSONL files) to be captured from a sandbox after a run and resumed or forked in subsequent executions. Topics covered include `AgentSessionStorage`, pure JSONL transfer helpers, path helpers like `encodeProjectPath`, host-side scan utilities, `resumePrecheck`, and the `resumeSession`/`forkSession` options across the APIs.

Sources: [src/SessionStore.ts:1-9](), [src/AgentProvider.ts:51-66]()

## Overview

The session persistence system manages agent session continuity across different sandbox instances and supports fan-out workflows where a single parent session can be forked into multiple independent child sessions. Each agent provider owns its unique path-encoding conventions and JSONL schemas via pure JSONL transfer primitives [src/SessionStore.ts:1-9]().

### Key Components

| Component | Role |
| :--- | :--- |
| `AgentSessionStorage` | Interface owned by each `AgentProvider` to handle host-side path resolution and existence checks [src/AgentProvider.ts:51-66](). |
| **Transfer Helpers** | Pure functions (`transferClaudeSession`, `transferCodexSession`, `transferPiSession`) that rewrite `cwd` fields in JSONL strings [src/SessionStore.ts:191-195](), [src/SessionStore.ts:292-296](), [src/SessionStore.ts:387-391](). |
| **Path Helpers** | Functions like `encodeProjectPath`, `claudeHostSessionPath`, and `piSessionDirPath` that replicate agent-specific directory structures [src/SessionStore.ts:49-53](), [src/SessionStore.ts:56-64](), [src/SessionStore.ts:345-352](). |
| **Scan Utilities** | Host-side utilities (`findClaudeSessionOnHost`, `findCodexSessionOnHost`, `findPiSessionOnHost`) to locate sessions by ID when the exact CWD is unknown [src/SessionStore.ts:131-151](), [src/SessionStore.ts:215-223](), [src/SessionStore.ts:314-322](). |

Sources: [src/SessionStore.ts:1-9](), [src/AgentProvider.ts:51-66]()

## Data Flow: Session ID Propagation

Session IDs are generated by the agent and emitted via its stdout stream. The orchestrator parses these IDs using the provider's `parseStreamLine` method and flows them through the iteration result [src/Orchestrator.ts:245-255]().

### Session ID Lifecycle Diagram

This diagram bridges Natural Language Space (agent stdout stream events) to Code Entity Space (`src/Orchestrator.ts`, `src/AgentProvider.ts`, and `src/index.ts`).

```mermaid
sequenceDiagram
    participant Agent as "Agent stdout (Natural Language Space)"
    participant Orchestrator as "src/Orchestrator.ts (Code Entity Space)"
    participant Provider as "AgentProvider (src/AgentProvider.ts)"
    participant Result as "RunResult (src/index.ts)"

    Agent->>Orchestrator: "Emits session_id string in stream"
    Orchestrator->>Provider: "parseStreamLine(line)"
    Provider-->>Orchestrator: "ParsedStreamEvent { sessionId }"
    Orchestrator-->>Result: "IterationResult { sessionId }"
    Note over Result: "Exposes .resume() and .fork() methods"
```

Sources: [src/AgentProvider.ts:108-112](), [src/Orchestrator.ts:245-255](), [src/index.ts:100]()

## Path Encoding and CWD Rewriting

Agents like Claude Code identify projects by absolute paths. Sandcastle implements the `encodeProjectPath` convention to associate sessions with repositories.

### Encoding Convention
The convention replaces path separators with hyphens and strips trailing slashes [src/SessionStore.ts:49-53]().

| Original Path | Encoded Directory Name |
| :--- | :--- |
| `/home/user/repo` | `-home-user-repo` |
| `C:\Users\repo\` | `C-Users-repo` |
| `/` | `-` |

### Transfer Logic
When moving sessions between host and sandbox, `cwd` fields must be updated because the repository path inside the container differs from the host path [src/SessionStore.ts:153-185](). Sandcastle uses pure transfer functions to perform this rewriting without direct file I/O. For cross-platform compatibility, `claudeSandboxSessionPath` specifically uses POSIX separators regardless of the host OS [src/SessionStore.ts:122-128]().

Sources: [src/SessionStore.ts:49-53](), [src/SessionStore.ts:153-185](), [src/SessionStore.test.ts:33-77]()

## Resume and Fork Mechanisms

Sandcastle supports two primary continuity workflows via `RunResult`, `createSandbox()`, and `sandbox.run()`:

1.  **Resume**: Continues the exact same session. The agent's session file is updated in place.
2.  **Fork**: Creates a new session ID based on the state of the parent. The parent session file remains immutable [docs/adr/0018-fork-is-session-only.md:1-3]().

### Fail-Fast Validation
Before launching an agent with `resumeSession`, Sandcastle performs an `assertResumeSessionExists` check [src/resumePrecheck.ts:39-44]().
*   **No-sandbox**: Scans the host projects directory using `findByIdOnHost` because path encoding is fragile on the host [src/resumePrecheck.ts:51-58]().
*   **Sandboxed**: Checks the exact encoded path derived from the host repository directory [src/resumePrecheck.ts:61-64]().

Sources: [src/resumePrecheck.ts:39-76](), [docs/adr/0018-fork-is-session-only.md:1-13]()

## Agent-Specific Implementation Details

| Agent | Storage Strategy | Transfer Logic |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/projects/<encoded-cwd>/<id>.jsonl` | Rewrites top-level `cwd` and `session_meta.payload.cwd` [src/SessionStore.ts:153-185](). |
| **Codex** | `~/.codex/sessions/<YYYY>/<MM>/<DD>/rollout-...<id>.jsonl` | Rewrites `session_meta.payload.cwd` [src/SessionStore.ts:274-289](). |
| **Pi** | `~/.pi/sessions/<encoded-cwd>/<ISO-date>_<id>.jsonl` | Rewrites `cwd` in `session` type entries [src/SessionStore.ts:366-384](). |

### Session Persistence Architecture

This diagram bridges system storage requirements (Natural Language Space / Storage concepts) to code entities (`src/AgentProvider.ts`, `src/SessionStore.ts`, and `src/resumePrecheck.ts`).

```mermaid
classDiagram
    class AgentProvider {
        +name: string
        +sessionStorage: AgentSessionStorage
    }
    class AgentSessionStorage {
        <<interface>>
        +existsOnHost(hostRepoDir, id)
        +findByIdOnHost(id)
        +hostSessionFilePath(hostRepoDir, id)
    }
    class SessionStore {
        <<module>>
        +transferClaudeSession(jsonl, from, to)
        +transferCodexSession(jsonl, from, to)
        +transferPiSession(jsonl, from, to)
        +encodeProjectPath(cwd)
    }
    class ResumePrecheck {
        +assertResumeSessionExists(params)
    }

    AgentProvider "1" *-- "0..1" AgentSessionStorage : "owns"
    AgentSessionStorage ..> SessionStore : "uses path encoding"
    ResumePrecheck ..> AgentSessionStorage : "calls findByIdOnHost / existsOnHost"
```

Sources: [src/AgentProvider.ts:51-66](), [src/SessionStore.ts:49-53](), [src/resumePrecheck.ts:39-76]()

## Limitations and Constraints

### Filesystem Requirement
Per ADR 0016, resumability is supported only for agents whose session record is **filesystem-backed** (e.g., JSONL files). Agents that store state exclusively in private databases (like OpenCode's SQLite store) do not support resume or fork in Sandcastle because reaching into undocumented database schemas is fragile [docs/adr/0016-resume-requires-filesystem-backed-sessions.md:1-13]().

### Fork Isolation
`RunResult.fork()` isolates the **session only**. It does not automatically isolate the branch or the sandbox. If performing a concurrent fan-out (e.g., using `Promise.all`), the caller must provide a distinct `branch` via `branchStrategy` for each fork to avoid git index collisions and data races [docs/adr/0018-fork-is-session-only.md:1-3](). Concurrent forks on `head` or `merge-to-head` strategies are inherently unsafe as they share a working directory [docs/adr/0018-fork-is-session-only.md:1-5]().

Sources: [docs/adr/0016-resume-requires-filesystem-backed-sessions.md:1-13](), [docs/adr/0018-fork-is-session-only.md:1-13]()

---

# Page: Orchestration Engine

# Orchestration Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Orchestrator.test.ts](src/Orchestrator.test.ts)
- [src/Orchestrator.ts](src/Orchestrator.ts)
- [src/SandboxFactory.test.ts](src/SandboxFactory.test.ts)
- [src/SandboxFactory.ts](src/SandboxFactory.ts)
- [src/SandboxLifecycle.test.ts](src/SandboxLifecycle.test.ts)
- [src/SandboxLifecycle.ts](src/SandboxLifecycle.ts)

</details>



The **Orchestration Engine** is the core driver of Sandcastle. It manages the lifecycle of a sandbox, coordinates the interaction with the AI agent, and ensures that changes made within the isolated environment are safely reconciled back to the host repository.

This engine is built on three primary pillars:
1. **The Iteration Loop**: The recursive process of prompting the agent and parsing its streaming output (`src/Orchestrator.ts`) [src/Orchestrator.ts:1-695]().
2. **Sandbox Lifecycle**: The setup and teardown logic that prepares the environment and handles git state (`src/SandboxLifecycle.ts`) [src/SandboxLifecycle.ts:1-300]().
3. **Workspace Management**: The filesystem strategy used to provide the agent with an isolated yet linked copy of the repository via git worktrees (`src/WorktreeManager.ts`) [src/SandboxFactory.ts:14-14]().

### System Architecture Overview

The following diagram illustrates how the high-level orchestration concepts map to specific code entities and how they interact during a run.

**Orchestration Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Host Space (Effect Environment)"
        ORCH["orchestrate() src/Orchestrator.ts"]
        LIFECYCLE["withSandboxLifecycle() src/SandboxLifecycle.ts"]
        WT_MGR["WorktreeManager src/WorktreeManager.ts"]
        DISPLAY["Display src/Display.ts"]
    end

    subgraph "Sandbox Space (Container/Worktree)"
        AGENT["AgentProvider src/AgentProvider.ts"]
        SB_EXEC["SandboxService.exec() src/SandboxFactory.ts"]
        GIT["Git Process"]
    end

    ORCH -->|"1. Setup"| LIFECYCLE
    LIFECYCLE -->|"2. Create"| WT_MGR
    ORCH -->|"3. Loop"| SB_EXEC
    SB_EXEC -->|"4. Stream Line"| AGENT
    AGENT -->|"5. Parsed Events"| ORCH
    ORCH -->|"6. Log"| DISPLAY
    LIFECYCLE -->|"7. Reconcile"| GIT
```
Sources: [src/Orchestrator.ts:1-695](), [src/SandboxLifecycle.ts:1-300](), [src/SandboxFactory.ts:41-63]()

---

### [Orchestrator: The Iteration Loop](#4.1)

The `orchestrate` function in [src/Orchestrator.ts]() is the entry point for the agent's execution loop. It is responsible for invoking the agent via the provider's print command, parsing its streaming output in real-time, and detecting completion signals.

**Key Responsibilities:**
* **Prompt Preprocessing**: Evaluates shell expressions (e.g., `` !`cat file.txt` ``) within the sandbox environment before sending the final prompt to the agent [src/Orchestrator.ts:4-4]().
* **Stream Parsing**: Uses `provider.parseStreamLine` to extract text, results, tool calls, usage, and session IDs from the agent's stdout.
* **Idle Monitoring**: Implements a configurable idle timeout that fails the run with an `AgentIdleTimeoutError` if the agent stops producing output, while providing periodic warnings [src/Orchestrator.ts:7-7](), [src/Orchestrator.ts:106-117]().
* **Completion Grace Window**: Uses a completion timeout to allow the agent process to finish cleanly after a completion signal is detected in the stream buffer [src/Orchestrator.ts:58-61](), [src/Orchestrator.ts:119-131]().
* **Session Management**: Handles session ID extraction and persistence.

For a deep dive into the streaming logic, `parseStreamJsonLine`, `TextDeltaBuffer`, tool call allowlists, and error types, see **[Orchestrator: The Iteration Loop](#4.1)**.

Sources: [src/Orchestrator.ts:1-695]()

---

### [Sandbox Lifecycle](#4.2)

The `withSandboxLifecycle` function in [src/SandboxLifecycle.ts]() manages the setup and teardown phases of sandbox execution. It ensures the environment is authenticated, hooks are run, and git history remains clean.

**Execution Flow:**
1. **Identity Propagation**: Reads the host's `user.name` and `user.email` and configures them inside the sandbox so commits are attributed correctly.
2. **Dubious Ownership Fix**: Automatically sets `safe.directory` in the sandbox to allow git operations on bind-mounted volumes where UIDs may mismatch.
3. **Environment Readiness**: Executes `onSandboxReady` hooks (both host-side and sandbox-side) with configurable timeouts and `AbortSignal` propagation [src/SandboxLifecycle.ts:30-48](), [src/SandboxLifecycle.ts:169-176]().
4. **Commit Reconciliation**: After the agent finishes, it identifies new commits relative to the `baseHead` and reconciles them back to the target branch.

For details on path translation, transient exec retries, branch strategies, and preserved worktrees, see **[Sandbox Lifecycle](#4.2)**.

Sources: [src/SandboxLifecycle.ts:1-300]()

---

### [Workspace Manager](#4.3)

Sandcastle uses `git worktree` via [src/WorktreeManager.ts]() (exposed through `SandboxFactory`) to provide isolation. Unlike a simple file copy, a worktree allows the agent to have its own branch and HEAD while sharing the same underlying `.git` database as the host.

**Workspace Strategy and Code Entities**
```mermaid
graph LR
    subgraph "Host Space"
        DOT_GIT[".git/ Repository Database"]
        WT_MGR["WorktreeManager src/WorktreeManager.ts"]
    end

    subgraph "Filesystem Worktrees [.sandcastle/worktrees/]"
        WT_A["Host Worktree Path src/SandboxFactory.ts"]
    end

    subgraph "Sandbox Space"
        CONTAINER["SANDBOX_REPO_DIR src/SandboxFactory.ts"]
    end

    WT_MGR -.->|"git worktree add"| WT_A
    DOT_GIT -.->|"Shared DB"| WT_A
    WT_A -->|"Bind-Mount / Copy"| CONTAINER
```
Sources: [src/SandboxFactory.ts:14-14](), [src/SandboxFactory.ts:131-138]()

**Key Features:**
* **Path Management**: Creates worktrees inside `.sandcastle/worktrees/` to avoid polluting the main source tree.
* **Branch Naming**: Automatically generates unique branch names using timestamps and sanitization helpers to prevent collisions during concurrent runs.
* **Stale Pruning**: Provides `pruneStale` to remove worktree metadata and directories for sessions that didn't exit cleanly.
* **Refresh Logic**: Supports fetching and performing fast-forward merges during worktree creation to ensure the agent starts from the latest upstream state.

For details on directory layout, collision detection, Windows path handling, and `baseBranch` support, see **[Workspace Manager](#4.3)**.

Sources: [src/SandboxFactory.ts:1-202](), [src/SandboxLifecycle.ts:1-300]()

---

# Page: Orchestrator: The Iteration Loop

# Orchestrator: The Iteration Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sandcastle/agent-workflows/implement/prompt.md](.sandcastle/agent-workflows/implement/prompt.md)
- [docs/adr/0019-completion-timeout-for-hanging-process.md](docs/adr/0019-completion-timeout-for-hanging-process.md)
- [plans/pi-session-samples/README.md](plans/pi-session-samples/README.md)
- [plans/pi-session-samples/resumed-session.jsonl](plans/pi-session-samples/resumed-session.jsonl)
- [plans/pi-session-samples/stream-stdout.jsonl](plans/pi-session-samples/stream-stdout.jsonl)
- [src/Orchestrator.test.ts](src/Orchestrator.test.ts)
- [src/Orchestrator.ts](src/Orchestrator.ts)
- [src/raceAbortSignal.ts](src/raceAbortSignal.ts)

</details>



The Orchestrator is the central engine of Sandcastle, responsible for driving the agent through a series of discrete iterations. It manages the lifecycle of each step: from preprocessing the prompt and invoking the agent within a sandbox, to parsing real-time streams, managing idle timeouts, detecting completion signals, tracking token usage and context windows, and handling user aborts.

## The `orchestrate` function and Per-Iteration Pipeline

The `orchestrate` function is the primary entry point for the iteration loop [src/Orchestrator.ts:241-250](). It coordinates the interaction between the `SandboxFactory`, the `Display` service, and the `SandboxLifecycle` wrapper [src/Orchestrator.ts:11-14]().

Each iteration follows a strict sequence of operations:
1. **Prompt Preprocessing**: The raw prompt is passed through `preprocessPrompt` [src/PromptPreprocessor.ts:13-25]() to evaluate any sandbox-side shell expressions (e.g., `!cat file.txt`) inside the sandbox environment [src/Orchestrator.ts:311-315]().
2. **Agent Invocation**: The orchestrator calls `invokeAgent` [src/Orchestrator.ts:25-46](), which executes the agent provider's print command inside the sandbox using `sandbox.exec` [src/Orchestrator.ts:170-185]().
3. **Stream Parsing**: As the agent runs, its output is parsed line-by-line via `provider.parseStreamLine` [src/AgentProvider.ts:23-50]().
4. **Signal Detection**: The orchestrator scans the agent's output for one or more `completionSignals` (defaulting to `<promise>COMPLETE</promise>`) [src/Orchestrator.ts:177-185]().
5. **Commit Tracking**: At the end of an iteration, `withSandboxLifecycle` reconciles any git commits made by the agent back to the host repository [src/SandboxLifecycle.ts:1-120]().

### Data Flow: Orchestration Loop

**Orchestration Execution Flow**
```mermaid
graph TD
    subgraph "Host Space"
        ORCH["orchestrate() [src/Orchestrator.ts]"]
        DISP["Display Service [src/Display.ts]"]
        LIFE["withSandboxLifecycle [src/SandboxLifecycle.ts]"]
    end

    subgraph "Sandbox Space"
        PRE["preprocessPrompt [src/PromptPreprocessor.ts]"]
        AGENT["Agent CLI (e.g. claude, pi)"]
        GIT["Git Worktree"]
    end

    ORCH --> LIFE
    LIFE --> PRE
    PRE --> AGENT
    AGENT -- "stream-json / events" --> ORCH
    ORCH -- "update status" --> DISP
    AGENT -- "git commit" --> GIT
    GIT -- "reconcile" --> LIFE
```
Sources: [src/Orchestrator.ts:11-46](), [src/Orchestrator.ts:241-380](), [src/SandboxLifecycle.ts:1-120](), [src/PromptPreprocessor.ts:13-25]()

---

## Agent Invocation and Stream Parsing

The `invokeAgent` function wraps the execution of the agent [src/Orchestrator.ts:25-46](). It uses the `AgentProvider` to construct the specific command-line arguments needed for streaming output [src/AgentProvider.ts:23-60]().

### `parseStreamJsonLine` and `ParsedStreamEvent`

Agent providers like `claudeCode` and `pi` use line parsers to convert raw output into structured `ParsedStreamEvent` objects [src/AgentProvider.ts:23-55]().

| Event Type | Description |
| :--- | :--- |
| `text` | Raw thought process or response text from the assistant [src/AgentProvider.ts:47-47](). |
| `tool_call` | A request to execute a specific tool (e.g., Bash, WebSearch) [src/AgentProvider.ts:49-49](). |
| `result` | The final result of the agent's turn [src/AgentProvider.ts:48-48](). |
| `session_id` | An identifier for persisting and resuming the agent's state [src/AgentProvider.ts:50-50](). |
| `usage` | Token usage data for the iteration [src/AgentProvider.ts:51-51](). |

### Tool Call Allowlist (`TOOL_ARG_FIELDS`)

To filter and display relevant tool usage in the logs, Sandcastle uses a mapping of tool names to their primary argument fields [src/AgentProvider.ts:32-37]().

| Tool Name | Displayed Argument Field |
| :--- | :--- |
| `Bash` | `command` |
| `WebSearch` | `query` |
| `WebFetch` | `url` |
| `Agent` | `description` |

Sources: [src/AgentProvider.ts:23-103](), [src/Orchestrator.ts:25-46]()

---

## Streaming Optimization: `TextDeltaBuffer`

To provide a smooth UI experience, Sandcastle uses `TextDeltaBuffer` to group small streaming text chunks into readable segments before sending them to the `Display` service [src/TextDeltaBuffer.ts:18-30]().

**Entity Mapping: Text Streaming**
```mermaid
graph LR
    subgraph "Code Entity Space"
        TDB["TextDeltaBuffer [src/TextDeltaBuffer.ts]"]
        ORCH_ONTEXT["onText callback [src/Orchestrator.ts]"]
        DISP_LOG["Display.log [src/Display.ts]"]
    end

    subgraph "Natural Language Space"
        CHUNK["Streaming Delta"]
        SENTENCE["Sentence Boundary"]
        FLUSH["UI Update"]
    end

    CHUNK -- "write()" --> TDB
    TDB -- "triggers" --> SENTENCE
    SENTENCE -- "onFlush" --> ORCH_ONTEXT
    ORCH_ONTEXT -- "severity: info" --> DISP_LOG
    DISP_LOG -- "renders" --> FLUSH
```

The buffer flushes when it encounters a newline, a sentence boundary (`. `, `! `, `? ` at the end of the buffer), exceeds 80 characters, or after a 50ms debounce [src/TextDeltaBuffer.ts:53-58](), [src/TextDeltaBuffer.ts:1-2](), [src/TextDeltaBuffer.ts:7-7]().

Sources: [src/TextDeltaBuffer.ts:1-73](), [src/Orchestrator.ts:320-324]()

---

## Token Usage and Context Window

During agent execution, the orchestrator tracks token usage per iteration through `IterationUsage` structures [src/AgentProvider.ts:14-21]() and monitors context window bounds via `ContextWindow` helpers [src/ContextWindow.ts:1-30](). `buildContextWindowLines` inspects accumulated tokens and model limits to format status indicators for the display layer [src/ContextWindow.ts:10-41]().

Sources: [src/AgentProvider.ts:14-21](), [src/ContextWindow.ts:1-41]()

---

## Timeout, Warning System, and Completion Grace Window

The orchestrator manages process execution, inactivity timeouts, and completion grace windows using `Effect.raceFirst` [src/Orchestrator.ts:208-215]().

### Idle Timeout and Warnings
The `idleTimeoutMs` monitors the time since the *last* output from the agent [src/Orchestrator.ts:106-116]().
* **Reset**: The timer resets every time a new line is received from the sandbox [src/Orchestrator.ts:138-149](), [src/Orchestrator.ts:186-190]().
* **Warning**: An `onIdleWarning` is triggered every 60 seconds of inactivity via `IDLE_WARNING_INTERVAL_MS` [src/Orchestrator.ts:23-23](), [src/Orchestrator.ts:103-115]().
* **Failure**: If no output is received for `idleTimeoutMs`, the iteration fails with an `AgentIdleTimeoutError` [src/Orchestrator.ts:135-145]().

### Completion Grace Window (`completionTimeoutSeconds`)
If an agent emits a completion signal but the process hangs (e.g., due to a leaked subprocess or open stdout handle), Sandcastle enters a grace window [docs/adr/0019-completion-timeout-for-hanging-process.md:3-3]().
* **Detection**: Once a `completionSignal` is seen in `accumulatedOutput`, `completionDetected` becomes true [src/Orchestrator.ts:84-85]().
* **Switch**: The timer switches from the "Pre-signal idle window" (failure on expiry) to the "Post-signal grace window" (success on expiry) [src/Orchestrator.ts:119-131]().
* **Resolution**: If `completionTimeoutMs` expires, the iteration completes successfully with the buffered output [src/Orchestrator.ts:122-130]().

### Timeout Architecture Mapping

**Timeout and Grace Window State Machine**
```mermaid
graph TD
    subgraph "Code Entity Space"
        INVOKE["invokeAgent [src/Orchestrator.ts]"]
        RESET["resetTimer [src/Orchestrator.ts]"]
        DEFER_TO["timeoutSignal (AgentIdleTimeoutError)"]
        DEFER_CO["completionTimeoutDeferred"]
    end

    subgraph "Natural Language Space"
        IDLE["Agent Idle Period"]
        SIGNAL["Completion Signal Detected"]
        GRACE["Post-Signal Grace Window"]
        SUCCESS["Force-Complete Success"]
    end

    INVOKE --> RESET
    RESET -- "pre-signal" --> IDLE
    IDLE -- "expires" --> DEFER_TO
    IDLE -- "line received" --> RESET
    IDLE -- "signal matched" --> SIGNAL
    SIGNAL --> GRACE
    GRACE -- "expires" --> DEFER_CO
    DEFER_CO --> SUCCESS
```
Sources: [src/Orchestrator.ts:25-149](), [docs/adr/0019-completion-timeout-for-hanging-process.md:1-16]()

---

## Abort Handling

The orchestrator integrates with standard `AbortSignal` instances using `raceAbortSignal` and local deferred synchronization [src/raceAbortSignal.ts:18-47](). If an abort signal is triggered during an iteration, `abortDeferred` resolves with the abort reason, safely cleaning up event listeners via `Effect.ensuring` and propagating the cancellation across fiber boundaries [src/Orchestrator.ts:151-166](), [src/raceAbortSignal.ts:35-45]().

Sources: [src/Orchestrator.ts:151-166](), [src/raceAbortSignal.ts:1-47]()

---

## Error Types and Token Usage

### Error Types
* **`AgentError`**: Thrown when the agent provider's process exits with a non-zero code [src/Orchestrator.ts:6-6](). It attempts to capture error details from stderr, then the parsed result text, then the raw stdout tail [src/Orchestrator.ts:50-52]().
* **`AgentIdleTimeoutError`**: Thrown when the agent becomes unresponsive before a completion signal [src/Orchestrator.ts:7-7]().
* **`SessionCaptureError`**: Thrown if the orchestrator fails to persist the agent's session state [src/Orchestrator.ts:8-8]().

### Token Usage Tracking
At the end of each iteration, token usage is collected from the parsed stream events [src/Orchestrator.ts:51-52](). This data is aggregated in `IterationUsage` which includes `input`, `output`, and `total` token counts [src/AgentProvider.ts:14-21]().

Sources: [src/Orchestrator.ts:6-52](), [src/AgentProvider.ts:14-21]()

---

# Page: Sandbox Lifecycle

# Sandbox Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/reject-failed-ready-hooks.md](.changeset/reject-failed-ready-hooks.md)
- [scripts/lint-ratchet-raw-git.test.ts](scripts/lint-ratchet-raw-git.test.ts)
- [scripts/lint-ratchet-raw-git.ts](scripts/lint-ratchet-raw-git.ts)
- [src/SandboxFactory.test.ts](src/SandboxFactory.test.ts)
- [src/SandboxFactory.ts](src/SandboxFactory.ts)
- [src/SandboxLifecycle.test.ts](src/SandboxLifecycle.test.ts)
- [src/SandboxLifecycle.ts](src/SandboxLifecycle.ts)
- [src/hostGit.ts](src/hostGit.ts)
- [src/lifecycleHostGit.ts](src/lifecycleHostGit.ts)
- [src/sandboxSetup.ts](src/sandboxSetup.ts)
- [tests/sandboxReadyHookFailure.test.ts](tests/sandboxReadyHookFailure.test.ts)

</details>



## Purpose and Scope

This page details the sandbox lifecycle subsystem implemented in `src/SandboxLifecycle.ts`, `src/sandboxSetup.ts`, `src/lifecycleHostGit.ts`, and managed via `SandboxFactory` and `SandboxConfig` in `src/SandboxFactory.ts`. It covers the end-to-end initialization sequence—including Git identity propagation, `safe.directory` configuration, branch discovery, ready hooks (and failure handling), and base head recording—transient execution retries, commit reconciliation strategies (temp-branch vs. explicit-branch modes), merge-back logic with automatic abort safety, host-side git mount protection via `hostGit.ts`, and the handling of preserved worktrees when uncommitted changes or failures occur.

Sources: [src/SandboxLifecycle.ts:1-122](), [src/SandboxFactory.ts:38-166](), [src/sandboxSetup.ts:1-147](), [src/lifecycleHostGit.ts:1-105]()

---

## Overview of `withSandboxLifecycle` and `SandboxFactory`

The `withSandboxLifecycle` function is a higher-order Effect orchestrating the initialization, execution, and reconciliation phases of a sandbox session. It works in tandem with `SandboxFactory`, an Effect Context Tag that provides sandboxed execution wrappers (`SandboxService`) to downstream workflows [src/SandboxFactory.ts:41-166](), [src/SandboxLifecycle.ts:1-122]().

### Lifecycle Flow and Architecture

**Sandbox Lifecycle Sequence and Code Mapping**
```mermaid
sequenceDiagram
    participant H as "HostSystem"
    participant SF as "SandboxFactory"
    participant WSL as "withSandboxLifecycle"
    participant S as "SandboxService"
    participant W as "WorkEffect"

    H->>SF: "withSandbox(makeEffect)"
    SF->>WSL: "Initialize Sandbox Context"
    WSL->>S: "setUpSandboxGit(safe.directory, user.name/email)"
    WSL->>S: "Run sandbox-side onSandboxReady hooks"
    WSL->>H: "Record baseHead (git rev-parse HEAD)"
    WSL->>W: "Execute work(ctx)"
    W-->>WSL: "Return Value A"
    WSL->>WSL: "applyToHost() (Sync Out if Isolated)"
    alt "Temp Branch Mode"
        WSL->>H: "mergeTempBranch() / git merge"
    else "Explicit Branch Mode"
        WSL->>H: "Record baseHead..HEAD commits"
    end
    WSL-->>SF: "Return SandboxLifecycleResult"
```

Sources: [src/SandboxFactory.ts:154-166](), [src/SandboxLifecycle.ts:1-122]()

---

## Initialization Sequence

Before any agent work begins, `withSandboxLifecycle` and `setUpSandboxGit` execute a robust setup sequence inside the container or worktree environment [src/sandboxSetup.ts:105-147]():

1. **Safe Directory Configuration**: Executes `git config --global --add safe.directory` inside the sandbox to prevent Git "dubious ownership" errors on bind-mounted worktrees owned by different host/container UIDs [src/sandboxSetup.ts:117-123]().
2. **Git Identity Propagation**: Reads the host user's name and email via `readHostIdentity` [src/lifecycleHostGit.ts:35-46]() and applies them via `git config --global` inside the sandbox so commits are correctly attributed [src/sandboxSetup.ts:125-138]().
3. **Branch Discovery**: Determines the active branch via `git rev-parse --abbrev-ref HEAD` inside the worktree directory [src/sandboxSetup.ts:140-146]().
4. **`onSandboxReady` Hooks**: Sequentially executes configured sandbox-grade and host-grade setup hooks. As of recent updates, if an `onSandboxReady` hook exits with a non-zero status, the initialization fails, cleans up, and immediately closes the sandbox to avoid leaving the agent in a broken environment [src/SandboxLifecycle.ts:160-177](), [tests/sandboxReadyHookFailure.test.ts:36-51]().
5. **Base Head Recording**: Records the commit SHA of the current `HEAD` from the repository as `baseHead`, establishing the baseline for commit reconciliation [src/SandboxLifecycle.ts:95-99]().

Sources: [src/sandboxSetup.ts:105-147](), [src/lifecycleHostGit.ts:35-46](), [tests/sandboxReadyHookFailure.test.ts:36-51]()

---

## Transient Exec Retries and Git Setup

Under heavy container initialization load, setup commands may experience transient race conditions (such as overlayfs lag or process termination). Sandcastle handles these via automated retries on specific exit codes [src/sandboxSetup.ts:18-34]():

* **Transient Exit Codes**: `isTransientExecError` identifies exit code `126` (command found but not executable / exec failed) and `137` (process killed / `128 + SIGKILL`) as transient conditions worthy of retry [src/sandboxSetup.ts:28-34]().
* **Retry Schedule**: `execOkWithGitTimeout` wraps setup commands with per-command timeouts and retries up to `GIT_SETUP_MAX_RETRIES` (`2` times) with a `GIT_SETUP_RETRY_DELAY_MS` (`250ms`) interval [src/sandboxSetup.ts:18-20](), [src/sandboxSetup.ts:70-92]().

**Code Entity Mapping: Transient Exec Retries**
```mermaid
graph TD
    EXEC["sandbox.exec(command)"] --> CHECK["execOkWithGitTimeout"]
    CHECK -->|Exit Code != 0| FILTER["isTransientExecError"]
    FILTER -->|Codes 126 or 137| RETRY["Effect.retry (times: 2, delay: 250ms)"]
    FILTER -->|Other Error| FAIL["Fail with ExecError / Timeout"]
    RETRY -->|Success| SUCCESS["ExecResult"]
    RETRY -->|Exhausted| FAIL
```

Sources: [src/sandboxSetup.ts:18-92]()

---

## Commit Reconciliation and Execution Modes

Sandcastle operates in two distinct reconciliation modes depending on whether an explicit branch option is supplied [src/lifecycleHostGit.ts:23-32]().

### 1. Temp-Branch Mode (Default)
When no explicit branch is provided:
* The host's current branch is resolved via `readHostCurrentBranch` [src/lifecycleHostGit.ts:23-32]().
* Upon work completion, the sandbox worktree is detached (`git checkout --detach`) [src/lifecycleHostGit.ts:178-185]().
* Changes are merged back into the host branch using `mergeToHost` [src/lifecycleHostGit.ts:66-105]() via `hostGit` [src/hostGit.ts:158-163]().
* If a merge conflict or failure occurs, any active `MERGE_HEAD` is aborted (`git merge --abort`) to leave the host pristine, and a `SyncError` with retry instructions is raised [src/lifecycleHostGit.ts:74-103]().
* The temporary branch is deleted upon success [src/lifecycleHostGit.ts:168-203]().

### 2. Explicit-Branch Mode
When an explicit `branch` is provided:
* Changes remain on the target branch.
* Reconciliation records the array of new commit SHAs created between `baseHead` and final `HEAD` (`baseHead..HEAD`).

Sources: [src/lifecycleHostGit.ts:23-105](), [src/lifecycleHostGit.ts:168-203](), [src/hostGit.ts:158-163]()

---

## Hook Execution and Timeouts

Lifecycle hooks are governed by strict timeouts and cooperative cancellation signals [src/SandboxLifecycle.ts:30-48](), [src/sandboxSetup.ts:150-178]():

* **Host Hooks**: Executed via `runHostHooks` using `execHostShell` with an optional `AbortSignal` for graceful cancellation [src/SandboxLifecycle.ts:55-67](), [src/sandboxSetup.ts:150-178]().
* **Sandbox Hooks**: Executed via `sandbox.exec`, supporting optional `sudo` execution and custom per-hook timeout limits [src/SandboxLifecycle.ts:41-47]().

Sources: [src/SandboxLifecycle.ts:30-67](), [src/sandboxSetup.ts:150-178]()

---

## Path Translation, Syncing, and Git Mount Protection

Bind-mount and isolated providers require distinct strategies for handling workspace paths and securing host-side operations [src/SandboxFactory.ts:134-146](), [src/hostGit.ts:1-28]().

* **Sync-Out (`applyToHost`)**: For isolated providers (e.g. Docker, Podman, or remote backends), `applyToHost()` synchronizes container changes back to the host worktree prior to commit collection [src/SandboxLifecycle.ts:77-83](), [src/SandboxLifecycle.ts:188-204]().
* **Git Mount Protection (`hostGit`)**: Because bind-mount sandbox providers share the host repository's `.git` structure with the agent container, a malicious agent could write repository configuration or custom hooks to exploit host-side Git commands. All host-side git calls go through `hostGit` (`src/hostGit.ts`), which validates `.git` pointer files, pins working directories with `GIT_DIR` and `GIT_COMMON_DIR`, and overrides config keys that execute external programs [src/hostGit.ts:1-28]().

**Code Entity Mapping: Host Git Hardening**
```mermaid
graph TD
    CALL["hostGit(args, cwd)"] --> PINS["resolveGitDirPins(cwd)"]
    PINS --> TRUST["withTrustedPrograms(env)"]
    TRUST --> CHECK["spawnGit(config --list)"]
    CHECK --> OVERRIDES["hardeningOverrides(config)"]
    OVERRIDES --> SPAWN["spawnGit(args with GIT_CONFIG_*)"]
```

Sources: [src/SandboxLifecycle.ts:77-83](), [src/hostGit.ts:1-155]()

---

## Preserved Worktrees

When uncommitted changes, validation failures, or merge conflicts prevent clean removal or reconciliation, Sandcastle preserves worktrees on disk rather than deleting them automatically [src/SandboxFactory.ts:148-152]().

* **`WithSandboxResult`**: Wraps the execution return value along with an optional `preservedWorktreePath` pointing to the retained worktree directory for manual inspection [src/SandboxFactory.ts:148-152]().

Sources: [src/SandboxFactory.ts:148-152]()

---

## Key Functions and Types

* `withSandboxLifecycle`: Main lifecycle orchestration Effect [src/SandboxLifecycle.ts:178-182]().
* `SandboxFactory`: Context tag providing `withSandbox` scoped execution [src/SandboxFactory.ts:154-166]().
* `SandboxService`: Interface wrapping `exec`, `copyIn`, and `copyFileOut` primitives [src/SandboxFactory.ts:41-63]().
* `SandboxLifecycleOptions`: Configuration interface specifying host directories, hooks, branch strategy, signals, and timeouts [src/SandboxLifecycle.ts:69-93]().
* `setUpSandboxGit`: Prepares Git configuration and discovers active branch inside the sandbox [src/sandboxSetup.ts:108-147]().
* `mergeTempBranch`: Reconciles temporary branches with host repositories via safe merge operations [src/lifecycleHostGit.ts:168-187]().

Sources: [src/SandboxLifecycle.ts:69-93](), [src/SandboxFactory.ts:41-166](), [src/sandboxSetup.ts:108-147](), [src/lifecycleHostGit.ts:168-187]()

---

# Page: Workspace Manager

# Workspace Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0003-reuse-worktree-by-default.md](docs/adr/0003-reuse-worktree-by-default.md)
- [src/CopyToWorktree.test.ts](src/CopyToWorktree.test.ts)
- [src/CopyToWorktree.ts](src/CopyToWorktree.ts)
- [src/WorktreeManager.test.ts](src/WorktreeManager.test.ts)
- [src/WorktreeManager.ts](src/WorktreeManager.ts)
- [src/syncIn.test.ts](src/syncIn.test.ts)
- [src/syncIn.ts](src/syncIn.ts)
- [src/syncOut.test.ts](src/syncOut.test.ts)
- [src/syncOut.ts](src/syncOut.ts)

</details>



## Purpose and Scope

The Workspace Manager (`src/WorktreeManager.ts`) handles isolated Git environments using the `git worktree` mechanism [src/WorktreeManager.ts:1-5](). It ensures that every Sandcastle agent execution runs in a dedicated directory with a clean or safely-managed branch, preventing file system collisions and enabling concurrent execution inside the host repository. Additionally, `src/CopyToWorktree.ts` provides optimized copy-on-write file seeding into worktrees [src/CopyToWorktree.ts:103-110]().

Sources: [src/WorktreeManager.ts:1-5](), [src/CopyToWorktree.ts:103-110]()

## Directory Layout and Branch Naming

All worktrees managed by Sandcastle reside under the hidden configuration directory at `.sandcastle/worktrees/` [src/WorktreeManager.ts:141-145]().

### Branch Naming Conventions
Sandcastle uses a structured naming format for temporary branches to guarantee uniqueness and trace-ability:
*   **Format**: `sandcastle/<sanitized-name>/<YYYYMMDD-HHMMSS>-<random>` or `sandcastle/<YYYYMMDD-HHMMSS>-<random>` [src/WorktreeManager.ts:58-73]().
*   **Timestamp**: Formatted via `formatTimestamp` as `YYYYMMDD-HHMMSS` [src/WorktreeManager.ts:27-29]().
*   **Random Suffix**: A 3-byte (6 hex characters) entropy string generated by `randomBranchSuffix` prevents collisions between concurrent calls (such as fan-out execution via `RunResult.fork()`) within the same wall-clock second [src/WorktreeManager.ts:33-38](), [src/WorktreeManager.ts:66-73]().
*   **Sanitization**: User or agent-provided names are normalized to lowercase, mapping non-alphanumeric characters to hyphens via `sanitizeName` [src/WorktreeManager.ts:44-47]().

### Directory Naming
Worktree directory paths under `.sandcastle/worktrees/` mirror the branch naming convention while replacing path separators with hyphens to remain filesystem-compatible across platforms [src/WorktreeManager.ts:141-145]().

Sources: [src/WorktreeManager.ts:24-47](), [src/WorktreeManager.ts:58-73](), [src/WorktreeManager.ts:141-145]()

## Worktree Creation and Collision Detection

The `create` function initializes a new Git worktree [src/WorktreeManager.ts:231](). It enforces safety checks, guards against accidental collisions with user checkouts, and implements reuse policies defined in ADR 0003 [docs/adr/0003-reuse-worktree-by-default.md:1-20]().

### Collision and Reuse Logic
Before invoking Git, `create` inspects existing worktrees by parsing the output of `git worktree list --porcelain` via `listWorktrees` [src/WorktreeManager.ts:151-179](). 
*   **Clean Worktree**: If a worktree matching the requested branch exists and contains no uncommitted changes, Sandcastle reuses it, attempts a fast-forward refresh from `origin`, and logs the reuse [docs/adr/0003-reuse-worktree-by-default.md:17](), [src/WorktreeManager.ts:286-290]().
*   **Dirty Worktree**: If the worktree contains staged, unstaged, or untracked changes, it is reused with a warning emitted to inform the user that the agent starts with pre-existing state [docs/adr/0003-reuse-worktree-by-default.md:18]().
*   **External Collision**: If the target branch is checked out in the main working tree or an external worktree located outside `.sandcastle/worktrees/`, `create` throws a `WorktreeError` to prevent interference with user-managed checkouts [src/WorktreeManager.ts:293-300]().

### Base Branch Support
If an explicit `baseBranch` option is provided, Sandcastle forks the new branch from that specific reference (such as a commit SHA or parent branch) rather than the current repository `HEAD` [src/WorktreeManager.ts:314-321]().

Sources: [src/WorktreeManager.ts:151-179](), [src/WorktreeManager.ts:281-321](), [docs/adr/0003-reuse-worktree-by-default.md:1-20]()

### Diagram: Workspace Creation and Reuse Logic
```mermaid
graph TD
  Start["create"] --> EnsureDir["exists worktreesDir"]
  EnsureDir --> BranchCheck{"branch provided?"}
  
  BranchCheck -- "Yes" --> ListWT["listWorktrees"]
  ListWT --> Collision{"already checked out?"}
  Collision -- "Yes" --> Managed{"under worktreesDir?"}
  Managed -- "No" --> Fail["Throw WorktreeError"]
  Managed -- "Yes" --> DirtyCheck["hasUncommittedChanges"]
  DirtyCheck -- "Clean" --> Refresh["refreshFromRemote"]
  Refresh --> SuccessLog["Log Reuse & Return Path"]
  DirtyCheck -- "Dirty" --> WarnLog["Warn & Return Path"]
  
  Collision -- "No" --> GitAdd["git worktree add path branch"]
  
  BranchCheck -- "No" --> GenName["generateTempBranchName"]
  GenName --> BaseCheck{"baseBranch provided?"}
  BaseCheck -- "Yes" --> GitAddBase["git worktree add -b branch path baseBranch"]
  BaseCheck -- "No" --> GitAddHead["git worktree add -b branch path HEAD"]
  
  GitAdd --> Success["Return WorktreeInfo"]
  GitAddBase --> Success
  GitAddHead --> Success
```
Sources: [src/WorktreeManager.ts:151-321](), [docs/adr/0003-reuse-worktree-by-default.md:1-20]()

## Safe Refresh Logic (ff-only)

When reusing a clean worktree for a named branch, Sandcastle attempts to synchronize the local branch with `origin` without destructive updates [docs/adr/0003-reuse-worktree-by-default.md:22-28]().

*   **Fetch and Merge**: Executes `git fetch origin <branch>` followed by `git merge --ff-only` [docs/adr/0003-reuse-worktree-by-default.md:24]().
*   **Safety Guards**: The refresh is skipped if the worktree is dirty, if local commits have diverged from remote (preventing destruction of unpushed agent work), or if network fetch operations fail [docs/adr/0003-reuse-worktree-by-default.md:26](). Network failures are treated as non-fatal warnings [docs/adr/0003-reuse-worktree-by-default.md:26]().

Sources: [docs/adr/0003-reuse-worktree-by-default.md:22-28]()

## Copy to Worktree (`CopyToWorktree.ts`)

The `copyToWorktree` function efficiently seeds files and directories from the host repo root into a worktree before execution [src/CopyToWorktree.ts:110-115]().

*   **Copy-on-Write Optimization**: `getCopyOnWriteFlags` detects platform-specific capabilities (`-cR` on macOS for APFS `clonefile`, and `-R --reflink=auto` on Linux/other platforms) to perform zero-copy file cloning where supported [src/CopyToWorktree.ts:16-21]().
*   **Directory Merging**: Directories are copied by merging contents into existing target destinations rather than nesting directories (`cfg/cfg`), and missing parent paths are automatically created [src/CopyToWorktree.ts:125-131]().
*   **Fallback and Timeouts**: If copy-on-write fails, it falls back to a standard recursive copy (`cp -R`) [src/CopyToWorktree.ts:83-95](). Operations are bounded by `COPY_TO_WORKTREE_TIMEOUT_MS` (60 seconds) to prevent hangs [src/CopyToWorktree.ts:13-136]().

Sources: [src/CopyToWorktree.ts:16-145]()

## Worktree Lifecycle and Maintenance

Worktree management includes utility functions for inspection, status verification, and cleanup.

*   **`remove`**: Tears down a worktree by executing `git worktree remove --force` [src/WorktreeManager.ts:385-394]().
*   **`hasUncommittedChanges`**: Evaluates worktree status by executing `git status --porcelain` to detect staged, unstaged, or untracked alterations [src/WorktreeManager.ts:371-377]().
*   **`getCurrentBranch`**: Determines the active branch name via `git rev-parse --abbrev-ref HEAD` [src/WorktreeManager.ts:76-81]().
*   **`pruneStale`**: Cleans up dead resources by executing `git worktree prune` and scanning `.sandcastle/worktrees/` to purge orphaned directories not tracked in active git metadata [src/WorktreeManager.ts:407-444]().

Sources: [src/WorktreeManager.ts:76-81](), [src/WorktreeManager.ts:371-377](), [src/WorktreeManager.ts:385-394](), [src/WorktreeManager.ts:407-444]()

### Diagram: Natural Language to Code Entity Mapping (Lifecycle)
```mermaid
graph LR
  subgraph "Natural Language Concepts"
    Clean["Cleanup stale worktrees"]
    NewEnv["Create isolated worktree"]
    Destroy["Remove worktree"]
    SafeName["Sanitize branch name"]
    CheckDirty["Detect uncommitted changes"]
    SyncRemote["Fast-forward merge from origin"]
  end

  subgraph "Code Entities (src/WorktreeManager.ts)"
    pruneStale["pruneStale"]
    create["create"]
    remove["remove"]
    sanitizeName["sanitizeName"]
    hasUncommittedChanges["hasUncommittedChanges"]
    refreshFromRemote["refreshFromRemote"]
  end

  Clean --> pruneStale
  NewEnv --> create
  Destroy --> remove
  SafeName --> sanitizeName
  CheckDirty --> hasUncommittedChanges
  SyncRemote --> refreshFromRemote
```
Sources: [src/WorktreeManager.ts:44](), [src/WorktreeManager.ts:76](), [src/WorktreeManager.ts:231](), [src/WorktreeManager.ts:371](), [src/WorktreeManager.ts:385](), [src/WorktreeManager.ts:407]()

## Cross-Platform Robustness and Execution Safety

### Windows Path Handling
Because `git worktree list --porcelain` reports paths with forward slashes on all platforms while `node:path.join` produces backslashes on Windows, `WorktreeManager` applies `normalizePath` to reconcile path separators before comparison [src/WorktreeManager.ts:96-103](). This ensures correct collision detection across operating systems [src/WorktreeManager.ts:112-118]().

### Git Configuration Locking Protection
To prevent race conditions with external processes contending for `.git/config.lock`, Sandcastle supplies `NO_CONFIG_LOCK_FLAGS` (`branch.autoSetupMerge=false` and `push.autoSetupRemote=false`) to all worktree creation commands [src/WorktreeManager.ts:17-22]().

### Machine-Stable CLI Output
All Git invocations executed via `execGit` force the `LC_ALL` environment variable to `"C"`. This guarantees English error messages for consistent stderr inspection across localized host environments [src/WorktreeManager.ts:49-55]().

### Timeouts
Git CLI operations are bounded by `WORKTREE_TIMEOUT_MS` (30 seconds) through `withTimeout` to prevent indefinite orchestration hangs [src/WorktreeManager.ts:6-9]().

Sources: [src/WorktreeManager.ts:6-22](), [src/WorktreeManager.ts:49-55](), [src/WorktreeManager.ts:96-118]()

### Diagram: Natural Language to Code Entity Mapping (Robustness & Safety)
```mermaid
graph LR
  subgraph "Natural Language Concepts"
    PathNorm["Normalize path separators for Windows"]
    ConfigLock["Disable auto-setup remote config locks"]
    LocaleForce["Force English LC_ALL locale"]
    TimeLimit["Enforce command execution timeout"]
  end

  subgraph "Code Entities (src/WorktreeManager.ts)"
    normalizePath["normalizePath"]
    NO_CONFIG_LOCK_FLAGS["NO_CONFIG_LOCK_FLAGS"]
    execGit["execGit"]
    withTimeout["withTimeout"]
  end

  PathNorm --> normalizePath
  ConfigLock --> NO_CONFIG_LOCK_FLAGS
  LocaleForce --> execGit
  TimeLimit --> withTimeout
```
Sources: [src/WorktreeManager.ts:6-22](), [src/WorktreeManager.ts:49-55](), [src/WorktreeManager.ts:96-103]()

---

# Page: Sandbox Infrastructure

# Sandbox Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DockerLifecycle.ts](src/DockerLifecycle.ts)
- [src/PodmanLifecycle.ts](src/PodmanLifecycle.ts)
- [src/SandboxProvider.ts](src/SandboxProvider.ts)
- [src/createClosingIfAbandoned.ts](src/createClosingIfAbandoned.ts)
- [src/mountUtils.test.ts](src/mountUtils.test.ts)
- [src/mountUtils.ts](src/mountUtils.ts)
- [src/sandboxes/docker.ts](src/sandboxes/docker.ts)
- [src/sandboxes/podman.test.ts](src/sandboxes/podman.test.ts)
- [src/sandboxes/podman.ts](src/sandboxes/podman.ts)
- [src/startSandbox.test.ts](src/startSandbox.test.ts)
- [src/startSandbox.ts](src/startSandbox.ts)

</details>



The sandbox infrastructure provides the execution environment for agents in Sandcastle. It abstracts underlying runtimes—such as Docker, Podman, Vercel, Daytona, E2B, Modal, and Sprites, as well as native host sandboxes like Bubblewrap (`bwrap`) and Seatbelt—into a unified `SandboxProvider` interface [src/SandboxProvider.ts:1-176](). This layer ensures that agents operate in isolation, protecting the host machine while allowing Sandcastle to manage file synchronization, command execution, and lifecycle cleanup.

For detailed documentation on specific subsystems, see the child pages:
- [SandboxProvider Abstraction](#5.1) — The `SandboxProvider` interface and variants (`BindMountSandboxProvider`, `IsolatedSandboxProvider`, native/no-sandbox), handle types, `ExecResult`, `InteractiveExecOptions`, `startSandbox`, `MountConfig`, and test providers.
- [Docker and Podman Providers](#5.2) — `src/sandboxes/docker.ts` and `podman.ts`: factory options, volume mount strategy, UID/GID matching, Windows path patching, `resolveGitVolumeMounts`, `DockerLifecycle`/`PodmanLifecycle`.
- [Remote Providers: Vercel, Daytona, E2B, Modal, Sprites](#5.3) — Isolated/remote sandbox providers: `vercel()`, `daytona()`, `e2b()`, `modal()`, `sprites()` — exec/file helpers, auth, peer-dependency model.
- [Sync-In and Sync-Out for Isolated Providers](#5.4) — Two-phase sync: `syncIn` (git bundle → copyIn → clone) and `syncOut` (committed/uncommitted/untracked extraction), save-then-apply pattern, `refs/sandcastle/sync-base`.
- [Native and No-Sandbox Providers](#5.5) — Host-level providers: `bwrap()` (Bubblewrap), `seatbelt()` (macOS sandbox-exec), preflight probes, containment guarantees, identity/toolchain mounts, `noSandbox()`.

---

## System Architecture

The sandbox layer bridges high-level orchestration logic with low-level container, VM, and host process runtimes. It categorizes execution environments into **Bind-Mount** (shared filesystem), **Isolated** (remote/no shared filesystem), **Native** (host container/sandbox process), and **No-Sandbox** (direct host execution) providers [src/SandboxProvider.ts:1-176]().

Diagram: "Sandbox Infrastructure Architecture Mapping"
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Sandbox Handle"]
    B["Provider Interface"]
    C["Isolated Environment"]
    D["Bind-Mount Environment"]
    E["Host/Native Execution"]
  end

  subgraph "Code Entity Space"
    A --- F["BindMountSandboxHandle / IsolatedSandboxHandle"]
    B --- G["SandboxProvider"]
    C --- H["createIsolatedSandboxProvider"]
    D --- I["createBindMountSandboxProvider"]
    E --- J["noSandbox / bwrap / seatbelt"]
    
    F --> K["src/SandboxProvider.ts"]
    G --> K
    H --> K
    I --> K
    J --> L["src/sandboxes/no-sandbox.ts"]
  end

  subgraph "Runtimes"
    M["docker() / podman()"]
    N["vercel() / daytona() / e2b()"]
    O["bwrap() / seatbelt() / noSandbox()"]
  end

  I -- "implemented by" --> M
  H -- "implemented by" --> N
  J -- "implemented by" --> O
```
**Sources:** [src/SandboxProvider.ts:1-176](), [src/startSandbox.ts:1-120]()

---

## SandboxProvider Abstraction

The `SandboxProvider` interface defines a pluggable contract for sandbox runtimes [src/SandboxProvider.ts:1-176](). Providers are split into primary variants based on filesystem sharing and containment strategy: `BindMountSandboxProvider`, `IsolatedSandboxProvider`, and `NoSandboxProvider` [src/SandboxProvider.ts:1-176]().

*   **`exec` Contract**: All providers must support line-by-line streaming via an `onLine` callback [src/SandboxProvider.ts:48-67](). This enables real-time logging and idle timeout enforcement. Buffered implementations that only yield output upon process exit do not satisfy this contract.
*   **Interactive Sessions**: Providers may optionally implement `interactiveExec` to support TTY-enabled sessions for interactive terminal workflows [src/SandboxProvider.ts:68-77]().
*   **Factory Helpers**: Utility functions like `createBindMountSandboxProvider` and `createIsolatedSandboxProvider` standardize provider construction and handle management [src/SandboxProvider.ts:1-176]().

For deep technical details, see [SandboxProvider Abstraction](#5.1).

**Sources:** [src/SandboxProvider.ts:1-176]()

---

## Provider Variants

### Docker and Podman Providers (Bind-Mount)
The `docker()` [src/sandboxes/docker.ts:143-146]() and `podman()` [src/sandboxes/podman.ts:158-161]() providers use local container runtimes. They mount a git worktree from the host directly into the container filesystem via `createBindMountSandboxProvider`.
*   **Mount Configuration**: Supports volume mounts, UID/GID mapping, SELinux volume labels (`z` / `Z`), resource limits (`--cpus`), and device passthrough [src/sandboxes/docker.ts:34-135](), [src/sandboxes/podman.ts:35-148](), [src/mountUtils.ts:8-130]().
*   **Lifecycle Management**: Handled via `DockerLifecycle` (`startContainer`, `removeContainer`, `buildImage`) [src/DockerLifecycle.ts:34-209]() and `PodmanLifecycle` [src/PodmanLifecycle.ts:1-68]().

For details, see [Docker and Podman Providers](#5.2).

**Sources:** [src/sandboxes/docker.ts:34-185](), [src/sandboxes/podman.ts:35-180](), [src/DockerLifecycle.ts:34-209](), [src/PodmanLifecycle.ts:1-68]()

### Remote Providers: Vercel, Daytona, E2B, Modal, Sprites (Isolated)
Isolated providers run in environments without host filesystem access (such as Firecracker microVMs or remote containers). 
*   Unlike bind-mount providers, isolated providers rely on explicit file transfer primitives (`copyIn` and `copyFileOut`) and two-phase sync (`syncIn` / `syncOut`) to manage repository state [src/SandboxProvider.ts:121-169]().

For details, see [Remote Providers: Vercel, Daytona, E2B, Modal, Sprites](#5.3) and [Sync-In and Sync-Out for Isolated Providers](#5.4).

**Sources:** [src/SandboxProvider.ts:121-169]()

### Native and No-Sandbox Providers
Host-level providers such as `bwrap()` (Bubblewrap on Linux/WSL2) and `seatbelt()` (macOS sandbox-exec) provide lightweight containerization directly on the host kernel. The `noSandbox()` provider bypasses containment entirely for direct execution.

For details, see [Native and No-Sandbox Providers](#5.5).

**Sources:** [src/startSandbox.ts:1-147]()

---

## Lifecycle, Synchronization, and Execution

The infrastructure manages container initialization, path translation, volume setup, and synchronization phases via `startSandbox` [src/startSandbox.ts:121-131]() and `createClosingIfAbandoned` [src/createClosingIfAbandoned.ts:1-29]().

Diagram: "Sandbox Initialization and Lifecycle Flow"
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant S as startSandbox
    participant P as SandboxProvider
    participant H as SandboxHandle

    O->>S: startSandbox(options)
    S->>P: create(options)
    P-->>S: H (BindMountSandboxHandle / IsolatedSandboxHandle)
    S-->>O: StartSandboxResult (handle, sandbox, worktreePath)
    O->>H: exec(command, options)
    H-->>O: ExecResult
    O->>H: close()
    H-->>P: cleanup complete
```
*   **Transient Retries and Timeouts**: Container initialization sequences enforce timeouts (e.g., `CONTAINER_START_TIMEOUT_MS = 120_000`) and handle abandoned background creations via `createClosingIfAbandoned` [src/startSandbox.ts:90-196](), [src/createClosingIfAbandoned.ts:1-29]().
*   **Test Providers**: For testing without container runtimes, Sandcastle provides `testIsolated` (`src/sandboxes/test-isolated.ts`) and test bind-mount providers utilizing local temporary directories [src/startSandbox.ts:156-200]().

For details, see [Sync-In and Sync-Out for Isolated Providers](#5.4) and [Sandbox Lifecycle](#4.2).

**Sources:** [src/startSandbox.ts:1-196](), [src/createClosingIfAbandoned.ts:1-29](), [src/SandboxProvider.ts:1-176]()

---

# Page: SandboxProvider Abstraction

# SandboxProvider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MountConfig.ts](src/MountConfig.ts)
- [src/createClosingIfAbandoned.ts](src/createClosingIfAbandoned.ts)
- [src/mountUtils.test.ts](src/mountUtils.test.ts)
- [src/mountUtils.ts](src/mountUtils.ts)
- [src/sandboxes/test-bind-mount.ts](src/sandboxes/test-bind-mount.ts)
- [src/sandboxes/test-shared.ts](src/sandboxes/test-shared.ts)
- [src/startSandbox.test.ts](src/startSandbox.test.ts)
- [src/startSandbox.ts](src/startSandbox.ts)
- [src/testSandbox.ts](src/testSandbox.ts)

</details>



The `SandboxProvider` abstraction defines the pluggable runtime layer that allows Sandcastle to execute tasks across diverse environments, ranging from local container runtimes (Docker, Podman) to remote isolated virtual machines (Vercel, Daytona) and local execution (`no-sandbox`). This page documents the core interfaces, handle types, execution contracts, startup orchestration, mount utilities, and test providers.

Sources: [src/SandboxProvider.ts:1-6](), [src/startSandbox.ts:77-85]()

## Core Interface and Factory Helpers

Sandcastle structures provider configurations and runtime handles around a discriminated union (`SandboxProvider`), where the `tag` property determines dispatch behavior. The pluggable provider types include `BindMountSandboxProvider`, `IsolatedSandboxProvider`, and `NoSandboxProvider`.

### Interface Definitions

- **`BindMountSandboxProvider`**: Represents providers that share the host filesystem or mount volumes directly into the container. Defined with the tag `"bind-mount"`. [src/SandboxProvider.ts:162-178]()
- **`IsolatedSandboxProvider`**: Represents providers without shared filesystems, requiring explicit file synchronization via `copyIn` and `copyFileOut`. Defined with the tag `"isolated"`.
- **`NoSandboxProvider`**: Represents direct host-level execution without containerization, utilizing the `"none"` tag.
- **Handles (`BindMountSandboxHandle`, `IsolatedSandboxHandle`, `NoSandboxHandle`)**: Runtime handles returned by `provider.create()`, exposing methods for command execution, file transfer, and teardown (`close()`). [src/SandboxProvider.ts:23-64](), [src/SandboxProvider.ts:101-141]()

### Factory Helpers
To enforce type safety and standardized property initialization, factory functions wrap raw provider configurations:
- `createBindMountSandboxProvider(config)`: Validates and constructs a bind-mount provider. [src/SandboxProvider.ts:209-219]()
- `createIsolatedSandboxProvider(config)`: Validates and constructs an isolated provider. [src/SandboxProvider.ts:224-234]()

**Diagram: Sandbox Provider Code Entities and Hierarchy**
```mermaid
classDiagram
    class "SandboxProvider" {
        <<union>>
        +string tag
        +string name
        +Record~string,string~ env
    }
    class "BindMountSandboxProvider" {
        +string tag: "bind-mount"
        +string name
        +Record~string,string~ env
        +string sandboxHomedir
        +create(options) Promise~BindMountSandboxHandle~
    }
    class "IsolatedSandboxProvider" {
        +string tag: "isolated"
        +string name
        +Record~string,string~ env
        +create(options) Promise~IsolatedSandboxHandle~
    }
    class "NoSandboxProvider" {
        +string tag: "none"
        +string name
        +Record~string,string~ env
        +create(options) Promise~NoSandboxHandle~
    }
    class "BindMountSandboxHandle" {
        +string worktreePath
        +exec(command, options) Promise~ExecResult~
        +interactiveExec(args, options) Promise
        +copyFileIn(host, sandbox) Promise
        +copyFileOut(sandbox, host) Promise
        +close() Promise
    }
    "SandboxProvider" <|-- "BindMountSandboxProvider" : implements
    "SandboxProvider" <|-- "IsolatedSandboxProvider" : implements
    "SandboxProvider" <|-- "NoSandboxProvider" : implements
    "BindMountSandboxProvider" --> "BindMountSandboxHandle" : creates
```
Sources: [src/SandboxProvider.ts:23-64](), [src/SandboxProvider.ts:101-141](), [src/SandboxProvider.ts:162-180]()

Sources: [src/SandboxProvider.ts:23-234]()

## The Execution and Streaming Contract

Sandbox handles implement a standardized `exec` contract along with optional interactive support and file operations.

### `ExecResult` and `InteractiveExecOptions`
- **`ExecResult`**: Contains `stdout` (string), `stderr` (string), and `exitCode` (number). [src/SandboxProvider.ts:9-13]()
- **`InteractiveExecOptions`**: Wires `stdin` (`NodeJS.ReadableStream`), `stdout` (`NodeJS.WritableStream`), and `stderr` (`NodeJS.WritableStream`) for interactive sessions. [src/SandboxProvider.ts:16-21]()

### The Streaming Contract (`onLine`)
Implementations of `exec` **MUST** support line-by-line streaming via the `onLine` option callback. 
- **Live Feedback & Timeouts**: Sandcastle relies on real-time streaming to drive interactive user feedback and enforce idle timeouts. A buffered implementation that invokes `onLine` only after process exit violates the contract. [src/SandboxProvider.ts:30-34](), [src/SandboxProvider.ts:107-111]()
- **Stdin Piping**: When `stdin` is passed in `exec` options, the implementation pipes the string directly to the child process's standard input stream and closes it, bypassing operating system command-line argument length limits. [src/SandboxProvider.ts:36-38](), [src/SandboxProvider.ts:113-115]()

Sources: [src/SandboxProvider.ts:8-64](), [src/SandboxProvider.ts:101-141]()

## Sandbox Initialization via `startSandbox`

The `startSandbox` function in `src/startSandbox.ts` abstracts sandbox initialization by inspecting `provider.tag` and applying normalized volume mounts, startup timeouts, and synchronization flows.

```mermaid
graph TD
    Start["startSandbox(options)"] --> CheckTag{"provider.tag"}
    
    CheckTag -->|"bind-mount"| BindFlow["startBindMountSandbox()"]
    CheckTag -->|"none"| NoSandboxFlow["startNoSandbox()"]
    CheckTag -->|"isolated"| IsoFlow["startIsolatedSandbox()"]
    
    BindFlow --> Norm["normalizeMounts()"]
    Norm --> Wrap["createClosingIfAbandoned()"]
    Wrap --> ProvCreate1["provider.create()"]
    
    IsoFlow --> ProvCreate2["provider.create()"]
    ProvCreate2 --> SyncIn["syncIn(hostRepoDir, handle)"]
    SyncIn --> CopyPaths["copyPaths loop (optional)"]
    
    ProvCreate1 --> ReturnHandle["Returns StartSandboxResult"]
    NoSandboxFlow --> ReturnHandle
    CopyPaths --> ReturnHandle
```
Sources: [src/startSandbox.ts:77-104](), [src/startSandbox.ts:121-186](), [src/createClosingIfAbandoned.ts:9-29]()

Timeout safeguards like `CONTAINER_START_TIMEOUT_MS` (120,000ms) protect against hanging container startups [src/startSandbox.ts:90-90](), [src/startSandbox.ts:188-196](). The `createClosingIfAbandoned` utility ensures that if container creation is interrupted or times out, the underlying process is properly reaped [src/createClosingIfAbandoned.ts:9-29]().

Sources: [src/startSandbox.ts:1-284](), [src/createClosingIfAbandoned.ts:1-29]()

## Mount Configuration and Utilities

Bind-mount providers rely on `MountConfig` descriptors and normalization functions in `src/mountUtils.ts` to map host paths to sandbox paths securely and across operating systems [src/MountConfig.ts:1-25](), [src/mountUtils.ts:1-189]().

- **`MountConfig`**: Defines `hostPath`, `sandboxPath`, and an optional `readonly` flag [src/MountConfig.ts:8-25]().
- **`resolveUserMounts()`**: Resolves tilde paths, checks filesystem existence for host paths, and expands relative paths [src/mountUtils.ts:107-130]().
- **`normalizeMounts()`**: Handles cross-platform path adjustments, particularly remapping Windows backslashes and adjusting volume target paths on `win32` platforms [src/mountUtils.ts:147-189]().

Sources: [src/MountConfig.ts:1-25](), [src/mountUtils.ts:1-189]()

## Test Providers

To enable robust unit and integration testing without requiring external daemons like Docker or Podman, Sandcastle includes filesystem-backed test providers.

- **`testBindMount()`**: Implements a bind-mount provider using a local temporary directory via `createTempSandbox`. Shell commands execute directly inside the temporary workspace [src/sandboxes/test-bind-mount.ts:25-45]().
- **`testIsolated()`**: Implements an isolated sandbox provider using local temporary directories. It simulates `copyIn` and `copyFileOut` operations using `node:fs/promises` [src/sandboxes/test-shared.ts:101-123]().
- **`testStubProvider()`**: A no-op bind-mount provider record utility used to verify call recording and lifecycle hooks without touching the filesystem [src/sandboxes/test-shared.ts:125-157]().

Sources: [src/sandboxes/test-bind-mount.ts:25-45](), [src/sandboxes/test-shared.ts:101-157]()

---

# Page: Docker and Podman Providers

# Docker and Podman Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify/features/README.md](.agents/skills/verify/features/README.md)
- [.agents/skills/verify/features/branch-strategies.md](.agents/skills/verify/features/branch-strategies.md)
- [.agents/skills/verify/features/entry-points.md](.agents/skills/verify/features/entry-points.md)
- [.agents/skills/verify/features/images.md](.agents/skills/verify/features/images.md)
- [.changeset/signal-terminated-commands.md](.changeset/signal-terminated-commands.md)
- [.sandcastle/verify/attribution.test.ts](.sandcastle/verify/attribution.test.ts)
- [.sandcastle/verify/envLeaks.test.ts](.sandcastle/verify/envLeaks.test.ts)
- [api-report/sandboxes-docker.api.md](api-report/sandboxes-docker.api.md)
- [api-report/sandboxes-podman.api.md](api-report/sandboxes-podman.api.md)
- [src/DockerLifecycle.ts](src/DockerLifecycle.ts)
- [src/LinuxCapability.ts](src/LinuxCapability.ts)
- [src/PodmanLifecycle.ts](src/PodmanLifecycle.ts)
- [src/SandboxProvider.ts](src/SandboxProvider.ts)
- [src/resolveGitVolumeMounts.test.ts](src/resolveGitVolumeMounts.test.ts)
- [src/sandboxes/docker.ts](src/sandboxes/docker.ts)
- [src/sandboxes/podman.test.ts](src/sandboxes/podman.test.ts)
- [src/sandboxes/podman.ts](src/sandboxes/podman.ts)
- [tests/capDrop.test.ts](tests/capDrop.test.ts)
- [tests/helpers/fakeEngine.ts](tests/helpers/fakeEngine.ts)
- [tests/signalTerminatedExec.test.ts](tests/signalTerminatedExec.test.ts)

</details>



This page documents the Docker and Podman sandbox providers, which provide containerized execution environments using bind-mounts for local filesystem access. These providers are implemented in `src/sandboxes/docker.ts` and `src/sandboxes/podman.ts` and share a common strategy for identity matching and volume resolution.

## Provider Architecture

Both `docker()` and `podman()` are factory functions that return a `SandboxProvider` with the bind-mount implementation [src/sandboxes/docker.ts:143-158](), [src/sandboxes/podman.ts:158-163](). They utilize `createBindMountSandboxProvider` to handle the standard lifecycle of a bind-mounted container [src/sandboxes/docker.ts:158](), [src/sandboxes/podman.ts:13]().

### Docker Provider
The Docker provider utilizes `src/DockerLifecycle.ts` to manage container state using the `docker` CLI [src/sandboxes/docker.ts:14](). It ensures the container user has appropriate permissions by running the container with specified UID/GID parameters [src/DockerLifecycle.ts:138-139]().

### Podman Provider
The Podman provider is designed for rootless environments and defaults to using `--userns=keep-id` (mapping host UID/GID to the container's agent user) to ensure that files created inside the container are owned by the host user without requiring `chown` operations [src/sandboxes/podman.ts:48-54](). It includes checks for Podman Machine availability on macOS and Windows [src/sandboxes/podman.ts:155-157]().

### Provider Comparison

| Feature | Docker Provider | Podman Provider |
| :--- | :--- | :--- |
| **Identity Mapping** | Host UID:GID via `--user` [src/DockerLifecycle.ts:138-139]() | `--userns=keep-id` [src/sandboxes/podman.ts:47-54]() |
| **SELinux Support** | `selinuxLabel` (default `"z"`) [src/sandboxes/docker.ts:145](), [src/DockerLifecycle.ts:129]() | `selinuxLabel` (default `"z"`) [src/sandboxes/podman.ts:40-45](), [src/sandboxes/podman.ts:160]() |
| **Implementation** | Wraps `DockerLifecycle` (Effect-based) [src/sandboxes/docker.ts:14](), [src/DockerLifecycle.ts:12-32]() | Direct `execFile` calls and helper routines [src/sandboxes/podman.ts:9-12]() |
| **Pre-flight Checks** | Container existence check [src/DockerLifecycle.ts:108-122]() | Podman Machine and image validation [src/sandboxes/podman.ts:155-157]() |

**Sources:**
* [src/sandboxes/docker.ts:143-158]()
* [src/sandboxes/podman.ts:13-163]()
* [src/DockerLifecycle.ts:12-32]()

## Code Entity Mapping

The following diagram bridges natural language concepts to specific code entities in the sandbox infrastructure.

### Sandbox Provider Entity Map
```mermaid
graph TD
    subgraph "PublicAPI"
        D["docker() [src/sandboxes/docker.ts]"]
        P["podman() [src/sandboxes/podman.ts]"]
    end

    subgraph "DockerLifecycle"
        SC["startContainer() [src/DockerLifecycle.ts]"]
        RC["removeContainer() [src/DockerLifecycle.ts]"]
        BI_D["buildImage() [src/DockerLifecycle.ts]"]
        RI_D["removeImage() [src/DockerLifecycle.ts]"]
    end

    subgraph "PodmanLifecycle"
        BI_P["buildImage() [src/PodmanLifecycle.ts]"]
        RI_P["removeImage() [src/PodmanLifecycle.ts]"]
    end

    subgraph "CommonInfrastructure"
        MC["MountConfig [src/MountConfig.ts]"]
        MU["mountUtils.ts"]
        CB["createBindMountSandboxProvider() [src/SandboxProvider.ts]"]
        RUM["resolveUserMounts() [src/mountUtils.ts]"]
        PFM["processFileMountParents() [src/mountUtils.ts]"]
    end

    D --> CB
    P --> CB
    D --> SC
    D --> RC
    CB --> RUM
    CB --> PFM
    RUM --> MU
    D -.-> MC
    P -.-> MC
    BI_D -.-> D
    RI_D -.-> D
    BI_P -.-> P
    RI_P -.-> P
```
**Sources:**
* [src/sandboxes/docker.ts:143-158]()
* [src/sandboxes/podman.ts:13-163]()
* [src/DockerLifecycle.ts:41-193]()
* [src/PodmanLifecycle.ts:35-68]()
* [src/mountUtils.ts]()
* [src/SandboxProvider.ts:102-118]()

## Volume Mount Strategy

Sandcastle uses a multi-layered volume mount strategy to ensure the sandbox has access to both code and Git metadata.

1.  **Workspace Mount**: The host worktree is mounted into the container path (defaulting to `/home/agent/workspace`) [src/sandboxes/docker.ts:167-170]().
2.  **Git Metadata Mounts**: Resolved via utilities that inspect whether `.git` is a file or a directory, ensuring both the git file/dir and backing storage are mounted [src/resolveGitVolumeMounts.test.ts:30-58]().
3.  **User Mounts**: Additional directories specified via `mounts`, which support tilde expansion through `resolveUserMounts` [src/sandboxes/docker.ts:148-150](), [src/sandboxes/podman.ts:166-168]().

### Path Resolution and Tilde Expansion
* `resolveUserMounts`: Expands user home paths and normalizes sandbox mount entries [src/sandboxes/docker.ts:148-150]().
* `processFileMountParents`: Identifies parent directories that must be instantiated for file-based bind mounts [src/sandboxes/docker.ts:153-156]().
* `defaultImageName`: Computes a deterministic fallback image name from project directory context [src/mountUtils.ts]().

### SELinux and Read-Only Flags
Both providers handle SELinux configuration by appending suffixes (`"z"` for shared or `"Z"` for private labels) via `formatVolumeMount` [src/DockerLifecycle.ts:129-133](), [src/sandboxes/podman.ts:160](). The `readonly: true` property in `MountConfig` appends the appropriate `:ro` flag string [src/MountConfig.ts]().

**Sources:**
* [src/sandboxes/docker.ts:148-174]()
* [src/sandboxes/podman.ts:160-175]()
* [src/DockerLifecycle.ts:129-133]()
* [src/resolveGitVolumeMounts.test.ts:30-58]()

## UID/GID Matching and Permissions

To avoid performance-heavy `chown` operations at container startup, Sandcastle aligns container user IDs with host user identities.

### Docker Implementation
Docker containers can run with custom UID and GID settings via `--user` parameters [src/DockerLifecycle.ts:138-139](). 

### Podman Implementation
Podman leverages `--userns=keep-id` to map host UIDs directly inside the rootless container namespace, granting read/write capabilities without mutating file ownership on the host filesystem [src/sandboxes/podman.ts:47-54]().

### Identity Mapping Flow
```mermaid
sequenceDiagram
    participant H as "HostUser[UID:1000]"
    participant D as "DockerOrPodmanCLI"
    participant C as "Container[AgentUser]"
    participant FS as "HostFilesystem"

    H->>D: "CreateSandbox"
    Note over D: "Docker: --user 1000:1000"
    Note over D: "Podman: --userns=keep-id:uid=1000"
    D->>C: "StartContainer"
    
    rect rgb(240, 240, 240)
        Note right of C: "Agent writes to /home/agent/workspace"
        C->>FS: "WriteFile"
        FS-->>H: "FileOwnedByUID1000"
    end
```
**Sources:**
* [src/sandboxes/docker.ts:143-174]()
* [src/sandboxes/podman.ts:35-54]()
* [src/DockerLifecycle.ts:138-139]()

## Lifecycle Operations

Both providers rely on lifecycle modules to wrap container engine tasks:
* `buildImage`: Executes `docker build` or `podman build` with context parameters and build arguments [src/DockerLifecycle.ts:41-65](), [src/PodmanLifecycle.ts:35-47]().
* `removeImage`: Cleans up local images from the container runtime registry view [src/DockerLifecycle.ts:193-209](), [src/PodmanLifecycle.ts:52-68]().
* `startContainer` / `removeContainer`: Handles container execution setups and teardown workflows [src/DockerLifecycle.ts:101-188]().

**Sources:**
* [src/DockerLifecycle.ts:41-209]()
* [src/PodmanLifecycle.ts:35-68]()

## Configuration Options

### DockerOptions / PodmanOptions
| Field | Type | Description |
| :--- | :--- | :--- |
| `imageName` | `string` | The image to use. Defaults to standard project identifier [src/sandboxes/docker.ts:35-36](), [src/sandboxes/podman.ts:35-37](). |
| `containerUid` | `number` | Internal UID of the agent user [src/sandboxes/docker.ts:38-43](), [src/sandboxes/podman.ts:56-61](). |
| `containerGid` | `number` | Internal GID of the agent user [src/sandboxes/docker.ts:45-49](), [src/sandboxes/podman.ts:63-68](). |
| `mounts` | `MountConfig[]` | Extra host paths to bind into the container [src/sandboxes/docker.ts:59-64](), [src/sandboxes/podman.ts:75-75](). |
| `env` | `Record<string, string>` | Environment variables injected into runtime [src/sandboxes/docker.ts:65-66](), [src/sandboxes/podman.ts:76-77](). |
| `network` | `string \| string[]` | Network(s) to attach the container instance to [src/sandboxes/docker.ts:67-75](), [src/sandboxes/podman.ts:79-86](). |
| `userns` | `"keep-id" \| false` | (Podman only) User namespace configuration [src/sandboxes/podman.ts:47-54](). |
| `selinuxLabel`| `SelinuxLabel` | SELinux volume label suffix configuration [src/sandboxes/docker.ts:51-57](), [src/sandboxes/podman.ts:35-45](). |
| `groups` | `(string \| number)[]` | Supplementary groups added via `--group-add` [src/sandboxes/docker.ts:77-88](), [src/sandboxes/podman.ts:88-99](). |
| `devices` | `string[]` | Host devices exposed via `--device` [src/sandboxes/docker.ts:103-114](), [src/sandboxes/podman.ts:115-127](). |
| `maxOutputTailChars` | `number` | Maximum character buffer size for exec streaming outputs [src/sandboxes/docker.ts:116-123](), [src/sandboxes/podman.ts:129-136](). |
| `cpus` | `number` | CPU resource constraints via `--cpus` [src/sandboxes/docker.ts:125-134](), [src/sandboxes/podman.ts:138-147](). |

**Sources:**
* [src/sandboxes/docker.ts:34-135]()
* [src/sandboxes/podman.ts:35-148]()

---

# Page: Remote Providers: Vercel, Daytona, E2B, Modal, Sprites

# Remote Providers: Vercel, Daytona, E2B, Modal, Sprites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/standard-schema-dependency.md](.changeset/standard-schema-dependency.md)
- [.changeset/vercel-last-line.md](.changeset/vercel-last-line.md)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/PodmanLifecycle.test.ts](src/PodmanLifecycle.test.ts)
- [src/sandboxes/daytona.sudo.test.ts](src/sandboxes/daytona.sudo.test.ts)
- [src/sandboxes/daytona.test.ts](src/sandboxes/daytona.test.ts)
- [src/sandboxes/daytona.ts](src/sandboxes/daytona.ts)
- [src/sandboxes/test-isolated.test.ts](src/sandboxes/test-isolated.test.ts)
- [src/sandboxes/test-isolated.ts](src/sandboxes/test-isolated.ts)
- [src/sandboxes/vercel.test.ts](src/sandboxes/vercel.test.ts)
- [src/sandboxes/vercel.ts](src/sandboxes/vercel.ts)
- [src/sandboxes/vercelAuth.ts](src/sandboxes/vercelAuth.ts)
- [src/sandboxes/vercelExec.ts](src/sandboxes/vercelExec.ts)
- [src/vercel-sandbox.d.ts](src/vercel-sandbox.d.ts)
- [tests/publicTypeDependencies.test.ts](tests/publicTypeDependencies.test.ts)

</details>



This page covers the five isolated and remote sandbox providers supported by Sandcastle: `vercel()` (Firecracker microVMs via `@vercel/sandbox`) [src/sandboxes/vercel.ts:1-7](), `daytona()` (ephemeral dev environments via `@daytona/sdk`) [src/sandboxes/daytona.ts:1-6](), `e2b()` (secure cloud environments via `e2b`) [CHANGELOG.md:7](), `modal()` (serverless sandboxes via `modal`) [CHANGELOG.md:8](), and `sprites()` (Fly.io Sprites via `@fly/sprites`) [CHANGELOG.md:9](). It details their execution and file helper models, authentication strategies, optional peer-dependency architecture, and how isolated providers contrast with host bind-mount providers.

---

## Overview of Isolated Providers

Sandcastle divides its sandbox backends into two core paradigms: **Bind-Mount Providers** (such as Docker and Podman) and **Isolated/Remote Providers** (such as Vercel, Daytona, E2B, Modal, and Sprites). 

Bind-mount providers attach a local host directory directly into the container filesystem, bypassing the need for explicit network or bundle synchronization [research/sandbox-provider-research.md:9-9](). Conversely, **isolated providers** execute inside remote or containerized cloud infrastructure lacking local disk sharing [research/sandbox-provider-research.md:10-10]().

Because remote providers start empty or from a base snapshot, Sandcastle enforces an explicit **Sync-In and Sync-Out** protocol:
1. **Sync-In**: The local git repository is packaged into a git bundle, uploaded or cloned into the remote sandbox environment, and initialized.
2. **Execution**: The orchestrator drives agent iterations through remote exec helpers.
3. **Sync-Out**: Committed patches, uncommitted diffs, and untracked files are pulled back to the host worktree [research/sandbox-provider-research.md:10-10]().

### Data Flow: Host to Isolated Sandbox

**Isolated Provider Bridge Architecture**
```mermaid
graph TD
    subgraph "Host_Space" ["Host Space"]
        H_FS["Local Filesystem"]
        H_GIT["Git Repository"]
    end

    subgraph "Sync_Mechanism" ["Sync Mechanism"]
        SI["syncIn()"]
        SO["syncOut()"]
        GB["Git Bundle"]
        PA["Patch/Diff Artifacts"]
    end

    subgraph "Sandbox_Space" ["Sandbox Space (Isolated)"]
        S_FS["Sandbox Workspace Path"]
        S_EXEC["exec() / interactiveExec()"]
    end

    H_GIT --> SI
    SI --> GB
    GB -- "copyIn()" --> S_FS
    S_FS --> S_EXEC
    S_EXEC -- "Commits / Diffs" --> SO
    SO --> PA
    PA -- "Apply / CopyOut" --> H_FS
```
Sources: [src/sandboxes/vercel.ts:23-23](), [src/sandboxes/daytona.ts:97-100](), [SandboxProvider.ts:136-138]()

---

## The Peer-Dependency Model

All remote providers (`vercel`, `daytona`, `e2b`, `modal`, `sprites`) are published as secondary entry points under `sandcastle/sandboxes/*` [package.json:8-53]() and declare their respective SDK packages as **optional peer dependencies** with `peerDependenciesMeta` enabled [package.json:131-154](). This ensures that consumers only need to install the SDK corresponding to the provider they choose to use, minimizing bundle size and transitive dependency bloat.

Sources: [package.json:8-53](), [package.json:131-154]()

---

## Vercel Provider (`vercel()`)

The `vercel()` provider wraps `@vercel/sandbox` to provision secure Firecracker microVMs [src/sandboxes/vercel.ts:1-7]().

### Implementation Details
- **Workspace Path**: Fixed at `/vercel/sandbox/workspace` [src/sandboxes/vercel.ts:26-26]().
- **Authentication**: Uses `VERCEL_TOKEN`, `VERCEL_TEAM_ID`, and `VERCEL_PROJECT_ID` environment variables, or falls back to OIDC authentication via `VERCEL_OIDC_TOKEN` [src/sandboxes/vercel.ts:34-43]().
- **Runtime**: Defaults to Vercel's default image (which includes coding agent CLIs like `claude`), but accepts explicit runtimes (e.g., `"node24"`, `"python3.13"`) or templates [src/sandboxes/vercel.ts:84-91]().
- **Output Buffering**: Integrates with `BoundedTail` to retain the last 64KiB of stdout/stderr streams, protecting V8 against out-of-memory crashes during verbose agent runs [src/sandboxes/vercel.ts:128-133](), [src/sandboxes/vercelExec.ts:81-106]().

Sources: [src/sandboxes/vercel.ts:1-134](), [src/sandboxes/vercelExec.ts:1-117]()

---

## Daytona Provider (`daytona()`)

The `daytona()` provider wraps `@daytona/sdk` to orchestrate ephemeral cloud development workspaces [src/sandboxes/daytona.ts:1-6]().

### Implementation Details
- **Workspace Discovery**: Dynamically resolves the sandbox work directory via `getWorkDir()` or `getUserHomeDir()` [src/sandboxes/daytona.ts:64-65]() (defaulting to `/home/daytona/workspace` [src/sandboxes/daytona.test.ts:140]()).
- **Execution & Sessions**: Uses long-lived session commands (`process.executeSessionCommand`) combined with background polling (`watchSessionShell`) to monitor shell liveness and stream command logs [src/sandboxes/daytona.ts:132-202]().
- **File Transfer**: Transfers files recursively using `sandbox.fs.uploadFile()` and `downloadFile()` helpers [src/sandboxes/daytona.ts:70-75]().

Sources: [src/sandboxes/daytona.ts:1-103](), [src/sandboxes/daytona.test.ts:1-120]()

---

## E2B Provider (`e2b()`)

The `e2b()` provider integrates E2B secure cloud sandboxes via the `e2b` SDK package [CHANGELOG.md:7](), exported at `@ai-hero/sandcastle/sandboxes/e2b` [package.json:17-20]().

### Implementation Details
- **Authentication**: Requires the `E2B_API_KEY` environment variable or an explicit `apiKey` option.
- **Templates**: Accepts custom template identifiers (e.g., `e2b({ template: "claude" })` [CHANGELOG.md:7]()) pre-configured with necessary toolchains and agent CLIs.
- **File and Exec Helpers**: Maps `exec`, `copyIn`, and `copyFileOut` directly onto E2B's command execution and filesystem APIs.

Sources: [CHANGELOG.md:7](), [package.json:17-20]()

---

## Modal Provider (`modal()`)

The `modal()` provider interfaces with Modal serverless sandboxes via the `modal` package [CHANGELOG.md:8](), exported at `@ai-hero/sandcastle/sandboxes/modal` [package.json:33-36]().

### Implementation Details
- **Authentication**: Authenticates using `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` environment variables, or explicit config options [CHANGELOG.md:8]().
- **Default Image**: Automatically builds a `node:24-bookworm` container image pre-loaded with Claude Code, or accepts a custom `image` configuration [CHANGELOG.md:8]().
- **Lifespan**: Sandboxes default to a 1-hour expiration timeout unless overridden via `timeoutMs` [CHANGELOG.md:8](); the sandbox identifier is tracked as `sandboxId`.

Sources: [CHANGELOG.md:8](), [package.json:33-36]()

---

## Sprites Provider (`sprites()`)

The `sprites()` provider integrates Fly.io Sprites via `@fly/sprites` [CHANGELOG.md:9](), exported at `@ai-hero/sandcastle/sandboxes/sprites` [package.json:49-52]().

### Implementation Details
- **Authentication**: Expects a token in `SPRITES_TOKEN`, `SPRITE_TOKEN`, or an explicit `token` option [CHANGELOG.md:9]().
- **Workspace Layout**: Each sandbox is instantiated as a distinct Sprite with the workspace mounted at `/home/sprite/workspace` [CHANGELOG.md:9]().
- **Cleanup Lifecycle**: Because Sprites persist until explicitly deleted, Sandcastle handles automatic Sprite teardown on `close()`, on setup failure, and via background exit/interrupt handlers if the process terminates unexpectedly [CHANGELOG.md:9]().

Sources: [CHANGELOG.md:9](), [package.json:49-52]()

---

## Code Entity Mapping: Isolated Handles

The following class diagram outlines how the provider-agnostic `IsolatedSandboxHandle` interface is implemented across the remote sandbox provider backends.

**Entity Mapping: Remote Sandbox Handles**
```mermaid
classDiagram
    class IsolatedSandboxHandle {
        <<interface>>
        +worktreePath: string
        +exec(command, opts)
        +copyIn(hostPath, sandboxPath)
        +copyFileOut(sandboxPath, hostPath)
        +close()
    }

    class VercelHandle {
        +worktreePath: "/vercel/sandbox/workspace"
        +exec() : Sandbox.runCommand()
        +copyIn() : Sandbox.writeFile()
        +copyFileOut() : Sandbox.readFile()
        +close() : Sandbox.destroy()
    }

    class DaytonaHandle {
        +worktreePath: string
        +exec() : sandbox.process.executeCommand()
        +copyIn() : sandbox.fs.uploadFile()
        +copyFileOut() : sandbox.fs.downloadFile()
        +close() : client.delete(sandbox)
    }

    class E2BHandle {
        +worktreePath: string
        +exec() : Sandbox.commands.run()
        +copyIn() : Sandbox.files.write()
        +copyFileOut() : Sandbox.files.read()
        +close() : Sandbox.kill()
    }

    class ModalHandle {
        +worktreePath: string
        +exec() : Sandbox.exec()
        +copyIn() : Sandbox.put_file()
        +copyFileOut() : Sandbox.get_file()
        +close() : Sandbox.terminate()
    }

    class SpritesHandle {
        +worktreePath: "/home/sprite/workspace"
        +exec() : Sprite.exec()
        +copyIn() : Sprite.writeFile()
        +copyFileOut() : Sprite.readFile()
        +close() : Sprite.destroy()
    }

    IsolatedSandboxHandle <|-- VercelHandle
    IsolatedSandboxHandle <|-- DaytonaHandle
    IsolatedSandboxHandle <|-- E2BHandle
    IsolatedSandboxHandle <|-- ModalHandle
    IsolatedSandboxHandle <|-- SpritesHandle
```
Sources: [src/sandboxes/vercel.ts:174-230](), [src/sandboxes/daytona.ts:102-223](), [SandboxProvider.ts:101-141]()

---

## Bridging the Gap: Sync-In and Sync-Out

Because isolated providers lack direct access to the host disk, state transfer relies entirely on the two-phase sync mechanism:

1. **Sync-In (`syncIn`)**: Bundles the host repository into a temporary git bundle archive, uploads it to the remote sandbox, and performs a local clone into the isolated worktree path [SandboxProvider.ts:135-138]().
2. **Sync-Out (`syncOut`)**: Extracts changes back to the host via three distinct strategies:
   - **Committed Changes**: Generated via `git format-patch` inside the sandbox and applied via `git am` on the host [SandboxProvider.ts:138-138]().
   - **Uncommitted Modifications**: Extracted via `git diff` and applied via `git apply` [SandboxProvider.ts:138-138]().
   - **Untracked Files**: Identified via `git ls-files --others --exclude-standard` and copied out individually through provider file transfer helpers [SandboxProvider.ts:138-138]().

Temporary sync state is cached under `.sandcastle/` to ensure robust recovery and patch preservation if an execution step fails.

Sources: [src/sandboxes/vercel.ts:174-175](), [src/sandboxes/daytona.ts:182-216](), [SandboxProvider.ts:135-138]()

---

# Page: Sync-In and Sync-Out for Isolated Providers

# Sync-In and Sync-Out for Isolated Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0017-sandbox-owned-sync-base-ref.md](docs/adr/0017-sandbox-owned-sync-base-ref.md)
- [src/RecoveryMessage.test.ts](src/RecoveryMessage.test.ts)
- [src/RecoveryMessage.ts](src/RecoveryMessage.ts)
- [src/WorktreeManager.test.ts](src/WorktreeManager.test.ts)
- [src/WorktreeManager.ts](src/WorktreeManager.ts)
- [src/resumePrecheck.ts](src/resumePrecheck.ts)
- [src/syncIn.test.ts](src/syncIn.test.ts)
- [src/syncIn.ts](src/syncIn.ts)
- [src/syncOut.test.ts](src/syncOut.test.ts)
- [src/syncOut.ts](src/syncOut.ts)

</details>



Isolated providers (such as Vercel, Daytona, E2B, Modal, and Sprites) do not share a host filesystem mount with the local machine. To enable agents to operate on a repository inside an isolated container or microVM, Sandcastle implements a robust two-phase synchronization mechanism: **Sync-In** for transferring repository state from the host to the sandbox, and **Sync-Out** for extracting changes (commits, uncommitted diffs, and untracked files) back to the host.

Sources: [src/syncIn.ts:1-193](), [src/syncOut.ts:1-412]()

---

## Sync-In: Host to Sandbox

The `syncIn` process ensures that the sandbox contains a complete, functional git repository matching the host's committed state. It packages the repository using `git bundle`, which is more efficient and reliable than copying individual files across network boundaries.

### Implementation Flow

1. **Identify Branch**: Resolves the current branch name on the host using `git rev-parse --abbrev-ref HEAD` [src/syncIn.ts:168-172]().
2. **Create Bundle**: Executes `git bundle create --all` on the host to capture all references and history into a single bundle file [src/syncIn.ts:115-118]().
3. **Transfer**: Uses the provider's `handle.copyIn()` method to move the bundle into a temporary directory inside the sandbox [src/syncIn.ts:61-85]().
4. **Clone and Move**: Clones the repository from the bundle into a temporary worktree location (`_clone`), then replaces the target worktree path [src/syncIn.ts:125-136]().
5. **Checkout**: Checks out the identified branch to match the host's working branch [src/syncIn.ts:138-141]().
6. **Verification**: Compares `git rev-parse HEAD` between host and sandbox via `verifyHeadsMatch` to guarantee synchronization integrity [src/syncIn.ts:88-106]().

### Sync-In Architecture and Code Mapping

This diagram bridges natural language concepts to the underlying code entities involved in the sync-in pipeline.

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    HostRepo["Host Repository"] -->|Bundle Creation| HostBundle["Host Bundle File"]
    HostBundle -->|File Transfer| SandboxContainer["Sandbox Container"]
    SandboxContainer -->|Clone & Checkout| SandboxRepo["Sandbox Working Tree"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    SI["syncIn() [src/syncIn.ts:163-194]"] -->|Calls| CVB["cloneViaBundle() [src/syncIn.ts:109-151]"]
    CVB -->|Calls| CBI["copyBundleIn() [src/syncIn.ts:61-85]"]
    CBI -->|Uses| ISH["IsolatedSandboxHandle [src/syncIn.ts:13-13]"]
    CVB -->|Calls| VHM["verifyHeadsMatch() [src/syncIn.ts:88-106]"]
  end

  HostRepo -.-> SI
  SandboxContainer -.-> ISH
```
Sources: [src/syncIn.ts:13-193]()

---

## Sync-Out: Sandbox to Host

`syncOut` is a "save-then-apply" operation designed to be resilient against network drops, partial failures, or merge conflicts. It extracts changes using a three-prong strategy to ensure no work is lost.

### The Sync-Base Ref (ADR 0017)

To track synchronization state across multiple runs on the same isolated sandbox handle, Sandcastle uses a sandbox-owned ref called `refs/sandcastle/sync-base` [src/syncOut.ts:38-56]().

* **Problem**: `git am` on the host rewrites commit SHAs. If `syncOut` used the host's `HEAD` as a base for subsequent runs, the sandbox would fail to recognize the rewritten SHA, causing `git format-patch` to fail with an invalid revision range [docs/adr/0017-sandbox-owned-sync-base-ref.md:5-17]().
* **Solution**: The sandbox maintains `refs/sandcastle/sync-base` to point to the last commit successfully emitted to the host [docs/adr/0017-sandbox-owned-sync-base-ref.md:21-29]().
* **Fallback**: On the first run, when the ref does not yet exist, it falls back to the host's `HEAD` [docs/adr/0017-sandbox-owned-sync-base-ref.md:24-25]().

### The Three-Prong Extraction

Sandcastle categorizes sandbox changes into three distinct extraction buckets:

1. **Committed Changes**: Uses `git format-patch` to generate `.patch` files for every commit made in the sandbox since the sync-base [src/syncOut.ts:227-245]().
2. **Uncommitted Changes**: Uses `git diff HEAD` to capture staged and unstaged modifications into a `changes.patch` file [src/syncOut.ts:285-296]().
3. **Untracked Files**: Identifies new files via `git ls-files --others` and copies them out individually using `handle.copyFileOut` [src/syncOut.ts:304-338]().

### Two-Phase Execution

To prevent partial applications from corrupting the host repository, `syncOut` splits operations into two discrete phases:

| Phase | Responsibility | Failure Outcome |
| :--- | :--- | :--- |
| **Save Phase** | Eagerly downloads all patches and untracked files into `.sandcastle/patches/<timestamp>/` [src/syncOut.ts:172-341](). | Throws `SyncError`; host repository remains completely untouched [src/syncOut.ts:58-70](). |
| **Apply Phase** | Applies patches to the host using `git am --3way`, `git apply`, and file copy operations [src/syncOut.ts:343-398](). | Preserves the patch directory and prints a `RecoveryMessage` [src/syncOut.ts:373-397](). |

### Sync-Out Execution Flow

```mermaid
sequenceDiagram
    participant SO as "syncOut() [src/syncOut.ts:213]"
    participant ISH as "IsolatedSandboxHandle [src/syncOut.ts:35]"
    participant FS as "Host Filesystem"
    participant RM as "buildRecoveryMessage() [src/RecoveryMessage.ts:51]"

    SO->>ISH: "git rev-parse --verify refs/sandcastle/sync-base"
    SO->>ISH: "git format-patch sync-base..HEAD"
    SO->>FS: "createPatchDir() [src/syncOut.ts:172]"
    
    Note over SO, FS: Phase 1: Save Artifacts
    ISH-->>FS: "handle.copyFileOut(.patch files)"
    SO->>ISH: "git diff HEAD"
    ISH-->>FS: "handle.copyFileOut(changes.patch)"
    SO->>ISH: "git ls-files --others"
    ISH-->>FS: "handle.copyFileOut(untracked files)"

    Note over SO, FS: Phase 2: Apply to Host
    SO->>FS: "git am --3way / git apply"
    alt Application Failure
        SO->>RM: "buildRecoveryMessage()"
        RM-->>SO: "Formatted terminal instructions"
        SO-->>FS: "Preserve .sandcastle/patches/ directory"
    else Success
        SO->>ISH: "git update-ref refs/sandcastle/sync-base HEAD"
        SO->>FS: "removePatchDir() [src/syncOut.ts:142]"
    end
```
Sources: [src/syncOut.ts:142-412](), [src/RecoveryMessage.ts:51-96](), [docs/adr/0017-sandbox-owned-sync-base-ref.md:21-29]()

---

## Error Recovery and Preservation

When patch application fails (typically due to merge conflicts during `git am` or `git apply`), Sandcastle preserves all downloaded artifacts and provides actionable instructions.

### RecoveryMessage

The `buildRecoveryMessage` function generates recovery guidance based on which step failed [src/RecoveryMessage.ts:51-96]() and whether a branch strategy is active:

* **Step 1 (Commits) Failure**: Instructs the user to resolve conflicts, run `git am --continue`, and then execute the remaining `git apply` and untracked file copy steps [src/RecoveryMessage.ts:29-39]().
* **Step 2 (Diff/Untracked) Failure**: Emits the exact remaining `git apply` or `cp` commands required to complete the sync [src/RecoveryMessage.ts:41-45]().
* **Worktree Support**: If a branch strategy is engaged, the recovery message includes commands to instantiate a worktree context (`git worktree add .sandcastle/worktree <branch>`) so paths resolve correctly relative to the working tree root [src/RecoveryMessage.ts:54-78]().

Sources: [src/RecoveryMessage.ts:1-126](), [src/RecoveryMessage.test.ts:1-224]()

---

## Key Functions and Entities

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `syncIn` | [src/syncIn.ts:163-193]() | Bundles host repo, copies it into sandbox, clones via bundle, and verifies heads. |
| `syncOut` | [src/syncOut.ts:213-412]() | Executes save-then-apply extraction of commits, diffs, and untracked files. |
| `countCommitsToSync` | [src/syncOut.ts:200-212]() | Computes pending commit count using `refs/sandcastle/sync-base`. |
| `SYNC_BASE_REF` | [src/syncOut.ts:56-56]() | Constant string ref `refs/sandcastle/sync-base` (ADR 0017). |
| `createPatchDir` | [src/syncOut.ts:172-203]() | Creates timestamped staging directories under `.sandcastle/patches/`. |
| `isEmptyPatch` | [src/syncOut.ts:125-139]() | Filters out header-only patches generated by merge commits. |
| `buildRecoveryMessage` | [src/RecoveryMessage.ts:51-96]() | Pure function generating terminal instructions upon sync failure. |
| `SyncError` | [src/errors.ts:1-50]() | Specialized error type thrown during bundle, clone, or patch failures. |

Sources: [src/syncIn.ts:1-193](), [src/syncOut.ts:1-412](), [src/RecoveryMessage.ts:1-126](), [docs/adr/0017-sandbox-owned-sync-base-ref.md:1-63]()

---

# Page: Native and No-Sandbox Providers

# Native and No-Sandbox Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/no-sandbox-utf8-chunks.md](.changeset/no-sandbox-utf8-chunks.md)
- [api-report/sandboxes-bwrap.api.md](api-report/sandboxes-bwrap.api.md)
- [src/NativeSandboxUnavailableError.ts](src/NativeSandboxUnavailableError.ts)
- [src/bwrapPreflight.ts](src/bwrapPreflight.ts)
- [src/bwrapProcess.ts](src/bwrapProcess.ts)
- [src/bwrapSandbox.ts](src/bwrapSandbox.ts)
- [src/hostPathToolchain.ts](src/hostPathToolchain.ts)
- [src/identityMounts.ts](src/identityMounts.ts)
- [src/nativeSandboxShutdown.ts](src/nativeSandboxShutdown.ts)
- [src/sandboxes/bwrap.ts](src/sandboxes/bwrap.ts)
- [src/sandboxes/no-sandbox.test.ts](src/sandboxes/no-sandbox.test.ts)
- [src/sandboxes/no-sandbox.ts](src/sandboxes/no-sandbox.ts)
- [src/sandboxes/seatbelt.ts](src/sandboxes/seatbelt.ts)
- [tests/bwrap-probe-once.test.ts](tests/bwrap-probe-once.test.ts)
- [tests/bwrap-run.test.ts](tests/bwrap-run.test.ts)
- [tests/bwrap-toolchain.test.ts](tests/bwrap-toolchain.test.ts)
- [tests/bwrap-unavailable.test.ts](tests/bwrap-unavailable.test.ts)
- [tests/bwrap.test.ts](tests/bwrap.test.ts)
- [tests/containment.test.ts](tests/containment.test.ts)
- [tests/helpers/fakeOpencode.ts](tests/helpers/fakeOpencode.ts)
- [tests/helpers/holdNativeSandbox.ts](tests/helpers/holdNativeSandbox.ts)
- [tests/helpers/nativeProviders.ts](tests/helpers/nativeProviders.ts)
- [tests/helpers/sandboxHolder.ts](tests/helpers/sandboxHolder.ts)
- [tests/noSandboxUtf8.test.ts](tests/noSandboxUtf8.test.ts)
- [tests/seatbelt-run.test.ts](tests/seatbelt-run.test.ts)
- [tests/sessionSandboxDirs.test.ts](tests/sessionSandboxDirs.test.ts)

</details>



## Purpose and Scope
This page documents Sandcastle's host-level execution providers: `bwrap()` (Bubblewrap isolation for Linux and WSL2), `seatbelt()` (`sandbox-exec` isolation for macOS), and `noSandbox()` (direct host execution without isolation). It details their preflight probes, containment guarantees, system toolchain and identity mounts, process shutdown handling, and related architectural decisions (ADR 0015 and ADR 0024).

---

## 1. No-Sandbox Provider (`noSandbox()`)

The `noSandbox()` provider is a specialized sandbox implementation that runs agents directly on the host machine without container isolation. It is designed for environments where the user prefers to manage their own toolchains and permissions or where container runtimes are unavailable.

### Overview and Implementation
The `no-sandbox` provider is defined in [src/sandboxes/no-sandbox.ts:1-266](). It implements the `NoSandboxProvider` interface, treating the host's filesystem and process space as the execution environment [src/sandboxes/no-sandbox.ts:2-3]().

- **No Isolation**: Commands run directly as the current host user [src/sandboxes/no-sandbox.ts:2-3]().
- **Universal API Support**: Permitted in `run()`, `createSandbox()`, and `interactive()` [docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md:5-11]().
- **Cross-Platform Execution**: Handles command execution via `sh` on POSIX systems and `cmd.exe` on Windows [src/sandboxes/no-sandbox.ts:73-88]().
- **Memory Safety**: Uses `BoundedTail` to prevent long-running processes from crashing the V8 engine via string length overflows [src/sandboxes/no-sandbox.ts:24-39]().

Sources: [src/sandboxes/no-sandbox.ts:1-266](), [docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md:1-25]()

### Data Flow: Interactive Session Launch

**Interactive Session Sequence**
```mermaid
sequenceDiagram
    participant U as "User/CLI"
    participant I as "interactive()"
    participant NS as "noSandbox() [src/sandboxes/no-sandbox.ts]"
    participant BT as "BoundedTail [src/boundedTail.ts]"
    participant P as "Host Process (Agent)"

    U->>I: "Calls interactive({ agent, sandbox: noSandbox() })"
    I->>NS: "create({ worktreePath, env })"
    NS-->>I: "Returns NoSandboxHandle"
    I->>NS: "handle.interactiveExec(args, { stdin, stdout, stderr })"
    NS->>P: "spawn(cmd, args, { stdio: [stdin, stdout, stderr] })"
    P-->>U: "Direct TTY Interaction"
    Note over NS, BT: "exec() uses BoundedTail for memory safety"
    P->>NS: "close (exitCode)"
    NS-->>I: "{ exitCode }"
    I-->>U: "InteractiveResult"
```
Sources: [src/sandboxes/no-sandbox.ts:186-202](), [src/sandboxes/no-sandbox.ts:118-135](), [src/boundedTail.ts:1-50]()

---

## 2. Native Sandboxes Overview (`bwrap()` and `seatbelt()`)

Native sandboxes enforce OS-level isolation (namespaces, bind mounts, and MAC profiles) without requiring container runtimes like Docker or Podman.
- **Bubblewrap (`bwrap()`)**: Uses kernel user namespaces, mount namespaces, and pid namespaces on Linux and WSL2 [src/sandboxes/bwrap.ts:1-72]().
- **Seatbelt (`seatbelt()`)**: Uses Apple's sandbox-exec framework with a deny-by-default execution profile on macOS [src/sandboxes/seatbelt.ts:1-70]().

---

## 3. Bubblewrap (`bwrap()`) on Linux and WSL2

The Bubblewrap provider (`bwrap()`) constructs a strict containment environment per execution [src/sandboxes/bwrap.ts:1-51]().

### Preflight Probes and Usability
Before launching, `bwrap()` executes a synchronous check (`assertBwrapUsable`) to verify that the `bwrap` binary is present on `PATH` and that kernel user namespaces are functional [src/bwrapSandbox.ts:18](). If unavailable, it throws a `NativeSandboxUnavailableError` with platform-specific installation instructions [tests/bwrap-unavailable.test.ts:47-55]().

### Toolchain and Identity Mounts
- **System Dirs**: System directories (`/usr`, `/etc`, `/bin`, etc.) are mounted read-only (`--ro-bind`), handling merged-`/usr` symlinks automatically [src/bwrapSandbox.ts:37-78]().
- **DNS Resolution**: `/etc/resolv.conf` is explicitly bind-mounted read-only if it points outside standard system directories (common in WSL2) [src/bwrapSandbox.ts:84-92]().
- **Identity & Config Mounts**: Git credentials and user configurations are resolved via `identityMounts.ts` and mounted securely [src/bwrapSandbox.ts:13-14]().

### Private Directories and Lifecycle
`bwrap()` allocates private temporary directories for `/home/agent` and `/tmp` under the host temp folder [src/bwrapSandbox.ts:153-178](). All spawned processes are tracked via info file descriptors (`INFO_FD`) and cleaned up on shutdown [src/bwrapSandbox.ts:20-27, 75-90]().

Sources: [src/sandboxes/bwrap.ts:1-180](), [src/bwrapSandbox.ts:1-191](), [tests/bwrap-unavailable.test.ts:1-63]()

---

## 4. Seatbelt (`seatbelt()`) on macOS

The Seatbelt provider (`seatbelt()`) leverages macOS `sandbox-exec` to secure agent processes [src/sandboxes/seatbelt.ts:1-70]().

### Policy and Execution Profiles
Seatbelt generates a scheme/SBPL policy enforcing:
- Read-only access to system binaries and toolchains.
- Read-write access exclusively to the assigned git worktree, private home, and temporary directories.
- Unrestricted host network connectivity.

### Process Groups and Watchdogs
Because macOS lacks kernel PID namespaces in standard execution contexts, Seatbelt relies on process group tracking (`killGroup`) and an independent host watchdog shell script (`startWatchdog`) to forcefully terminate stray processes if the parent Node.js process terminates abruptly [src/sandboxes/seatbelt.ts:75-110]().

Sources: [src/sandboxes/seatbelt.ts:1-191]()

---

## 5. Containment Guarantees and Probes

Both native providers are validated against the comprehensive containment test suite (`tests/containment.test.ts`) [tests/containment.test.ts:36-40]().

### Verified Security Boundaries
1. **Worktree Isolation**: Writes inside the git worktree succeed [tests/containment.test.ts:131-140](); writes to host directories outside the worktree fail [tests/containment.test.ts:142-150]().
2. **Environment Variable Filtering**: Undeclared host environment variables are hidden, while declared variables pass through [tests/containment.test.ts:177-189]().
3. **Home Directory Protection**: Sensitive host files (such as `~/.ssh/id_ed25519`) remain hidden from the sandbox environment [tests/containment.test.ts:191-205]().

Sources: [tests/containment.test.ts:1-206]()

---

## 6. Code Entity Mapping

The following diagram bridges the host execution subsystem to its underlying code modules.

**Native and No-Sandbox Code Entity Map**
```mermaid
graph TD
    subgraph "Provider Factories"
        BP["bwrap() in src/sandboxes/bwrap.ts"]
        SP["seatbelt() in src/sandboxes/seatbelt.ts"]
        NP["noSandbox() in src/sandboxes/no-sandbox.ts"]
    end

    subgraph "Infrastructure & Helpers"
        BS["bwrapSandbox.ts"]
        SS["seatbeltSandbox.ts"]
        BT["BoundedTail in src/boundedTail.ts"]
        IM["identityMounts.ts"]
    end

    subgraph "OS execution"
        BW["bwrap binary / user namespaces"]
        SB["sandbox-exec / macOS SBPL"]
        HP["child_process.spawn() on Host"]
    end

    BP -->|Configures| BS
    SP -->|Configures| SS
    NP -->|Uses| BT
    BS -->|Uses| IM
    BS -->|Executes| BW
    SS -->|Executes| SB
    NP -->|Executes| HP
```
Sources: [src/sandboxes/bwrap.ts:1-51](), [src/sandboxes/seatbelt.ts:1-50](), [src/sandboxes/no-sandbox.ts:1-40](), [src/bwrapSandbox.ts:1-35]()

### Key Functions and Classes Reference

| Entity | Location | Role |
| :--- | :--- | :--- |
| `noSandbox()` | [src/sandboxes/no-sandbox.ts:28-40]() | Factory for un-sandboxed host execution. |
| `bwrap()` | [src/sandboxes/bwrap.ts:53-72]() | Factory for Bubblewrap isolation on Linux/WSL2. |
| `seatbelt()` | [src/sandboxes/seatbelt.ts:50-70]() | Factory for Seatbelt sandbox-exec isolation on macOS. |
| `BoundedTail` | [src/boundedTail.ts:1-50]() | Binds output stream lengths to protect V8 memory limits. |
| `assertBwrapUsable` | [src/bwrapPreflight.ts:1-30]() | Preflight check verifying `bwrap` availability and namespace support. |

Sources: [src/sandboxes/no-sandbox.ts:28-40](), [src/sandboxes/bwrap.ts:53-72](), [src/sandboxes/seatbelt.ts:50-70](), [src/boundedTail.ts:1-50]()

---

# Page: Agent Providers

# Agent Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)

</details>



This page provides an overview of the `AgentProvider` interface and the six built-in agent implementations available in Sandcastle (`claudeCode`, `pi`, `codex`, `opencode`, `cursor`, `copilot`). Agent providers bridge the orchestration engine and specific AI coding tools by handling command construction, environment injection, and event stream parsing.

For deep technical details, see the child pages:
- [AgentProvider Interface](#6.1) — Covers the interface contract, `ParsedStreamEvent`, `AgentCommandOptions`, `TOOL_ARG_FIELDS`, argv guards, and custom providers.
- [Built-in Agents: claudeCode, pi, codex, opencode, cursor, copilot](#6.2) — Covers the six built-in agents, options types, thinking/effort levels, session capture/resume support, and defaults.

---

## The AgentProvider Interface

The `AgentProvider` interface is the core abstraction for all agent implementations. It defines the contract for generating shell commands and interpreting streaming output.

### Interface Mapping

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Agent["CodingAgent"]
    Prompt["AgentPrompt"]
    Output["StreamingOutput"]
  end

  subgraph "CodeEntitySpace"
    Agent --- Provider["AgentProvider"]
    Prompt --- Options["AgentCommandOptions"]
    Output --- Event["ParsedStreamEvent"]
    
    Provider --> File["src/AgentProvider.ts"]
    Options --> File
    Event --> File
  end

  subgraph "OrchestrationLayer"
    Orch["Orchestrator"]
    Parser["parseStreamJsonLine"]
    Storage["AgentSessionStorage"]
  end

  Orch -- "calls" --> Provider
  Provider -- "returns" --> Event
  Event -- "consumed by" --> Parser
  Provider -- "manages" --> Storage
```
Sources: [src/AgentProvider.ts:36-53]()

Key components of the interface include:
*   **`buildPrintCommand`**: Generates a `PrintCommand` containing the shell command and optional `stdin` content to run the agent in "one-shot" mode. Using `stdin` avoids command-line length limits.
*   **`parseStreamLine`**: Converts raw stdout strings from the agent into an array of `ParsedStreamEvent` (text, tool_call, session_id, result, or usage) [src/AgentProvider.ts:36-53]().
*   **`sessionStorage`**: An optional `AgentSessionStorage` implementation providing logic for `captureSessions`, `resumeSession`, and `forkSession` [src/AgentProvider.ts:1-30]().
*   **`env`**: Required environment variables merged at launch time.

For details, see [AgentProvider Interface](#6.1).

Sources: [src/AgentProvider.ts:36-53](), [src/AgentProvider.ts:1-30]()

---

## Built-in Agents

Sandcastle ships with six built-in agent providers, each tailored to a specific CLI tool's output format and capabilities.

| Provider | Factory Function | CLI Tool | Primary Output Format |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `claudeCode()` | `claude` | `stream-json` |
| **Pi** | `pi()` | `pi` | JSON events (`message_update`) |
| **Codex** | `codex()` | `codex` | JSON events (`item.completed`) |
| **OpenCode** | `opencode()` | `opencode` | Standard JSON stream |
| **Cursor** | `cursor()` | `cursor` | `stream-json` + `tool_call` |
| **Copilot** | `copilot()` | `gh copilot` | CLI Text / JSON |

### Integration Flow

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant P as AgentProvider
    participant S as SandboxProvider

    O->>P: buildPrintCommand(options)
    P-->>O: PrintCommand
    O->>S: execStreaming(command, stdin)
    S-->>O: stdout line (JSON)
    O->>P: parseStreamLine(line)
    P-->>O: ParsedStreamEvent
    O->>O: Handle Tool / Update UI
```
Sources: [src/AgentProvider.ts:36-53](), [src/AgentProvider.ts:1-30]()

### Key Built-in Features
*   **Tool Call Allowlist**: Maps agent-specific tool names (like `Bash`, `WebSearch`, `WebFetch`, `Agent`, `Skill`) to the specific JSON fields containing their display arguments using `TOOL_ARG_FIELDS` [src/AgentProvider.ts:100-106]().
*   **Session Management**: Implements session persistence via `SessionStore.ts` helpers [src/AgentProvider.ts:1-30]().
*   **Effort Levels & Variants**: Supports provider-specific options such as effort levels in `claudeCode` and variants in `opencode`.

For details, see [Built-in Agents: claudeCode, pi, codex, opencode, cursor, copilot](#6.2).

Sources: [src/AgentProvider.ts:1-30](), [src/AgentProvider.ts:100-106]()

---

# Page: AgentProvider Interface

# AgentProvider Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/skill-tool-call-log.md](.changeset/skill-tool-call-log.md)
- [README.md](README.md)
- [docs/agents/adding-an-agent-provider.md](docs/agents/adding-an-agent-provider.md)
- [docs/agents/adding-an-issue-tracker.md](docs/agents/adding-an-issue-tracker.md)
- [docs/guide/toc.json](docs/guide/toc.json)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)

</details>



The `AgentProvider` interface defines how Sandcastle interacts with different AI coding agents. It abstracts the specifics of each agent's CLI commands, environment requirements, and output formats, allowing the orchestration loop to remain agent-agnostic.

## The AgentProvider Interface

The `AgentProvider` interface ensures that any agent integrated into Sandcastle provides the necessary methods to build execution commands, parse streaming output, and manage session persistence.

| Property / Method | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique identifier for the provider (e.g., `"claude-code"`, `"pi"`). |
| `env` | `Record<string, string>` | Environment variables injected by this provider, merged at launch time. |
| `captureSessions` | `boolean` | Flag indicating if session capture is enabled for this provider. |
| `sessionStorage` | `AgentSessionStorage` | Interface for transferring session data between host and sandbox. |
| `buildPrintCommand` | `(options: AgentCommandOptions) => PrintCommand` | Constructs the shell command and optional `stdin` content to run the agent. |
| `buildInteractiveArgs` | `(options: AgentCommandOptions) => string[]` | (Optional) Constructs arguments for spawning the agent in an interactive TTY session. |
| `parseStreamLine` | `(line: string) => ParsedStreamEvent[]` | Parses a single line of stdout from the agent into structured events. |
| `parseSessionUsage` | `(content: string) => IterationUsage \| undefined` | (Optional) Parses token usage from captured session JSONL content. |

Sources: [src/AgentProvider.ts:36-79]()

### AgentCommandOptions
When generating commands, the provider receives `AgentCommandOptions`:
*   `prompt`: The processed string to send to the agent.
*   `dangerouslySkipPermissions`: A boolean flag (typically `true` in Sandcastle) that bypasses agent-side confirmation prompts for file/shell operations.
*   `resumeSession`: (Optional) A session ID used to resume a previous conversation instead of starting fresh.
*   `forkSession`: (Optional) When true alongside `resumeSession`, the agent should fork the session instead of mutating the original.

Sources: [docs/agents/adding-an-agent-provider.md:67-88]()

### PrintCommand and Stdin Handling
The `buildPrintCommand` method returns a `PrintCommand` object rather than a simple string.
*   `command`: The shell command to execute.
*   `stdin`: (Optional) Content to be piped into the process. This avoids the Linux 128 KB per-argument limit for large prompts by using standard input instead of argv.

Sources: [docs/agents/adding-an-agent-provider.md:67-88]()

Sources: [src/AgentProvider.ts:36-79]()

---

## Stream Parsing and Events

Agents communicate their progress and actions through stdout. The `Orchestrator` uses `parseStreamLine` to convert raw text into a series of `ParsedStreamEvent` objects.

### ParsedStreamEvent Types
*   `text`: Incremental thought or response text from the assistant.
*   `context_window`: Per-call context size statistics.
*   `tool_call`: A request to execute a specific tool (e.g., running a Bash command).
*   `result`: The final summarized output or answer from the agent.
*   `session_id`: An identifier emitted by the agent to track the current session.
*   `usage`: Token usage statistics emitted during the stream.
*   `error`: Failure messages emitted within the stream.

Sources: [src/AgentProvider.ts:36-53]()

### Tool Call Allowlist (`TOOL_ARG_FIELDS`)
To prevent the UI from being overwhelmed by raw JSON, Sandcastle uses an allowlist to extract the most relevant argument from a tool call for display purposes.

| Tool Name | Display Field |
| :--- | :--- |
| `Bash` | `command` |
| `WebSearch` | `query` |
| `WebFetch` | `url` |
| `Agent` | `description` |
| `Skill` | `skill` |

Sources: [src/AgentProvider.ts:100-106]()

Sources: [src/AgentProvider.ts:36-106]()

---

## Argv Size Guard and Special Constraints

Certain agents pass the prompt as a positional argv argument rather than using stdin. Because Linux enforces a per-argument limit (approx. 128 KiB), Sandcastle implements guard checks to throw a clear error if the prompt exceeds maximum allowed size limits.

Sources: [docs/agents/adding-an-agent-provider.md:19-20]()

---

## Adding a New Agent Provider

To integrate a new coding agent into Sandcastle, contributors must verify that the agent's CLI fulfills several core capabilities:
1. **Non-interactive run mode**: A flag (e.g., `--print` or `exec`) that runs the agent to completion.
2. **Prompt input**: Accepts prompts via `stdin` (preferred) or `argv`.
3. **Auto-approval flag**: A way to bypass interactive confirmation prompts since the agent runs inside an automated sandbox.
4. **Model selection**: A flag to specify the target model.
5. **Streaming JSON events**: Outputs structured log lines to stdout for real-time UI rendering and tool execution tracking.
6. **Filesystem-backed session storage**: Emits stable session IDs and maintains session files on disk to support resume/fork workflows.

Sources: [docs/agents/adding-an-agent-provider.md:12-46]()

---

## Integration in the Orchestration Loop

The `AgentProvider` is a critical dependency of the orchestration loop. It is used within the iteration loop to drive the agent's execution inside the sandbox.

### Agent Execution Data Flow

```mermaid
graph TD
    subgraph "OrchestratorLoop"
        ORC["orchestrate()"] --> INV["invokeAgent()"]
        INV --> EXEC["sandbox.exec()"]
    end

    subgraph "AgentProviderInterface"
        AP["AgentProviderImplementation"]
        BPC["buildPrintCommand()"]
        PSL["parseStreamLine()"]
    end

    INV -- "1. Get PrintCommand" --> BPC
    BPC -- "Returns { command, stdin }" --> EXEC
    
    EXEC -- "2. Stream Stdout Line" --> PSL
    PSL -- "3. ParsedStreamEvent[]" --> INV
    
    INV -- "4. UI Updates" --> DISP["DisplayService"]
```
Sources: [src/AgentProvider.ts:36-79](), [docs/agents/adding-an-agent-provider.md:67-88]()

### Agent-Sandbox Entity Mapping
This diagram bridges high-level agent concepts to the specific code entities used to manage them.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AGENT["AICodingAgent"]
        PROMPT["UserInstructions"]
        SESSION["ContextHistory"]
        TOOLS["ToolUseBashSearch"]
    end

    subgraph "CodeEntitySpace"
        AP_INT["AgentProvider"]
        ACO["AgentCommandOptions"]
        PC["PrintCommand"]
        PSE["ParsedStreamEvent"]
        TAF["TOOL_ARG_FIELDS"]
        ASS["AgentSessionStorage"]
    end

    AGENT --> AP_INT
    PROMPT --> ACO
    SESSION --> ACO
    SESSION --> ASS
    ACO --> PC
    TOOLS --> PSE
    PSE -- "filtered by" --> TAF
```
Sources: [src/AgentProvider.ts:36-106](), [docs/agents/adding-an-agent-provider.md:67-88]()

---

## Token Usage and Sessions

The interface supports granular tracking of agent performance and cost via `IterationUsage`.

### IterationUsage
The `IterationUsage` interface tracks token statistics such as input tokens, output tokens, and cache creation/read tokens for providers supporting prompt caching.

Sources: [src/run.ts:62-67]()

---

# Page: Built-in Agents: claudeCode, pi, codex, opencode, cursor, copilot

# Built-in Agents: claudeCode, pi, codex, opencode, cursor, copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/codex-effort-max.md](.changeset/codex-effort-max.md)
- [.changeset/modern-pi-package.md](.changeset/modern-pi-package.md)
- [README.md](README.md)
- [api-report/index.api.md](api-report/index.api.md)
- [docs/adr/0016-resume-requires-filesystem-backed-sessions.md](docs/adr/0016-resume-requires-filesystem-backed-sessions.md)
- [docs/adr/0022-opencode-resume-via-export-import.md](docs/adr/0022-opencode-resume-via-export-import.md)
- [docs/guide/agent-providers.md](docs/guide/agent-providers.md)
- [ideas/opencode-example-output.jsonl](ideas/opencode-example-output.jsonl)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)
- [tests/initAgents.test.ts](tests/initAgents.test.ts)

</details>



This page provides a technical deep dive into the six built-in agent providers supported by Sandcastle: Claude Code, Pi, Codex, OpenCode, Cursor, and Copilot. It covers their options types, effort and thinking levels, stream event shapes, session capture and resume support, `DEFAULT_MODEL` values, Dockerfile templates, and the agent registry.

---

## Overview of Agent Architecture

Sandcastle interacts with AI coding agents through the `AgentProvider` interface [src/AgentProvider.ts:20-37](). This interface abstracts CLI-specific invocation mechanics, command options, environment variables, stream parsing, and session storage handling for each agent implementation.

### The Agent Registry
During initialization via `sandcastle init`, the CLI uses an internal agent registry to scaffold the appropriate environment. This registry maps agent identifiers to their default models, factory functions, Dockerfile templates, and required environment variables [tests/initAgents.test.ts:56-93]().

### Agent to Code Entity Mapping
The following diagram bridges natural language agent names to their specific implementation entities, option types, and default model constants.

**Diagram: Agent Provider Mapping and Configuration Types**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["claude-code"]
        A2["pi"]
        A3["codex"]
        A4["opencode"]
        A5["cursor"]
        A6["copilot"]
    end

    subgraph "CodeEntitySpace"
        E1["claudeCode()"]
        E2["pi()"]
        E3["codex()"]
        E4["opencode()"]
        E5["cursor()"]
        E6["copilot()"]
        
        O1["ClaudeCodeOptions"]
        O2["PiOptions"]
        O3["CodexOptions"]
        O4["OpenCodeOptions"]
        O5["CursorOptions"]
        O6["CopilotOptions"]

        M1["DEFAULT_MODEL: claude-opus-4-8"]
        M2["DEFAULT_MODEL: claude-sonnet-4-6"]
        M3["DEFAULT_MODEL: gpt-5.4"]
        M4["DEFAULT_MODEL: opencode/big-pickle"]
        M5["DEFAULT_MODEL: composer-2"]
        M6["DEFAULT_MODEL: claude-sonnet-4.5"]
    end

    A1 --> E1
    A2 --> E2
    A3 --> E3
    A4 --> E4
    A5 --> E5
    A6 --> E6

    E1 -.-> O1
    E2 -.-> O2
    E3 -.-> O3
    E4 -.-> O4
    E5 -.-> O5
    E6 -.-> O6

    E1 -.-> M1
    E2 -.-> M2
    E3 -.-> M3
    E4 -.-> M4
    E5 -.-> M5
    E6 -.-> M6
```
Sources: [src/AgentProvider.ts:20-37](), [tests/initAgents.test.ts:56-93]()

---

## 1. Claude Code (`claudeCode`)

The `claudeCode()` provider wraps the Anthropic Claude Code CLI, serving as Sandcastle's primary and default agent provider.

*   **Factory / Options:** `claudeCode(model: string, options?: ClaudeCodeOptions)` [api-report/index.api.md:115-130]()
*   **Default Model:** `claude-opus-4-8` [tests/initAgents.test.ts:60]()
*   **Key Features & Configuration:**
    *   **Stream-JSON Output:** Configures the CLI with `--output-format stream-json` to receive structured newline-delimited JSON events [src/AgentProvider.test.ts:89]().
    *   **Effort Levels:** Supports `"low" | "medium" | "high" | "xhigh" | "max"` via `ClaudeCodeOptions.effort` (where `max` is Opus-only) [api-report/index.api.md:123]().
    *   **Permission Mode:** Supports `permissionMode` (`"default" | "acceptEdits" | "plan" | "auto" | "dontAsk" | "bypassPermissions"`) [api-report/index.api.md:125]().
    *   **Session Management:** Filesystem-backed session storage (`claudeHostSessionPath`, `claudeSandboxSessionPath`) supporting resume and fork workflows [src/SessionStore.js:5-30](), [api-report/index.api.md:133-136]().

Sources: [api-report/index.api.md:115-136](), [src/AgentProvider.test.ts:73-100](), [tests/initAgents.test.ts:56-62]()

---

## 2. Pi (`pi`)

The `pi()` provider integrates the Pi coding agent, which emits detailed event streams for tool executions and reasoning steps.

*   **Factory / Options:** `pi(model: string, options?: PiOptions)` [src/index.ts:66](), [src/index.ts:77]()
*   **Default Model:** `claude-sonnet-4-6` [tests/initAgents.test.ts:66]()
*   **Key Features & Configuration:**
    *   **Thinking Levels:** Configurable via `PiOptions.thinking` (`"off" | "minimal" | "low" | "medium" | "high" | "xhigh"`) [docs/guide/agent-providers.md:56]().
    *   **Session Resume:** Filesystem-backed session storage (`piSessionDirPath`, `findPiSessionOnHost`) supporting capture and resume [src/SessionStore.js:15-29]().

Sources: [src/index.ts:66](), [tests/initAgents.test.ts:63-68](), [docs/guide/agent-providers.md:46-60]()

---

## 3. Codex (`codex`)

The `codex()` provider utilizes OpenAI's Codex-based CLI tooling for advanced code generation tasks.

*   **Factory / Options:** `codex(model: string, options?: CodexOptions)` [api-report/index.api.md:144-159]()
*   **Default Model:** `gpt-5.4` [tests/initAgents.test.ts:72]()
*   **Key Features & Configuration:**
    *   **Approvals Reviewer:** Exposes `approvalsReviewer` (`"user" | "auto_review"`) in `CodexOptions` [api-report/index.api.md:150]().
    *   **Effort Level:** Supports `"low" | "medium" | "high" | "xhigh" | "max"` via `CodexOptions.effort` [api-report/index.api.md:153]/.
    *   **Session Management:** Filesystem rollout files under `~/.codex/sessions/` supporting capture and resume [docs/adr/0016-resume-requires-filesystem-backed-sessions.md:17](), [api-report/index.api.md:149-159]().

Sources: [api-report/index.api.md:144-159](), [tests/initAgents.test.ts:70-75](), [docs/adr/0016-resume-requires-filesystem-backed-sessions.md:1-24]()

---

## 4. OpenCode (`opencode`)

The `opencode()` provider is designed for open-weights reasoning tasks.

*   **Factory / Options:** `opencode(model: string, options?: OpenCodeOptions)` [api-report/index.api.md:1-200](), [src/index.ts:65]()
*   **Default Model:** `opencode/big-pickle` [tests/initAgents.test.ts:84]()
*   **Key Features & Configuration:**
    *   **Resume Mechanics:** Per ADR 0022, OpenCode supports resume through its CLI's own `opencode export` / `opencode import` commands, moving export JSON files rather than copying raw SQLite DB files [docs/adr/0022-opencode-resume-via-export-import.md:1-32]().

Sources: [tests/initAgents.test.ts:82-86](), [docs/adr/0022-opencode-resume-via-export-import.md:1-32]()

---

## 5. Cursor and Copilot (`cursor`, `copilot`)

These agents wrap the Cursor and GitHub Copilot CLI utilities. Due to limitations in their respective CLIs, they handle prompt delivery differently from stdin-based agents.

*   **Cursor Factory / Options:** `cursor(model: string, options?: CursorOptions)` [api-report/index.api.md:1-200](), [src/index.ts:64]()
*   **Copilot Factory / Options:** `copilot(model: string, options?: CopilotOptions)` [api-report/index.api.md:168-181]()
*   **Default Models:** `composer-2` (Cursor) [tests/initAgents.test.ts:78](), `claude-sonnet-4.5` (Copilot) [tests/initAgents.test.ts:90]().
*   **Argv Guard:** Both providers pass the prompt as a positional command-line argument rather than via `stdin`. Because operating systems enforce a per-argument limit (`ARG_MAX`), Sandcastle enforces an argv guard to prevent `spawn E2BIG` system crashes [src/AgentProvider.ts:36-135]().

Sources: [src/AgentProvider.ts:36-135](), [tests/initAgents.test.ts:76-92]()

---

## Implementation Details

### Data Flow: Stream Parsing Pipeline
The orchestration loop invokes `parseStreamLine` for every line of text emitted on standard output by the agent process.

**Diagram: Stream Parsing and Event Routing**
```mermaid
graph LR
    subgraph "AgentProcessContainer"
        P["stdoutStream"]
    end

    subgraph "HostOrchestration"
        O["orchestrate()"]
        L["parseStreamLine()"]
        B["TextDeltaBuffer"]
    end

    P -- "JSONL Event Line" --> O
    O -- "Line String" --> L
    L -- "ParsedStreamEvent" --> B
    B -- "Accumulated Text / Tool Call" --> O
```
Sources: [src/AgentProvider.ts:36-53]()

### The `TOOL_ARG_FIELDS` Allowlist
To surface live progress during execution, Sandcastle extracts tool calls from the stream using an allowlist mapping tool names to their primary display argument fields [src/AgentProvider.ts:100-106]().

| Tool Name | Display Argument Field | Code Mapping |
| :--- | :--- | :--- |
| `Bash` | `command` | `TOOL_ARG_FIELDS.Bash = "command"` [src/AgentProvider.ts:101]() |
| `WebSearch` | `query` | `TOOL_ARG_FIELDS.WebSearch = "query"` [src/AgentProvider.ts:102]() |
| `WebFetch` | `url` | `TOOL_ARG_FIELDS.WebFetch = "url"` [src/AgentProvider.ts:103]() |
| `Agent` | `description` | `TOOL_ARG_FIELDS.Agent = "description"` [src/AgentProvider.ts:104]() |
| `Skill` | `skill` | `TOOL_ARG_FIELDS.Skill = "skill"` [src/AgentProvider.ts:105]() |

Sources: [src/AgentProvider.ts:100-106]()

### Dockerfile Templates and UID Alignment
Each built-in agent has a corresponding Dockerfile template scaffolded by `InitService` [tests/initAgents.test.ts:56-93](). These templates ensure the agent CLI binary, `git`, `curl`, and other required runtimes are installed in the container image.

*   **UID/GID Alignment:** Container templates apply UID/GID matching to synchronize the container user with host filesystem permissions, preventing permission denied errors when mounting host worktrees [tests/initAgents.test.ts:155-160]().

Sources: [tests/initAgents.test.ts:56-160]()

---

# Page: Environment and Configuration

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sandcastle/.env.example](.sandcastle/.env.example)
- [.sandcastle/.gitignore](.sandcastle/.gitignore)
- [.sandcastle/Dockerfile](.sandcastle/Dockerfile)
- [docs/adr/0014-docker-uid-alignment-via-build-arg.md](docs/adr/0014-docker-uid-alignment-via-build-arg.md)
- [src/EnvResolver.ts](src/EnvResolver.ts)
- [src/testGlobalSetup.ts](src/testGlobalSetup.ts)

</details>



Sandcastle relies on a specific configuration directory and a structured environment variable resolution strategy to manage sandbox execution. All configuration, including the Dockerfile, prompt templates, and environment secrets, is localized within a `.sandcastle/` directory at the root of the host repository [src/EnvResolver.ts:68-85]().

For deep technical details, see the child pages:
- [Environment Resolution](#7.1)
- [Config Directory (.sandcastle/)](#7.2)

## Overview

Configuration in Sandcastle is designed to be repo-local. When initialized, Sandcastle scaffolds a `.sandcastle/` directory that contains everything needed to define the agent's environment. This directory acts as the source of truth for the Orchestration Engine, driving how the Sandbox Infrastructure is built and how the Agent Providers are configured.

### System Configuration Mapping

The following diagram maps the logical configuration concepts to their respective code entities and file locations, bridging natural language space to code entity space.

**Configuration Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Env["EnvironmentVariables"]
        ConfigDir["ConfigDirectory"]
        Auth["AuthTokens"]
        PromptSource["PromptSource"]
    end

    subgraph "CodeEntitySpace"
        RE["resolveEnv"]
        PEF["parseEnvFile"]
        SD[".sandcastle/"]
        SC_ENV[".sandcastle/.env"]
        PROC["process.env"]
        SC_PROMPT[pages/prompt.md]
    end

    Env --> RE
    RE --> PEF
    PEF --> SC_ENV
    RE --> PROC
    ConfigDir --> SD
    Auth --> SC_ENV
    PromptSource --> SC_PROMPT
```
Sources: [src/EnvResolver.ts:43-59](), [src/EnvResolver.ts:68-85]()

---

## Environment Resolution

Sandcastle uses a strict environment resolution strategy to ensure that secrets (such as API keys or tokens) are available to the agent without polluting the host environment or accidentally leaking repo-root secrets into the sandbox.

The core logic resides in `resolveEnv` [src/EnvResolver.ts:68-85](), which implements a precedence chain where `.sandcastle/.env` overrides `process.env`. Repo-root `.env` files are explicitly excluded from this resolution chain to isolate workspace configuration.

For details on the precedence chain, credential handling, and environment merging, see [Environment Resolution](#7.1).

### Resolution Logic Flow

```mermaid
flowchart TD
    Start["resolveEnv"] --> ReadSC[".sandcastle/.env exists"]
    ReadSC -- "No" --> Empty["Return empty object"]
    ReadSC -- "Yes" --> Parse["parseEnvFile"]
    Parse --> Loop["Iterate keys in .sandcastle/.env"]
    Loop --> ValCheck{"Value in file?"}
    ValCheck -- "Yes" --> Set["Use file value"]
    ValCheck -- "No" --> ProcCheck{"Exists in process.env?"}
    ProcCheck -- "Yes" --> SetProc["Use process.env value"]
    ProcCheck -- "No" --> Skip["Skip key"]
    Set --> Next["Next key"]
    SetProc --> Next
    Skip --> Next
    Next --> Loop
    Loop -- "Done" --> End["Return result object"]
```
Sources: [src/EnvResolver.ts:43-85]()

---

## Config Directory (.sandcastle/)

The `.sandcastle/` directory is the focal point of a Sandcastle-enabled repository. It contains the operational parameters for the sandbox, issue trackers, agent options, and package settings [.sandcastle/.gitignore:1-3]().

Key components of the directory include:
*   **Dockerfile / Containerfile**: Defines the agent's runtime environment, including UID/GID alignment [.sandcastle/Dockerfile:1-39]().
*   **prompt.md**: The default template used by the prompt pipeline.
*   **.env / .env.example**: Local environment definitions and dynamically generated example templates [.sandcastle/.env.example:1-2]().
*   **.gitignore**: Automatically configured to exclude `.env`, `logs/`, and `worktrees/` [.sandcastle/.gitignore:1-3]().
*   **worktrees/** and **logs/**: Managed subdirectories for execution workspaces and logs.

For a detailed breakdown of scaffolding behavior and directory layout, see [Config Directory (.sandcastle/)](#7.2).

| File/Folder | Purpose |
| :--- | :--- |
| `Dockerfile` | Customizes the Agent Provider's image with UID/GID alignment [.sandcastle/Dockerfile:18-26](). |
| `.env` | Stores local secrets; ignored by git [.sandcastle/.gitignore:1-1](). |
| `logs/` | Contains execution logs for display and stream events [.sandcastle/.gitignore:2-2](). |
| `worktrees/` | Working directories for active Sandbox sessions [.sandcastle/.gitignore:3-3](). |
| `prompt.md` | The base prompt for agent instructions. |

Sources: [.sandcastle/.gitignore:1-3](), [.sandcastle/Dockerfile:1-39](), [.sandcastle/.env.example:1-2](), [src/EnvResolver.ts:68-85]()

---

# Page: Environment Resolution

# Environment Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ClackDisplay.test.ts](src/ClackDisplay.test.ts)
- [src/ContextWindow.test.ts](src/ContextWindow.test.ts)
- [src/EnvResolver.ts](src/EnvResolver.ts)
- [src/SessionStore.windowsPath.test.ts](src/SessionStore.windowsPath.test.ts)
- [src/createSandbox.agentEnv.test.ts](src/createSandbox.agentEnv.test.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/mergeProviderEnv.test.ts](src/mergeProviderEnv.test.ts)
- [src/shutdownRegistry.test.ts](src/shutdownRegistry.test.ts)
- [src/testGlobalSetup.ts](src/testGlobalSetup.ts)

</details>



This leaf page documents the environment resolution subsystem in Sandcastle, implemented in `src/EnvResolver.ts` [src/EnvResolver.ts:1-85]() and `src/mergeProviderEnv.ts` [src/mergeProviderEnv.test.ts:1-66](). It covers the precedence chain (`.sandcastle/.env` > `process.env`), the exclusion of the repository root `.env` file, token and credential handling, and the composition of environment variables via `mergeProviderEnv`.

---

## Overview and Scope

Sandcastle utilizes a strict, opt-in environment loading mechanism. Rather than implicitly inheriting all variables from the host's runtime environment or a project-root `.env` file, Sandcastle targets only the configuration specified inside `.sandcastle/.env` [src/EnvResolver.ts:68-85](). This design ensures tenant isolation, prevents leakage of unrelated host-level secrets into execution sandboxes, and guarantees reproducible runs.

### The Precedence Chain

When `resolveEnv` processes a project directory, it enforces the following strict precedence rules:

1. **`.sandcastle/.env` (Explicit Definition):** If a variable key is explicitly defined in `.sandcastle/.env` with a non-empty value, that value is used [src/EnvResolver.ts:77-81]().
2. **`process.env` (Fallback):** If a variable key is declared in `.sandcastle/.env` with an empty value (e.g., `MY_TOKEN=`), Sandcastle falls back to the host's `process.env` [src/EnvResolver.ts:78-78]().
3. **Exclusion of Undeclared Keys:** Variables present in `process.env` that are *not* declared in `.sandcastle/.env` are omitted entirely from the resolved output [src/EnvResolver.ts:68-85]().
4. **Exclusion of Repository Root `.env`:** Any `.env` file located at the repository root (`<repoDir>/.env`) is explicitly ignored, preventing configuration pollution [src/EnvResolver.ts:68-85]().

Sources: [src/EnvResolver.ts:68-85](), [src/EnvResolver.test.ts:30-41]()

---

## Implementation Details

### `resolveEnv`

The core resolution logic is exported via `resolveEnv(repoDir: string)`, which returns an Effect yielding a record of resolved environment key-value pairs [src/EnvResolver.ts:68-85]().

**Execution Flow:**
1. Calls `parseEnvFile` targeting `join(repoDir, ".sandcastle", ".env")` [src/EnvResolver.ts:72-74]().
2. Iterates over all keys discovered in the parsed configuration [src/EnvResolver.ts:77-77]().
3. Evaluates `fileValue || (process.env[key] ?? "")` for each declared key [src/EnvResolver.ts:78-78]().
4. Retains the key in the result record only if a non-empty value is resolved [src/EnvResolver.ts:79-81]().

Sources: [src/EnvResolver.ts:68-85]()

### `parseEnvFile`

The private helper `parseEnvFile` handles parsing disk files formatted according to standard `.env` syntax [src/EnvResolver.ts:43-59]().

* **Error Resilience:** If the target `.env` file does not exist, `parseEnvFile` catches the file system error and yields an empty dictionary `({})` rather than failing the execution pipeline [src/EnvResolver.ts:48-53]().
* **Line Parsing Rules:**
  * Trims leading and trailing whitespace [src/EnvResolver.ts:31-31]().
  * Ignores empty lines and comment lines beginning with `#` [src/EnvResolver.ts:32-34]().
  * Splits on the first `=` delimiter to isolate key and value strings [src/EnvResolver.ts:35-40]().
  * **Quote Stripping:** Removes matching leading and trailing single (`'`) or double (`"`) quotes via `unquote` [src/EnvResolver.ts:13-27]().
  * **Escape Handling:** Unescapes standard control sequences (`\n`, `\r`, `\t`, `\\`) within double-quoted strings [src/EnvResolver.ts:24-26]().

Sources: [src/EnvResolver.ts:5-59](), [src/EnvResolver.test.ts:30-41]()

### `mergeProviderEnv`

Once environment variables are resolved from `.sandcastle/.env` and `process.env`, they must be combined with provider-specific environment variables contributed by the active Agent Provider and Sandbox Provider [src/mergeProviderEnv.test.ts:1-66]().

* **Conflict Validation:** `mergeProviderEnv` inspects `agentProviderEnv` and `sandboxProviderEnv` for overlapping keys. If both providers attempt to define the same environment variable, it immediately throws an Error to prevent ambiguous precedence [src/mergeProviderEnv.test.ts:41-56]().
* **Override Precedence:** Provider-level environment variables take precedence over the resolved environment variables (`resolvedEnv`) [src/mergeProviderEnv.test.ts:14-30]().

Sources: [src/mergeProviderEnv.test.ts:1-66]()

---

## Logic Visualization

### Environment Resolution Logic

```mermaid
graph TD
    Start["resolveEnv(repoDir)"] --> Read["parseEnvFile(.sandcastle/.env)"]
    Read --> Loop["For each Key in sandcastleEnv"]
    Loop --> CheckValue{"Value defined in file?"}
    CheckValue -- "Yes" --> UseFile["Use value from file"]
    CheckValue -- "No (Empty)" --> CheckProcess{"Exists in process.env?"}
    CheckProcess -- "Yes" --> UseProc["Use value from process.env"]
    CheckProcess -- "No" --> Skip["Skip Key"]
    UseFile --> Next["Next Key"]
    UseProc --> Next
    Skip --> Next
    Next --> Return["Return resolved record"]
```
Sources: [src/EnvResolver.ts:68-85]()

### Provider Merging Logic

```mermaid
graph TD
    A["resolvedEnv"] --> Merge["mergeProviderEnv"]
    B["sandboxProviderEnv"] --> Merge
    C["agentProviderEnv"] --> Merge
    Merge --> CheckOverlap{"Overlap between B and C?"}
    CheckOverlap -- "Yes" --> Err["Throw Error"]
    CheckOverlap -- "No" --> Final["Resulting Merged Env Record"]
```
Sources: [src/mergeProviderEnv.test.ts:41-56]()

### Code Entity Mapping (Part 1: Environment Resolution)

```mermaid
graph LR
    subgraph "Natural Language Space"
        APIKeys["API Keys & Tokens"]
        HostProcessEnv["System Environment Variables"]
        RootDotEnv["Repository Root .env"]
    end

    subgraph "Code Entity Space"
        SandcastleEnvFile["parseEnvFile(.sandcastle/.env)"]
        Resolver["resolveEnv(repoDir)"]
        HostEnvLookup["process.env"]
    end

    APIKeys --> SandcastleEnvFile
    RootDotEnv -- "Explicitly Excluded" --> Resolver
    HostProcessEnv --> HostEnvLookup
    SandcastleEnvFile --> Resolver
    HostEnvLookup --> Resolver
```
Sources: [src/EnvResolver.ts:43-85]()

### Code Entity Mapping (Part 2: Provider Environment Merging)

```mermaid
graph LR
    subgraph "Natural Language Space"
        AgentSpecificEnv["Agent Configuration Env"]
        SandboxContainerEnv["Sandbox Container Env"]
    end

    subgraph "Code Entity Space"
        ResolvedOutput["resolveEnv(repoDir)"]
        Merger["mergeProviderEnv"]
        AgentEnv["AgentProvider.env"]
        SandboxEnv["SandboxProvider.env"]
    end

    ResolvedOutput --> Merger
    AgentSpecificEnv --> AgentEnv
    SandboxContainerEnv --> SandboxEnv
    AgentEnv --> Merger
    SandboxEnv --> Merger
```
Sources: [src/EnvResolver.ts:68-85](), [src/mergeProviderEnv.test.ts:1-66]()

---

## Key Behaviors and Constraints

| Feature | Behavior |
| :--- | :--- |
| **Strict Filtering** | Only keys present in `.sandcastle/.env` are returned; unlisted `process.env` keys are never pulled [src/EnvResolver.ts:68-85](). |
| **Precedence** | Defined values in `.sandcastle/.env` always take precedence over `process.env` [src/EnvResolver.ts:77-81](). |
| **Root Isolation** | Repository root `.env` files are completely ignored under all circumstances [src/EnvResolver.ts:68-85](). |
| **Quote Processing** | Matching single and double quotes are stripped; interior or mismatched quotes are preserved verbatim [src/EnvResolver.ts:13-27](). |
| **Escape Sequences** | Double-quoted values support `\n`, `\r`, `\t`, and `\\` escape expansion [src/EnvResolver.ts:24-26](). |
| **Provider Collision Guard** | `mergeProviderEnv` throws an Error if `agentProviderEnv` and `sandboxProviderEnv` share any identical keys [src/mergeProviderEnv.test.ts:41-56](). |

Sources: [src/EnvResolver.ts:13-85](), [src/mergeProviderEnv.test.ts:1-66]()

---

# Page: Config Directory (.sandcastle/)

# Config Directory (.sandcastle/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sandcastle/.env.example](.sandcastle/.env.example)
- [.sandcastle/.gitignore](.sandcastle/.gitignore)
- [.sandcastle/Dockerfile](.sandcastle/Dockerfile)
- [docs/adr/0014-docker-uid-alignment-via-build-arg.md](docs/adr/0014-docker-uid-alignment-via-build-arg.md)
- [docs/agents/domain.md](docs/agents/domain.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [src/InitService.test.ts](src/InitService.test.ts)
- [src/InitService.ts](src/InitService.ts)
- [src/cli.ts](src/cli.ts)

</details>



The `.sandcastle/` directory serves as the local configuration, state, and scaffolding hub for any Sandcastle-enabled repository. It contains container definitions, task prompts, environment secrets, execution logs, and isolated worktree checkouts required to drive autonomous coding agents. Scaffolded via `sandcastle init` (`src/InitService.ts:scaffold`), this directory resides within version control, with specific exceptions for ephemeral directories and secret stores.

Sources: [src/InitService.ts:1-285]()

---

## Directory Structure and Scaffolding

The scaffolding engine initializes the `.sandcastle/` directory layout. Ephemeral runtime directories and sensitive secrets are explicitly excluded from version control via a generated `.gitignore` file [.sandcastle/.gitignore:1-3]().

| File/Folder | Purpose | Versioned? |
| :--- | :--- | :--- |
| `Dockerfile` / `Containerfile` | Defines the containerized system environment for the agent. | Yes |
| `prompt.md` | The primary instructions or task description template sent to the agent. | Yes |
| `main.mts` / `run.ts` | The entry point script executing the Sandcastle JS API (`run()`). | Yes |
| `.env.example` | Template declaring required environment variables for the chosen agent and issue tracker. | Yes |
| `.env` | Local secrets, personal access tokens, and API keys. | **No** |
| `.gitignore` | Excludes local state, logs, and worktrees from version control [.sandcastle/.gitignore:1-3](). | Yes |
| `logs/` | Structured execution logs captured when logging is active. | **No** |
| `worktrees/` | Physical git worktree checkouts used as sandbox mount targets [src/WorktreeManager.ts:24-34](). | **No** |
| `config.json` | Template-specific runtime configuration options (optional). | Yes |

Sources: [.sandcastle/.gitignore:1-3](), [src/WorktreeManager.ts:24-34]()

---

## Core Configuration Files

### Dockerfile
The sandbox `Dockerfile` is generated dynamically based on the selected `AgentEntry.dockerfileTemplate` [src/InitService.ts:195](). For standard agent providers (e.g., `claude-code`), it establishes:
- A base image such as `node:22-bookworm` [.sandcastle/Dockerfile:1]().
- System packages including `git`, `curl`, and `jq` [.sandcastle/Dockerfile:4-8]().
- Issue tracker tools injected via `{{ISSUE_TRACKER_TOOLS}}` placeholders during scaffolding [src/InitService.test.ts:71-75]().
- Build-time arguments `AGENT_UID` and `AGENT_GID` to align container file ownership with the host user [docs/adr/0014-docker-uid-alignment-via-build-arg.md:9-16]().
- User manipulation mapping the default base user to `agent` with numeric `USER ${AGENT_UID}:${AGENT_GID}` directives [.sandcastle/Dockerfile:25-26](), [docs/adr/0014-docker-uid-alignment-via-build-arg.md:18-27]().
- The `ENTRYPOINT ["sleep", "infinity"]` container contract [.sandcastle/Dockerfile:39]().

Sources: [.sandcastle/Dockerfile:1-39](), [src/InitService.test.ts:71-75](), [docs/adr/0014-docker-uid-alignment-via-build-arg.md:9-27]()

### prompt.md
The `prompt.md` file defines the prompt text passed to the agent during execution iterations. It supports host-side argument substitution (e.g., `{{KEY}}`) and sandbox-side shell expression evaluation (`` !`command` ``). For blank templates, `InitService` scaffolds baseline instructions containing explicit completion signals.

Sources: [src/InitService.ts:1-285]()

### Environment Files (`.env` and `.env.example`)
Environment configuration relies on two distinct files:
1. **`.env.example`**: Scaffolded to include required variables for the agent (e.g., `CLAUDE_CODE_OAUTH_TOKEN`, `CODEX_API_KEY`) and issue trackers (e.g., `GH_TOKEN`) [src/InitService.test.ts:79-142]().
2. **`.env`**: Created locally by the user to store active credentials and ignored via `.gitignore` [.sandcastle/.gitignore:1-3]().
3. **Resolution Precedence**: `resolveEnv` processes variables with strict precedence (`.sandcastle/.env` > `process.env`) [src/EnvResolver.ts:52-53](). Repository root `.env` files are explicitly ignored to prevent accidental credential leakage [src/EnvResolver.ts:54-55]().

Sources: [.sandcastle/.gitignore:1-3](), [src/InitService.test.ts:79-142](), [src/EnvResolver.ts:50-73]()

---

## State and Ephemeral Directories

### worktrees/
Managed by `WorktreeManager`, this directory stores physical git worktrees [src/WorktreeManager.ts:24-34]().
- **Path Layout**: `.sandcastle/worktrees/<name>/<timestamp>/` [src/WorktreeManager.ts:24-34]().
- **Purpose**: Provides isolated checkouts mounted directly into bind-mount or containerized sandboxes, protecting the user's main working tree from concurrent modifications.
- **Pruning**: Stale or orphaned checkouts are cleaned up via `pruneStale` routines [src/WorktreeManager.ts:114-124]().

### logs/
When execution logging is active, Sandcastle writes output artifacts to `.sandcastle/logs/`.
- **Naming Pattern**: `run-<timestamp>.log`.
- **Content**: Captures iteration events, tool invocations, and agent reasoning streams through the `FileDisplay` implementation [src/Display.ts:85-100]().

Sources: [src/WorktreeManager.ts:24-34](), [src/WorktreeManager.ts:114-124](), [src/Display.ts:85-100]()

---

## Scaffolding Engine & Template Detection

The initialization service (`InitService.ts`) inspects the host repository environment during `sandcastle init` to customize the scaffolded `.sandcastle/` layout.

Title: "InitService Scaffolding Data Flow"
```mermaid
graph TD
    HostEnv["HostEnvironment"] -->|"package.json"| ReadPkg["readHostPackageJson"]
    HostEnv -->|"lockfiles"| DetectPM["detectPackageManager"]
    ReadPkg --> DetectPM
    DetectPM --> CheckDep["hostHasDependency"]
    CheckDep --> Scaffold["scaffold"]
    
    AgentRegistry["AGENT_REGISTRY"] --> Scaffold
    IssueRegistry["ISSUE_TRACKER_REGISTRY"] --> Scaffold
    
    Scaffold --> OutDocker["Dockerfile"]
    Scaffold --> OutEnv[".env.example"]
    Scaffold --> OutPrompt["prompt.md / main.mts"]
    Scaffold --> OutGit[".gitignore"]
```
Sources: [src/InitService.ts:78-209](), [src/InitService.test.ts:63-142]()

### Package Manager Detection
`detectPackageManager` evaluates the host repository's `package.json` package manager field or scans lockfiles (`bun.lockb`, `bun.lock`, `pnpm-lock.yaml`, `yarn.lock`, `package-lock.json`) in priority order, defaulting to `npm` [src/InitService.ts:128-155](). `hostHasDependency` verifies whether template dependencies (such as `zod` for planner templates) are already declared in the host workspace [src/InitService.ts:193-209]().

Sources: [src/InitService.ts:128-209]()

---

## Configuration Logic to Code Mapping

This mapping associates natural language configuration entities within `.sandcastle/` with their corresponding code implementations across the codebase, bridging natural language spaces to code entities.

Title: "Natural Language to Code Entity Mapping for Config Directory"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
    ConfigDir["ConfigDirectory"]
    WorktreeStore["WorktreeStorage"]
    LogStore["LogStorage"]
    EnvSecrets["EnvironmentSecrets"]
    SandboxContainer["SandboxContainerDefinition"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    InitSvc["InitService.ts:scaffold"]
    WorktreeMgr["WorktreeManager.ts:WorktreeManager"]
    DisplaySvc["Display.ts:FileDisplay"]
    EnvRes["EnvResolver.ts:resolveEnv"]
    SandboxFac["SandboxFactory.ts:SandboxFactory"]
    end

    ConfigDir -->|"Scaffolded by"| InitSvc
    WorktreeStore -->|"Managed by"| WorktreeMgr
    LogStore -->|"Captured by"| DisplaySvc
    EnvSecrets -->|"Resolved by"| EnvRes
    SandboxContainer -->|"Configured by"| SandboxFac
```
Sources: [src/InitService.ts:1-285](), [src/WorktreeManager.ts:24-34](), [src/Display.ts:85-100](), [src/EnvResolver.ts:50-73](), [src/SandboxFactory.ts:1-20]()

---

# Page: Templates and Orchestration Patterns

# Templates and Orchestration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/merge-gate-branch-ahead.md](.changeset/merge-gate-branch-ahead.md)
- [src/templates.ts](src/templates.ts)
- [src/templates/blank/main.mts](src/templates/blank/main.mts)
- [src/templates/parallel-planner-with-review/main.mts](src/templates/parallel-planner-with-review/main.mts)
- [src/templates/parallel-planner/main.mts](src/templates/parallel-planner/main.mts)
- [src/templates/sequential-reviewer/main.mts](src/templates/sequential-reviewer/main.mts)
- [src/templates/simple-loop/main.mts](src/templates/simple-loop/main.mts)

</details>



Sandcastle provides five built-in templates via the `sandcastle init` command [src/templates.ts:1-26](). These templates range from minimal scaffolds to complex, multi-agent orchestration patterns. Each template includes a `main.mts` file that uses the programmatic `run()` or `createSandbox()` APIs to drive the agent(s) and a set of `prompt.md` files that define agent behavior. Additionally, Sandcastle uses sophisticated self-hosted agent workflows under `.sandcastle/agent-workflows/` for its own development.

### Template Architecture Overview

The templates are scaffolded into the `.sandcastle/` directory of a repository. Each template (except `blank`) typically configures `copyToWorktree: ["node_modules"]` and an `onSandboxReady` hook to run `npm install`, ensuring the environment is ready for the agent [src/templates/simple-loop/main.mts:35-49](), [src/templates/parallel-planner/main.mts:60-70](), [src/templates/sequential-reviewer/main.mts:35-44](), [src/templates/parallel-planner-with-review/main.mts:67-74](). Planners also include dependencies like `zod` to facilitate structured output parsing on the host [src/templates/parallel-planner/main.mts:24-34]().

#### Pattern Complexity Matrix

| Template | Orchestration Style | Agents Involved | Complexity |
| :--- | :--- | :--- | :--- |
| **Blank** | Single-shot / Custom [src/templates/blank/main.mts:1-12]() | 1 | Low |
| **Simple Loop** | Sequential Iteration [src/templates/simple-loop/main.mts:8-50]() | 1 | Low |
| **Sequential Reviewer** | Multi-phase (Serial) [src/templates/sequential-reviewer/main.mts:1-117]() | 2 (Implementer, Reviewer) | Medium |
| **Parallel Planner** | Multi-phase (Concurrent) [src/templates/parallel-planner/main.mts:1-216]() | 3+ (Planner, Implementers, Merger) | High |
| **Parallel Planner with Review** | Concurrent + Per-branch Review [src/templates/parallel-planner-with-review/main.mts:1-244]() | 4+ (Planner, Implementer, Reviewer, Merger) | Very High |

Sources: [src/templates/blank/main.mts:1-12](), [src/templates/simple-loop/main.mts:8-50](), [src/templates/sequential-reviewer/main.mts:1-117](), [src/templates/parallel-planner/main.mts:1-216](), [src/templates/parallel-planner-with-review/main.mts:1-244]()

---

### Mapping Orchestration to Code Entities

The following diagrams bridge high-level orchestration concepts to the specific code entities and files generated by `sandcastle init`.

**Orchestration Logic Flow to Code Entities**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    [PlannerAgent] -->|OutputsPlan| [PlanJSON]
    [ImplementerAgent] -->|WritesCode| [GitCommits]
    [ReviewerAgent] -->|InspectsDiff| [BranchDiff]
  end

  subgraph "CodeEntitySpace"
    [src_templates_parallel_planner_main_mts] -->|uses| [run]
    [src_templates_parallel_planner_with_review_main_mts] -->|uses| [createSandbox]
    [planSchema] -->|validates| [Output_object]
  end
```
Sources: [src/templates/parallel-planner/main.mts:88-106](), [src/templates/parallel-planner-with-review/main.mts:135-155]()

**Template File Association**
```mermaid
graph LR
  subgraph "InitService"
    [InitService_ts] -->|scaffolds| [TemplateFiles]
  end

  subgraph "TemplateFiles"
    [src_templates_blank_main_mts]
    [src_templates_simple_loop_main_mts]
    [src_templates_sequential_reviewer_main_mts]
    [src_templates_parallel_planner_main_mts]
    [src_templates_parallel_planner_with_review_main_mts]
  end
```
Sources: [src/templates/blank/main.mts:1-12](), [src/templates/simple-loop/main.mts:8-50](), [src/templates/sequential-reviewer/main.mts:24-63](), [src/templates/parallel-planner/main.mts:22-35](), [src/templates/parallel-planner-with-review/main.mts:24-38]()

---

### Available Templates

#### [Blank and Simple Loop Templates](#8.1)
- Covers the `blank` template (minimal `prompt.md` + `main.mts` scaffold) [src/templates/blank/main.mts:1-12](), [src/templates.ts:1-26]() and the `simple-loop` template (single agent iterating through issues, `promptFile`, `maxIterations`, `copyToWorktree`, `onSandboxReady`, shell expression patterns) [src/templates/simple-loop/main.mts:8-50]().
For details, see [Blank and Simple Loop Templates](#8.1).

#### [Sequential Reviewer Template](#8.2)
- Documents the `sequential-reviewer` template: a two-phase implement-then-review loop with a dedicated branch, `{{BRANCH}}` prompt arg, `CODING_STANDARDS.md`, and how `implement.branch` is threaded between phases [src/templates/sequential-reviewer/main.mts:1-117]().
For details, see [Sequential Reviewer Template](#8.2).

#### [Parallel Planner Templates](#8.3)
- Documents the `parallel-planner` and `parallel-planner-with-review` templates: Plan→Execute(→Review)→Merge workflow, the `<plan>` JSON output, parallel implementers with `Promise.allSettled` and `MAX_PARALLEL`, merger agent, and prompt placeholders like `{{ISSUE_NUMBER}}`, `{{BRANCHES}}`, `{{ISSUES}}` [src/templates/parallel-planner/main.mts:1-216](), [src/templates/parallel-planner-with-review/main.mts:1-244]().
For details, see [Parallel Planner Templates](#8.3).

#### [Self-Hosted Agent Workflows (.sandcastle/agent-workflows)](#8.4)
- Documents how Sandcastle develops itself: the `.sandcastle/agent-workflows/` scripts (explore, implement, implement-pr, review, update-branch, shared helpers) and the `.sandcastle/run.ts` parallel planner harness, prompts, and extraction schemas.
For details, see [Self-Hosted Agent Workflows (.sandcastle/agent-workflows)](#8.4).

---

### Template Scaffolding Logic

Templates are entirely self-contained units that depend exclusively on the published `@ai-hero/sandcastle` package and do not share code internally. They are instantiated in repositories during initialization to provide robust starting points for custom orchestration.

**Sources:**
- [src/templates.ts:1-26]() - SKELETON_PROMPT definition.
- [src/templates/blank/main.mts:1-12]() - Blank template implementation.
- [src/templates/simple-loop/main.mts:8-50]() - Simple loop template implementation.
- [src/templates/sequential-reviewer/main.mts:1-117]() - Sequential reviewer template implementation.
- [src/templates/parallel-planner/main.mts:1-216]() - Parallel planner template implementation.
- [src/templates/parallel-planner-with-review/main.mts:1-244]() - Parallel planner with review template implementation.

---

# Page: Blank and Simple Loop Templates

# Blank and Simple Loop Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/merge-gate-branch-ahead.md](.changeset/merge-gate-branch-ahead.md)
- [.sandcastle/plan-prompt.md](.sandcastle/plan-prompt.md)
- [src/templates/blank/main.mts](src/templates/blank/main.mts)
- [src/templates/blank/prompt.md](src/templates/blank/prompt.md)
- [src/templates/blank/template.json](src/templates/blank/template.json)
- [src/templates/parallel-planner-with-review/implement-prompt.md](src/templates/parallel-planner-with-review/implement-prompt.md)
- [src/templates/parallel-planner-with-review/main.mts](src/templates/parallel-planner-with-review/main.mts)
- [src/templates/parallel-planner-with-review/merge-prompt.md](src/templates/parallel-planner-with-review/merge-prompt.md)
- [src/templates/parallel-planner-with-review/plan-prompt.md](src/templates/parallel-planner-with-review/plan-prompt.md)
- [src/templates/parallel-planner/implement-prompt.md](src/templates/parallel-planner/implement-prompt.md)
- [src/templates/parallel-planner/main.mts](src/templates/parallel-planner/main.mts)
- [src/templates/parallel-planner/merge-prompt.md](src/templates/parallel-planner/merge-prompt.md)
- [src/templates/parallel-planner/plan-prompt.md](src/templates/parallel-planner/plan-prompt.md)
- [src/templates/sequential-reviewer/implement-prompt.md](src/templates/sequential-reviewer/implement-prompt.md)
- [src/templates/sequential-reviewer/main.mts](src/templates/sequential-reviewer/main.mts)
- [src/templates/simple-loop/main.mts](src/templates/simple-loop/main.mts)
- [src/templates/simple-loop/prompt.md](src/templates/simple-loop/prompt.md)
- [src/templates/simple-loop/template.json](src/templates/simple-loop/template.json)

</details>



This page covers the two fundamental orchestration templates provided by Sandcastle: the `blank` template for custom scripts and the `simple-loop` template for autonomous issue-solving loops.

Sources: [src/templates/blank/main.mts:1-12](), [src/templates/simple-loop/main.mts:1-50]()

---

## 1. Blank Template

The `blank` template provides a minimal scaffold designed for developers who want a clean slate to build custom orchestration logic without pre-defined issue-tracking or multi-phase workflows. It supplies the minimum viable configuration to execute a Sandcastle agent against a codebase.

### Purpose and Scope

The primary goal of the `blank` template is to expose a functional `main.mts` [src/templates/blank/main.mts:1-12]() and `prompt.md` [src/templates/blank/prompt.md:1-12]() that adhere to Sandcastle's prompt structure conventions while remaining entirely unopinionated about task execution.

Use this template when:
- Executing a specific, one-off task for an agent.
- Building a custom orchestration script from scratch.
- Experimenting with `run()` options without multi-phase complexity.

Sources: [src/templates/blank/main.mts:1-12](), [src/templates/blank/prompt.md:1-12]()

### Implementation Details

The template is scaffolded into the `.sandcastle/` directory during initialization and consists of two primary files:

#### 1. The Orchestration Script (`main.mts`)
The `main.mts` file invokes the top-level `run` function [src/templates/blank/main.mts:8-12]() by importing providers from `@ai-hero/sandcastle` and the Docker sandbox provider from `@ai-hero/sandcastle/sandboxes/docker` [src/templates/blank/main.mts:1-2](). It defaults to `claude-opus-4-8` for advanced reasoning and `docker()` for container isolation [src/templates/blank/main.mts:8-12]().

#### 2. The Prompt Scaffold (`prompt.md`)
The `prompt.md` file defines a clean, modular layout for agent instructions [src/templates/blank/prompt.md:1-12]().

| Section | Purpose |
| :--- | :--- |
| `# Context` | Houses dynamic data injections via shell expressions (e.g., `!command`) evaluated inside the sandbox [src/templates/blank/prompt.md:1-4](). |
| `# Task` | Defines the specific instructions or objectives for the agent [src/templates/blank/prompt.md:6-9](). |
| `# Done` | Provides instructions on signaling early termination via `<promise>COMPLETE</promise>` [src/templates/blank/prompt.md:10-12](). |

Sources: [src/templates/blank/main.mts:1-12](), [src/templates/blank/prompt.md:1-12]()

### Blank Template: Natural Language to Code Mapping

Diagram: Blank Template Architecture Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        BP_TASK["prompt.md # Task Section"]
        BP_DONE["prompt.md <promise>COMPLETE</promise>"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B_RUN["index.ts run()"]
        B_ORCH["Orchestrator.ts orchestrate()"]
        B_DOCKER["docker.ts BindMountSandboxProvider"]
    end

    BP_TASK --> B_RUN
    B_RUN --> B_ORCH
    B_ORCH --> B_DOCKER
    BP_DONE -->|signals_completion| B_ORCH
```

Sources: [src/templates/blank/main.mts:1-12](), [src/templates/blank/prompt.md:1-12]()

---

## 2. Simple Loop Template

The `simple-loop` template implements a single-agent autonomous worker that iterates through a backlog (such as GitHub issues) sequentially until `maxIterations` is reached or work is exhausted [src/templates/simple-loop/main.mts:4-50]().

### Core Features

*   **Single Agent Iteration**: Configures `maxIterations` in the `run()` call to process multiple tasks within a session [src/templates/simple-loop/main.mts:27]().
*   **Dynamic Context Injection**: Utilizes shell expressions in `prompt.md` to retrieve issue lists via `{{LIST_TASKS_COMMAND}}` and recent git commits at the start of each iteration [src/templates/simple-loop/prompt.md:5-11]().
*   **Completion Signaling**: Terminates execution early when the agent outputs `<promise>COMPLETE</promise>` [src/templates/simple-loop/prompt.md:51-53]().
*   **Worktree Optimization**: Employs `copyToWorktree: ["node_modules"]` combined with `onSandboxReady` hooks to optimize dependency setup [src/templates/simple-loop/main.mts:35-49]().

Sources: [src/templates/simple-loop/main.mts:8-50](), [src/templates/simple-loop/prompt.md:1-53]()

### Data Flow and Execution Architecture

The execution engine evaluates backticked shell expressions inside the sandbox prior to dispatching the prompt to the agent.

Diagram: Simple Loop Execution Sequence
```mermaid
sequenceDiagram
    participant mainMts as "main.mts"
    participant runFn as "run()"
    participant orchestrator as "Orchestrator"
    participant sandbox as "DockerSandbox"
    participant agent as "AgentProvider"

    mainMts->>runFn: "Invoke run() with promptFile"
    runFn->>orchestrator: "Initialize orchestrate()"
    loop "maxIterations"
        orchestrator->>sandbox: "preprocessPrompt(): exec('{{LIST_TASKS_COMMAND}}')"
        sandbox-->>orchestrator: "Return open issues"
        orchestrator->>agent: "Send prompt with fresh context"
        agent->>sandbox: "Execute edits and tests"
        agent->>sandbox: "Commit changes (RALPH: ...)"
        agent->>sandbox: "Close issue ({{CLOSE_TASK_COMMAND}})"
        agent-->>orchestrator: "Signal <promise>COMPLETE</promise>"
    end
    orchestrator-->>mainMts: "Return RunResult"
```

Sources: [src/templates/simple-loop/main.mts:8-50](), [src/templates/simple-loop/prompt.md:1-53]()

### Configuration Patterns

The `simple-loop` configuration relies on specific `RunOptions` defined in `main.mts`:

| Option | Implementation Role |
| :--- | :--- |
| `branchStrategy` | Configured as `{ type: "merge-to-head" }` to isolate work on a temporary branch and merge back upon completion [src/templates/simple-loop/main.mts:29-33](). |
| `promptFile` | Points to `./.sandcastle/prompt.md` [src/templates/simple-loop/main.mts:22](). |
| `maxIterations` | Sets the iteration ceiling (default: 3) [src/templates/simple-loop/main.mts:27](). |
| `copyToWorktree` | Syncs `node_modules` from host to worktree [src/templates/simple-loop/main.mts:39](). |
| `hooks` | Defines `onSandboxReady` to run `npm install` post-sync [src/templates/simple-loop/main.mts:42-49](). |

Sources: [src/templates/simple-loop/main.mts:8-50]()

### Natural Language to Code Entity Space Mapping

The following diagram bridges the natural language prompt structures with their corresponding TypeScript execution entities in the codebase.

Diagram: Natural Language to Code Entity Space Mapping
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        P_TASK["prompt.md # Task Section"]
        P_DONE["prompt.md <promise>COMPLETE</promise>"]
        P_SHELL["prompt.md !`{{LIST_TASKS_COMMAND}}`"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ORCH["Orchestrator.ts orchestrate()"]
        PROC["PromptPreprocessor.ts preprocessPrompt()"]
        SIGNAL["CompletionSignal Detection Logic"]
        DOCKER["docker.ts BindMount / Isolated Provider"]
        RUN_API["index.ts run()"]
        HOOKS["SandboxLifecycle.ts onSandboxReady"]
    end

    P_TASK --> RUN_API
    RUN_API --> ORCH
    P_SHELL --> PROC
    PROC -->|exec| DOCKER
    P_DONE --> SIGNAL
    SIGNAL -->|terminates_loop| ORCH
    HOOKS -->|setup| DOCKER
```

Sources: [src/templates/simple-loop/main.mts:8-50](), [src/templates/simple-loop/prompt.md:5-53]()

### Prompt Structure and Execution Rules

The scaffolded prompt enforces strict procedural rules for the agent:
1.  **Priority Order**: Bug fixes take precedence over tracer bullets, polish, and refactors [src/templates/simple-loop/prompt.md:19-24]().
2.  **Workflow Lifecycle**: Mandates explicit exploration, planning, execution via Red-Green-Refactor, verification, committing, and issue closure [src/templates/simple-loop/prompt.md:30-40]().
3.  **Commit Conventions**: Requires a `RALPH:` prefix and structured metadata regarding decisions and file changes [src/templates/simple-loop/prompt.md:34-39]().
4.  **Task Closure**: Instructs issue closure using `{{CLOSE_TASK_COMMAND}}` only after verification tests pass [src/templates/simple-loop/prompt.md:40]().

Sources: [src/templates/simple-loop/prompt.md:1-53](), [src/templates/simple-loop/template.json:1-4]()

---

# Page: Sequential Reviewer Template

# Sequential Reviewer Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/merge-gate-branch-ahead.md](.changeset/merge-gate-branch-ahead.md)
- [src/templates/blank/main.mts](src/templates/blank/main.mts)
- [src/templates/parallel-planner-with-review/CODING_STANDARDS.md](src/templates/parallel-planner-with-review/CODING_STANDARDS.md)
- [src/templates/parallel-planner-with-review/implement-prompt.md](src/templates/parallel-planner-with-review/implement-prompt.md)
- [src/templates/parallel-planner-with-review/main.mts](src/templates/parallel-planner-with-review/main.mts)
- [src/templates/parallel-planner-with-review/merge-prompt.md](src/templates/parallel-planner-with-review/merge-prompt.md)
- [src/templates/parallel-planner-with-review/review-prompt.md](src/templates/parallel-planner-with-review/review-prompt.md)
- [src/templates/parallel-planner/implement-prompt.md](src/templates/parallel-planner/implement-prompt.md)
- [src/templates/parallel-planner/main.mts](src/templates/parallel-planner/main.mts)
- [src/templates/parallel-planner/merge-prompt.md](src/templates/parallel-planner/merge-prompt.md)
- [src/templates/sequential-reviewer/CODING_STANDARDS.md](src/templates/sequential-reviewer/CODING_STANDARDS.md)
- [src/templates/sequential-reviewer/implement-prompt.md](src/templates/sequential-reviewer/implement-prompt.md)
- [src/templates/sequential-reviewer/main.mts](src/templates/sequential-reviewer/main.mts)
- [src/templates/sequential-reviewer/review-prompt.md](src/templates/sequential-reviewer/review-prompt.md)
- [src/templates/simple-loop/main.mts](src/templates/simple-loop/main.mts)
- [src/templates/simple-loop/prompt.md](src/templates/simple-loop/prompt.md)
- [src/templates/simple-loop/template.json](src/templates/simple-loop/template.json)

</details>



The `sequential-reviewer` template implements a two-phase "Implement-then-Review" orchestration pattern [src/templates/sequential-reviewer/main.mts:1-17](). It is designed for workflows that require a quality gate, where one agent (the **Implementer**) performs the primary coding task and a second agent (the **Reviewer**) audits the changes, suggests refinements, or fixes bugs before the cycle concludes.

## Overview

This template is a middle-complexity option between the `simple-loop` (single agent, no review) and the `parallel-planner` (multi-agent, concurrent execution) [src/templates/sequential-reviewer/main.mts:15-17](). It processes issues by ensuring that every piece of code produced is seen by a separate model invocation specifically tasked with critique and refinement [src/templates/sequential-reviewer/main.mts:1-11]().

### The Two-Phase Workflow

1.  **Phase 1: Implement**: A model agent picks an open issue, works on a dedicated branch, and implements the fix using a Red-Green-Refactor (RGR) approach [src/templates/sequential-reviewer/implement-prompt.md:32-33](). It signals completion via `<promise>COMPLETE</promise>` [src/templates/sequential-reviewer/implement-prompt.md:53]().
2.  **Phase 2: Review**: A second model agent is spawned on the **same branch** [src/templates/sequential-reviewer/main.mts:56-63](). It receives the branch name via the `BRANCH` prompt argument and uses shell expressions to inspect the diff between the feature branch and the target branch [src/templates/sequential-reviewer/review-prompt.md:3-9]().

Sources: [src/templates/sequential-reviewer/main.mts:1-17](), [src/templates/sequential-reviewer/implement-prompt.md:1-53](), [src/templates/sequential-reviewer/review-prompt.md:1-55]()

## Data Flow and Branch Threading

The technical core of this template is the use of a shared sandbox handle created via `createSandbox()` to maintain state across multiple execution phases [src/templates/sequential-reviewer/main.mts:56-63]().

### Shared Sandbox Lifecycle
Unlike the `simple-loop` which uses one-shot execution, the `sequential-reviewer` establishes a stable environment on a specific branch.

1.  **Branch Generation**: A unique branch name is generated to isolate the feature work: `sandcastle/sequential-reviewer/${Date.now()}` [src/templates/sequential-reviewer/main.mts:54]().
2.  **Persistence**: The sandbox object persists the git state. When Phase 1 completes, the branch remains checked out with the Implementer's commits [src/templates/sequential-reviewer/main.mts:79-84]().
3.  **Threading**: The `branch` variable is passed into the Reviewer's prompt arguments (`promptArgs: { BRANCH: branch }`) to ensure it inspects the correct diff [src/templates/sequential-reviewer/main.mts:103-111]().

### Logic Flow Diagram

**Sequential Reviewer Data Flow**

```mermaid
graph TD
    subgraph "MainLoop"
        A["GenerateBranchName"] --> B["createSandbox"]
        B --> C["runImplementerPhase"]
        
        subgraph "Phase1Implementer"
            C --> D["AgentCommitChanges"]
            D --> E["SignalComplete"]
        end
        
        E --> F{"HasCommits"}
        F -- "No" --> G["CloseSandbox"]
        F -- "Yes" --> H["runReviewerPhase"]
        
        subgraph "Phase2Reviewer"
            H --> I["substitutePromptArgs"]
            I --> J["GitDiffExecution"]
            J --> K["AgentRefinesOrApproves"]
        end
        
        K --> G
    end
```

Sources: [src/templates/sequential-reviewer/main.mts:50-116](), [src/templates/sequential-reviewer/implement-prompt.md:34-40](), [src/templates/sequential-reviewer/review-prompt.md:1-55]()

## Implementation Details

### Configuration Components

| Component | Responsibility | Purpose |
| :--- | :--- | :--- |
| **Implementer Prompt** | Task Selection | Uses `{{LIST_TASKS_COMMAND}}` to find work [src/templates/sequential-reviewer/implement-prompt.md:5]() |
| **Implementer Workflow** | Execution | Follows RGR (Red-Green-Refactor) and verifies with tests [src/templates/sequential-reviewer/implement-prompt.md:32-33]() |
| **Reviewer Prompt** | Quality Gate | Inspects `git diff` and enforces `CODING_STANDARDS.md` [src/templates/sequential-reviewer/review-prompt.md:9-41]() |
| **Coding Standards** | Guidelines | Loaded during code review via `@.sandcastle/CODING_STANDARDS.md` [src/templates/sequential-reviewer/CODING_STANDARDS.md:1-27]() |

### Code Entity Mapping: Natural Language to Orchestration

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P1["WorkOnIssuesInOrder"]
        P2["ReviewCodeChangesOnBranch"]
        P3["FollowCodingStandards"]
    end

    subgraph "CodeEntitySpace"
        M1["createSandbox"]
        R1["implementerPromptMd"]
        R2["reviewPromptMd"]
        PA["substitutePromptArgs"]
        CS["CODING_STANDARDS.md"]
    end

    P1 -.-> R1
    P2 -.-> R2
    P3 -.-> CS
    M1 --> R1
    R1 -- "branchPersistence" --> R2
    PA -- "promptArgSubstitution" --> P2
```

Sources: [src/templates/sequential-reviewer/main.mts:56-63](), [src/templates/sequential-reviewer/implement-prompt.md:17-26](), [src/templates/sequential-reviewer/review-prompt.md:3-41](), [src/templates/sequential-reviewer/CODING_STANDARDS.md:1-27]()

## Reviewer Capabilities and Standards

The Reviewer agent is an active participant in the development process. Its prompt grants it the authority to:

1.  **Analyze**: Evaluate code clarity, complexity, and security [src/templates/sequential-reviewer/review-prompt.md:19-33]().
2.  **Apply Standards**: The reviewer is specifically instructed to follow project-specific standards defined in `@.sandcastle/CODING_STANDARDS.md`. This file is a markdown scaffold provided by the template for users to customize [src/templates/sequential-reviewer/CODING_STANDARDS.md:1-27]() [src/templates/sequential-reviewer/review-prompt.md:41]().
3.  **Correct**: If improvements are found, the agent makes changes directly on the feature branch [src/templates/sequential-reviewer/review-prompt.md:49]().
4.  **Verify**: It must run tests and type checking to ensure refinements didn't break functionality before committing [src/templates/sequential-reviewer/review-prompt.md:50-51]().

The reviewer is explicitly restricted by the "Preserve functionality" rule — it must not change the external behavior of the code [src/templates/sequential-reviewer/review-prompt.md:43]().

Sources: [src/templates/sequential-reviewer/review-prompt.md:1-55](), [src/templates/sequential-reviewer/CODING_STANDARDS.md:1-27]()

---

# Page: Parallel Planner Templates

# Parallel Planner Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/merge-gate-branch-ahead.md](.changeset/merge-gate-branch-ahead.md)
- [.sandcastle/plan-prompt.md](.sandcastle/plan-prompt.md)
- [src/templates/blank/main.mts](src/templates/blank/main.mts)
- [src/templates/blank/prompt.md](src/templates/blank/prompt.md)
- [src/templates/blank/template.json](src/templates/blank/template.json)
- [src/templates/parallel-planner-with-review/CODING_STANDARDS.md](src/templates/parallel-planner-with-review/CODING_STANDARDS.md)
- [src/templates/parallel-planner-with-review/main.mts](src/templates/parallel-planner-with-review/main.mts)
- [src/templates/parallel-planner-with-review/plan-prompt.md](src/templates/parallel-planner-with-review/plan-prompt.md)
- [src/templates/parallel-planner-with-review/review-prompt.md](src/templates/parallel-planner-with-review/review-prompt.md)
- [src/templates/parallel-planner/main.mts](src/templates/parallel-planner/main.mts)
- [src/templates/parallel-planner/plan-prompt.md](src/templates/parallel-planner/plan-prompt.md)
- [src/templates/sequential-reviewer/CODING_STANDARDS.md](src/templates/sequential-reviewer/CODING_STANDARDS.md)
- [src/templates/sequential-reviewer/main.mts](src/templates/sequential-reviewer/main.mts)
- [src/templates/sequential-reviewer/review-prompt.md](src/templates/sequential-reviewer/review-prompt.md)
- [src/templates/simple-loop/main.mts](src/templates/simple-loop/main.mts)

</details>



## Purpose and Scope

This document details Sandcastle's parallel planner orchestration templates: `parallel-planner` (`src/templates/parallel-planner/main.mts`) and `parallel-planner-with-review` (`src/templates/parallel-planner-with-review/main.mts`). It covers the multi-phase Plan → Execute (→ Review) → Merge workflow, `<plan>` JSON output extraction via Zod schemas, concurrent execution using `Promise.allSettled`, branch gating with `isAheadOfHead`, and prompt argument resolution (`{{TASK_ID}}`, `{{ISSUE_TITLE}}`, `{{BRANCH}}`, `{{BRANCHES}}`, `{{ISSUES}}`).

Sources: [src/templates/parallel-planner/main.mts:1-18](), [src/templates/parallel-planner-with-review/main.mts:1-18]()

---

## 1. Template Variants: `parallel-planner` vs `parallel-planner-with-review`

Sandcastle provides two variations of the parallel planning architecture:

1. **`parallel-planner`**: A three-phase template (Plan → Execute → Merge). An Opus agent builds a dependency graph, Sonnet agents execute tasks in parallel on dedicated branches using `sandcastle.run()`, and completed branches are merged back [src/templates/parallel-planner/main.mts:1-14]().
2. **`parallel-planner-with-review`**: A four-phase template (Plan → Execute + Review → Merge). It uses `sandcastle.createSandbox()` to bind an implementer and a reviewer to the same sandbox and branch instance. If the implementer produces commits (`implement.commits.length > 0`), a reviewer agent inspects the code in the same environment before merge [src/templates/parallel-planner-with-review/main.mts:3-14](), [src/templates/parallel-planner-with-review/main.mts:135-163]().

Sources: [src/templates/parallel-planner/main.mts:1-14](), [src/templates/parallel-planner-with-review/main.mts:3-14](), [src/templates/parallel-planner-with-review/main.mts:135-163]()

---

## 2. Workflow Architecture and Execution Flow

The parallel planner templates run inside an outer iteration loop bounded by `MAX_ITERATIONS` (default `10`), allowing newly unblocked issues to be picked up after each round of merges [src/templates/parallel-planner/main.mts:59-80](), [src/templates/parallel-planner-with-review/main.mts:61-80]().

### Workflow Sequence Diagram

```mermaid
graph TD
    subgraph "Phase1Plan"
        A["sandcastle.run"] --> B["planSchemaZodObject"]
    end

    subgraph "Phase2Execute"
        B --> C["PromiseAllSettledMap"]
        C --> D["sandcastle.runOrLessCreateSandbox"]
        D --> E["ImplementerAgentRunner"]
    end

    subgraph "OptionalReviewPhase"
        E --> F{"CommitsProduced"}
        F -->|Yes| G["ReviewerAgentRunner"]
        F -->|No| H["SkipReview"]
    end

    subgraph "Phase3Merge"
        G --> I["isAheadOfHeadCheck"]
        H --> I
        I --> J["MergerAgentExecution"]
    end

    J --> K["NextOuterIteration"]
```
Sources: [src/templates/parallel-planner/main.mts:76-152](), [src/templates/parallel-planner-with-review/main.mts:80-163]()

---

## 3. Phase 1: Planning and `<plan>` JSON Output

In Phase 1, the orchestrator invokes a single-iteration run using `claude-opus-4-8` to analyze open issues and build a dependency graph [src/templates/parallel-planner/main.mts:88-106](), [src/templates/parallel-planner-with-review/main.mts:92-106]().

### Dependency Rules and Schema Validation
The planner prompt (`src/templates/parallel-planner/plan-prompt.md`) defines blocking rules (shared code paths, API dependencies) and requires deterministic branch naming (`sandcastle/issue-{id}`) [src/templates/parallel-planner/plan-prompt.md:13-26](). The output is validated via `sandcastle.Output.object` against a Zod schema [src/templates/parallel-planner/main.mts:30-38](), [src/templates/parallel-planner/main.mts:101-105]():

```typescript
const planSchema = z.object({
  issues: z.array(
    z.object({ id: z.string(), title: z.string(), branch: z.string() }),
  ),
});
```
Sources: [src/templates/parallel-planner/main.mts:30-38](), [src/templates/parallel-planner/main.mts:88-106](), [src/templates/parallel-planner/plan-prompt.md:13-35]()

---

## 4. Phase 2: Parallel Execution with `Promise.allSettled`

Phase 2 maps unblocked issues over `Promise.allSettled` so that individual task failures or sandbox crashes do not abort peer issue pipelines [src/templates/parallel-planner/main.mts:128-152](), [src/templates/parallel-planner-with-review/main.mts:133-163]().

### Execution Mechanics
- In `parallel-planner`, each issue runs in its own sandbox via `sandcastle.run()` with `branchStrategy: { type: "branch", branch: issue.branch }` [src/templates/parallel-planner/main.mts:128-151]().
- In `parallel-planner-with-review`, each issue creates a persistent sandbox via `sandcastle.createSandbox({ branch: issue.branch, ... })` to host both implementer and reviewer [src/templates/parallel-planner-with-review/main.mts:135-140]().

Sources: [src/templates/parallel-planner/main.mts:128-152](), [src/templates/parallel-planner-with-review/main.mts:133-163]()

---

## 5. Merger Phase and Ahead-of-Head Gating

After execution settles, the orchestrator determines which branches are eligible for merging using the `isAheadOfHead` helper function [src/templates/parallel-planner/main.mts:40-55](), [src/templates/parallel-planner-with-review/main.mts:44-55]().

### The `isAheadOfHead` Utility
To prevent stranding branches that were advanced in an earlier cycle but not yet merged, the merge gating logic queries Git directly rather than trusting the current cycle's commit count [src/templates/parallel-planner/main.mts:40-55](), [.changeset/merge-gate-branch-ahead.md:1-5]():

```typescript
const isAheadOfHead = async (branch: string): Promise<boolean> => {
  const git = spawn("git", ["rev-list", "--count", `HEAD..${branch}`], {
    stdio: ["ignore", "pipe", "inherit"],
  });
  const closed = once(git, "close");
  let count = "";
  for await (const chunk of git.stdout) {
    count += String(chunk);
  }
  await closed;
  return git.exitCode === 0 && Number(count.trim()) > 0;
};
```
Sources: [src/templates/parallel-planner/main.mts:40-55](), [.changeset/merge-gate-branch-ahead.md:1-5]()

---

## 6. Natural Language Space to Code Entity Space Mapping

The following diagrams map natural language concepts to concrete code entities in the parallel planner templates.

### Diagram 1: Planning and Execution Flow Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_ISSUES["GitHubOpenIssuesBacklog"]
        NL_PLAN["PlannerDependencyReasoning"]
    end

    subgraph "CodeEntitySpace"
        CE_SCHEMA["planSchemaZodObject"]
        CE_RUN["sandcastle.run"]
        CE_SETTLED["PromiseAllSettled"]
        CE_BOX["sandcastle.createSandbox"]
    end

    NL_ISSUES --> CE_RUN
    NL_PLAN --> CE_SCHEMA
    CE_SCHEMA --> CE_SETTLED
    CE_SETTLED --> CE_BOX
```
Sources: [src/templates/parallel-planner/main.mts:30-38](), [src/templates/parallel-planner/main.mts:88-152](), [src/templates/parallel-planner-with-review/main.mts:133-140]()

### Diagram 2: Prompt Argument Substitution Mapping
```mermaid
graph LR
    subgraph "TypeScriptStateSpace"
        TS_ID["issue.id"]
        TS_TITLE["issue.title"]
        TS_BRANCH["issue.branch"]
    end

    subgraph "PromptTemplatePlaceholders"
        PH_TASK["{{TASK_ID}}"]
        PH_TITLE["{{ISSUE_TITLE}}"]
        PH_BRANCH["{{BRANCH}}"]
    end

    TS_ID --> PH_TASK
    TS_TITLE --> PH_TITLE
    TS_BRANCH --> PH_BRANCH
```
Sources: [src/templates/parallel-planner/main.mts:145-150](), [src/templates/parallel-planner-with-review/main.mts:149-153]()

---

## 7. Prompt Arguments and Placeholders

The parallel planner templates inject runtime variables into markdown prompt files via `promptArgs` [src/templates/parallel-planner/main.mts:145-150](), [src/templates/parallel-planner-with-review/main.mts:149-153]():

| Placeholder | TypeScript Source | Target Phase | Description |
| :--- | :--- | :--- | :--- |
| `{{TASK_ID}}` | `issue.id` | Phase 2 (Execute) | Identifier of the GitHub issue being processed [src/templates/parallel-planner/main.mts:146](). |
| `{{ISSUE_TITLE}}` | `issue.title` | Phase 2 (Execute) | Descriptive title of the task [src/templates/parallel-planner/main.mts:147](). |
| `{{BRANCH}}` | `issue.branch` | Phase 2 / Review | Isolated Git branch name assigned for the work [src/templates/parallel-planner/main.mts:148](), [src/templates/sequential-reviewer/main.mts:109](). |

Sources: [src/templates/parallel-planner/main.mts:145-150](), [src/templates/parallel-planner-with-review/main.mts:149-153](), [src/templates/sequential-reviewer/main.mts:108-111]()

---

# Page: Self-Hosted Agent Workflows (.sandcastle/agent-workflows)

# Self-Hosted Agent Workflows (.sandcastle/agent-workflows)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.factory/.gitignore](.factory/.gitignore)
- [.factory/implement-prompt.md](.factory/implement-prompt.md)
- [.factory/implement-task.ts](.factory/implement-task.ts)
- [.factory/review-prompt.md](.factory/review-prompt.md)
- [.factory/run-daemon.sh](.factory/run-daemon.sh)
- [.github/workflows/agent-update-branch.yml](.github/workflows/agent-update-branch.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.sandcastle/agent-workflows/explore/apply.ts](.sandcastle/agent-workflows/explore/apply.ts)
- [.sandcastle/agent-workflows/explore/batch.test.ts](.sandcastle/agent-workflows/explore/batch.test.ts)
- [.sandcastle/agent-workflows/explore/batch.ts](.sandcastle/agent-workflows/explore/batch.ts)
- [.sandcastle/agent-workflows/implement-pr/extraction.md](.sandcastle/agent-workflows/implement-pr/extraction.md)
- [.sandcastle/agent-workflows/implement-pr/implement-pr.ts](.sandcastle/agent-workflows/implement-pr/implement-pr.ts)
- [.sandcastle/agent-workflows/implement-pr/prompt.md](.sandcastle/agent-workflows/implement-pr/prompt.md)
- [.sandcastle/agent-workflows/implement/implement.ts](.sandcastle/agent-workflows/implement/implement.ts)
- [.sandcastle/agent-workflows/review/extraction.md](.sandcastle/agent-workflows/review/extraction.md)
- [.sandcastle/agent-workflows/review/prompt.md](.sandcastle/agent-workflows/review/prompt.md)
- [.sandcastle/agent-workflows/review/review.ts](.sandcastle/agent-workflows/review/review.ts)
- [.sandcastle/agent-workflows/shared/common.ts](.sandcastle/agent-workflows/shared/common.ts)
- [.sandcastle/agent-workflows/shared/diff-lines.ts](.sandcastle/agent-workflows/shared/diff-lines.ts)
- [.sandcastle/agent-workflows/shared/review-context.ts](.sandcastle/agent-workflows/shared/review-context.ts)
- [.sandcastle/agent-workflows/shared/review-output.ts](.sandcastle/agent-workflows/shared/review-output.ts)
- [.sandcastle/agent-workflows/shared/run-with-extraction.ts](.sandcastle/agent-workflows/shared/run-with-extraction.ts)
- [.sandcastle/agent-workflows/update-branch/extraction.md](.sandcastle/agent-workflows/update-branch/extraction.md)
- [.sandcastle/agent-workflows/update-branch/prompt.md](.sandcastle/agent-workflows/update-branch/prompt.md)
- [.sandcastle/agent-workflows/update-branch/update-branch.ts](.sandcastle/agent-workflows/update-branch/update-branch.ts)
- [.sandcastle/implement-prompt.md](.sandcastle/implement-prompt.md)
- [.sandcastle/merge-prompt.md](.sandcastle/merge-prompt.md)
- [.sandcastle/review-prompt.md](.sandcastle/review-prompt.md)
- [.sandcastle/run.ts](.sandcastle/run.ts)

</details>



## Purpose and Scope

This page documents how Sandcastle uses its own programmatic APIs and orchestration patterns to maintain and develop itself. Located under `.sandcastle/agent-workflows/`, `.sandcastle/run.ts`, and associated prompt files, these scripts implement autonomous issue triage (`explore`), code implementation (`implement`, `implement-pr`), code review (`review`), branch management (`update-branch`), parallel planning (`run.ts`), and shared infrastructure helpers such as structured extraction (`run-with-extraction.ts`) and validation models (`batch.ts`). 

These workflows combine natural language prompt files (`prompt.md`, `extraction.md`, `plan-prompt.md`) with TypeScript execution harnesses built on top of `@ai-hero/sandcastle`.

---

## 1. Architecture of Self-Hosting (The Meta-Loop)

Sandcastle employs its own library to automate repository maintenance. The architecture separates **read-only intelligence phases** (where LLM agents read code, analyze issues, and output structured JSON plans or code modifications) from **deterministic application phases** (where strict TypeScript validation scripts apply verified changes via the `gh` CLI or git operations).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      PromptMd[""prompt.md""]
      ExtractMd[""extraction.md""]
      IssueBody[""GitHub Issue Markdown""]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
      ExploreTs[""explore.ts""]
      RunWithExtraction[""run-with-extraction.ts""]
      BatchTs[""batch.ts:parseBatch()""]
      PlanSchema[""batch.ts:planSchema()""]
      ApplyTs[""apply.ts""]
    end
    PromptMd -->|Passed as promptFile| ExploreTs
    ExtractMd -->|Passed as extractionPrompt| RunWithExtraction
    IssueBody -->|Parsed by| BatchTs
    BatchTs -->|Validated via| PlanSchema
    PlanSchema -->|Output consumed by| ApplyTs
```

### Sources:
- `[.sandcastle/agent-workflows/explore/explore.ts:1-58]()`
- `[.sandcastle/agent-workflows/explore/batch.ts:1-204]()`
- `[.sandcastle/agent-workflows/explore/apply.ts:1-237]()`

---

## 2. The Parallel Planner Harness (`.sandcastle/run.ts`)

Sandcastle's self-hosting repository includes a programmatic parallel planning harness located at `.sandcastle/run.ts`. This harness coordinates a multi-phase agent execution loop across up to 10 iterations (`MAX_ITERATIONS = 10`) `[.sandcastle/run.ts:13, 36]`.

### Harness Phases and Data Flow

1. **Phase 1: Planning**: 
   - Invokes `sandcastle.run()` with a planner agent using `claude-opus-4-8` and `./.sandcastle/plan-prompt.md` `[.sandcastle/run.ts:40-45]`.
   - Parses the `<plan>` XML tag from `stdout` and validates the resulting JSON against `PlanSchema`, which expects an array of issues with numbers, titles, and target branches `[.sandcastle/run.ts:7-11, 47-55]`.

2. **Phase 2: Execution and Review**:
   - Manages a concurrency pool restricted by `MAX_PARALLEL = 4` `[.sandcastle/run.ts:14, 70-85]`.
   - For each issue, creates an isolated sandbox via `sandcastle.createSandbox()`, setting up worktrees and running `npm install && npm run build` on initialization `[.sandcastle/run.ts:91-99]`.
   - Executes the implementer agent (`implement-prompt.md`) and, if new commits are produced (`result.commits.length > 0`), runs the reviewer agent (`review-prompt.md`) `[.sandcastle/run.ts:102-124]`.
   - Uses `Promise.allSettled` to collect outcomes and verify branch advancement relative to `HEAD` via `isAheadOfHead()` `[.sandcastle/run.ts:20-34, 87-139]`.

3. **Phase 3: Merging**:
   - Gathers all completed branches ahead of `HEAD` and passes them to a merger agent (`merge-prompt.md`) that merges branches, resolves conflicts, runs verification checks, and closes corresponding GitHub issues `[.sandcastle/run.ts:141-177]`, `[.sandcastle/merge-prompt.md:1-24]`.

```mermaid
graph TD
    subgraph PlanningPhase ["Phase 1: Plan"]
      PlanPrompt["".sandcastle/plan-prompt.md""] --> RunPlanner[""sandcastle.run()""]
      RunPlanner --> PlanOut[""PlanSchema (Zod)""]
    end
    subgraph ExecutionPhase ["Phase 2: Execute & Review"]
      PlanOut --> Concurrency[""MAX_PARALLEL = 4 Pool""]
      Concurrency --> SandboxCreate[""sandcastle.createSandbox()""]
      SandboxCreate --> Implementer[""Implementer Agent""]
      Implementer --> Reviewer[""Reviewer Agent""]
    end
    subgraph MergePhase ["Phase 3: Merge"]
      Reviewer --> AheadCheck[""isAheadOfHead()""]
      AheadCheck --> Merger[""Merger Agent""]
    end
```

### Sources:
- `[.sandcastle/run.ts:1-180]()`
- `[.sandcastle/implement-prompt.md:1-62]()`
- `[.sandcastle/review-prompt.md:1-63]()`
- `[.sandcastle/merge-prompt.md:1-24]()`

---

## 3. The Batch Explore Workflow (`.sandcastle/agent-workflows/explore/`)

The batch explore workflow runs via GitHub Actions to triage open issues labeled `agent:explore`. It executes in two distinct jobs: an agent-driven exploration step (`explore.ts`) and a deterministic application step (`apply.ts`).

### Key Modules and Data Flow

1. **Batch Parsing (`batch.ts`)**:
   - `parseBatch()` ingests raw JSON from `gh issue list` and structures them into `BatchIssue` objects sorted by issue number `[.sandcastle/agent-workflows/explore/batch.ts:118-143]`.
   - `renderIssues()` formats issues into securely delimited `<issue>` XML blocks for prompt consumption `[.sandcastle/agent-workflows/explore/batch.ts:146-163]`.
   - `planSchema()` builds a dynamic validator ensuring every issue in the batch is addressed exactly once and preventing duplicate chains (`assertNoDuplicateChains`) `[.sandcastle/agent-workflows/explore/batch.ts:173-204]`.

2. **Execution (`explore.ts`)**:
   - Reads the issues file, invokes `runWithExtraction()`, and supplies prompt templates with dynamic arguments.

3. **Application (`apply.ts`)**:
   - Validates the generated plan against the live batch and checks that target issues remain open with the `agent:explore` label `[.sandcastle/agent-workflows/explore/apply.ts:151-188]`.
   - Computes deterministic GitHub effects (`comment`, `swap-label`, `close-duplicate`) and applies them safely `[.sandcastle/agent-workflows/explore/apply.ts:68-139]`.

### Sources:
- `[.sandcastle/agent-workflows/explore/batch.ts:1-204]()`
- `[.sandcastle/agent-workflows/explore/apply.ts:1-237]()`

---

## 4. Implementation, PR, and Review Workflows (`implement`, `implement-pr`, `review`)

Sandcastle maintains internal agent scripts for direct task execution, pull request implementation, and code review.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Instructions"]
      ImplPrompt[""implement-prompt.md""]
      ReviewPrompt[""review-prompt.md""]
    end
    subgraph CodeEntitySpace ["Runtime & Workflow Code"]
      ImplementTs[""implement.ts""]
      ReviewTs[""review.ts""]
      SandcastleRun[""sandcastle:run()""]
    end
    ImplPrompt -->|Read by| ImplementTs
    ReviewPrompt -->|Read by| ReviewTs
    ImplementTs -->|Invokes API| SandcastleRun
    ReviewTs -->|Invokes API| SandcastleRun
```

### Implementation Workflows (`implement`, `implement-pr`)
- **`implement.ts`**: Pulls issue data via `gh issue view`, checks out target branches, and drives the agent loop using `implement-prompt.md`.
- **Red-Green-Refactor (RGR)**: Enforces writing a failing test (`RED`), implementing the fix (`GREEN`), and refactoring `[.sandcastle/implement-prompt.md:29-34]()`.
- **Feedback Loops**: Mandates running `npm run typecheck` and `npm run test` prior to making commits `[.sandcastle/implement-prompt.md:36-39]()`.
- **Commit Format**: Commits must start with the `RALPH:` prefix and summarize task completion, decisions, and files changed `[.sandcastle/implement-prompt.md:40-50]()`.

### Code Review Workflow (`review`)
- **`review.ts`**: Focuses on enhancing clarity, consistency, and maintainability without altering execution semantics `[.sandcastle/review-prompt.md:3-5]()`.
- Analyzes recent commits, issue context, and `git diff main..HEAD` `[.sandcastle/review-prompt.md:9-27]()`.
- Applies coding standards from `.sandcastle/CODING_STANDARDS.md` `[.sandcastle/review-prompt.md:49]()`.

### Sources:
- `[.sandcastle/implement-prompt.md:1-62]()`
- `[.sandcastle/review-prompt.md:1-63]()`
- `[.sandcastle/agent-workflows/explore/explore.ts:1-58]()`

---

## 5. Shared Helpers, Validation, and Structured Extraction (`.sandcastle/agent-workflows/shared/`)

The shared workflow modules provide robust abstractions for two-phase agent runs, environment handling, and structured output recovery.

### Structured Extraction (`run-with-extraction.ts`)
The `runWithExtraction` utility executes an initial generation pass (`produce`) and subsequently extracts structured JSON output using session resumption and output schema validation:

```typescript
export const runWithExtraction = async <T>(
  options: RunWithExtractionOptions<T>,
): Promise<RunResult & { output: T }> => {
  const {
    output,
    extractionPrompt,
    maxRetries = 2,
    ...produceOptions
  } = options;
  const produce = await run(produceOptions);
  const sessionId = produce.iterations.at(-1)?.sessionId;
  ...
  const extraction = await run({
    ...extractionOptions,
    prompt: extractionPrompt,
    completionSignal: `</${output.tag}>`,
    resumeSession: sessionId,
    output: { ...output, maxRetries },
  });
  return { ...produce, output: extraction.output };
};
```
*Source: `[.sandcastle/agent-workflows/shared/run-with-extraction.ts:21-55]()`*

### Common Environment and Standard Schemas (`common.ts`)
- Provides environment variable enforcement via `required()` and directory failure handling via `fail()` `[.sandcastle/agent-workflows/shared/common.ts:9-23]`.
- Implements standard schema compatibility layers using `standardSchema()` and `validate()` to bridge synchronous validation checks with Sandcastle's typed outputs `[.sandcastle/agent-workflows/shared/common.ts:62-83, 120-133]`.

### Review Context and Diff Line Filtering (`review-context.ts`, `diff-lines.ts`, `review-output.ts`)
- `fetchPullRequestContext()` retrieves PR titles, bodies, linked issues, unresolved review threads via GraphQL, and git diffs `[.sandcastle/agent-workflows/shared/review-context.ts:164-186]()`.
- `parseDiffLines()` processes git diff hunks to map file paths to valid line numbers `[.sandcastle/agent-workflows/shared/diff-lines.ts:23-50]()`.
- `filterInlineComments()` and `filterReplies()` ensure that agent-generated review feedback targets actual diff lines and valid thread IDs `[.sandcastle/agent-workflows/shared/review-output.ts:97-130]()`.

### Sources:
- `[.sandcastle/agent-workflows/shared/run-with-extraction.ts:1-55]()`
- `[.sandcastle/agent-workflows/shared/common.ts:1-133]()`
- `[.sandcastle/agent-workflows/shared/review-context.ts:1-186]()`
- `[.sandcastle/agent-workflows/shared/diff-lines.ts:1-50]()`
- `[.sandcastle/agent-workflows/shared/review-output.ts:1-130]()`

---

# Page: Testing and Verification Infrastructure

# Testing and Verification Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [biome.json](biome.json)
- [lint-staged.config.mjs](lint-staged.config.mjs)
- [scripts/check-no-partially-staged.mjs](scripts/check-no-partially-staged.mjs)
- [scripts/check-no-partially-staged.test.ts](scripts/check-no-partially-staged.test.ts)
- [src/testSandbox.ts](src/testSandbox.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



Sandcastle's testing and verification infrastructure is built on **Vitest** and leverages a modular architecture to swap real containerized environments for high-fidelity mocks. The suite is designed to validate the orchestration loop, git worktree management, CLI behavior, and end-to-end sandbox providers across multiple test projects and verification harnesses.

For deep technical details, mock agent layers, and specific test cases, refer to the child pages:
*   **[Unit Testing Patterns](#9.1)**
*   **[CLI and Integration Testing](#9.2)**
*   **[End-to-End Verification Harness (.sandcastle/verify and .agents/skills)](#9.3)**

### Testing Strategy and Vitest Configuration

The codebase employs a tiered testing strategy configured via `vitest.config.ts` [vitest.config.ts:61-92](). The test runner defines three primary projects alongside setup files:
1.  **`e2e`**: End-to-end tests located in `tests/` that import Sandcastle by package name using path aliases mapped to `src/` [vitest.config.ts:13-15,67-76]().
2.  **`tooling`**: Validates the repository's own scripts (`scripts/`, `.sandcastle/`) [vitest.config.ts:16-17,77-86]().
3.  **`legacy`**: Unit tests co-located next to code in `src/` (`*.test.ts`), which are gradually migrated under the test ratchet [vitest.config.ts:18-19,87-89]().

A global setup file, `src/testGlobalSetup.ts`, and worker setup file, `src/testSetup.ts`, ensure proper isolation across parallel test workers [vitest.config.ts:59,65]().

**Test Environment Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Vitest Runner"["Vitest Runner"]
        "Test Configuration"["Test Configuration"]
        "Global Setup"["Global Worker Setup"]
        "Entry Aliases"["Package Aliases"]
    end

    subgraph "Code Entity Space"
        "Vitest Runner" --> "vitestConfig"["vitest.config.ts"]
        "Test Configuration" --> "e2eTests"["E2E_TESTS"]
        "Test Configuration" --> "toolingTests"["TOOLING_TESTS"]
        "Global Setup" --> "testSetup"["src/testSetup.ts"]
        "Global Setup" --> "testGlobalSetup"["src/testGlobalSetup.ts"]
        "Entry Aliases" --> "pkgExports"["package.json exports"]
    end

    "vitestConfig" -.-> "projects"["projects: [e2e, tooling, legacy]"]
    "testSetup" -.-> "gitConfig"["Isolated Git Config"]
```
Sources: [vitest.config.ts:4-92](), [src/testSetup.ts:1-32]()

### Mocking and Test Utilities

To facilitate testing without a full container daemon, Sandcastle provides test doubles and filesystem utilities.

#### Local Sandbox Utility
The `makeLocalSandbox` utility in `src/testSandbox.ts` creates a filesystem-based `SandboxService` for unit tests [src/testSandbox.ts:27-31](). It isolates global git configuration using `createIsolatedGitEnv` to prevent modifying the host's `~/.gitconfig` [src/testSandbox.ts:20-25](), and executes commands via `node:child_process` `spawn` [src/testSandbox.ts:33-47]().

**Local Sandbox Test Flow**
```mermaid
sequenceDiagram
    participant T as "Test Suite"
    participant L as "makeLocalSandbox"
    participant S as "SandboxService"
    participant F as "Local Filesystem"

    T->>L: "makeLocalSandbox(sandboxDir)"
    L->>F: "createIsolatedGitEnv()"
    L-->>S: "Return Sandbox implementation"
    T->>S: "exec(command, options)"
    S->>F: "spawn('sh', ['-c', command], { env })"
    F-->>S: "Exit code & Stream Buffers"
    S-->>T: "Effect<ExecResult>"
```
Sources: [src/testSandbox.ts:20-105]()

### Verification and E2E Harnesses

Beyond unit and integration tests, Sandcastle features dedicated verification harnesses such as `.sandcastle/verify/` and agent-run skill verification suites (`.agents/skills/verify`). These components exercise real providers, environment leak detection, session ledgers, and attribution checkers.

**Verification Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Verification Suite"["Verification Suite"]
        "Sandbox Providers"["Real Sandbox Providers"]
        "Agent Skills"["Agent Skill Verification"]
        "Ledger & Attribution"["Ledger and Attribution"]
    end

    subgraph "Code Entity Space"
        "Verification Suite" --> "verifyHarness"[".sandcastle/verify/verify.ts"]
        "Verification Suite" --> "worldService"[".sandcastle/verify/world.ts"]
        "Sandbox Providers" --> "dockerProvider"["src/sandboxes/docker.ts"]
        "Sandbox Providers" --> "isolatedProvider"["src/sandboxes/isolated.ts"]
        "Agent Skills" --> "skillDocs"[".agents/skills/verify"]
        "Ledger & Attribution" --> "ledgerService"[".sandcastle/verify/ledger.ts"]
    end
```
Sources: [vitest.config.ts:1-25]()

### Child Pages

For detailed implementation patterns, specific test suites, and helper harnesses, refer to the following child pages:

*   **[Unit Testing Patterns](#9.1)** — How individual modules are tested: `SilentDisplay`, mock agent layers, `test-isolated`/`test-bind-mount` providers, pure-function tests (`RecoveryMessage`, `BoundedTail`), `mkdtemp` + `git init` fixtures, and global setup files.
*   **[CLI and Integration Testing](#9.2)** — Integration suites in `tests/`: CLI boundary tests, `InitService` scaffolding checks, real-git worktree tests, `createSandbox`/`createWorktree` with local sandbox and mock agents, Windows-mount suites, containment and signal-termination tests, and helper harnesses.
*   **[End-to-End Verification Harness (.sandcastle/verify and .agents/skills)](#9.3)** — The `.sandcastle/verify/` suite (`verify.ts`, `world.ts`, `ledger.ts`, attribution, envLeaks, reap, nativeSandboxes, remoteAccounts) exercising real providers, alongside `.agents/skills/verify` feature docs driving agent-run verification.

---

# Page: Unit Testing Patterns

# Unit Testing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [biome.json](biome.json)
- [lint-staged.config.mjs](lint-staged.config.mjs)
- [scripts/check-no-partially-staged.mjs](scripts/check-no-partially-staged.mjs)
- [scripts/check-no-partially-staged.test.ts](scripts/check-no-partially-staged.test.ts)
- [src/ClackDisplay.test.ts](src/ClackDisplay.test.ts)
- [src/ContextWindow.test.ts](src/ContextWindow.test.ts)
- [src/SessionStore.windowsPath.test.ts](src/SessionStore.windowsPath.test.ts)
- [src/createSandbox.agentEnv.test.ts](src/createSandbox.agentEnv.test.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/mergeProviderEnv.test.ts](src/mergeProviderEnv.test.ts)
- [src/sandboxes/test-bind-mount.ts](src/sandboxes/test-bind-mount.ts)
- [src/sandboxes/test-shared.ts](src/sandboxes/test-shared.ts)
- [src/shutdownRegistry.test.ts](src/shutdownRegistry.test.ts)
- [src/testSetup.ts](src/testSetup.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page documents the patterns, utilities, and infrastructure used for unit testing the Sandcastle codebase. Testing in Sandcastle relies on the **Effect** library for dependency injection, mock sandbox providers, per-worker environment isolation, and pure-function assertions across Vitest projects (`e2e`, `tooling`, and `legacy`).

Sources: [vitest.config.ts:1-92](), [src/testSetup.ts:1-32]()

---

## Per-Worker Git Configuration Isolation

Vitest executes test files concurrently across forked worker processes [src/testSetup.ts:4-8](). Because multiple tests invoke `git config --global` (for example, to configure `safe.directory`), concurrent global writes to the standard `.gitconfig` location result in lock contention and intermittent failures (`"could not lock config file"`). 

To prevent this, Sandcastle uses a global test setup file specified in Vitest configuration [vitest.config.ts:59]() that provisions an isolated temporary git config directory per worker process [src/testSetup.ts:14-25]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        VC["vitest.config.ts"] --> TS["src/testSetup.ts"]
        TS -- "mkdtempSync()" --> TD[("test-gitconfig-worker-")]
        TD --> GP["globalConfigPath .gitconfig"]
        GP --> ENV["process.env.GIT_CONFIG_GLOBAL"]
    end
```
Sources: [vitest.config.ts:1-92](), [src/testSetup.ts:1-32]()

---

## SilentDisplay and UI Mocking

The `Display` service is responsible for rendering user-facing output. To test workflows that trigger display updates without cluttering stdout, tests employ `ClackDisplay` with mocked prompts or `SilentDisplay` implementations.

### Implementation and Data Flow

Tests for Clack display components mock `@clack/prompts` using `vi.hoisted()` to intercept intro, note, and log messages [src/ClackDisplay.test.ts:6-24]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        TL["ClackDisplay.test.ts"] --> VM["vi.mock('@clack/prompts')"]
        VM --> CL["calls.push()"]
        TL --> DS["Effect.provide(ClackDisplay.layer)"]
        DS --> CH["textChunk() / toolCall()"]
        CH --> CL
    end
```

| Method | Behavior in Display Tests | Sources |
| :--- | :--- | :--- |
| `textChunk` | Verifies that words are never split across messages and partial lines flush cleanly | [src/ClackDisplay.test.ts:33-116]() |
| `toolCall` | Confirms tool steps appear in the correct sequential order | [src/ClackDisplay.test.ts:55-74]() |
| `status` | Captures status notifications and severities | [src/ClackDisplay.test.ts:55-74]() |

Sources: [src/ClackDisplay.test.ts:1-116]()

---

## Test Sandbox Providers and Shared Temp Fixtures

To test sandbox-dependent code without requiring a running Docker daemon or Podman service, Sandcastle supplies filesystem-backed test providers built on shared temporary sandbox utilities [src/sandboxes/test-bind-mount.ts:25-45](), [src/sandboxes/test-shared.ts:101-123]().

### `testBindMount` and `createTempSandbox`

The `testBindMount` provider uses `createTempSandbox` to spin up a temporary directory workspace for testing bind-mount interactions [src/sandboxes/test-bind-mount.ts:25-45](), [src/sandboxes/test-shared.ts:101-123]().
* **`streamExec` & `bufferedExec`**: Commands are executed via child processes with bounded tail capturing (`BoundedTail`) and line callbacks [src/sandboxes/test-shared.ts:43-99]().
* **Stub Providers**: For tests verifying call contracts without filesystem overhead, `testStubProvider` records `create` and `close` invocations [src/sandboxes/test-shared.ts:135-157]().

Sources: [src/sandboxes/test-bind-mount.ts:1-45](), [src/sandboxes/test-shared.ts:1-157]()

---

## Pure-Function and Error Tests

Sandcastle relies heavily on pure-function unit tests for configuration merging, error management, and cross-platform path handling.

### Key Pure-Function Test Suites

* **Environment Merging (`mergeProviderEnv.test.ts`)**: Validates precedence rules between resolved environment variables, agent provider environment settings, and sandbox provider environment settings, ensuring overlapping keys throw appropriate errors [src/mergeProviderEnv.test.ts:1-66]().
* **Tagged Errors (`errors.test.ts`)**: Ensures all custom error classes (`ExecError`, `CopyError`, `DockerError`, `SyncError`, `PromptError`, `AgentError`, `WorktreeError`) correctly set `_tag`, extend `Error`, and integrate with Effect's `Effect.catchTag` [src/errors.test.ts:14-109]().
* **Cross-Platform Paths (`SessionStore.windowsPath.test.ts`)**: Simulates Windows hosts by mocking `node:path` to verify that in-container session paths consistently use POSIX separators [src/SessionStore.windowsPath.test.ts:1-30]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        MPE["mergeProviderEnv.test.ts"] --> MPE_FN["mergeProviderEnv()"]
        ERR["errors.test.ts"] --> ERR_CLS["ExecError / CopyError"]
        WIN["SessionStore.windowsPath.test.ts"] --> WIN_FN["claudeSandboxSessionPath()"]
        ERR_CLS --> EFF["Effect.catchTag()"]
    end
```
Sources: [src/mergeProviderEnv.test.ts:1-66](), [src/errors.test.ts:1-109](), [src/SessionStore.windowsPath.test.ts:1-30]()

---

## Process Shutdown Registry Testing

Sandcastle registers synchronous process teardown routines (such as container removal or cleanup hooks) via a centralized shutdown registry [src/shutdownRegistry.ts:1-83]() to prevent resource leaks and handle exit signals gracefully.

### Shutdown Registry Test Patterns

The test suite in `src/shutdownRegistry.test.ts` verifies:
* **Listener Consolidation**: Exactly one listener per signal (`SIGINT`, `SIGTERM`, `exit`) is attached to `process` regardless of how many teardowns are registered [src/shutdownRegistry.test.ts:29-49]().
* **Teardown Fan-Out**: Emitting an exiting signal executes all registered callbacks in order and invokes `process.exit(1)` once [src/shutdownRegistry.test.ts:51-70]().
* **Fault Tolerance**: A throwing teardown callback does not prevent remaining registered callbacks from executing [src/shutdownRegistry.test.ts:128-144]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        SE["emitExitingSignal()"] --> REG["registerShutdown()"]
        REG --> SR["shutdownRegistry.test.ts"]
        SR --> STUB["stubExit()"]
        STUB --> PE["process.emit()"]
    end
```
Sources: [src/shutdownRegistry.ts:1-83](), [src/shutdownRegistry.test.ts:1-152]()

---

# Page: CLI and Integration Testing

# CLI and Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/build-image-missing-dockerfile.md](.changeset/build-image-missing-dockerfile.md)
- [.changeset/signal-terminated-commands.md](.changeset/signal-terminated-commands.md)
- [src/createSandbox-windowsMounts.test.ts](src/createSandbox-windowsMounts.test.ts)
- [src/createWorktree-windowsMounts.test.ts](src/createWorktree-windowsMounts.test.ts)
- [src/interactive-windowsMounts.test.ts](src/interactive-windowsMounts.test.ts)
- [tests/cli.test.ts](tests/cli.test.ts)
- [tests/containment.test.ts](tests/containment.test.ts)
- [tests/helpers/fakeEngine.ts](tests/helpers/fakeEngine.ts)
- [tests/helpers/holdNativeSandbox.ts](tests/helpers/holdNativeSandbox.ts)
- [tests/helpers/nativeProviders.ts](tests/helpers/nativeProviders.ts)
- [tests/helpers/runCli.ts](tests/helpers/runCli.ts)
- [tests/helpers/sandboxHolder.ts](tests/helpers/sandboxHolder.ts)
- [tests/init.test.ts](tests/init.test.ts)
- [tests/sandboxId.test.ts](tests/sandboxId.test.ts)
- [tests/signalTerminatedExec.test.ts](tests/signalTerminatedExec.test.ts)

</details>



This page covers the integration and boundary testing infrastructure of Sandcastle, located across `tests/` and test suites in `src/`. These suites validate CLI arguments, non-interactive scaffolding checks, native containment guarantees, real Git worktree operations, fake container engines, signal-termination handling, and Windows mount patching.

Sources: [tests/cli.test.ts:1-50](), [tests/init.test.ts:1-47](), [tests/containment.test.ts:36-60]()

---

## CLI Boundary Testing

The integration tests in `tests/cli.test.ts` and `tests/helpers/runCli.ts` invoke the `sandcastle` CLI from source through `tsx` as a separate Node subprocess [tests/cli.test.ts:18-25](), [tests/helpers/runCli.ts:9-13](). This exercises the public CLI boundary without importing source modules directly into the test runtime [tests/helpers/runCli.ts:11-13]().

### Key Validation Areas
* **Command Namespace Visibility**: Confirms that public commands (`init`, `docker`, `podman`) appear in `--help` output while internal or deprecated commands (such as `run`, `interactive`, `setup-sandbox`, `sync-in`) are omitted [tests/cli.test.ts:103-130]().
* **Subcommand Flag Documentation**: Validates that `init --help` and provider build commands document expected options like `--template`, `--agent`, `--model`, `--sandbox`, `--dockerfile`, and `--containerfile` [tests/cli.test.ts:133-152](), [tests/cli.test.ts:209-216]().
* **Missing Config Dir Protection**: Verifies that `docker build-image` and `podman build-image` fail when invoked outside a project lacking a `.sandcastle/` directory or missing a Dockerfile/Containerfile [tests/cli.test.ts:175-205]().

### CLI Execution Flow and Entity Mapping

Title: "CLI Integration Test and Execution Flow"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        T["tests/cli.test.ts"]
        RC["tests/helpers/runCli.ts: runCli()"]
        CLI["src/main.ts"]
        ERR["CliResult (exitCode, stdout, stderr)"]
    end

    subgraph "Execution_Environment"
        PROC["node --import tsx src/main.ts"]
        TMP["Temporary Host Directory"]
    end

    T -- "runCli(args, cwd)" --> RC
    RC -- "spawn child process" --> PROC
    PROC --> CLI
    CLI -- "executes subcommand" --> ERR
    ERR -- "returns exitCode & output" --> T
```
Sources: [tests/cli.test.ts:32-56](), [tests/helpers/runCli.ts:53-90]()

---

## Scaffolding and Template Verification

The non-interactive tests in `tests/init.test.ts` drive the `init` CLI command against temporary git repositories without a TTY, asserting correct scaffolding output [tests/init.test.ts:13-47]().

### Verification Mechanics
* **Containerized vs. Native Scaffolding**: Asserts that `--sandbox docker` scaffolds `main.mts` and a `Dockerfile`, whereas native providers (`bwrap`, `seatbelt`) omit Dockerfiles and image-building instructions [tests/init.test.ts:29-95]().
* **Host Toolchain Checks**: Probes PATH behavior when native tools or agent CLIs (like `claude-code` or `codex`) are missing, verifying appropriate installation warnings are emitted while files are still successfully written [tests/init.test.ts:97-163]().
* **Environment File Generation**: Verifies that templates properly instruct users to configure tokens like `GH_TOKEN` within `.sandcastle/.env` [tests/init.test.ts:183-212]().

### Scaffolding Entity Flow

Title: "Non-Interactive Init Scaffolding Flow"
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        IT["tests/init.test.ts"]
        RC["tests/helpers/runCli.ts: runCli()"]
        CLI["src/main.ts"]
    end

    subgraph "Filesystem_Target"
        DIR[".sandcastle/"]
        MAIN[".sandcastle/main.mts"]
        DF[".sandcastle/Dockerfile"]
    end

    IT -- "runCli(['init', ...])" --> RC
    RC --> CLI
    CLI -- "scaffolds" --> DIR
    DIR --> MAIN
    DIR --> DF
```
Sources: [tests/init.test.ts:29-52](), [tests/helpers/runCli.ts:53-90]()

---

## Containment and Security Isolation Suites

The containment suite in `tests/containment.test.ts` evaluates native sandbox providers (`NATIVE_PROVIDERS`, e.g., Bubblewrap, Seatbelt) against real OS containment mechanisms through the public `createSandbox()` API [tests/containment.test.ts:28-40]().

### Probes and Isolation Guarantees
* **Worktree Write Passthrough**: Confirms that writes inside the designated sandbox worktree succeed and reflect on the host filesystem [tests/containment.test.ts:131-140]().
* **Host Escape Prevention**: Verifies that attempts to write to host directories or sibling repositories outside the worktree are blocked with non-zero exit codes [tests/containment.test.ts:142-160](), [tests/containment.test.ts:206-210]().
* **Environment Variable and Credential Scrubbing**: Tests that undeclared host environment variables and sensitive host files (such as `~/.ssh/id_ed25519`) are successfully hidden from the sandbox environment [tests/containment.test.ts:177-204]().

Sources: [tests/containment.test.ts:28-210]()

---

## Engine and Sandbox ID Integration

The tests in `tests/sandboxId.test.ts` verify that sandbox handles correctly expose external container identifiers (`sandboxId`), enabling external supervisors to inspect or manage containers using vendor tools [tests/sandboxId.test.ts:17-22]().

### Fake Engine Harness
* **`setUpFakeEngine`**: Provided in `tests/helpers/fakeEngine.ts`, this helper intercepts Docker or Podman calls by placing a POSIX shell script mock first on `PATH` [tests/helpers/fakeEngine.ts:13-35](). It records command arguments, responds to machine listing queries, and simulates engine failure states [tests/helpers/fakeEngine.ts:18-22]().
* **ID Exposure**: Asserts that `createSandbox()` and `worktree.createSandbox()` correctly populate `sandboxId` matching the `--name` argument passed to the container engine run command [tests/sandboxId.test.ts:44-66]().

### Sandbox ID Entity Flow

Title: "Sandbox ID Test and Fake Engine Flow"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        SIT["tests/sandboxId.test.ts"]
        FE["tests/helpers/fakeEngine.ts: setUpFakeEngine()"]
        CS["createSandbox()"]
        H["IsolatedSandboxHandle"]
    end

    subgraph "Mock_Binary"
        BIN["bin/docker or bin/podman"]
        LOG["run-args log"]
    end

    SIT -- "setUpFakeEngine('docker')" --> FE
    FE -- "prepends to PATH" --> BIN
    SIT -- "createSandbox()" --> CS
    CS -- "spawns engine run --name" --> BIN
    BIN -- "writes args" --> LOG
    CS -- "returns sandboxId" --> SIT
```
Sources: [tests/sandboxId.test.ts:24-54](), [tests/helpers/fakeEngine.ts:32-70]()

---

## Signal-Terminated Exec and Engine Fault Handling

The suite in `tests/signalTerminatedExec.test.ts` ensures that command executions terminated by signals (such as `SIGTERM`) inside Docker or Podman containers are reported as failures (`exitCode: 1`) rather than false successes [tests/signalTerminatedExec.test.ts:8-14]().

* **Signal Mapping**: Uses `setUpFakeEngine` to simulate a container execution matching `fake-engine-sigterm`, which prints partial output and self-terminates with `SIGTERM` [tests/helpers/fakeEngine.ts:18-22](), [tests/signalTerminatedExec.test.ts:15-22]().
* **Buffered and Streamed Verification**: Confirms that both buffered and streamed `sandbox.exec()` calls correctly map signal termination to a non-zero exit code [tests/signalTerminatedExec.test.ts:30-64]().

Sources: [tests/signalTerminatedExec.test.ts:1-71](), [tests/helpers/fakeEngine.ts:18-22]()

---

## Windows-Mount and Platform Compatibility Test Suites

Platform-specific suites such as `src/createWorktree-windowsMounts.test.ts`, `src/interactive-windowsMounts.test.ts`, and `src/createSandbox-windowsMounts.test.ts` verify that path resolution and mount patching behave correctly across platforms [tests/createWorktree-windowsMounts.test.ts:1-5](), [src/interactive-windowsMounts.test.ts:1-5](), [src/createSandbox-windowsMounts.test.ts:1-5]().

* **Mount Patching Interception**: These tests mock `patchGitMountsForWindows` and assert it is invoked between `resolveGitMounts` and sandbox startup during `createSandbox()`, `interactive()`, and `worktree.run()` [tests/createWorktree-windowsMounts.test.ts:21-42](), [src/interactive-windowsMounts.test.ts:21-42](), [src/createSandbox-windowsMounts.test.ts:20-41]().

Sources: [src/createWorktree-windowsMounts.test.ts:1-42](), [src/interactive-windowsMounts.test.ts:1-42](), [src/createSandbox-windowsMounts.test.ts:1-41]()

---

## Summary of Test Coverage

| Test File | Scope | Key Code Entities |
| :--- | :--- | :--- |
| `tests/cli.test.ts` | CLI boundary validation, help menus, subcommands | `sandcastle`, `runCli`, `main.ts` |
| `tests/init.test.ts` | Scaffolding correctness across templates & providers | `scaffold`, `runCli`, `InitService` |
| `tests/containment.test.ts` | Native container/sandbox containment & isolation | `createSandbox`, `NATIVE_PROVIDERS` |
| `tests/sandboxId.test.ts` | External sandbox ID exposure & container naming | `sandboxId`, `docker`, `podman`, `setUpFakeEngine` |
| `tests/signalTerminatedExec.test.ts` | Signal termination handling for containerized exec | `exec`, `SIGTERM`, `FakeEngineWorld` |
| `src/createWorktree-windowsMounts.test.ts` | Windows mount path patching for worktree executions | `patchGitMountsForWindows`, `createWorktree` |
| `src/interactive-windowsMounts.test.ts` | Windows mount path patching for interactive sessions | `interactive`, `patchGitMountsForWindows` |
| `src/createSandbox-windowsMounts.test.ts` | Windows mount patching for sandboxes | `createSandbox`, `createSandboxFromWorktree` |

Sources: [tests/cli.test.ts:103-130](), [tests/init.test.ts:29-95](), [tests/containment.test.ts:28-40](), [tests/sandboxId.test.ts:17-66](), [tests/signalTerminatedExec.test.ts:8-64](), [src/createWorktree-windowsMounts.test.ts:133-194](), [src/interactive-windowsMounts.test.ts:78-134](), [src/createSandbox-windowsMounts.test.ts:83-153]()

---

# Page: End-to-End Verification Harness (.sandcastle/verify and .agents/skills)

# End-to-End Verification Harness (.sandcastle/verify and .agents/skills)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify/SKILL.md](.agents/skills/verify/SKILL.md)
- [.agents/skills/verify/features/README.md](.agents/skills/verify/features/README.md)
- [.agents/skills/verify/features/agents.md](.agents/skills/verify/features/agents.md)
- [.agents/skills/verify/features/branch-strategies.md](.agents/skills/verify/features/branch-strategies.md)
- [.agents/skills/verify/features/entry-points.md](.agents/skills/verify/features/entry-points.md)
- [.agents/skills/verify/features/images.md](.agents/skills/verify/features/images.md)
- [.agents/skills/verify/features/init.md](.agents/skills/verify/features/init.md)
- [.agents/skills/verify/features/sandboxes.md](.agents/skills/verify/features/sandboxes.md)
- [.sandcastle/verify/attribution.test.ts](.sandcastle/verify/attribution.test.ts)
- [.sandcastle/verify/attribution.ts](.sandcastle/verify/attribution.ts)
- [.sandcastle/verify/cleanup.ts](.sandcastle/verify/cleanup.ts)
- [.sandcastle/verify/envLeaks.test.ts](.sandcastle/verify/envLeaks.test.ts)
- [.sandcastle/verify/envLeaks.ts](.sandcastle/verify/envLeaks.ts)
- [.sandcastle/verify/ledger.ts](.sandcastle/verify/ledger.ts)
- [.sandcastle/verify/lib.test.ts](.sandcastle/verify/lib.test.ts)
- [.sandcastle/verify/lib.ts](.sandcastle/verify/lib.ts)
- [.sandcastle/verify/nativeSandboxes.test.ts](.sandcastle/verify/nativeSandboxes.test.ts)
- [.sandcastle/verify/nativeSandboxes.ts](.sandcastle/verify/nativeSandboxes.ts)
- [.sandcastle/verify/reap.test.ts](.sandcastle/verify/reap.test.ts)
- [.sandcastle/verify/reap.ts](.sandcastle/verify/reap.ts)
- [.sandcastle/verify/remoteAccounts.ts](.sandcastle/verify/remoteAccounts.ts)
- [.sandcastle/verify/verify.ts](.sandcastle/verify/verify.ts)
- [.sandcastle/verify/world.ts](.sandcastle/verify/world.ts)
- [src/resolveGitVolumeMounts.test.ts](src/resolveGitVolumeMounts.test.ts)

</details>



The purpose and scope of this page is to document the end-to-end verification infrastructure (`.sandcastle/verify/`) and agent-run verification feature specifications (`.agents/skills/verify/`). While unit tests mock agent providers and sandbox layers, the verification harness exercises real providers, authentic CLI tools, real git repositories, and live cloud containers inside isolated "worlds". This page details the script architecture, world lifecycle management, ledger leak detection, attribution engines, and agent/sandbox validation rules.

Sources: [.sandcastle/verify/verify.ts:1-15](), [.agents/skills/verify/SKILL.md:1-12]()

---

## 1. The World Abstraction and Isolation (`world.ts`)

A **world** represents an isolated scratch environment where Sandcastle verification runs. It isolates execution so that tests never interfere with host repositories, maintainer home directories, or global cloud state.

A world is initialized under `$TMPDIR/sandcastle-verify/<run id>/` and contains:
- A scratch git project with an initial commit on `main` [.agents/skills/verify/SKILL.md:12-15]().
- A local bare git repository configured as the project's `origin` remote [.agents/skills/verify/SKILL.md:15]().
- The current Sandcastle codebase packed via `npm pack` and installed into the scratch project as `@ai-hero/sandcastle` [.sandcastle/verify/world.ts:203-212]().
- Dedicated `HOME` and `TMPDIR` paths (`<world>/home` and `<world>/tmp`) [.agents/skills/verify/SKILL.md:17]().

Worlds are serialized to disk as `world.json` and validated at runtime using Zod schemas (`WorldSchema` and `BaselineSchema`) [.sandcastle/verify/world.ts:58-83]().

Sources: [.sandcastle/verify/world.ts:1-90](), [.agents/skills/verify/SKILL.md:1-20]()

---

## 2. Harness Verbs and Command Router (`verify.ts`)

The harness script `verify.ts` acts as the command-line entry point for all verification operations. Every command except `world` requires a valid run ID as its first argument [.sandcastle/verify/verify.ts:1-15]().

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    V1["Create New World"]
    V2["Run Diagnostic Doctor"]
    V3["Generate Ledger Report"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    W["newWorld() [.sandcastle/verify/verify.ts:118-131]()"]
    D["doctor() [.sandcastle/verify/verify.ts:99-116]()"]
    L["runLedger() [.sandcastle/verify/ledger.ts:1-40]()"]
  end

  V1 --> W
  V2 --> D
  V3 --> L
```
*Diagram 1: Mapping verification verbs to underlying harness functions.*

Sources: [.sandcastle/verify/verify.ts:1-197](), [.sandcastle/verify/world.ts:214-250]()

---

## 3. Configuration, Agents, and Cheap Models (`lib.ts`)

The verification harness enforces that tests use the cheapest viable model for each supported agent provider to maximize speed and cost efficiency without compromising the integrity of the sandbox seam [.sandcastle/verify/lib.ts:53-64]().

### Supported Agents and Cheap Models
- **claudeCode**: `claude-haiku-5-5` [.sandcastle/verify/lib.ts:58]()
- **pi**: `anthropic/claude-haiku-5-5` (with provider-specific options like `{ thinking: "off" }`) [.sandcastle/verify/lib.ts:59-74]()
- **codex**: `gpt-6-luna` [.sandcastle/verify/lib.ts:60]()
- **cursor**: `composer-2` [.sandcastle/verify/lib.ts:61]()
- **opencode**: `opencode/big-pickle` [.sandcastle/verify/lib.ts:62]()
- **copilot**: `claude-haiku-4.5` [.sandcastle/verify/lib.ts:63]()

API keys are loaded automatically from `.sandcastle/.env` (or inherited from the parent repository's git common directory if invoked from a worktree) via `loadKeys()` [.sandcastle/verify/lib.ts:139-183](). Secret values appearing in command output or environment traces are automatically redacted using regular expression heuristics (`redact` and `secretsIn`) [.sandcastle/verify/lib.ts:187-204]().

Sources: [.sandcastle/verify/lib.ts:1-241](), [.agents/skills/verify/SKILL.md:42-51]()

---

## 4. The Verification Ledger and Leak Detection (`ledger.ts`, `attribution.ts`)

The ledger inspects system state after a run completes to ensure no resources, processes, containers, or environment variables leaked outside the world [.~sandcastle/verify/ledger.ts:1-6].

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    InspectGit["Check Git Remote & Branches"]
    InspectContainers["Check Containers & Images"]
    InspectEnv["Classify Environment Variables"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    GitSec["gitState() [.sandcastle/verify/ledger.ts:52-93]()"]
    ContSec["containersAndImages() [.sandcastle/verify/ledger.ts:125-159]()"]
    EnvCls["classifyEnv() [.sandcastle/verify/envLeaks.ts:1-40]()"]
  end

  InspectGit --> GitSec
  InspectContainers --> ContSec
  InspectEnv --> EnvCls
```
*Diagram 2: Ledger inspection pipelines mapping natural language checks to code entities.*

### Ledger Sections
1. **Git Remote and Branches (`gitState`)**: Detects unexpected pushes to remotes, uncommitted working tree modifications, or lingering temporary branches matching `sandcastle/` patterns [.sandcastle/verify/ledger.ts:52-93]().
2. **Leftover Worktrees (`worktrees`)**: Checks for orphan `.sandcastle/worktrees/` directories or unapplied patch files [.sandcastle/verify/ledger.ts:96-123]().
3. **Containers and Images (`containersAndImages`)**: Scans Docker/Podman engines and uses pure attribution functions (`attributeImage`) to determine whether residual container images belong to the current world, another active world, or represent an uncleaned leak [.sandcastle/verify/ledger.ts:125-159](), [.sandcastle/verify/attribution.ts:60-106]().
4. **File System Samples (`sampleContents`)**: Samples temporary files to verify whether shared `$TMPDIR` entries contain references to the world ID or directory path (`sharedTmpEntryIsWorlds`) [.sandcastle/verify/ledger.ts:161-196](), [.sandcastle/verify/attribution.ts:113-120]().
5. **Environment Leaks (`classifyEnv`)**: Validates process and sandbox environments against declared keys and canary tokens, flagging undeclared host secrets [.sandcastle/verify/envLeaks.ts:1-48]().

Sources: [.sandcastle/verify/ledger.ts:1-359](), [.sandcastle/verify/attribution.ts:1-128](), [.sandcastle/verify/envLeaks.ts:1-48]()

---

## 5. Agent and Sandbox Feature Documentation (`.agents/skills/verify`)

The feature documentation under `.agents/skills/verify/features/` defines exact entry points and expected proof criteria for every combination of agent and sandbox provider.

### Sandbox Providers Verified
- **bwrap**: Linux/WSL2 native bind-mount sandbox using Bubblewrap (`bwrap --ro-bind`), verifying unprivileged user namespace containment and process cleanup [.agents/skills/verify/features/sandboxes.md:10-34]().
- **docker / podman**: Containerized bind-mount providers executing with volume mounts, custom UIDs/GIDs, and automatic container pruning [.agents/skills/verify/features/sandboxes.md:42-64]().
- **vercel / daytona / e2b / modal / sprites**: Isolated remote sandbox providers utilizing two-phase synchronization (`syncIn` and `syncOut`) via git bundles [.agents/skills/verify/features/sandboxes.md:65-73](), [.agents/skills/verify/features/agents.md:1-46]().

Sources: [.agents/skills/verify/features/sandboxes.md:1-135](), [.agents/skills/verify/features/agents.md:1-46]()

---

# Page: Build, CI/CD, and Code Quality

# Build, CI/CD, and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/standard-schema-dependency.md](.changeset/standard-schema-dependency.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/coverage-gate-core.test.ts](scripts/coverage-gate-core.test.ts)
- [scripts/coverage-gate-core.ts](scripts/coverage-gate-core.ts)
- [scripts/coverage-gate-v8.ts](scripts/coverage-gate-v8.ts)
- [scripts/coverage-gate.ts](scripts/coverage-gate.ts)
- [tests/publicTypeDependencies.test.ts](tests/publicTypeDependencies.test.ts)

</details>



## Purpose and Scope

This page provides an overview of the build pipeline, continuous integration and deployment (CI/CD) pipelines, release orchestration via Changesets, and code quality-gate tooling in `scripts/` [package.json:57-84](). Sandcastle maintains rigorous standards through automated typechecking, build verification, public API reports, lint ratchets, and coverage floors.

As a parent page, this overview covers the high-level architecture. For detailed technical specifications, see the child pages:
- [Build and Package Configuration](#10.1)
- [Quality Gates: Lint Ratchet and Coverage](#10.2)
- [GitHub Actions and Release Process](#10.3)
- [Documentation, ADRs, and Design Notes](#10.4)

Sources: [package.json:57-84](), [.github/workflows/ci.yml:1-63]()

---

## Build and Package Configuration

The build pipeline compiles TypeScript sources from `src/` into distributable CJS/ESM modules in `dist/` using `tsup` [package.json:58](). Package configuration defines an explicit export map for core entrypoints and optional sandbox providers [package.json:8-53](), binary mapping for the `sandcastle` CLI [package.json:54-56](), peer dependencies for isolated container providers [package.json:131-137](), and post-build verification scripts such as public type checks and API reports [package.json:59,82-83]().

For details on `package.json` scripts, export maps, `tsconfig.json`/`tsup.config.ts`, dist output, public API exports and api-report, peer dependencies, and dependency-cruiser checks, see [Build and Package Configuration](#10.1).

```mermaid
graph TD
  subgraph "Build_Pipeline"
    ["package.json"] -- "runs" --> ["tsup"]
    ["tsup"] -- "compiles" --> ["src/index.ts"]
    ["src/index.ts"] -- "outputs" --> ["dist_directory"]
    ["postbuild"] -- "runs" --> ["scripts/check-public-types-effect-free.mjs"]
  end

  subgraph "Code_Entity_Space"
    ["tsup"] --> ["package.json_build_script"]
    ["dist_directory"] --> ["package.json_exports"]
    ["scripts/check-public-types-effect-free.mjs"] --> ["package.json_postbuild"]
  end
```

Sources: [package.json:1-158]()

---

## Quality Gates: Lint Ratchet and Coverage

Sandcastle enforces strict code quality through custom ratchet scripts located in `scripts/` [package.json:66-81](). The lint ratchet tracks and prevents regression against established baseline rule violations across source files, test casts, and git configurations. Concurrently, coverage gates ensure that refactored or migrated legacy test suites maintain line-coverage floors enforced via Istanbul and V8 raw coverage mapping [scripts/coverage-gate.ts:1-32]().

For details on `lint-ratchet.ts`, baseline JSON files, `coverage-gate.ts`, `coverage-floor.ts`, oxlint/biome configurations, and `.sandcastle/CODING_STANDARDS.md`, see [Quality Gates: Lint Ratchet and Coverage](#10.2).

```mermaid
graph TD
  subgraph "Quality_Gate_Toolset"
    ["npm_run_lint"] -- "invokes" --> ["scripts/lint-ratchet.ts"]
    ["npm_run_coverage_gate"] -- "invokes" --> ["scripts/coverage-gate.ts"]
    ["scripts/coverage-gate.ts"] -- "reads" --> ["scripts/coverage-gate-core.ts"]
    ["scripts/coverage-gate.ts"] -- "uses" --> ["scripts/coverage-gate-v8.ts"]
  end

  subgraph "Verification_Space"
    ["scripts/lint-ratchet.ts"] -- "checks" --> ["package.json"]
    ["scripts/coverage-gate.ts"] -- "validates" --> ["src/"]
  end
```

Sources: [package.json:66-81](), [scripts/coverage-gate.ts:1-53](), [scripts/coverage-gate-core.ts:1-5]()

---

## GitHub Actions and Release Process

Continuous integration workflows execute on GitHub Actions across Linux (`ubuntu-latest`), Windows (`windows-latest`), and macOS (`macos-latest`) runners [.github/workflows/ci.yml:26,72,97](). These jobs validate formatting via Biome [,.github/workflows/ci.yml:36](), enforce Bubblewrap containment constraints on Linux [.github/workflows/ci.yml:41-46](), execute typechecking [.github/workflows/ci.yml:47](), generate API reports [.github/workflows/ci.yml:56](), and run Vitest project suites [.github/workflows/ci.yml:61,89,105](). Additionally, Changesets handles versioning and publishing to npm [package.json:73](), while self-hosted agent workflows automate issue implementation and code review.

For details on the CI workflow, Changesets-driven release workflow, and agent-driven workflows (`implement`, `implement-pr`, `review`, `explore`, `update-branch`), see [GitHub Actions and Release Process](#10.3).

```mermaid
graph TD
  subgraph "GitHub_Actions_Workflows"
        [".github/workflows/ci.yml"] -- "runs on push/PR" --> ["ubuntu-latest"]
        [".github/workflows/ci.yml"] -- "runs on windows" --> ["windows-latest"]
        [".github/workflows/ci.yml"] -- "runs on macos" --> ["macos-latest"]
  end

  subgraph "Release_And_Agents"
        ["Changesets"] -- "publishes via" --> ["package.json"]
        ["Agent_Workflows"] -- "triggers" --> ["implement.ts"]
  end
```

Sources: [.github/workflows/ci.yml:1-105](), [package.json:73]()

---

## Documentation, ADRs, and Design Notes

Project knowledge is preserved through structured markdown documentation stored in `docs/` and `.sandcastle/`. This includes user guides (`docs/guide/`), contributor documents (`docs/agents/`), Architecture Decision Records (`docs/adr/`), and temporary design notes (`ideas/`, `plans/`, `research/`).

For details on the markdown documentation set, `toc.json`, contributor guides, and the ADR index, see [Documentation, ADRs, and Design Notes](#10.4).

Sources: [.sandcastle/implement-prompt.md:1-62]()

---

# Page: Build and Package Configuration

# Build and Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/codex-effort-max.md](.changeset/codex-effort-max.md)
- [.changeset/standard-schema-dependency.md](.changeset/standard-schema-dependency.md)
- [.dependency-cruiser.mjs](.dependency-cruiser.mjs)
- [CHANGELOG.md](CHANGELOG.md)
- [api-report/index.api.md](api-report/index.api.md)
- [docs/guide/agent-providers.md](docs/guide/agent-providers.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/api-report.ts](scripts/api-report.ts)
- [scripts/check-public-types-effect-free.mjs](scripts/check-public-types-effect-free.mjs)
- [scripts/copy-templates.mjs](scripts/copy-templates.mjs)
- [scripts/ensure-build.ts](scripts/ensure-build.ts)
- [scripts/entry-points.test.ts](scripts/entry-points.test.ts)
- [scripts/entry-points.ts](scripts/entry-points.ts)
- [scripts/tsconfig.json](scripts/tsconfig.json)
- [tests/publicTypeDependencies.test.ts](tests/publicTypeDependencies.test.ts)
- [tsup.config.ts](tsup.config.ts)

</details>



This page documents the build pipeline, TypeScript configuration, and package distribution strategy for Sandcastle. It details how the source code in `src/` is transformed into the `dist/` artifacts used by both the CLI and programmatic consumers, how the project maintains strict architectural boundaries regarding its internal use of the Effect library, how public types are validated via API Extractor, and how code quality tooling is configured.

## Purpose and Scope

The build and package configuration ensures that Sandcastle compiles cleanly into dual ESM outputs (for library consumers and the `sandcastle` CLI binary), bundles appropriate subpath exports for all sandbox providers, strips internal Effect types from public declarations, verifies import boundaries via dependency-cruiser, and integrates code quality hooks via Husky, lint-staged, and Biome/Oxlint.

Sources: [package.json:1-158](), [tsup.config.ts:1-46]()

---

## Build Pipeline and Scripts

Sandcastle uses `tsup` as its primary build tool, orchestrated alongside custom Node scripts for template copying, type checking, and effect-leak detection.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `build` | `tsup` | Compiles TypeScript source to ESM in `dist/` using `tsup.config.ts`. [package.json:58-58](), [tsup.config.ts:9-46]() |
| `postbuild` | `node scripts/copy-templates.mjs && node scripts/check-public-types-effect-free.mjs` | Copies static templates and runs the Effect-leak check on built declarations. [package.json:59-59]() |
| `pretest` | `tsx scripts/ensure-build.ts` | Conditionally runs `npm run build` if `dist/` is missing or older than source inputs. [package.json:60-60](), [scripts/ensure-build.ts:1-85]() |
| `typecheck` | `tsc --noEmit && tsc --noEmit -p tests/tsconfig.json` | Performs static analysis across source and test files. [package.json:64-64]() |
| `lint` | `tsc --noEmit -p scripts/tsconfig.json && tsx scripts/lint-ratchet.ts` | Runs strict type checking on scripts and executes the lint ratchet. [package.json:66-66]() |
| `api:report` | `tsx scripts/api-report.ts` | Generates or verifies public API declarations using API Extractor. [package.json:83-83](), [scripts/api-report.ts:1-97]() |
| `release` | `changeset publish` | Publishes the package to the registry via Changesets. [package.json:73-73]() |

### Build Data Flow

The following diagram illustrates the transformation from source files to the final `dist/` directory structure and verification passes.

**Build Artifact Generation**
```mermaid
graph TD
  subgraph "SourceSpace"
    srcMain["src/main.ts"] --> tsup[tsup]
    srcIndex["src/index.ts"] --> tsup
    srcSandboxes["src/sandboxes/*.ts"] --> tsup
    pkgJson["package.json"] --> tsup
  end

  subgraph "DistributionSpace"
    tsup -- "CLI Binary" --> distMain["dist/main.js"]
    tsup -- "Library Entry" --> distIndex["dist/index.js"]
    tsup -- "Type Definitions" --> distTypes["dist/*.d.ts"]
    tsup -- "Provider Bundles" --> distSandboxes["dist/sandboxes/*.js"]
  end

  subgraph "VerificationPasses"
    distTypes --> checkEffect["scripts/check-public-types-effect-free.mjs"]
    distTypes --> apiExtractor["scripts/api-report.ts"]
    dependencyCruiser[".dependency-cruiser.mjs"] --> lintPass["npm run lint"]
  end
```
Sources: [tsup.config.ts:9-23](), [package.json:54-56](), [scripts/check-public-types-effect-free.mjs:37-51](), [scripts/api-report.ts:79-90]()

---

## TypeScript and Compiler Configuration

Sandcastle utilizes TypeScript targeting `ES2022` with `NodeNext` module resolution.

*   **Compiler Settings**: The build uses `strict: true` and `noUncheckedIndexedAccess: true` to enforce strict type checking across modules.
*   **Version Injection**: During the build, `tsup` injects the package version from `package.json` into the `__SANDCASTLE_VERSION__` constant using the `define` configuration option. [tsup.config.ts:34-36]()
*   **ESM/CJS Compatibility Banner**: Because bundled CJS dependencies (such as `undici` via `@effect/platform-node`) utilize `require()` for Node built-ins, `tsup.config.ts` injects a compatibility banner that defines `require` via `createRequire(import.meta.url)`. [tsup.config.ts:37-45]()

Sources: [tsup.config.ts:1-46](), [package.json:1-3]()

---

## Effect-Free Public Types

A core architectural constraint of Sandcastle is that the `effect` library, which powers internal orchestration and error handling, must never leak into public `.d.ts` declaration files. This ensures consumers are not forced to adopt Effect to consume Sandcastle's types.

### Enforcement Mechanism
The `scripts/check-public-types-effect-free.mjs` script recursively walks the `dist/` directory and fails the build if any `.d.ts` file contains string imports matching `effect` or `@effect/*`. [scripts/check-public-types-effect-free.mjs:15-33]()

```javascript
/** Matches a string-literal module specifier of `effect` or `@effect/<sub>`. */
const EFFECT_IMPORT_PATTERN =
  /(?<quote>["'])(?:effect(?:\/[^"']+)?|@effect\/[^"']+)\k<quote>/u;
```
[scripts/check-public-types-effect-free.mjs:15-16]()

If any offender is detected, the script outputs the exact file, line number, and offending snippet, terminating the build process with a non-zero exit code. [scripts/check-public-types-effect-free.mjs:60-73]

Sources: [scripts/check-public-types-effect-free.mjs:1-75]()

---

## Package Entrypoints, Exports, and Peer Dependencies

The `tsup.config.ts` file defines explicit entry points corresponding to the package export map in `package.json`. This enables consumers to import specific sandbox providers (e.g., `@ai-hero/sandcastle/sandboxes/docker`) without pulling in unnecessary provider SDKs.

### Export Map and Entry Points
*   **Main Entry**: `src/index.ts` exported at `.` (`./dist/index.js` and `./dist/index.d.ts`). [package.json:8-12]()
*   **CLI Binary**: `src/main.ts` mapped under `"bin": { "sandcastle": "dist/main.js" }`. [package.json:54-56]()
*   **Sandbox Providers**: Subpaths for `docker`, `podman`, `vercel`, `daytona`, `e2b`, `modal`, `no-sandbox`, `bwrap`, `seatbelt`, and `sprites`. [package.json:13-52](), [tsup.config.ts:13-22]()

### Peer Dependencies and Externalization
Optional provider SDKs are declared as `peerDependencies` with `peerDependenciesMeta` marking them optional, and are listed in `external` within `tsup.config.ts`:
*   `@vercel/sandbox` [package.json:134-141]()
*   `@daytona/sdk` [package.json:132-144]()
*   `@fly/sprites` [package.json:133-145]()
*   `e2b` [package.json:135-148]()
*   `modal` [package.json:136-152]()

**Code-to-System Mapping: Package Definitions and Boundaries**
```mermaid
graph LR
  subgraph "CodeEntitySpace"
    tsupConfig["tsup.config.ts"]
    pkgJson["package.json"]
    checkScript["scripts/check-public-types-effect-free.mjs"]
    apiReportScript["scripts/api-report.ts"]
    depCruiser[".dependency-cruiser.mjs"]
  end

  subgraph "SystemRoleSpace"
    exportMap["Subpath Export Resolution"]
    peerDep["Optional Peer Dependencies"]
    effectGuard["Effect Type-Leak Shield"]
    apiValidator["API Extractor Report Check"]
    importBoundary["Dependency Cruiser Boundary Enforcement"]
  end

  tsupConfig -- "Defines entry map" --> exportMap
  pkgJson -- "Declares exports &" --> peerDep
  checkScript -- "Scans dist/*.d.ts via" --> effectGuard
  apiReportScript -- "Invokes Extractor on" --> apiValidator
  depCruiser -- "Validates import paths via" --> importBoundary
```
Sources: [tsup.config.ts:9-33](), [package.json:8-56](), [scripts/check-public-types-effect-free.mjs:15-51](), [scripts/api-report.ts:13-75](), [.dependency-cruiser.mjs:11-52]()

---

## Public API Extractor Reports

Sandcastle uses Microsoft API Extractor via `scripts/api-report.ts` to generate API report files stored under `api-report/` (such as `index.api.md`). [scripts/api-report.ts:13-22]()

*   **Execution**: Running `npm run api:report` builds declarations and validates that the public API surface has not changed unexpectedly. In CI, `npm run api:report -- --check` fails if the generated report differs from the committed baseline. [scripts/api-report.ts:77-97]()
*   **Purpose**: This ensures that breaking changes to the public API are explicitly caught and reviewed by maintainers. [scripts/api-report.ts:1-10]()

Sources: [scripts/api-report.ts:1-97](), [tests/publicTypeDependencies.test.ts:32-61]()

---

## Code Quality, Linting, and Formatting

*   **Dependency Cruiser**: Enforces architectural import rules (e.g., tests must import via public package entry points rather than relative paths into `src/`). [.dependency-cruiser.mjs:18-44]()
*   **Formatting and Linting**: Handled via Biome (`npm run format`) and Oxlint, along with TypeScript static checks (`npm run lint`). [package.json:64-71]()
*   **Pre-commit Hooks**: Husky (`npm run prepare`) and `lint-staged` integrate quality gates directly into Git commit workflows. [package.json:72-72](), [package.json:116-117]()

Sources: [.dependency-cruiser.mjs:1-71](), [package.json:64-72]()

---

# Page: Quality Gates: Lint Ratchet and Coverage

# Quality Gates: Lint Ratchet and Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint-shrink.yml](.github/workflows/lint-shrink.yml)
- [.oxlintrc.json](.oxlintrc.json)
- [.sandcastle/CODING_STANDARDS.md](.sandcastle/CODING_STANDARDS.md)
- [.sandcastle/tsconfig.typecheck.json](.sandcastle/tsconfig.typecheck.json)
- [scripts/coverage-baseline.json](scripts/coverage-baseline.json)
- [scripts/coverage-e2e.ts](scripts/coverage-e2e.ts)
- [scripts/coverage-floor-core.test.ts](scripts/coverage-floor-core.test.ts)
- [scripts/coverage-floor-core.ts](scripts/coverage-floor-core.ts)
- [scripts/coverage-floor.ts](scripts/coverage-floor.ts)
- [scripts/coverage-gate-core.test.ts](scripts/coverage-gate-core.test.ts)
- [scripts/coverage-gate-core.ts](scripts/coverage-gate-core.ts)
- [scripts/coverage-gate-v8.ts](scripts/coverage-gate-v8.ts)
- [scripts/coverage-gate.ts](scripts/coverage-gate.ts)
- [scripts/lint-baseline.json](scripts/lint-baseline.json)
- [scripts/lint-ratchet-config.ts](scripts/lint-ratchet-config.ts)
- [scripts/lint-ratchet-core.test.ts](scripts/lint-ratchet-core.test.ts)
- [scripts/lint-ratchet-core.ts](scripts/lint-ratchet-core.ts)
- [scripts/lint-ratchet-sources.ts](scripts/lint-ratchet-sources.ts)
- [scripts/lint-ratchet.ts](scripts/lint-ratchet.ts)
- [scripts/test-baseline.json](scripts/test-baseline.json)
- [scripts/typecheck-baseline.json](scripts/typecheck-baseline.json)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope
This page details the quality gate architecture of the Sandcastle codebase. It covers the maintenance of strict static analysis via the ratchet tooling in `scripts/`, the baseline management files, linter rules configured in `.oxlintrc.json` and `tsconfig.json`, coverage gating mechanisms, and development principles defined in `.sandcastle/CODING_STANDARDS.md`.

---

## 1. Coding Standards and Architecture Principles
Sandcastle enforces strict architectural rules via `.sandcastle/CODING_STANDARDS.md`. These principles govern Effect usage, typed error hierarchies, container-safe path manipulation, and linter ratcheting.

Key structural rules include:
- **Effect Primitives over Promises**: Inner logic should delegate to Effect for type-safe error tracking and dependency injection, while user-facing APIs wrap these in promises [.sandcastle/CODING_STANDARDS.md:1-11]().
- **Typed Errors**: Never use raw `Error` inside Effect closures; always use tagged errors defined in `src/errors.ts` to maintain a narrow failure channel [.sandcastle/CODING_STANDARDS.md:15-33]().
- **Container Path Normalization**: Paths destined for sandbox execution must use `posix.join` from `node:path` to prevent Windows backslash insertion issues in container operations [.sandcastle/CODING_STANDARDS.md:61-64]().
- **Path Separation Matching**: When comparing git-derived paths with node-derived paths, separators must be normalized to forward slashes to avoid platform-specific test failures [.sandcastle/CODING_STANDARDS.md:67-69]().

```mermaid
graph TD
    sub5["User-Facing Promise Boundary"]
    sub7["Effect Gen-Block Execution"]
    sub9["Typed Tagged Error Channel"]

    sub5 -->|Delegates to| sub7
    sub7 -->|Fails with| sub9

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Effect boundary and typed error propagation pattern.*

Sources: `.sandcastle/CODING_STANDARDS.md:1-102]()`

---

## 2. The Lint, Test, and Typecheck Ratchet Engine
The ratchet tooling located in `scripts/` enforces strict bounds on lint violations, legacy test locations, and tooling type errors. Rather than blocking builds entirely on historical tech debt, Sandcastle maintains baselines that can only shrink over time.

### Ratchet Architecture and Data Flow
The ratchet runner `scripts/lint-ratchet.ts` executes multiple violation collectors defined in `scripts/lint-ratchet-sources.ts`, tallies them using pure functions in `scripts/lint-ratchet-core.ts`, and compares the resulting counts against baseline JSON files.

```mermaid
graph TD
    OxlintCollect["collectOxlint()"] --> Aggregate["countViolations()"]
    EffectCollect["collectEffect()"] --> Aggregate
    DirectiveCollect["collectDirectives()"] --> Aggregate
    Aggregate --> CompareFn["compare(found, baseline)"]
    BaselineJSON["scripts/lint-baseline.json"] --> CompareFn
    CompareFn -->|Grown violations| Fail["Fail Build"]
    CompareFn -->|Stale/Fallen counts| Shrink["Optional Shrink / Pass"]

    classDef default stroke:#000,fill:#fff;
```
*Title: "Ratchet Data Flow and Comparison Pipeline"*

### Key Ratchet Modules
- **`scripts/lint-ratchet.ts`**: Main entrypoint that orchestrates the three primary ratchets: the lint ratchet, the test ratchet, and the typecheck ratchet [scripts/lint-ratchet.ts:73-110]().
- **`scripts/lint-ratchet-core.ts`**: Contains pure functions for violation aggregation (`countViolations`), comparison (`compare`), baseline shrinking (`shrink`), drift reporting (`driftReport`), and test assertions counting (`matchObjectUndefinedCount`) [scripts/lint-ratchet-core.ts:27-192]().
- **`scripts/lint-ratchet-sources.ts`**: Collects violations from `oxlint`, the Effect language service (`effect-language-service`), inline directive comments, raw git spawns, and legacy test files [scripts/lint-ratchet-sources.ts:93-201]().
- **`scripts/lint-ratchet-config.ts`**: Defines exemptions, entry point arrays (`ENTRY_POINTS`), test file globs (`TEST_FILES`), and allowed inline directives (`ALLOWED_DIRECTIVES`) [scripts/lint-ratchet-config.ts:12-136]().

Sources: `scripts/lint-ratchet.ts:1-176](), `scripts/lint-ratchet-core.ts:1-198](), `scripts/lint-ratchet-sources.ts:1-203](), `scripts/lint-ratchet-config.ts:1-137()`

---

## 3. Linter Configurations: Oxlint and Effect Language Service
Static analysis relies on two primary configuration layers: `.oxlintrc.json` and the TypeScript compiler plugin for Effect.

### Oxlint Configuration
`.oxlintrc.json` activates correctness, suspicious, pedantic, performance, and style categories as errors [.oxlintrc.json:24-30](). It also enforces strict type-aware linting (`"typeAware": true`) and prohibits direct invocation of `Effect.runPromise` outside designated entry points [.oxlintrc.json:31-32, 96-128]().

### Effect Language Service Plugin
Configured via `tsconfig.json`, the `@effect/language-service` plugin runs checks during `npm run lint` to enforce Effect best practices, such as preventing floating effects (`floatingEffect`), raw promises in synchronous Effect code (`newPromise`), and incorrect error channel types (`anyUnknownInErrorContext`) [tsconfig.json:34-114]().

```mermaid
graph TD
    OxlintCheck["oxlint --format json"] --> OxlintResults["OxlintOutput Zod Schema"]
    EffectCheck["effect-language-service diagnostics"] --> EffectResults["EffectOutput Zod Schema"]
    OxlintResults --> RatchetEval["scripts/lint-ratchet.ts"]
    EffectResults --> RatchetEval

    classDef default stroke:#000,fill:#fff;
```
*Title: "Static Analysis Collection and Validation Pipeline"*

Sources: `.oxlintrc.json:1-161](), `tsconfig.json:1-118]()`

---

## 4. Baseline Files and Shrink Workflows
To prevent regressions while allowing existing technical debt to be cleaned up incrementally, Sandcastle maintains version-controlled baseline files:
- **`scripts/lint-baseline.json`**: Records historical lint violations grouped by file and rule [scripts/lint-baseline.json:1-201]().
- **`scripts/test-baseline.json`**: Tracks legacy test files residing outside the standard `tests/` directory [scripts/test-baseline.json:1-137]().
- **`scripts/typecheck-baseline.json`**: Records typechecking errors within the `.sandcastle/` directory tooling.
- **`scripts/coverage-baseline.json`**: Sets line coverage minimum thresholds for end-to-end test execution [scripts/coverage-baseline.json:1-5]().

### The Shrink Workflow
When violations are fixed, baselines can be automatically updated. The GitHub Actions workflow `.github/workflows/lint-shrink.yml` runs `npm run lint:shrink`, which invokes `shrink()` from `scripts/lint-ratchet-core.ts` to lower baseline counts and remove zero-count entries without ever raising them [.sandcastle/CODING_STANDARDS.md:99-100]().

Sources: `scripts/lint-baseline.json:1-201](), `scripts/test-baseline.json:1-137](), `scripts/coverage-baseline.json:1-5](), `.github/workflows/lint-shrink.yml:1-30]()`

---

## 5. Coverage Gates, Floors, and E2E Reporting
Sandcastle verifies test coverage integrity through dedicated gating scripts and CI pipeline steps.

### Coverage Scripts
- **`scripts/coverage-floor.ts`**: Evaluates coverage reports against `scripts/coverage-baseline.json` to ensure line coverage does not fall below established thresholds.
- **`scripts/coverage-gate.ts`**: Merges coverage artifacts across multiple runner environments (such as Windows and Linux hosts) to provide a unified coverage view.
- **`scripts/coverage-e2e.ts`**: Manages test execution parameters specifically for end-to-end suites.

```mermaid
graph TD
    VitestE2E["Vitest E2E Test Run"] --> CoverageJSON["coverage/e2e/coverage-final.json"]
    CoverageJSON --> CoverageFloor["scripts/coverage-floor.ts"]
    CoverageBaseline["scripts/coverage-baseline.json"] --> CoverageFloor
    CoverageFloor -->|Meets threshold| Pass["Coverage Gate Passed"]
    CoverageFloor -->|Below threshold| Fail["Coverage Gate Failed"]

    classDef default stroke:#000,fill:#fff;
```
*Title: "Coverage Floor Validation Flow"*

### CI Integration
In `.github/workflows/ci.yml`, coverage validation runs immediately following unit and end-to-end test execution. The workflow executes vitest across projects (`--project tooling --project legacy`) and verifies coverage constraints using `npm run coverage:floor` [.github/workflows/ci.yml:58-62]().

Sources: `scripts/coverage-floor.ts:1-50](), `scripts/coverage-gate.ts:1-50](), `scripts/coverage-e2e.ts:1-50](), `.github/workflows/ci.yml:1-106]()`

---

# Page: GitHub Actions and Release Process

# GitHub Actions and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-explore.yml](.github/workflows/agent-explore.yml)
- [.github/workflows/agent-implement-pr.yml](.github/workflows/agent-implement-pr.yml)
- [.github/workflows/agent-implement.yml](.github/workflows/agent-implement.yml)
- [.github/workflows/agent-review.yml](.github/workflows/agent-review.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.sandcastle/agent-workflows/explore/explore.ts](.sandcastle/agent-workflows/explore/explore.ts)
- [.sandcastle/agent-workflows/explore/extraction.md](.sandcastle/agent-workflows/explore/extraction.md)
- [.sandcastle/agent-workflows/explore/prompt.md](.sandcastle/agent-workflows/explore/prompt.md)
- [.sandcastle/implement-prompt.md](.sandcastle/implement-prompt.md)
- [.sandcastle/merge-prompt.md](.sandcastle/merge-prompt.md)
- [.sandcastle/review-prompt.md](.sandcastle/review-prompt.md)
- [.sandcastle/run.ts](.sandcastle/run.ts)
- [scripts/coverage-gate-core.test.ts](scripts/coverage-gate-core.test.ts)
- [scripts/coverage-gate-core.ts](scripts/coverage-gate-core.ts)
- [scripts/coverage-gate-v8.ts](scripts/coverage-gate-v8.ts)
- [scripts/coverage-gate.ts](scripts/coverage-gate.ts)

</details>



This page documents the continuous integration (CI) pipeline, the Changesets-driven release workflow, and the self-hosted agent-driven workflows that operate Sandcastle on its own repository. These automated systems ensure code quality across multiple operating systems, publish package versions to npm, and drive autonomous issue resolution via GitHub Actions and programmatic orchestrators.

---

## 10.3.1 Continuous Integration (CI) Pipeline

The CI pipeline is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-106] and executes on every push to `main`, pull request, and merge group event. It runs across three parallel jobs (`ci`, `windows`, and `macos`) to validate platform-specific sandboxing features (Bubblewrap on Linux, Windows no-sandbox argv rules, and macOS Seatbelt).

```mermaid
graph TD
    subgraph "CI Workflow [.github/workflows/ci.yml]"
        Trigger["Push / PR / Merge Group"] --> JobCI["ci (ubuntu-latest)"]
        Trigger --> JobWin["windows (windows-latest)"]
        Trigger --> JobMac["macos (macos-latest)"]
    end

    subgraph "Job: ci"
        JobCI --> Format["npm run format:check"]
        Format --> Bwrap["Install Bubblewrap & AppArmor fix"]
        Bwrap --> Typecheck["npm run typecheck"]
        Typecheck --> Build["npm run build"]
        Build --> ApiReport["npm run api:report -- --check"]
        ApiReport --> Lint["npm run lint"]
        Lint --> Tests["vitest run --project tooling --project legacy"]
        Tests --> CovFloor["npm run coverage:floor"]
    end

    subgraph "Job: windows"
        JobWin --> WinBuild["Vitest e2e & windows coverage upload"]
        WinBuild --> WinLegacy["vitest run --project legacy src/sandboxes/no-sandbox.test.ts"]
    end

    subgraph "Job: macos"
        JobMac --> MacBuild["npm run build"]
        MacBuild --> MacE2E["npx vitest run --project e2e (Seatbelt validation)"]
    end
```
*Sources: [.github/workflows/ci.yml:1-106]*

### Key Jobs and Platform Constraints
- **`ci` (Ubuntu)**: Installs Bubblewrap (`bwrap`) and lifts Ubuntu 24.04 unprivileged user namespace restrictions (`kernel.apparmor_restrict_unprivileged_userns=0`) to validate host-level containment [.github/workflows/ci.yml:41-46]. Executes Biome formatting checks [.github/workflows/ci.yml:36], TypeScript type checking [.github/workflows/ci.yml:47], packaging build [.github/workflows/ci.yml:53], public API report checks (`api:report`) [.github/workflows/ci.yml:56], linting [.github/workflows/ci.yml:57], and Vitest suites (`tooling`, `legacy`) along with the coverage floor check [.github/workflows/ci.yml:61-62].
- **`windows` (Windows)**: Configures `core.autocrlf false`, runs e2e tests capturing V8 coverage reports, uploads the `e2e-coverage-windows` artifact [.github/workflows/ci.yml:74-87], and executes platform-specific Windows no-sandbox integration tests (`src/sandboxes/no-sandbox.test.ts`) [.github/workflows/ci.yml:89].
- **`macos` (macOS)**: Builds the distribution and runs the `e2e` project to validate macOS `seatbelt()` isolation mechanics [.github/workflows/ci.yml:97-105].

Sources: [.github/workflows/ci.yml:1-106]

---

## 10.3.2 Changesets Release Workflow

The automated release process is managed via GitHub Actions in `.github/workflows/release.yml` [.github/workflows/release.yml:1-44] in conjunction with [Changesets](https://github.com/changesets/changesets). 

```mermaid
graph TD
    subgraph "Release Workflow [.github/workflows/release.yml]"
        PushMain["Push to main branch"] --> Checkout["actions/checkout@v4"]
        Checkout --> SetupNode["actions/setup-node@v4 (Node 24)"]
        SetupNode --> Install["npm ci"]
        Install --> Build["npm run build"]
        Build --> ChangesetAction["changesets/action@v1"]
    end

    ChangesetAction -->|"Version Packages PR"| PR[Create/Update Release PR]
    ChangesetAction -->|"Merged Version PR"| Publish["npx changeset publish to npm registry"]
```
*Sources: [.github/workflows/release.yml:1-44]*

### Mechanics of Publishing
1. **Trigger**: Pushes to the `main` branch trigger the `release` job with `contents: write`, `pull-requests: write`, and `id-token: write` permissions [.github/workflows/release.yml:4-17].
2. **Setup**: The workflow provisions Node.js 24 targeted at the official npm registry [.github/workflows/release.yml:22-26].
3. **Execution**: After compiling the distribution bundle (`npm run build`), `changesets/action@v1` evaluates pending changeset files [.github/workflows/release.yml:31-38]:
   - If unreleased changesets exist, it opens or updates a "Version Packages" pull request.
   - When the Version Packages PR is merged into `main`, it executes `npx changeset publish` to push the package to npm [.github/workflows/release.yml:37-40].

Sources: [.github/workflows/release.yml:1-44]

---

## 10.3.3 Agent-Driven Workflows & GitHub Event Integration

Sandcastle runs its own development lifecycle using GitHub label-triggered workflows. These workflows respond to labels such as `agent:implement`, `agent:review`, and `agent:explore` by provisioning isolated execution environments, invoking Claude Code agents via programmatic scripts, and synchronizing state back to GitHub pull requests and issues.

```mermaid
graph TD
    subgraph "GitHub Event Triggers"
        IssueLabel["Issue Labeled: agent:implement"] --> WorkflowImpl[".github/workflows/agent-implement.yml"]
        PRLabel1["PR Labeled: agent:implement"] --> WorkflowImplPR[".github/workflows/agent-implement-pr.yml"]
        PRLabel2["PR Labeled: agent:review"] --> WorkflowReview[".github/workflows/agent-review.yml"]
    end

    subgraph "Execution Pipeline"
        WorkflowImpl --> ShapeCheck["Detect issue shape (sub-issues / PRDs)"]
        ShapeCheck --> CheckoutMain["Checkout main & create branch"]
        CheckoutMain --> RunImplScript["npx tsx .sandcastle/agent-workflows/implement/implement.ts"]

        WorkflowImplPR --> CheckoutPR["Checkout PR head SHA"]
        CheckoutPR --> RunImplPRScript["npx tsx .sandcastle/agent-workflows/implement-pr/implement-pr.ts"]

        WorkflowReview --> CheckoutRev["Checkout PR branch"]
        CheckoutRev --> RunReviewScript["npx tsx .sandcastle/agent-workflows/review/review.ts"]
    end

    subgraph "State Synchronization"
        RunImplScript --> PushBranch["git push --force-with-lease"]
        RunImplPRScript --> PostComments["Post inline/top-level PR comments"]
        RunReviewScript --> PostReview["Post PR review payload & mark ready"]
    end
```
*Sources: [.github/workflows/agent-implement.yml:1-158], [.github/workflows/agent-implement-pr.yml:1-179], [.github/workflows/agent-review.yml:1-135]*

### Workflow Specifications
- **`agent:implement` (`.github/workflows/agent-implement.yml`)**: Triggered when an issue is labeled `agent:implement` [.github/workflows/agent-implement.yml:1-9]. It verifies that the issue is standalone (refusing PRD-shaped issues with sub-issues) [.github/workflows/agent-implement.yml:27-63], transitions labels to `agent:in-progress` [.github/workflows/agent-implement.yml:97-103], computes a branch slug [.github/workflows/agent-implement.yml:112-119], and executes `.sandcastle/agent-workflows/implement/implement.ts` [.github/workflows/agent-implement.yml:147-153].
- **`agent:implement-pr` (`.github/workflows/agent-implement-pr.yml`)**: Triggered by labeling an open pull request with `agent:implement` [.github/workflows/agent-implement.yml:9-14]. It checks out the PR branch [.github/workflows/agent-implement-pr.yml:45-51], builds the codebase [.github/workflows/agent-implement.yml:70-72], runs `.sandcastle/agent-workflows/implement-pr/implement-pr.ts` [.github/workflows/agent-implement.yml:78-83], pushes changes with lease protection [.github/workflows/agent-implement.yml:85-104], and syncs review comments back to GitHub API threads [.github/workflows/agent-implement.yml:106-161].
- **`agent:review` (`.github/workflows/agent-review.yml`)**: Responds to the `agent:review` label on PRs [.github/workflows/agent-review.yml:10-14]. It executes `.sandcastle/agent-workflows/review/review.ts` to perform code quality analysis against `.sandcastle/CODING_STANDARDS.md`, posts structured reviews, and transitions PR readiness [.github/workflows/agent-review.yml:65-97].

Sources: [.github/workflows/agent-implement.yml:1-212], [.github/workflows/agent-implement-pr.yml:1-179], [.github/workflows/agent-review.yml:1-135]

---

## 10.3.4 Self-Hosted Orchestration Harness

Sandcastle utilizes its own programmatic API (`@ai-hero/sandcastle`) in `.sandcastle/run.ts` to drive multi-iteration, parallel agent planning and execution cycles [/.sandcastle/run.ts:1-181].

```mermaid
graph TD
    subgraph "Orchestration Harness [.sandcastle/run.ts]"
        Start["Iteration Loop (max 10 iterations)"] --> Phase1["Phase 1: Planner Agent"]
        Phase1 --> ParsePlan["Parse <plan> JSON via PlanSchema"]
        ParsePlan --> Phase2["Phase 2: Parallel Execute & Review"]
        
        subgraph "Sandbox Pool (Max 4 Parallel)"
            Phase2 --> SandboxCreate["sandcastle.createSandbox()"]
            SandboxCreate --> OnReady["onSandboxReady: npm install & build"]
            OnReady --> Implementer["Implementer Agent (implement-prompt.md)"]
            Implementer --> Reviewer["Reviewer Agent (review-prompt.md)"]
        end

        Phase2 --> Phase3["Phase 3: Merger Agent"]
        Phase3 --> MergeBranches["Merge branches ahead of HEAD (merge-prompt.md)"]
    end
```
*Sources: [/.sandcastle/run.ts:36-178]*

### Orchestration Phases
1. **Phase 1 (Plan)**: Invokes `sandcastle.run()` with the `Docker` sandbox provider and Claude Code agent using `/.sandcastle/plan-prompt.md` [/.sandcastle/run.ts:40-45]. The output is parsed against `PlanSchema` (Zod) to extract prioritized issues and branch mappings [/.sandcastle/run.ts:7-55].
2. **Phase 2 (Execute + Review)**: Iterates through planned issues concurrently (bounded by `MAX_PARALLEL = 4`) [/.sandcastle/run.ts:14, 73, 87]. For each issue, it provisions an isolated sandbox via `sandcastle.createSandbox()` with automatic `npm install && npm run build` readiness hooks [/.sandcastle/run.ts:91-100], executes implementation tasks using `/.sandcastle/implement-prompt.md` [/.sandcastle/run.ts:102-111], and triggers code review via `/.sandcastle/review-prompt.md` if commits were produced [/.sandcastle/run.ts:113-124].
3. **Phase 3 (Merge)**: Identifies branches ahead of `HEAD` using git rev-list inspection (`isAheadOfHead`) [/.sandcastle/run.ts:20-34, 143-146] and invokes a Merger agent using `/.sandcastle/merge-prompt.md` to cleanly integrate all changes and close corresponding GitHub issues [/.sandcastle/run.ts:162-175].

Sources: [/.sandcastle/run.ts:1-181]

---

# Page: Documentation, ADRs, and Design Notes

# Documentation, ADRs, and Design Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/skill-tool-call-log.md](.changeset/skill-tool-call-log.md)
- [.out-of-scope/built-in-agent-providers.md](.out-of-scope/built-in-agent-providers.md)
- [.out-of-scope/built-in-sandbox-providers.md](.out-of-scope/built-in-sandbox-providers.md)
- [.out-of-scope/bundled-workflow-templates.md](.out-of-scope/bundled-workflow-templates.md)
- [.out-of-scope/configurable-namespace-prefix.md](.out-of-scope/configurable-namespace-prefix.md)
- [.out-of-scope/docker-provider-bespoke-options.md](.out-of-scope/docker-provider-bespoke-options.md)
- [.sandcastle/agent-workflows/implement/prompt.md](.sandcastle/agent-workflows/implement/prompt.md)
- [GLOSSARY.md](GLOSSARY.md)
- [docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md](docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md)
- [docs/adr/0019-completion-timeout-for-hanging-process.md](docs/adr/0019-completion-timeout-for-hanging-process.md)
- [docs/agents/adding-an-agent-provider.md](docs/agents/adding-an-agent-provider.md)
- [docs/agents/adding-an-issue-tracker.md](docs/agents/adding-an-issue-tracker.md)
- [docs/agents/domain.md](docs/agents/domain.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/guide/agent-sessions.md](docs/guide/agent-sessions.md)
- [docs/guide/branch-strategies.md](docs/guide/branch-strategies.md)
- [docs/guide/core-concepts.md](docs/guide/core-concepts.md)
- [docs/guide/hooks.md](docs/guide/hooks.md)
- [docs/guide/init.md](docs/guide/init.md)
- [docs/guide/iterations.md](docs/guide/iterations.md)
- [docs/guide/run-logs.md](docs/guide/run-logs.md)
- [docs/guide/run.md](docs/guide/run.md)
- [docs/guide/toc.json](docs/guide/toc.json)
- [plans/pi-session-samples/README.md](plans/pi-session-samples/README.md)
- [plans/pi-session-samples/resumed-session.jsonl](plans/pi-session-samples/resumed-session.jsonl)
- [plans/pi-session-samples/stream-stdout.jsonl](plans/pi-session-samples/stream-stdout.jsonl)
- [src/protectGitMounts.ts](src/protectGitMounts.ts)
- [tests/hostGitGuard.mounts.test.ts](tests/hostGitGuard.mounts.test.ts)

</details>



## Purpose and Scope

This wiki page documents the markdown documentation set, Architecture Decision Records (ADRs), boundary notes (`.out-of-scope/`), architectural research (`docs/research/`), planning artifacts (`plans/`), and contributor guidelines (`docs/agents/`) that govern the Sandcastle codebase. It serves as the definitive reference for the design philosophy, architectural constraints, and user documentation structure underpinning the framework.

Sources:
- `docs/guide/toc.json:1-27`
- `docs/agents/domain.md:1-25`

---

## 1. Architecture Decision Records (ADRs) Summary

Sandcastle records significant architectural choices in `docs/adr/`. Each ADR captures the context, decision, and consequences of a specific technical constraint or extension.

### Core Execution and Control ADRs
- **Per-Step Timeouts (`docs/adr/0001-per-step-timeouts.md`)**: Establishes timeout configuration boundaries for individual agent iterations versus total run execution, preventing runaway loops in sandboxed environments.
- **CWD Option (`docs/adr/0002-cwd-option.md`)**: Defines the working directory resolution mechanism for programmatic APIs, allowing execution relative to nested project directories without altering the process global working directory.
- **Abort Signals (`docs/adr/0004-abort-signal-on-run-and-interactive.md`)**: Integrates standard JavaScript `AbortSignal` instances into `run()` and `interactive()`, enabling clean cancellation propagation through sandbox execution handles and agent streams.
- **Usage Raw Tokens (`docs/adr/0005-usage-raw-tokens-no-percentage.md`)**: Mandates raw token accounting (input, output, cache read/write) rather than aggregated percentages, ensuring deterministic usage metrics across providers.
- **Agent-Owned Session Storage (`docs/adr/0012-agent-provider-owned-session-storage.md`)**: Delegates session persistence layout and metadata storage directly to individual agent provider modules.
- **Resume Requires Filesystem-Backed Sessions (`docs/adr/0016-resume-requires-filesystem-backed-sessions.md`)**: Restricts session resumption to agents whose conversational state is addressable via files addressable by session ID.
- **Completion Timeout for Hanging Processes (`docs/adr/0019-completion-timeout-for-hanging-process.md`)**: Replaces the idle timeout with a one-minute grace period once a completion signal is detected, successfully completing runs where lingering child processes keep stdout open.

Sources:
- `docs/adr/0001-per-step-timeouts.md:1-50`
- `docs/adr/0002-cwd-option.md:1-50`
- `docs/adr/0004-abort-signal-on-run-and-interactive.md:1-50`
- `docs/adr/0005-usage-raw-tokens-no-percentage.md:1-50`
- `docs/agents/adding-an-agent-provider.md:40-46`
- `docs/adr/0019-completion-timeout-for-hanging-process.md:1-17`

---

## 2. User Guides and Documentation Structure (`docs/guide/`)

The user documentation set under `docs/guide/` is organized into a structured table of contents defined in `docs/guide/toc.json` [docs/guide/toc.json:1-27](), categorized into three primary conceptual groups:

```mermaid
graph TD
    subgraph "GuideTocStructure"
        Root["toc.json"] --> Concepts["Concepts Group"]
        Root --> Running["Running Group"]
        Root --> Reference["Reference Group"]
        
        Concepts --> Core["core-concepts.md"]
        Concepts --> SandboxProv["sandbox-providers.md"]
        Concepts --> BranchStrat["branch-strategies.md"]
        Concepts --> AgentProv["agent-providers.md"]
        Concepts --> AgentSess["agent-sessions.md"]
        
        Running --> Prompts["prompts.md"]
        Running --> Iterations["iterations.md"]
        Running --> StructuredOut["structured-output.md"]
        Running --> Hooks["hooks.md"]
        Running --> RunLogs["run-logs.md"]
        Running --> InitGuide["init.md"]
        
        Reference --> RunRef["run.md"]
        Reference --> CliRef["cli.md"]
        Reference --> Glossary["glossary.md"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 10.4.1: Documentation Guide Hierarchy*

Sources:
- `docs/guide/toc.json:1-27`

---

## 3. Out-of-Scope Design Notes (`.out-of-scope/`)

The `.out-of-scope/` directory documents features, architectures, and expansions that are intentionally excluded from the core repository to maintain architectural stability and prevent maintenance proliferation.

### Built-In Provider and Template Boundaries
- **Additional Agent Providers (`.out-of-scope/built-in-agent-providers.md`)**: Sandcastle restricts built-in agent providers to a curated set. Long-tail agent CLIs must implement the public `AgentProvider` interface externally.
- **Additional Sandbox Providers (`.out-of-scope/built-in-sandbox-providers.md`)**: Built-in sandbox providers are strictly limited to Docker, Podman, Vercel, Daytona, and `noSandbox`. Alternative runtimes interface via the public `SandboxProvider` abstraction [.out-of-scope/built-in-sandbox-providers.md:1-17]().
- **Large Bundled Workflow Templates (`.out-of-scope/bundled-workflow-templates.md`)**: Opinionated third-party workflows are excluded from `sandcastle init` in favor of minimal, framework-agnostic templates.
- **Configurable Namespace Prefix (`.out-of-scope/configurable-namespace-prefix.md`)**: The `sandcastle` naming prefix for branches, worktree directories, and log stores is an internal convention rather than a configurable option.
- **Bespoke Docker Options (`.out-of-scope/docker-provider-bespoke-options.md`)**: Complex Docker flags are handled via custom sandbox providers rather than expanding the primary `docker()` provider options [.out-of-scope/docker-provider-bespoke-options.md:1-16]().

Sources:
- `.out-of-scope/built-in-agent-providers.md:1-21`
- `.out-of-scope/built-in-sandbox-providers.md:1-17`
- `.out-of-scope/bundled-workflow-templates.md:1-21`
- `.out-of-scope/configurable-namespace-prefix.md:1-19`
- `.out-of-scope/docker-provider-bespoke-options.md:1-20`

---

## 4. Research and Systemic Diagnostics (`docs/research/`)

Architectural research documents analyze recurring failure modes and formulate structural resolutions across sandboxing layers.

### Permissions and UID Alignment
The research document `docs/research/permissions-systemic-fix.md` catalogs systemic permission bugs across container providers, categorizing root causes into host-UID mismatch, single-file bind-mount parent directory creation failures, and SELinux label enforcement.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLP1["HostUIDMismatch"]
        NLP2["SingleFileBindMount"]
        NLP3["SELinuxDenial"]
    end

    subgraph "CodeEntitySpace"
        CE1["src/sandboxes/docker.ts:DockerLifecycle"]
        CE2["src/SandboxProvider.ts:createBindMountSandboxProvider"]
        CE3["src/sandboxes/podman.ts:PodmanLifecycle"]
    end

    NLP1 --> CE1
    NLP2 --> CE2
    NLP3 --> CE3

    classDef default stroke:#000,fill:#fff;
```
*Figure 10.4.2: Systemic Permission Fix Bridging Natural Language to Code Entities*

Sources:
- `docs/research/permissions-systemic-fix.md:1-99`

---

## 5. Agent-Facing Contributor Guides (`docs/agents/`)

The `docs/agents/` directory defines operational guidelines, triage taxonomies, and extension specifications for autonomous agents and human contributors interacting with Sandcastle.

### Agent Guidelines and Integration Specifications
- **Adding an Agent Provider (`docs/agents/adding-an-agent-provider.md`)**: Specifies requirements for new agent integrations, including non-interactive run mode, stream event parsing, filesystem-backed session storage, and resume capabilities [docs/agents/adding-an-agent-provider.md:1-92]().
- **Issue Tracker Conventions (`docs/agents/issue-tracker.md`)**: Outlines GitHub CLI integration rules, PR triage workflows, and structured comment conventions [docs/agents/issue-tracker.md:1-32]().
- **Domain Documentation (`docs/agents/domain.md`)**: Defines single-context layout rules combining `CONTEXT.md` and `docs/adr/`.

```mermaid
graph TD
    subgraph "SystemConcepts"
        SC1["Per-Step Timeouts"]
        SC2["Agent Provider Session Storage"]
        SC3["Sandbox UID Alignment"]
    end

    subgraph "ImplementationEntities"
        IE1["src/Orchestrator.ts:orchestrate"]
        IE2["src/AgentProvider.ts:AgentSessionStorage"]
        IE3["src/sandboxes/docker.ts:DockerLifecycle"]
    end

    SC1 --> IE1
    SC2 --> IE2
    SC3 --> IE3

    classDef default stroke:#000,fill:#fff;
```
*Figure 10.4.3: Architectural Concepts Mapped to Code Modules*

Sources:
- `docs/agents/adding-an-agent-provider.md:1-92`
- `docs/agents/issue-tracker.md:1-33`
- `docs/agents/domain.md:1-25`
- `docs/adr/0001-per-step-timeouts.md:1-20`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GLOSSARY.md](GLOSSARY.md)
- [README.md](README.md)
- [docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md](docs/adr/0015-no-sandbox-in-run-and-create-sandbox.md)
- [docs/guide/agent-sessions.md](docs/guide/agent-sessions.md)
- [docs/guide/branch-strategies.md](docs/guide/branch-strategies.md)
- [docs/guide/core-concepts.md](docs/guide/core-concepts.md)
- [docs/guide/hooks.md](docs/guide/hooks.md)
- [docs/guide/init.md](docs/guide/init.md)
- [docs/guide/iterations.md](docs/guide/iterations.md)
- [docs/guide/run-logs.md](docs/guide/run-logs.md)
- [docs/guide/run.md](docs/guide/run.md)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)
- [src/protectGitMounts.ts](src/protectGitMounts.ts)
- [src/run.test.ts](src/run.test.ts)
- [src/run.ts](src/run.ts)
- [tests/hostGitGuard.mounts.test.ts](tests/hostGitGuard.mounts.test.ts)

</details>



This page serves as the canonical reference for codebase-specific terms, domain vocabulary, architecture concepts, and implementation constructs used across Sandcastle. It bridges natural language abstractions to underlying code entities and modules.

---

## 1. Core Architectural Concepts

### Sandbox
The isolation boundary surrounding the agent. Depending on the configuration, a sandbox can be a container (`docker()`, `podman()`), an isolated microVM (`vercel()`, `daytona()`), or a native OS process boundary (`bwrap()`, `seatbelt()`). Managed via the `SandboxProvider` abstraction.
Sources: `[src/SandboxProvider.ts:162-213]()`, `[README.md:46]()`

### Worktree
A git worktree created in `.sandcastle/worktrees/` on the host, isolating the agent's working state and branch commits from the developer's primary checkout. Managed by `WorktreeManager`.
Sources: `[src/createWorktree.ts:22-31]()`, `[src/WorktreeManager.ts:1-50]()`

### Agent
The AI coding assistant tool (e.g., Claude Code, Pi, Codex, Cursor, Copilot, OpenCode) invoked inside the sandbox to execute tasks, abstracted behind the `AgentProvider` interface.
Sources: `[src/AgentProvider.ts:201-210]()`, `[README.md:46]()`

### Iteration
A single execution cycle performed by the Orchestrator, comprising prompt preprocessing, agent invocation, stream event parsing, completion signal inspection, and commit tracking.
Sources: `[src/AgentProvider.ts:32-37]()`, `[src/Orchestrator.ts:139-178]()`

### Branch Strategy
A configuration option (`BranchStrategy`) controlling how the agent's changes relate to git branches (`head`, `merge-to-head`, or explicit named `branch`).
Sources: `[src/SandboxProvider.ts:98-105]()`, `[docs/guide/branch-strategies.md:21-34]()`

### baseBranch
The active host branch targeted for merging or comparison when executing under `merge-to-head` or explicit branch strategies.
Sources: `[src/WorktreeManager.ts:1-30]()`

**Natural Language to Code Entity Space: Orchestration & Execution**
```mermaid
graph TD
    NL_Agent[""Agent AI Tool""] --> AP["AgentProvider.ts"]
    NL_Iter[""Iteration Loop""] --> ORC["Orchestrator.ts"]
    NL_Sandbox[""Sandbox Container/VM""] --> SP["SandboxProvider.ts"]
    NL_Worktree[""Git Worktree""] --> WM["WorktreeManager.ts"]

    AP --> ORC
    SP --> SF["SandboxFactory.ts"]
    WM --> SF
```
Sources: `[src/AgentProvider.ts:201-210]`, `[src/Orchestrator.ts:139-178]`, `[src/SandboxProvider.ts:162-213]`, `[src/WorktreeManager.ts:1-50]`, `[src/SandboxFactory.ts:1-50]`

Sources: `[src/SandboxProvider.ts:162-213]`, `[src/createWorktree.ts:22-31]`, `[src/WorktreeManager.ts:1-50]`, `[src/AgentProvider.ts:201-210]`, `[src/Orchestrator.ts:139-178]`

---

## 2. Sandbox Providers and Infrastructure

### Bind-Mount / Isolated / Native / No-Sandbox Providers
*   **Bind-Mount Provider (`BindMountSandboxProvider`):** Mounts the host filesystem directly into the container/environment (`docker()`, `podman()`).
*   **Isolated Provider (`IsolatedSandboxProvider`):** Operates on an isolated environment without direct host file mounts; relies on explicit file synchronization (`vercel()`, `daytona()`, `e2b()`, `modal()`, `sprites()`).
*   **Native Provider:** A host-level process sandbox leveraging Bubblewrap (`bwrap()`) on Linux/WSL2 or Seatbelt on macOS (`seatbelt()`).
*   **No-Sandbox Provider (`NoSandboxProvider`):** Executes commands directly on the host without containerization or process sandboxing (restricted to interactive sessions).
Sources: `[src/SandboxProvider.ts:84-105]()`

### Sync-In / Sync-Out
The two-phase synchronization mechanism used by isolated sandbox providers:
*   **Sync-In (`syncIn`):** Packages the repository (via git bundle or archive) and copies it into the isolated sandbox environment before execution.
*   **Sync-Out (`syncOut`):** Extracts committed changes, uncommitted modifications, and untracked files back to the host worktree after execution.
Sources: `[src/syncIn.ts:1-30]()`, `[src/syncOut.ts:1-30]()`

### refs/sandcastle/sync-base
A special internal git reference managed by isolated providers to track synchronization bases and compute diff patches accurately across multiple run cycles.
Sources: `[src/syncOut.ts:1-20]()`

### MountConfig
Configuration specification governing host directory mounts (such as package manager caches) into sandboxes.
Sources: `[src/MountConfig.ts:1-25]()`

### SANDBOX_REPO_DIR
The constant defining the standard repository mount location inside sandbox containers (`/home/agent/workspace`).
Sources: `[src/SandboxFactory.ts:41-41]()`

### selinuxLabel
Container security options utilized by Docker and Podman providers to configure SELinux labels (`z`/`Z`) for volume mounts.
Sources: `[src/sandboxes/docker.ts:1-50]()`

**Natural Language to Code Entity Space: Infrastructure & Sync**
```mermaid
graph LR
    NL_Bind[""Bind-Mount Provider""] --> BMSP["BindMountSandboxProvider"]
    NL_Isol[""Isolated MicroVM""] --> ISP["IsolatedSandboxProvider"]
    NL_SyncIn[""Sync-In Bundle""] --> SI["syncIn.ts"]
    NL_SyncOut[""Sync-Out Extraction""] --> SO["syncOut.ts"]
    NL_Ref[""Sync Base Ref""] --> REF["refs/sandcastle/sync-base"]

    BMSP --> SF["SandboxFactory.ts"]
    ISP --> SF
    SI --> SF
    SO --> SF
    SO --> REF
```
Sources: `[src/SandboxProvider.ts:84-105]`, `[src/syncIn.ts:1-30]`, `[src/syncOut.ts:1-30]`, `[src/SandboxFactory.ts:1-50]`

Sources: `[src/SandboxProvider.ts:84-105]`, `[src/syncIn.ts:1-30]`, `[src/syncOut.ts:1-30]`, `[src/MountConfig.ts:1-46]`, `[src/SandboxFactory.ts:41-41]`, `[src/sandboxes/docker.ts:1-50]`

---

## 3. Orchestration and Execution Engine

### Completion Signal
A string marker (e.g., `<promise>COMPLETE</promise>`) emitted by the agent in its output stream indicating that all actionable tasks are finished.
Sources: `[src/Orchestrator.ts:28-29]()`

### idleTimeoutSeconds & completionTimeoutSeconds
*   `idleTimeoutSeconds`: Maximum allowable duration of silence between agent stream outputs before triggering an `AgentIdleTimeoutError` (default: 600s).
*   `completionTimeoutSeconds`: Grace period following a completion signal detection, allowing hanging subprocesses to exit cleanly before forcing termination (default: 60s).
Sources: `[src/createSandbox.ts:115-118]()`, `[src/Orchestrator.ts:27-28]()`

### TextDeltaBuffer
A buffering utility that accumulates raw streaming chunks from the agent output until complete lines or tokens are recognized.
Sources: `[src/TextDeltaBuffer.ts:1-16]()`

### Display
An Effect service abstracting progress logging and terminal UI, with implementations such as `ClackDisplay`, `FileDisplay`, and `SilentDisplay`.
Sources: `[src/Display.ts:1-30]()`

### Effect Layer
The functional dependency injection mechanism leveraging Effect `Layer` and `Context.Tag` to provide services like `Display` and `AgentStreamEmitter`.
Sources: `[src/createSandbox.ts:1-4]()`, `[src/Display.ts:1-30]()`

### SandboxFactory
The internal service factory responsible for initializing, setting up, and provisioning sandbox handles (`SandboxService`) from provider definitions.
Sources: `[src/SandboxFactory.ts:1-50]()`

### WorktreeManager
The domain service responsible for creating, removing, pruning stale worktrees, validating paths, and handling branch naming collisions.
Sources: `[src/WorktreeManager.ts:1-50]()`

### Output & StructuredOutputError
The schema-validated structured output API (`Output.object`, `Output.string`) and the exception thrown when an agent fails to emit valid conforming JSON payload structures.
Sources: `[src/Output.ts:1-52]()`

### shutdownRegistry
Global process resource shutdown registry tracking active cleanup hooks to ensure safe process teardown on exit.
Sources: `[src/shutdownRegistry.ts:1-15]()`

Sources: `[src/Orchestrator.ts:27-29]`, `[src/createSandbox.ts:115-118]`, `[src/TextDeltaBuffer.ts:1-16]`, `[src/Display.ts:1-30]`, `[src/SandboxFactory.ts:1-50]`, `[src/WorktreeManager.ts:1-50]`, `[src/Output.ts:1-52]`, `[src/shutdownRegistry.ts:1-15]`

---

## 4. Prompts, Configuration, and Quality Gates

### Prompt Arg
Key-value placeholders (e.g., `{{KEY}}`) embedded within prompt templates that are substituted with host-side values via `substitutePromptArgs`.
Sources: `[src/PromptArgumentSubstitution.ts:1-30]()`

### Shell Expression
Dynamic shell commands enclosed in `` !`command` `` within prompt files, evaluated sandbox-side via `preprocessPrompt`.
Sources: `[src/PromptPreprocessor.ts:1-20]()`

### Inline Prompt
A raw prompt string passed directly via the `prompt` option that bypasses template file loading and argument substitution.
Sources: `[src/createSandbox.ts:138-139]()`

### onSandboxReady
A lifecycle hook for executing container setup commands (e.g., `npm install`) inside the sandbox right after startup and before agent execution begins.
Sources: `[src/SandboxLifecycle.ts:92-95]()`

### permissionMode
An agent-specific configuration option dictating how tool execution permissions and automated approvals are handled.
Sources: `[src/AgentProvider.ts:67-68]()`

### DEFAULT_MODEL
The default AI model identifier string used when instantiating built-in agent providers without an explicit model parameter.
Sources: `[src/AgentProvider.ts:1-50]()`

### lint ratchet
Quality-gate script tooling that enforces strict linting baselines and prevents regression across codebase files.
Sources: `[scripts/lint-ratchet.ts:1-40]()`

### coverage gate
Automated testing verification scripts enforcing code coverage floors across unit and end-to-end suites.
Sources: `[scripts/coverage-gate.ts:1-30]()`

Sources: `[src/PromptArgumentSubstitution.ts:1-30]`, `[src/PromptPreprocessor.ts:1-20]`, `[src/createSandbox.ts:138-139]`, `[src/SandboxLifecycle.ts:92-95]`, `[src/AgentProvider.ts:1-68]`, `[scripts/lint-ratchet.ts:1-40]`, `[scripts/coverage-gate.ts:1-30]`

---

## 5. Session Management

### AgentSessionStorage
The storage interface owned by agent providers for persisting, locating, and transferring agent session JSONL logs between host and sandbox.
Sources: `[src/AgentProvider.ts:208-208]()`

### encodeProjectPath
Path normalization utility mapping absolute project paths to safe directory name identifiers for session storage isolation.
Sources: `[src/SessionStore.ts:49-53]()`

### Fork / Resume Sessions
*   **Resume Session:** Replays a prior agent session by ID to continue an established context thread.
*   **Fork Session:** Branches an existing session into a new trajectory without mutating the parent historical session logs.
Sources: `[src/createSandbox.ts:144-155]()`, `[src/SessionStore.ts:1-205]()`

Sources: `[src/AgentProvider.ts:208-208]`, `[src/SessionStore.ts:1-205]`, `[src/createSandbox.ts:144-155]`
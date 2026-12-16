<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 5 CLI Reference · fetched 2026-11-13 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/telemetry.md](docs/reference/telemetry.md)
- [packages/eve/src/cli/acp/command.ts](packages/eve/src/cli/acp/command.ts)
- [packages/eve/src/cli/agent-command.test.ts](packages/eve/src/cli/agent-command.test.ts)
- [packages/eve/src/cli/application-command.test.ts](packages/eve/src/cli/application-command.test.ts)
- [packages/eve/src/cli/application-command.ts](packages/eve/src/cli/application-command.ts)
- [packages/eve/src/cli/application-root.test.ts](packages/eve/src/cli/application-root.test.ts)
- [packages/eve/src/cli/application-root.ts](packages/eve/src/cli/application-root.ts)
- [packages/eve/src/cli/commands/agent-prompt/scaffold.md](packages/eve/src/cli/commands/agent-prompt/scaffold.md)
- [packages/eve/src/cli/commands/init-agent-workspace.ts](packages/eve/src/cli/commands/init-agent-workspace.ts)
- [packages/eve/src/cli/commands/init-git.scenario.test.ts](packages/eve/src/cli/commands/init-git.scenario.test.ts)
- [packages/eve/src/cli/commands/init-git.ts](packages/eve/src/cli/commands/init-git.ts)
- [packages/eve/src/cli/commands/init-install.ts](packages/eve/src/cli/commands/init-install.ts)
- [packages/eve/src/cli/commands/init-recovery.ts](packages/eve/src/cli/commands/init-recovery.ts)
- [packages/eve/src/cli/commands/init-target.integration.test.ts](packages/eve/src/cli/commands/init-target.integration.test.ts)
- [packages/eve/src/cli/commands/init-target.ts](packages/eve/src/cli/commands/init-target.ts)
- [packages/eve/src/cli/commands/init-telemetry.ts](packages/eve/src/cli/commands/init-telemetry.ts)
- [packages/eve/src/cli/commands/init.integration.test.ts](packages/eve/src/cli/commands/init.integration.test.ts)
- [packages/eve/src/cli/commands/init.ts](packages/eve/src/cli/commands/init.ts)
- [packages/eve/src/cli/invoke/command.ts](packages/eve/src/cli/invoke/command.ts)
- [packages/eve/src/cli/run.test.ts](packages/eve/src/cli/run.test.ts)
- [packages/eve/src/cli/run.ts](packages/eve/src/cli/run.ts)
- [packages/eve/src/cli/telemetry/index.test.ts](packages/eve/src/cli/telemetry/index.test.ts)
- [packages/eve/src/cli/telemetry/index.ts](packages/eve/src/cli/telemetry/index.ts)
- [packages/eve/src/evals/cli/eval.ts](packages/eve/src/evals/cli/eval.ts)
- [packages/eve/src/evals/runner/discover.integration.test.ts](packages/eve/src/evals/runner/discover.integration.test.ts)
- [packages/eve/src/evals/runner/discover.ts](packages/eve/src/evals/runner/discover.ts)
- [packages/eve/test/scenarios/eval-command-environment.scenario.test.ts](packages/eve/test/scenarios/eval-command-environment.scenario.test.ts)
- [packages/eve/test/scenarios/eve-init.scenario.test.ts](packages/eve/test/scenarios/eve-init.scenario.test.ts)

</details>



The `eve` Command Line Interface (CLI) is the primary tool for managing the lifecycle of an Eve agent. It provides commands to scaffold new projects, run a local development server with an interactive Terminal UI (TUI), build production artifacts, deploy agents, and inspect runtime telemetry and diagnostics. The CLI operates in a "filesystem-first" manner, automatically discovering capabilities like tools, skills, and channels based on the layout of your `agent/` directory.

The CLI is designed to enable a smooth, integrated development workflow that transitions naturally from scaffolding to local iterative development through the TUI, followed by building and deployment. Additionally, it provides commands for managing extensions, integrations, tracing, and telemetry.

---

## Core CLI Workflow Overview

The CLI commands orchestrate different subsystems and phases of Eve development. The following diagram maps primary CLI commands to key internal code entities, illustrating the overall flow:

**CLI Command to Code Entity Space**
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        RUN_CLI["runCli()"]
        INIT_CMD["runInitCommand()"]
        DEV_CMD["runDevelopmentTui()"]
        REG_CMD["runAddCommand()"]
        BUILD_CMD["runBuildCommand()"]
        DEPLOY_CMD["runDeployCommand()"]
        INFO_CMD["printApplicationInfo()"]
        SET_CMD["runSetCommand()"]
        EVAL_CMD["runEvalCommand()"]
    end

    subgraph "Internal Subsystems"
        SCAFFOLD["scaffoldBaseProject()"]
        AGENT_WORKSPACE["addAgentToProject()"]
        DEV_SERVER["createDevelopmentServer()"]
        REGISTRY_SDK["addRegistryItems()"]
    end

    RUN_CLI --> INIT_CMD
    RUN_CLI --> DEV_CMD
    RUN_CLI --> REG_CMD
    RUN_CLI --> BUILD_CMD
    RUN_CLI --> DEPLOY_CMD
    RUN_CLI --> INFO_CMD
    RUN_CLI --> SET_CMD
    RUN_CLI --> EVAL_CMD

    INIT_CMD --> SCAFFOLD
    INIT_CMD --> AGENT_WORKSPACE
    DEV_CMD --> DEV_SERVER
    REG_CMD --> REGISTRY_SDK
```
**Diagram Legend:**

- `runCli()` is the main CLI entry.
- `runInitCommand()` handles project scaffolding and initialization.
- `runDevelopmentTui()` starts the interactive terminal during `eve dev`.
- `runAddCommand()` interacts with the integrated registry to install packages.
- `runBuildCommand()`, `runDeployCommand()`, `printApplicationInfo()`, and `runSetCommand()` support build, deploy, info, and configuration commands.
- Internal functions like `scaffoldBaseProject()`, `addAgentToProject()`, and `createDevelopmentServer()` implement underlying logic.

Sources:  
[docs/reference/cli.md:8-30](), [packages/eve/src/cli/run.ts:1-181](), [packages/eve/src/cli/commands/init.ts:1-192](), [packages/eve/src/cli/commands/registry.ts:1-120]()

---

## CLI Commands

Eve ships a comprehensive set of commands to cover all agent development needs, from project creation to deployment.

| Command           | Purpose                                                                                                         |
|-------------------|-----------------------------------------------------------------------------------------------------------------|
| `eve`             | Run `eve init` when outside a project, or `eve dev` within a project.                                          |
| `eve init`         | Scaffold a new agent project or add an agent to an existing workspace or project. Supports model and reasoning options, and web channel flags. |
| `eve dev`          | Start the local dev server with the interactive Terminal UI. Also supports connecting to remote URLs.          |
| `eve info`         | Print the resolved agent application info: discovered capabilities, routes, artifacts, and diagnostics.        |
| `eve add`          | Install registry or third-party integrations like channels, connections, and extensions.                       |
| `eve registry`     | Manage the integration registry: list, search, and view available packages and catalogs.                        |
| `eve build`        | Compile the `.eve/` compile artifacts and build the host output directory for production deployment.           |
| `eve start`        | Serve the built production artifact from `.output/`.                                                          |
| `eve deploy`       | Deploy the built agent to Vercel production, linking the project and credentials as needed.                     |
| `eve set`          | Update the agent’s runtime configuration, including model and reasoning effort.                                |
| `eve logs`         | View diagnostic logs from development sessions.                                                               |
| `eve traces`       | Inspect locally captured agent traces with list and viewing commands.                                          |
| `eve acp`          | Run the agent as an ACP V1 agent over stdio for stable interaction.                                            |
| `eve invoke`       | Invoke tools or triggers directly from the CLI.                                                               |
| `eve eval`         | Run evaluation suites against local or remote agent targets. Supports tag filtering, concurrency, and reporting. |

All commands support various environment variables, flags, and arguments detailed extensively on the **[CLI Commands](#5.1)** page.

Sources:  
[docs/reference/cli.md:8-35](), [packages/eve/src/cli/run.ts:136-181](), [packages/eve/src/cli/commands/init.ts:130-172]()

---

## Terminal UI (TUI)

The `eve dev` command launches an interactive Terminal UI (TUI) that serves as the main runtime interface during development.

- The TUI provides a live prompt with line editing, typeahead completion, and navigation.
- Displays live logs in configurable display modes (raw, block, markdown).
- Supports messages queues and steering for asynchronous tooling.
- Shows live rebuild progress and hot reload information through the `DevBootProgressReporter`.
- Includes a prompter interface supporting human-in-the-loop (HITL) for tool interaction approvals.
- Manages lifecycle of subagents, message histories, and setup panels dynamically.

This tight integration of the TUI with the local dev server and runtime provides fast feedback cycles during agent development.

**TUI Context and Execution**
```mermaid
graph LR
    subgraph "User Input Domain"
        USER_COMMANDS["User CLI inputs"]
        PROMPTER["TUI Prompter / Line Editor"]
    end

    subgraph "Runtime Components"
        DEV_SERVER["DevelopmentServer"]
        BOOT_PROGRESS["DevBootProgressReporter"]
        TUI_MODULE["runDevelopmentTui()"]
        MESSAGE_QUEUE["Message Queue & Steering"]
    end

    USER_COMMANDS --> PROMPTER
    PROMPTER --> TUI_MODULE
    TUI_MODULE --> DEV_SERVER
    BOOT_PROGRESS --> TUI_MODULE
    DEV_SERVER --> MESSAGE_QUEUE
    MESSAGE_QUEUE --> TUI_MODULE
```

For detailed information on TUI features, command handling, and HITL flows, see **[Terminal UI (TUI)](#5.2)**.

Sources:  
[packages/eve/src/cli/run.ts:59-67](), [packages/eve/src/cli/run.ts:102-123](), [packages/eve/src/cli/dev/tui/tui.ts]()

---

## Registry & Integration Installer

Eve integrates third-party capabilities and official extensions via its registry system:

- Utilizes a shadcn-style registry format to list, describe, and deliver packages like connections, channels, and extensions.
- The `eve add <item>` command installs registry items into the agent’s directory structure (`agent/channels/`, `agent/connections/`, etc.), handling dependencies and file writes atomically.
- Supports searching and viewing registry catalogs with `eve registry list/search/view`.
- Integrations can trigger interactive setup flows with environment variable configuration and external service linking (`eve integration connect`).
- Registry management enforces install transactions and a pnpm build policy to ensure consistency and reproducible builds.
- Special preparation steps exist for projects using the web-chat channel and other complex integrations.

The registry subsystem streamlines extending Eve agents with rich external capabilities.

Sources:  
[packages/eve/src/cli/commands/registry.ts:1-120](), [docs/install-integrations.mdx:7-25]()

---

## CLI Telemetry

Eve includes an opt-out telemetry subsystem that collects anonymous CLI usage data to improve the developer experience.

- Captures information such as CLI version, OS, CPU architecture, and terminal status.
- Records executed commands, their outcomes, associated setup or onboarding steps timing, and bounded error categories without exposing sensitive details.
- For `eve dev`, tracks whether connected locally/remotely and UI mode (TUI or headless).
- Generates randomized persistent identifiers for CLI session, installation, and project, preserving privacy by hashing project details.
- Offers user commands to enable, disable, or check telemetry status.
- Setting `EVE_TELEMETRY_DISABLED=1` disables telemetry for single command invocations.
- Data is flushed via a detached process ensuring minimal impact on CLI responsiveness.
- Respects CI and container environments by using ephemeral telemetry IDs.

Telemetry details and control commands are documented on the **[CLI Telemetry](#5.4)** page.

Sources:  
[docs/reference/telemetry.md](), [packages/eve/src/cli/telemetry/index.ts:1-180]()

---

## Environment & Development Infrastructure

- The CLI auto-detects the project environment, including package managers (`pnpm`, `npm`, `yarn`, `bun`) to run scripts and installs correctly.
- Supports building development and production artifacts based on discovered configuration.
- Manages linking to Vercel projects to facilitate deployment, pulling AI Gateway credentials needed for authorized model access.
- During `eve init`, the CLI scaffolds the project structure and installs dependencies, optionally initializing Git.
- Model and reasoning options can be passed to configure the initial agent environment.
- The CLI invokes project discovery to resolve if it is operating as a standalone or multi-agent workspace.

This environment awareness and integration reduce friction in developing, deploying, and configuring Eve agents.

Sources:  
[packages/eve/src/cli/commands/init.ts:170-191](), [packages/eve/src/cli/commands/init-agent-workspace.ts:40-110](), [docs/reference/cli.md:36-61]()

---

For in-depth technical detail on all commands, arguments, environment variables, exit codes, and interactive terminal handling, see the following child pages:

- **[CLI Commands](#5.1)** — Detailed CLI command reference, options, and behavior.  
- **[Terminal UI (TUI)](#5.2)** — The interactive UI experience built into `eve dev`.  
- **[Registry & Integration Installer](#5.3)** — Managing and installing third-party and official Eve integrations.  
- **[CLI Telemetry](#5.4)** — The telemetry subsystem, event taxonomy, and privacy controls.  

These child pages provide comprehensive coverage of the CLI subsystem and its extensions.

Sources:  
All sources listed above collectively inform this parent page overview.

---


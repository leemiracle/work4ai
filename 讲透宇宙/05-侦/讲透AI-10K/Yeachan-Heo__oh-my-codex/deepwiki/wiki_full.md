# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [RELEASE_BODY.md](RELEASE_BODY.md)
- [docs/agents.html](docs/agents.html)
- [docs/getting-started.html](docs/getting-started.html)
- [docs/index.html](docs/index.html)
- [docs/qa/release-readiness-0.16.1.md](docs/qa/release-readiness-0.16.1.md)
- [docs/readme/README.de.md](docs/readme/README.de.md)
- [docs/readme/README.es.md](docs/readme/README.es.md)
- [docs/readme/README.fr.md](docs/readme/README.fr.md)
- [docs/readme/README.it.md](docs/readme/README.it.md)
- [docs/readme/README.ja.md](docs/readme/README.ja.md)
- [docs/readme/README.ko.md](docs/readme/README.ko.md)
- [docs/readme/README.pt.md](docs/readme/README.pt.md)
- [docs/readme/README.ru.md](docs/readme/README.ru.md)
- [docs/readme/README.tr.md](docs/readme/README.tr.md)
- [docs/readme/README.zh-TW.md](docs/readme/README.zh-TW.md)
- [docs/readme/README.zh.md](docs/readme/README.zh.md)
- [docs/release-notes-0.16.1.md](docs/release-notes-0.16.1.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/oh-my-codex/.codex-plugin/plugin.json](plugins/oh-my-codex/.codex-plugin/plugin.json)
- [skills/team/SKILL.md](skills/team/SKILL.md)
- [skills/worker/SKILL.md](skills/worker/SKILL.md)
- [src/team/__tests__/worker-bootstrap.test.ts](src/team/__tests__/worker-bootstrap.test.ts)
- [src/team/worker-bootstrap.ts](src/team/worker-bootstrap.ts)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of **oh-my-codex (OMX)**, a multi-agent orchestration layer for OpenAI's Codex CLI [package.json:4-5](). It covers the system's purpose, major architectural layers, execution modes, and key integration points.

For detailed information about specific subsystems:
- Getting started and installation: see [Getting Started](#2)
- Core architectural components: see [Core Architecture](#3)
- Multi-agent orchestration concepts: see [Multi-Agent Orchestration](#4)
- Team mode execution: see [Team Mode](#5)
- MCP server implementation: see [MCP Servers](#6)
- Hook system and extensions: see [Hook System](#7)
- State persistence model: see [State and Persistence](#8)

Sources: [package.json:4-5](), [README.md:1-29]()

---

## What is oh-my-codex

**oh-my-codex** is a capability-augmentation system that transforms OpenAI's Codex CLI from a single-session agent into a coordinated multi-agent orchestration platform [package.json:4-5](). It operates as a workflow layer [README.md:29]() that keeps Codex as the execution engine while adding better prompts, structured workflows, and runtime state management [README.md:37-41]().

Key capabilities include:
- **Standardized Workflows**: A canonical path from clarification to completion using `$deep-interview` -> `$ralplan` -> `$ultragoal` [README.md:39-40]().
- **Role-based Prompts**: Specialized agent behaviors (e.g., architect, critic, executor) defined in `prompts/` [package.json:75]().
- **Multi-Agent Orchestration**: Coordination of parallel work using `$team` and `tmux` [README.md:40](), [skills/team/SKILL.md:3]().
- **Durable State**: Persistent plans, logs, and memory stored in a local `.omx/` directory [README.md:41]().
- **Model Context Protocol (MCP)**: Integration with MCP servers for state management, memory, and code intelligence [package.json:14](), [plugins/oh-my-codex/.codex-plugin/plugin.json:21]().

OMX is primarily designed for macOS or Linux environments using the Codex CLI [README.md:29-34]().

Sources: [package.json:4-19](), [README.md:29-42](), [plugins/oh-my-codex/.codex-plugin/plugin.json:20-22](), [skills/team/SKILL.md:1-4]()

---

## System Architecture Layers

The following diagram shows the major architectural planes that compose oh-my-codex, mapping natural language concepts and system entities to concrete code elements:

**System Architecture and Code Entity Map**
```mermaid
graph TB
    subgraph UILayer["User Interface Layer"]
        CLI["omx CLI<br/>dist/cli/omx.js"]
        HUD["omx hud<br/>src/hud/"]
        SparkshellUI["omx sparkshell<br/>crates/omx-sparkshell"]
    end
    
    subgraph OrchLayer["Orchestration Layer"]
        Launch["Launch System<br/>src/cli/omx.ts"]
        Keyword["Keyword Detector<br/>src/hooks/keyword-detector.ts"]
        AgentsMD["AGENTS.md Contract<br/>templates/AGENTS.md"]
    end
    
    subgraph ExecPlane["Execution Plane"]
        Codex["Codex CLI<br/>Execution Engine"]
        TeamRuntime["Team Runtime<br/>src/team/worker-bootstrap.ts"]
        Explore["omx explore<br/>crates/omx-explore"]
        Autoresearch["omx autoresearch<br/>src/cli/autoresearch.ts"]
    end
    
    subgraph StatePlane["State Management Plane"]
        TeamState["Team State<br/>src/team/state.ts"]
        SessionState["Session State<br/>dist/ralph/persistence.js"]
        SkillState["Skill Active State<br/>skill-active-state.json"]
    end
    
    subgraph MCPLayer["MCP Services Layer"]
        StateServer["state-server<br/>src/mcp/state-server.ts"]
        TraceServer["trace-server<br/>src/mcp/trace-server.ts"]
    end
    
    subgraph ExtLayer["Integration & Extension Layer"]
        NotifyHook["Notify Hook<br/>dist/scripts/codex-native-hook.js"]
        TmuxIntegration["tmux Integration<br/>src/team/tmux-session.ts"]
    end
    
    CLI --> Launch
    Launch --> Keyword
    Launch --> AgentsMD
    
    Launch --> Codex
    Launch --> TeamRuntime
    Launch --> Explore
    Launch --> Autoresearch
    
    Codex --> SessionState
    Codex --> SkillState
    
    Codex --> StateServer
    
    Codex --> NotifyHook
    CLI --> TmuxIntegration
```

### Layer Responsibilities

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **User Interface** | Entry point for commands and observability | `omx` CLI, `omx hud`, `omx sparkshell` [package.json:7-9](), [Cargo.toml:8]() |
| **Orchestration** | Intent interpretation and workflow gating | `AGENTS.md`, Keyword detection, Ralph persistence [README.md:41](), [Cargo.lock:78-83]() |
| **Execution** | Multi-worker coordination and specialized tools | Team runtime, `omx explore`, `omx autoresearch` [package.json:12](), [src/team/worker-bootstrap.ts:1-23]() |
| **State Management** | Persistence and mode tracking | `.omx/` directory, Session state, Skill active state [README.md:41](), [src/team/state.ts:1-10]() |
| **MCP Services** | Tool augmentation via stdio protocol | State, Trace, Memory, and Code Intelligence servers [package.json:14](), [plugins/oh-my-codex/.codex-plugin/plugin.json:21]() |
| **Integration** | Lifecycle hooks and terminal control | `notify-hook`, `tmux` pane management [plugins/oh-my-codex/.codex-plugin/plugin.json:30]() |

Sources: [package.json:7-22](), [Cargo.toml:1-10](), [Cargo.lock:78-83](), [src/team/worker-bootstrap.ts:1-23](), [src/team/state.ts:1-10](), [plugins/oh-my-codex/.codex-plugin/plugin.json:20-30]()

---

## Entry Point and Command Dispatch

The `omx` binary is the primary entry point [package.json:7-9](). It manages environment setup and dispatches to specialized handlers.

**Command Dispatch Flow**
```mermaid
graph LR
    User["User"]
    OmxBin["dist/cli/omx.js"]
    
    Setup["omx setup<br/>dist/cli/omx.js setup"]
    Doctor["omx doctor<br/>dist/cli/omx.js doctor"]
    Team["omx team<br/>src/team/"]
    HUD["omx hud<br/>src/hud/"]
    Explore["omx explore<br/>crates/omx-explore"]
    Autoresearch["omx autoresearch<br/>src/cli/autoresearch.ts"]
    
    User --> OmxBin
    OmxBin --> Setup
    OmxBin --> Doctor
    OmxBin --> Team
    OmxBin --> HUD
    OmxBin --> Explore
    OmxBin --> Autoresearch
```

### Key Commands

| Command | Purpose | Implementation Reference |
|---------|---------|-------------------------|
| `omx setup` | Installs prompts, skills, and configures Codex environment [package.json:22]() | `dist/cli/omx.js setup` |
| `omx doctor` | Verifies the installation shape and runtime health [package.json:23]() | `dist/cli/omx.js doctor` |
| `omx team` | Manages parallel worker agents in `tmux` [skills/team/SKILL.md:3]() | `src/team/` |
| `omx hud` | Renders a Heads-Up Display for session state [package.json:39]() | `src/hud/` |
| `omx explore` | High-performance read-only codebase exploration [package.json:12]() | `crates/omx-explore` |
| `omx autoresearch` | Launches validator-gated research missions [package.json:50]() | `src/cli/autoresearch.ts` |

Sources: [package.json:7-50](), [skills/team/SKILL.md:1-15]()

---

## Execution Modes

OMX supports several distinct execution modes tailored to the complexity of the task:

- **Interactive Leader**: Standard Codex session enhanced with OMX role prompts and project instructions from `AGENTS.md` [src/team/worker-bootstrap.ts:119-154]().
- **Team Mode**: Parallel multi-agent execution where a leader coordinates workers in separate `tmux` panes [skills/team/SKILL.md:3-15]().
- **Ralph**: A single-owner completion loop that maintains continuity across multiple model turns [README.md:39-41]().
- **Autopilot**: Sequential workflow automation for complex multi-stage tasks [package.json:36]().
- **Autoresearch**: Isolated research missions that generate findings for planning [package.json:50]().

Sources: [README.md:37-41](), [skills/team/SKILL.md:1-20](), [src/team/worker-bootstrap.ts:119-154]()

---

## State and Persistence Model

OMX relies on a file-based state architecture primarily located in the `.omx/` directory of the project [README.md:41]().

**Directory and State Entity Map**
```mermaid
graph TB
    subgraph ProjectRoot["Project Root"]
        OmxDir[".omx/"]
    end
    
    subgraph OmxStructure[".omx/ Structure"]
        StateDir["state/"]
        LogsDir["logs/"]
        PlansDir["plans/"]
    end
    
    subgraph StateEntities["State Entities"]
        SessionFile["state/session.json"]
        SkillActive["state/skill-active-state.json"]
        TeamState["state/team/"]
    end
    
    OmxDir --> StateDir
    OmxDir --> LogsDir
    OmxDir --> PlansDir
    
    StateDir --> SessionFile
    StateDir --> SkillActive
    StateDir --> TeamState
```

### State Components

| Component | Role | Code Pointer |
|-----------|------|--------------|
| **Session State** | Tracks session identity and metrics across native drift [src/team/worker-bootstrap.ts:60-70]() | `dist/ralph/persistence.js` |
| **Skill Active State** | Records which workflow skills (e.g., autopilot) are currently running [skills/team/SKILL.md:10-15]() | `skill-active-state.json` |
| **Team State** | Manages worker claims, task status, and coordination mailboxes [src/team/worker-bootstrap.ts:86-93]() | `src/team/state.ts` |
| **Project Memory** | Long-term project context and notepad for the agents [package.json:76-78]() | `.omx/memory/` |

Sources: [README.md:41](), [package.json:68-80](), [src/team/worker-bootstrap.ts:60-95](), [src/team/state.ts:1-20]()

---

## Integration and Hook System

The notify-hook system bridges the Codex CLI's execution turns with the OMX orchestration layer [plugins/oh-my-codex/.codex-plugin/plugin.json:30]().

- **Turn Processing**: After every Codex turn, the hook updates session state and checks for keyword triggers [package.json:36-37]().
- **Auto-Nudge**: If a worker or leader is stalled, the hook can inject a "nudge" into the terminal to resume progress [skills/team/SKILL.md:45-51]().
- **Team Coordination**: Workers update their heartbeats and status through the hook, allowing the leader to monitor progress [skills/team/SKILL.md:33-35]().
- **Extensibility**: Developers can add custom logic via `.omx/hooks/*.mjs` plugins [plugins/oh-my-codex/.codex-plugin/plugin.json:30]().

Sources: [package.json:36-37](), [plugins/oh-my-codex/.codex-plugin/plugin.json:30](), [skills/team/SKILL.md:30-54]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/oh-my-codex/skills/omx-setup/SKILL.md](plugins/oh-my-codex/skills/omx-setup/SKILL.md)
- [skills/omx-setup/SKILL.md](skills/omx-setup/SKILL.md)
- [src/cli/__tests__/doctor-warning-copy.test.ts](src/cli/__tests__/doctor-warning-copy.test.ts)
- [src/cli/__tests__/setup-install-mode.test.ts](src/cli/__tests__/setup-install-mode.test.ts)
- [src/cli/__tests__/setup-refresh.test.ts](src/cli/__tests__/setup-refresh.test.ts)
- [src/cli/__tests__/setup-scope.test.ts](src/cli/__tests__/setup-scope.test.ts)
- [src/cli/__tests__/uninstall.test.ts](src/cli/__tests__/uninstall.test.ts)
- [src/cli/doctor.ts](src/cli/doctor.ts)
- [src/cli/setup.ts](src/cli/setup.ts)
- [src/cli/uninstall.ts](src/cli/uninstall.ts)
- [src/config/__tests__/generator-idempotent.test.ts](src/config/__tests__/generator-idempotent.test.ts)
- [src/config/__tests__/generator-notify.test.ts](src/config/__tests__/generator-notify.test.ts)
- [src/config/__tests__/mcp-registry.test.ts](src/config/__tests__/mcp-registry.test.ts)
- [src/config/generator.ts](src/config/generator.ts)
- [src/config/mcp-registry.ts](src/config/mcp-registry.ts)

</details>



This page provides a high-level guide for installing, configuring, and using oh-my-codex (OMX). It outlines the automated installation process, initial configuration, and basic usage patterns, and links to detailed child pages for deeper technical reference.

## Purpose and Scope

OMX serves as a multi-agent orchestration and workflow layer for the OpenAI Codex CLI [README.md:26](). It enhances the execution engine by providing reusable role prompts, specialized skills, and durable state management within the `.omx/` directory [src/cli/setup.ts:28-49]().

This guide covers:
- Installing and setting up OMX via `omx setup` [src/cli/setup.ts:2-4]().
- Running basic single-agent workflows and command-line flags.
- Understanding core configuration artifacts like `config.toml` and `AGENTS.md` [src/config/generator.ts:3-11]().

For detailed instructions, see the child pages:
- For installation modes, scope options (`user` vs `project`), and update/uninstall procedures, see [Installation and Setup](#2.1) [skills/omx-setup/SKILL.md:23-26]().
- For command flags, session search, export, and workflows, see [Basic Usage](#2.2).
- For `config.toml` generation, `AGENTS.md` structures, prompts, and skills management, see [Configuration Files](#2.3).

Sources: [README.md:26](), [src/cli/setup.ts:2-4](), [src/cli/setup.ts:28-49](), [skills/omx-setup/SKILL.md:23-26]()

---

## Installation and Setup Overview

The automated setup command `omx setup` installs required prompts, skills, agent definitions, and configuration settings [src/cli/setup.ts:2-4](). OMX supports two primary installation scopes (`user` and `project`) and two delivery modes (`legacy` and `plugin`) [skills/omx-setup/SKILL.md:23-24]().

**Setup Scope and Asset Routing**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["AGENTS.md (Workspace Contract)"]
        ["prompts/*.md (Role Prompts)"]
        ["skills/*/SKILL.md (Workflow Skills)"]
    end

    subgraph "Code Entity Space (Target Scopes)"
        subgraph "User Scope (~/.codex)"
            ["~/.codex/skills/"]
            ["~/.codex/prompts/"]
        end
        subgraph "Project Scope (./.codex)"
            ["./.codex/skills/"]
            ["./.codex/prompts/"]
            ["./.omx/state/"]
        end
    end

    ["AGENTS.md (Workspace Contract)"] -.->|Injected into| ["./.codex/config.toml"]
    ["prompts/*.md (Role Prompts)"] --> ["./.codex/prompts/"]
    ["skills/*/SKILL.md (Workflow Skills)"] --> ["./.codex/skills/"]
```
Sources: [src/cli/setup.ts:24-49](), [skills/omx-setup/SKILL.md:23-27]()

For detailed documentation on installation options, dry-runs, scope directories, updates, and uninstallation, see [Installation and Setup](#2.1).

Sources: [src/cli/setup.ts:24-49](), [skills/omx-setup/SKILL.md:23-27]()

---

## Basic Usage Overview

Once configured, the `omx` CLI provides enhanced execution capabilities over the base Codex environment [README.md:75](). Users can invoke specialized skills using keyword triggers or launch structured workflows.

**System Execution Bridge**

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["User Prompt ($ralplan, $team)"]
        ["AGENTS.md (Routing Contract)"]
    end

    subgraph "Code Entity Space (Runtime)"
        ["src/cli/omx.ts (CLI Entrypoint)"]
        ["src/hooks/notify-hook.js (Turn Processor)"]
        ["src/mcp/state-server.js (omx_state)"]
    end

    ["User Prompt ($ralplan, $team)"] -->|"Triggered via"| ["src/cli/omx.ts (CLI Entrypoint)"]
    ["AGENTS.md (Routing Contract)"] -.->|"Governs"| ["src/cli/omx.ts (CLI Entrypoint)"]
    ["src/cli/omx.ts (CLI Entrypoint)"] -->|"Spawns"| ["src/hooks/notify-hook.js (Turn Processor)"]
    ["src/hooks/notify-hook.js (Turn Processor)"] -->|"Mutates State"| ["src/mcp/state-server.js (omx_state)"]
```
Sources: [src/cli/omx.ts](), [src/config/generator.ts:102-105](), [src/cli/uninstall.ts:111-140]()

For details on basic commands, launch flags, session search, export, and common single-agent workflows, see [Basic Usage](#2.2).

Sources: [src/cli/omx.ts](), [src/config/generator.ts:102-105]()

---

## Configuration Files Overview

OMX manages configuration idempotently through `config.toml` merging, ensuring user-defined settings and custom blocks are preserved across updates [src/config/__tests__/generator-idempotent.test.ts:2-4](). It automatically registers required Model Context Protocol (MCP) servers (`omx_state`, `omx_memory`, `omx_code_intel`, `omx_trace`, `omx_wiki`) and injects developer instructions [src/config/generator.ts:3-107]().

For detailed breakdowns of the `config.toml` structure, `AGENTS.md` schemas, prompt definitions, and skill layouts, see [Configuration Files](#2.3).

Sources: [src/config/generator.ts:3-107](), [src/config/__tests__/generator-idempotent.test.ts:2-4]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/troubleshooting.md](docs/troubleshooting.md)
- [plugins/oh-my-codex/skills/omx-setup/SKILL.md](plugins/oh-my-codex/skills/omx-setup/SKILL.md)
- [skills/omx-setup/SKILL.md](skills/omx-setup/SKILL.md)
- [src/cli/__tests__/doctor-warning-copy.test.ts](src/cli/__tests__/doctor-warning-copy.test.ts)
- [src/cli/__tests__/setup-hooks-trust-e2e.test.ts](src/cli/__tests__/setup-hooks-trust-e2e.test.ts)
- [src/cli/__tests__/setup-install-mode.test.ts](src/cli/__tests__/setup-install-mode.test.ts)
- [src/cli/__tests__/setup-refresh.test.ts](src/cli/__tests__/setup-refresh.test.ts)
- [src/cli/__tests__/setup-scope.test.ts](src/cli/__tests__/setup-scope.test.ts)
- [src/cli/__tests__/uninstall.test.ts](src/cli/__tests__/uninstall.test.ts)
- [src/cli/__tests__/update.test.ts](src/cli/__tests__/update.test.ts)
- [src/cli/doctor.ts](src/cli/doctor.ts)
- [src/cli/setup.ts](src/cli/setup.ts)
- [src/cli/uninstall.ts](src/cli/uninstall.ts)
- [src/cli/update-worker.ts](src/cli/update-worker.ts)
- [src/cli/update.ts](src/cli/update.ts)
- [src/compat/__tests__/doctor-contract.test.ts](src/compat/__tests__/doctor-contract.test.ts)
- [src/compat/fixtures/doctor/install-onboarding.stdout.txt](src/compat/fixtures/doctor/install-onboarding.stdout.txt)
- [src/compat/fixtures/help.stdout.txt](src/compat/fixtures/help.stdout.txt)
- [src/config/__tests__/generator-idempotent.test.ts](src/config/__tests__/generator-idempotent.test.ts)
- [src/config/__tests__/generator-notify.test.ts](src/config/__tests__/generator-notify.test.ts)
- [src/config/__tests__/mcp-registry.test.ts](src/config/__tests__/mcp-registry.test.ts)
- [src/config/generator.ts](src/config/generator.ts)
- [src/config/mcp-registry.ts](src/config/mcp-registry.ts)
- [src/scripts/__tests__/postinstall.test.ts](src/scripts/__tests__/postinstall.test.ts)
- [src/scripts/__tests__/smoke-packed-install.test.ts](src/scripts/__tests__/smoke-packed-install.test.ts)
- [src/scripts/postinstall.ts](src/scripts/postinstall.ts)
- [src/scripts/smoke-packed-install.ts](src/scripts/smoke-packed-install.ts)

</details>



This page covers the installation and initial setup of oh-my-codex (OMX). It explains system prerequisites, installation methods, the `omx setup` command, setup scopes (`user` vs `project`), update and uninstall operations, and the directory structure created during installation.

For configuration file structures, see [src/config/generator.ts:1-12]() and [2.3 Configuration Files](). For basic usage after setup, see [2.2 Basic Usage]().

---

## Prerequisites

OMX requires the following components to be installed before setup:

| Component | Minimum Version | Purpose | Installation |
|-----------|----------------|---------|--------------|
| Node.js | >= 20 | Runtime environment [src/cli/setup.ts:6-19]() | [nodejs.org](https://nodejs.org) |
| Codex CLI | Latest | Base agent execution [src/cli/__tests__/setup-install-mode.test.ts:65-84]() | `npm install -g @openai/codex` |
| Codex Auth | Configured | API access [src/cli/doctor.ts:2-6]() | `codex login status` |
| tmux | Any | Team mode and HUD [src/cli/doctor.ts:1-150]() | Platform-specific (see below) |

### Platform-Specific tmux Installation

Team mode features (`omx team`, `$team`) require **tmux**. OMX checks for actual tmux capability rather than blocking on `win32` platform detection.

| Platform | tmux Provider | Install Command |
|----------|---------------|-----------------|
| macOS | [tmux](https://github.com/tmux/tmux) | `brew install tmux` |
| Ubuntu/Debian | tmux | `sudo apt install tmux` |
| Windows | [psmux](https://github.com/marlocarlo/psmux) | `winget install psmux` |
| Windows (WSL2) | tmux (inside WSL) | `sudo apt install tmux` |

Sources: [src/cli/setup.ts:6-19](), [src/cli/doctor.ts:1-150]()

---

## Installation

Install OMX globally via npm:

```bash
npm install -g oh-my-codex
```

This installs the `omx` CLI entry point, which dispatches to the TypeScript implementation located in `dist/cli/omx.js`.

Sources: [src/cli/__tests__/doctor-warning-copy.test.ts:60-68]()

---

## Setup Command

After installation, run the setup command to install prompts, skills, configuration, and project scaffolding:

```bash
omx setup
```

### Setup Workflow Diagram

```mermaid
graph TB
    Start["User runs omx setup"] --> CheckScope{"Check Scope"}
    CheckScope -->|"--scope flag"| UseCliScope["Use CLI scope"]
    CheckScope -->|"No flag"| CheckPersisted{"Check setup-scope.json"}
    CheckPersisted -->|"Exists"| UsePersisted["Use persisted scope"]
    CheckPersisted -->|"Missing"| CheckTTY{"Is TTY?"}
    CheckTTY -->|"Yes"| PromptUser["Prompt for scope choice"]
    CheckTTY -->|"No"| UseDefault["Use default: user"]
    UseCliScope --> ResolveMode["Resolve Install Mode"]
    UsePersisted --> ResolveMode
    PromptUser --> ResolveMode
    UseDefault --> ResolveMode
    ResolveMode --> CreateDirs["mkdir Setup Directories"]
    CreateDirs --> ModeBranch{"Install Mode?"}
    ModeBranch -->|"Legacy"| LegacyInstall["Install Prompts, Agents, Skills"]
    ModeBranch -->|"Plugin"| PluginInstall["Archive Legacy, Rely on Marketplace"]
    LegacyInstall --> UpdateConfig["buildMergedConfig()"]
    PluginInstall --> UpdateConfig
    UpdateConfig --> NativeHooks["mergeManagedCodexHooksConfig()"]
    NativeHooks --> PersistScope["Write setup-scope.json"]
    PersistScope --> Done["Setup complete"]
```
Sources: [src/cli/setup.ts:98-164](), [src/cli/setup-preferences.ts:1-144]()

### Setup Command Flags

| Flag | Description |
|------|-------------|
| `--scope <user\|project>` | Set installation scope (`user`: global config, project: local `.codex/`) [src/cli/setup.ts:205]() |
| `--install-mode <legacy\|plugin>` | Choose delivery method for skills/agents (`plugin` relies on Codex marketplace) [src/cli/setup.ts:202]() |
| `--force` | Overwrite/reinstall managed artifacts where applicable [src/cli/setup.ts:198]() |
| `--merge-agents` | Refresh OMX-managed sections in `AGENTS.md` without overwriting user content [src/cli/setup.ts:199]() |
| `--dry-run` | Print actions without mutating files [src/cli/setup.ts:201]() |
| `--verbose` | Print per-file/per-step details [src/cli/setup.ts:206]() |

Sources: [src/cli/setup.ts:194-210]()

---

## Setup Scopes

OMX supports two installation scopes (`user` and `project`). Preferences are persisted via `setup-preferences.ts` and read during subsequent runs.

### Scope Comparison Table

| Aspect | `user` Scope | `project` Scope |
|--------|--------------|-----------------|
| config.toml | `~/.codex/config.toml` | `./.codex/config.toml` |
| Prompts | `~/.codex/prompts/` | `./.codex/prompts/` |
| Skills | `~/.codex/skills/` | `./.codex/skills/` |
| Native Agents | `~/.codex/agents/` | `./.codex/agents/` |
| Native Hooks | `~/.codex/hooks.json` | `./.codex/hooks.json` |
| AGENTS.md | `./AGENTS.md` | `./AGENTS.md` |
| State/Logs | `./.omx/` | `./.omx/` |

Sources: [src/cli/setup.ts:185-192](), [src/utils/paths.ts:25-49]()

### Scope Resolution and Bridge

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserChoice["User wants local project installation"]
        LegacyValue["Project-local preferences"]
        PluginPref["Plugin delivery mode"]
    end

    subgraph "Code Entity Space"
        SetupScope["SetupScope: 'user' | 'project'"]
        InstallMode["SetupInstallMode: 'legacy' | 'plugin'"]
        PrefFile[".omx/setup-scope.json"]
        PrefReader["readPersistedSetupPreferences()"]
    end

    UserChoice --> PrefReader
    LegacyValue --> PrefReader
    PluginPref --> PrefReader
    PrefReader --> SetupScope
    PrefReader --> InstallMode
    PrefReader --> PrefFile
```
Sources: [src/cli/setup.ts:133-144](), [src/cli/setup-preferences.ts:1-144]()

---

## Directory Structure

### Project Scope Layout

```mermaid
graph TD
    subgraph "Project Root"
        Root["/project"]
        AgentsMd["AGENTS.md"]
        GitIgnore[".gitignore"]
        
        subgraph "Codex Home [.codex/]"
            Config["config.toml"]
            PromptsDir["prompts/"]
            SkillsDir["skills/"]
            NativeAgents["agents/"]
            HooksJson["hooks.json"]
        end
        
        subgraph "OMX Runtime [.omx/]"
            State["state/"]
            Logs["logs/"]
            Backups["backups/"]
            ScopeFile["setup-scope.json"]
            HudConfig["hud-config.json"]
        end
    end

    Root --> AgentsMd
    Root --> GitIgnore
    Root --> Config
    Root --> PromptsDir
    Root --> SkillsDir
    Root --> NativeAgents
    Root --> HooksJson
    Root --> State
    Root --> Logs
    Root --> Backups
    Root --> ScopeFile
    Root --> HudConfig
```
Sources: [src/cli/setup.ts:23-49](), [src/utils/paths.ts:25-49]()

---

## Detailed Implementation

### Config Generation and Merging
The `buildMergedConfig` function in `src/config/generator.ts` manages idempotent updates to Codex `config.toml`.

1. **Top-Level Keys**: Inserts `notify`, `model_reasoning_effort`, and `developer_instructions` before table headers [src/config/generator.ts:87-92]().
2. **Feature Flags**: Sets feature flags like `hooks = true` inside the `[features]` section [src/config/__tests__/generator-idempotent.test.ts:110-120]().
3. **MCP Registration**: Registers first-party OMX MCP servers (`omx_state`, `omx_memory`, `omx_code_intel`, `omx_trace`, `omx_wiki`) [src/config/__tests__/generator-idempotent.test.ts:42-52]().
4. **Idempotency**: Uses markers (`oh-my-codex (OMX) Configuration`) to identify and replace its managed blocks cleanly [src/config/__tests__/generator-idempotent.test.ts:73-86]().

Sources: [src/config/generator.ts:1-74](), [src/config/__tests__/generator-idempotent.test.ts:1-151]()

### Update and Uninstall Operations
- **Update (`omx update`)**: Checks registry versions (`fetchLatestVersion` in `src/cli/update.ts`) and performs safe global/project updates depending on package manager ownership [src/cli/update.ts:1-192]().
- **Uninstall (`omx uninstall`)**: Cleans up configuration blocks via `stripExistingOmxBlocks`, removes managed native hook entries using `planManagedCodexHooksRemoval`, and optionally purges state and backups [src/cli/uninstall.ts:1-206]().

Sources: [src/cli/update.ts:1-192](), [src/cli/uninstall.ts:1-206]()

---

## Post-Setup Verification

Run the doctor command to validate the configuration:

```bash
omx doctor
```

For team-specific health checks (tmux availability, worker connectivity, and leader staleness):

```bash
omx doctor --team
```

Sources: [src/cli/doctor.ts:1-150]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/qa/deep-interview-phase-1-validation.md](docs/qa/deep-interview-phase-1-validation.md)
- [docs/session-export.md](docs/session-export.md)
- [src/cli/__tests__/ask.test.ts](src/cli/__tests__/ask.test.ts)
- [src/cli/__tests__/detached-launch-diagnostics-3578.test.ts](src/cli/__tests__/detached-launch-diagnostics-3578.test.ts)
- [src/cli/__tests__/detached-leader-teardown.test.ts](src/cli/__tests__/detached-leader-teardown.test.ts)
- [src/cli/__tests__/error-handling-warnings.test.ts](src/cli/__tests__/error-handling-warnings.test.ts)
- [src/cli/__tests__/exec.test.ts](src/cli/__tests__/exec.test.ts)
- [src/cli/__tests__/index.test.ts](src/cli/__tests__/index.test.ts)
- [src/cli/__tests__/launch-fallback.test.ts](src/cli/__tests__/launch-fallback.test.ts)
- [src/cli/__tests__/plugin-marketplace-idempotent.test.ts](src/cli/__tests__/plugin-marketplace-idempotent.test.ts)
- [src/cli/__tests__/resume.test.ts](src/cli/__tests__/resume.test.ts)
- [src/cli/__tests__/session-export.test.ts](src/cli/__tests__/session-export.test.ts)
- [src/cli/__tests__/session-search-help.test.ts](src/cli/__tests__/session-search-help.test.ts)
- [src/cli/__tests__/session-search.test.ts](src/cli/__tests__/session-search.test.ts)
- [src/cli/__tests__/windows-popup-loop-contract.test.ts](src/cli/__tests__/windows-popup-loop-contract.test.ts)
- [src/cli/ask.ts](src/cli/ask.ts)
- [src/cli/constants.ts](src/cli/constants.ts)
- [src/cli/index.ts](src/cli/index.ts)
- [src/cli/project-runtime-codex-homes.ts](src/cli/project-runtime-codex-homes.ts)
- [src/cli/session-export.ts](src/cli/session-export.ts)
- [src/cli/session-search.ts](src/cli/session-search.ts)
- [src/scripts/run-provider-advisor.ts](src/scripts/run-provider-advisor.ts)
- [src/session-history/__tests__/export.test.ts](src/session-history/__tests__/export.test.ts)
- [src/session-history/__tests__/friction.test.ts](src/session-history/__tests__/friction.test.ts)
- [src/session-history/__tests__/search.test.ts](src/session-history/__tests__/search.test.ts)
- [src/session-history/export.ts](src/session-history/export.ts)
- [src/session-history/friction.ts](src/session-history/friction.ts)
- [src/session-history/search.ts](src/session-history/search.ts)
- [src/team/__tests__/tmux-test-fixture.test.ts](src/team/__tests__/tmux-test-fixture.test.ts)
- [src/team/__tests__/tmux-test-fixture.ts](src/team/__tests__/tmux-test-fixture.ts)

</details>



This page covers the essential commands and workflows for working with `oh-my-codex` (`omx`) after installation. It assumes you have completed setup (see [2.1. Installation and Setup]()) and focuses on launching sessions, using launch flags, searching and exporting session transcripts, and common single-agent workflows.

---

## Command Overview

The `omx` CLI is the primary interface to `oh-my-codex` orchestration features. The binary entry point is `dist/cli/omx.js`, which delegates to the main command dispatcher in `src/cli/index.ts` [src/cli/index.ts:1-79]().

### Core Commands

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `omx` | Launch Codex CLI (Detached tmux by default on interactive terminals) | `spawnPlatformCommandSync` [src/cli/index.ts:157-158]() |
| `omx setup` | Install skills, prompts, MCP servers, and scope-specific `AGENTS.md` | `setup()` [src/cli/index.ts:13-21]() |
| `omx update` | Check npm and refresh setup immediately | `runImmediateUpdate()` [src/cli/index.ts:127-127]() |
| `omx uninstall` | Remove OMX configuration and clean up installed artifacts | `uninstall()` [src/cli/index.ts:23-23]() |
| `omx doctor` | Check installation health and runtime prerequisites | `mcpParityCommand()` [src/cli/index.ts:54-54]() |
| `omx cleanup` | Kill orphaned OMX MCP processes and remove stale `/tmp` directories | `cleanupCommand()` [src/cli/index.ts:39-44]() |
| `omx list` | List packaged OMX skills and native agent prompts | `listCommand()` [src/cli/index.ts:57-57]() |
| `omx session` | Search prior local session transcripts and history artifacts | `sessionCommand()` [src/cli/index.ts:50-50]() |
| `omx explore` | Read-only exploration entrypoint using sparkshell sandbox | `exploreCommand()` [src/cli/index.ts:45-45]() |
| `omx team` | Spawn parallel worker panes in tmux and bootstrap state | `teamCommand()` [src/cli/index.ts:29-29]() |

Sources: [src/cli/index.ts:1-79](), [src/cli/index.ts:157-158]()

---

## CLI Command Resolution

The following diagram shows how `omx` resolves user commands and dispatches to specific handlers.

Title: CLI Command Dispatch Flow
```mermaid
graph TB
    Input["User: omx [args]"]
    Resolve["resolveOmxCliEntryPath()"]
    Dispatcher["src/cli/index.ts Dispatcher"]
    
    Input --> Resolve
    Resolve --> Dispatcher
    
    Dispatcher --> Launch["command: launch (default)"]
    Dispatcher --> Setup["command: setup"]
    Dispatcher --> Team["command: team"]
    Dispatcher --> Session["command: session"]
    Dispatcher --> Explore["command: explore"]
    Dispatcher --> Ralph["command: ralph"]
    
    Launch --> LaunchHandler["spawnPlatformCommandSync('codex', args)"]
    Setup --> SetupHandler["setup(options)"]
    Team --> TeamHandler["teamCommand(args)"]
    Session --> SessionHandler["sessionCommand(args)"]
    Explore --> ExploreHandler["exploreCommand(args)"]
    Ralph --> RalphHandler["ralphCommand(args)"]
```

**Resolution Rules**
- `omx` (no args) or `omx --flag` -> launches `codex` with flag passthrough after normalization [src/cli/__tests__/index.test.ts:12-25]().
- `omx <command>` -> dispatch to specific handler via `argv` checks [src/cli/index.ts:24-54]().
- `omx version` -> display version info via `version` [src/cli/index.ts:24-24]().

Sources: [src/cli/index.ts:24-54](), [src/cli/__tests__/index.test.ts:12-25]()

---

## Launching Codex

The primary workflow is launching Codex with `omx`. The launcher integrates HUD display and injects session-specific orchestration context via an `AGENTS.md` overlay.

### Launch Shorthand
```bash
omx --madmax --high
```
This launches Codex with the recommended orchestration features:
- **Session Overlay**: Injects an `AGENTS.md` overlay via `writeSessionModelInstructionsFile()` [src/hooks/agents-overlay.js:130-135]().
- **HUD Integration**: On supported terminals, `omx` manages layout reconciliation and watch panes [src/cli/index.ts:133-174]().
- **State Preparation**: Captures session context and runtime bindings [src/hooks/session.js:137-150]().

### Launch Context Detection
The system determines launch behavior by checking for an active tmux client context and platform capabilities.

Title: Launch Context Detection
```mermaid
graph TB
    Start["omx launch"]
    CheckPolicy["resolveCodexLaunchPolicy()"]
    CheckTmux["isTmuxAvailable()"]
    
    Start --> CheckPolicy
    CheckPolicy --> CheckTmux
    CheckTmux -->|Tmux Available| TmuxMode["createHudWatchPane()<br/>Attach HUD pane"]
    CheckTmux -->|No Tmux| Direct["Run codex process directly"]
    
    TmuxMode --> Run["spawnPlatformCommandSync('codex', args)"]
    Direct --> Run
```

Sources: [src/cli/__tests__/index.test.ts:27-30](), [src/cli/index.ts:150-174](), [src/team/tmux-session.ts:166-167]()

---

## Launch Flags

`omx` accepts shorthand flags that are normalized to Codex-native arguments before launch.

### Flag Normalization Table

| omx Flag | Normalized To | Purpose |
|----------|---------------|---------|
| `--madmax` | `--dangerously-bypass-approvals-and-sandbox` | Bypass Codex security approvals [src/cli/constants.ts:10]() |
| `--madmax-bypass` | `--dangerously-bypass-approvals-and-sandbox` | Bypass approvals and restrictions [src/cli/constants.ts:10]() |
| `--high` | `-c model_reasoning_effort="high"` | Set high reasoning effort [src/cli/constants.ts:10]() |
| `--xhigh` | `-c model_reasoning_effort="xhigh"` | Set extra-high reasoning effort [src/cli/constants.ts:10]() |
| `--spark` | (stripped from leader) | Used for team workers; leader remains standard [src/cli/constants.ts:10]() |
| `--madmax-spark` | `--dangerously-bypass-approvals-and-sandbox` | Bypass approvals and use spark model [src/cli/constants.ts:10]() |
| `--config` | `-c` | Shorthand for config overrides [src/cli/constants.ts:10]() |

Sources: [src/cli/__tests__/index.test.ts:12-32](), [src/cli/constants.ts:10]()

---

## Madmax State Isolation

When running with `--madmax`, OMX can auto-isolate the execution environment into an independent `OMX_ROOT` sandbox to prevent side effects on the primary project state.

- **Isolation Check**: `shouldAutoIsolateMadmaxLaunch()` determines if a box should be created [src/cli/__tests__/index.test.ts:53-53]() based on invocation arguments.
- **Root Creation**: `createMadmaxIsolatedRoot()` sets up a per-run isolated state directory structure [src/cli/__tests__/index.test.ts:54-54]().
- **Registry**: Tracks isolated state boundaries to safeguard project files.

Sources: [src/cli/__tests__/index.test.ts:53-56]()

---

## Session Search, Export, and History

The `omx session` subcommand family allows querying past transcripts, exporting conversation states, inspecting session locks, and diagnosing friction.

### Subcommands
- **`omx session search <query> [options]`**: Searches local session history using `searchSessionHistory()` [src/cli/session-search.ts:3-3](). Supports `--limit <n>`, `--session <id>`, `--since <spec>`, `--project <scope>`, `--codex-home <path>`, and `--json` [src/cli/session-search.ts:15-24]().
- **`omx session export <session-id> [options]`**: Exports a session transcript [src/cli/session-search.ts:4-4]() to Markdown or JSON format [src/cli/session-search.ts:10]().
- **`omx session friction [options]`**: Inspects recent sessions for failure patterns or friction [src/cli/session-search.ts:2-2]().
- **`omx session lock <inspect|recover>`**: Inspects or recovers session pointer locks [src/cli/session-search.ts:1-1]() across project boundaries.
- **`omx session pointer recover`**: Recovers a verified-dead session pointer binding [src/cli/session-search.ts:13]().

Sources: [src/cli/session-search.ts:1-53]()

---

## Single-Agent Workflows

### Guided Clarification
The canonical workflow begins with clarification before execution using the deep-interview contract.
```text
$deep-interview "clarify the authentication change"
```
This triggers skill activation and ensures necessary prerequisites are gathered.

### Planning and Approval
After clarification, agents generate structured plans.
```text
$ralplan "approve the auth plan and review tradeoffs"
```
The `ralplan` runtime enforces planning gates before code execution [src/cli/index.ts:31-31]().

### Persistent Execution (`ralph`)
For single-agent persistent execution loops:
```text
$ralph "carry the approved plan to completion"
```
This launches the `ralphCommand` handler, which maintains iterative completion audits [src/cli/index.ts:30-30]().

Sources: [src/cli/index.ts:29-32]()

---

## Session Lifecycle

Every `omx` launch follows a structured lifecycle managed by the CLI wrapper.

### Lifecycle Phases
1. **Pre-Launch**: 
   - `rememberOmxLaunchContext()` captures environment state [src/cli/index.ts:169-169]().
   - `repairConfigIfNeeded()` ensures `config.toml` validity [src/cli/index.ts:170-170]().
   - `writeSessionModelInstructionsFile()` creates the temporary `AGENTS.md` overlay [src/hooks/agents-overlay.js:134-134]().
2. **Execution**:
   - `spawnPlatformCommandSync()` executes the `codex` binary [src/cli/index.ts:6-6]().
   - HUD is managed via pane registration and layout reconciliation [src/cli/index.ts:154-162]().
3. **Post-Launch**:
   - `removeSessionModelInstructionsFile()` cleans up temporary instruction overrides [src/hooks/agents-overlay.js:131-131]().
   - Session pointers and state bindings are finalized or cleaned up [src/hooks/session.js:137-150]().

Sources: [src/cli/index.ts:130-174](), [src/hooks/agents-overlay.js:130-135](), [src/hooks/session.js:137-150]()

---

Sources: [src/cli/index.ts:1-174](), [src/cli/__tests__/index.test.ts:12-113](), [src/cli/session-search.ts:1-53]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration-mainline-post-v0.4.4.md](docs/migration-mainline-post-v0.4.4.md)
- [plugins/oh-my-codex/skills/omx-setup/SKILL.md](plugins/oh-my-codex/skills/omx-setup/SKILL.md)
- [prompts/executor.md](prompts/executor.md)
- [prompts/explore-harness.md](prompts/explore-harness.md)
- [prompts/explore.md](prompts/explore.md)
- [prompts/qa-tester.md](prompts/qa-tester.md)
- [prompts/verifier.md](prompts/verifier.md)
- [skills/omx-setup/SKILL.md](skills/omx-setup/SKILL.md)
- [src/cli/__tests__/agents-init.test.ts](src/cli/__tests__/agents-init.test.ts)
- [src/cli/__tests__/doctor-warning-copy.test.ts](src/cli/__tests__/doctor-warning-copy.test.ts)
- [src/cli/__tests__/setup-agents-overwrite.test.ts](src/cli/__tests__/setup-agents-overwrite.test.ts)
- [src/cli/__tests__/setup-install-mode.test.ts](src/cli/__tests__/setup-install-mode.test.ts)
- [src/cli/__tests__/setup-refresh.test.ts](src/cli/__tests__/setup-refresh.test.ts)
- [src/cli/__tests__/setup-scope.test.ts](src/cli/__tests__/setup-scope.test.ts)
- [src/cli/__tests__/uninstall.test.ts](src/cli/__tests__/uninstall.test.ts)
- [src/cli/agents-init.ts](src/cli/agents-init.ts)
- [src/cli/doctor.ts](src/cli/doctor.ts)
- [src/cli/setup.ts](src/cli/setup.ts)
- [src/cli/uninstall.ts](src/cli/uninstall.ts)
- [src/config/__tests__/generator-idempotent.test.ts](src/config/__tests__/generator-idempotent.test.ts)
- [src/config/__tests__/generator-notify.test.ts](src/config/__tests__/generator-notify.test.ts)
- [src/config/__tests__/mcp-registry.test.ts](src/config/__tests__/mcp-registry.test.ts)
- [src/config/generator.ts](src/config/generator.ts)
- [src/config/mcp-registry.ts](src/config/mcp-registry.ts)
- [src/hooks/__tests__/prompt-guidance-contract.test.ts](src/hooks/__tests__/prompt-guidance-contract.test.ts)
- [src/utils/__tests__/agents-md.test.ts](src/utils/__tests__/agents-md.test.ts)
- [src/utils/agents-md.ts](src/utils/agents-md.ts)
- [templates/AGENTS.md](templates/AGENTS.md)

</details>



## Purpose and Scope

This document details the configuration files and artifacts utilized by oh-my-codex (OMX): `config.toml` (Codex CLI integration and top-level settings), `AGENTS.md` (the orchestration operating contract), prompts, and skills. It covers their internal structures, how the setup and installation routines manage them, and how state flows between human-readable guidance and the underlying engine.

For details on the CLI installation commands and scoping rules, see [Installation and Setup](). For information on how execution rules govern agent behavior, see [AGENTS.md Schema]().

---

## Configuration File Locations and Setup Scope

oh-my-codex supports two primary deployment scopes: `user` (global) and `project` (workspace-local). The active scope dictates the filesystem target for configuration files, skills, and prompts.

| Artifact | User Scope Path | Project Scope Path | Description |
|---|---|---|---|
| `config.toml` | `~/.codex/config.toml` | `./.codex/config.toml` | Codex CLI configuration augmented with OMX blocks |
| Prompts | `~/.codex/prompts/*.md` | `./.codex/prompts/*.md` | Specialized agent role instruction files |
| Skills | `~/.codex/skills/*/SKILL.md` | `./.codex/skills/*/SKILL.md` | Executable workflow skills |
| Native Agents | `~/.codex/agents/*.toml` | `./.codex/agents/*.toml` | Setup-generated Codex agent role TOML files |
| `AGENTS.md` | `<project-root>/AGENTS.md` | `<project-root>/AGENTS.md` | Top-level workspace operating contract |
| Setup Preferences | `<project-root>/.omx/setup-scope.json` | `<project-root>/.omx/setup-scope.json` | Persisted installation choices and mode flags |

The `omx setup` utility resolves the target scope via the `--scope` flag or by reading the persisted record in `.omx/setup-scope.json` [src/cli/setup.ts:133-144](). If existing files are encountered, setup handles them idempotently or invokes backup routines [src/cli/__tests__/setup-agents-overwrite.test.ts:110-142]().

Sources: [src/cli/setup.ts:40-49](), [src/cli/setup-preferences.ts:133-144](), [src/cli/__tests__/setup-agents-overwrite.test.ts:110-142]()

---

## config.toml Structure

### Overview and Merging Architecture

The underlying Codex CLI relies on `config.toml` for global and workspace parameters. OMX injects its required configuration via the `buildMergedConfig` utility located in `src/config/generator.ts`, ensuring TOML specifications are respected (specifically that root-level scalar keys precede any `[table]` headers) [src/config/generator.ts:1-11]().

```mermaid
graph TD
    subgraph "InputSources"
        I1["Existing config.toml"]
        I2["DEFAULT_SETUP_MODEL"]
        I3["Shared MCP Registry"]
    end

    subgraph "GeneratorEngine"
        G1["stripExistingOmxBlocks()"]
        G2["buildMergedConfig()"]
        G3["upsertManagedCodexHookTrustState()"]
    end

    subgraph "OutputToml"
        O1["Root Scalars: notify, model, effort"]
        O2["[features]: hooks, goals, multi_agent"]
        O3["[mcp_servers.omx_*]"]
        O4["[tui]: status_line presets"]
    end

    I1 --> G1
    I2 --> G2
    I3 --> G2
    G1 --> G2
    G2 --> G3
    G3 --> O1
    G3 --> O2
    G3 --> O3
    G3 --> O4
```

Title: "config.toml Data Flow and Merging Architecture"
Sources: [src/config/generator.ts:1-73](), [src/config/__tests__/generator-notify.test.ts:9-36]()

### Top-Level Keys

OMX manages specific scalar keys placed strictly at the root level of `config.toml` [src/config/generator.ts:87-92]():

*   `notify`: A TOML array pointing to the notification hook runner (e.g., `["node", "/path/to/notify-hook.js"]`) [src/config/__tests__/generator-notify.test.ts:38-50]().
*   `model_reasoning_effort`: Configured to `"medium"` by default to balance thoroughness and response latency [src/config/__tests__/generator-notify.test.ts:52-74]().
*   `model`: Defaults to `DEFAULT_SETUP_MODEL` (`gpt-6-astra` or equivalent frontier model) [src/config/generator.ts:94-94](), [src/config/__tests__/generator-notify.test.ts:52-74]().
*   `developer_instructions`: Injects the `OMX_DEVELOPER_INSTRUCTIONS` text, establishing the binding relationship between Codex CLI and `AGENTS.md` [src/config/generator.ts:103-104]().

Sources: [src/config/generator.ts:87-105](), [src/config/__tests__/generator-notify.test.ts:38-101]()

### Features, MCP Servers, and TUI Sections

Below the root keys, generator functions ensure required feature flags, server blocks, and TUI preferences are synchronized:

*   **Features Table (`[features]`)**: Enables `hooks`, `goals`, and related runtime toggles [src/cli/__tests__/setup-install-mode.test.ts:70-74](), [src/cli/__tests__/uninstall.test.ts:99-104]().
*   **MCP Servers (`[mcp_servers.*]`)**: Registers first-party OMX MCP servers (`omx_state`, `omx_memory`, `omx_code_intel`, `omx_trace`, `omx_wiki`) using absolute node executable paths [src/config/__tests__/generator-idempotent.test.ts:153-180]().
*   **TUI Table (`[tui]`)**: Sets status line presets based on workspace `hud-config.json` preferences [src/cli/setup.ts:159-180](), [src/cli/__tests__/uninstall.test.ts:149-152]().

Sources: [src/config/generator.ts:1-73](), [src/config/__tests__/generator-idempotent.test.ts:153-180](), [src/cli/__tests__/uninstall.test.ts:92-157]()

---

## AGENTS.md: The Orchestration Brain

### Operating Contract and Structure

`AGENTS.md` is the primary workspace contract governing agent reasoning, autonomy bounds, and task execution [templates/AGENTS.md:8-14](). It uses XML-delimited guidance structures parsed by both the model and runtime components [templates/AGENTS.md:15-20]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["AGENTS.md Operating Principles"]
        NL2["Autonomy & Delegation Rules"]
    end

    subgraph "CodeEntitySpace"
        CE1["src/utils/agents-md.ts:upsertManagedAgentsBlock()"]
        CE2["src/cli/setup.ts:setup()"]
        CE3["src/config/generator.ts:OMX_DEVELOPER_INSTRUCTIONS"]
    end

    NL1 -.->|Injected into config| CE3
    NL2 -.->|Validated by parser| CE1
    CE1 -.->|Installed by| CE2
```

Title: "AGENTS.md Orchestration Contract to Generator Mapping"
Sources: [templates/AGENTS.md:1-47](), [src/utils/agents-md.ts:87-130](), [src/cli/setup.ts:124-130]()

### Key XML Sections and Directives

*   **Autonomy Directive**: Explicitly instructs the agent to execute tasks without waiting for permission on obvious next steps [templates/AGENTS.md:1-6]().
*   **Guidance Schema Contract**: Enforces strict tag markers (`<!-- OMX:RUNTIME:START -->`, `<!-- OMX:TEAM:WORKER:START -->`) to preserve overlay integrity during updates [templates/AGENTS.md:15-20]().
*   **Operating Principles**: Defines outcome-first communication style, auto-continue criteria, and safety boundaries [templates/AGENTS.md:22-47]().
*   **Delegation Rules**: Maps natural language workflows to explicit execution lanes (`$autopilot`, `$deep-interview`, `$ralplan`, `$team`, `$ultragoal`) [templates/AGENTS.md:56-71]().

Sources: [templates/AGENTS.md:1-71](), [src/utils/agents-md.ts:124-130]()

---

## Skills and Prompts

### Skills (`.codex/skills/`)

Skills provide specialized workflow capabilities invoked via keyword triggers (e.g., `/plan`, `/ralplan`, `/team`) [src/cli/__tests__/setup-refresh.test.ts:152-164](). Each skill resides in its own directory containing a `SKILL.md` file featuring YAML frontmatter [skills/omx-setup/SKILL.md:1-10]().

### Prompts (`.codex/prompts/`)

Prompts define role-specific instructions (such as `executor.md`, `explore.md`, `verifier.md`, and `qa-tester.md`) that operate under the overarching authority of `AGENTS.md` [templates/AGENTS.md:10-13]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["SKILL.md Keyword Triggers"]
        S2["prompts/*.md Role Guidance"]
    end

    subgraph "CodeEntitySpace"
        C1["src/cli/setup.ts:materializePackagedOmxPluginCache()"]
        C2["src/agents/native-config.ts:generateAgentToml()"]
        C3["src/cli/plugin-marketplace.ts:upsertLocalOmxPluginEnablement()"]
    end

    S1 -.->|Discovered by| C1
    S2 -.->|Compiled via| C2
    C1 -.->|Enabled by| C3
```

Title: "Skills and Prompts Natural Language Contract to Code Runtime"
Sources: [src/cli/setup.ts:106-156](), [src/agents/native-config.ts:106-106](), [src/cli/plugin-marketplace.ts:145-156]()

Sources: [src/cli/setup.ts:106-156](), [src/agents/native-config.ts:106-106](), [src/cli/plugin-marketplace.ts:145-156]()

---

## Setup, Idempotency, and Lifecycle Management

### Setup Execution and Refresh

The `omx setup` function coordinates the deployment of configuration files, native agent TOML descriptors, MCP registry entries, and skill caches [src/cli/setup.ts:1-209](). It runs idempotently, calculating checksums and tracking changes across categories (`prompts`, `skills`, `native_agents`, `agents_md`, and `config`) to print summary ledgers [src/cli/__tests__/setup-refresh.test.ts:85-108](). When existing user-modified files are detected, setup handles them securely via interactive prompts or sibling backup rotations [src/cli/__tests__/setup-agents-overwrite.test.ts:110-170]().

### Uninstall and Cleanup

The `omx uninstall` command safely rolls back configuration changes by stripping OMX blocks, restoring preserved top-level keys, cleaning up managed hook trust states, and removing setup-owned skills, prompts, and native agent configs from the target scope [src/cli/uninstall.ts:1-157]().

Sources: [src/cli/setup.ts:1-209](), [src/cli/__tests__/setup-refresh.test.ts:85-108](), [src/cli/uninstall.ts:1-157]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/qa/deep-interview-phase-1-validation.md](docs/qa/deep-interview-phase-1-validation.md)
- [src/cli/__tests__/detached-launch-diagnostics-3578.test.ts](src/cli/__tests__/detached-launch-diagnostics-3578.test.ts)
- [src/cli/__tests__/detached-leader-teardown.test.ts](src/cli/__tests__/detached-leader-teardown.test.ts)
- [src/cli/__tests__/error-handling-warnings.test.ts](src/cli/__tests__/error-handling-warnings.test.ts)
- [src/cli/__tests__/exec.test.ts](src/cli/__tests__/exec.test.ts)
- [src/cli/__tests__/index.test.ts](src/cli/__tests__/index.test.ts)
- [src/cli/__tests__/launch-fallback.test.ts](src/cli/__tests__/launch-fallback.test.ts)
- [src/cli/__tests__/windows-popup-loop-contract.test.ts](src/cli/__tests__/windows-popup-loop-contract.test.ts)
- [src/cli/index.ts](src/cli/index.ts)
- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)
- [src/team/__tests__/tmux-test-fixture.test.ts](src/team/__tests__/tmux-test-fixture.test.ts)
- [src/team/__tests__/tmux-test-fixture.ts](src/team/__tests__/tmux-test-fixture.ts)

</details>



## Purpose and Scope

This page provides an architectural overview of the oh-my-codex system. It explains the system's design philosophy, identifies the major architectural layers and components, and describes how oh-my-codex wraps and extends the OpenAI Codex CLI without forking it.

For detailed information on specific subsystems, see the child pages:
- **System Components**: Overview of major subsystems: CLI, team runtime, MCP servers, hooks, state management, and their relationships. For details, see [System Components](#3.1).
- **CLI and Launcher**: Deep dive into `omx` CLI entry points, command dispatch, argument normalization, and launch policies. For details, see [CLI and Launcher](#3.2).
- **Session Lifecycle**: Explain `preLaunch`, `runCodex`, and `postLaunch` phases, session state tracking, and cleanup procedures. For details, see [Session Lifecycle](#3.3).
- **Integration with Codex CLI**: How OMX wraps and enhances Codex CLI: model instructions injection, `config.toml` management, and environment setup. For details, see [Integration with Codex CLI](#3.4).

Sources: [package.json:3-4](), [src/cli/index.ts:24-54]()

---

## Design Philosophy

oh-my-codex is designed as a **non-invasive operational runtime** layered around the Codex CLI [package.json:3-4](). It does not fork or modify the Codex binary. Instead, it:

1.  **Extends via environment and configuration**: Uses Codex's configuration file (`config.toml`) and command-line arguments to inject functionality [src/cli/index.ts:129-131]().
2.  **Orchestrates via guidance documents**: Injects an `AGENTS.md` file that provides orchestration instructions to the language model [src/hooks/agents-overlay.ts:100-105]().
3.  **Monitors via post-turn hooks**: Uses Codex's `notify` hook to process agent turns and implement automation features like auto-nudge [src/cli/index.ts:190-192]().
4.  **Persists via state files**: Uses file-based state management to coordinate between the CLI, tmux workers, and MCP servers [src/mcp/state-paths.ts:67-70]().

This design allows oh-my-codex to add sophisticated multi-agent orchestration while remaining compatible with Codex CLI updates.

Sources: [package.json:3-4](), [src/cli/index.ts:129-131](), [src/hooks/agents-overlay.ts:100-105](), [src/cli/index.ts:190-192](), [src/mcp/state-paths.ts:67-70]()

---

## Architectural Layers

The system is organized into distinct planes, reflecting a separation between control flow, capability extension, state persistence, and reactive automation.

### System Architecture Diagram

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        CLI["omx CLI<br/>dist/cli/omx.js<br/>main()"]
    end
    
    subgraph Orchestration["Orchestration Layer"]
        Launch["Launch System<br/>src/cli/index.ts<br/>resolveCliInvocation()"]
        AgentsMD["AGENTS.md<br/>Operating Contract<br/>src/hooks/agents-overlay.ts"]
    end
    
    subgraph Execution["Execution Plane"]
        CodexCLI["Codex CLI<br/>Single Agent Mode<br/>spawnPlatformCommandSync"]
        TeamRuntime["Team Runtime<br/>src/team/runtime.ts<br/>startTeam()"]
        Sparkshell["Sparkshell<br/>src/cli/sparkshell.ts<br/>Native Helper"]
    end
    
    subgraph State["State Management Plane"]
        StatePaths["State Paths<br/>src/mcp/state-paths.ts<br/>getStateDir()"]
        SessionState["Session State<br/>src/hooks/session.ts<br/>readSessionState()"]
    end
    
    subgraph MCP["MCP Services Layer"]
        CodeIntel["Code Intel Server<br/>omx_code_intel"]
        Memory["Memory Server<br/>omx_memory"]
        Trace["Trace Server<br/>omx_trace"]
        SDK["MCP SDK<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph Integration["Integration & Extension Layer"]
        NotifyHook["Notify Hook<br/>src/cli/index.ts<br/>resolveNotifyHookScript()"]
        Tmux["Tmux Integration<br/>src/team/tmux-session.ts<br/>createTeamSession()"]
    end
    
    CLI -->|dispatch| Launch
    Launch -->|single mode| CodexCLI
    Launch -->|team mode| TeamRuntime
    
    AgentsMD -.->|guidance| CodexCLI
    
    Launch -->|resolve| StatePaths
    Launch -->|track| SessionState
    
    CodexCLI -->|tools| CodeIntel
    CodexCLI -->|persistence| Memory
    CodexCLI -->|observability| Trace
    
    CodeIntel & Memory & Trace -->|protocol| SDK
    
    TeamRuntime -->|coordinate| Tmux
    
    CodexCLI -->|hook events| NotifyHook
    NotifyHook -->|inject| Tmux
```
Sources: [src/cli/index.ts:24-54](), [src/team/runtime.ts:34-46](), [src/mcp/state-paths.ts:67-70](), [src/team/tmux-session.ts:43-56](), [src/cli/index.ts:130-132](), [package.json:97-98]()

### Plane 1: User Interface Layer
The `omx` CLI serves as the primary entry point [package.json:7-9](). It resolves commands via `resolveCliInvocation` and delegates to specialized handlers like `teamCommand`, `hudCommand`, or `autoresearchCommand` [src/cli/index.ts:24-54]().

Sources: [package.json:7-9](), [src/cli/index.ts:24-54]()

### Plane 2: Orchestration Layer
This layer prepares the "Operating Contract" for the LLM. It generates a session-specific `AGENTS.md` overlay using `generateOverlay()` that combines base templates with real-time project state [src/hooks/agents-overlay.ts:100-105]().

Sources: [src/hooks/agents-overlay.ts:100-105]()

### Plane 3: Execution Plane
OMX supports multiple execution modes:
- **Single Agent**: Standard Codex CLI wrapped with OMX enhancements.
- **Team Mode**: Parallel worker panes managed via `tmux` using `teamCommand()` and the `TeamRuntime` [src/cli/index.ts:28](), [src/team/runtime.ts:34-46]().
- **Native Helpers**: Rust-based components like `omx-sparkshell` for high-performance output summarization and `omx-explore-harness` for sandboxed read-only tasks [package.json:11-14](), [Cargo.lock:42-79]().

Sources: [src/cli/index.ts:28](), [src/team/runtime.ts:34-46](), [package.json:11-14](), [Cargo.lock:42-79]()

### Plane 4: State Management Plane
State is persisted in the `.omx/` directory [src/mcp/state-paths.ts:67-70](). This includes session metadata managed by `readSessionState` and mode-specific state files [src/cli/index.ts:107-111]().

Sources: [src/mcp/state-paths.ts:67-70](), [src/cli/index.ts:107-111]()

### Plane 5: MCP Services Layer
A suite of Model Context Protocol (MCP) servers provides tools for state manipulation and cross-agent coordination [package.json:97-98](). These servers include `omx_memory` for persistent project directives and `omx_code_intel` for LSP-like diagnostics [src/cli/index.ts:132]().

Sources: [package.json:97-98](), [src/cli/index.ts:132]()

### Plane 6: Integration & Extension Layer
The `notify-hook` system acts as a reactive controller, firing after agent turns to detect stalls, update heartbeats, and manage session lifecycle [src/cli/index.ts:190-192]().

Sources: [src/cli/index.ts:190-192]()

---

## Launch Request Flow

The following diagram traces a launch request from user input through Codex execution, mapping system names to code entities.

### Single-Agent Launch Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI["omx CLI<br/>src/cli/index.ts"]
    participant Launcher["Launcher Logic<br/>src/cli/index.ts"]
    participant Overlay["agents-overlay.ts<br/>generateOverlay()"]
    participant Codex["Codex CLI<br/>spawnPlatformCommandSync"]
    participant Hook["notify-hook.js<br/>resolveNotifyHookScript()"]

    User->>CLI: omx --xhigh --madmax
    CLI->>Launcher: resolveCliInvocation()
    
    Note over Launcher: Phase 1: Pre-Launch
    Launcher->>Launcher: normalizeCodexLaunchArgs()
    Launcher->>Overlay: generateOverlay()
    Launcher->>Launcher: writeSessionStart()
    
    Note over Launcher: Phase 2: Execution
    Launcher->>Codex: spawn(codex, ["-c", "model_instructions_file=..."])
    
    loop Turn Loop
        Codex->>Hook: notify-hook execution
        Hook->>Hook: Turn processing / auto-nudge
    end
    
    Codex-->>Launcher: Process Exit
    
    Note over Launcher: Phase 3: Post-Launch
    Launcher->>Launcher: writeSessionEnd()
    Launcher->>Overlay: removeSessionModelInstructionsFile()
```
Sources: [src/cli/index.ts:190-192](), [src/hooks/agents-overlay.ts:100-105](), [src/hooks/session.ts:107-111](), [src/cli/__tests__/index.test.ts:11-16]()

---

## Key System Components

| Component | Code Identifier | Responsibility |
| :--- | :--- | :--- |
| **CLI Entry** | `omx.js` | Main binary entry point [package.json:8](). |
| **Argument Normalizer** | `normalizeCodexLaunchArgs` | Maps flags like `--madmax` to Codex-native bypasses [src/cli/__tests__/index.test.ts:11-15](). |
| **Config Repair** | `repairConfigIfNeeded` | Ensures `config.toml` is healthy and contains OMX configurations [src/cli/index.ts:130](). |
| **Team Command** | `teamCommand` | Entry point for spawning parallel worker panes in tmux [src/cli/index.ts:28](). |
| **Native Runtime** | `omx-runtime-core` | Rust-based authority and dispatch primitives [Cargo.lock:66-72](). |

Sources: [package.json:8](), [src/cli/index.ts:130](), [src/cli/__tests__/index.test.ts:11-15](), [src/cli/index.ts:28](), [Cargo.lock:66-72]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/qa/deep-interview-phase-1-validation.md](docs/qa/deep-interview-phase-1-validation.md)
- [src/cli/__tests__/cleanup.test.ts](src/cli/__tests__/cleanup.test.ts)
- [src/cli/__tests__/detached-launch-diagnostics-3578.test.ts](src/cli/__tests__/detached-launch-diagnostics-3578.test.ts)
- [src/cli/__tests__/detached-leader-teardown.test.ts](src/cli/__tests__/detached-leader-teardown.test.ts)
- [src/cli/__tests__/error-handling-warnings.test.ts](src/cli/__tests__/error-handling-warnings.test.ts)
- [src/cli/__tests__/exec.test.ts](src/cli/__tests__/exec.test.ts)
- [src/cli/__tests__/index.test.ts](src/cli/__tests__/index.test.ts)
- [src/cli/__tests__/launch-fallback.test.ts](src/cli/__tests__/launch-fallback.test.ts)
- [src/cli/__tests__/windows-popup-loop-contract.test.ts](src/cli/__tests__/windows-popup-loop-contract.test.ts)
- [src/cli/cleanup.ts](src/cli/cleanup.ts)
- [src/cli/index.ts](src/cli/index.ts)
- [src/mcp/__tests__/bootstrap.test.ts](src/mcp/__tests__/bootstrap.test.ts)
- [src/mcp/__tests__/code-intel-server.test.ts](src/mcp/__tests__/code-intel-server.test.ts)
- [src/mcp/__tests__/memory-server.test.ts](src/mcp/__tests__/memory-server.test.ts)
- [src/mcp/__tests__/server-lifecycle.test.ts](src/mcp/__tests__/server-lifecycle.test.ts)
- [src/mcp/__tests__/trace-server.test.ts](src/mcp/__tests__/trace-server.test.ts)
- [src/mcp/bootstrap.ts](src/mcp/bootstrap.ts)
- [src/mcp/code-intel-server.ts](src/mcp/code-intel-server.ts)
- [src/mcp/lifecycle-telemetry.ts](src/mcp/lifecycle-telemetry.ts)
- [src/mcp/memory-server.ts](src/mcp/memory-server.ts)
- [src/mcp/trace-server.ts](src/mcp/trace-server.ts)
- [src/team/__tests__/runtime.test.ts](src/team/__tests__/runtime.test.ts)
- [src/team/__tests__/scaling.test.ts](src/team/__tests__/scaling.test.ts)
- [src/team/__tests__/state.test.ts](src/team/__tests__/state.test.ts)
- [src/team/__tests__/tmux-session.test.ts](src/team/__tests__/tmux-session.test.ts)
- [src/team/__tests__/tmux-test-fixture.test.ts](src/team/__tests__/tmux-test-fixture.test.ts)
- [src/team/__tests__/tmux-test-fixture.ts](src/team/__tests__/tmux-test-fixture.ts)
- [src/team/runtime.ts](src/team/runtime.ts)
- [src/team/scaling.ts](src/team/scaling.ts)
- [src/team/state.ts](src/team/state.ts)
- [src/team/state/tasks.ts](src/team/state/tasks.ts)
- [src/team/state/types.ts](src/team/state/types.ts)
- [src/team/tmux-session.ts](src/team/tmux-session.ts)

</details>



## Purpose and Scope

This page provides an overview of the major subsystems in `oh-my-codex` and their relationships. It serves as a component inventory and architectural map showing how the codebase is organized across entry points, execution engines, state management, MCP servers, hooks, and configuration systems.

For detailed information about specific subsystems, see:
- CLI behavior and command dispatch: [3.2]()
- Session lifecycle phases: [3.3]()
- Team mode architecture: [5.1]()
- Individual MCP server implementations: [6]()
- Hook system orchestration: [7.1]()
- State file organization: [8.1]()

---

## Component Inventory

`oh-my-codex` is structured as a layered orchestration system with six primary planes:

| Layer | Components | Primary Responsibility |
|-------|-----------|----------------------|
| **User Interface** | `src/cli/index.ts` | Single entry point for all CLI commands [src/cli/index.ts:1-55]() |
| **Orchestration** | `src/team/runtime.ts`, `src/team/model-contract.ts` | Team lifecycle, worker model resolution, and task dispatch [src/team/runtime.ts:37-128]() |
| **Execution** | `src/team/tmux-session.ts`, `src/cli/index.ts` | Single-agent, multi-agent (tmux), and pipeline execution modes [src/team/tmux-session.ts:43-56]() |
| **State Management** | `src/team/state.ts`, `src/mcp/state-paths.ts` | File-based persistence for session, mode, and team coordination [src/team/runtime.ts:129-159]() |
| **MCP Services** | `src/mcp/bootstrap.ts`, `src/mcp/code-intel-server.ts` | Capability augmentation via stdio-based MCP protocol [src/mcp/bootstrap.ts:6-14]() |
| **Integration** | `src/hooks/agents-overlay.ts`, `src/hooks/session.ts` | Post-turn processing, prompt injection, and session tracking [src/cli/index.ts:99-111]() |

Sources: [src/cli/index.ts:1-55](), [src/team/runtime.ts:37-159](), [src/team/tmux-session.ts:43-56](), [src/mcp/bootstrap.ts:6-14]()

---

## Entry Point and CLI Layer

The system entry point in `src/cli/index.ts` [src/cli/index.ts:1-5]() dispatches to all subsystems using a command-router pattern. It manages the global launch context via `rememberOmxLaunchContext` [src/cli/index.ts:169-169]() and handles signal processing for the CLI lifecycle.

Title: CLI Command Dispatch Code Entity Mapping
```mermaid
graph TB
    User["UserInvocation"] --> MainCLI["src/cli/index.ts"]
    MainCLI --> Subcommands["CommandDispatch"]
    Subcommands --> Setup["setup() src/cli/setup.js"]
    Subcommands --> Team["teamCommand src/cli/team.js"]
    Subcommands --> Ralph["ralphCommand src/cli/ralph.js"]
    Subcommands --> Ask["askCommand src/cli/ask.ts"]
    Subcommands --> Explore["exploreCommand src/cli/explore.js"]
    Subcommands --> Hud["hudCommand src/hud/index.js"]
    Subcommands --> McpServe["mcpServeCommand src/cli/mcp-serve.js"]
```
Sources: [src/cli/index.ts:12-55](), [src/cli/index.ts:169-169]()

### Command Dispatch

The CLI parses arguments and routes to specialized command handlers:

| Command | Handler/Source | Purpose |
|---------|-----------------|---------|
| `omx setup` | `src/cli/setup.js` | Install skills, prompts, and MCP servers [src/cli/index.ts:13-22]() |
| `omx team` | `src/cli/team.js` | Multi-worker orchestration with tmux [src/cli/index.ts:29-29]() |
| `omx ralph` | `src/cli/ralph.js` | Launch Codex with persistence mode [src/cli/index.ts:30-30]() |
| `omx ask` | `src/cli/ask.ts` | Direct model query/question interface [src/cli/index.ts:35-35]() |
| `omx explore` | `src/cli/explore.js` | Entry for Rust-backed shell sandbox [src/cli/index.ts:45-45]() |
| `omx sparkshell` | `src/cli/sparkshell.js` | Entry for Rust output summarizer [src/cli/index.ts:46-46]() |
| `omx mcp-serve` | `src/cli/mcp-serve.js` | Entry point for MCP server processes [src/cli/index.ts:55-55]() |

Sources: [src/cli/index.ts:12-55]()

---

## Execution Layer Components

The execution layer manages process lifecycle and environment injection for various modes. It is responsible for translating high-level intents into process-level commands.

Title: Team Runtime and Execution Plane Code Entity Mapping
```mermaid
graph TB
    subgraph "TeamRuntime [src/team/runtime.ts]"
        StartTeam["startTeam()"]
        ResumeTeam["resumeTeam()"]
    end
    subgraph "TmuxSession [src/team/tmux-session.ts]"
        CreateSession["createTeamSession()"]
        BuildSpec["buildWorkerProcessLaunchSpec()"]
    end
    subgraph "ModelContract [src/team/model-contract.ts]"
        ResolveArgs["resolveTeamWorkerLaunchArgs()"]
        ResolveEffort["resolveAgentReasoningEffort()"]
    end
    StartTeam --> CreateSession
    CreateSession --> BuildSpec
    StartTeam --> ResolveArgs
    ResolveArgs --> ResolveEffort
```
Sources: [src/team/runtime.ts:37-128](), [src/team/tmux-session.ts:17-32](), [src/team/model-contract.ts:145-153]()

### Argument and Model Resolution

- **Worker Resolution:** `resolveTeamWorkerLaunchArgs()` determines provider validity and reasoning effort inheritance [src/team/model-contract.ts:145-153]().
- **Model Defaults:** `TEAM_LOW_COMPLEXITY_DEFAULT_MODEL` provides a fallback for non-frontier tasks [src/team/runtime.ts:146-146]().
- **Launch Specs:** `buildWorkerProcessLaunchSpec()` creates the exact environment and command string for worker processes [src/team/tmux-session.ts:17-17]().

Sources: [src/team/runtime.ts:146-146](), [src/team/tmux-session.ts:17-17](), [src/team/model-contract.ts:145-153]()

---

## State Management Components

State management follows a file-based architecture with session scoping and atomic writes.

### Core State Pathing

The system resolves paths based on working directory and session ID:
- **Base State:** Root state is resolved via `resolveCanonicalTeamStateRoot()` [src/team/runtime.ts:154-154]().
- **State Path Resolution:** `getStatePath()` is used to find specific mode state files [src/team/runtime.ts:160-160]().
- **Atomic Operations:** `writeAtomic()` is used to prevent corruption during concurrent state updates [src/team/runtime.ts:89-89]().

Sources: [src/team/runtime.ts:89-89](), [src/team/runtime.ts:154-160]()

---

## MCP Services Layer

MCP servers provide capability augmentation through stdio-based tool registration. The bootstrapping layer manages the lifecycle and stdio streams of these services.

### Server Implementations

| Server | Key Functions / Classes | Purpose |
|--------|-------------------------|---------|
| **omx-state** | `getStateDir()` | Manages session-scoped mode state and ralph persistence [src/cli/index.ts:77-80]() |
| **omx-code-intel** | `runTscDiagnostics()` | Provides diagnostics via `tsc` [src/mcp/code-intel-server.ts:92-121]() |
| **omx-code-intel** | `extractSymbols()` | Extracts symbols using regex patterns [src/mcp/code-intel-server.ts:157-181]() |
| **omx-code-intel** | `buildAstGrepRunArgs()` | Generates arguments for `ast-grep` [src/mcp/code-intel-server.ts:213-240]() |

Sources: [src/mcp/code-intel-server.ts:92-240](), [src/cli/index.ts:77-80]()

---

## Integration and Extension Layer

### Hook System and Watchers

The system integrates with the environment via specialized scripts and hooks:
- **Agents Overlay:** `generateOverlay()` creates dynamic model instructions injected into Codex [src/cli/index.ts:130-135]().
- **Notification Hooks:** `resolveNotifyHookScript()` identifies the script used for post-turn processing [src/cli/index.ts:91-91]().
- **Watcher Scripts:** `resolveNotifyFallbackWatcherScript()` and `resolveHookDerivedWatcherScript()` provide background monitoring [src/cli/index.ts:89-90]().

### Team Coordination

The team system uses a mailbox and task system for coordination:
- **Task Management:** `teamCreateTask` and `teamClaimTask` manage work distribution [src/team/runtime.ts:58-65]().
- **Communication:** `teamWriteWorkerInbox` and `teamListMailbox` handle message passing [src/team/runtime.ts:57-70]().
- **Cleanup:** `cleanupOmxMcpProcesses` and `findLaunchSafeCleanupCandidates` ensure environment hygiene [src/cli/index.ts:40-41]().

Sources: [src/cli/index.ts:40-41](), [src/cli/index.ts:89-135](), [src/team/runtime.ts:57-70]()

---

# Page: CLI and Launcher

# CLI and Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/qa/deep-interview-phase-1-validation.md](docs/qa/deep-interview-phase-1-validation.md)
- [plugins/oh-my-codex/.mcp.json](plugins/oh-my-codex/.mcp.json)
- [src/cli/__tests__/detached-launch-diagnostics-3578.test.ts](src/cli/__tests__/detached-launch-diagnostics-3578.test.ts)
- [src/cli/__tests__/detached-leader-teardown.test.ts](src/cli/__tests__/detached-leader-teardown.test.ts)
- [src/cli/__tests__/error-handling-warnings.test.ts](src/cli/__tests__/error-handling-warnings.test.ts)
- [src/cli/__tests__/exec.test.ts](src/cli/__tests__/exec.test.ts)
- [src/cli/__tests__/index.test.ts](src/cli/__tests__/index.test.ts)
- [src/cli/__tests__/launch-fallback.test.ts](src/cli/__tests__/launch-fallback.test.ts)
- [src/cli/__tests__/mcp-serve.test.ts](src/cli/__tests__/mcp-serve.test.ts)
- [src/cli/__tests__/nested-help-routing.test.ts](src/cli/__tests__/nested-help-routing.test.ts)
- [src/cli/__tests__/windows-popup-loop-contract.test.ts](src/cli/__tests__/windows-popup-loop-contract.test.ts)
- [src/cli/index.ts](src/cli/index.ts)
- [src/cli/mcp-serve.ts](src/cli/mcp-serve.ts)
- [src/config/omx-first-party-mcp.ts](src/config/omx-first-party-mcp.ts)
- [src/team/__tests__/tmux-test-fixture.test.ts](src/team/__tests__/tmux-test-fixture.test.ts)
- [src/team/__tests__/tmux-test-fixture.ts](src/team/__tests__/tmux-test-fixture.ts)

</details>



This page documents the `omx` CLI entry points, command dispatch logic, nested help routing, argument normalization, and launch policies. It explains how the `omx` binary wraps the OpenAI Codex CLI to provide multi-agent orchestration, HUD integration, and environment-aware execution.

---

## Entry Point and Command Dispatch

The `omx` CLI is structured as a Node.js executable defined in the project's manifest [package.json:40-40](). The distribution entry point `dist/cli/omx.js` loads the orchestration engine implemented in `src/cli/index.ts` [src/cli/index.ts:1-4]().

When a user invokes the CLI, execution flows through the primary handler, which resolves the requested subcommand via `resolveCliInvocation()` [src/cli/__tests__/index.test.ts:20-20]() and dispatches control to the respective subsystem module.

Title: "omx Command Dispatch and Entity Mapping"
```mermaid
graph TB
    subgraph "Natural-Language-Space"
        Input1[""omx team status""]
        Input2[""omx setup""]
        Input3[""omx launch --high""]
        Input4[""omx ask claude 'query'""]
    end

    subgraph "Code-Entity-Space"
        Resolve[""resolveCliInvocation()""]
        Main[""main()""]
        
        subgraph "Command-Handlers"
            TeamCmd[""teamCommand() (src/cli/team.ts)""]
            SetupCmd[""setup() (src/cli/setup.ts)""]
            LaunchHud[""launchWithHud() (src/cli/index.ts)""]
            RalphCmd[""ralphCommand() (src/cli/ralph.ts)""]
            AskCmd[""askCommand() (src/cli/ask.ts)""]
            McpServeCmd[""mcpServeCommand() (src/cli/mcp-serve.ts)""]
        end
    end

    Input1 --> Main
    Input2 --> Main
    Input3 --> Main
    Input4 --> Main
    Main --> Resolve
    
    Resolve -->|"command: team"| TeamCmd
    Resolve -->|"command: setup"| SetupCmd
    Resolve -->|"command: launch"| LaunchHud
    Resolve -->|"command: ralph"| RalphCmd
    Resolve -->|"command: ask"| AskCmd
    Resolve -->|"command: mcp-serve"| McpServeCmd
```
Sources: [src/cli/index.ts:1-50](), [src/cli/__tests__/index.test.ts:20-20]()

---

## Nested Help Routing

To prevent subcommand help requests from leaking up to the root parser or displaying the global multi-agent banner, `omx` implements a nested help routing strategy. The `commandOwnsLocalHelp()` utility checks whether a command invocation specifies a local help flag (such as `--help` or `-h`) [src/cli/__tests__/index.test.ts:26-26]().

When matched, the CLI suppresses global initialization and invokes the targeted subcommand's local usage renderer [src/cli/__tests__/nested-help-routing.test.ts:25-54](). For instance, running `omx adapt --help` outputs the subsystem usage contract directly without initializing orchestration hooks [src/cli/__tests__/nested-help-routing.test.ts:27-27]().

Sources: [src/cli/__tests__/index.test.ts:26-26](), [src/cli/__tests__/nested-help-routing.test.ts:25-54]()

---

## Argument Normalization

Before spawning the underlying Codex CLI or worker processes, `omx` passes raw arguments through `normalizeCodexLaunchArgs()` [src/cli/__tests__/index.test.ts:13-13](). This function translates shorthand orchestration flags into the verbose configuration flags required by Codex and isolates or strips internal flags [src/cli/index.ts:811-1002]().

| OMX Flag | Internal Mapping / Action | Source |
| :--- | :--- | :--- |
| `--madmax` | Maps to `--dangerously-bypass-approvals-and-sandbox` | [src/cli/index.ts:830-832]() |
| `--high` | Injects `-c model_reasoning_effort="high"` | [src/cli/index.ts:844-847]() |
| `--xhigh` | Injects `-c model_reasoning_effort="xhigh"` | [src/cli/index.ts:849-852]() |
| `--spark` | Stripped from leader arguments (reserved for workers) | [src/cli/index.ts:859-861]() |
| `--worktree` | Stripped and handled by worktree isolation logic | [src/cli/index.ts:876-878]() |
| `--notify-temp`| Stripped and handled by notification bootstrap contracts | [src/cli/index.ts:887-889]() |
| `--tmux` | Stripped and handled by tmux launch policy resolution | [src/cli/index.ts:891-893]() |

Sources: [src/cli/index.ts:811-1002](), [src/cli/__tests__/index.test.ts:13-13]()

---

## Launch Policies and HUD Integration

The CLI relies on `resolveCodexLaunchPolicy()` to determine whether execution should occur directly in the terminal or inside a managed `tmux` session with Heads-Up Display (HUD) support [src/cli/__tests__/index.test.ts:27-27](). If tmux is available or explicitly requested, the launcher provisions a split pane and attaches a background sidecar to monitor agent telemetry [src/cli/index.ts:166-167]().

Title: "Launch Policy Decision Matrix and Runtime Entities"
```mermaid
graph TD
    Start[""omx launch""] --> IsTmux{""isTmuxAvailable()?""}
    
    IsTmux -- "No" --> Direct[""Direct Execution""]
    IsTmux -- "Yes" --> HudAttach[""HUD Auto-Attach & Spawn""]

    Direct --> SpawnCodex[""spawnPlatformCommandSync('codex')""]
    
    HudAttach --> Reconcile[""reconcileHudForPromptSubmit()""]
    Reconcile --> SplitPane[""tmux split-window (HUD)""]
    Reconcile --> RunLeader[""Spawn Codex Leader in Main Pane""]
    
    subgraph "Code-Entity-Space"
        direction LR
        isTmuxAvailable[""src/team/tmux-session.ts""]
        reconcileHud[""src/hud/reconcile.ts""]
        hudCommand[""src/hud/index.ts""]
        spawnPlatformCommandSync[""src/utils/platform-command.ts""]
    end
```
Sources: [src/cli/__tests__/index.test.ts:27-27](), [src/team/tmux-session.ts:166-167](), [src/hud/reconcile.ts:42-120]()

---

## Configuration and Scope Resolution

State directories and configuration files are located via scoped resolvers. `resolveCodexHomeForLaunch()` and `resolveCodexConfigPathForLaunch()` determine runtime paths using a prioritized hierarchy [src/cli/__tests__/index.test.ts:50-51]():

1. **Environment Variables**: Explicit overrides like `CODEX_HOME` take precedence [src/cli/codex-home.ts:32-34]().
2. **Project Local Scope**: If a project-local configuration exists (validated via persisted preferences), paths resolve to `<cwd>/.codex` [src/cli/codex-home.ts:40-50]().
3. **User Scope**: Falls back to the default user directory (`~/.codex`) [src/cli/codex-home.ts:52-52]().

Sources: [src/cli/codex-home.ts:31-57](), [src/cli/__tests__/index.test.ts:48-51]()

---

## Session Lifecycle and Hooks

Session execution is governed by discrete lifecycle boundaries managed by `establishLaunchSessionBinding()`, `writeSessionStart()`, and `closeLaunchSessionBindingOnce()` [src/cli/__tests__/launch-fallback.test.ts:12-17]().

* **Pre-Launch**: Validates config integrity via `repairConfigIfNeeded()` [src/cli/index.ts:710](), injects model instructions overlays from `AGENTS.md` [src/cli/index.ts:1263](), and initializes session metrics [src/cli/index.ts:1278]().
* **Execution**: Spawns the underlying Codex process alongside tmux HUD sidecar loops if applicable [src/cli/index.ts:1337-1347]().
* **Post-Launch**: Finalizes metrics, removes temporary instruction overlays, and performs cleanup checks [src/cli/index.ts:1410-1438]().

Sources: [src/cli/index.ts:710-1438](), [src/cli/__tests__/launch-fallback.test.ts:12-17]()

---

## Platform Command Normalization

To guarantee cross-platform reliability, particularly on Windows environments, `omx` abstracts binary resolution through platform command helpers [src/utils/platform-command.ts:154-228](). Windows executable calls are routed safely via `ComSpec` (`cmd.exe`) with `windowsHide: true` enabled to prevent unwanted terminal popup loops [src/cli/__tests__/windows-popup-loop-contract.test.ts:18-38](). Furthermore, the launcher prefers direct execution of Node-hosted scripts (such as bundled `codex.js` entry points) via `process.execPath` when available [src/utils/platform-command.ts:65-83]().

Sources: [src/utils/platform-command.ts:65-228](), [src/cli/__tests__/windows-popup-loop-contract.test.ts:18-38]()

---

## Specialized Entry Points

In addition to standard interactive sessions, the CLI exposes specialized subcommands for multi-agent workflows and server daemons:

* `omx team`: Orchestrates parallel multi-agent worker panes inside tmux [src/cli/index.ts:29-29]()
* `omx ralph` / `omx autopilot`: Activates tracked autonomous persistence and pipeline execution modes [src/cli/index.ts:30-32]()
* `omx ask`: Non-interactive single-turn agent prompt routing for external providers [src/cli/index.ts:35-35]()
* `omx mcp-serve`: Hosts Model Context Protocol (MCP) server endpoints via stdio communication [src/cli/index.ts:55-55]()
* `omx cleanup`: Reaps orphaned MCP daemon processes and stale `/tmp` artifacts [src/cli/index.ts:39-44]()

Sources: [src/cli/index.ts:25-59]()

---

# Page: Session Lifecycle

# Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/runtime/__tests__/run-loop.test.ts](src/runtime/__tests__/run-loop.test.ts)
- [src/runtime/__tests__/run-outcome.test.ts](src/runtime/__tests__/run-outcome.test.ts)
- [src/runtime/__tests__/run-state.test.ts](src/runtime/__tests__/run-state.test.ts)
- [src/runtime/run-loop.ts](src/runtime/run-loop.ts)
- [src/runtime/run-outcome.ts](src/runtime/run-outcome.ts)
- [src/runtime/run-state.ts](src/runtime/run-state.ts)
- [src/runtime/terminal-lifecycle.ts](src/runtime/terminal-lifecycle.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)

</details>



## Purpose and Scope

This page documents the complete lifecycle of an `omx` session, from the moment the CLI is invoked until Codex exits and cleanup completes. The session lifecycle is organized into distinct phases—**preLaunch**, **execution**, and **postLaunch**—each with specific responsibilities for state tracking, model instruction injection, session pointer/binding transactions, process identity verification, and fault-tolerance.

The lifecycle is managed across `src/cli/index.ts` and `src/hooks/session.ts` [src/hooks/session.ts:1-7](), where pointer writes are serialized by adjacent lock directories and become visible only after atomic renames.

---

## Three-Phase Architecture

Every `omx` session passes through mandatory phases. The execution phase blocks the CLI process until Codex exits, while preLaunch and postLaunch handle sidecar process orchestration, process identity recording, and state persistence.

The following diagram maps the high-level lifecycle phases to internal modules.

Title: Session Phase Mapping
```mermaid
graph TB
    Invocation["omx CLI Invocation"]
    
    subgraph Phase1["Phase 1: preLaunch"]
        SessionStart["writeSessionStart()"]
        MetricsReset["resetSessionMetrics()"]
        OverlayGen["generateOverlay()"]
        WriteInstruct["writeSessionModelInstructionsFile()"]
    end
    
    subgraph Phase2["Phase 2: Execution (Blocking)"]
        InjectArgs["Inject model_instructions_file"]
        LaunchStrategy{"Inside tmux?"}
        InTmux["Spawn HUD Pane + Run Codex"]
        Direct["Run Codex (Fallback)"]
        CodexRuns["Codex CLI Process"]
    end
    
    subgraph Phase3["Phase 3: postLaunch"]
        SessionEnd["writeSessionEnd()"]
        RemoveInstruct["removeSessionModelInstructionsFile()"]
        Cleanup["omx cleanup"]
    end
    
    Invocation --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    
    LaunchStrategy -->|Yes| InTmux
    LaunchStrategy -->|No| Direct
    InTmux --> CodexRuns
    Direct --> CodexRuns
```

**Sources:** [src/hooks/session.ts:1-7](), [src/hooks/__tests__/session.test.ts:36-36]()

---

## Session State, Pointer, and Process Identity

Each session tracks its identity, liveness, and process bindings to prevent state leakage from crashed or orphaned processes. The system serializes state in `.omx/state/session.json` [src/hooks/session.ts:72-95]() and coordinates pointer modifications using file locks.

### Session State Schema
The `SessionState` interface [src/hooks/session.ts:72-95]() tracks:
- `session_id`: Unique identifier for the run.
- `native_session_id`: ID assigned by the underlying Codex CLI.
- `started_at`: ISO timestamp of the launch.
- `cwd`: Working directory context.
- `pid`: Process ID of the `omx` launcher.
- `platform`: OS platform for process verification.
- `identity_schema_version`: Versioned process identity schema (`2`) [src/hooks/session.ts:87-88]().
- `process_identity`: Cross-platform `ProcessIdentity` containing birth timestamp strings and command-line hashes [src/hooks/session.ts:45-49](), [src/hooks/session.ts:89-90]().

### Session Pointer Transactions
Pointer writes use a transaction-owned lock directory (`lockPath`) and write to temporary files before issuing an atomic rename [src/hooks/session.ts:1-7](). Transaction states include context resolution, lock acquisition, temp writes, `fsync`, rename, and cleanup [src/hooks/session.ts:138-150]().

### Staleness and Process Identity
A session is verified for liveness by observing its process birth identity (`ProcessObservation`) [src/hooks/session.ts:51-57]() and classifying it [src/hooks/session.ts:59-64]() to confirm the PID has not been recycled by the operating system.

**Sources:** [src/hooks/session.ts:45-95](), [src/hooks/session.ts:138-150](), [src/hooks/__tests__/session.test.ts:36-36]()

---

## Phase 1: preLaunch

The preLaunch phase prepares the filesystem and session pointer bindings before agent execution begins.

1.  **Session Pointer Binding**: `establishLaunchSessionBinding` [src/hooks/__tests__/session.test.ts:14-14]() acquires locks and registers active state pointers.
2.  **Metrics Reset**: `resetSessionMetrics()` [src/hooks/__tests__/session.test.ts:30-30]() zeroes out session counters.
3.  **Instruction Injection**: Model instruction files are generated and bound via configuration properties.
4.  **Session Start Recording**: `writeSessionStart()` records the initial session metadata to disk [src/hooks/__tests__/session.test.ts:36-36]().

**Sources:** [src/hooks/__tests__/session.test.ts:13-36]()

---

## Phase 2: Execution (Blocking)

During execution, `omx` wraps the Codex CLI or manages parallel workers through the orchestration runtime. Mode states update iteratively via hooks like `notify-hook.ts` [src/scripts/notify-hook.ts:1-12]().

### Iteration and Mode Synchronization
Active sessions synchronize run state via `syncRunStateFromModeState` [src/runtime/run-state.ts:176-194](), updating iteration counters and phase transitions until a terminal outcome is reached (`finish`, `blocked_on_user`, `failed`, `cancelled`) [src/runtime/run-outcome.ts:1-6]().

**Sources:** [src/scripts/notify-hook.ts:1-12](), [src/runtime/run-state.ts:176-194](), [src/runtime/run-outcome.ts:1-6]()

---

## Phase 3: postLaunch and Cleanup

When the Codex process exits, `omx` enters finalization via `writeSessionEnd()` [src/hooks/__tests__/session.test.ts:33-33]() and `closeLaunchSessionBindingOnce` [src/hooks/__tests__/session.test.ts:13-13]().

### Cleanup and Finalization
Active session-scoped state and temporary model instruction files are cleared. Orphaned processes are scanned and terminated with grace periods.

**Sources:** [src/hooks/__tests__/session.test.ts:13-33]()

---

## Lifecycle Event Flow

The following sequence diagram bridges natural language concepts with code entities across session initialization, blocking execution, and post-launch cleanup.

Title: Session Lifecycle Sequence
```mermaid
sequenceDiagram
    participant CLI as "src/cli/index.ts"
    participant Sess as "src/hooks/session.ts"
    participant RunState as "src/runtime/run-state.ts"
    participant Hook as "src/scripts/notify-hook.ts"

    Note over CLI: User launches session
    CLI->>Sess: establishLaunchSessionBinding()
    CLI->>Sess: writeSessionStart()
    
    Note over CLI: Execution Phase (Blocking)
    CLI->>Codex: Run Codex CLI Process
    Codex->>Hook: Fire notify hook post-turn
    Hook->>RunState: syncRunStateFromModeState()
    
    Note over CLI: Codex Exits
    CLI->>Sess: closeLaunchSessionBindingOnce()
    CLI->>Sess: writeSessionEnd()
```

**Sources:** [src/hooks/session.ts:1-7](), [src/hooks/__tests__/session.test.ts:13-36](), [src/runtime/run-state.ts:176-194](), [src/scripts/notify-hook.ts:1-12]()

---

# Page: Integration with Codex CLI

# Integration with Codex CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/oh-my-codex/hooks/codex-native-hook.mjs](plugins/oh-my-codex/hooks/codex-native-hook.mjs)
- [plugins/oh-my-codex/hooks/hooks.json](plugins/oh-my-codex/hooks/hooks.json)
- [plugins/oh-my-codex/templates/AGENTS.md](plugins/oh-my-codex/templates/AGENTS.md)
- [src/catalog/__tests__/plugin-bundle-ssot.test.ts](src/catalog/__tests__/plugin-bundle-ssot.test.ts)
- [src/cli/__tests__/codex-plugin-layout.test.ts](src/cli/__tests__/codex-plugin-layout.test.ts)
- [src/cli/__tests__/doctor-state-root-binding.test.ts](src/cli/__tests__/doctor-state-root-binding.test.ts)
- [src/cli/__tests__/plugin-cache-stale-lock.test.ts](src/cli/__tests__/plugin-cache-stale-lock.test.ts)
- [src/cli/__tests__/plugin-cache-symlink-provenance-3552.test.ts](src/cli/__tests__/plugin-cache-symlink-provenance-3552.test.ts)
- [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts](src/cli/__tests__/plugin-launcher-provenance-3558.test.ts)
- [src/cli/__tests__/plugin-skill-contract-links.test.ts](src/cli/__tests__/plugin-skill-contract-links.test.ts)
- [src/cli/__tests__/setup-hooks-shared-ownership.test.ts](src/cli/__tests__/setup-hooks-shared-ownership.test.ts)
- [src/cli/codex-feature-probe.ts](src/cli/codex-feature-probe.ts)
- [src/cli/plugin-marketplace.ts](src/cli/plugin-marketplace.ts)
- [src/config/__tests__/codex-feature-flags.test.ts](src/config/__tests__/codex-feature-flags.test.ts)
- [src/config/__tests__/codex-hooks.test.ts](src/config/__tests__/codex-hooks.test.ts)
- [src/config/codex-feature-flags.ts](src/config/codex-feature-flags.ts)
- [src/config/codex-hooks.ts](src/config/codex-hooks.ts)
- [src/scripts/sync-plugin-mirror.ts](src/scripts/sync-plugin-mirror.ts)
- [src/verification/__tests__/publish-npm-manual-retired.test.ts](src/verification/__tests__/publish-npm-manual-retired.test.ts)

</details>



**Purpose:** This page documents how oh-my-codex (OMX) wraps and enhances Codex CLI without forking. It details the non-invasive integration strategy, model instructions injection, `config.toml` management, plugin bundle layout, feature probes, and environment setup.

**Scope:** This page focuses on the technical integration layer between `omx` and Codex CLI. For the session lifecycle, see [3.3 Session Lifecycle](). For multi-agent orchestration, see [4.1 AGENTS.md Schema]().

---

## Wrapping Strategy and Non-Invasive Design

oh-my-codex (OMX) wraps Codex CLI without forking or modifying the underlying Codex binary. The orchestration layer operates across preparation, configuration management, and post-turn execution hooks:

| Layer | Mechanism | Purpose |
|-------|-----------|---------|
| **Argument Layer** | Flag normalization | Translate OMX-specific command-line shortcuts (e.g., `--madmax`, `--high`) to native Codex equivalents [src/config/generator.ts:70-74](). |
| **Context Layer** | `developer_instructions` injection | Inject orchestration contracts (`AGENTS.md`) into the model's system prompt context [src/config/generator.ts:102-105](). |
| **Plugin Bundle Layer** | Marketplace and local cache | Package skills, native hooks, and MCP servers into an installable Codex plugin package structure [src/cli/plugin-marketplace.ts:49-97](). |
| **Lifecycle Layer** | Native hooks & `notify-hook` | Manage session states, tool validators, and post-turn automation via Codex's native event hooks [src/config/codex-hooks.ts:5-13](). |

Codex CLI remains the sole execution runtime for model queries and tool dispatch. OMX acts as an auxiliary control plane that prepares the environment, configures persistence, and routes plugin assets.

**Sources:** [src/cli/plugin-marketplace.ts:49-97](), [src/config/codex-hooks.ts:5-13](), [src/config/generator.ts:70-105]()

---

## Plugin Bundle Layout and Synchronization

OMX packages its orchestration assets into a first-party Codex plugin layout located under `plugins/oh-my-codex/`. This bundle is synchronized with canonical workspace roots via `syncPluginMirror` [src/scripts/sync-plugin-mirror.ts:19-29]() and materialized into Codex plugin caches via `materializePackagedOmxPluginCache` [src/cli/plugin-marketplace.ts:23]().

### Plugin Directory Architecture

```mermaid
graph TD
    subgraph "Natural Language Space: Plugin Workspace Bundle"
        CanonicalRoot["Workspace Root<br/>/plugins/oh-my-codex/"]
    end
    
    subgraph "Code Entity Space: File Layout and Sync Engine"
        PluginJson["plugins/oh-my-codex/.codex-plugin/plugin.json<br/>[src/cli/plugin-marketplace.ts:79]"]
        McpJson["plugins/oh-my-codex/.mcp.json<br/>[src/cli/plugin-marketplace.ts:180]"]
        HooksJson["plugins/oh-my-codex/hooks/hooks.json<br/>[src/scripts/sync-plugin-mirror.ts:183]"]
        HookLauncher["plugins/oh-my-codex/hooks/codex-native-hook.mjs<br/>[plugins/oh-my-codex/hooks/codex-native-hook.mjs:1-10]"]
        SkillsDir["plugins/oh-my-codex/skills/<br/>[src/scripts/sync-plugin-mirror.ts:178]"]
        TemplatesDir["plugins/oh-my-codex/templates/AGENTS.md<br/>[src/scripts/sync-plugin-mirror.ts:196]"]
    end
    
    CanonicalRoot --> PluginJson
    CanonicalRoot --> McpJson
    CanonicalRoot --> HooksJson
    CanonicalRoot --> HookLauncher
    CanonicalRoot --> SkillsDir
    CanonicalRoot --> TemplatesDir
```

**Sources:** [src/cli/plugin-marketplace.ts:79-183](), [src/scripts/sync-plugin-mirror.ts:178-196](), [plugins/oh-my-codex/hooks/codex-native-hook.mjs:1-10]()

---

## Configuration Management and `config.toml`

OMX manages the user and project-local `config.toml` of Codex CLI using generator utilities in `src/config/generator.ts` [src/config/generator.ts:14-15]().

### Automated Generation Sequence
1. **Top-Level Keys:** Emits global properties such as `notify`, `model_reasoning_effort`, and `developer_instructions` before any table headers [src/config/generator.ts:70-74]().
2. **Feature Flags:** Enables required Codex runtime capabilities (e.g., `hooks`, `plugin_hooks`, `goals`) [src/config/__tests__/plugin-launcher-provenance-3558.test.ts:42-46]().
3. **MCP Registration:** Registers first-party MCP servers (`omx_state`, `omx_memory`, `omx_code`, `omx_trace`, `omx_wiki`, `omx_team`) with explicit enablement states [src/config/omx-first-party-mcp.js:12-16]().

### Developer Instructions Injection
To ensure models adhere to the multi-agent contract, OMX injects a strengthened system prompt string into `developer_instructions` [src/config/generator.ts:102-103](). This instructs the model to treat `AGENTS.md` as its operating agreement and to invoke skill routing workflows accordingly.

**Sources:** [src/config/generator.ts:14-105](), [src/config/omx-first-party-mcp.js:12-16](), [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts:42-46]()

---

## Native Hook Dispatch and Routing

OMX hooks into Codex CLI lifecycle events (`SessionStart`, `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `PreCompact`, `PostCompact`, `Stop`) via registered command entries [src/config/codex-hooks.ts:5-13]().

### Hook Execution Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space: Codex Event Lifecycle"
        CodexEvent["Codex Lifecycle Event<br/>SessionStart / PreToolUse / Stop"]
    end
    
    subgraph "Code Entity Space: Hook Dispatcher & Routing"
        HooksJsonConfig["hooks.json<br/>[src/scripts/sync-plugin-mirror.ts:100]"]
        HookLauncherScript["codex-native-hook.mjs<br/>[plugins/oh-my-codex/hooks/codex-native-hook.mjs:1]"]
        PayloadParser["parseHookPayload()<br/>[plugins/oh-my-codex/hooks/codex-native-hook.mjs:136]"]
        RoutingResolver["resolveLaunchRoutingPath()<br/>[plugins/oh-my-codex/hooks/codex-native-hook.mjs:149]"]
    end
    
    CodexEvent --> HooksJsonConfig
    HooksJsonConfig --> HookLauncherScript
    HookLauncherScript --> PayloadParser
    PayloadParser --> RoutingResolver
```

On Windows systems, OMX generates platform-specific PowerShell shims (`omx-native-hook-windows-shim.ps1`) to bypass command-line quoting limitations while preserving execution integrity [src/config/codex-hooks.ts:171-174]().

**Sources:** [src/config/codex-hooks.ts:5-174](), [src/scripts/sync-plugin-mirror.ts:100-108](), [plugins/oh-my-codex/hooks/codex-native-hook.mjs:1-149]()

---

## Feature Probes and Environment Setup

Before launching or materializing bundles, OMX probes Codex CLI capabilities using feature check commands [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts:42-47]().

### Feature Probing and Verification
The `codex` binary is queried to confirm support for experimental and stable capabilities:
- `hooks`: Verifies native hook dispatch availability [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts:43]()
- `plugin_hooks`: Confirms plugin-scoped hook registration [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts:44]()
- `goals`: Validates goal workflow states [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts:45]()

If required features are absent or incompatible, the CLI reports diagnostics and hints at recovery strategies [src/cli/plugin-marketplace.ts:21]().

**Sources:** [src/cli/plugin-marketplace.ts:21](), [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts:42-47]()

---

# Page: Multi-Agent Orchestration

# Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/skills.html](docs/skills.html)
- [prompts/executor.md](prompts/executor.md)
- [prompts/explore-harness.md](prompts/explore-harness.md)
- [prompts/explore.md](prompts/explore.md)
- [prompts/qa-tester.md](prompts/qa-tester.md)
- [prompts/verifier.md](prompts/verifier.md)
- [src/catalog/__tests__/generator.test.ts](src/catalog/__tests__/generator.test.ts)
- [src/catalog/__tests__/schema.test.ts](src/catalog/__tests__/schema.test.ts)
- [src/catalog/generated/public-catalog.json](src/catalog/generated/public-catalog.json)
- [src/catalog/manifest.json](src/catalog/manifest.json)
- [src/catalog/schema.ts](src/catalog/schema.ts)
- [src/cli/__tests__/setup-skills-overwrite.test.ts](src/cli/__tests__/setup-skills-overwrite.test.ts)
- [src/hooks/__tests__/prompt-guidance-contract.test.ts](src/hooks/__tests__/prompt-guidance-contract.test.ts)
- [src/hooks/keyword-registry.ts](src/hooks/keyword-registry.ts)
- [templates/AGENTS.md](templates/AGENTS.md)
- [templates/catalog-manifest.json](templates/catalog-manifest.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the multi-agent orchestration subsystem in oh-my-codex (OMX). The orchestration layer coordinates specialized agent roles, workflow skills, execution pipelines, and planning gates atop Codex CLI. 

For full technical details, consult the child pages:
- [AGENTS.md Schema](#4.1) — Operating contract structure, XML sections, and authority model
- [Agent Catalog and Prompts](#4.2) — Role definitions in `prompts/` and posture-aware routing
- [Skills System](#4.3) — `skills/` directory structure, `SKILL.md` format, and lifecycle
- [Child Agent Protocol](#4.4) — Delegation rules, subagent tracking, and leader contracts
- [Keyword Detection and Skill Activation](#4.5) — Explicit/implicit triggers and triage heuristics
- [Pipeline Orchestration](#4.6) — Autopilot pipeline orchestrator and stage execution
- [Ralplan-First Gate](#4.7) — Underspecification detection and ralplan runtime/advisory mode
- [Workflow Modes: Ralph, Ultragoal, and Goal Workflows](#4.8) — Tracked workflow states and goal artifacts

---

## AGENTS.md Operating Contract

The `AGENTS.md` file defines the primary operating contract for all agents in the workspace, establishing authority boundaries, delegation rules, and runtime guarantees `[templates/AGENTS.md:10-13]()`. It uses structured XML tags and marker-bounded runtime overlays to enforce workspace policies without overwriting custom edits `[templates/AGENTS.md:15-20]()`.

For details on schema structure and parser rules, see [AGENTS.md Schema](#4.1).

Title: Natural Language Space to Code Entity Space: AGENTS.md Contract Routing
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserInstruction["User Instruction"]
        OperatingDirective["Autonomy Directive & Operating Principles"]
    end

    subgraph "Code_Entity_Space"
        AgentsContract["templates/AGENTS.md"]
        PromptTemplates["prompts/*.md"]
    end

    UserInstruction --> AgentsContract
    OperatingDirective --> AgentsContract
    AgentsContract -->|"governs"| PromptTemplates
```
Sources: [templates/AGENTS.md:1-14]()

---

## Agent Catalog and Prompts

Role prompts under `prompts/*.md` define narrow execution surfaces for specialized tasks `[templates/AGENTS.md:12]`. These roles operate subordinate to the top-level `AGENTS.md` contract `[templates/AGENTS.md:12-13]()`. The catalog records metadata for active roles such as `planner`, `architect`, `critic`, and `executor` `[src/catalog/manifest.json:206-276]()`.

For role definitions, prompt contracts, and native configurations, see [Agent Catalog and Prompts](#4.2).

---

## Skills System and Keyword Activation

Workflow skills located in `skills/` provide repeatable execution modes driven by `SKILL.md` configurations `[src/catalog/manifest.json:4-204]()`. The system parses user prompts for explicit tokens (e.g., `$ralplan`) and implicit phrases using regex matchers and priority sorting `[src/hooks/keyword-registry.ts:8-115]()`.

Title: Natural Language Space to Code Entity Space: Skill Keyword Dispatch
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt Text (e.g., '$ralplan')"]
        IntentMatch["Intent & Trigger Detection"]
    end

    subgraph "Code_Entity_Space"
        KeywordRegistry["src/hooks/keyword-registry.ts"]
        CatalogManifest["src/catalog/manifest.json"]
        SkillDir["skills/ralplan/SKILL.md"]
    end

    UserPrompt --> IntentMatch
    IntentMatch --> KeywordRegistry
    KeywordRegistry -->|"resolves token"| CatalogManifest
    CatalogManifest -->|"loads"| SkillDir
```
Sources: [src/hooks/keyword-registry.ts:8-115](), [src/catalog/manifest.json:74-80]()

For directory structure, SKILL.md rules, and sunset stubs, see [Skills System](#4.3). For triage heuristics and intent validation, see [Keyword Detection and Skill Activation](#4.5).

---

## Coordination Mechanisms and Delegation

Agents delegate subtasks under bounded execution rules defined in the coordination layer `[templates/AGENTS.md:56-70]()`. Leaders manage mode selection, state progression, and final verification, while native subagents or team workers handle parallelized implementation lanes `[templates/AGENTS.md:28-29]()`.

- **Child Agent Protocol**: Governs worker concurrency, subagent tracking, and bounded execution scopes. For details, see [Child Agent Protocol](#4.4).
- **Ralplan-First Gate**: Intercepts underspecified prompts and redirects vague tasks into deep-interview and consensus planning stages `[skills/ralplan/SKILL.md:37-78]()`. For details, see [Ralplan-First Gate](#4.7).
- **Pipeline Orchestration**: Manages sequential multi-stage execution flows and artifact passing. For details, see [Pipeline Orchestration](#4.6).
- **Workflow Modes**: Tracks state machine transitions across execution modes like Ralph, Ultragoal, and goal workflows `[src/catalog/manifest.json:13-74]()`. For details, see [Workflow Modes: Ralph, Ultragoal, and Goal Workflows](#4.8).

Sources: [templates/AGENTS.md:56-70](), [skills/ralplan/SKILL.md:37-78](), [src/catalog/manifest.json:13-74]()

---

# Page: AGENTS.md Schema

# AGENTS.md Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration-mainline-post-v0.4.4.md](docs/migration-mainline-post-v0.4.4.md)
- [prompts/executor.md](prompts/executor.md)
- [prompts/explore-harness.md](prompts/explore-harness.md)
- [prompts/explore.md](prompts/explore.md)
- [prompts/qa-tester.md](prompts/qa-tester.md)
- [prompts/verifier.md](prompts/verifier.md)
- [src/cli/__tests__/agents-init.test.ts](src/cli/__tests__/agents-init.test.ts)
- [src/cli/__tests__/setup-agents-overwrite.test.ts](src/cli/__tests__/setup-agents-overwrite.test.ts)
- [src/cli/agents-init.ts](src/cli/agents-init.ts)
- [src/hooks/__tests__/agents-overlay.test.ts](src/hooks/__tests__/agents-overlay.test.ts)
- [src/hooks/__tests__/codebase-map.test.ts](src/hooks/__tests__/codebase-map.test.ts)
- [src/hooks/__tests__/explore-routing.test.ts](src/hooks/__tests__/explore-routing.test.ts)
- [src/hooks/__tests__/explore-sparkshell-guidance-contract.test.ts](src/hooks/__tests__/explore-sparkshell-guidance-contract.test.ts)
- [src/hooks/__tests__/prompt-guidance-contract.test.ts](src/hooks/__tests__/prompt-guidance-contract.test.ts)
- [src/hooks/agents-overlay.ts](src/hooks/agents-overlay.ts)
- [src/hooks/codebase-map.ts](src/hooks/codebase-map.ts)
- [src/hooks/explore-routing.ts](src/hooks/explore-routing.ts)
- [src/utils/__tests__/agents-md.test.ts](src/utils/__tests__/agents-md.test.ts)
- [src/utils/agents-md.ts](src/utils/agents-md.ts)
- [templates/AGENTS.md](templates/AGENTS.md)

</details>



## Purpose and Scope

This document provides a technical breakdown of the `AGENTS.md` operating contract: its structural schema, XML-tagged sections, core principles, runtime overlay injection, and authority model. `AGENTS.md` serves as the top-level orchestration brain for **oh-my-codex (OMX)**, establishing execution contexts and behavioral guardrails that govern how the Codex CLI interacts with the workspace, specialized agents, and workflow skills `[templates/AGENTS.md:8-13]()`.

The schema is implemented as a durable template (`templates/AGENTS.md`) that is deployed into user or project scopes (`~/.codex/AGENTS.md` or `./AGENTS.md`), and dynamically enriched with runtime session data by the `src/hooks/agents-overlay.ts` orchestration layer before Codex CLI launches `[src/hooks/agents-overlay.ts:4-15]()`.

Sources: `[templates/AGENTS.md:8-13]()`, `[src/hooks/agents-overlay.ts:4-15]()`

---

## Authority Model and Schema Structure

`AGENTS.md` acts as the primary canonical operating contract for the workspace `[templates/AGENTS.md:11-12]()`. All specialized role prompts located under `prompts/*.md` (such as `prompts/executor.md` and `prompts/explore.md`) function as narrower execution surfaces that must follow the rules defined in `AGENTS.md` without overriding them `[templates/AGENTS.md:12-13]()`.

### Guidance Schema Contract
The file relies on formal schema markers and functional XML-tagged blocks `[templates/AGENTS.md:15-20]()`:

| Section Tag / Marker | Purpose | Code Reference |
| :--- | :--- | :--- |
| `<operating_principles>` | Core behavioral heuristics (e.g., outcome-first, auto-continue rules) | `[templates/AGENTS.md:22-47]()` |
| `<delegation_rules>` | Logic for selecting execution lanes (`$autopilot`, `$deep-interview`, `$ralplan`, `$team`, `$ultragoal`, solo) | `[templates/AGENTS.md:56-71]()` |
| `<guidance_schema_contract>` | Meta-documentation defining stable runtime markers | `[templates/AGENTS.md:15-20]()` |
| `<!-- OMX:RUNTIME:START -->` | Injects session-specific context (codebase map, active mode state, notepad) | `[src/hooks/agents-overlay.ts:42-45]()` |
| `<!-- USER:OMX:POLICY:START -->` | Preserves durable user-authored policy blocks during omx updates | `[src/utils/agents-md.ts:9-10]()` |

### Runtime Marker System
To maintain idempotency during session launch cycles, the overlay subsystem (`src/hooks/agents-overlay.ts`) uses comment-bounded markers to inject and strip dynamic data `[src/hooks/agents-overlay.ts:4-15]()`. 

Sources: `[templates/AGENTS.md:11-20]`, `[src/utils/agents-md.ts:6-14]`, `[src/hooks/agents-overlay.ts:4-47]()`

---

## Natural Language Space to Code Entity Space

The following diagram maps natural language directives and user prompt triggers in `AGENTS.md` and prompts to their corresponding code entities and helper functions across the OMX codebase.

Title: Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        NL1["Top-Level Operating Contract (AGENTS.md)"]
        NL2["Autonomy Directive & Auto-Continue"]
        NL3["Runtime Overlay Context Injection"]
        NL4["User Policy Preservation"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        CE1["templates/AGENTS.md"]
        CE2["src/utils/agents-md.ts::hasOmxAgentsContract()"]
        CE3["src/hooks/agents-overlay.ts::generateOverlay()"]
        CE4["src/utils/agents-md.ts::preserveUserOmxPolicyBlocks()"]
        CE5["src/hooks/agents-overlay.ts::withAgentsMdLock()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    CE3 --> CE5
```

Sources: `[templates/AGENTS.md:1-13]`, `[src/utils/agents-md.ts:35-85]`, `[src/hooks/agents-overlay.ts:106-116]()`

---

## Core Principles and Execution Protocols

### Operating Principles
The `<operating_principles>` block establishes outcome-first execution heuristics, prioritizing direct code modification over delegation unless delegation materially improves speed, quality, or correctness `[templates/AGENTS.md:22-28]()`. The file begins with an **Autonomy Directive** instructing autonomous agents to execute tasks to completion without stopping to ask permission on obvious or reversible next steps `[templates/AGENTS.md:1-6]()`.

Title: Task Execution and Autonomy Control Flow

```mermaid
graph TD
    Start["User Task Received"] --> Principles["Read <operating_principles>"]
    Principles --> CheckRisk{"Is Action Destructive or Irreversible?"}
    
    CheckRisk -- "Yes" --> AskUser["Ask User via omx question / CLI"]
    CheckRisk -- "No" --> CheckScope{"Can Scope Be Solved Directly?"}
    
    CheckScope -- "Yes" --> DirectExec["Execute via Direct Edits & MCP Tools"]
    CheckScope -- "No" --> SelectLane["Select Lane via <delegation_rules>"]
    
    SelectLane --> RunSub["Invoke Subagent or Team Mode"]
    DirectExec --> Verify["Verify with Diagnostics & Tests"]
    RunSub --> Verify
    Verify --> Report["Generate Evidence-Dense Report"]
```

Sources: `[templates/AGENTS.md:1-47]`, `[prompts/executor.md:10-31]()`

### Working Agreements
Agents operate under strict working agreements:
- Write cleanup plans and lock behavior with regression tests prior to refactoring when coverage is absent `[templates/AGENTS.md:49-50]()`.
- Keep diffs small, reviewable, and reversible `[templates/AGENTS.md:52]()`.
- Verify changes with linting, typechecking, and test execution `[templates/AGENTS.md:53]()`.

Sources: `[templates/AGENTS.md:49-54]`, `[prompts/executor.md:10-23]()`

---

## Runtime Overlays and Concurrency Locking

Dynamic injection of runtime context into `AGENTS.md` is managed by `src/hooks/agents-overlay.ts` `[src/hooks/agents-overlay.ts:4-15]()`. Because multiple background hooks or workers might interact with the workspace simultaneously, the overlay module implements strict directory-based file locking `[src/hooks/agents-overlay.ts:50-116]()`.

### Locking Implementation
- `lockPath(cwd)`: Resolves to `.omx/state/agents-md.lock` `[src/hooks/agents-overlay.ts:50-52]()`.
- `acquireLock(cwd, timeoutMs)`: Uses atomic `mkdir` operations with stale PID checks (`owner.json`) to safely reclaim abandoned locks if a process crashed `[src/hooks/agents-overlay.ts:54-96]()`.
- `withAgentsMdLock(cwd, fn)`: Wraps asynchronous read-modify-write cycles on `AGENTS.md` to prevent race conditions `[src/hooks/agents-overlay.ts:106-116]()`.

Title: Instruction Composition and Overlay Seam

```mermaid
graph LR
    subgraph "PromptSources" ["Prompt Source Files"]
        AGENTS["templates/AGENTS.md"]
        Roles["prompts/*.md"]
    end

    subgraph "OrchestrationPlane" ["OMX Orchestration Engine"]
        Overlay["src/hooks/agents-overlay.ts"]
        CodebaseMap["src/hooks/codebase-map.ts"]
        AgentsUtils["src/utils/agents-md.ts"]
    end

    subgraph "RuntimeExecution" ["Resolved Codex CLI Context"]
        FinalPrompt["Injected System Prompt"]
    end

    AGENTS --> Overlay
    Roles --> Overlay
    CodebaseMap --> Overlay
    Overlay --> AgentsUtils
    AgentsUtils --> FinalPrompt
```

Sources: `[src/hooks/agents-overlay.ts:4-116]`, `[src/hooks/codebase-map.ts:1-251]`, `[src/utils/agents-md.ts:1-144]()`

---

## State Management and Guidance Validation

Workspace setup and validation of `AGENTS.md` are governed by helper utilities in `src/utils/agents-md.ts` and tested via `src/utils/__tests__/agents-md.test.ts` `[src/utils/agents-md.ts:1-144]()`, `[src/utils/__tests__/agents-md.test.ts:1-189]()`.

### Key Functions in `src/utils/agents-md.ts`
- `isOmxGeneratedAgentsMd(content)`: Inspects content for the `OMX_GENERATED_AGENTS_MARKER` (`<!-- omx:generated:agents-md -->`) `[src/utils/agents-md.ts:6-23]`.
- `hasOmxAgentsContract(content)`: Verifies whether required semantic text and structural markers exist `[src/utils/agents-md.ts:35-53]`.
- `upsertManagedAgentsBlock(existing, managed)`: Safely updates managed sections while preserving surrounding user content `[src/utils/agents-md.ts:86-116]`.
- `preserveUserOmxPolicyBlocks(existing, next)`: Extracts user-owned policy blocks (`<!-- USER:OMX:POLICY:START -->` to `<!-- USER:OMX:POLICY:END -->`) and re-appends them during template regeneration `[src/utils/agents-md.ts:55-85]()`.

Sources: `[src/utils/agents-md.ts:1-145]`, `[src/utils/__tests__/agents-md.test.ts:1-189]()`

---

# Page: Agent Catalog and Prompts

# Agent Catalog and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guidance-schema.md](docs/guidance-schema.md)
- [docs/prompt-guidance-contract.md](docs/prompt-guidance-contract.md)
- [docs/prompt-guidance-fragments/leader-specialist-routing.md](docs/prompt-guidance-fragments/leader-specialist-routing.md)
- [docs/prompt-migration-changelog.md](docs/prompt-migration-changelog.md)
- [docs/qa/research-specialist-eval-surface-2026-04-18.md](docs/qa/research-specialist-eval-surface-2026-04-18.md)
- [docs/skills.html](docs/skills.html)
- [plugins/oh-my-codex/skills/code-review/SKILL.md](plugins/oh-my-codex/skills/code-review/SKILL.md)
- [plugins/oh-my-codex/skills/team/SKILL.md](plugins/oh-my-codex/skills/team/SKILL.md)
- [plugins/oh-my-codex/skills/ultraqa/SKILL.md](plugins/oh-my-codex/skills/ultraqa/SKILL.md)
- [prompts/api-reviewer.md](prompts/api-reviewer.md)
- [prompts/architect.md](prompts/architect.md)
- [prompts/build-fixer.md](prompts/build-fixer.md)
- [prompts/code-reviewer.md](prompts/code-reviewer.md)
- [prompts/performance-reviewer.md](prompts/performance-reviewer.md)
- [prompts/quality-reviewer.md](prompts/quality-reviewer.md)
- [prompts/quality-strategist.md](prompts/quality-strategist.md)
- [prompts/researcher.md](prompts/researcher.md)
- [prompts/test-engineer.md](prompts/test-engineer.md)
- [skills/code-review/SKILL.md](skills/code-review/SKILL.md)
- [skills/ultraqa/SKILL.md](skills/ultraqa/SKILL.md)
- [skills/ultrawork/SKILL.md](skills/ultrawork/SKILL.md)
- [src/catalog/__tests__/generator.test.ts](src/catalog/__tests__/generator.test.ts)
- [src/catalog/__tests__/schema.test.ts](src/catalog/__tests__/schema.test.ts)
- [src/catalog/generated/public-catalog.json](src/catalog/generated/public-catalog.json)
- [src/catalog/manifest.json](src/catalog/manifest.json)
- [src/catalog/schema.ts](src/catalog/schema.ts)
- [src/cli/__tests__/setup-skills-overwrite.test.ts](src/cli/__tests__/setup-skills-overwrite.test.ts)
- [src/hooks/__tests__/analyze-routing-contract.test.ts](src/hooks/__tests__/analyze-routing-contract.test.ts)
- [src/hooks/__tests__/code-review-skill-contract.test.ts](src/hooks/__tests__/code-review-skill-contract.test.ts)
- [src/hooks/__tests__/debugger-log-recency-contract.test.ts](src/hooks/__tests__/debugger-log-recency-contract.test.ts)
- [src/hooks/__tests__/prompt-guidance-catalog.test.ts](src/hooks/__tests__/prompt-guidance-catalog.test.ts)
- [src/hooks/__tests__/prompt-guidance-fragments.test.ts](src/hooks/__tests__/prompt-guidance-fragments.test.ts)
- [src/hooks/__tests__/prompt-guidance-scenarios.test.ts](src/hooks/__tests__/prompt-guidance-scenarios.test.ts)
- [src/hooks/__tests__/prompt-guidance-wave-two.test.ts](src/hooks/__tests__/prompt-guidance-wave-two.test.ts)
- [src/hooks/__tests__/prompt-orchestration-boundary.test.ts](src/hooks/__tests__/prompt-orchestration-boundary.test.ts)
- [src/hooks/__tests__/prompt-team-routing.test.ts](src/hooks/__tests__/prompt-team-routing.test.ts)
- [src/hooks/__tests__/skill-guidance-contract.test.ts](src/hooks/__tests__/skill-guidance-contract.test.ts)
- [src/hooks/keyword-registry.ts](src/hooks/keyword-registry.ts)
- [src/hooks/prompt-guidance-contract.ts](src/hooks/prompt-guidance-contract.ts)
- [src/team/__tests__/followup-planner.test.ts](src/team/__tests__/followup-planner.test.ts)
- [src/team/__tests__/role-router.test.ts](src/team/__tests__/role-router.test.ts)
- [src/team/followup-planner.ts](src/team/followup-planner.ts)
- [src/team/role-router.ts](src/team/role-router.ts)
- [templates/catalog-manifest.json](templates/catalog-manifest.json)

</details>



This page documents the agent catalog and prompt system in oh-my-codex. It covers the `AgentDefinition` schema, the centralized catalog manifest, posture-aware routing, GPT-5.6 prompt guidance contracts, exact-model mini adaptation seams, and the generation of native agent configurations for the Codex CLI.

---

## Agent Catalog Architecture

The agent catalog is a multi-layered system that maps high-level role definitions to specific model configurations, reasoning efforts, and prompt instructions.

### Core Components

1.  **Agent Definitions (`src/agents/definitions.ts`):** The source of truth for all agent metadata, including posture, model class, and tool access patterns [src/agents/definitions.ts:7-28]().
2.  **Catalog Manifest (`src/catalog/manifest.json` and `templates/catalog-manifest.json`):** Versioned registries of all available agents and skills, categorized by status (active, merged, alias, internal) [src/catalog/manifest.json:1-4](), [templates/catalog-manifest.json:1-4]().
3.  **Generated Public Catalog (`src/catalog/generated/public-catalog.json`):** A compiled artifact used at runtime to resolve canonical names and count active entities [src/catalog/generated/public-catalog.json:1-9]().
4.  **Native Config Generator (`src/agents/native-config.ts`):** Logic to transform TypeScript definitions and Markdown prompts into standalone TOML files compatible with the Codex CLI [src/agents/native-config.ts:1-4]().

### Data Flow: Definition to Execution

Title: Agent Configuration Pipeline
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        Def["AGENT_DEFINITIONS<br/>(definitions.ts)"]
        Manifest["manifest.json<br/>(catalog registry)"]
        PromptFile["prompts/*.md<br/>(Markdown content)"]
    end

    subgraph "Logic_&_Transformation"
        Gen["generateAgentToml<br/>(native-config.ts)"]
        Resolve["resolveAgentModel<br/>(native-config.ts)"]
        Install["installNativeAgentConfigs<br/>(native-config.ts)"]
    end

    subgraph "Native_Configuration_Space"
        TOML["~/.codex/agents/*.toml<br/>(Native Codex Agent)"]
    end

    Def --> Gen
    Manifest --> Install
    PromptFile --> Gen
    Resolve --> Gen
    Gen --> Install
    Install --> TOML
```
Sources: [src/agents/definitions.ts:52-117](), [src/agents/native-config.ts:9-12](), [src/agents/native-config.ts:173-200](), [src/catalog/manifest.json:4-10]()

---

## Agent Role Definitions

Every agent in the system is governed by an `AgentDefinition` specifying operational constraints.

| Property | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique identifier for the agent [src/agents/definitions.ts:8](). |
| `reasoningEffort` | `low\|medium\|high` | Default compute allocation for reasoning models [src/agents/definitions.ts:10](). |
| `exactModel` | `string` | Optional pin for specific roles like `planner` [src/agents/definitions.ts:12](). |
| `posture` | `frontier-orchestrator\|deep-worker\|fast-lane` | Behavioral bias and decision-making style [src/agents/definitions.ts:13](). |
| `modelClass` | `frontier\|standard\|fast` | Tier of LLM required [src/agents/definitions.ts:14](). |
| `routingRole` | `leader\|specialist\|executor` | Role within a multi-agent team [src/agents/definitions.ts:15](). |
| `tools` | `read-only\|analysis\|execution\|data` | Permitted tool interaction pattern [src/agents/definitions.ts:17](). |

Sources: [src/agents/definitions.ts:7-28]()

### Key Active Agents

| Name | Category | Posture | Model Class | Reasoning |
| :--- | :--- | :--- | :--- | :--- |
| `explore` | build | `fast-lane` | `fast` | `low` |
| `planner` | build | `frontier-orchestrator` | `frontier` | `high` (pinned mini) |
| `executor` | build | `deep-worker` | `standard` | `medium` |
| `architect` | build | `frontier-orchestrator` | `frontier` | `high` (pinned mini) |
| `debugger` | build | `deep-worker` | `standard` | `high` |
| `code-reviewer` | review | `frontier-orchestrator` | `frontier` | `high` |

Sources: [src/agents/definitions.ts:54-179](), [src/catalog/manifest.json:206-276]()

---

## Prompt Structure and Identity

Prompts are stored as Markdown files in the `prompts/` directory. They utilize XML-style tags to define boundaries, constraints, and success criteria.

### GPT-5.6 Prompt Guidance Contract
Prompt surfaces align with OpenAI's official GPT-5.6 prompt guidance while preserving OMX product contracts [docs/prompt-guidance-contract.md:1-16](). Key behavioral patterns enforced across prompts (`prompts/*.md`) and templates (`templates/AGENTS.md`) include:
- Outcome-first, success-criteria-led structure [docs/prompt-guidance-contract.md:69-73]().
- Concise collaboration style with preambles for multi-step work [docs/prompt-guidance-contract.md:88-91]().
- Automatic follow-through on low-risk, reversible next steps [docs/prompt-guidance-contract.md:100-103]().
- Evidence-backed validation and explicit stop rules [docs/prompt-guidance-contract.md:32]().

### Exact Model Mini Adaptation Seam
A narrow instruction-composition seam targets subagents/workers whose final resolved model string matches `gpt-5.6-terra` exactly [docs/prompt-guidance-contract.md:38-48](). Inner role-instruction composition helpers in `src/agents/native-config.ts` manage model-gated prompt adaptation separately from outer AGENTS/runtime wrapping in `src/team/worker-bootstrap.ts` [docs/prompt-guidance-contract.md:44-58]().

### Native Subagent Leaf Guard
To prevent recursive agent spawning loops, leaf roles (those without `nativeSubagentDelegation: 'allowed'`) are injected with a `NATIVE_SUBAGENT_LEAF_GUARD` [src/agents/native-config.ts:106-113](). This instructs the agent to use local tools and report missing coverage upward [src/agents/definitions.ts:19-24]().

Title: Natural Language Space to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A_Identity["Identity: Strategic Architecture Advisor"]
        A_Rules["Rules: Never write files, cite evidence"]
        R_Identity["Identity: Technical Researcher"]
        R_Rules["Rules: Docs-first, Source URLs mandatory"]
    end

    subgraph "Code_Entity_Space"
        A_File["prompts/architect.md"]
        R_File["prompts/researcher.md"]
        A_Def["AGENT_DEFINITIONS.architect"]
        R_Def["AGENT_DEFINITIONS.researcher"]
    end

    A_Identity --> A_File
    A_Rules --> A_File
    R_Identity --> R_File
    R_Rules --> R_File
    A_File -- "linked via name" --> A_Def
    R_File -- "linked via name" --> R_Def
```
Sources: [src/agents/definitions.ts:85-95](), [src/agents/native-config.ts:24-25](), [src/agents/native-config.ts:106-113](), [docs/prompt-guidance-contract.md:13-26]()

---

## Posture-Aware Routing

Postures are injected into every agent prompt as an overlay to ensure consistent execution behavior:

*   **`frontier-orchestrator`**: Prioritizes intent classification, delegation, and challenging flawed assumptions before execution [src/agents/native-config.ts:28-38]().
*   **`deep-worker`**: Biased toward direct execution, end-to-end completion, strict verification, and diagnostics [src/agents/native-config.ts:40-50]().
*   **`fast-lane`**: Optimized for triage, search, lightweight synthesis, and escalating complex tasks [src/agents/native-config.ts:51-61]().

### Model Class Overlays
`MODEL_CLASS_OVERLAYS` are injected to establish tier-specific behaviors (e.g., `fast` models prioritize quick search over prolonged reasoning chains) [src/agents/native-config.ts:64-92]().

Sources: [src/agents/native-config.ts:28-92]()

---

## Model Resolution Hierarchy

Title: Model Resolution Hierarchy
```mermaid
graph TD
    subgraph "Resolution_Hierarchy"
        Input["Agent modelClass"]
        Config["config.toml<br/>(getRootModelName)"]
        Env["Environment Variables<br/>(OMX_DEFAULT_STANDARD_MODEL)"]
        Defaults["Hardcoded Defaults<br/>(getMainDefaultModel)"]
    end

    Input -- "frontier" --> R1["resolveFrontierModel"]
    Input -- "standard" --> R2["resolveStandardModel"]
    Input -- "fast" --> R3["getSparkDefaultModel"]

    R1 --> Config
    R1 --> Defaults
    R2 --> Env
    R2 --> Defaults
```
Sources: [src/agents/native-config.ts:154-171](), [src/agents/native-config.ts:173-200](), [src/agents/__tests__/native-config.test.ts:137-169]()

---

## Native Agent Configuration Generation

The `generateAgentToml` function produces final configuration payloads for the Codex CLI.

### Process
1.  **Frontmatter Stripping**: Removes YAML metadata headers from `.md` prompt source files [src/agents/__tests__/native-config.test.ts:78-90]().
2.  **Instruction Composition**: Combines base instructions with `POSTURE_OVERLAYS`, `MODEL_CLASS_OVERLAYS`, and exact-model wrappers [src/agents/native-config.ts:94-113]().
3.  **Reasoning Effort Mapping**: Maps definitions to TOML keys, respecting per-agent overrides in `.omx-config.json` [src/agents/__tests__/native-config.test.ts:109-134]().
4.  **TOML Formatting**: Wraps instructions in triple quotes and escapes internal strings to prevent parser errors [src/agents/__tests__/native-config.test.ts:101-107]().

Sources: [src/agents/native-config.ts:211-250](), [src/agents/__tests__/native-config.test.ts:78-134]()

---

## Catalog Management and Validation

The catalog is managed via `src/catalog/manifest.json`, tracking entity lifecycles:

*   **Status: `active`**: Fully supported and recommended [src/catalog/manifest.json:8-10]().
*   **Status: `deprecated`**: Older surfaces retained as sunset stubs [src/catalog/manifest.json:13-18]().
*   **Status: `alias` / `merged`**: Shortcut mappings resolving to canonical targets [src/catalog/manifest.json:119-124]().
*   **Status: `internal`**: System-only components (e.g., `worker`) not intended for direct invocation [src/cli/__tests__/setup-skills-overwrite.test.ts:110-111]().

The setup and refresh mechanisms ensure only active or internal catalog skills are installed, purging stale directories [src/cli/__tests__/setup-skills-overwrite.test.ts:100-162]().

Sources: [src/catalog/manifest.json:1-244](), [src/cli/__tests__/setup-skills-overwrite.test.ts:100-162]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/skills.html](docs/skills.html)
- [plugins/oh-my-codex/skills/ai-slop-cleaner/SKILL.md](plugins/oh-my-codex/skills/ai-slop-cleaner/SKILL.md)
- [plugins/oh-my-codex/skills/analyze/SKILL.md](plugins/oh-my-codex/skills/analyze/SKILL.md)
- [plugins/oh-my-codex/skills/design/SKILL.md](plugins/oh-my-codex/skills/design/SKILL.md)
- [plugins/oh-my-codex/skills/doctor/SKILL.md](plugins/oh-my-codex/skills/doctor/SKILL.md)
- [plugins/oh-my-codex/skills/skill/SKILL.md](plugins/oh-my-codex/skills/skill/SKILL.md)
- [plugins/oh-my-codex/skills/visual-ralph/SKILL.md](plugins/oh-my-codex/skills/visual-ralph/SKILL.md)
- [skills/ai-slop-cleaner/SKILL.md](skills/ai-slop-cleaner/SKILL.md)
- [skills/design/SKILL.md](skills/design/SKILL.md)
- [skills/doctor/SKILL.md](skills/doctor/SKILL.md)
- [skills/skill/SKILL.md](skills/skill/SKILL.md)
- [skills/visual-ralph/SKILL.md](skills/visual-ralph/SKILL.md)
- [src/catalog/__tests__/generator.test.ts](src/catalog/__tests__/generator.test.ts)
- [src/catalog/__tests__/schema.test.ts](src/catalog/__tests__/schema.test.ts)
- [src/catalog/generated/public-catalog.json](src/catalog/generated/public-catalog.json)
- [src/catalog/manifest.json](src/catalog/manifest.json)
- [src/catalog/schema.ts](src/catalog/schema.ts)
- [src/cli/__tests__/ralph-deslop-contract.test.ts](src/cli/__tests__/ralph-deslop-contract.test.ts)
- [src/cli/__tests__/ralph-prd-deep-interview.test.ts](src/cli/__tests__/ralph-prd-deep-interview.test.ts)
- [src/cli/__tests__/setup-skills-overwrite.test.ts](src/cli/__tests__/setup-skills-overwrite.test.ts)
- [src/hooks/__tests__/anti-slop-workflow.test.ts](src/hooks/__tests__/anti-slop-workflow.test.ts)
- [src/hooks/__tests__/design-skill.test.ts](src/hooks/__tests__/design-skill.test.ts)
- [src/hooks/__tests__/skill-catalog-hygiene.test.ts](src/hooks/__tests__/skill-catalog-hygiene.test.ts)
- [src/hooks/__tests__/visual-ralph-skill.test.ts](src/hooks/__tests__/visual-ralph-skill.test.ts)
- [src/hooks/__tests__/visual-verdict-loop.test.ts](src/hooks/__tests__/visual-verdict-loop.test.ts)
- [src/hooks/keyword-registry.ts](src/hooks/keyword-registry.ts)
- [templates/catalog-manifest.json](templates/catalog-manifest.json)

</details>



This page documents the skills system in oh-my-codex: the `skills/` directory structure, `SKILL.md` format, keyword triggers, catalog hygiene, sunset stubs, and the execution lifecycle. Skills are workflow commands that provide repeatable execution modes for common development patterns, such as autonomous execution, persistence loops, and multi-agent coordination.

---

## Overview

Skills are workflow-oriented instructions that encapsulate repeatable execution patterns. Each skill is defined by a directory containing a `SKILL.md` file with YAML frontmatter for metadata and a Markdown body for execution logic [src/cli/__tests__/setup-skills-overwrite.test.ts:16-20](). The catalog tracks active, deprecated, and internal skills via manifest files [src/catalog/manifest.json:4-204]().

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| **Invocation** | Natural language keywords or explicit `$name` syntax (e.g., `$autopilot`, `$ralplan`) [src/hooks/keyword-registry.ts:8-55](). |
| **Location** | Installed to `${CODEX_HOME:-~/.codex}/skills/` during setup or managed in project scope [skills/doctor/SKILL.md:8-50](). |
| **Structure** | A directory per skill containing a `SKILL.md` file with frontmatter metadata [src/cli/__tests__/setup-skills-overwrite.test.ts:16-20](). |
| **Lifecycle** | Governed by catalog management rules, sunset stubs, and prompt guidance contracts [src/catalog/manifest.json:10-61](). |

Sources: [src/catalog/manifest.json:4-204](), [src/hooks/keyword-registry.ts:8-55](), [skills/doctor/SKILL.md:8-50]()

---

## Skill Directory and File Format

Skills are organized into a repository-level `skills/` directory and installed into the Codex skill tree during setup [src/cli/__tests__/setup-skills-overwrite.test.ts:56-66]().

### Directory Structure
```text
skills/
├── autopilot/
│   └── SKILL.md
├── ralplan/
│   └── SKILL.md
├── ultragoal/
│   └── SKILL.md
├── visual-ralph/
│   └── SKILL.md
└── skill/
    └── SKILL.md (Meta-skill for management)
```

### SKILL.md Format and Contract
Each `SKILL.md` file begins with YAML frontmatter specifying its `name` and `description` [src/cli/__tests__/setup-skills-overwrite.test.ts:19-20](). During `omx setup`, installed shipped skills receive an `[OMX]` badge in their frontmatter description without modifying the original source file [src/cli/__tests__/setup-skills-overwrite.test.ts:69-95]().

**Standard YAML Frontmatter:**
```markdown
---
name: analyze
description: "[OMX] Activate deep analysis workflow"
---
```

Sources: [src/cli/__tests__/setup-skills-overwrite.test.ts:16-95]()

---

## Catalog Hygiene, Installation, and Sunset Stubs

The skill catalog (`src/catalog/manifest.json`) defines active, core, deprecated, alias, merged, and internal skills [src/catalog/manifest.json:4-204]().

### Catalog Status Categories
1. **Active**: Fully supported production skills (e.g., `autopilot`, `team`, `ultragoal`, `ralplan`, `visual-ralph`, `analyze`) [src/catalog/manifest.json:6-84]().
2. **Core**: Essential orchestrators required by the system (`autopilot`, `team`, `ultragoal`, `ralplan`) [src/catalog/manifest.json:6-87]().
3. **Deprecated / Sunset Stubs**: Removed in recent versions (e.g., `ralph`, `ultrawork`, `pipeline`, `autoresearch-goal`) but retained as one-release sunset stubs with guidance pointing to their replacements [src/catalog/manifest.json:13-61]().
4. **Aliases and Merged**: Alternative entry points mapped to canonical targets (e.g., `configure-discord`, `configure-telegram` merged into `configure-notifications`) [src/catalog/manifest.json:161-198]().
5. **Internal**: Required for internal orchestration but hidden from public listing (`worker`) [src/catalog/manifest.json:200-204]().

### Setup and Pruning Workflow
During `omx setup`, the CLI inspects the manifest, installs active and internal skills, applies the `[OMX]` description badge, records file hashes in an installation receipt (`.omx/state/setup/installed-skills.json`), and purges stale removed skills [src/cli/__tests__/setup-skills-overwrite.test.ts:26-162]().

Sources: [src/catalog/manifest.json:4-204](), [src/cli/__tests__/setup-skills-overwrite.test.ts:26-162]()

---

## Keyword Detection and Activation

The keyword detection engine maps user natural language expressions and explicit `$name` tokens to specific skills using `KEYWORD_TRIGGER_DEFINITIONS` [src/hooks/keyword-registry.ts:8-55]().

### Diagram: Natural Language to Skill Activation Bridge
This diagram maps natural language space entries and explicit tokens to code entities within `src/hooks/keyword-registry.ts`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL1["'autopilot the release'"]
        NL2["'consensus plan'"]
        NL3["'interview me about auth'"]
    end

    subgraph "Code Entity Space: src/hooks/keyword-registry.ts"
        Def["KEYWORD_TRIGGER_DEFINITIONS"]
        Lookup["EXPLICIT_SKILL_LOOKUP"]
        Compare["compareKeywordMatches()"]
    end

    subgraph "Skill Target Space"
        S1["autopilot (Priority 10)"]
        S2["ralplan (Priority 11)"]
        S3["deep-interview (Priority 8)"]
    end

    NL1 -- "matches keyword" --> Def
    NL2 -- "matches keyword" --> Def
    NL3 -- "matches keyword" --> Def
    Def --> Compare
    Compare --> S1 & S2 & S3
```
Sources: [src/hooks/keyword-registry.ts:8-55](), [src/hooks/keyword-registry.ts:111-115]()

### Detection and Sorting Heuristics
When evaluating triggers, `compareKeywordMatches` sorts matches based on:
1. **Priority**: Higher numeric priority wins (e.g., `ralplan` at priority 11 overrides `autopilot` at 10) [src/hooks/keyword-registry.ts:33-112]().
2. **Length**: Longer keyword matches take precedence over shorter substrings [src/hooks/keyword-registry.ts:113-113]().
3. **Alphabetical Tie-Breaker**: Deterministic sorting for identical priority and length [src/hooks/keyword-registry.ts:114-114]().

Sources: [src/hooks/keyword-registry.ts:8-115]()

---

## Skill Lifecycle and Guidance Contract

Skills operate under strict execution contracts that define pre-conditions, validation gates, and completion criteria.

### Diagram: Skill Guidance Enforcement Bridge
This diagram illustrates how skill definitions in files are validated against programmatic contract checkers.

```mermaid
graph TD
    subgraph "Skill File Space"
        SkillFile["skills/visual-ralph/SKILL.md"]
        AIClaim["skills/ai-slop-cleaner/SKILL.md"]
    end

    subgraph "Code Validation Space"
        TestRunner["src/hooks/__tests__/visual-ralph-skill.test.ts"]
        AntiSlopTest["src/hooks/__tests__/anti-slop-workflow.test.ts"]
    end

    subgraph "Execution Invariants"
        Inv1["Visual Ralph Verdict >= 90"]
        Inv2["Behavior Lock & Multi-Pass Clean"]
    end

    SkillFile --> TestRunner --> Inv1
        AIClaim --> AntiSlopTest --> Inv2
```
Sources: [skills/visual-ralph/SKILL.md:50-64](), [src/hooks/__tests__/anti-slop-workflow.test.ts:26-92]()

### Behavioral Guidelines
- **Outcome-First Framing**: Skills lead with target results and success criteria before detailing internal mechanics [docs/skills.html:25-32]().
- **Approval & Verification Gates**: Complex skills (such as `$visual-ralph`) enforce mandatory approval gates and score thresholds (e.g., Visual Ralph verdict score `>= 90` before completion) [skills/visual-ralph/SKILL.md:42-64]().
- **Bounded Helpers**: Helper skills like `$ai-slop-cleaner` operate as scoped refactoring passes rather than competing top-level workflows [src/hooks/__tests__/anti-slop-workflow.test.ts:27-35]().

Sources: [docs/skills.html:25-32](), [skills/visual-ralph/SKILL.md:42-64](), [src/hooks/__tests__/anti-slop-workflow.test.ts:27-92]()

---

## Specialized Workflows

### 1. Autopilot and Planning Chain (`$autopilot`, `$deep-interview`, `$ralplan`, `$ultragoal`)
- **`$deep-interview`**: Clarifies ambiguous requirements via Socratic dialogue before planning [docs/skills.html:26-28]().
- **`$ralplan`**: Planner/Architect/Critic consensus planning stage with durable handoff evidence [docs/skills.html:29-47]().
- **`$ultragoal`**: Executes and verifies changes through durable goal/ledger checkpoints [docs/skills.html:30-38]().

### 2. Execution and Coordination (`$team`, `$ultraqa`, `$visual-ralph`)
- **`$team`**: Spawns coordinated multi-agent tmux worker lanes for parallel tasks [docs/skills.html:37-89]().
- **`$ultraqa`**: Runs adversarial dynamic end-to-end test and fix cycles [docs/skills.html:40-40]().
- **`$visual-ralph`**: Orchestrates frontend UI implementation from generated references or URLs using visual verdicts and pixel-diff evidence [skills/visual-ralph/SKILL.md:8-64]().

### 3. Utilities and Diagnostics (`$doctor`, `$wiki`, `$ai-slop-cleaner`, `$cancel`)
- **`$doctor`**: Diagnoses installation and hook configuration issues under `${CODEX_HOME:-~/.codex}` [skills/doctor/SKILL.md:8-55]().
- **`$wiki`**: Manages the persistent local markdown project wiki [docs/skills.html:81-81]().
- **`$ai-slop-cleaner`**: Executes bounded anti-slop refactoring passes with behavior locking [src/hooks/__tests__/anti-slop-workflow.test.ts:37-70]().

Sources: [docs/skills.html:25-92](), [skills/doctor/SKILL.md:8-118](), [skills/visual-ralph/SKILL.md:8-64](), [src/hooks/__tests__/anti-slop-workflow.test.ts:27-70]()

---

# Page: Child Agent Protocol

# Child Agent Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/ralplan-bootstrap-3181.test.ts](src/cli/__tests__/ralplan-bootstrap-3181.test.ts)
- [src/leader/__tests__/contract.test.ts](src/leader/__tests__/contract.test.ts)
- [src/leader/contract.ts](src/leader/contract.ts)
- [src/scripts/__tests__/role-intent-durable-recovery-3181.test.ts](src/scripts/__tests__/role-intent-durable-recovery-3181.test.ts)
- [src/subagents/__tests__/leader-bootstrap-3181.test.ts](src/subagents/__tests__/leader-bootstrap-3181.test.ts)
- [src/subagents/__tests__/tracker.test.ts](src/subagents/__tests__/tracker.test.ts)
- [src/subagents/tracker.ts](src/subagents/tracker.ts)
- [src/team/__tests__/delivery-e2e-smoke.test.ts](src/team/__tests__/delivery-e2e-smoke.test.ts)
- [src/team/__tests__/idle-nudge.test.ts](src/team/__tests__/idle-nudge.test.ts)
- [src/team/__tests__/worker-runtime-identity.test.ts](src/team/__tests__/worker-runtime-identity.test.ts)
- [src/team/idle-nudge.ts](src/team/idle-nudge.ts)

</details>



## Purpose and Scope

This document specifies the child agent protocol in **oh-my-codex** (`omx`), defining the operational rules, subagent tracking mechanisms, leader contracts, concurrency boundaries, and execution constraints governing multi-agent delegations. The architecture supports two primary delegation mechanisms: **Codex Native Subagents** for independent parallel subtasks within a session [src/leader/contract.ts:35](), and **OMX Team Mode** for coordinated multi-pane execution via durable tmux workers [src/team/idle-nudge.ts:4-9]().

---

## Leader Contract and Conductor Philosophy

The leader orchestration tier operates under the **Conductor Philosophy**, which dictates that the primary agent (`Main`) acts as a conductor rather than an active code performer [src/leader/contract.ts:31-35]().

### The Golden and Silver Rules

- **Golden Rule**: When the Main agent acts in Conductor mode, Main never writes plans, specs, sources, packages, git commits, or product implementation artifacts directly. Main owns orchestration, integration, and final judgment, while delegated performer lanes (typed subagents, Team workers, performer carve-outs) perform bounded implementation and report back [src/leader/contract.ts:35](). Ordinary native reporting represents completion rather than an independent authority grant [src/leader/contract.ts:35]().
- **Silver Rule**: When follow-up work targets an existing role or lane, the system must reuse or resume the assigned specialized agent whenever available before spawning a replacement [src/leader/contract.ts:37, 41]().

```mermaid
graph TD
    Main["Main Agent (Conductor)"] -->|Orchestration & Judgment| State[".omx/state/subagent-tracking.json"]
    Main -->|Delegates Bounded Work| Sub1["Typed Subagent (Architect / Critic)"]
    Main -->|Delegates Bounded Work| Sub2["Team Worker (tmux pane)"]
    Sub1 -->|Fresh Evidence & Results| Main
    Sub2 -->|Fresh Evidence & Results| Main
    
    style Main stroke-width:2px
    style State stroke-dasharray: 5 5
```
Sources: [src/leader/contract.ts:31-37](), [src/leader/contract.test.ts:46-52]()

---

## Subagent Tracking and State Management

Subagent lifecycles, recovery order, and session bindings are tracked persistently via `.omx/state/subagent-tracking.json` [src/leader/contract.ts:48]().

### Data Structures

The state file records active and completed threads per session using `TrackedSubagentThread` and `SubagentTrackingState` definitions [src/subagents/tracker.ts:24-65]().

| Field / Interface | Role in Protocol |
|----------------|------------------|
| `TrackedSubagentThread` | Tracks `thread_id`, `kind` (`leader` or `subagent`), `role`, `provenance_kind`, `status`, and `turn_count` [src/subagents/tracker.ts:24-52](). |
| `TrackedSubagentSession` | Groups threads under a session ID with an updated timestamp and leader thread reference [src/subagents/tracker.ts:54-60](). |
| `SubagentTrackingState` | Top-level schema version (`1`) containing session registries [src/subagents/tracker.ts:62-65](). |

### Resumption and Recovery Protocol

1. **Eager Recovery**: On `SessionStart`, the leader attempts `resume_agent(<subagent id>)` for every saved subagent id before spawning replacement agents [src/leader/contract.ts:49]().
2. **Provenance Separation**: Provenance is explicitly tracked as `native_subagent` or descriptive legacy `adapted` states to safeguard authority checks against forged state entries [src/subagents/tracker.ts:15-20]().

```mermaid
sequenceDiagram
    participant L as ["Leader Session"]
    participant FS as [".omx/state/subagent-tracking.json"]
    participant S as ["Subagent Thread"]
    
    L->>FS: Read saved subagent IDs
    FS-->>L: Return session resume ledger
    loop For each saved subagent
        L->>S: resume_agent(thread_id)
        alt Resumption Successful
            S-->>L: Active subagent ready
        else Resumption Fails / Unavailable
            L->>S: Spawn replacement agent (Silver Rule)
        end
    end
```
Sources: [src/leader/contract.ts:48-49](), [src/subagents/tracker.ts:24-65]()

---

## Delegation Decision Framework and Spawning Rules

Delegation follows a strict **direct-work-first** posture. Agents must evaluate whether tasks require specialist assistance before spawning child threads.

### Native Subagent Support Status

Before executing workflows requiring multi-agent delegation, the system resolves native subagent support through explicit runtime evidence [src/leader/contract.test.ts:123](). 

- **Supported / Unsupported / Unknown**: Evaluated via capability payloads, available tool inventories, or persisted blocker records [src/leader/contract.ts:59-73]().
- **Degraded Execution**: If native subagents or multi-agent capabilities are unavailable, the system halts strict Main-root Conductor delegation that requires native subagents and prevents hanging turns from stale handles [src/leader/contract.ts:117-124]().

```mermaid
flowchart TD
    Task["Incoming Task"] --> SupportCheck{"Native Subagent<br/>Support Valid?"}
    SupportCheck -->|Yes| ConductorMode["Activate Conductor Mode<br/>(Delegated Performer Lanes)"]
    SupportCheck -->|No / Unsupported| Degraded["Emit Unsupported Result<br/>Stop / Fallback to Safe Mode"]
    ConductorMode --> Spawn["Spawn Typed Subagent / Team Worker"]
    Spawn --> Verify["Fresh Verification & Evidence"]
    
    style ConductorMode stroke-width:2px
    style Degraded stroke-dasharray: 5 5
```
Sources: [src/leader/contract.ts:59-124](), [src/leader/contract.test.ts:123-137]()

---

## Bounded Execution and Role Guards

Child agents operate under strict operational boundaries to prevent recursion, scope expansion, and workspace corruption.

### Operational Constraints

1. **Autonomy Directive**: Execute tasks to completion without asking permission for obvious, low-risk local actions [templates/AGENTS.md:2-3]().
2. **Ask Gate**: Require user authorization only for destructive, irreversible, credential-gated, or materially scope-changing edits [templates/AGENTS.md:35]().
3. **Escalation Protocol**: Subagents and team workers must report blockers and shared-file conflicts upward to the leader rather than attempting recursive orchestration [templates/AGENTS.md:75-76]().

### Role-Specific Guards

| Role | Scope Restrictions | Success Criteria |
|------|-------------------|------------------|
| **Planner** | Prohibited from modifying source/package code; writes plans strictly to `.omx/plans/` and drafts to `.omx/drafts/` [prompts/planner.md:15-16]() | Specific, testable criteria and saved plan artifact [prompts/planner.md:57-60]() |
| **Architect** | Must provide a steelman antithesis and explore tradeoff tensions during review [skills/ralplan/SKILL.md:52]() | Documented architectural soundness review [skills/ralplan/SKILL.md:52]() |
| **Critic** | Enforces principle-option consistency and validates testable acceptance criteria [skills/ralplan/SKILL.md:53]() | Formal review sign-off or structured failure report [skills/ralplan/SKILL.md:53]() |

Sources: [prompts/planner.md:14-20](), [skills/ralplan/SKILL.md:52-53]()

---

# Page: Keyword Detection and Skill Activation

# Keyword Detection and Skill Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/codex-native-hooks.md](docs/codex-native-hooks.md)
- [src/config/__tests__/commit-lore-guard.test.ts](src/config/__tests__/commit-lore-guard.test.ts)
- [src/config/commit-lore-guard.ts](src/config/commit-lore-guard.ts)
- [src/hooks/__tests__/keyword-detector.test.ts](src/hooks/__tests__/keyword-detector.test.ts)
- [src/hooks/__tests__/triage-config.test.ts](src/hooks/__tests__/triage-config.test.ts)
- [src/hooks/__tests__/triage-heuristic.test.ts](src/hooks/__tests__/triage-heuristic.test.ts)
- [src/hooks/__tests__/triage-state.test.ts](src/hooks/__tests__/triage-state.test.ts)
- [src/hooks/keyword-detector.ts](src/hooks/keyword-detector.ts)
- [src/hooks/triage-config.ts](src/hooks/triage-config.ts)
- [src/hooks/triage-heuristic.ts](src/hooks/triage-heuristic.ts)
- [src/hooks/triage-state.ts](src/hooks/triage-state.ts)
- [src/modes/__tests__/base-autoresearch-contract.test.ts](src/modes/__tests__/base-autoresearch-contract.test.ts)
- [src/modes/base.ts](src/modes/base.ts)
- [src/ralplan/__tests__/advisory-activation.test.ts](src/ralplan/__tests__/advisory-activation.test.ts)
- [src/ralplan/advisory-activation-verifier.ts](src/ralplan/advisory-activation-verifier.ts)
- [src/ralplan/advisory-activation.ts](src/ralplan/advisory-activation.ts)
- [src/scripts/__tests__/codex-native-hook.test.ts](src/scripts/__tests__/codex-native-hook.test.ts)
- [src/scripts/codex-native-hook.ts](src/scripts/codex-native-hook.ts)
- [src/scripts/codex-native-pre-post.ts](src/scripts/codex-native-pre-post.ts)
- [src/state/__tests__/operations.test.ts](src/state/__tests__/operations.test.ts)
- [src/state/__tests__/skill-active.test.ts](src/state/__tests__/skill-active.test.ts)
- [src/state/__tests__/workflow-transition.test.ts](src/state/__tests__/workflow-transition.test.ts)
- [src/state/operations.ts](src/state/operations.ts)
- [src/state/skill-active.ts](src/state/skill-active.ts)
- [src/state/workflow-transition-reconcile.ts](src/state/workflow-transition-reconcile.ts)
- [src/state/workflow-transition.ts](src/state/workflow-transition.ts)

</details>



This page documents the keyword detection and skill activation system, which enables automatic workflow triggering when specific phrases appear in user messages. The system combines agent-side detection (via `AGENTS.md` instructions) with post-turn state tracking (via `notify-hook`) to provide seamless skill activation and lifecycle management.

For information about the skills themselves, see [Skills System](#4.3). For execution gate logic, see [Ralplan-First Gate](#4.7). For the overall `AGENTS.md` structure, see [AGENTS.md Schema](#4.1).

## Overview

The keyword detection system operates in two modes:

1.  **Explicit invocation**: `$skill-name` tokens in user messages (e.g., `$ralph`, `$autopilot`) [src/hooks/keyword-detector.ts:21-34]().
2.  **Implicit detection**: Natural language keyword matching (e.g., "don't stop", "I want a") [src/hooks/keyword-registry.ts:8-60]().

Detection logic is implemented in `src/hooks/keyword-detector.ts` [src/hooks/keyword-detector.ts:2-11]() and is used by the `codex-native-hook.ts` dispatcher to handle `UserPromptSubmit` events [src/scripts/codex-native-hook.ts:124-124](). After detection, the system records skill activation in `skill-active-state.json` to enable persistence tracking and input locking [src/state/skill-active.ts:9-16]().

### Core Detection Functions

| Function | Purpose | Location |
| :--- | :--- | :--- |
| `detectKeywords(text)` | Extract all matching keywords (explicit + implicit) | [src/hooks/keyword-detector.ts:316-364]() |
| `detectPrimaryKeyword(text)` | Get highest-priority match | [src/hooks/keyword-detector.ts:369-373]() |
| `recordSkillActivation(input)` | Persist skill state and handle mode transitions | [src/hooks/keyword-detector.ts:375-520]() |
| `isUnderspecifiedForExecution(text)` | Detect vague prompts requiring a planning gate | [src/hooks/keyword-detector.ts:601-623]() |

Sources: [src/hooks/keyword-detector.ts:1-623](), [src/scripts/codex-native-hook.ts:45-49](), [src/state/skill-active.ts:9-16]()

## Keyword Registry and Priority System

The keyword trigger definitions are maintained in `src/hooks/keyword-registry.ts` as `KEYWORD_TRIGGER_DEFINITIONS`, a constant array of `KeywordTriggerDefinition` objects [src/hooks/keyword-registry.ts:8-68]().

### Keyword Registry Excerpt

| Keyword | Skill | Priority | Guidance |
| :--- | :--- | :--- | :--- |
| "$ralplan", "consensus plan" | `ralplan` | 11 | Consensus planning (planner + architect + critic) |
| "$autopilot", "build me", "I want a" | `autopilot` | 10 | Autonomous pipeline execution |
| "$ultrawork", "ulw", "parallel" | `ultrawork` | 10 | Parallel execution mode |
| "$ralph", "don't stop", "keep going" | `ralph` | 9 | Persistence loop with verification |
| "$deep-interview", "ouroboros", "interview me" | `deep-interview` | 8 | Socratic ambiguity-gated interview |
| "$team", "coordinated team" | `team` | 8 | Coordinated multi-agent mode |
| "$analyze", "investigate" | `analyze` | 7 | Deep analysis workflow |
| "$code-review", "code review" | `code-review` | 6 | Code-review workflow |
| "$cancel", "stop", "abort" | `cancel` | 5 | Abort active execution modes |

**Priority Hierarchy**: `ralplan` (11) > `autopilot`/`ultrawork`/`autoresearch` (10) > `ralph` (9) > `team`/`deep-interview`/`ultraqa` (8) > `analyze` (7) [src/hooks/keyword-registry.ts:8-68]().

Sources: [src/hooks/keyword-registry.ts:1-75]()

## Detection Rules and Conflict Resolution

Detection follows a multi-stage precedence system implemented in `detectKeywords()` [src/hooks/keyword-detector.ts:316-364]():

### Rule Precedence

1.  **Explicit Override**: `$skill-name` tokens (and plugin-prefixed variants like `$oh-my-codex:ralplan`) are extracted first via `extractExplicitSkillInvocations()` [src/hooks/keyword-detector.ts:262-303]().
2.  **Prompt Invocation Bypass**: If `/prompts:name` is detected without `$skill` tokens, keyword detection returns empty to avoid interfering with direct agent calls [src/hooks/keyword-detector.ts:318-320]().
3.  **Implicit Matching**: Regex-based keyword matching is performed using patterns with word boundaries [src/hooks/keyword-detector.ts:305-314]().
4.  **Priority Sorting**: Implicit matches are sorted by priority, then longest-match tiebreaker via `compareKeywordMatches()` [src/hooks/keyword-registry.ts:70-74]().
5.  **Deduplication**: Explicit matches prevent duplicate implicit entries for the same skill [src/hooks/keyword-detector.ts:359-361]().

### Word Boundary Matching

Keywords are converted to regex patterns with word boundaries to avoid matching substrings within paths or unrelated words [src/hooks/keyword-detector.ts:305-314]():

```typescript
function keywordToPattern(keyword: string): RegExp {
  const escaped = escapeRegex(keyword);
  const startsWithWord = isWordChar(keyword[0]);
  const endsWithWord = isWordChar(keyword[keyword.length - 1]);
  const prefix = startsWithWord ? '\\b' : '';
  const suffix = endsWithWord ? '\\b' : '';
  return new RegExp(`${prefix}${escaped}${suffix}`, 'i');
}
```

Sources: [src/hooks/keyword-detector.ts:305-364](), [src/hooks/keyword-registry.ts:70-74]()

## Triage Heuristic and Lane Selection

Beyond simple keyword matching, the system uses a synchronous classifier in `src/hooks/triage-heuristic.ts` to route prompts into three lanes: `PASS`, `LIGHT`, or `HEAVY` [src/hooks/triage-heuristic.ts:13-20]().

### Triage Lanes

*   **PASS**: Trivial acknowledgments ("hi", "thanks") or ambiguous short prompts [src/hooks/triage-heuristic.ts:27-29]().
*   **LIGHT**: Single-agent destinations: `explore`, `executor`, `designer`, or `researcher` [src/hooks/triage-heuristic.ts:14]().
*   **HEAVY**: `autopilot` for longer goal-shaped imperative prompts [src/hooks/triage-heuristic.ts:18]().

### Triage Logic Flow

The `triagePrompt` function evaluates the following in order [src/hooks/triage-heuristic.ts:203-294]():
1.  **Triviality**: Matches against `TRIVIAL_PATTERNS` [src/hooks/triage-heuristic.ts:204-207]().
2.  **Opt-out**: Checks for phrases like "just chat" or "no workflow" [src/hooks/triage-heuristic.ts:209-214]().
3.  **Researcher**: Detects external documentation signals or web lookup verbs [src/hooks/triage-heuristic.ts:221-240]().
4.  **Designer**: Identifies visual/UI styling starters like "make the button" [src/hooks/triage-heuristic.ts:243-254]().
5.  **Explore**: Recognizes explanatory questions ("what does...", "how do I...") [src/hooks/triage-heuristic.ts:257-266]().
6.  **Executor**: Finds anchored edits with file paths or line numbers [src/hooks/triage-heuristic.ts:269-278]().
7.  **Heavy/Autopilot**: Flags imperative verbs combined with word counts exceeding `HEAVY_WORD_THRESHOLD` (5) [src/hooks/triage-heuristic.ts:281-291]().

Sources: [src/hooks/triage-heuristic.ts:1-294](), [src/hooks/triage-state.ts:26-40]()

## Skill State Recording and Persistence

When a keyword is detected or triage selects a destination, `recordSkillActivation()` initializes the skill state and handles transitions between modes [src/hooks/keyword-detector.ts:375-520]().

### SkillActiveState Schema

The state is persisted to `.omx/state/sessions/<session>/skill-active-state.json` [src/state/skill-active.ts:9-16]().

```typescript
export interface SkillActiveState {
  version: 1;
  active: boolean;
  skill: string;
  keyword: string;
  phase: string;
  activated_at: string;
  updated_at: string;
  source: 'keyword-detector';
  session_id?: string;
  input_lock?: DeepInterviewInputLock;
  active_skills?: SkillActiveEntry[];
}
```

Sources: [src/hooks/keyword-detector.ts:76-99](), [src/state/skill-active.ts:9-16]()

### Deep-Interview Input Lock

The `deep-interview` skill acquires an **input lock** on activation to block auto-approval shortcuts (e.g., "yes", "proceed") during Socratic interviews [src/hooks/keyword-detector.ts:118-119]().

**Input Lock Lifecycle**:
- **Acquired**: When `deep-interview` is activated [src/hooks/keyword-detector.ts:166-174]().
- **Blocked Inputs**: `DEEP_INTERVIEW_BLOCKED_APPROVAL_INPUTS` (`['yes', 'y', 'proceed', ...]`) [src/hooks/keyword-detector.ts:118]().
- **Released**: When the interview finishes or transitions to another mode [src/hooks/keyword-detector.ts:111-115]().

Sources: [src/hooks/keyword-detector.ts:66-74](), [src/hooks/keyword-detector.ts:117-120](), [src/hooks/keyword-detector.ts:157-174]()

## Detection Pipeline Architecture

The following diagram bridges the natural language space (user prompts) to the code entities responsible for processing and state management.

**Diagram: Keyword Detection and Activation Flow**

```mermaid
graph TB
    UserInput["User Input Text"]
    
    subgraph "Detection Engine [src/hooks/keyword-detector.ts]"
        detectKeywords["detectKeywords(text)<br/>(lines 316-364)"]
        extractExplicit["extractExplicitSkillInvocations(text)<br/>(lines 262-303)"]
    end
    
    subgraph "Triage [src/hooks/triage-heuristic.ts]"
        triagePrompt["triagePrompt(text)<br/>(lines 203-294)"]
    end

    subgraph "Registry [src/hooks/keyword-registry.ts]"
        REGISTRY["KEYWORD_TRIGGER_DEFINITIONS<br/>(lines 8-68)"]
    end

    subgraph "Persistence [src/hooks/keyword-detector.ts]"
        recordActivation["recordSkillActivation(input)<br/>(lines 375-520)"]
        DI_STATE["persistDeepInterviewModeState(...)<br/>(lines 1003-1044)"]
    end

    subgraph "State Storage [src/state/skill-active.ts]"
        SKILL_FILE["SKILL_ACTIVE_STATE_FILE<br/>(line 9)"]
        writeCopies["writeSkillActiveStateCopiesForStateDir(...)<br/>(lines 26-28)"]
    end

    UserInput --> detectKeywords
    UserInput --> triagePrompt
    REGISTRY --> detectKeywords
    detectKeywords --> extractExplicit
    
    detectKeywords -->|"SkillActiveState"| recordActivation
    triagePrompt -->|"TriageDecision"| recordActivation
    recordActivation --> DI_STATE
    recordActivation --> writeCopies
    writeCopies --> SKILL_FILE
```

Sources: [src/hooks/keyword-detector.ts:262-520](), [src/hooks/keyword-registry.ts:8-68](), [src/hooks/triage-heuristic.ts:203-294](), [src/state/skill-active.ts:9-28]()

## Activation State and Native Hook Integration

The `codex-native-hook.ts` script serves as the entry point for Codex CLI's `UserPromptSubmit` hook, dispatching the text to the detector and returning a review decision.

**Diagram: Native Hook Activation Sequence**

```mermaid
sequenceDiagram
    participant CLI as "Codex CLI"
    participant NH as "codex-native-hook.ts"
    participant KD as "keyword-detector.ts"
    participant SA as "skill-active.ts"

    CLI->>NH: UserPromptSubmit (stdin payload)
    NH->>KD: detectKeywords(promptText)
    KD-->>NH: KeywordMatch[]
    NH->>KD: recordSkillActivation(stateDir, promptText, ...)
    KD->>SA: writeSkillActiveStateCopiesForStateDir(stateDir, state, ...)
    SA-->>KD: void
    KD-->>NH: SkillActiveState
    NH-->>CLI: { decision: "allow", hookSpecificOutput: {...} }
```

Sources: [src/scripts/codex-native-hook.ts:124](), [src/scripts/codex-native-hook.ts:137-142](), [src/hooks/keyword-detector.ts:375-520](), [src/state/skill-active.ts:26-28]()

---

# Page: Pipeline Orchestration

# Pipeline Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/oh-my-codex/skills/autopilot/SKILL.md](plugins/oh-my-codex/skills/autopilot/SKILL.md)
- [skills/autopilot/SKILL.md](skills/autopilot/SKILL.md)
- [src/autopilot/__tests__/completion-gate-advisory.test.ts](src/autopilot/__tests__/completion-gate-advisory.test.ts)
- [src/autopilot/completion-gate.ts](src/autopilot/completion-gate.ts)
- [src/cli/__tests__/ralph-goal-mode-contract.test.ts](src/cli/__tests__/ralph-goal-mode-contract.test.ts)
- [src/cli/__tests__/ralph.test.ts](src/cli/__tests__/ralph.test.ts)
- [src/cli/ralph.ts](src/cli/ralph.ts)
- [src/hooks/__tests__/autopilot-skill-contract.test.ts](src/hooks/__tests__/autopilot-skill-contract.test.ts)
- [src/modes/__tests__/base-autopilot-gates.test.ts](src/modes/__tests__/base-autopilot-gates.test.ts)
- [src/planning/__tests__/artifacts.test.ts](src/planning/__tests__/artifacts.test.ts)
- [src/planning/artifacts.ts](src/planning/artifacts.ts)
- [src/ralph/__tests__/completion-audit.test.ts](src/ralph/__tests__/completion-audit.test.ts)
- [src/state/__tests__/handoff-carrier.test.ts](src/state/__tests__/handoff-carrier.test.ts)
- [src/state/handoff-carrier.ts](src/state/handoff-carrier.ts)
- [src/team/__tests__/approved-execution.test.ts](src/team/__tests__/approved-execution.test.ts)
- [src/team/approved-execution.ts](src/team/approved-execution.ts)

</details>



## Purpose and Scope

The **Pipeline Orchestrator** and Autopilot execution subsystem provide an autonomous sequential workflow engine that sequences configurable stages, enforces completion gates, and passes durable artifacts across stage boundaries. The canonical autopilot execution flow mandates the following chain:

```text
$deep-interview -> $ralplan -> $ultragoal
```
[skills/autopilot/SKILL.md:9-13](), [plugins/oh-my-codex/skills/autopilot/SKILL.md:9-13]()

This document details the pipeline execution model, stage supervision, completion gates [src/autopilot/completion-gate.ts:1-7](), artifact passing and validation [src/planning/artifacts.ts:24-52](), [src/state/handoff-carrier.ts:14-35](), and workflow resumption semantics.

Sources: [skills/autopilot/SKILL.md:8-16](), [src/autopilot/completion-gate.ts:1-7](), [src/planning/artifacts.ts:24-52](), [src/state/handoff-carrier.ts:14-35]()

---

## Autopilot Pipeline Architecture and Default Chain

Autopilot operates as a supervisor over child stages rather than dispatching disconnected peer workflows (`skills/autopilot/SKILL.md`). The state remains bound to `mode: "autopilot"` while `current_phase` advances through the canonical sequence.

Title: Autopilot Pipeline Supervision and Code Entities
```mermaid
graph TB
    AutopilotSkill["Autopilot Skill SSOT<br/>skills/autopilot/SKILL.md"] -->|defines chain| DefaultChain["Canonical Chain<br/>deep-interview -> ralplan -> ultragoal"]
    DefaultChain -->|supervised by| Orchestrator["Pipeline Orchestrator<br/>src/autopilot/completion-gate.ts"]
    Orchestrator -->|enforces gate| GateCheck["validateAutopilotCompletionTransition()<br/>src/autopilot/completion-gate.ts"]
    Orchestrator -->|reads artifacts| Artifacts["readPlanningArtifacts()<br/>src/planning/artifacts.ts"]
    Orchestrator -->|protects carriers| Carrier["assertValidHandoffCarriersIn()<br/>src/state/handoff-carrier.ts"]
    
    subgraph "Natural Language Space"
      AutopilotSkill
      DefaultChain
    end
    
    subgraph "Code Entity Space"
      Orchestrator
      GateCheck
      Artifacts
      Carrier
    end
```
Sources: [skills/autopilot/SKILL.md:24-34](), [src/autopilot/completion-gate.ts:1-7](), [src/planning/artifacts.ts:98-110](), [src/state/handoff-carrier.ts:81-90]()

---

## Stage Execution and Completion Gates

Stage transitions in the autopilot pipeline are guarded by completion gates that inspect durable session artifacts and carrier records.

Title: Completion Gate Data Flow and Code Entities
```mermaid
sequenceDiagram
    participant Caller as CLI / State Writer
    participant Gate as validateAutopilotCompletionTransition<br/>src/autopilot/completion-gate.ts
    participant CarrierValidator as assertValidHandoffCarriersIn<br/>src/state/handoff-carrier.ts
    participant ArtifactResolver as readPlanningArtifacts<br/>src/planning/artifacts.ts

    Caller->>CarrierValidator: assertValidHandoffCarriersIn(payload, label)
    CarrierValidator-->>Caller: valid or throws corruption error
    Caller->>Gate: validateAutopilotCompletionTransition(currentState, nextState)
    Gate->>ArtifactResolver: readPlanningArtifacts(cwd)
    ArtifactResolver-->>Gate: { prdPaths, testSpecPaths, deepInterviewSpecPaths }
    Gate-->>Caller: validation result or skippedGate advisory
```
Sources: [src/autopilot/completion-gate.ts:1-120](), [src/state/handoff-carrier.ts:81-90](), [src/planning/artifacts.ts:98-110]()

The validation engine ensures that:
- **`deep-interview -> ralplan`**: Requires a durable clarified requirements/specification artifact and a valid gate rationale [src/autopilot/completion-gate.ts:123-145]().
- **`ralplan -> ultragoal`**: Requires durable planning artifacts, reviewer approvals, and a session-bound execution handoff [skills/autopilot/SKILL.md:73-74]().
- **`ultragoal -> complete`**: Requires durable goal/ledger completion receipts and fresh verification evidence [skills/autopilot/SKILL.md:74]().

Sources: [src/autopilot/completion-gate.ts:108-164](), [skills/autopilot/SKILL.md:70-78]()

---

## Artifact Passing and Handoff Carrier Invariant

Pipelines pass artifacts between stages using the `handoff_artifacts` state carrier and planning files stored under `.omx/plans/` and `.omx/specs/`.

### Handoff Carrier Integrity

To prevent state corruption where a malformed carrier (such as an array or string instead of a plain object) is laundered into an empty state, `assertValidHandoffCarrier` and `assertValidHandoffCarriersIn` enforce strict validation:
- `undefined` and `null` represent legitimate absence (advisory fallback).
- A non-array object is the only valid supplied shape.
- Arrays, strings, numbers, and booleans trigger a corruption error instructing the operator to run `omx doctor --repair-state`.

Sources: [src/state/handoff-carrier.ts:14-90](), [src/state/__tests__/handoff-carrier.test.ts:18-51]()

Title: Handoff Carrier Validation and Code Entities
```mermaid
graph LR
    InputPayload["Payload / State JSON"] -->|checked by| Validator["assertValidHandoffCarriersIn()<br/>src/state/handoff-carrier.ts"]
    Validator -->|accepts null/undefined| Absence["Legitimate Absence (Advisory Path)"]
    Validator -->|accepts plain object| ValidCarrier["Valid handoff_artifacts"]
    Validator -->|rejects array/string/number| CorruptError["Error: malformed carrier -> omx doctor"]
```
Sources: [src/state/handoff-carrier.ts:28-90](), [src/state/__tests__/handoff-carrier.test.ts:105-127]()

---

## Resumption, Recovery, and Fallbacks

Autopilot supports robust recovery contracts and resumption mechanisms when sessions are interrupted or require loopbacks:
- **Review Loopbacks**: When QA or code review identifies requirements gaps, Autopilot keeps its session active, resets `current_phase` to `ralplan`, records `return_to_ralplan_reason`, and re-enters the execution cycle [skills/autopilot/SKILL.md:33]().
- **Failure Resilience**: Missing host provenance or secondary execution locks do not block ordinary workflow progression or recovery (`$cancel`, state clear, hook uninstall) [skills/autopilot/SKILL.md:40-41]().
- **Ralph CLI Integration**: Ralph modes and CLI entrypoints (`omx ralph`, `src/cli/ralph.ts`) validate required PRD records (`.omx/prd.json`) and match approved execution launch hints before starting [src/cli/ralph.ts:85-124](), [src/cli/ralph.ts:144-168]().

Sources: [skills/autopilot/SKILL.md:80-98](), [src/cli/ralph.ts:85-168]()

---

# Page: Ralplan-First Gate

# Ralplan-First Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/3194-codex-01445-documented-leader-proof.md](docs/adr/3194-codex-01445-documented-leader-proof.md)
- [docs/adr/3212-same-user-native-child-auth-boundary.md](docs/adr/3212-same-user-native-child-auth-boundary.md)
- [plugins/oh-my-codex/skills/deep-interview/SKILL.md](plugins/oh-my-codex/skills/deep-interview/SKILL.md)
- [plugins/oh-my-codex/skills/plan/SKILL.md](plugins/oh-my-codex/skills/plan/SKILL.md)
- [plugins/oh-my-codex/skills/ralplan/SKILL.md](plugins/oh-my-codex/skills/ralplan/SKILL.md)
- [prompts/planner.md](prompts/planner.md)
- [skills/deep-interview/SKILL.md](skills/deep-interview/SKILL.md)
- [skills/plan/SKILL.md](skills/plan/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/ralplan/SKILL.md](skills/ralplan/SKILL.md)
- [src/cli/__tests__/ralplan-advisory.test.ts](src/cli/__tests__/ralplan-advisory.test.ts)
- [src/cli/__tests__/ralplan.test.ts](src/cli/__tests__/ralplan.test.ts)
- [src/cli/__tests__/session-scoped-runtime.test.ts](src/cli/__tests__/session-scoped-runtime.test.ts)
- [src/cli/ralplan.ts](src/cli/ralplan.ts)
- [src/hooks/__tests__/consensus-execution-handoff.test.ts](src/hooks/__tests__/consensus-execution-handoff.test.ts)
- [src/hooks/__tests__/deep-interview-contract.test.ts](src/hooks/__tests__/deep-interview-contract.test.ts)
- [src/hooks/__tests__/ralplan-advisory-keyword.test.ts](src/hooks/__tests__/ralplan-advisory-keyword.test.ts)
- [src/ralplan/__tests__/advisory.test.ts](src/ralplan/__tests__/advisory.test.ts)
- [src/ralplan/__tests__/runtime.test.ts](src/ralplan/__tests__/runtime.test.ts)
- [src/ralplan/advisory-evidence.ts](src/ralplan/advisory-evidence.ts)
- [src/ralplan/advisory.ts](src/ralplan/advisory.ts)
- [src/ralplan/runtime-advisory-lifecycle.ts](src/ralplan/runtime-advisory-lifecycle.ts)
- [src/ralplan/runtime-contract.ts](src/ralplan/runtime-contract.ts)
- [src/ralplan/runtime.ts](src/ralplan/runtime.ts)
- [src/scripts/__tests__/ralplan-advisory-hook.test.ts](src/scripts/__tests__/ralplan-advisory-hook.test.ts)

</details>



## Purpose and Scope

The Ralplan-First Gate is an underspecification detection and execution guard that intercepts vague or unverified user prompts before they enter heavy multi-agent orchestration modes (`ultragoal`, `autopilot`, `team`, `autoresearch`). It enforces a structured transition through `$deep-interview` for Socratic intent clarification and `$ralplan` for consensus-driven planning (`Planner -> Architect -> Critic`) before authorizing execution [skills/ralplan/SKILL.md:8-15](), [skills/deep-interview/SKILL.md:7-16](). 

The consensus runtime (`src/ralplan/runtime.ts`) and advisory mode (`src/ralplan/advisory.ts`) manage plan generation, multi-role review validation, state persistence under `.omx/state/`, and strict advisory boundaries [src/ralplan/runtime.ts:1-24](), [src/ralplan/advisory.ts:1-22]().

Sources:
- [skills/ralplan/SKILL.md:8-15]()
- [skills/deep-interview/SKILL.md:7-16]()
- [src/ralplan/runtime.ts:1-24]()
- [src/ralplan/advisory.ts:1-22]()

---

## Natural Language Space to Code Entity Space: Intake & Routing

The following diagram maps high-level user prompt triggers and natural language intent markers to their corresponding runtime modules, CLI commands, and state files.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PromptVague["Vague Prompt / Idea<br/>'Build something new'"]
        PromptExplicit["Explicit Task Request<br/>'$ralplan \"task description\"'"]
        PromptAdvisory["Standalone Advisory<br/>'$ralplan --advisory \"task\"'"]
    end

    subgraph "CodeEntitySpace_RoutingAndIntake"
        KeywordDetector["KeywordDetector<br/>(src/hooks/keyword-detector.ts)"]
        DeepInterviewSkill["DeepInterviewSkill<br/>(skills/deep-interview/SKILL.md)"]
        RalplanCli["RalplanCli<br/>(src/cli/ralplan.ts:ralplanCommand)"]
        ConsensusRuntime["ConsensusRuntime<br/>(src/ralplan/runtime.ts:runRalplanConsensus)"]
        AdvisoryManager["AdvisoryManager<br/>(src/ralplan/advisory.ts:prepareRalplanAdvisoryActivationInternal)"]
    end

    subgraph "CodeEntitySpace_PersistenceState"
        ModeState["ModeState<br/>(.omx/state/sessions/*/ralplan-state.json)"]
        AdvisoryStorage["AdvisoryStorage<br/>(.omx/ralplan/advisory/)"]
    end

    PromptVague --> KeywordDetector
    KeywordDetector -->|"Ambiguous"| DeepInterviewSkill
    PromptExplicit --> RalplanCli
    PromptAdvisory --> AdvisoryManager
    RalplanCli -->|"omx ralplan run"| ConsensusRuntime
    ConsensusRuntime --> ModeState
    AdvisoryManager --> AdvisoryStorage
```

Sources:
- [skills/deep-interview/SKILL.md:7-16]()
- [src/cli/ralplan.ts:112-160]()
- [src/ralplan/runtime.ts:1-24]()
- [src/ralplan/advisory.ts:98-103]()

---

## Deep-Interview Intake and Ambiguity Gating

When user prompts lack concrete acceptance criteria, file targets, or architectural boundaries, the system redirects execution to the `$deep-interview` skill [skills/deep-interview/SKILL.md:11-16](). 

### Depth Profiles and Readiness Gates
The interview module supports four operational depth profiles:
- **Quick (`--quick`)**: Fast pre-PRD pass; target threshold `&le; 0.30`; maximum 5 rounds [skills/deep-interview/SKILL.md:30]().
- **Standard (`--standard`, default)**: Full requirement interview; target threshold `&le; 0.20`; maximum 12 rounds [skills/deep-interview/SKILL.md:31]().
- **Deep (`--deep`)**: High-rigor exploration; target threshold `&le; 0.15`; maximum 20 rounds [skills/deep-interview/SKILL.md:32]().
- **Autoresearch (`--autoresearch`)**: Specialized intake for `$autoresearch` mission readiness under `.omx/specs/` [skills/deep-interview/SKILL.md:33]()].

The ambiguity score formula evaluates uncertainty dimensions (intent, boundaries, constraints, non-goals) and gates downstream execution until scoring falls beneath the active threshold [src/hooks/__tests__/deep-interview-contract.test.ts:53-60]().

Sources:
- [skills/deep-interview/SKILL.md:11-42]()
- [src/hooks/__tests__/deep-interview-contract.test.ts:53-60]()

---

## Ralplan Consensus Runtime & Execution Flow

Once requirements are clarified, control passes to the `ralplan` consensus runtime implemented in `src/ralplan/runtime.ts`. The runtime orchestrates three sequential role lanes: **Planner**, **Architect**, and **Critic** [skills/ralplan/SKILL.md:52-58]().

### Natural Language Space to Code Entity Space: Consensus Execution

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConsensusRequest["User or Autopilot Handoff<br/>'$ralplan \"Implement auth feature\"'"]
    end

    subgraph "CodeEntitySpace_Runtime"
        RunConsensus["runRalplanConsensus()<br/>(src/ralplan/runtime.ts)"]
        DraftExecutor["draft()<br/>(Planner Lane)"]
        ArchitectExecutor["architectReview()<br/>(Architect Lane)"]
        CriticExecutor["criticReview()<br/>(Critic Lane)"]
        BuildGate["buildRalplanConsensusGate()<br/>(src/ralplan/runtime.ts:155)"]
        RecordTurn["recordRalplanSubagentTurn()<br/>(src/ralplan/runtime.ts:76)"]
    end

    subgraph "CodeEntitySpace_StateFiles"
        SubagentTracker["Subagent Tracker<br/>(.omx/state/subagent-tracking.json)"]
        RalplanState["Ralplan State<br/>(.omx/state/sessions/*/ralplan-state.json)"]
    end

    ConsensusRequest --> RunConsensus
    RunConsensus --> DraftExecutor
    DraftExecutor --> ArchitectExecutor
    ArchitectExecutor --> CriticExecutor
    CriticExecutor --> BuildGate
    BuildGate -->|"Evaluates Approvals"| RalplanState
    RunConsensus --> RecordTurn
    RecordTurn --> SubagentTracker
```

### Core Runtime Functions and Data Structures
- `runRalplanConsensus(...)`: Executes the iterative deliberation loop, managing draft generation and reviewer calls according to `RalplanConsensusExecutor` interfaces [src/ralplan/runtime.ts:15-24]().
- `buildRalplanConsensusGate(...)`: Inspects latest architect and critic review verdicts (`approve` / `revise` / `reject`) alongside native subagent provenance evidence to verify whether consensus has been reached [src/ralplan/runtime.ts:113-142]().
- `recordRalplanSubagentTurn(...)`: Persists thread-level subagent turns and completion markers into the session subagent tracking ledger [src/ralplan/runtime.ts:76-106]().

Sources:
- [src/ralplan/runtime.ts:1-169]()
- [skills/ralplan/SKILL.md:52-58]()

---

## Standalone Advisory Mode vs. Execution Mode

Standalone advisory planning is invoked via `omx ralplan --advisory` or `$ralplan --advisory "task"` [skills/ralplan/SKILL.md:19-22]().

### Advisory Semantics and Storage
- **Cooperative Pause**: Advisory mode runs the identical Planner -> Architect -> Critic review lifecycle, binds the resulting plan and review artifacts to exact byte hashes, and returns to the caller with `active: false` [skills/ralplan/SKILL.md:22]().
- **Non-Authoritative**: It never emits a `PreToolUse` allow/block decision, never completes the host consensus gate, and never authorizes execution [skills/ralplan/SKILL.md:22]().
- **Storage Layer**: Managed via `src/ralplan/advisory.ts`, which coordinates rollover intent preparation (`prepareRalplanAdvisoryActivationInternal`), pinned directory readers, and closeout journals under `.omx/ralplan/advisory/` [src/ralplan/advisory.ts:63-103]().

Sources:
- [skills/ralplan/SKILL.md:16-29]()
- [src/ralplan/advisory.ts:1-103]()

---

## CLI Command Surface & Preflight Verification

The `omx ralplan` command line interface (`src/cli/ralplan.ts`) provides direct inspection and execution entry points:

| Command | Description |
|---|---|
| `omx ralplan run --task <text>` | Executes the session-scoped Planner -> Architect -> Critic runtime synchronously [src/cli/ralplan.ts:18-23](). |
| `omx ralplan start --task <text>` | Initializes session-scoped ralplan state and starts consensus iteration [src/cli/ralplan.ts:20-23](). |
| `omx ralplan status` | Inspects current session-scoped planning phase, iteration, and verdicts [src/cli/ralplan.ts:21-23](). |
| `omx ralplan preflight --json` | Validates environment and Codex version support when native role routing is unavailable [src/cli/ralplan.ts:24-26](). |
| `omx ralplan advisory complete` | Closes a standalone Advisory generation and reconstructs review evidence digests [src/cli/ralplan.ts:29-30](). |

Sources:
- [src/cli/ralplan.ts:16-31]()

---

# Page: Workflow Modes: Ralph, Ultragoal, and Goal Workflows

# Workflow Modes: Ralph, Ultragoal, and Goal Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/autoresearch-goal.md](docs/autoresearch-goal.md)
- [docs/contracts/ralph-cancel-contract.md](docs/contracts/ralph-cancel-contract.md)
- [docs/contracts/ralph-state-contract.md](docs/contracts/ralph-state-contract.md)
- [docs/performance-goal.md](docs/performance-goal.md)
- [docs/qa/ralph-persistence-gate.md](docs/qa/ralph-persistence-gate.md)
- [docs/reference/ralph-parity-matrix.md](docs/reference/ralph-parity-matrix.md)
- [docs/ultragoal.md](docs/ultragoal.md)
- [plugins/oh-my-codex/skills/cancel/SKILL.md](plugins/oh-my-codex/skills/cancel/SKILL.md)
- [plugins/oh-my-codex/skills/performance-goal/SKILL.md](plugins/oh-my-codex/skills/performance-goal/SKILL.md)
- [plugins/oh-my-codex/skills/ultragoal/SKILL.md](plugins/oh-my-codex/skills/ultragoal/SKILL.md)
- [skills/autoresearch-goal/SKILL.md](skills/autoresearch-goal/SKILL.md)
- [skills/cancel/SKILL.md](skills/cancel/SKILL.md)
- [skills/performance-goal/SKILL.md](skills/performance-goal/SKILL.md)
- [skills/ultragoal/SKILL.md](skills/ultragoal/SKILL.md)
- [src/autoresearch/goal.ts](src/autoresearch/goal.ts)
- [src/cli/__tests__/autoresearch-goal.test.ts](src/cli/__tests__/autoresearch-goal.test.ts)
- [src/cli/__tests__/performance-goal.test.ts](src/cli/__tests__/performance-goal.test.ts)
- [src/cli/__tests__/ralph-goal-mode-contract.test.ts](src/cli/__tests__/ralph-goal-mode-contract.test.ts)
- [src/cli/__tests__/ralph.test.ts](src/cli/__tests__/ralph.test.ts)
- [src/cli/__tests__/ultragoal.test.ts](src/cli/__tests__/ultragoal.test.ts)
- [src/cli/autoresearch-goal.ts](src/cli/autoresearch-goal.ts)
- [src/cli/performance-goal.ts](src/cli/performance-goal.ts)
- [src/cli/ralph.ts](src/cli/ralph.ts)
- [src/cli/ultragoal.ts](src/cli/ultragoal.ts)
- [src/goal-workflows/__tests__/codex-goal-snapshot.test.ts](src/goal-workflows/__tests__/codex-goal-snapshot.test.ts)
- [src/goal-workflows/codex-goal-snapshot.ts](src/goal-workflows/codex-goal-snapshot.ts)
- [src/hooks/__tests__/notify-hook-ralph-resume.test.ts](src/hooks/__tests__/notify-hook-ralph-resume.test.ts)
- [src/performance-goal/artifacts.ts](src/performance-goal/artifacts.ts)
- [src/planning/__tests__/artifacts.test.ts](src/planning/__tests__/artifacts.test.ts)
- [src/planning/artifacts.ts](src/planning/artifacts.ts)
- [src/ralph/__tests__/completion-audit.test.ts](src/ralph/__tests__/completion-audit.test.ts)
- [src/team/__tests__/approved-execution.test.ts](src/team/__tests__/approved-execution.test.ts)
- [src/team/approved-execution.ts](src/team/approved-execution.ts)
- [src/ultragoal/__tests__/artifacts.test.ts](src/ultragoal/__tests__/artifacts.test.ts)
- [src/ultragoal/__tests__/docs-contract.test.ts](src/ultragoal/__tests__/docs-contract.test.ts)
- [src/ultragoal/artifacts.ts](src/ultragoal/artifacts.ts)

</details>



## Purpose and Scope

This page documents the tracked workflow modes in `oh-my-codex` (`omx`), focusing on `ralph`, `ultragoal`, `ultrawork`, and `ultraqa`. It details the mode state machine, state transitions, durable goal artifacts, completion audits, quality gates, and their interaction with upstream Codex goal primitives.

Sources: [src/cli/ralph.ts:1-42](), [src/ultragoal/artifacts.ts:1-24](), [docs/ultragoal.md:1-34]()

---

## Tracked Workflow Modes (`ralph`, `ultragoal`, `ultrawork`, `ultraqa`)

`oh-my-codex` orchestrates long-running agent workflows through persistent file-backed mode engines that coordinate with Codex CLI capabilities. 

- **Ralph (`omx ralph`)**: Manages durable task execution tied to PRD specifications stored in `.omx/prd.json` [src/cli/ralph.ts:17-36](). It enforces strict prerequisites such as verified user stories and architecture approvals before launch [src/cli/ralph.ts:85-109]().
- **Ultragoal (`omx ultragoal`)**: Implements repo-native multi-goal workflows layered over Codex goal mode artifacts [docs/ultragoal.md:1-3](). It maintains a long-range plan in file storage while Codex goal mode tracks the active thread focus [docs/ultragoal.md:3](). By default, new plans use **aggregate Codex goal mode**, assigning one stable pointer objective to Codex while OMX tracks individual story state (`G001`, `G002`, etc.) in durable JSON ledgers [docs/ultragoal.md:14-16]().
- **Ultrawork & Ultraqa**: High-throughput execution and quality-assurance workflow modes that leverage the state machine and hook dispatchers to ensure continuous task progression and rigorous review gates.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / Brief"] --> B["Ralph Task Execution"]
        A --> C["Ultragoal Durable Plan"]
    end

    subgraph "Code Entity Space"
        B --> D["src/cli/ralph.ts:isRalphPrdMode"]
        B --> E["src/cli/ralph.ts:assertRequiredRalphPrdJson"]
        C --> F["src/ultragoal/artifacts.ts:createUltragoalPlan"]
        C --> G["src/ultragoal/artifacts.ts:steerUltragoal"]
    end

    D --> H[".omx/prd.json"]
    E --> H
    F --> I[".omx/ultragoal/brief.md"]
    F --> J[".omx/ultragoal/goals.json"]
    F --> K[".omx/ultragoal/ledger.jsonl"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/cli/ralph.ts:17-124](), [src/ultragoal/artifacts.ts:1-108](), [docs/ultragoal.md:1-34]()

---

## Mode State Machine and Transitions

Ultragoal and goal-driven workflows progress through structured states (`pending`, `in_progress`, `complete`, `failed`, `review_blocked`, `needs_user_decision`) [src/ultragoal/artifacts.ts:30-30](). State transitions are recorded append-only in `ledger.jsonl` [docs/ultragoal.md:23-26]() and synchronized through checkpointing commands [src/cli/ultragoal.ts:40-48]().

```mermaid
graph TD
    Pending["pending"] -->|"omx ultragoal complete-goals"| InProgress["in_progress"]
    InProgress -->|"omx ultragoal checkpoint --status complete"| Complete["complete"]
    InProgress -->|"omx ultragoal checkpoint --status failed"| Failed["failed"]
    InProgress -->|"omx ultragoal checkpoint --status blocked"| ReviewBlocked["review_blocked"]
    Failed -->|"omx ultragoal complete-goals --retry-failed"| InProgress
    ReviewBlocked -->|"omx ultragoal record-review-blockers"| NeedsUser["needs_user_decision"]

    style Pending fill:none,stroke:#000,stroke-width:2px
    style InProgress fill:none,stroke:#000,stroke-width:2px
    style Complete fill:none,stroke:#000,stroke-width:2px
    style Failed fill:none,stroke:#000,stroke-width:2px
    style ReviewBlocked fill:none,stroke:#000,stroke-width:2px
    style NeedsUser fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/ultragoal/artifacts.ts:30-30](), [src/cli/ultragoal.ts:40-48](), [docs/ultragoal.md:62-84]()

---

## Goal Artifacts and Storage Layout

Ultragoal plans persist entirely within the `.omx/ultragoal/` directory [docs/ultragoal.md:19-26]():
- `brief.md`: Stores the original project or conversation brief [docs/ultragoal.md:23-23]().
- `goals.json`: Contains the `UltragoalPlan` structure, tracking version, creation/update timestamps, paths, mode (`aggregate` vs `per_story`), active goal identifier, and an array of `UltragoalItem` objects [src/ultragoal/artifacts.ts:177-191]().
- `ledger.jsonl`: Logs append-only events (`plan_created`, `goal_started`, `goal_resumed`, `goal_completed`, `goal_blocked`, `goal_failed`, `goal_retried`, `steering_accepted`, `steering_rejected`, `final_review_failed`, etc.) [src/ultragoal/artifacts.ts:193-225]().

In aggregate mode, `goals.json` stores `codexObjective`, pointing Codex to the durable plan state rather than forcing per-story thread goal transitions [docs/ultragoal.md:27-30]().

Key artifact management functions are defined in `src/ultragoal/artifacts.ts`:
- `createUltragoalPlan(cwd, options)`: Initializes brief, goals, and ledger files [src/ultragoal/__tests__/artifacts.test.ts:161-166]().
- `steerUltragoal(cwd, proposal)`: Validates and applies dynamic steering proposals (`add_subgoal`, `split_subgoal`, `reorder_pending`, `revise_pending_wording`, `annotate_ledger`, `mark_blocked_superseded`) [src/ultragoal/artifacts.ts:33-40]().
- `checkpointUltragoal(cwd, goalId, status, evidence, snapshot)`: Updates goal progress and records ledger entries [src/ultragoal/__tests__/artifacts.test.ts:15-15]().

Sources: [src/ultragoal/artifacts.ts:20-225](), [src/ultragoal/__tests__/artifacts.test.ts:160-173](), [docs/ultragoal.md:19-33]()

---

## Completion Audits and Quality Gates

When completing the final story in an Ultragoal plan, workflows undergo rigorous verification depending on strictness flags [docs/ultragoal.md:59-60]():
- **Ordinary Mode**: Requires targeted story verification and implementation evidence [docs/ultragoal.md:59-59]().
- **Strict Mode (`--strict`)**: Enforces a fail-closed cohort gate managed through `--quality-gate-json` [docs/ultragoal.md:59-60]():
  1. `ai-slop-cleaner`: Cleans generated slop on changed files [src/ultragoal/__tests__/artifacts.test.ts:45-47]().
  2. Post-cleaner verification (`npm test`, etc.) [src/ultragoal/__tests__/artifacts.test.ts:48-48]().
  3. Architecture invariant audit across brief and specifications [src/ultragoal/__tests__/artifacts.test.ts:58-63]().
  4. Independent `$code-review` gate requiring `APPROVE` recommendations and `CLEAR` architecture status from distinct `code-reviewer` and `architect` subagents [src/ultragoal/__tests__/artifacts.test.ts:49-56]().

If review checks fail or invariants are unproved, `update_goal` is withheld, and `omx ultragoal record-review-blockers` is required to persist blocker resolution items [docs/ultragoal.md:59-60]().

Sources: [src/ultragoal/__tests__/artifacts.test.ts:45-66](), [docs/ultragoal.md:59-60](), [skills/ultragoal/SKILL.md:64-77]()

---

## Codex Goal Integration & Snapshot Reconciliation

Because Codex CLI manages hidden thread goal state (`get_goal`, `create_goal`, `update_goal`), OMX cannot directly execute shell mutations on internal thread structures [docs/ultragoal.md:7-13](). Instead, `omx ultragoal complete-goals` prints model-facing handoffs instructing the active agent when to invoke tool APIs safely [src/cli/ultragoal.ts:58-61]().

Snapshot reconciliation utilities in `src/goal-workflows/codex-goal-snapshot.ts` parse active goal state and reconcile discrepancies between upstream Codex thread goals and local OMX progress ledgers [src/ultragoal/artifacts.ts:7-11]().

Sources: [src/goal-workflows/codex-goal-snapshot.ts:1-12](), [src/cli/ultragoal.ts:58-61](), [docs/ultragoal.md:7-17]()

---

# Page: Team Mode

# Team Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/team.test.ts](src/cli/__tests__/team.test.ts)
- [src/cli/team.ts](src/cli/team.ts)
- [src/team/__tests__/api-interop.test.ts](src/team/__tests__/api-interop.test.ts)
- [src/team/__tests__/notice-ledger.test.ts](src/team/__tests__/notice-ledger.test.ts)
- [src/team/__tests__/runtime.test.ts](src/team/__tests__/runtime.test.ts)
- [src/team/__tests__/scaling.test.ts](src/team/__tests__/scaling.test.ts)
- [src/team/__tests__/shutdown-fallback.test.ts](src/team/__tests__/shutdown-fallback.test.ts)
- [src/team/__tests__/state.test.ts](src/team/__tests__/state.test.ts)
- [src/team/__tests__/tmux-session.test.ts](src/team/__tests__/tmux-session.test.ts)
- [src/team/api-interop.ts](src/team/api-interop.ts)
- [src/team/notice-ledger.ts](src/team/notice-ledger.ts)
- [src/team/runtime.ts](src/team/runtime.ts)
- [src/team/scaling.ts](src/team/scaling.ts)
- [src/team/state.ts](src/team/state.ts)
- [src/team/state/tasks.ts](src/team/state/tasks.ts)
- [src/team/state/types.ts](src/team/state/types.ts)
- [src/team/tmux-session.ts](src/team/tmux-session.ts)

</details>



## Purpose and Scope

Team Mode is the parallel multi-agent execution system in `oh-my-codex` that enables multiple agents (workers) to collaborate on a shared task list within a single tmux session. It provides a robust orchestration layer that coordinates durable workers across split panes, managing task distribution, inter-agent communication, and lifecycle transitions [src/cli/team.ts:31-35](). 

This mode is designed for durable, stateful coordination that survives beyond a single reasoning burst, supporting mixed CLI engines (Codex, Claude, Gemini) and isolated git worktrees [src/team/state.ts:82-140]().

For details on specific subsystems, see the child pages:
- [Team Architecture](#5.1)
- [Team Lifecycle](#5.2)
- [Worker Launch and Model Resolution](#5.3)
- [Team State Management](#5.4)
- [tmux Integration](#5.5)
- [Worker Communication](#5.6)

---

## Core Architecture

Team mode implements a **dual-plane architecture** that separates process management (Control Plane) from state persistence (Data Plane) [src/team/tmux-session.ts:67-102](), [src/team/state.ts:82-123]().

- **Control Plane (tmux):** Manages the lifecycle of worker processes via `tmux-session.ts`, handles low-latency notifications via `tmux send-keys`, and provides the visual interface for the human operator [src/team/tmux-session.ts:36-49]().
- **Data Plane (Filesystem):** Maintains the source of truth for task states, worker identities, and communication mailboxes within the `.omx/state/team/` directory [src/team/state.ts:1-7](), [src/team/api-interop.ts:1-61]().

For details, see [Team Architecture](#5.1).

### Team Mode System Diagram

```mermaid
graph TB
    subgraph "Control Plane (tmux-session.ts)"
        Leader["Leader Pane"]
        W1["Worker-1 Pane"]
        W2["Worker-2 Pane"]
        HUD["HUD Pane"]
    end

    subgraph "Data Plane (state.ts)"
        Config["config.json"]
        Manifest["manifest.v2.json"]
        Tasks["tasks/"]
        Mailbox["mailbox/"]
        Workers["workers/"]
    end

    subgraph "Runtime Orchestration (runtime.ts)"
        Start["startTeam()"]
        Monitor["monitorTeam()"]
        API["executeTeamApiOperation()"]
    end

    Start -->|creates| Config
    Start -->|spawns| W1
    Monitor -->|polls| Tasks
    Monitor -->|triggers| W1
    W1 -->|updates| Workers
    W1 -->|sends| Mailbox
    API -->|mutates| Tasks
```

**Sources:** [src/team/runtime.ts:5-10](), [src/team/tmux-session.ts:67-102](), [src/team/state.ts:82-123](), [src/team/api-interop.ts:99-133]()

### Team API and Interop Map

This diagram associates natural language operations with the underlying code entities in `api-interop.ts` and `state.ts`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SendMsg[""send-message""]
        ClaimTask[""claim-task""]
        UpdateStatus[""update-worker-status""]
    end

    subgraph "Code Entity Space"
        Op_SM["TEAM_API_OPERATIONS: 'send-message'"]
        Op_CT["TEAM_API_OPERATIONS: 'claim-task'"]
        Func_SM["executeTeamApiOperation()"]
        Func_CT["teamClaimTask()"]
        Data_Task["WorkerStatus"]
    end

    SendMsg --> Op_SM
    ClaimTask --> Op_CT
    Op_SM --> Func_SM
    Op_CT --> Func_CT
    UpdateStatus --> Data_Task
```

**Sources:** [src/team/api-interop.ts:99-135](), [src/team/state.ts:150-156]()

---

## Team Lifecycle

The team lifecycle follows a structured progression managed by `runtime.ts`: initialization, worker bootstrap, execution phases, worktree allocation, and graceful shutdown with gates and commit hygiene [src/team/runtime.ts:34-40](). 

For details, see [Team Lifecycle](#5.2).

**Sources:** [src/team/runtime.ts:34-40](), [src/team/__tests__/runtime.test.ts:34-54]()

---

## Worker Launch and Model Resolution

Team workers can be launched using different CLI engines (`codex`, `claude`, `gemini`) with dedicated model contracts, reasoning effort allocations, role routing, and launch arguments [src/team/tmux-session.ts:51-102](), [src/team/model-contract.ts:1-153]().

For details, see [Worker Launch and Model Resolution](#5.3).

**Sources:** [src/team/tmux-session.ts:51-102](), [src/team/model-contract.ts:1-153]()

---

## Team State Management

Team state is maintained via durable configuration files, manifests, tasks, worker registries, a claim system, notice ledgers, and atomic transactions [src/team/state.ts:82-140](), [src/team/state/tasks.ts:1-16]().

For details, see [Team State Management](#5.4).

**Sources:** [src/team/state.ts:82-140](), [src/team/state/tasks.ts:1-16]()

---

## tmux Integration

tmux integration handles pane management, session creation, pane ownership/authority proofs, worker isolation, and the tmux hook engine [src/team/tmux-session.ts:67-118]().

For details, see [tmux Integration](#5.5).

**Sources:** [src/team/tmux-session.ts:67-118]()

---

## Worker Communication

Inter-agent communication is powered by a mailbox system, dispatch queues, the CLI-first API (`omx team api`), MCP communication tools, idle nudges, and reliable message delivery [src/team/mcp-comm.ts:1-116](), [src/team/api-interop.ts:99-135]().

For details, see [Worker Communication](#5.6).

**Sources:** [src/team/mcp-comm.ts:1-116](), [src/team/api-interop.ts:99-135]()

---

# Page: Team Architecture

# Team Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/team-decompose.test.ts](src/cli/__tests__/team-decompose.test.ts)
- [src/cli/__tests__/team.test.ts](src/cli/__tests__/team.test.ts)
- [src/cli/team.ts](src/cli/team.ts)
- [src/team/__tests__/allocation-policy.test.ts](src/team/__tests__/allocation-policy.test.ts)
- [src/team/__tests__/api-interop.test.ts](src/team/__tests__/api-interop.test.ts)
- [src/team/__tests__/notice-ledger.test.ts](src/team/__tests__/notice-ledger.test.ts)
- [src/team/__tests__/rebalance-policy.test.ts](src/team/__tests__/rebalance-policy.test.ts)
- [src/team/__tests__/runtime.test.ts](src/team/__tests__/runtime.test.ts)
- [src/team/__tests__/scaling.test.ts](src/team/__tests__/scaling.test.ts)
- [src/team/__tests__/shutdown-fallback.test.ts](src/team/__tests__/shutdown-fallback.test.ts)
- [src/team/__tests__/state.test.ts](src/team/__tests__/state.test.ts)
- [src/team/__tests__/tmux-session.test.ts](src/team/__tests__/tmux-session.test.ts)
- [src/team/allocation-policy.ts](src/team/allocation-policy.ts)
- [src/team/api-interop.ts](src/team/api-interop.ts)
- [src/team/notice-ledger.ts](src/team/notice-ledger.ts)
- [src/team/runtime.ts](src/team/runtime.ts)
- [src/team/scaling.ts](src/team/scaling.ts)
- [src/team/state.ts](src/team/state.ts)
- [src/team/state/tasks.ts](src/team/state/tasks.ts)
- [src/team/state/types.ts](src/team/state/types.ts)
- [src/team/tmux-session.ts](src/team/tmux-session.ts)

</details>



## Purpose and Scope

This page documents the architectural design of the OMX team mode: a parallel multi-agent execution system that coordinates independent Codex, Claude, or Gemini CLI workers through a combination of tmux process management and file-based state synchronization. The architecture separates the **Control Plane** (tmux process management), **Data Plane** (durable state files), and **Communication Layer** (CLI-first interop) to provide fault-tolerant coordination without requiring a database or network services.

For lifecycle management details (initialization, execution phases, shutdown gates), see **5.2. Team Lifecycle**. For worker-specific bootstrapping and launch arguments, see **5.3. Worker Launch and Model Resolution**. For state file operations and locking, see **5.4. Team State Management**.

Sources: [src/team/runtime.ts:1-96](), [src/team/state.ts:1-70]()

## Architectural Overview: Three-Layer Separation

Team mode implements a three-layer separation of concerns that enables fault-tolerant coordination with minimal runtime dependencies:

| Layer | Responsibility | Key Components |
|-------|---------------|----------------|
| **Control Plane** | Process isolation, lifecycle management, worker visibility | `src/team/tmux-session.ts`, `TeamSession`, `runTmux()` |
| **Data Plane** | Durable coordination state, atomic operations, crash recovery | `.omx/state/team/{name}/` hierarchy, `src/team/state.ts`, `src/team/team-ops.ts` |
| **Communication** | Message delivery with progressive fallback strategy | `src/team/api-interop.ts`, `src/team/mcp-comm.ts`, `src/team/worker-bootstrap.js` |

Sources: [src/team/runtime.ts:7-124](), [src/team/state.ts:1-54](), [src/team/api-interop.ts:99-135]()

### System Entity Map (Natural Language to Code)

The following diagram bridges conceptual system names with the specific code entities and file paths that implement them.

**Diagram: System Entity Mapping**
```mermaid
graph TB
    subgraph ControlPlane["Control Plane (Process)"]
        TmuxSess["src/team/tmux-session.ts"]
        WorkerProc["TeamSession"]
        TmuxHelper["spawnSync('tmux', ...)"]
    end
    
    subgraph DataPlane["Data Plane (Persistence)"]
        StateRoot["resolveCanonicalTeamStateRoot()"]
        TeamOps["src/team/state.ts"]
        TaskFile["TeamTask"]
        Mailbox["teamListMailbox()"]
    end
    
    subgraph CommLayer["Communication Layer (API)"]
        CLI_API["executeTeamApiOperation()"]
        Queue["queueInboxInstruction()"]
        Dispatcher["enqueueDispatchRequest()"]
        Bootstrap["src/team/worker-bootstrap.ts"]
    end
    
    CLI_API -->|"interacts via"| TeamOps
    TeamOps -->|"writes to"| StateRoot
    Dispatcher -->|"notifies via"| TmuxHelper
    Bootstrap -->|"generates"| Inbox["inbox.md"]
```
Sources: [src/team/runtime.ts:7-124](), [src/team/state.ts:1-54](), [src/team/api-interop.ts:1-61]()

## Control Plane: Process Management

### Interactive Mode (tmux)
In interactive mode, the team runtime creates a split-pane layout within the current tmux window. The system uses specialized detection to ensure the leader pane is never targeted by worker cleanup routines `src/team/state.ts:100-103`. It also manages a specialized HUD pane spawned below the leader column for real-time status monitoring `src/team/state.ts:104-107`.

**Diagram: tmux Topology**
```mermaid
graph TB
    subgraph TmuxWindow["Tmux Window"]
        LeaderPane["Leader Pane (Original Shell)"]
        WorkerStack["Worker Stack (Stacked Panes)"]
        HUDPane["HUD Pane (omx hud)"]
    end
    
    LeaderPane -->|"split-window"| WorkerStack
    LeaderPane -->|"split-window"| HUDPane
    
    WorkerStack -->|"Worker 1"| W1["Pane (codex/claude/gemini)"]
    WorkerStack -->|"Worker 2"| W2["Pane (codex/claude/gemini)"]
```
Sources: [src/team/tmux-session.ts:67-102](), [src/team/state.ts:82-123]()

### Prompt Mode (Non-tmux)
When `worker_launch_mode` in `TeamConfig` is set to `prompt`, workers launch as detached child processes `src/team/state.ts:86-86`. This is used in CI or environments where tmux is unavailable. The leader process maintains process metadata including PIDs in `WorkerInfo` `src/team/state.ts:126-141`.

Sources: [src/team/state.ts:82-141]()

## Data Plane: File-Based State

All team coordination state persists under a canonical state root resolved via `resolveCanonicalTeamStateRoot()` `src/team/state.ts:72-72`. This ensures workers in different worktrees still coordinate through a shared hierarchy.

### Team State Directory Structure
The state is organized into a rigid hierarchy to support atomic operations:
- `.omx/state/team/{name}/config.json`: Team metadata & worker registry `src/team/state.ts:82-123`.
- `.omx/state/team/{name}/tasks/`: Individual `TeamTask` JSON files `src/team/state.ts:157-179`.
- `.omx/state/team/{name}/workers/`: Per-worker identity, status, and heartbeats `src/team/state.ts:126-156`.
- `.omx/state/team/{name}/mailbox/`: Message queues for worker-to-worker communication `src/team/state.ts:18-24`.
- `.omx/state/team/{name}/dispatch/`: Notification request queue for the hook engine `src/team/state.ts:26-35`.

Sources: [src/team/state.ts:1-183](), [src/team/state-root.ts:1-10]()

### Atomic Operations and Locking
State mutations prefer atomic operations via `writeAtomic` `src/team/state.ts:39-39` to prevent partial reads. Concurrency is managed through directory-based locks, including specialized locks for scaling (`withScalingLock`), task claims (`withTaskClaimLock`), and mailboxes (`withMailboxLock`) `src/team/state.ts:52-56`.

Sources: [src/team/state.ts:35-56]()

## Leader-Worker Model

The architecture enforces a strict hierarchy where the Leader orchestrates and Workers execute.

### Leader Responsibilities
- **Initialization**: Invokes `initTeamState` to set up the directory structure and initial configuration `src/team/state.ts:10-15`.
- **Staffing**: Resolves worker counts and roles `src/team/state.ts:82-90`.
- **Monitoring**: Periodically reads `WorkerHeartbeat` and `WorkerStatus` to detect stalls `src/team/state.ts:35-36`.

### Worker Responsibilities
- **Task Claiming**: Workers must use `claim-task` to acquire a task claim before starting work `src/team/api-interop.ts:109-109`.
- **Status Reporting**: Workers update their own `WorkerStatus` via the API `src/team/api-interop.ts:115-115`.
- **Protocol Adherence**: Workers follow the bootstrap protocol, reading an inbox and sending a startup acknowledgment to the leader `src/team/worker-bootstrap.ts:1-136`.

Sources: [src/team/state.ts:126-156](), [src/team/api-interop.ts:99-135]()

## Communication Layer: CLI-First Protocol

The **critical architectural decision** in OMX is the "CLI-First" model. Workers do not use internal JS APIs directly; they invoke `omx team api` operations (`executeTeamApiOperation`) to interact with the team state.

### omx team api Operations
The team runtime provides a rich set of operations defined in `src/team/api-interop.ts`:

| Operation Category | Examples |
|--------------------|----------|
| **Messaging** | `send-message`, `broadcast`, `mailbox-list` |
| **Task Lifecycle** | `claim-task`, `transition-task-status`, `release-task-claim` |
| **Worker State** | `update-worker-heartbeat`, `read-worker-status` |
| **Monitoring** | `read-monitor-snapshot`, `get-summary` |

Sources: [src/team/api-interop.ts:99-135](), [src/team/state.ts:1-50]()

### Progressive Notification Fallback
The system implements a delivery system that prioritizes the state-first protocol:
1. **Durable Write**: The message is written to the recipient's mailbox JSON or worker inbox `src/team/api-interop.ts:44-44`.
2. **Dispatch Enqueue**: A dispatch request is added to the queue to notify the worker `src/team/state.ts:26-30`.
3. **Protocol Enforcement**: Workers resolve canonical team state root across worktrees to ensure communication consistency `src/team/state-root.ts:1-10`.

Sources: [src/team/api-interop.ts:1-61](), [src/team/state.ts:25-35]()

## Dynamic Scaling

The system supports mid-session adjustments to the team size (`scale_up` and `scale_down`).
- **Worker Registry**: The `TeamConfig` maintains a monotonic counter `next_worker_index` to ensure unique worker naming during scaling `src/team/state.ts:114-115`.
- **Draining State**: Workers can be transitioned to a `draining` status, signaling they should finish current work but not claim new tasks `src/team/state.ts:150-151`.

Sources: [src/team/scaling.ts:1-61](), [src/team/state.ts:114-156]()

---

# Page: Team Lifecycle

# Team Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agents.html](docs/agents.html)
- [docs/contracts/team-runtime-state-contract.md](docs/contracts/team-runtime-state-contract.md)
- [docs/getting-started.html](docs/getting-started.html)
- [docs/index.html](docs/index.html)
- [skills/team/SKILL.md](skills/team/SKILL.md)
- [skills/worker/SKILL.md](skills/worker/SKILL.md)
- [src/hooks/__tests__/notify-hook-team-worker-fail-closed.test.ts](src/hooks/__tests__/notify-hook-team-worker-fail-closed.test.ts)
- [src/scripts/notify-hook/__tests__/team-worker-posttooluse.test.ts](src/scripts/notify-hook/__tests__/team-worker-posttooluse.test.ts)
- [src/scripts/notify-hook/team-worker-posttooluse.ts](src/scripts/notify-hook/team-worker-posttooluse.ts)
- [src/team/__tests__/commit-hygiene.test.ts](src/team/__tests__/commit-hygiene.test.ts)
- [src/team/__tests__/events.test.ts](src/team/__tests__/events.test.ts)
- [src/team/__tests__/phase-controller.test.ts](src/team/__tests__/phase-controller.test.ts)
- [src/team/__tests__/runtime-cli.test.ts](src/team/__tests__/runtime-cli.test.ts)
- [src/team/__tests__/runtime.test.ts](src/team/__tests__/runtime.test.ts)
- [src/team/__tests__/scaling.test.ts](src/team/__tests__/scaling.test.ts)
- [src/team/__tests__/state.test.ts](src/team/__tests__/state.test.ts)
- [src/team/__tests__/tmux-session.test.ts](src/team/__tests__/tmux-session.test.ts)
- [src/team/__tests__/worker-bootstrap.test.ts](src/team/__tests__/worker-bootstrap.test.ts)
- [src/team/__tests__/worktree.test.ts](src/team/__tests__/worktree.test.ts)
- [src/team/commit-hygiene.ts](src/team/commit-hygiene.ts)
- [src/team/contracts.ts](src/team/contracts.ts)
- [src/team/phase-controller.ts](src/team/phase-controller.ts)
- [src/team/runtime-cli.ts](src/team/runtime-cli.ts)
- [src/team/runtime.ts](src/team/runtime.ts)
- [src/team/scaling.ts](src/team/scaling.ts)
- [src/team/state.ts](src/team/state.ts)
- [src/team/state/events.ts](src/team/state/events.ts)
- [src/team/state/monitor.ts](src/team/state/monitor.ts)
- [src/team/state/tasks.ts](src/team/state/tasks.ts)
- [src/team/state/types.ts](src/team/state/types.ts)
- [src/team/tmux-session.ts](src/team/tmux-session.ts)
- [src/team/worker-bootstrap.ts](src/team/worker-bootstrap.ts)
- [src/team/worktree.ts](src/team/worktree.ts)
- [src/verification/__tests__/verifier.test.ts](src/verification/__tests__/verifier.test.ts)
- [src/verification/verifier.ts](src/verification/verifier.ts)

</details>



## Purpose and Scope

This page documents the complete lifecycle of team mode operations from initialization through shutdown with safety gates. It covers the runtime orchestration functions that manage team state transitions: `startTeam`, `monitorTeam`, `assignTask`, `shutdownTeam`, and `resumeTeam` [src/team/__tests__/runtime.test.ts:34-40](), [src/team/runtime.ts:218-390](), [src/team/runtime.ts:654-750]().

The lifecycle is built around a leader-worker model where the leader (orchestrator) manages the control plane via file-based state in `.omx/state/team/` and the data plane via tmux pane manipulation [src/team/tmux-session.ts:67-102](), [src/team/state.ts:82-123]().

---

## Lifecycle State Machine

Teams progress through distinct operational states, managed by the runtime functions in `src/team/runtime.ts` and `src/team/state.ts`.

Title: Team Mode State Transitions
```mermaid
stateDiagram-v2
    [*] --> Validating: "omx team start"
    Validating --> Initializing: "Preconditions pass"
    Validating --> [*]: "Error: nested team, no tmux, conflict"
    
    Initializing --> Bootstrapping: "State files written"
    Initializing --> RollingBack: "Init failure"
    
    Bootstrapping --> Running: "Workers ready, inboxes delivered"
    Bootstrapping --> RollingBack: "Worker spawn fail"
    
    Running --> Running: "monitorTeam polls"
    Running --> TaskAssignment: "assignTask called"
    Running --> Scaling: "scaleUp/scaleDown"
    Running --> ShuttingDown: "shutdownTeam called"
    
    TaskAssignment --> Running: "Task claimed, inbox delivered"
    
    Scaling --> Running: "Workers added/drained"
    
    ShuttingDown --> AckCollection: "Shutdown request sent"
    AckCollection --> ForceKill: "Timeout or all acks received"
    AckCollection --> [*]: "Rejection + !force"
    
    ForceKill --> Cleanup: "Workers killed"
    Cleanup --> [*]: "State removed"
    
    RollingBack --> [*]: "Partial state cleaned"
    
    note right of Validating
        Checks:
        - No nested team context
        - tmux available
        - Leader session conflict
    end note
```

Sources: [src/team/runtime.ts:218-390](), [src/team/runtime.ts:654-750](), [src/team/state.ts:82-123]()

---

## Team Initialization: startTeam

The initialization sequence validates preconditions, initializes state, creates the tmux session, and bootstraps workers [src/team/runtime.ts:218-390]().

### Function Signature

The entry point accepts team naming, worker counts, initial task arrays, and workspace configuration [src/team/runtime.ts:218-232]().

### Initialization Flow (Code Entity Space)

This diagram maps the natural language initialization sequence to the specific functions and files that implement it.

Title: startTeam Code Entity Flow
```mermaid
sequenceDiagram
    participant CLI as "omx team"
    participant runtime as "src/team/runtime.ts"
    participant ops as "src/team/team-ops.ts"
    participant tmux as "src/team/tmux-session.ts"
    participant boot as "src/team/worker-bootstrap.ts"
    
    CLI->>runtime: "startTeam()"
    runtime->>ops: "initTeamState()"
    ops-->>runtime: "config.json created"
    
    loop "Task Creation"
        runtime->>ops: "createStateTask()"
    end
    
    runtime->>tmux: "createTeamSession()"
    tmux-->>runtime: "Session name & Pane IDs"
    
    loop "Worker Bootstrap"
        runtime->>ops: "writeWorkerIdentity()"
        runtime->>tmux: "waitForWorkerReady()"
        runtime->>boot: "generateInitialInbox()"
        runtime->>tmux: "sendToWorker()"
    end
    
    runtime-->>CLI: "TeamRuntime object"
```

Sources: [src/team/runtime.ts:218-390](), [src/team/runtime.ts:10-103](), [src/team/tmux-session.ts:28-102](), [src/team/worker-bootstrap.ts:129-136]()

### Validation Guards

| Guard | Check | Error Handling | Reference |
|-------|-------|----------------|-----------|
| **Nested Team** | `process.env.OMX_TEAM_WORKER` | Disallows nested team execution | [src/team/runtime.ts:223-226]() |
| **tmux Available** | `isTmuxAvailable()` | Requires active tmux runtime | [src/team/tmux-session.ts:33](), [src/team/runtime.ts:228-230]() |
| **Inside tmux** | `process.env.TMUX` | Requires running inside a tmux client context | [src/team/tmux-session.ts:14](), [src/team/runtime.ts:232-234]() |
| **Leader Conflict** | `getTeamTmuxSessions()` | Prevents leader session collisions | [src/team/runtime.ts:239-242]() |

Sources: [src/team/runtime.ts:223-242](), [src/team/tmux-session.ts:13-15]()

---

## Worker Bootstrap

Once a worker pane is spawned, it is initialized with worker-specific instructions and identity files [src/team/worker-bootstrap.ts:33-157]().

### Instruction Injection
The runtime generates worker runtime configuration and overlays (`root-agents.md`) containing:
- **Worker Identity**: Team name, worker name, role assignment, and state root paths [src/team/worker-bootstrap.ts:58-70]().
- **Protocol Instructions**: Directions to load worker skills and send startup acknowledgments (`ACK`) to the leader [src/team/worker-bootstrap.ts:75-84]().
- **Coordination Heuristics**: Guidance on claim-safe lifecycle APIs (`omx team api claim-task`, `omx team api transition-task-status`) and message protocols [src/team/worker-bootstrap.ts:85-104]().

### Startup ACK
Workers send an explicit startup confirmation message to the `leader-fixed` mailbox before taking tasks [src/team/worker-bootstrap.ts:83](). The leader tracks these acknowledgments to verify worker readiness [skills/team/SKILL.md:23-26]().

Sources: [src/team/worker-bootstrap.ts:33-157](), [skills/team/SKILL.md:12-36]()

---

## Team Monitoring: monitorTeam

The monitoring loop polls team state files and worker heartbeats to construct a consolidated snapshot [src/team/runtime.ts:173-204]().

### Snapshot Structure

The monitoring snapshot tracks operational metrics:
- **Phase**: Current team execution phase (`team-plan`, `team-exec`, etc.) [src/team/runtime.ts:175]()
- **Workers**: Array of worker statuses, PIDs, and heartbeats [src/team/runtime.ts:176-183]()
- **Tasks**: Aggregated task counts across pending, in-progress, completed, and failed states [src/team/runtime.ts:184-192]()
- **Dead Workers**: Workers whose backing tmux panes have terminated unexpectedly [src/team/runtime.ts:194]()

Sources: [src/team/runtime.ts:173-204]()

---

## Dynamic Scaling

Dynamic scaling allows adding (`scaleUp`) or draining and removing (`scaleDown`) workers mid-session [src/team/scaling.ts:1-11](). It is gated behind `OMX_TEAM_SCALING_ENABLED=1` [src/team/scaling.ts:147-155]().

### scaleUp Flow

1. **Lock Acquisition**: Acquires scaling locks via `withScalingLock` to prevent race conditions [src/team/scaling.ts:42](), [src/team/scaling.ts:221]() (internal ref).
2. **Index Resolution**: Allocates the next monotonic worker index from `config.json` to guarantee unique worker naming [src/team/state.ts:114-115](), [src/team/scaling.ts:234]() (internal ref).
3. **Worktree Provisioning**: Creates an isolated git worktree if operating in worktree mode [src/team/scaling.ts:89-96]().
4. **Tmux Pane Creation**: Spawns a new tmux pane and executes the worker bootstrap script [src/team/tmux-session.ts:22](), [src/team/scaling.ts:272-282]() (internal ref).

### scaleDown Flow

1. **Drain State**: Transitions targeted worker status to `draining` [src/team/scaling.ts:420]() (internal ref).
2. **Task Verification**: Waits until active task assignments are cleared [src/team/scaling.ts:425]() (internal ref).
3. **Pane Teardown**: Kills the corresponding tmux pane and cleans up associated state files via `teardownWorkerPanes` [src/team/tmux-session.ts:39](), [src/team/scaling.ts:437-447]() (internal ref).

Sources: [src/team/scaling.ts:1-155](), [src/team/scaling.ts:196-457](), [src/team/state.ts:114-115]()

---

## Team Shutdown: shutdownTeam

The shutdown sequence executes a cooperative Request-Ack protocol before enforcing cleanup [src/team/runtime.ts:654-750]().

### Shutdown Protocol (Code Entity Space)

Title: shutdownTeam Protocol Flow
```mermaid
sequenceDiagram
    participant runtime as "src/team/runtime.ts"
    participant ops as "src/team/team-ops.ts"
    participant tmux as "src/team/tmux-session.ts"
    participant worker as "Worker Process"
    
    runtime->>ops: "writeShutdownRequest()"
    runtime->>tmux: "sendToWorker(shutdown_inbox)"
    
    Note over worker: Process shutdown inbox
    worker->>ops: "writeShutdownAck(accept)"
    
    loop "Ack Collection"
        runtime->>ops: "readShutdownAck()"
    end
    
    runtime->>tmux: "killWorkerByPaneIdAsync()"
    runtime->>ops: "cleanupTeamState()"
```

Sources: [src/team/runtime.ts:654-750](), [src/team/runtime.ts:82-83](), [src/team/tmux-session.ts:44]()

### Shutdown Gates

The shutdown handler accepts a `force` parameter:
- **Graceful (`force: false`)**: Waits for worker acknowledgments. If a worker rejects shutdown or fails to ack within the timeout window, shutdown is halted [src/team/runtime.ts:709-715]().
- **Forced (`force: true`)**: Bypasses rejections and directly terminates worker panes and cleans up team state files [src/team/runtime.ts:730-748]().

Sources: [src/team/runtime.ts:709-748]()

---

## Resume Logic

The `resumeTeam` function re-establishes control over an existing team session without wiping out task or mailbox states [src/team/runtime.ts:755-772]().

1. **Identity Sanitization**: Normalizes team identity using `sanitizeTeamName` [src/team/tmux-session.ts:12](), [src/team/runtime.ts:756]().
2. **Configuration Load**: Reads `config.json` from the team state directory [src/team/runtime.ts:757]().
3. **Session Verification**: Validates live tmux sessions via `listTeamSessions()` [src/team/tmux-session.ts:45](), [src/team/runtime.ts:761-763]().
4. **Runtime Binding**: Returns a hydrated `TeamRuntime` descriptor for ongoing monitoring and task dispatch [src/team/runtime.ts:766-771]().

Sources: [src/team/runtime.ts:755-772](), [src/team/tmux-session.ts:12-45]()

---

# Page: Worker Launch and Model Resolution

# Worker Launch and Model Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prompt-guidance-fragments/leader-specialist-routing.md](docs/prompt-guidance-fragments/leader-specialist-routing.md)
- [docs/qa/research-specialist-eval-surface-2026-04-18.md](docs/qa/research-specialist-eval-surface-2026-04-18.md)
- [docs/reference/omx-config-schema-routing.md](docs/reference/omx-config-schema-routing.md)
- [docs/shared/agent-tiers.md](docs/shared/agent-tiers.md)
- [prompts/researcher.md](prompts/researcher.md)
- [src/agents/__tests__/definitions.test.ts](src/agents/__tests__/definitions.test.ts)
- [src/agents/__tests__/native-config.test.ts](src/agents/__tests__/native-config.test.ts)
- [src/agents/definitions.ts](src/agents/definitions.ts)
- [src/agents/native-config.ts](src/agents/native-config.ts)
- [src/autopilot/__tests__/planner-routing.test.ts](src/autopilot/__tests__/planner-routing.test.ts)
- [src/autopilot/planner-routing.ts](src/autopilot/planner-routing.ts)
- [src/cli/__tests__/doctor-spark-routing.test.ts](src/cli/__tests__/doctor-spark-routing.test.ts)
- [src/config/__tests__/models.test.ts](src/config/__tests__/models.test.ts)
- [src/config/models.ts](src/config/models.ts)
- [src/hooks/__tests__/prompt-guidance-wave-two.test.ts](src/hooks/__tests__/prompt-guidance-wave-two.test.ts)
- [src/team/__tests__/followup-planner.test.ts](src/team/__tests__/followup-planner.test.ts)
- [src/team/__tests__/model-contract.test.ts](src/team/__tests__/model-contract.test.ts)
- [src/team/__tests__/role-router.test.ts](src/team/__tests__/role-router.test.ts)
- [src/team/followup-planner.ts](src/team/followup-planner.ts)
- [src/team/model-contract.ts](src/team/model-contract.ts)
- [src/team/role-router.ts](src/team/role-router.ts)
- [src/utils/__tests__/agents-model-table.test.ts](src/utils/__tests__/agents-model-table.test.ts)
- [src/utils/agents-model-table.ts](src/utils/agents-model-table.ts)

</details>



This page explains how the team mode orchestrator selects the CLI executable (`codex`, `claude`, or `gemini`) for each worker, resolves model flags through a multi-tier precedence hierarchy, and allocates reasoning effort based on worker roles and capability classes.

---

## Overview

Team workers are launched as independent CLI processes within dedicated tmux panes. To ensure consistent behavior across the team while allowing for specialized roles, the system resolves several parameters before spawning:

1.  **CLI Selection**: Determining the binary to execute (`codex`, `claude`, or `gemini`) based on environment or model name [src/team/tmux-session.ts:106-108](), [src/team/tmux-session.ts:123-128]().
2.  **Model Resolution**: Selecting the specific LLM model string via a strict precedence hierarchy [src/team/model-contract.ts:193-203](), [src/config/models.ts:207-210]().
3.  **Reasoning Allocation**: Injecting `model_reasoning_effort` (`low`, `medium`, `high`, `xhigh`) based on the agent's defined role and `.omx-config.json` overrides [src/team/model-contract.ts:25-25](), [src/config/models.ts:170-177]().
4.  **Launch Argument Normalization**: Inheriting safety and bypass flags from the leader while deduplicating conflicting arguments [src/team/model-contract.ts:151-160]().

Sources: [src/team/model-contract.ts:193-203](), [src/team/tmux-session.ts:123-128](), [src/config/models.ts:207-210]()

---

## CLI Selection

### Resolution Precedence

The orchestrator determines which CLI to launch for a worker using priority checks defined in tmux session management routines.

Title: CLI Selection: Worker Launch Precedence
```mermaid
graph TD
    [Start] --> [CheckIdentity]
    [CheckIdentity] -- "Identity exists" --> [UsePersisted]
    [CheckIdentity] -- "New worker" --> [CheckMap]
    [CheckMap] -- "Index match" --> [UseMap]
    [CheckMap] -- "No match" --> [CheckGlobal]
    [CheckGlobal] -- "Set" --> [UseGlobal]
    [CheckGlobal] -- "Not set" --> [AutoDetect]
    
    [AutoDetect] -- "Model has 'claude'" --> [UseClaude]
    [AutoDetect] -- "Model has 'gemini'" --> [UseGemini]
    [AutoDetect] -- "Otherwise" --> [DefaultCodex]
    
    [UsePersisted] --> [Spawn]
    [UseMap] --> [Spawn]
    [UseGlobal] --> [Spawn]
    [UseClaude] --> [Spawn]
    [UseGemini] --> [Spawn]
    [DefaultCodex] --> [Spawn]

    subgraph "Logic Nodes"
        [CheckIdentity]["1. Check Worker Identity<br/>(teamReadWorkerStatus)"]
        [CheckMap]["2. Check OMX_TEAM_WORKER_CLI_MAP<br/>(Index-based lookup)"]
        [CheckGlobal]["3. Check OMX_TEAM_WORKER_CLI<br/>(Global override)"]
        [AutoDetect]["4. Auto-detect via resolveTeamWorkerCli"]
        [Spawn]["spawnPlatformCommandSync"]
    end
```

Sources: [src/team/tmux-session.ts:62-66](), [src/team/tmux-session.ts:123-128](), [src/team/runtime.ts:14-16]()

### Environment Configuration

| Variable | Format | Description |
| :--- | :--- | :--- |
| `OMX_TEAM_WORKER_CLI` | `auto \| codex \| claude \| gemini` | Forces a specific CLI for all workers. [src/team/tmux-session.ts:62-62]() |
| `OMX_TEAM_WORKER_CLI_MAP` | `codex,claude,auto` | Comma-separated list mapping worker index to CLI. [src/team/tmux-session.ts:63-63]() |

If `auto` is selected (default), `resolveTeamWorkerCli` inspects the resolved model string. If the string contains `claude` or `gemini`, it switches the CLI; otherwise, it defaults to `codex` [src/team/tmux-session.ts:62-63]().

Sources: [src/team/tmux-session.ts:62-66](), [src/team/tmux-session.ts:123-128]()

---

## Model Resolution Hierarchy

### Multi-Tier Precedence

Worker models are resolved in `resolveTeamWorkerLaunchArgs` using a "Last-One-Wins" approach across three tiers [src/team/model-contract.ts:193-203]():

| Tier | Source | Priority |
| :--- | :--- | :--- |
| **1. Explicit** | `existingRaw` (from `OMX_TEAM_WORKER_LAUNCH_ARGS`) | Highest |
| **2. Inherited** | `inheritedArgs` (from Leader CLI) | Medium |
| **3. Fallback** | `fallbackModel` (Role-based default) | Lowest |

Title: Natural Language Space to Code Entity Space: Model Resolution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCmd["'omx team 3 --model gpt-6-astra'"]
        EnvVar["'OMX_TEAM_WORKER_LAUNCH_ARGS=--model gpt-6-sol'"]
    end

    subgraph "CodeEntitySpace"
        R["resolveTeamWorkerLaunchArgs"]
        P["parseTeamWorkerLaunchArgs"]
        N["normalizeTeamWorkerLaunchArgs"]
        M["MODEL_FLAG"]
    end

    UserCmd --> R
    EnvVar --> R
    R --> P
    P --> N
    N --> M
    M --> FinalArgs["Worker Process Spawn"]
```

Sources: [src/team/model-contract.ts:193-203](), [src/team/model-contract.ts:92-149](), [src/config/models.ts:207-210]()

### Precedence Implementation

The `resolveTeamWorkerLaunchArgs` function merges these sources. If a worker is a "low-complexity" type (e.g., `explore`, `style-reviewer`), it defaults to the spark model unless overridden [src/team/model-contract.ts:17-21](), [src/team/model-contract.ts:193-203]().

1.  **Env Model**: Extracted from `existingRaw` via `parseTeamWorkerLaunchArgs` [src/team/model-contract.ts:198]().
2.  **Inherited Model**: Extracted from `inheritedArgs` [src/team/model-contract.ts:199]().
3.  **Fallback Model**: Provided via `options.fallbackModel`, often resolved via agent default model resolution [src/team/model-contract.ts:202-203]().

Sources: [src/team/model-contract.ts:193-203](), [src/team/model-contract.ts:92-149](), [src/config/models.ts:207-210]()

---

## Reasoning Effort Allocation

### Role-Based Reasoning Tiers

The system allocates `model_reasoning_effort` thinking levels based on the agent's role complexity, managed by `resolveAgentReasoningEffort` [src/team/model-contract.ts:25-25]().

| Reasoning Tier | Typical Roles | Implementation |
| :--- | :--- | :--- |
| `low` | `explore`, `style-reviewer` | Fast triage and search [src/team/model-contract.ts:17-21](). |
| `medium` | `executor`, `analyst` | Standard implementation [src/team/model-contract.ts:25-25](). |
| `high` | `architect`, `debugger` | Complex planning and diagnosis [src/team/model-contract.ts:165-165](). |
| `xhigh` | Overridden via config | Maximum reasoning for critical paths [src/config/models.ts:38-38](). |

Sources: [src/team/model-contract.ts:25-25](), [src/config/models.ts:170-177]()

### Injection Logic

Reasoning is injected into worker launch arguments using the `-c` flag (e.g., `-c model_reasoning_effort="high"`) [src/team/model-contract.ts:184-185]().

*   **Explicit Override**: If the user provides explicit reasoning in `OMX_TEAM_WORKER_LAUNCH_ARGS`, it is preserved [src/team/model-contract.ts:179-182]().
*   **Automatic Injection**: If no explicit reasoning is found, the system injects the tier associated with the `agentType` via `normalizeTeamWorkerLaunchArgs` [src/team/model-contract.ts:168-191]().

Sources: [src/team/model-contract.ts:25-25](), [src/team/model-contract.ts:168-191](), [src/config/models.ts:170-177]()

---

## Launch Argument Composition

### Inheritable Flags

When a leader spawns workers, it identifies inheritable flags that apply to the team context via `collectInheritableTeamWorkerArgs` [src/team/model-contract.ts:151-160]():

*   **Bypass Flags**: `--dangerously-bypass-approvals-and-sandbox` or `--madmax` [src/team/model-contract.ts:155]().
*   **Model Flags**: `--model <name>` [src/team/model-contract.ts:158]().
*   **Reasoning Configs**: `-c model_reasoning_effort="..."` [src/team/model-contract.ts:157]().

Sources: [src/team/model-contract.ts:151-160]()

### Normalization and Deduplication

The `normalizeTeamWorkerLaunchArgs` function ensures the final argument array is clean:
1. It strips orphan `--model` flags or those with empty values [src/team/model-contract.ts:112-123]().
2. It ensures only one `--model` flag exists (last one wins) [src/team/model-contract.ts:187-188]().
3. It ensures the `model_reasoning_effort` config is properly formatted and unique [src/team/model-contract.ts:179-182]().

Title: Natural Language Space to Code Entity Space: Launch Argument Composition
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LeaderCmd["'omx team 3 --madmax --model gpt-6-astra'"]
        WorkerEnv["'OMX_TEAM_WORKER_LAUNCH_ARGS=--model gpt-6-sol'"]
    end

    subgraph "CodeEntitySpace"
        C["collectInheritableTeamWorkerArgs"]
        P["parseTeamWorkerLaunchArgs"]
        N["normalizeTeamWorkerLaunchArgs"]
    end

    LeaderCmd --> C
    C --> Inherited["Inherited Args Array"]
    WorkerEnv --> P
    Inherited --> P
    P --> N
    N --> FinalArgs["Resolved Worker CLI Args"]
```

Sources: [src/team/model-contract.ts:151-160](), [src/team/model-contract.ts:168-191](), [src/team/model-contract.ts:92-149]()

---

## Model Capability Configuration

The system uses a hierarchy for resolving models based on `.omx-config.json` and environment variables [src/config/models.ts:58-68]():

*   **Frontier (leader)**: Resolved via `getMainDefaultModel` [src/config/models.ts:93-93](), [src/config/models.ts:207-210]().
*   **Spark (explorer/fast)**: Resolved via `getSparkDefaultModel` [src/config/models.ts:95-95]().
*   **Standard (worker default)**: Resolved via `getStandardDefaultModel` [src/config/models.ts:94-94]().

The `readOmxConfigFile` function loads these settings from `.omx-config.json` to allow user-level customization of defaults and agent-specific reasoning [src/config/models.ts:58-68](), [src/config/models.ts:154-168]().

Sources: [src/config/models.ts:93-96](), [src/config/models.ts:58-68](), [src/team/model-contract.ts:17-25]()

---

# Page: Team State Management

# Team State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/team.test.ts](src/cli/__tests__/team.test.ts)
- [src/cli/team.ts](src/cli/team.ts)
- [src/team/__tests__/api-interop.test.ts](src/team/__tests__/api-interop.test.ts)
- [src/team/__tests__/notice-ledger.test.ts](src/team/__tests__/notice-ledger.test.ts)
- [src/team/__tests__/runtime.test.ts](src/team/__tests__/runtime.test.ts)
- [src/team/__tests__/scaling.test.ts](src/team/__tests__/scaling.test.ts)
- [src/team/__tests__/shutdown-fallback.test.ts](src/team/__tests__/shutdown-fallback.test.ts)
- [src/team/__tests__/state-root.test.ts](src/team/__tests__/state-root.test.ts)
- [src/team/__tests__/state.test.ts](src/team/__tests__/state.test.ts)
- [src/team/__tests__/tmux-session.test.ts](src/team/__tests__/tmux-session.test.ts)
- [src/team/api-interop.ts](src/team/api-interop.ts)
- [src/team/notice-ledger.ts](src/team/notice-ledger.ts)
- [src/team/runtime.ts](src/team/runtime.ts)
- [src/team/scaling.ts](src/team/scaling.ts)
- [src/team/state-root.ts](src/team/state-root.ts)
- [src/team/state.ts](src/team/state.ts)
- [src/team/state/tasks.ts](src/team/state/tasks.ts)
- [src/team/state/types.ts](src/team/state/types.ts)
- [src/team/tmux-session.ts](src/team/tmux-session.ts)

</details>



## Purpose and Scope

This document details the file-based state management system used by team mode for coordination between the leader and workers. It covers the state directory structure, state root resolution via `resolveCanonicalTeamStateRoot`, configuration (`TeamConfig`) and manifest (`TeamManifestV2`) files, the task claim system with optimistic locking, worker state and heartbeats, the notice ledger, and atomic transactions via `writeAtomic`. For team lifecycle and worker bootstrapping, see [Team Lifecycle](). For worker communication protocols, see [Worker Communication]().

---

## State Directory Structure

Team state is persisted in a hierarchical directory structure under `.omx/state/team/{teamName}/`. Each team has an isolated state root resolved dynamically to support custom workspace boundaries and parallel test runs.

### Directory Hierarchy and Code Mapping

```mermaid
graph TB
    Root["resolveCanonicalTeamStateRoot"]
    Root --> TeamDir["teamDir('{teamName}')"]
    
    TeamDir --> Config["config.json<br/>readTeamConfig/saveTeamConfig"]
    TeamDir --> Manifest["manifest.v2.json<br/>readTeamManifestV2"]
    TeamDir --> Tasks["tasks/<br/>createTask/readTask/updateTask"]
    TeamDir --> Workers["workers/<br/>writeWorkerIdentity/readWorkerStatus"]
    TeamDir --> Claims["claims/<br/>claimTask/releaseTaskClaim"]
    TeamDir --> Mailbox["mailbox/<br/>listMailboxMessages"]
    TeamDir --> Dispatch["dispatch/<br/>enqueueDispatchRequest"]
    TeamDir --> Events["events/<br/>appendTeamEvent"]
    TeamDir --> Approvals["approvals/<br/>readTaskApproval"]
    
    Tasks --> TaskFile["task-{id}.json"]
    Workers --> WorkerFolder["worker-{n}/<br/>identity.json<br/>status.json<br/>heartbeat.json<br/>inbox.md"]
    Claims --> ClaimLock["task-{id}.lock/"]
    Mailbox --> MboxFiles["{workerName}.json"]
    
    classDef code fill:none,stroke:#000,stroke-width:1px;
    class Root,Config,Manifest,Tasks,Workers,Claims,Mailbox,Dispatch,Events,Approvals code;
```

**Sources:** [src/team/state.ts:514-577](), [src/team/state-root.ts:1-17]()

### State Root Resolution

The team state root is resolved by `resolveCanonicalTeamStateRoot` [src/team/state-root.ts:7-16](), which inspects the `OMX_TEAM_STATE_ROOT` environment variable and falls back to the local `.omx/state` directory relative to the execution working directory.

**Key Functions:**
- `resolveCanonicalTeamStateRoot(cwd, env)`: Resolves the canonical root directory [src/team/state-root.ts:7-16]().
- `teamDir(teamName, cwd)`: Constructs `{stateRoot}/team/{teamName}` [src/team/state.ts:515-517]().
- `workerDir(teamName, workerName, cwd)`: Constructs `{teamDir}/workers/{workerName}` [src/team/state.ts:544-546]().
- `taskClaimLockDir(teamName, taskId, cwd)`: Constructs `{teamDir}/claims/task-{taskId}.lock` [src/team/state.ts:556-558]().
- `mailboxLockDir(teamName, workerName, cwd)`: Constructs `{teamDir}/mailbox/.lock-{workerName}` [src/team/state.ts:574-576]().

**Sources:** [src/team/state.ts:515-576](), [src/team/state-root.ts:1-17]()

---

## Configuration and Manifest Files

### config.json

The `TeamConfig` interface defines runtime configuration stored in `config.json`. It is mutable throughout the team lifecycle, allowing dynamic worker scaling and task pointer updates [src/team/state.ts:82-123]().

| Field | Type | Purpose |
|-------|------|---------|
| `name` | string | Sanitized team identifier [src/team/state.ts:83]() |
| `task` | string | Team primary objective description [src/team/state.ts:84]() |
| `agent_type` | string | Default agent role definition [src/team/state.ts:85]() |
| `worker_launch_mode` | `'interactive' \| 'prompt'` | Execution launch mode [src/team/state.ts:86]() |
| `worker_count` | number | Active worker count [src/team/state.ts:88]() |
| `max_workers` | number | Maximum permitted workers (default 20) [src/team/state.ts:89]() |
| `workers` | `WorkerInfo[]` | Array of worker definitions [src/team/state.ts:90]() |
| `tmux_session` | string | Associated tmux session target name [src/team/state.ts:92]() |
| `leader_pane_id` | string \| null | Leader tmux pane identifier [src/team/state.ts:101]() |
| `hud_pane_id` | string \| null | HUD pane identifier [src/team/state.ts:105]() |
| `next_task_id` | number | Monotonic task counter [src/team/state.ts:95]() |
| `next_worker_index` | number | Monotonic worker index counter for scaling [src/team/state.ts:115]() |

**Sources:** [src/team/state.ts:82-123]()

### manifest.v2.json

The `TeamManifestV2` structure is an immutable snapshot of team contracts, policies, and permissions established upon initialization.

| Field | Type | Purpose |
|-------|------|---------|
| `schema_version` | number | Manifest schema version (v2) [src/team/state/types.ts:215]() |
| `leader` | `TeamLeader` | Leader session and role binding [src/team/state/types.ts:218]() |
| `policy` | `TeamPolicy` | Coordination rules and policies [src/team/state/types.ts:219]() |
| `governance` | `TeamGovernance` | Lifecycle guardrails and constraints [src/team/state/types.ts:220]() |
| `permissions_snapshot` | `PermissionsSnapshot` | Approved execution and sandbox attributes [src/team/state/types.ts:222]() |

**Sources:** [src/team/state/types.ts:214-238]()

---

## Task State Management and Claim System

### Task Structure

Each task is persisted in the `tasks/` directory as `task-{id}.json` using the `TeamTask` representation [src/team/state/types.ts:106-130]().

```typescript
interface TeamTask {
  id: string;
  subject: string;
  description: string;
  status: TeamTaskStatus;
  role?: string;
  owner?: string;
  version: number;
  claim?: TeamTaskClaim;
}
```

**Sources:** [src/team/state/types.ts:106-130](), [src/team/contracts.ts:60-67]()

### Task Claim System Flow

```mermaid
sequenceDiagram
    participant Worker as "worker-{n}"
    participant Lock as "withTaskClaimLock"
    participant Task as "claimTask"
    participant FS as "File System"
    
    Worker->>Lock: Acquire directory lock task-{id}.lock
    alt Lock Acquired Successfully
        Lock->>Task: Read task-{id}.json
        Task->>Task: computeTaskReadiness check
        Task->>FS: writeAtomic (status: in_progress, owner: worker-{n})
        FS-->>Task: Commit success
        Task->>Lock: Release directory lock
        Task-->>Worker: Return claimToken
    else Conflict / Timeout
        Lock-->>Worker: Return claim conflict error
    end
```

**Sources:** [src/team/state/tasks.ts:56-113](), [src/team/state/locks.ts:66-105]()

### Claim Validation Rules

The `claimTask` implementation enforces strict eligibility criteria before issuing a lease:
1. **Terminal Guard**: Tasks marked as `completed` or `failed` cannot be claimed [src/team/state/tasks.ts:74-74]().
2. **Readiness Check**: `computeTaskReadiness` verifies that all upstream blockers (`blocked_by` or `depends_on`) are fully satisfied [src/team/state/tasks.ts:78-79]().
3. **Lease Expiration**: Expired claims can be forcibly reclaimed via `reclaimExpiredTaskClaim` [src/team/state.ts:82-87](), [src/team/state.ts:67]().

**Sources:** [src/team/state/tasks.ts:56-113](), [src/team/state/tasks.ts:211-233]()

---

## Worker State and Heartbeats

Workers maintain continuous health signals via dedicated state records under their respective worker subdirectories (`workers/{workerName}/`).

### Worker Status
Persisted in `status.json`, reflecting operational states such as `idle`, `working`, `blocked`, `done`, `failed`, or `draining` [src/team/state/types.ts:150-155]().

### Worker Heartbeat
Persisted in `heartbeat.json`, updated on every turn loop cycle [src/team/state/types.ts:143-148]().

```typescript
interface WorkerHeartbeat {
  pid: number;
  last_turn_at: string;
  turn_count: number;
  alive: boolean;
}
```

**Sources:** [src/team/state/types.ts:143-148]()

---

## Notice Ledger

The notice ledger (`notice-ledger.ts`) tracks pending notifications and communication flags across team actors, preventing duplicate dispatching during high-frequency turns and staleness checks.

**Key Operations:**
- `registerTeamNotice`: Registers ledger entries mapped to target identifiers [src/team/__tests__/notice-ledger.test.ts:66]()
- `discardTeamNoticesForTeam`: Cleans up outdated team notices during session transitions [src/team/runtime.ts:104]()

**Sources:** [src/team/notice-ledger.ts](), [src/team/runtime.ts:104]()

---

## Atomic Transactions and Durability

To prevent partial writes and race conditions across concurrent processes (leader and multiple background workers), state mutations rely on atomic file operations via `writeAtomic` [src/team/state.ts:39]().

```mermaid
sequenceDiagram
    participant Op as "State Operation"
    participant FS as "File System"
    
    Op->>FS: writeSync / writeFile to temporary file (.tmp.{random})
    Op->>FS: syncFileDescriptorSync (fsync)
    Op->>FS: rename temporary file to target path
    alt Success
        FS-->>Op: Atomic Replace Committed
    else Failure / Exception
        Op->>FS: Clean up temporary file
        Op-->>Op: Throw durability error
    end
```

**Sources:** [src/team/state.ts:39](), [src/team/__tests__/state.test.ts:35-37]()

---

# Page: tmux Integration

# tmux Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prs/dev-fix-ralph-live-pane-invariant.md](docs/prs/dev-fix-ralph-live-pane-invariant.md)
- [src/cli/tmux-hook.ts](src/cli/tmux-hook.ts)
- [src/hooks/__tests__/notify-hook-cross-worktree-heartbeat.test.ts](src/hooks/__tests__/notify-hook-cross-worktree-heartbeat.test.ts)
- [src/hooks/__tests__/notify-hook-managed-tmux.test.ts](src/hooks/__tests__/notify-hook-managed-tmux.test.ts)
- [src/hooks/__tests__/notify-hook-regression-205.test.ts](src/hooks/__tests__/notify-hook-regression-205.test.ts)
- [src/hooks/__tests__/notify-hook-tmux-heal.test.ts](src/hooks/__tests__/notify-hook-tmux-heal.test.ts)
- [src/hooks/__tests__/notify-hook-tmux-scrollback.test.ts](src/hooks/__tests__/notify-hook-tmux-scrollback.test.ts)
- [src/hooks/__tests__/tmux-hook-engine.test.ts](src/hooks/__tests__/tmux-hook-engine.test.ts)
- [src/scripts/notify-hook/managed-tmux.ts](src/scripts/notify-hook/managed-tmux.ts)
- [src/scripts/notify-hook/tmux-injection.ts](src/scripts/notify-hook/tmux-injection.ts)
- [src/scripts/tmux-hook-engine.ts](src/scripts/tmux-hook-engine.ts)
- [src/team/__tests__/runtime.test.ts](src/team/__tests__/runtime.test.ts)
- [src/team/__tests__/scaling.test.ts](src/team/__tests__/scaling.test.ts)
- [src/team/__tests__/state.test.ts](src/team/__tests__/state.test.ts)
- [src/team/__tests__/tmux-session.test.ts](src/team/__tests__/tmux-session.test.ts)
- [src/team/runtime.ts](src/team/runtime.ts)
- [src/team/scaling.ts](src/team/scaling.ts)
- [src/team/state.ts](src/team/state.ts)
- [src/team/state/tasks.ts](src/team/state/tasks.ts)
- [src/team/state/types.ts](src/team/state/types.ts)
- [src/team/tmux-session.ts](src/team/tmux-session.ts)
- [src/types/tmux-hook-engine.d.ts](src/types/tmux-hook-engine.d.ts)

</details>



This document describes how team mode uses tmux for pane management, session creation, pane ownership/authority proofs, worker isolation, and HUD display. Team mode uses tmux as its **control plane** for process lifecycle and pane organization, while file-based state management serves as the **data plane** for coordination (see [Team State Management](5.4)). The leader operates in one pane while workers execute in parallel panes within the same tmux session. Tmux command dispatch acts as a control path, paired with rigorous pane ownership and exact-pane proofs to guarantee execution isolation and security.

## Session Structure and Control Plane Role

Team mode creates a tmux session with a specific layout: a leader pane on the left, worker panes stacked vertically on the right, and a HUD pane below the leader. Tmux availability is checked via `isTmuxAvailable`, which verifies the `tmux` binary exists in `PATH` [src/team/tmux-session.ts:258-261]().

### Session Target Format

A team session is identified by a `TeamSession` object containing the tmux target in `session:window` form, the current working directory, and the list of worker pane IDs [src/team/tmux-session.ts:67-102]().

The session name is sanitized before creation via `sanitizeTeamName`, ensuring valid characters and length constraints [src/team/tmux-session.ts:148-161]().

### Layout Architecture

The `createTeamSession` function implements a three-zone layout [src/team/tmux-session.ts:1003-1092]():

1.  **Leader Zone (Left)**: Full-height pane for human operator.
2.  **Worker Stack (Right)**: Vertical stack of N worker panes running Codex, Claude, or Gemini instances.
3.  **HUD Zone (Bottom-Left)**: Status pane under the leader, fixed at a specific height defined by `HUD_TMUX_TEAM_HEIGHT_LINES` [src/hud/constants.js:9]().

```mermaid
graph TB
    subgraph "tmux Session: omx-team-alpha:0"
        LeaderPane["LeaderPane (Left Half)<br/>%1 - Human operator<br/>Full height"]
        Worker1["Worker-1 Pane<br/>%2 - codex/claude instance"]
        Worker2["Worker-2 Pane<br/>%3 - codex/claude instance"]
        WorkerN["Worker-N Pane<br/>%N - codex/claude instance"]
        HUDPane["HUDPane<br/>%last - omx hud --watch<br/>Fixed height lines"]
    end
    
    LeaderPane --> HUDPane
    Worker1 -.->|"stacked vertically"| Worker2
    Worker2 -.->|"stacked vertically"| WorkerN
    
    LeaderPane -.->|"main-vertical layout<br/>50% window width"| Worker1
```

**Diagram: tmux Session Layout Structure**  
Sources: [src/team/tmux-session.ts:1003-1092](), [src/hud/constants.js:9]()

## Pane Ownership, Authority Proofs, and Worker Isolation

To prevent stray commands from affecting unrelated tmux sessions or windows, team mode establishes strict pane ownership and exact-pane proofs.

### Pane Ownership Option
Every managed worker and leader pane is tagged with team-scoped pane ownership tokens (such as `@omx_team_pane_owner_id`) [src/team/tmux-session.ts:52]() and instance options (`@omx_instance_id`, `@omx_pane_instance_id`) [src/team/tmux-session.ts:50-51](). Shutdown safety checks and scaling operations verify these ownership options via `readPaneTeamOwnerTagResult` [src/team/tmux-session.ts:35]() before executing destructive actions or injecting commands.

### Exact Pane Proofs
`readExactPaneProof` and related helpers capture immutable physical process identities (PID, start time, window/session identifiers) for panes, ensuring that reallocated or orphaned window splits cannot spoof worker identities [src/team/tmux-session.ts:42]().

```mermaid
graph LR
    SubCmd["tmux command dispatch"] --> CheckOwner["readPaneTeamOwnerTagResult<br/>Verify @omx_team_pane_owner_id"]
    CheckOwner --> VerifyProof["readExactPaneProof<br/>Validate PID & session binding"]
    VerifyProof --> SafeExec{"Valid Ownership?"}
    SafeExec -- Yes --> Execute["Send keys / execute operation"]
    SafeExec -- No --> Abort["Reject command / abort action"]
```

**Diagram: Pane Ownership and Authority Verification**  
Sources: [src/team/tmux-session.ts:35](), [src/team/tmux-session.ts:42]()

## Session Creation and Worker Launch

The `createTeamSession` function performs the bootstrap sequence [src/team/tmux-session.ts:1003-1092]():

1.  **Validation**: Check tmux availability and worker count limits.
2.  **Context Detection**: Capture current session:window and leader pane ID [src/team/tmux-session.ts:200-210]().
3.  **Worker Pane Creation**: Split panes iteratively, first horizontally from leader, then vertically stacking worker panes [src/team/tmux-session.ts:1042-1066]().
4.  **Layout Sizing**: Apply `main-vertical` layout and set main pane width to 50% [src/team/tmux-session.ts:1069]().
5.  **HUD Recreation**: Spawn a new HUD pane under the leader with `omx hud --watch` [src/team/tmux-session.ts:1072-1077]().
6.  **Resize Hooks**: Register tmux hooks (`client-resized`, `window-layout-changed`) to maintain HUD pane height during terminal resizing [src/team/tmux-session.ts:1079-1084]().

### Worker Process Launch Spec
Each worker pane launches its CLI instance using specifications built by `buildWorkerProcessLaunchSpec` [src/team/tmux-session.ts:17](), [src/team/tmux-session.ts:854-954](). Environment variables like `OMX_TEAM_WORKER` and `OMX_MODEL_INSTRUCTIONS_FILE` are injected to establish role contracts and state root paths.

Sources: [src/team/tmux-session.ts:17](), [src/team/tmux-session.ts:1003-1092](), [src/team/tmux-session.ts:854-954]()

## Worker Readiness Detection and Command Dispatch

Before dispatching tasks, the runtime verifies worker readiness via `waitForWorkerReady` [src/team/tmux-session.ts:25](), [src/team/tmux-session.ts:1210-1257]().

### Polling and Trust Prompts
The runtime polls pane output using `tmux capture-pane`. When `paneLooksReady` detects shell readiness or CLI status indicators, input is dispatched. If a trust prompt (e.g., directory trust confirmation) appears, `dismissTrustPromptIfPresent` automatically resolves it [src/team/tmux-session.ts:28](), [src/team/tmux-session.ts:1243-1252]().

### Command Dispatch Protocol
`sendToWorker` transmits instructions using literal key injection (`tmux send-keys -l`) followed by return keys [src/team/tmux-session.ts:30](), [src/team/tmux-session.ts:1291-1360](). Adaptive retry logic monitors output to ensure instructions are received and processed without lingering in prompt buffers.

```mermaid
sequenceDiagram
    participant Leader as "Team Runtime"
    participant Tmux as "tmux send-keys"
    participant Worker as "Worker Pane"
    
    Leader->>Tmux: "send-keys -l 'task description'"
    Leader->>Tmux: "send-keys C-m (Submit)"
    Note over Leader, Worker: Verification Loop
    Leader->>Tmux: "capture-pane"
    Tmux-->>Leader: "Pane Content"
    alt "Text still in prompt"
        Leader->>Tmux: "send-keys C-m (Retry)"
    else "Text cleared/processed"
        Leader->>Leader: "Success"
    end
```

**Diagram: Command Dispatch and Verification Flow**  
Sources: [src/team/tmux-session.ts:30](), [src/team/tmux-session.ts:1291-1360]()

## tmux Hook Engine and Target Healing

The tmux hook engine (`src/scripts/tmux-hook-engine.ts` and `src/cli/tmux-hook.ts`) manages automated notification and injection hooks [src/cli/tmux-hook.ts:68-91]().

### Target Resolution and Healing
When hooks fire (e.g., agent turn completion), `resolveCodexPane` and `handleTmuxInjection` evaluate whether the target pane is active and valid [src/scripts/tmux-hook-engine.ts:7](), [src/hooks/__tests__/notify-hook-tmux-heal.test.ts:8](). If a pane target becomes invalid or gets replaced (such as HUD pane reallocation), the system executes healing routines to re-bind the correct worker pane or session target [src/scripts/notify-hook/tmux-injection.ts:109-112]().

```mermaid
graph TD
    Trigger["Agent Turn Complete Event"] --> ReadConfig["Read .omx/tmux-hook.json"]
    ReadConfig --> ResolvePane["resolveCodexPane / resolvePaneTarget"]
    ResolvePane --> CheckValid{"Is Pane Valid & Managed?"}
    CheckValid -- Yes --> Inject["Inject Prompt via send-keys"]
    CheckValid -- No --> Heal["Heal Target via Session State & Pane Options"]
    Heal --> Inject
```

**Diagram: tmux Hook Engine Target Healing and Injection**  
Sources: [src/cli/tmux-hook.ts:68-91](), [src/scripts/tmux-hook-engine.ts:7](), [src/scripts/notify-hook/tmux-injection.ts:109-112]()

Sources: [src/team/tmux-session.ts:1](), [src/team/__tests__/tmux-session.test.ts:1](), [src/cli/tmux-hook.ts:1](), [src/scripts/notify-hook/tmux-injection.ts:1]()

---

# Page: Worker Communication

# Worker Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reports/macos-m1-high-cpu-usage-2026-04-16.md](docs/reports/macos-m1-high-cpu-usage-2026-04-16.md)
- [src/cli/__tests__/team.test.ts](src/cli/__tests__/team.test.ts)
- [src/cli/team.ts](src/cli/team.ts)
- [src/notifications/__tests__/lifecycle-dedupe.test.ts](src/notifications/__tests__/lifecycle-dedupe.test.ts)
- [src/notifications/lifecycle-dedupe.ts](src/notifications/lifecycle-dedupe.ts)
- [src/team/__tests__/api-interop.test.ts](src/team/__tests__/api-interop.test.ts)
- [src/team/__tests__/delivery-e2e-smoke.test.ts](src/team/__tests__/delivery-e2e-smoke.test.ts)
- [src/team/__tests__/idle-nudge.test.ts](src/team/__tests__/idle-nudge.test.ts)
- [src/team/__tests__/leader-activity.test.ts](src/team/__tests__/leader-activity.test.ts)
- [src/team/__tests__/mcp-comm.test.ts](src/team/__tests__/mcp-comm.test.ts)
- [src/team/__tests__/notice-ledger.test.ts](src/team/__tests__/notice-ledger.test.ts)
- [src/team/__tests__/shutdown-fallback.test.ts](src/team/__tests__/shutdown-fallback.test.ts)
- [src/team/__tests__/team-ops-contract.test.ts](src/team/__tests__/team-ops-contract.test.ts)
- [src/team/__tests__/worker-runtime-identity.test.ts](src/team/__tests__/worker-runtime-identity.test.ts)
- [src/team/api-interop.ts](src/team/api-interop.ts)
- [src/team/idle-nudge.ts](src/team/idle-nudge.ts)
- [src/team/leader-activity.ts](src/team/leader-activity.ts)
- [src/team/mcp-comm.ts](src/team/mcp-comm.ts)
- [src/team/notice-ledger.ts](src/team/notice-ledger.ts)
- [src/team/progress-evidence.ts](src/team/progress-evidence.ts)
- [src/team/state/dispatch.ts](src/team/state/dispatch.ts)
- [src/team/state/mailbox.ts](src/team/state/mailbox.ts)
- [src/team/team-ops.ts](src/team/team-ops.ts)
- [src/utils/git-layout.ts](src/utils/git-layout.ts)

</details>



This document explains the communication mechanisms between the leader and workers in team mode, and between workers themselves. It covers the mailbox system, dispatch queue, inbox files, message delivery transports, and the CLI-first/state-first coordination pattern.

For overall team architecture and the control/data plane separation, see **5.1 Team Architecture**. For the broader state file structure, see **5.4 Team State Management**. For tmux pane management and process isolation, see **5.5 tmux Integration**.

## Communication Architecture

Team mode implements a **CLI-first, state-first** communication model. This means:

1. **State writes happen first**: Messages are written to durable state files before any notifications. [src/team/api-interop.ts:143-180](), [src/team/state/mailbox.ts:63-150]()
2. **CLI is the primary API**: Workers and leader use `omx team api` commands to interact with state. [src/team/api-interop.ts:99-133]()
3. **Transport is notification-only**: Tmux `send-keys` or stdin writes are delivery hints, not the message payload. [src/team/mcp-comm.ts:24-33]()
4. **Workers poll for messages**: Workers read their mailbox and inbox files, rather than relying solely on notifications. [src/team/api-interop.ts:101-104]()
5. **Dispatch tracking**: A separate dispatch queue tracks notification attempts and confirms delivery. [src/team/api-interop.ts:143-180](), [src/team/mcp-comm.ts:158-172]()

This design provides fault tolerance: if a tmux notification fails, the message is already persisted and workers can recover by polling their state files.

Sources: [src/team/api-interop.ts:99-133](), [src/team/mcp-comm.ts:24-33](), [src/team/state/mailbox.ts:5-13]()

### Communication Flow

The following diagram illustrates the flow from a leader sending a message to a worker acknowledging it.

Title: Worker Communication Sequence
```mermaid
sequenceDiagram
    participant Leader as "Leader Process"
    participant CLI as "omx team api"
    participant State as "State Files (.omx/state/team/)"
    participant Dispatch as "Dispatch Queue"
    participant Tmux as "Tmux Transport"
    participant Worker as "Worker Process"

    Leader->>CLI: "send-message --to worker-1"
    CLI->>State: "sendDirectMessage() -> mailbox/worker-1.json"
    CLI->>Dispatch: "enqueueDispatchRequest()"
    CLI->>Tmux: "sendPaneInput() (notification)"
    CLI-->>Leader: "Return {ok: true}"
    
    Worker->>State: "mailbox-list (Poll)"
    Worker->>Worker: "Process message"
    Worker->>CLI: "mailbox-mark-delivered --message_id msg-1"
    CLI->>State: "markMessageDelivered()"
    CLI->>Dispatch: "markLatestMailboxDispatchDelivered()"
    CLI-->>Worker: "Return {ok: true}"
```

Sources: [src/team/api-interop.ts:99-133](), [src/team/api-interop.ts:143-180](), [src/team/state/mailbox.ts:63-175](), [src/team/mcp-comm.ts:156-210]()

## State File Layout

All worker communication state is persisted under `.omx/state/team/{name}/`. [src/team/state-root.ts:10-33]()

| Directory/File | Purpose |
| :--- | :--- |
| `mailbox/{worker}.json` | Per-worker message queue for leader-to-worker and worker-to-worker messages. [src/team/state/mailbox.ts:15-18]() |
| `workers/{worker}/status.json` | Current worker state (idle, working, blocked). [src/team/api-interop.ts:82]() |
| `workers/{worker}/heartbeat.json` | Liveness tracking (PID, last turn timestamp). [src/team/api-interop.ts:83]() |
| `dispatch/` | Directory containing pending and processing notification requests. [src/team/state/dispatch.ts:14-36]() |

Sources: [src/team/api-interop.ts:80-87](), [src/team/state/mailbox.ts:15-18](), [src/team/state/dispatch.ts:14-36]()

## Mailbox System

The mailbox system implements asynchronous message passing. Each worker (and the leader) has a dedicated mailbox file containing an array of message objects.

### Message Structure

The system uses a standardized envelope for all team messages, including unique IDs and timestamps for tracking. [src/team/state/mailbox.ts:5-13]()

* **`message_id`**: Unique identifier for the message. [src/team/state/mailbox.ts:6]()
* **`from_worker`**: Sender (e.g., "leader-fixed", "worker-1"). [src/team/state/mailbox.ts:7]()
* **`to_worker`**: Recipient (e.g., "worker-2"). [src/team/state/mailbox.ts:8]()
* **`body`**: Arbitrary message content. [src/team/state/mailbox.ts:9]()
* **`created_at`**: ISO timestamp when message was written. [src/team/state/mailbox.ts:10]()
* **`notified_at`**: ISO timestamp when notification was sent. [src/team/state/mailbox.ts:11]()
* **`delivered_at`**: ISO timestamp when recipient confirmed receipt. [src/team/state/mailbox.ts:12]()

Sources: [src/team/state/mailbox.ts:5-13]()

### Sending and Broadcasting

Messages are sent via the `omx team api` or internal runtime helpers.

* **Direct Message**: `send-message` [src/team/api-interop.ts:100]() appends a message to a recipient's mailbox.
* **Broadcast**: `broadcast` [src/team/api-interop.ts:101]() sends the same message to all active workers in the team.

When a message is sent, it is typically followed by a dispatch queuing operation to trigger delivery via tmux or hooks. [src/team/mcp-comm.ts:158-172]()

Sources: [src/team/api-interop.ts:100-101](), [src/team/state/mailbox.ts:63-175](), [src/team/mcp-comm.ts:158-172]()

## Dispatch Queue

The dispatch queue is a durable log of notification attempts. It bridges the "State Space" (JSON files) to the "Execution Space" (tmux panes). [src/team/state/dispatch.ts:14-36](), [src/team/mcp-comm.ts:24-33]()

### Dispatch Request Kinds

A dispatch request can be one of: [src/team/state/dispatch.ts:11]()
* **`inbox`**: Notify worker that their instruction file has changed.
* **`mailbox`**: Notify worker of a new message in their mailbox JSON.
* **`nudge`**: Explicit prompt to check state without a specific file change.

### Transport and Delivery

The system uses `tmux send-keys` or hook notifications as transport mechanisms. [src/team/mcp-comm.ts:24-33]()

* **`MarkNotified`**: Records that a notification was sent to the transport. [src/team/state/dispatch.ts:32]()
* **`MarkDelivered`**: Records that the worker has acknowledged the state change. [src/team/state/dispatch.ts:33]()

Sources: [src/team/state/dispatch.ts:14-36](), [src/team/mcp-comm.ts:156-210]()

### Dispatch Status Lifecycle

Title: Dispatch Request State Transitions
```mermaid
stateDiagram-v2
    [*] --> pending: "QueueDispatch"
    pending --> notified: "MarkNotified"
    pending --> failed: "MarkFailed"
    notified --> delivered: "MarkDelivered"
    notified --> failed: "MarkFailed"
    delivered --> [*]
    failed --> [*]
```

Sources: [src/team/state/dispatch.ts:14-36](), [src/team/api-interop.ts:143-180]()

## CLI-First API (omx team api)

The `omx team api` command serves as the primary interface for workers. This ensures that even if a worker is running a different model or environment, the coordination protocol remains identical. [src/team/api-interop.ts:99-133]()

Key operations include:
* `claim-task`: Atomically takes ownership of a task. [src/team/api-interop.ts:109]()
* `transition-task-status`: Moves a task between lifecycle states. [src/team/api-interop.ts:110]()
* `send-message`: Sends a mailbox message. [src/team/api-interop.ts:100]()
* `mailbox-list`: Retrieves pending messages. [src/team/api-interop.ts:102]()
* `update-worker-heartbeat`: Reports worker PID and health. [src/team/api-interop.ts:116]()

Sources: [src/team/api-interop.ts:99-133]()

## Implementation Mapping

The following diagrams bridge natural language concepts to specific code entities in the repository.

Title: Communication System Entity Map
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        M["Mailbox"]
        D["Dispatch"]
        H["Heartbeat"]
        T["TaskClaim"]
    end

    subgraph "CodeEntitySpace"
        M --> M_API["'omx team api send-message'"]
        M --> M_Fn["sendDirectMessage() in src/team/state/mailbox.ts"]
        
        D --> D_File["dispatch.json (via bridge)"]
        D --> D_Fn["enqueueDispatchRequest() in src/team/state/dispatch.ts"]
        D --> D_Comm["queueInboxInstruction() in src/team/mcp-comm.ts"]

        H --> H_File["workers/{worker}/heartbeat.json"]
        H --> H_Fn["teamUpdateWorkerHeartbeat() in src/team/team-ops.ts"]

        T --> T_Fn["teamClaimTask() in src/team/team-ops.ts"]
        T --> T_API["'omx team api claim-task'"]
    end
```

Sources: [src/team/api-interop.ts:99-133](), [src/team/state/mailbox.ts:63-175](), [src/team/state/dispatch.ts:14-36](), [src/team/team-ops.ts:70-81](), [src/team/mcp-comm.ts:156-172]()

---

# Page: MCP Servers

# MCP Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/cleanup.test.ts](src/cli/__tests__/cleanup.test.ts)
- [src/cli/cleanup.ts](src/cli/cleanup.ts)
- [src/mcp/__tests__/bootstrap.test.ts](src/mcp/__tests__/bootstrap.test.ts)
- [src/mcp/__tests__/code-intel-server.test.ts](src/mcp/__tests__/code-intel-server.test.ts)
- [src/mcp/__tests__/memory-server.test.ts](src/mcp/__tests__/memory-server.test.ts)
- [src/mcp/__tests__/server-lifecycle.test.ts](src/mcp/__tests__/server-lifecycle.test.ts)
- [src/mcp/__tests__/trace-server.test.ts](src/mcp/__tests__/trace-server.test.ts)
- [src/mcp/bootstrap.ts](src/mcp/bootstrap.ts)
- [src/mcp/code-intel-server.ts](src/mcp/code-intel-server.ts)
- [src/mcp/lifecycle-telemetry.ts](src/mcp/lifecycle-telemetry.ts)
- [src/mcp/memory-server.ts](src/mcp/memory-server.ts)
- [src/mcp/trace-server.ts](src/mcp/trace-server.ts)

</details>



## Purpose and Scope

This document describes the MCP (Model Context Protocol) server ecosystem in oh-my-codex. MCP servers are separate Node.js processes that provide specialized tools to agents via stdio-based communication. The system includes primary servers providing state management, project memory, code intelligence, tracing, and team capabilities [src/mcp/bootstrap.ts:6-14]().

For detailed technical specifications, refer to the following child pages:
- [MCP Architecture and Bootstrap](#6.1) — Explain stdio-based MCP protocol, server lifecycle management, bootstrap system, and graceful shutdown. [src/mcp/bootstrap.ts:1-226]()
- [State Server](#6.2) — Document `state_read/write/clear/list` tools, mode state management, session scoping, and ralph validation. [src/mcp/state-server.ts:162-208]()
- [Memory and Notepad Server](#6.3) — Explain project memory, notepad, read/write/upsert operations, and persistence model. [src/mcp/memory-server.ts:1-5]()
- [Code Intelligence Server](#6.4) — Document LSP tools (diagnostics, symbols, hover, references) and AST operations (search, replace). [src/mcp/code-intel-server.ts:1-5]()
- [Trace Server](#6.5) — Explain timeline visualization, aggregate statistics, and observability features. [src/mcp/trace-server.ts:1-5]()
- [Team Server](#6.6) — Document programmatic team spawning, status checking, and job lifecycle. [src/mcp/state-server.ts:171-189]()

Sources: [src/mcp/bootstrap.ts:6-14](), [src/mcp/state-server.ts:162-208]()

---

## Architecture Overview

### Communication Model

MCP servers communicate with Codex CLI using the stdio transport protocol via `StdioServerTransport`. Each server is a separate process that handles JSON-RPC tool calls on `stdin` and sends responses on `stdout`. The `autoStartStdioMcpServer` helper in `src/mcp/bootstrap.ts` manages the lifecycle of these connections, including parent process liveness checks and duplicate sibling detection [src/mcp/bootstrap.ts:12-25]().

Diagram: Codex to MCP Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Agent[""Agent Execution Loop""]
        ToolDispatcher[""Tool Call Dispatcher""]
    end
    
    subgraph "CodeEntitySpace"
        StateProc[""omx-state state-server.ts""]
        MemoryProc[""omx-memory memory-server.ts""]
        CodeIntelProc[""omx-code-intel code-intel-server.ts""]
        TraceProc[""omx-trace trace-server.ts""]
        Transport[""StdioServerTransport""]
    end
    
    Agent --> ToolDispatcher
    ToolDispatcher -->|"stdin JSON-RPC"| Transport
    Transport --> StateProc
    Transport --> MemoryProc
    Transport --> CodeIntelProc
    Transport --> TraceProc
```

Sources: [src/mcp/bootstrap.ts:12-25](), [src/mcp/state-server.ts:40-43]()

---

## Server Catalog

| Server | Entrypoint | Purpose | Storage |
|--------|-----------|---------|---------|
| `omx-state` | `state-server.ts` | Workflow mode state management | `.omx/state/{mode}-state.json` |
| `omx-memory` | `memory-server.ts` | Project memory & session notepad | `.omx/project-memory.json`, `.omx/notepad.md` |
| `omx-code-intel` | `code-intel-server.ts` | LSP diagnostics, AST search/replace | Wraps `tsc`, `ast-grep` CLI |
| `omx-trace` | `trace-server.ts` | Timeline visualization, metrics | `.omx/logs/turns-*.jsonl` |
| `omx-wiki` | `wiki-server.ts` | Knowledge base management | `.omx/wiki/` |

Sources: [src/mcp/state-server.ts:1-5](), [src/mcp/bootstrap.ts:63-69](), [src/mcp/code-intel-server.ts:1-5]()

---

## State Server (`omx-state`)

The state server manages lifecycle and iteration data for modes like `autopilot`, `team`, `ralph`, and `deep-interview` [src/mcp/state-server.ts:19-29](). It handles atomic file operations via state utilities and ensures that `ralph` state adheres to validation contracts [src/state/operations.ts:117-135](). 

For details, see [State Server](#6.2).

Diagram: State Persistence Flow
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        WriteTool[""state_write tool""]
        ReadTool[""state_read tool""]
    end
    
    subgraph "CodeEntitySpace"
        Ops[""executeStateOperation()""]
        Lock[""withStateWriteLock()""]
        Ralph[""validateAndNormalizeRalphState()""]
        File["".omx/state/*.json""]
    end
    
    WriteTool --> Ops
    Ops --> Lock
    Lock --> Ralph
    Ralph --> File
    ReadTool --> Ops
    Ops --> File
```

Sources: [src/mcp/state-server.ts:31-37](), [src/state/operations.ts:117-135]()

---

## Memory and Notepad Server (`omx-memory`)

This server provides persistent project-level memory (tech stack, conventions) and a session-scoped notepad [src/mcp/memory-server.ts:1-5](). It handles standard memory read/write operations and maintains the notepad as a working scratchpad for agents.

For details, see [Memory and Notepad Server](#6.3).

Sources: [src/mcp/memory-server.ts:1-5](), [src/mcp/bootstrap.ts:65-65]()

---

## Code Intelligence Server (`omx-code-intel`)

The code intelligence server provides language intelligence by wrapping CLI tools. It uses `tsc --noEmit` for TypeScript diagnostics [src/mcp/code-intel-server.ts:92-121]() and `ast-grep` (or `sg`) for structural code search and replacement [src/mcp/code-intel-server.ts:185-203](). It also performs regex-based symbol extraction across languages using `SYMBOL_PATTERNS` [src/mcp/code-intel-server.ts:133-155]().

For details, see [Code Intelligence Server](#6.4).

Sources: [src/mcp/code-intel-server.ts:1-5](), [src/mcp/code-intel-server.ts:92-121](), [src/mcp/code-intel-server.ts:133-155]()

---

## Trace Server (`omx-trace`)

The trace server aggregates turn logs and mode transitions into a unified timeline [src/mcp/trace-server.ts:1-5](). It provides observability into agent decision-making processes, token metrics, and execution history.

For details, see [Trace Server](#6.5).

Sources: [src/mcp/trace-server.ts:1-5](), [src/mcp/bootstrap.ts:67-67]()

---

## Team Server (`omx-team`)

Programmatic team operations are managed via tools in the state server that interface with the team runtime [src/mcp/state-server.ts:14-16](). The MCP interface provides an introspection channel for agents to query team status and manage background job lifecycles.

For details, see [Team Server](#6.6).

Sources: [src/mcp/state-server.ts:14-16](), [src/mcp/state-server.ts:171-189]()

---

## Bootstrap and Lifecycle

All servers utilize a common bootstrap mechanism in `src/mcp/bootstrap.ts` which handles the `StdioServerTransport` and ensures graceful shutdown on `SIGTERM`, `SIGINT`, or `stdin` closure [src/mcp/bootstrap.ts:36-39](). It includes a watchdog interval to detect when the parent Codex process has disappeared [src/mcp/bootstrap.ts:18-27]().

For details, see [MCP Architecture and Bootstrap](#6.1).

Sources: [src/mcp/bootstrap.ts:18-39](), [src/mcp/bootstrap.ts:104-136]()

---

# Page: MCP Architecture and Bootstrap

# MCP Architecture and Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/wiki-feature.md](docs/wiki-feature.md)
- [plugins/oh-my-codex/.mcp.json](plugins/oh-my-codex/.mcp.json)
- [skills/wiki/SKILL.md](skills/wiki/SKILL.md)
- [src/cli/__tests__/cleanup.test.ts](src/cli/__tests__/cleanup.test.ts)
- [src/cli/__tests__/mcp-parity.test.ts](src/cli/__tests__/mcp-parity.test.ts)
- [src/cli/__tests__/mcp-serve.test.ts](src/cli/__tests__/mcp-serve.test.ts)
- [src/cli/__tests__/nested-help-routing.test.ts](src/cli/__tests__/nested-help-routing.test.ts)
- [src/cli/cleanup.ts](src/cli/cleanup.ts)
- [src/cli/mcp-parity.ts](src/cli/mcp-parity.ts)
- [src/cli/mcp-serve.ts](src/cli/mcp-serve.ts)
- [src/config/omx-first-party-mcp.ts](src/config/omx-first-party-mcp.ts)
- [src/mcp/__tests__/bootstrap.test.ts](src/mcp/__tests__/bootstrap.test.ts)
- [src/mcp/__tests__/code-intel-server.test.ts](src/mcp/__tests__/code-intel-server.test.ts)
- [src/mcp/__tests__/memory-server.test.ts](src/mcp/__tests__/memory-server.test.ts)
- [src/mcp/__tests__/server-lifecycle.test.ts](src/mcp/__tests__/server-lifecycle.test.ts)
- [src/mcp/__tests__/trace-server.test.ts](src/mcp/__tests__/trace-server.test.ts)
- [src/mcp/__tests__/wiki-server.test.ts](src/mcp/__tests__/wiki-server.test.ts)
- [src/mcp/bootstrap.ts](src/mcp/bootstrap.ts)
- [src/mcp/code-intel-server.ts](src/mcp/code-intel-server.ts)
- [src/mcp/lifecycle-telemetry.ts](src/mcp/lifecycle-telemetry.ts)
- [src/mcp/memory-server.ts](src/mcp/memory-server.ts)
- [src/mcp/trace-server.ts](src/mcp/trace-server.ts)
- [src/mcp/wiki-server.ts](src/mcp/wiki-server.ts)
- [src/wiki/__tests__/session-hooks.test.ts](src/wiki/__tests__/session-hooks.test.ts)
- [src/wiki/__tests__/slug-nonascii.test.ts](src/wiki/__tests__/slug-nonascii.test.ts)
- [src/wiki/lifecycle.ts](src/wiki/lifecycle.ts)
- [src/wiki/lint.ts](src/wiki/lint.ts)
- [src/wiki/storage.ts](src/wiki/storage.ts)

</details>



## Purpose and Scope

This page documents the **stdio-based MCP (Model Context Protocol) server architecture**, the **shared bootstrap system** that manages server lifecycle for OMX MCP servers, and the **registry and CLI parity check mechanisms**. It covers communication protocol design, server process spawning, graceful shutdown mechanics, the watchdog system for parent liveness and duplicate sibling detection, and command-line parity validation. For individual server tool details, see [State Server](#6.2), [Memory and Notepad Server](#6.3), [Code Intelligence Server](#6.4), [Trace Server](#6.5), and [Team Server](#6.6).

Sources: `[src/mcp/bootstrap.ts:1-35]()`, `[src/config/omx-first-party-mcp.ts:1-58]()`

---

## Stdio Communication Architecture

OMX uses the **stdio transport** for MCP server communication. Each MCP server runs as a **separate Node.js process**, communicating with the parent process (typically a Codex CLI instance or the OMX orchestrator) via standard input and output streams (`process.stdin` and `process.stdout`). This design provides process isolation, crash containment, and clean lifecycle coupling.

### Stdio Transport Flow

Title: "MCP Stdio Transport and Lifecycle Initialization Flow"
```mermaid
sequenceDiagram
    participant Parent as "Parent Process<br/>(Codex/OMX)"
    participant Server as "MCP Server Process<br/>(state-server.js)"
    participant Stdio as "StdioServerTransport"
    
    Note over Parent: Launch phase initializes MCP servers
    Parent->>Server: spawn('node', ['dist/mcp/state-server.js'])
    Server->>Stdio: "new StdioServerTransport()" [src/mcp/bootstrap.ts:121]
    Server->>Stdio: "server.connect(transport)" [src/mcp/bootstrap.ts:37]
    Stdio->>Parent: Ready (stdio channel established)
    
    Note over Parent,Server: Tool execution phase
    Parent->>Server: stdin: {"jsonrpc":"2.0","method":"tools/call","params":{...}}
    Server->>Server: handleStateToolCall() [src/mcp/state-server.ts:234]
    Server->>Parent: stdout: {"jsonrpc":"2.0","result":{...}}
    
    Note over Parent,Server: Graceful teardown
    Parent->>Server: stdin.end() or SIGTERM/SIGINT
    Server->>Server: shutdown cleanup [src/mcp/bootstrap.ts:342]
    Server->>Parent: process.exit(0) [src/mcp/bootstrap.ts:366]
```

Sources: `[src/mcp/bootstrap.ts:1-39]()`, `[src/mcp/__tests__/server-lifecycle.test.ts:113-121]()`

### Key Architectural Properties

| Property | Description | Benefit |
|----------|-------------|---------|
| **Process Isolation** | Each server runs in an independent Node.js child process | Server panics or crashes do not take down the main agent loop |
| **Stdio Transport** | JSON-RPC over `stdin`/`stdout` streams | Zero port allocation conflicts; universal compatibility with Codex CLI |
| **Atomic Writes** | State file updates use temporary files and atomic renames | Eliminates file corruption under concurrent read/write access `[src/mcp/memory-server.ts:12]()` |
| **Lifecycle Coupling** | Server monitors parent `stdin` and process liveness | Prevents zombie processes when parent clients disconnect `[src/mcp/bootstrap.ts:132-136]()` |

Sources: `[src/mcp/bootstrap.ts:132-136]()`, `[src/mcp/memory-server.ts:12-14]()`, `[src/mcp/__tests__/bootstrap.test.ts:126-136]()`

---

## Bootstrap System Design and First-Party Registry

MCP servers delegate their lifecycle initialization to a shared bootstrap module (`[src/mcp/bootstrap.ts]()`). First-party servers are registered centrally via `[src/config/omx-first-party-mcp.ts]()`, which maps plugin target names to their corresponding Node entrypoints and command-line serve wrappers (`omx mcp-serve`).

### First-Party Server Specs

| Server Name | Entrypoint | Plugin Target | Startup Timeout |
|-------------|-----------|--------------|-----------------|
| `omx_state` | `state-server.js` | `state` | 5s `[src/config/omx-first-party-mcp.ts:17-22]()` |
| `omx_memory` | `memory-server.js` | `memory` | 5s `[src/config/omx-first-party-mcp.ts:24-29]()` |
| `omx_code_intel` | `code-intel-server.js` | `code-intel` | 10s `[src/config/omx-first-party-mcp.ts:31-36]()` |
| `omx_trace` | `trace-server.js` | `trace` | 5s `[src/config/omx-first-party-mcp.ts:38-43]()` |
| `omx_wiki` | `wiki-server.js` | `wiki` | 5s `[src/config/omx-first-party-mcp.ts:45-50]()` |
| `omx_hermes` | `hermes-server.js` | `hermes` | 5s `[src/config/omx-first-party-mcp.ts:52-57]()` |

Sources: `[src/config/omx-first-party-mcp.ts:15-58]()`

### Bootstrap Invocation Pattern

Title: "Bootstrap Flow and Guard Architecture"
```mermaid
graph LR
    autoStart["autoStartStdioMcpServer()<br/>(src/mcp/bootstrap.ts)"] --> checkAuto["shouldAutoStartMcpServer()<br/>(src/mcp/bootstrap.ts)"]
    checkAuto --> envCheck{"Global or Server Disable Flag?"}
    envCheck -->|Yes| exit["Early Return (No Start)"]
    envCheck -->|No| transport["new StdioServerTransport()<br/>(src/mcp/bootstrap.ts)"]
    transport --> connect["server.connect(transport)<br/>(src/mcp/bootstrap.ts)"]
    connect --> watchdogs["Initialize Parent & Sibling Watchdogs"]
```

Sources: `[src/mcp/bootstrap.ts:1-40]()`, `[src/mcp/__tests__/bootstrap.test.ts:57-81]()`

---

## Lifecycle Management and Watchdogs

The bootstrap runtime features two background monitoring subsystems: the **Parent Watchdog** and the **Duplicate Sibling Watchdog**.

### Parent Watchdog
The parent watchdog verifies the liveness of the parent process PID at regular intervals (default: `1,000ms` `[src/mcp/bootstrap.ts:27]`). Liveness is tested using `isParentProcessAlive` via `process.kill(pid, 0)` `[src/mcp/__tests__/bootstrap.test.ts:90-104]`. If the parent process has terminated (returning `ESRCH`), the server triggers an immediate graceful shutdown.

### Duplicate Sibling Watchdog
To prevent process leaks when Codex or OMX sessions restart, the duplicate sibling watchdog scans the process table (`parseProcessTable` / `parseWindowsProcessTable`) `[src/mcp/bootstrap.ts:97-174]` for older peer servers sharing the same parent process and entrypoint marker (`extractMcpEntrypointMarker`) `[src/mcp/bootstrap.ts:77-84]`. Older duplicates perform a self-exit (`process.exit(0)`) after pre-traffic grace and post-traffic idle windows.

Sources: `[src/mcp/bootstrap.ts:26-62]`, `[src/mcp/__tests__/bootstrap.test.ts:83-140]`

---

## CLI Parity Checks

OMX provides a parity testing harness (`mcpParityCommand` in `[src/cli/mcp-parity.ts]()`) that maps CLI subcommands directly to underlying MCP server tool handlers. This allows developers and automated test runners to execute state reads/writes, project memory updates, and code intelligence diagnostics through the top-level `omx` CLI identically to how MCP clients invoke them over stdio.

Sources: `[src/cli/mcp-parity.ts:1-80]()`, `[src/cli/__tests__/mcp-parity.test.ts:53-80]()`

---

## Environment-Based Configuration

Servers can be individually or globally disabled using environment variables.

### Disable Environment Variables

| Server Name | Environment Variable Flag | Default Behavior |
|-------------|---------------------------|------------------|
| **state** | `OMX_STATE_SERVER_DISABLE_AUTO_START` | Enabled `[src/mcp/bootstrap.ts:9]()` |
| **memory** | `OMX_MEMORY_SERVER_DISABLE_AUTO_START` | Enabled `[src/mcp/bootstrap.ts:10]()` |
| **code_intel** | `OMX_CODE_INTEL_SERVER_DISABLE_AUTO_START` | Enabled `[src/mcp/bootstrap.ts:11]()` |
| **trace** | `OMX_TRACE_SERVER_DISABLE_AUTO_START` | Enabled `[src/mcp/bootstrap.ts:12]()` |
| **wiki** | `OMX_WIKI_SERVER_DISABLE_AUTO_START` | Enabled `[src/mcp/bootstrap.ts:13]()` |
| **hermes** | `OMX_HERMES_SERVER_DISABLE_AUTO_START` | Enabled `[src/mcp/bootstrap.ts:14]()` |
| **GLOBAL** | `OMX_MCP_SERVER_DISABLE_AUTO_START` | Enabled `[src/mcp/bootstrap.ts:17]()` |

Sources: `[src/mcp/bootstrap.ts:8-17]`, `[src/mcp/__tests__/bootstrap.test.ts:57-81]`

---

## Graceful Shutdown Implementation

The shutdown sequence is **idempotent**, guarded by internal flags to prevent re-entrancy during active cleanup:

1. **Signal Interception**: Listens to `SIGTERM`, `SIGINT`, and `stdin` `end`/`close` events `[src/mcp/bootstrap.ts:349-362]()`.
2. **Listener Disconnection**: Removes active signal listeners immediately upon invocation `[src/mcp/bootstrap.ts:343-347]()`.
3. **Transport Close**: Closes the MCP connection via `server.close()` `[src/mcp/bootstrap.ts:365]()`.
4. **Process Termination**: Calls `process.exit(0)` after stream flushing completes `[src/mcp/bootstrap.ts:366-369]()`.

Sources: `[src/mcp/bootstrap.ts:319-371]()`, `[src/mcp/__tests__/server-lifecycle.test.ts:181-208]()`

---

# Page: State Server

# State Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contracts/repo-aware-team-dag-decomposition.md](docs/contracts/repo-aware-team-dag-decomposition.md)
- [docs/interop-team-mutation-contract.md](docs/interop-team-mutation-contract.md)
- [docs/reference/team-allocation-rebalance-policy.md](docs/reference/team-allocation-rebalance-policy.md)
- [src/hooks/__tests__/notify-hook-native-dispatch-contract.test.ts](src/hooks/__tests__/notify-hook-native-dispatch-contract.test.ts)
- [src/hooks/extensibility/__tests__/dispatcher.test.ts](src/hooks/extensibility/__tests__/dispatcher.test.ts)
- [src/hooks/extensibility/__tests__/loader.test.ts](src/hooks/extensibility/__tests__/loader.test.ts)
- [src/hooks/extensibility/__tests__/runtime.test.ts](src/hooks/extensibility/__tests__/runtime.test.ts)
- [src/hooks/extensibility/__tests__/sdk.test.ts](src/hooks/extensibility/__tests__/sdk.test.ts)
- [src/hooks/extensibility/dispatcher.ts](src/hooks/extensibility/dispatcher.ts)
- [src/hooks/extensibility/loader.ts](src/hooks/extensibility/loader.ts)
- [src/hooks/extensibility/logging.ts](src/hooks/extensibility/logging.ts)
- [src/hooks/extensibility/runtime.ts](src/hooks/extensibility/runtime.ts)
- [src/hooks/extensibility/sdk.ts](src/hooks/extensibility/sdk.ts)
- [src/hooks/extensibility/sdk/paths.ts](src/hooks/extensibility/sdk/paths.ts)
- [src/hooks/extensibility/sdk/runtime-state.ts](src/hooks/extensibility/sdk/runtime-state.ts)
- [src/hooks/extensibility/types.ts](src/hooks/extensibility/types.ts)
- [src/mcp/__tests__/state-paths.test.ts](src/mcp/__tests__/state-paths.test.ts)
- [src/mcp/__tests__/state-server-schema.test.ts](src/mcp/__tests__/state-server-schema.test.ts)
- [src/mcp/__tests__/state-server-team-tools.test.ts](src/mcp/__tests__/state-server-team-tools.test.ts)
- [src/mcp/__tests__/state-server.test.ts](src/mcp/__tests__/state-server.test.ts)
- [src/mcp/state-paths.ts](src/mcp/state-paths.ts)
- [src/mcp/state-server.ts](src/mcp/state-server.ts)
- [src/team/dag-schema.ts](src/team/dag-schema.ts)

</details>



## Purpose and Scope

The **omx-state MCP Server** is a Model Context Protocol server that provides Codex agents and runtime components with structured access to persistent state for workflow modes. As of epic #3491 (issue #3498), the MCP server operates as a read-only projection of `.omx/state/` session-scoped workflow state [src/mcp/state-server.ts:2-7](). State mutation operations (`state_write`, `state_clear`) are routed through `src/state/operations.ts` via the CLI parity surface or programmatic callers rather than direct MCP tool invocation [src/mcp/state-server.ts:38-46]().

Supported execution modes include `autopilot`, `autoresearch`, `team`, `ralph`, `ultrawork`, `ultraqa`, `ralplan`, `deep-interview`, `skill-active`, and `ultragoal` [src/mcp/state-server.ts:24-35]().

---

## Architecture Overview

The State Server is built using the `@modelcontextprotocol/sdk` [src/mcp/state-server.ts:12-16]() over stdio transport. It separates read-only MCP querying from core file operations and strict write-validation paths.

### Natural Language to Code Entity Space

The following diagram maps high-level workflow state management concepts to the underlying code entities in the codebase.

```mermaid
graph TB
    subgraph "Natural Language / Agent Space"
        Agent[""Codex Agent""]
        MCPClient[""MCP Client""]
    end
    
    subgraph "Code Entity Space: MCP and State Plane"
        Server[""Server Instance<br/>[src/mcp/state-server.ts:60-63]""]
        ToolHandler[""handleStateToolCall<br/>[src/mcp/state-server.ts:127-196]""]
        
        subgraph "Path Logic [src/mcp/state-paths.ts]"
            WDResolver[""resolveWorkingDirectoryForState"<br/>[src/mcp/state-paths.ts:192-197]""]
            ScopeResolver[""resolveStateScope"<br/>[src/mcp/__tests__/state-paths.test.ts:19-20]""]
        end
        
        subgraph "Tool Logic [src/state/operations.ts]"
            ReadOp[""state_read"<br/>[src/mcp/state-server.ts:68-90]""]
            ListOp[""state_list_active"<br/>[src/mcp/state-server.ts:92-104]""]
            StatusOp[""state_get_status"<br/>[src/mcp/state-server.ts:106-119]""]
        end
        
        WriterTools[""buildStateServerWriterTools<br/>[src/mcp/state-server.ts:204-206]""]
        ExecuteOp[""executeStateOperation<br/>[src/state/operations.ts]""]
    end
    
    subgraph "Persistence Layer"
        AtomicWrite[""writeAtomicFile"<br/>[src/state/operations.ts]""]
        RalphValidator[""validateAndNormalizeRalphState""]
        FS[""".omx/state/*.json""]
    end
    
    Agent -->|"Tool Call"| MCPClient
    MCPClient -->|"stdio"| Server
    Server --> ToolHandler
    
    ToolHandler --> WDResolver
    ToolHandler --> ScopeResolver
    ToolHandler --> ReadOp
    ToolHandler --> ListOp
    ToolHandler --> StatusOp
    
    ToolHandler -.->|"Deprecated / Blocked on MCP"| WriterTools
    WriterTools --> ExecuteOp
    ExecuteOp --> RalphValidator
    ExecuteOp --> AtomicWrite
    AtomicWrite --> FS
```

**Sources:** [src/mcp/state-server.ts:2-63](), [src/mcp/state-server.ts:127-206](), [src/state/operations.ts:1-25]()

---

## State Management Tools

The MCP server exposes a read-only tool surface, while writer tools are restricted to CLI parity and programmatic execution [src/mcp/state-server.ts:38-56]().

### Tool Reference

| Tool Name | Surface | Purpose | Required Inputs |
|:---|:---|:---|:---|
| `state_read` | Read-only MCP | Reads JSON state for a specific mode. | `mode` [src/mcp/state-server.ts:68-90]() |
| `state_list_active` | Read-only MCP | Lists all currently active modes. | None [src/mcp/state-server.ts:92-104]() |
| `state_get_status` | Read-only MCP | Gets detailed status for a mode or all modes. | None [src/mcp/state-server.ts:106-119]() |
| `state_write` | CLI / Programmatic | Updates or creates mode state with validation. | `mode` [src/mcp/state-server.ts:207-233]() |
| `state_clear` | CLI / Programmatic | Clears mode state. | `mode` [src/mcp/state-server.ts:1-20]() |

### Read-Only Enforcement
When an MCP client attempts to call `state_write` or `state_clear`, the server intercepts the request in `handleStateToolCall` and returns an error (`mcp_state_server_read_only`) unless explicit internal bypass options (`allowWriterTools`) are enabled [src/mcp/state-server.ts:156-179]().

**Sources:** [src/mcp/state-server.ts:38-120](), [src/mcp/state-server.ts:156-233]()

---

## Session Scoping and Path Resolution

State files are stored within `.omx/state/` or session-specific subdirectories under `.omx/state/sessions/{session_id}/` [src/mcp/__tests__/state-server.test.ts:90-94]().

### Path Resolution and Binding

```mermaid
graph TB
    subgraph "Path & Scope Resolution [src/mcp/state-paths.ts]"
        Input[""Tool Request / CLI Args""] --> SessionResolve[""readCurrentSessionId / readCanonicalSessionBindingSnapshot""]
        SessionResolve --> CheckScope{"Session ID present?"}
        
        CheckScope -->|Yes| SessionDir[""".omx/state/sessions/{session_id}/""]
        CheckScope -->|No| RootDir[""".omx/state/""]
        
        SessionDir --> ModeFile["""{mode}-state.json""]
        RootDir --> ModeFile
    end
```

**Sources:** [src/mcp/state-paths.ts:1-45](), [src/mcp/__tests__/state-paths.test.ts:125-146]()

---

## Atomic Operations and Concurrency

State mutation operations rely on serialized queueing and atomic file replacement to prevent corruption.

### Concurrency Flow

```mermaid
sequenceDiagram
    participant Caller as CLI / Programmatic Caller
    participant Exec as executeStateOperation [src/state/operations.ts]
    participant Lock as withStateWriteLock
    participant FS as File System
    
    Caller->>Exec: Request write operation
    Exec->>Lock: Acquire file lock
    Lock->>FS: Write to temporary file (.tmp.[pid].[time])
    FS-->>Lock: Acknowledge write
    Lock->>FS: Atomic rename to target .json
    FS-->>Lock: Success
    Lock-->>Exec: Return result payload
    Exec-->>Caller: JSON response
```

**Sources:** [src/state/operations.ts:1-30]()

---

## Validation, Mode Management, and Ralph Rules

State writes pass through strict validation schemas to ensure mode invariants are preserved. For instance, writing invalid phases or mismatched session state results in an immediate rejection error before any disk mutation occurs [src/mcp/__tests__/state-server.test.ts:84-122]().

Modes like `ultrawork` allow overlapping execution with other tracked workflow modes, whereas exclusive mode transitions are regulated by state transition reconciliation logic [src/mcp/__tests__/state-server.test.ts:124-160]().

**Sources:** [src/mcp/__tests__/state-server.test.ts:84-160]()

---

## Legacy Team Tool Deprecation and CLI Interop

Legacy `team_*` MCP tools are hard-deprecated on the state server. When invoked, they return a structured deprecation error pointing callers to the CLI interop surface [src/mcp/state-server.ts:136-154]().

- **Error Code**: `deprecated_cli_only` [src/mcp/state-server.ts:147]()
- **Authoritative Command**: `omx team api <operation> --input '<json-object>' --json` [docs/interop-team-mutation-contract.md:7-11]()

**Sources:** [src/mcp/state-server.ts:136-154](), [docs/interop-team-mutation-contract.md:1-15]()

---

# Page: Memory and Notepad Server

# Memory and Notepad Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/cleanup.test.ts](src/cli/__tests__/cleanup.test.ts)
- [src/cli/cleanup.ts](src/cli/cleanup.ts)
- [src/mcp/__tests__/bootstrap.test.ts](src/mcp/__tests__/bootstrap.test.ts)
- [src/mcp/__tests__/code-intel-server.test.ts](src/mcp/__tests__/code-intel-server.test.ts)
- [src/mcp/__tests__/memory-server.test.ts](src/mcp/__tests__/memory-server.test.ts)
- [src/mcp/__tests__/server-lifecycle.test.ts](src/mcp/__tests__/server-lifecycle.test.ts)
- [src/mcp/__tests__/trace-server.test.ts](src/mcp/__tests__/trace-server.test.ts)
- [src/mcp/bootstrap.ts](src/mcp/bootstrap.ts)
- [src/mcp/code-intel-server.ts](src/mcp/code-intel-server.ts)
- [src/mcp/lifecycle-telemetry.ts](src/mcp/lifecycle-telemetry.ts)
- [src/mcp/memory-server.ts](src/mcp/memory-server.ts)
- [src/mcp/trace-server.ts](src/mcp/trace-server.ts)

</details>



**Purpose**: The Memory and Notepad Server is an MCP server providing persistent project memory and session notepad capabilities to agents. It manages two distinct storage systems: structured project memory (`.omx/project-memory.json`) for long-term project context, and a section-based notepad (`.omx/notepad.md`) for working memory and session notes. For mode state management, see [State Server](6.2). For observability and turn tracking, see [Trace Server](6.5).

**Sources**: [src/mcp/memory-server.ts:1-5]()

---

## Architecture Overview

The memory server implements the stdio-based MCP protocol, exposing 10 tools organized into two distinct domains: project memory tools and notepad tools. It operates as a standalone Node.js process spawned by the Codex CLI during initialization.

Title: Memory Server Architecture and Data Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Agent["AgentExecutionLoop"]
        ToolDispatch["MCPToolDispatcher"]
    end
    
    subgraph "CodeEntitySpace"
        Server["Server<br/>src/mcp/memory-server.ts:36"]
        MemoryHandler["handleMemoryToolCall<br/>src/mcp/memory-server.ts:171"]
        Bootstrap["autoStartStdioMcpServer<br/>src/mcp/bootstrap.ts"]
    end
    
    subgraph "PersistenceLayer"
        MemoryFile[".omx/project-memory.json<br/>ProjectMemory"]
        NotepadFile[".omx/notepad.md<br/>MarkdownSections"]
    end
    
    Agent -->|"call_tool"| ToolDispatch
    ToolDispatch <-->|"stdioJSON-RPC"| Server
    Server -->|"route_tools"| MemoryHandler
    MemoryHandler <-->|"getMemoryPath/getNotepadPath"| MemoryFile
    MemoryHandler <-->|"parse/replace/append"| NotepadFile
    Bootstrap -.->|"lifecycle_management"| Server
```

**Sources**: [src/mcp/memory-server.ts:7-40](), [src/mcp/memory-server.ts:171-174](), [src/mcp/bootstrap.ts:64-71]()

### Lifecycle Management

The server delegates stdio lifecycle bootstrapping to the shared `autoStartStdioMcpServer` helper, which handles stdin close, SIGTERM, and SIGINT signals for graceful shutdown. It also includes a watchdog to detect parent process death and duplicate sibling processes.

| Event | Handler | Behavior |
|-------|---------|----------|
| `stdin.end()` | `shutdown()` | Closes server connection [src/mcp/bootstrap.ts:241-243]() |
| `SIGTERM` | `shutdown()` | Graceful termination [src/mcp/bootstrap.ts:245-247]() |
| `SIGINT` | `shutdown()` | Graceful termination [src/mcp/bootstrap.ts:249-251]() |
| Parent Gone | `isParentProcessAlive` | Watchdog exits if parent PID is lost [src/mcp/bootstrap.ts:183-197]() |
| Duplicate Sibling | `analyzeDuplicateSiblingState` | Older instances exit if newer ones start [src/mcp/bootstrap.ts:132-200]() |

**Sources**: [src/mcp/memory-server.ts:457](), [src/mcp/bootstrap.ts:208-252]()

---

## Project Memory System

Project memory provides structured, persistent context about the project's technical configuration, conventions, and directives. The data model supports five top-level sections plus array-based notes and directives.

### Data Model

```typescript
interface ProjectMemory {
  techStack?: string;
  build?: string;
  conventions?: string;
  structure?: string;
  notes?: Array<{ category: string; content: string; timestamp: string }>;
  directives?: Array<{ directive: string; priority: string; context?: string; timestamp: string }>;
}
```

**Sources**: [src/mcp/memory-server.ts:27-34]()

### Project Memory Tools

Title: Project Memory Tool Organization and Code Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ReadReq["ReadProjectMemory"]
        WriteReq["WriteProjectMemory"]
        NoteReq["AddCategorizedNote"]
        DirReq["AddPersistentDirective"]
    end
    
    subgraph "CodeEntitySpace"
        ToolRead["project_memory_read<br/>src/mcp/memory-server.ts:45"]
        ToolWrite["project_memory_write<br/>src/mcp/memory-server.ts:56"]
        ToolNote["project_memory_add_note<br/>src/mcp/memory-server.ts:69"]
        ToolDir["project_memory_add_directive<br/>src/mcp/memory-server.ts:82"]
    end
    
    subgraph "Storage"
        MemFile[".omx/project-memory.json"]
    end
    
    ReadReq --> ToolRead
    WriteReq --> ToolWrite
    NoteReq --> ToolNote
    DirReq --> ToolDir
    
    ToolRead -->|"readFile"| MemFile
    ToolWrite -->|"writeFile"| MemFile
    ToolNote -->|"appendNotes"| MemFile
    ToolDir -->|"appendDirectives"| MemFile
```

**Sources**: [src/mcp/memory-server.ts:41-94]()

### Tool Behavior

| Tool | Operation | Atomicity | Merge Semantics |
|------|-----------|-----------|-----------------|
| `project_memory_read` | Read section or full memory | N/A | Returns `{exists: false}` if file missing [src/mcp/memory-server.ts:190-192]() |
| `project_memory_write` | Replace or merge entire memory | Atomic (Temp file) | `merge=true`: shallow spread; `merge=false`: replace [src/mcp/memory-server.ts:209-217]() |
| `project_memory_add_note` | Append timestamped note | Atomic (Temp file) | Reads existing, appends, writes [src/mcp/memory-server.ts:231-242]() |
| `project_memory_add_directive` | Append timestamped directive | Atomic (Temp file) | Reads existing, appends, writes [src/mcp/memory-server.ts:251-262]() |

**Note**: Project memory operations use an atomic write pattern (write to `.tmp` then rename) to prevent corruption.

**Sources**: [src/mcp/memory-server.ts:188-262](), [src/mcp/memory-server.ts:293-296]()

---

## Notepad System

The notepad provides a session-based working memory system using section-delimited markdown. It supports three sections with distinct retention policies and update semantics.

### Notepad Sections

| Section | Header | Purpose | Retention | Max Size |
|---------|--------|---------|-----------|----------|
| PRIORITY | `## PRIORITY` | High-priority context for current focus | Manual | 500 chars (enforced) |
| WORKING MEMORY | `## WORKING MEMORY` | Timestamped session entries | Prunable (7 days default) | Unlimited |
| MANUAL | `## MANUAL` | User-curated notes | Never auto-pruned | Unlimited |

**Sources**: [src/mcp/memory-server.ts:96-163]()

### Section Parsing and Manipulation

The server implements three helper functions for markdown section manipulation:

Title: Notepad Section Manipulation Patterns
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Extract["extractSection<br/>src/mcp/memory-server.ts"]
        Replace["replaceSection<br/>src/mcp/memory-server.ts"]
        Append["appendToSection<br/>src/mcp/memory-server.ts"]
    end
    
    subgraph "UsagePatterns"
        Priority["notepad_write_priority<br/>replaceSection('PRIORITY')"]
        Working["notepad_write_working<br/>appendToSection('WORKING MEMORY')"]
        Manual["notepad_write_manual<br/>appendToSection('MANUAL')"]
        Prune["notepad_prune<br/>extractSection & filter & replaceSection"]
    end
    
    Extract -.-> Prune
    Replace -.-> Priority
    Replace -.-> Prune
    Append -.-> Working
    Append -.-> Manual
```

**Sources**: [src/mcp/memory-server.ts:421-455]()

### Section Parsing Implementation

The section extraction logic uses header markers to delimit boundaries:

1. **Find section start**: `content.indexOf('## ' + section.toUpperCase())` [src/mcp/memory-server.ts:422]()
2. **Find section end**: `content.indexOf('\n## ', startIndex + headerLength)` [src/mcp/memory-server.ts:425]()
3. **Extract**: `content.slice(startIndex, endIndex)` or to EOF if no next header [src/mcp/memory-server.ts:428-429]()

**Sources**: [src/mcp/memory-server.ts:421-429]()

---

## File Persistence Model

Both project memory and notepad use atomic file writes to prevent corruption from partial writes or process crashes.

### Atomic Write Pattern

Title: Atomic File Write Sequence
```mermaid
sequenceDiagram
    participant Tool as "handleMemoryToolCall"
    participant Tmp as "TempFile<br/>{path}.tmp.{pid}"
    participant Target as "TargetFile<br/>.omx/project-memory.json"
    
    Tool->>Tmp: writeFile(tmpPath, data)
    Tmp-->>Tool: write complete
    Tool->>Target: rename(tmpPath, targetPath)
    alt Rename Success
        Target-->>Tool: atomic replace
    else Rename Failure
        Tool->>Tmp: unlink(tmpPath)
        Tool-->>Tool: throw error
    end
```

**Sources**: [src/mcp/memory-server.ts:293-296](), [src/mcp/memory-server.ts:314-317](), [src/mcp/memory-server.ts:335-338]()

### Storage Paths

| File | Path Resolution | Scope |
|------|----------------|-------|
| Project Memory | `getMemoryPath(wd)` | Per-project [src/mcp/memory-server.ts:19-21]() |
| Notepad | `getNotepadPath(wd)` | Per-project [src/mcp/memory-server.ts:23-25]() |

**Working Directory Resolution**: The server uses `resolveWorkingDirectoryForState(workingDirectory)` to normalize the working directory, with fallback to `process.cwd()`.

**Sources**: [src/mcp/memory-server.ts:17-25](), [src/mcp/memory-server.ts:174-184]()

---

## Integration Points

### MCP Bootstrap Integration

The memory server uses the shared `autoStartStdioMcpServer` helper for lifecycle management:

| Function | File | Responsibility |
|----------|------|----------------|
| `autoStartStdioMcpServer('memory', server)` | [src/mcp/bootstrap.ts:208-252]() | Stdio transport creation, signal handling, graceful shutdown |
| `shouldAutoStartMcpServer('memory', env)` | [src/mcp/bootstrap.ts:199-206]() | Auto-start guard (checks `OMX_MEMORY_SERVER_DISABLE_AUTO_START`) |

**Sources**: [src/mcp/memory-server.ts:457](), [src/mcp/bootstrap.ts:1-252]()

### Error Handling

All tool handlers catch errors and return standardized error responses:

```json
{
  "content": [{"type": "text", "text": "{\"error\": \"...\"}"}],
  "isError": true
}
```

**Sources**: [src/mcp/memory-server.ts:179-184]()

---

# Page: Code Intelligence Server

# Code Intelligence Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/cleanup.test.ts](src/cli/__tests__/cleanup.test.ts)
- [src/cli/cleanup.ts](src/cli/cleanup.ts)
- [src/mcp/__tests__/bootstrap.test.ts](src/mcp/__tests__/bootstrap.test.ts)
- [src/mcp/__tests__/code-intel-server.test.ts](src/mcp/__tests__/code-intel-server.test.ts)
- [src/mcp/__tests__/memory-server.test.ts](src/mcp/__tests__/memory-server.test.ts)
- [src/mcp/__tests__/server-lifecycle.test.ts](src/mcp/__tests__/server-lifecycle.test.ts)
- [src/mcp/__tests__/trace-server.test.ts](src/mcp/__tests__/trace-server.test.ts)
- [src/mcp/bootstrap.ts](src/mcp/bootstrap.ts)
- [src/mcp/code-intel-server.ts](src/mcp/code-intel-server.ts)
- [src/mcp/lifecycle-telemetry.ts](src/mcp/lifecycle-telemetry.ts)
- [src/mcp/memory-server.ts](src/mcp/memory-server.ts)
- [src/mcp/trace-server.ts](src/mcp/trace-server.ts)

</details>



The Code Intelligence Server (`omx_code_intel`) provides LSP-like diagnostics, symbol extraction, and AST-based code search and refactoring tools to agents. It implements a pragmatic approach by wrapping existing CLI tools (`tsc`, `ast-grep`/`sg`, `grep`) rather than implementing a full Language Server Protocol server, trading some precision for simplicity and broad language support.

For state management and workflow persistence, see [State Server](6.2). For project context and notes, see [Memory and Notepad Server](6.3). For general MCP architecture and stdio lifecycle, see [MCP Architecture and Bootstrap](6.1).

---

## Tool Catalog

The server exposes nine MCP tools organized into three categories:

| Category | Tool | Purpose | Backend |
|----------|------|---------|---------|
| **Diagnostics** | `lsp_diagnostics` | Get errors/warnings for a file | `tsc --noEmit` [src/mcp/code-intel-server.ts:93-130]() |
| | `lsp_diagnostics_directory` | Project-level type checking | `tsc --noEmit` [src/mcp/code-intel-server.ts:93-130]() |
| | `lsp_servers` | List available backends and versions | System checks |
| **Symbol Operations** | `lsp_document_symbols` | Extract symbol outline from file | Regex patterns [src/mcp/code-intel-server.ts:142-164]() |
| | `lsp_workspace_symbols` | Search symbols by name | File walk + regex [src/mcp/code-intel-server.ts:166-190]() |
| | `lsp_hover` | Get type info at position | Regex extraction |
| | `lsp_find_references` | Find symbol references | `grep -rn` |
| **AST Refactoring** | `ast_grep_search` | Structural code search | `ast-grep run` [src/mcp/code-intel-server.ts:192-261]() |
| | `ast_grep_replace` | Structural code replacement | `ast-grep run --rewrite` [src/mcp/code-intel-server.ts:192-261]() |

Sources: [src/mcp/code-intel-server.ts:31-46](), [src/mcp/__tests__/code-intel-server.test.ts:7-18]()

---

## Architecture: CLI Wrappers Over LSP

### Design Philosophy

The Code Intelligence Server uses **CLI tool wrappers** rather than implementing full LSP protocol. This design choice provides:

- **Simplicity**: No protocol parsing, just `exec` and stdout parsing [src/mcp/code-intel-server.ts:32-47]().
- **Language independence**: Tools like `ast-grep` already support multiple languages.
- **Zero infrastructure**: No language server daemons to manage; tools are invoked on-demand via `execFileAsync` [src/mcp/code-intel-server.ts:20-20]().
- **Pragmatic precision**: Good-enough results for agent workflows by using standard compilers like `tsc` [src/mcp/code-intel-server.ts:93-130]().

### System Flow: Tool Execution

The following diagram bridges natural language tool requests (Natural Language Space) to internal code entity functions (Code Entity Space).

**Diagram: Code Intelligence Data Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentCall["UserPrompt: 'Check types in file.ts'"]
    end
    
    subgraph "CodeEntitySpace"
        Server["Server instance<br/>src/mcp/code-intel-server.ts:7-18"]
        Handler["CallToolRequestSchema handler"]
        RunTsc["runTscDiagnostics()<br/>src/mcp/code-intel-server.ts:93-130"]
        ExtractSym["extractSymbols()<br/>src/mcp/code-intel-server.ts:166-190"]
        RunSg["ast_grep_search execution"]
    end
    
    subgraph "ExternalCLITools"
        TscBin["npx tsc"]
        SgBin["ast-grep / sg"]
    end
    
    AgentCall --> Server
    Server --> Handler
    Handler -->|"lsp_diagnostics"| RunTsc
    Handler -->|"lsp_document_symbols"| ExtractSym
    Handler -->|"ast_grep_search"| RunSg
    RunTsc --> TscBin
    RunSg --> SgBin
```
Sources: [src/mcp/code-intel-server.ts:7-47](), [src/mcp/__tests__/code-intel-server.test.ts:7-18]()

---

## Diagnostics System

### TypeScript Diagnostics via tsc

The server invokes `tsc --noEmit` to extract type errors without emitting output files:

1. **Project discovery**: Walk up from target directory to find `tsconfig.json` or `tsconfig.build.json` [src/mcp/code-intel-server.ts:78-84]().
2. **Invocation**: `npx tsc --noEmit --pretty false --incremental true` with an isolated build info file outside the workspace to prevent locking/pollution [src/mcp/code-intel-server.ts:104-108](), [src/mcp/__tests__/code-intel-server.test.ts:87-110]().
3. **Parsing**: Regex extracts diagnostics from compiler output [src/mcp/code-intel-server.ts:60-76]().

### Diagnostic Format

```typescript
interface Diagnostic {
  file: string;
  line: number;
  character: number;
  severity: 'error' | 'warning';
  code: string;
  message: string;
}
```

The parser uses regex `/^(.+?)\((\d+),(\d+)\):\s+(error|warning)\s+(TS\d+):\s+(.+)$/gm` to match tsc's output format [src/mcp/code-intel-server.ts:62-63]().

### Error Handling

The `exec` wrapper catches non-zero exit codes but still returns `stdout`, because **tsc exits with code 2 when type errors exist** but `stdout` contains diagnostic output [src/mcp/code-intel-server.ts:32-47]().

Sources: [src/mcp/code-intel-server.ts:49-130](), [src/mcp/__tests__/code-intel-server.test.ts:87-110]()

---

## Symbol Extraction and Search

### Regex-Based Symbol Extraction

The `extractSymbols` function [src/mcp/code-intel-server.ts:166-190]() uses language-specific regex patterns to identify symbols.

**Diagram: Symbol Pattern Matching Space**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Query["'Find all classes and functions'"]
    end
    
    subgraph "CodeEntitySpace"
        Patterns["SYMBOL_PATTERNS<br/>src/mcp/code-intel-server.ts:142-164"]
        Extractor["extractSymbols()<br/>src/mcp/code-intel-server.ts:166-190"]
        SymbolStruct["DocumentSymbol[]<br/>{name, kind, line, character}"]
    end
    
    Query --> Patterns
    Patterns --> Extractor
    Extractor --> SymbolStruct
```
Sources: [src/mcp/code-intel-server.ts:132-190]()

---

## AST Operations with ast-grep

### Tool Discovery and Safety

The server searches for `ast-grep` binaries or falls back to `npx @ast-grep/cli` [src/mcp/code-intel-server.ts:192-203](). 

The `ast_grep_replace` tool defaults to `dryRun: true` and only appends `--update-all` when `dryRun=false`, preventing unintended modifications [src/mcp/__tests__/code-intel-server.test.ts:41-52]().

Sources: [src/mcp/code-intel-server.ts:192-261](), [src/mcp/__tests__/code-intel-server.test.ts:40-52]()

---

## Server Lifecycle and Bootstrap

### Stdio-Based MCP Protocol

The Code Intelligence Server integrates with the standard OMX MCP server lifecycle via `autoStartStdioMcpServer` [src/mcp/bootstrap.ts:1-16](), [src/mcp/code-intel-server.ts:18-19]():

1. **Initialization**: Create MCP `Server` instance.
2. **Bootstrap**: Delegate transport and connection to the shared lifecycle helper, which manages parent watchdogs and duplicate sibling termination [src/mcp/bootstrap.ts:36-62]().

Sources: [src/mcp/bootstrap.ts:1-62](), [src/mcp/code-intel-server.ts:1-19]()

---

# Page: Trace Server

# Trace Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/cleanup.test.ts](src/cli/__tests__/cleanup.test.ts)
- [src/cli/cleanup.ts](src/cli/cleanup.ts)
- [src/mcp/__tests__/bootstrap.test.ts](src/mcp/__tests__/bootstrap.test.ts)
- [src/mcp/__tests__/code-intel-server.test.ts](src/mcp/__tests__/code-intel-server.test.ts)
- [src/mcp/__tests__/memory-server.test.ts](src/mcp/__tests__/memory-server.test.ts)
- [src/mcp/__tests__/server-lifecycle.test.ts](src/mcp/__tests__/server-lifecycle.test.ts)
- [src/mcp/__tests__/trace-server.test.ts](src/mcp/__tests__/trace-server.test.ts)
- [src/mcp/bootstrap.ts](src/mcp/bootstrap.ts)
- [src/mcp/code-intel-server.ts](src/mcp/code-intel-server.ts)
- [src/mcp/lifecycle-telemetry.ts](src/mcp/lifecycle-telemetry.ts)
- [src/mcp/memory-server.ts](src/mcp/memory-server.ts)
- [src/mcp/trace-server.ts](src/mcp/trace-server.ts)

</details>



## Purpose and Scope

The Trace Server is an MCP server that provides observability and debugging capabilities for agent execution flows. It reads turn logs and mode state files to construct timelines and aggregate statistics, enabling agents to understand their own execution history and debug workflow issues.

For general MCP architecture and lifecycle management, see [6.1 MCP Architecture and Bootstrap](). For the notify-hook system that produces the log data consumed by this server, see [7.1 notify-hook Overview](). For mode state persistence, see [6.2 State Server]().

Sources: [src/mcp/trace-server.ts:1-6]()

---

## Architecture and Data Sources

The Trace Server operates as a **read-only observer** of agent execution. It does not modify state; instead, it aggregates data from multiple persistence layers to provide a unified view of agent activity.

### Component Architecture

Title: Trace Server Data Flow and Components
```mermaid
graph TB
    subgraph "Agent_Execution_[Code_Space]"
        CodexCLI["CodexCLI<br/>Agent Process"]
        NotifyHook["notifyHook<br/>notify-hook.js"]
    end
    
    subgraph "Persistence_Layer_[Storage_Space]"
        TurnLogs["TurnLogs<br/>.omx/logs/turns-*.jsonl"]
        ModeState["ModeState<br/>.omx/state/*-state.json"]
        Metrics["Metrics<br/>.omx/metrics.json"]
    end
    
    subgraph "Trace_Server_[omx-trace]"
        TraceServer["TraceServer<br/>src/mcp/trace-server.ts"]
        TimelineTool["traceTimelineTool<br/>trace_timeline"]
        SummaryTool["traceSummaryTool<br/>trace_summary"]
    end
    
    subgraph "Data_Readers_[Logic_Space]"
        IterateLogEntries["iterateLogEntries()<br/>JSONL Stream Parser"]
        ReadModeEvents["readModeEvents()<br/>State Transition Reader"]
        ReadMetrics["readMetrics()<br/>Metrics Reader"]
    end
    
    CodexCLI -->|"fires on turn complete"| NotifyHook
    NotifyHook -->|"appends JSONL"| TurnLogs
    CodexCLI -->|"writes via state MCP"| ModeState
    NotifyHook -->|"updates"| Metrics
    
    TimelineTool -->|"uses"| IterateLogEntries
    TimelineTool -->|"uses"| ReadModeEvents
    SummaryTool -->|"uses"| IterateLogEntries
    SummaryTool -->|"uses"| ReadModeEvents
    SummaryTool -->|"uses"| ReadMetrics
    
    IterateLogEntries -->|"reads"| TurnLogs
    ReadModeEvents -->|"reads"| ModeState
    ReadMetrics -->|"reads"| Metrics
    
    TraceServer -->|"registers"| TimelineTool
    TraceServer -->|"registers"| SummaryTool
```

Sources: [src/mcp/trace-server.ts:204-237](), [src/mcp/bootstrap.ts:63-69]()

### Data Source Details

| Data Source | Location | Format | Producer | Content |
|-------------|----------|--------|----------|---------|
| Turn Logs | `.omx/logs/turns-YYYY-MM-DD.jsonl` | JSONL | `notify-hook.js` | Individual turn metadata with timestamps |
| Mode State | `.omx/state/{mode}-state.json` | JSON | `state-server.ts` | Mode transitions (`started_at`, `completed_at`) |
| Metrics | `.omx/metrics.json` | JSON | `notify-hook.js` | Token usage and turn counts |

Sources: [src/mcp/trace-server.ts:55-77](), [src/mcp/trace-server.ts:140-178](), [src/mcp/trace-server.ts:191-200]()

---

## MCP Tool Definitions

The Trace Server exposes two tools via the MCP protocol, both designed for agent-driven introspection.

### `trace_timeline` Tool

Displays chronological agent flow trace timeline, merging turn events and mode transitions into a unified time-ordered sequence.

**Input Schema:**
```typescript
{
  last?: number,           // Show only last N entries
  filter?: 'all' | 'turns' | 'modes',  // Filter event types
  workingDirectory?: string
}
```

**Output:**
```typescript
{
  entryCount: number,      // Entries in response
  totalAvailable: number,  // Total before filtering
  filter: string,
  timeline: Array<{
    timestamp: string,     // ISO 8601
    type: string,          // 'turn' | 'mode_start' | 'mode_end'
    // Turn-specific fields
    turn_type?: string,
    thread_id?: string,
    input_preview?: string,
    output_preview?: string,
    // Mode-specific fields
    mode?: string,
    phase?: string,
    active?: boolean,
    scope?: string,
    path?: string
  }>
}
```

Sources: [src/mcp/trace-server.ts:209-226]()

### `trace_summary` Tool

Provides aggregate statistics for agent flow trace, including turn counts, mode usage, token consumption, and timing.

**Input Schema:**
```typescript
{
  workingDirectory?: string
}
```

**Output:**
```typescript
{
  turns: {
    total: number,
    byType: Record<string, number>,  // Type -> count
    firstAt: string | null,          // ISO 8601
    lastAt: string | null,
    durationMs: number,
    durationFormatted: string        // "Xm Ys"
  },
  modes: Record<string, { starts: number, ends: number }>,
  metrics: {
    total_turns: number,
    session_turns: number,
    last_activity: string,
    session_input_tokens?: number,
    session_output_tokens?: number,
    session_total_tokens?: number
  }
}
```

Sources: [src/mcp/trace-server.ts:228-237]()

---

## Log File Reading Strategy

The Trace Server uses a streaming approach to handle large JSONL files without loading entire logs into memory.

### JSONL Streaming Architecture

Title: Log File Processing Pipeline
```mermaid
graph LR
    subgraph "File_System_[Disk]"
        LogDir["logsDir<br/>.omx/logs/"]
        File1["file1<br/>turns-2024-01-15.jsonl"]
        File2["file2<br/>turns-2024-01-16.jsonl"]
        File3["file3<br/>turns-2024-01-17.jsonl"]
    end
    
    subgraph "iterateLogEntries_[AsyncGenerator]"
        ReadDir["readdir()<br/>Directory Scanner"]
        SortFiles["sortFiles<br/>Filename Sorter"]
        CreateStream["createReadStream()<br/>File Stream"]
        ReadlineIface["createInterface()<br/>Line Reader"]
        ParseJSON["JSON.parse()<br/>Parser"]
    end
    
    subgraph "Consumers_[Logic]"
        ReadLogFiles["readLogFiles()<br/>Batch Loader"]
        SummarizeLogFiles["summarizeLogFiles()<br/>Stats Aggregator"]
    end
    
    LogDir --> ReadDir
    ReadDir --> SortFiles
    SortFiles --> File1
    SortFiles --> File2
    SortFiles --> File3
    
    File1 --> CreateStream
    File2 --> CreateStream
    File3 --> CreateStream
    
    CreateStream --> ReadlineIface
    ReadlineIface --> ParseJSON
    ParseJSON --> ReadLogFiles
    ParseJSON --> SummarizeLogFiles
```

Sources: [src/mcp/trace-server.ts:55-77]()

### Last-N Entry Optimization

When the `last` parameter is provided, the server uses the `keepLastEntries` function with a **bounded buffer and insertion sort** to avoid loading all entries into memory [src/mcp/trace-server.ts:36-53]().

This maintains O(limit) memory usage even when processing thousands of log entries by replacing the oldest entry in the buffer only if the new entry is newer chronologically [src/mcp/trace-server.ts:45-52]().

Sources: [src/mcp/trace-server.ts:36-53](), [src/mcp/trace-server.ts:79-95]()

---

## Mode Event Extraction

Mode events (workflow starts/ends) are extracted from state files. The server prioritizes session-scoped state over global state using `listModeStateFilesWithScopePreference` [src/mcp/trace-server.ts:16]().

### Mode Event Discovery

Title: Mode State Transition Extraction
```mermaid
graph TB
    subgraph "State_Files_[.omx/state/]"
        GlobalState["GlobalState<br/>*-state.json"]
        SessionState["SessionState<br/>sessions/{id}/*-state.json"]
    end
    
    subgraph "readModeEvents()_Logic"
        ListFiles["listModeStateFilesWithScopePreference()"]
        ParseJSON["JSON.parse()"]
        ExtractStart["Extract started_at<br/>→ mode_start"]
        ExtractEnd["Extract completed_at<br/>→ mode_end"]
        SortEvents["Sort by timestamp"]
    end
    
    subgraph "ModeEvent_Object"
        Event["ModeEvent<br/>{ timestamp, event, mode, details }"]
    end
    
    GlobalState --> ListFiles
    SessionState --> ListFiles
    ListFiles --> ParseJSON
    ParseJSON --> ExtractStart
    ParseJSON --> ExtractEnd
    ExtractStart --> Event
    ExtractEnd --> Event
    Event --> SortEvents
```

Sources: [src/mcp/trace-server.ts:140-178](), [src/mcp/__tests__/trace-server.test.ts:8-34]()

### Mode State Schema

Each mode state file contains optional `started_at` and `completed_at` timestamps. The `readModeEvents()` function transforms these into `ModeEvent` objects [src/mcp/trace-server.ts:140-178]():

- If `data.started_at` exists → emit `mode_start` event [src/mcp/trace-server.ts:147-158]().
- If `data.completed_at` exists → emit `mode_end` event [src/mcp/trace-server.ts:160-171]().

Sources: [src/mcp/trace-server.ts:147-171]()

---

## Timeline Construction

The `trace_timeline` tool merges turn logs and mode events into a unified chronological sequence.

### Merge Strategy

Title: Timeline Merging Logic
```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Tool as "traceTimelineTool"
    participant LogReader as "readLogFiles()"
    participant ModeReader as "readModeEvents()"
    
    Client->>Tool: trace_timeline { filter: 'all', last: 50 }
    
    alt filter !== 'modes'
        Tool->>LogReader: Read turn logs
        LogReader-->>Tool: TraceEntry[]
    else filter === 'modes'
        Note over LogReader: Skip turn logs
    end
    
    alt filter !== 'turns'
        Tool->>ModeReader: Read mode state
        ModeReader-->>Tool: ModeEvent[]
    else filter === 'turns'
        Note over ModeReader: Skip mode events
    end
    
    Tool->>Tool: Merge TraceEntry[] and ModeEvent[]
    Tool->>Tool: Sort by timestamp (ascending)
    
    alt last parameter set
        Tool->>Tool: Slice last N entries
    end
    
    Tool-->>Client: { timeline: [...], entryCount, totalAvailable }
```

Sources: [src/mcp/trace-server.ts:256-291]()

---

## Working Directory Resolution

The Trace Server uses the `resolveWorkingDirectoryForState` mechanism to determine which `.omx/` directory to read from [src/mcp/trace-server.ts:16]().

Title: Path Resolution and Policy Enforcement
```mermaid
graph LR
    ToolArgs["ToolArgs<br/>workingDirectory"]
    Resolve["resolveWorkingDirectoryForState()"]
    Cwd["process.cwd()"]
    OmxDir["OmxDir<br/>.omx/ directory"]
    
    ToolArgs -->|"input"| Resolve
    Resolve -->|"fallback"| Cwd
    Cwd --> OmxDir
```

Sources: [src/mcp/trace-server.ts:16](), [src/mcp/__tests__/trace-server.test.ts:132-137]()

---

## Lifecycle and Bootstrap

The Trace Server uses the shared `autoStartStdioMcpServer` helper for stdio lifecycle management [src/mcp/trace-server.ts:17]().

### Server Initialization

The server instance is created with `name: 'omx-trace'` and `version: '0.1.0'` [src/mcp/trace-server.ts:205-206](). It registers its tools and then connects to stdio transport via the bootstrap utility which manages the `StdioServerTransport` [src/mcp/bootstrap.ts:196-220]().

Sources: [src/mcp/trace-server.ts:205-206](), [src/mcp/bootstrap.ts:196-220]()

### Graceful Shutdown

The bootstrap system ensures the server exits cleanly when stdin closes or process signals (`SIGTERM`, `SIGINT`) are received by invoking `server.close()` [src/mcp/bootstrap.ts:245-251]().

Sources: [src/mcp/bootstrap.ts:245-251](), [src/mcp/__tests__/server-lifecycle.test.ts:172-216]()

---

## Error Handling

The Trace Server uses defensive parsing to handle malformed or missing data:

### JSONL Parsing
Malformed lines are caught during iteration. The error is logged to `process.stderr`, but iteration continues to subsequent lines [src/mcp/trace-server.ts:68-75]().

### Mode State Parsing
Invalid state files are caught during the `readModeEvents` loop, preventing a single corrupted file from failing the entire timeline request [src/mcp/trace-server.ts:145-175]().

### Missing Data Handling
- If `.omx/logs/` is missing, `iterateLogEntries()` returns an empty generator [src/mcp/trace-server.ts:56]().
- If `metrics.json` is missing, `readMetrics()` returns `null` [src/mcp/trace-server.ts:191-199]().

Sources: [src/mcp/trace-server.ts:56](), [src/mcp/trace-server.ts:191-199]()

---

# Page: Team Server

# Team Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contracts/repo-aware-team-dag-decomposition.md](docs/contracts/repo-aware-team-dag-decomposition.md)
- [docs/interop-team-mutation-contract.md](docs/interop-team-mutation-contract.md)
- [docs/reference/team-allocation-rebalance-policy.md](docs/reference/team-allocation-rebalance-policy.md)
- [src/mcp/__tests__/state-server-schema.test.ts](src/mcp/__tests__/state-server-schema.test.ts)
- [src/mcp/__tests__/state-server-team-tools.test.ts](src/mcp/__tests__/state-server-team-tools.test.ts)
- [src/mcp/__tests__/state-server.test.ts](src/mcp/__tests__/state-server.test.ts)
- [src/mcp/state-server.ts](src/mcp/state-server.ts)
- [src/team/__tests__/mcp-comm.test.ts](src/team/__tests__/mcp-comm.test.ts)
- [src/team/__tests__/team-ops-contract.test.ts](src/team/__tests__/team-ops-contract.test.ts)
- [src/team/dag-schema.ts](src/team/dag-schema.ts)
- [src/team/mcp-comm.ts](src/team/mcp-comm.ts)
- [src/team/state/dispatch.ts](src/team/state/dispatch.ts)
- [src/team/state/mailbox.ts](src/team/state/mailbox.ts)
- [src/team/team-ops.ts](src/team/team-ops.ts)

</details>



The Team Server is an MCP server that provides programmatic job lifecycle management for multi-agent tmux teams. It exposes tools that enable agents to spawn, monitor, and clean up worker teams as background jobs. This allows long-running parallel execution workflows to be orchestrated from within agent sessions without blocking the leader.

For information about the underlying team runtime and worker coordination, see **Section 5 (Team Mode)**.

---

## Purpose and Scope

The Team Server implements a **job-based team execution model** where each team spawn is tracked as a persistent state projection. Unlike interactive team commands (`omx team start`), which block the leader's shell, MCP-driven team workflows run through structured state projections and CLI interop [src/mcp/state-server.ts:136-154](). The server:

1.  **Exposes read-only state projections** via the `omx-state` MCP server (`state_read`, `state_list_active`, `state_get_status`) [src/mcp/state-server.ts:65-121]().
2.  **Routes team mutations** exclusively through the CLI interop layer (`omx team api`) to preserve runtime invariants [docs/interop-team-mutation-contract.md:7-11]().
3.  **Handles asynchronous communications** through worker inboxes, mailboxes, and dispatch requests [src/team/mcp-comm.ts:156-210]().
4.  **Enforces strict task lifecycles** with optimistic versioning, locking, and claim-safety guarantees [src/team/team-ops.ts:75-85](), [docs/reference/team-allocation-rebalance-policy.md:22-26]().

Sources: [src/mcp/state-server.ts:1-121](), [docs/interop-team-mutation-contract.md:1-15](), [src/team/mcp-comm.ts:156-210]()

---

## Architecture Overview

The following diagram bridges the **Natural Language Space** (Agent requests) to the **Code Entity Space** (MCP tools, state operations, and CLI interop handlers).

**Team Server Job Lifecycle Architecture**
```mermaid
graph TB
    subgraph "Natural Language Space (Agent)"
        Agent[""Agent Prompt:<br/>'Start a team to refactor X'"""]
        WaitReq[""Wait for team to finish"""]
    end
    
    subgraph "Code Entity Space (Team Server)"
        TS[""State Server<br/>src/mcp/state-server.ts""]
        StateRead[""state_read"""]
        StateList[""state_list_active"""]
        TeamAPI[""omx team api<br/>src/team/api-interop.js""]
    end
    
    subgraph "Runtime Control (Code Entities)"
        Ops[""operations.ts<br/>executeStateOperation()""]
        TeamOps[""team-ops.ts<br/>src/team/team-ops.ts""]
        Dispatch[""mcp-comm.ts<br/>queueInboxInstruction()""]
    end
    
    subgraph "Execution & Persistence"
        TeamState[""team state files<br/>.omx/state/team/""]
        AtomicWrite[""writeAtomic<br/>src/team/state.ts""]
        Tmux[""tmux Sessions & Panes"""]
    end

    Agent --> TeamAPI
    WaitReq --> TeamAPI
    
    TeamAPI --> TeamOps
    TeamOps --> AtomicWrite
    
    StateRead --> TS
    StateList --> TS
    
    TS --> Ops
    Ops --> TeamState
    
    TeamOps --> Dispatch
    Dispatch --> Tmux
    AtomicWrite -.-> TeamState
```

Sources: [src/mcp/state-server.ts:127-196](), [src/team/team-ops.ts:1-143](), [src/team/mcp-comm.ts:156-210]()

---

## MCP Tools and Interoperability

### Read-Only Projections and Hard-Deprecations

As of recent architectural updates, the MCP state server operates as a **read-only projection** of workflow state [src/mcp/state-server.ts:4-7](). Writer operations like `state_write` and `state_clear` have been removed from the public MCP tool surface and are restricted to internal CLI parity callers (`executeStateOperation`) [src/mcp/state-server.ts:37-46]().

Furthermore, granular legacy `team_*` tools (such as `team_send_message`, `team_create_task`, etc.) are **hard-deprecated** on the MCP server [src/mcp/state-server.ts:58-59](). Calling any `team_*` tool returns a structured deprecation error containing a migration hint pointing to the CLI interop surface [src/mcp/state-server.ts:136-154](), [src/mcp/__tests__/state-server-team-tools.test.ts:17-40]().

### Tool Surface Summary

| Tool Name | Scope / Surface | Implementation Target |
| :--- | :--- | :--- |
| `state_read` | MCP Read-Only | `executeStateOperation('state_read', args)` [src/mcp/state-server.ts:68-90]() |
| `state_list_active` | MCP Read-Only | `executeStateOperation('state_list_active', args)` [src/mcp/state-server.ts:92-104]() |
| `state_get_status` | MCP Read-Only | `executeStateOperation('state_get_status', args)` [src/mcp/state-server.ts:106-120]() |
| `state_write` | CLI / Programmatic Writer | `executeStateOperation('state_write', args)` [src/mcp/state-server.ts:204-210]() |
| `state_clear` | CLI / Programmatic Writer | `executeStateOperation('state_clear', args)` [src/mcp/state-server.ts:204-210]() |

Sources: [src/mcp/state-server.ts:37-121](), [src/mcp/__tests__/state-server-team-tools.test.ts:1-40](), [docs/interop-team-mutation-contract.md:1-58]()

---

## Team State and Communication

### State Gateway (`team-ops.ts`)

All team state modifications are funneled through `src/team/team-ops.ts`, which serves as the MCP-aligned gateway for team lifecycle, worker identity, task allocation, mailboxes, and dispatch locking [src/team/team-ops.ts:1-143](). The underlying persistence layer resides in `src/team/state.ts`, protected by atomic file writing and directory-based concurrency locks [src/team/team-ops.ts:1-11](), [src/team/team-ops.ts:143]().

### Message Dispatch System

Asynchronous communication between workers and leaders is coordinated by `src/team/mcp-comm.ts` [src/team/mcp-comm.ts:1-210](). Functions like `queueInboxInstruction` write directly to worker inboxes while enqueueing dispatch requests with specified transport preferences (`hook`, `prompt_stdin`, `tmux_send_keys`, or `mailbox`) [src/team/mcp-comm.ts:24-34](), [src/team/mcp-comm.ts:156-210]().

**Team Dispatch Flow**
```mermaid
graph TD
    subgraph "Dispatcher Entry"
        Req[""TeamDispatchRequestInput<br/>src/team/state/dispatch.ts""]
    end

    subgraph "Queue & Persistence"
        Queue[""queueInboxInstruction()<br/>src/team/mcp-comm.ts:156""]
        Enqueue[""enqueueDispatchRequest()<br/>src/team/team-ops.ts""]
        Inbox[""writeWorkerInbox()<br/>src/team/team-ops.ts""]
    end

    subgraph "Transport Execution"
        Notify[""TeamNotifier callback<br/>src/team/mcp-comm.ts:35""]
        Log[""logDispatchOutcome()<br/>src/team/mcp-comm.ts:69""]
    end

    Req --> Queue
    Queue --> Inbox
    Queue --> Enqueue
    Enqueue --> Notify
    Notify --> Log
```

Sources: [src/team/team-ops.ts:1-143](), [src/team/mcp-comm.ts:1-210](), [src/team/state/dispatch.ts:38-50]()

---

## Lifecycle Transitions and Gates

### Task Mutation Contract

External systems and interop brokers must mutate team tasks via the CLI interop contract [docs/interop-team-mutation-contract.md:7-11]():
1. **Read Task**: `omx team api read-task --json` [docs/interop-team-mutation-contract.md:18-19]()
2. **Claim Task**: `omx team api claim-task --json` (optimistic locking using version counters) [docs/interop-team-mutation-contract.md:20-21]()
3. **Transition Status**: `omx team api transition-task-status --json` (`in_progress -> completed|failed`) [docs/interop-team-mutation-contract.md:22-23]()
4. **Release Claim**: `omx team api release-task-claim --json` (returns task to `pending` status on rollback) [docs/interop-team-mutation-contract.md:24-24]()

### Allocation and Rebalancing Policy

Task distribution relies on role routing, lane bias, and dependency readiness checks [docs/reference/team-allocation-rebalance-policy.md:7-12](). Runtime monitoring (`monitorTeam()`) gathers task inventories, worker heartbeats, and lease expiry signals to recommend reassignments or surface missing verification evidence without bypassing claim-safety rules [docs/reference/team-allocation-rebalance-policy.md:13-20](), [docs/reference/team-allocation-rebalance-policy.md:41-47]().

Sources: [docs/interop-team-mutation-contract.md:1-58](), [docs/reference/team-allocation-rebalance-policy.md:1-60]()

---

# Page: Hook System

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/codex-native-hooks.md](docs/codex-native-hooks.md)
- [src/config/__tests__/commit-lore-guard.test.ts](src/config/__tests__/commit-lore-guard.test.ts)
- [src/config/commit-lore-guard.ts](src/config/commit-lore-guard.ts)
- [src/hooks/__tests__/keyword-detector.test.ts](src/hooks/__tests__/keyword-detector.test.ts)
- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/keyword-detector.ts](src/hooks/keyword-detector.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/modes/__tests__/base-autoresearch-contract.test.ts](src/modes/__tests__/base-autoresearch-contract.test.ts)
- [src/scripts/__tests__/codex-native-hook.test.ts](src/scripts/__tests__/codex-native-hook.test.ts)
- [src/scripts/codex-native-hook.ts](src/scripts/codex-native-hook.ts)
- [src/scripts/codex-native-pre-post.ts](src/scripts/codex-native-pre-post.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)
- [src/state/__tests__/workflow-transition.test.ts](src/state/__tests__/workflow-transition.test.ts)
- [src/state/workflow-transition-reconcile.ts](src/state/workflow-transition-reconcile.ts)
- [src/state/workflow-transition.ts](src/state/workflow-transition.ts)

</details>



**Purpose**: Overview of Codex native hooks and the notify-hook system for post-turn processing, auto-nudge, and team coordination [src/scripts/codex-native-hook.ts:1-73](), [src/scripts/notify-hook.ts:1-30]().

**Scope**: This is a parent page providing a high-level overview of the hook system architecture, native dispatching, turn processing, auto-nudge mechanics, team coordination, workflow transitions, and the plugin SDK surface. For detailed technical specifications, refer to the child sections below.

---

## 7.1. Codex Native Hooks

The native hook dispatcher (`[src/scripts/codex-native-hook.ts]`) intercepts official Codex CLI events such as `SessionStart`, `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `PreCompact`, and `Stop` [src/scripts/codex-native-hook.ts:120-145](), [docs/codex-native-hooks.md:72-79](). It normalizes payloads, registers hooks within `hooks.json`, and enforces safety guarantees including tool validation, lore commit checks, and conductor write guards [src/scripts/codex-native-hook.ts:146-178](), [src/scripts/codex-native-pre-post.ts:1-25]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        CodexEngine["Codex CLI Engine"]
        NativeDispatcher["src/scripts/codex-native-hook.ts"]
        PrePostValidators["src/scripts/codex-native-pre-post.ts"]
        SessionManager["src/hooks/session.ts"]
    end

    CodexEngine -->|"Fires Events"| NativeDispatcher
    NativeDispatcher -->|"Normalizes & Validates"| PrePostValidators
    NativeDispatcher -->|"Updates Bookkeeping"| SessionManager

    subgraph "Natural Language Space"
        EventMapping["Event Mapping & Payloads"]
        ToolSanitization["Pre/Post Tool Validation"]
        LoreGuard["Lore Commit & Conductor Guards"]
    end

    NativeDispatcher -.-> EventMapping
    PrePostValidators -.-> ToolSanitization
    NativeDispatcher -.-> LoreGuard
```

**Sources**: [src/scripts/codex-native-hook.ts:120-178](), [src/scripts/codex-native-pre-post.ts:1-25](), [src/hooks/session.ts:1-70]()

For details, see [Codex Native Hooks](#7.1).

---

## 7.2. notify-hook Overview

After each agent turn completes, Codex CLI invokes the notify-hook orchestrator (`[src/scripts/notify-hook.ts]`) [src/scripts/notify-hook.ts:3-19](). This component manages turn deduplication, distinguishes leader versus worker contexts, performs state I/O operations, and updates session metrics [src/scripts/notify-hook.ts:40-75]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        NotifyEntry["src/scripts/notify-hook.ts"]
        StateIO["src/scripts/notify-hook/state-io.js"]
        PayloadParser["src/scripts/notify-hook/payload-parser.js"]
        LogEngine["src/scripts/notify-hook/log.js"]
    end

    NotifyEntry -->|"Parses Payload"| PayloadParser
    NotifyEntry -->|"Reads/Writes State"| StateIO
    NotifyEntry -->|"Records Telemetry"| LogEngine

    subgraph "Natural Language Space"
        TurnDeduplication["Turn Deduplication"]
        LeaderWorkerContext["Leader vs Worker Context"]
        StateUpdates["Incremental State Updates"]
    end

    NotifyEntry -.-> TurnDeduplication
    StateIO -.-> StateUpdates
    PayloadParser -.-> LeaderWorkerContext
```

**Sources**: [src/scripts/notify-hook.ts:3-79](), [src/scripts/notify-hook/state-io.js:1-60]()

For details, see [notify-hook Overview](#7.2).

---

## 7.3. Auto-Nudge and Fallback Watcher

To prevent agents from stalling when asking for permission or lingering idle, the auto-nudge module (`[src/scripts/notify-hook/auto-nudge.ts]`) and fallback watcher (`[src/scripts/notify-fallback-watcher.ts]`) monitor agent activity [src/scripts/notify-hook/auto-nudge.ts:1-115](), [src/scripts/notify-fallback-watcher.ts:1-30](). They detect stall signatures, inject continuation prompts via tmux, govern nudge limits, and advance skill phases autonomously [src/scripts/notify-hook/auto-nudge.ts:111-135]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        FallbackDaemon["src/scripts/notify-fallback-watcher.ts"]
        AutoNudgeEngine["src/scripts/notify-hook/auto-nudge.ts"]
        TmuxInjector["src/scripts/notify-hook/tmux-injection.js"]
    end

    FallbackDaemon -->|"Triggers Watcher Loop"| AutoNudgeEngine
    AutoNudgeEngine -->|"Detects Stall Patterns"| TmuxInjector

    subgraph "Natural Language Space"
        StallDetection["Stall Pattern Detection"]
        TmuxInjection["Tmux Prompt Injection"]
        PhaseTransitions["Skill Phase Transitions"]
    end

    AutoNudgeEngine -.-> StallDetection
    TmuxInjector -.-> TmuxInjection
    FallbackDaemon -.-> PhaseTransitions
```

**Sources**: [src/scripts/notify-hook/auto-nudge.ts:1-135](), [src/scripts/notify-fallback-watcher.ts:1-40]()

For details, see [Auto-Nudge and Fallback Watcher](#7.3).

---

## 7.4. Team Coordination Hooks

Multi-agent team execution relies on coordination hooks (`[src/scripts/notify-hook/team-worker.js]`, `[src/scripts/notify-hook/team-dispatch.js]`, and `[src/scripts/notify-hook/team-leader-nudge.js]`) [src/scripts/notify-hook.ts:60-86](). These components process worker heartbeats, dispatch tasks across team channels, safeguard tmux panes, and detect leader staleness to prompt team leaders when necessary [src/scripts/notify-hook/team-leader-nudge.js:1-30](), [src/scripts/notify-hook/team-worker.js:1-40]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        TeamWorker["src/scripts/notify-hook/team-worker.js"]
        TeamDispatch["src/scripts/notify-hook/team-dispatch.js"]
        LeaderNudge["src/scripts/notify-hook/team-leader-nudge.js"]
    end

    TeamWorker -->|"Updates Heartbeats"| TeamDispatch
    TeamDispatch -->|"Queues Messages"| LeaderNudge

    subgraph "Natural Language Space"
        HeartbeatTracking["Worker Heartbeat Updates"]
        TaskDispatch["Team Dispatch & Mailbox"]
        StalenessMonitoring["Leader Staleness Detection"]
    end

    TeamWorker -.-> HeartbeatTracking
    TeamDispatch -.-> TaskDispatch
    LeaderNudge -.-> StalenessMonitoring
```

**Sources**: [src/scripts/notify-hook/team-worker.js:1-40](), [src/scripts/notify-dispatch.js](), [src/scripts/notify-hook/team-leader-nudge.js:1-30]()

For details, see [Team Coordination Hooks](#7.4).

---

## 7.5. Workflow Transitions and Input Locks

The workflow engine (`[src/state/workflow-transition.ts]`) evaluates transitions between active modes like autopilot, team, and ralph [src/state/workflow-transition.ts:67-135](). Concurrently, deep-interview input locks (`[src/hooks/keyword-detector.ts]`) block unauthorized approval inputs during requirement-gathering phases until explicit release conditions are met [src/hooks/keyword-detector.ts:110-189]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        TransitionEngine["src/state/workflow-transition.ts"]
        TransitionReconcile["src/state/workflow-transition-reconcile.ts"]
        KeywordDetector["src/hooks/keyword-detector.ts"]
    end

    TransitionEngine -->|"Evaluates State"| TransitionReconcile
    KeywordDetector -->|"Enforces Locks"| TransitionReconcile

    subgraph "Natural Language Space"
        WorkflowReconciliation["Transition Reconciliation"]
        DeepInterviewLock["Deep-Interview Input Lock"]
        ReleaseConditions["Blocked Inputs & Release"]
    end

    TransitionReconcile -.-> WorkflowReconciliation
    KeywordDetector -.-> DeepInterviewLock
    KeywordDetector -.-> ReleaseConditions
```

**Sources**: [src/state/workflow-transition.ts:67-162](), [src/state/workflow-transition-reconcile.ts:1-58](), [src/hooks/keyword-detector.ts:110-189]()

For details, see [Workflow Transitions and Input Locks](#7.5).

---

## 7.6. Hooks Extensibility and Plugin SDK

Users and plugin authors can extend native event processing using custom modules located at `.omx/hooks/*.mjs` [src/scripts/codex-native-hook.ts:140-145](). The plugin runtime SDK (`[src/hooks/extensibility/runtime.ts]`) exposes interfaces for tmux management, logging, state read/write, and core omx APIs (`[src/hooks/extensibility/types.ts]`) [src/scripts/codex-native-hook.ts:140-145]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        PluginRuntime["src/hooks/extensibility/runtime.ts"]
        EventBuilder["src/hooks/extensibility/events.ts"]
        HookTypes["src/hooks/extensibility/types.ts"]
    end

    PluginRuntime -->|"Constructs Envelopes"| EventBuilder
    EventBuilder -->|"Typed Dispatch"| HookTypes

    subgraph "Natural Language Space"
        PluginLoader[".omx/hooks/*.mjs Plugin System"]
        SDKSurface["SDK Surface: Tmux, Log, State, OMX APIs"]
        EventModel["Event Types & Enablement Model"]
    end

    PluginRuntime -.-> PluginLoader
    PluginRuntime -.-> SDKSurface
    HookTypes -.-> EventModel
```

**Sources**: [src/scripts/codex-native-hook.ts:140-145](), [src/hooks/extensibility/runtime.ts]()

For details, see [Hooks Extensibility and Plugin SDK](#7.6).

---

## Summary of Hook Components and State

| Subsystem | Primary Script | Core State File | Key Responsibility |
|-----------|----------------|-----------------|--------------------|
| **Native Hooks** | `src/scripts/codex-native-hook.ts` | `session.json` | Synchronous event interception and payload normalization |
| **Notify Hook** | `src/scripts/notify-hook.ts` | `team-state.json` | Post-turn orchestration and telemetry logging |
| **Auto-Nudge** | `src/scripts/notify-hook/auto-nudge.ts` | `skill-active-state.json` | Stall detection and tmux prompt injection |
| **Team Coordination**| `src/scripts/notify-hook/team-worker.js` | `manifest.v2.json` | Worker heartbeat tracking and mailbox dispatch |
| **Workflow Engine** | `src/state/workflow-transition.ts` | `*-state.json` | Mode transition evaluation and deep-interview locks |
| **Plugin SDK** | `src/hooks/extensibility/runtime.ts` | `.omx/hooks/*.mjs` | Extensible third-party hook loading and execution |

**Sources**: [src/scripts/codex-native-hook.ts:1-178](), [src/scripts/notify-hook.ts:1-100](), [src/state/workflow-transition.ts:1-162]()

---

# Page: placeholder

# placeholder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)

</details>



## Overview and Scope

Section 7.0.1 serves as the designated architectural placeholder within the `oh-my-codex` hook system (`src/hooks/`) [src/hooks/sunset-stub.ts:1-6](). While structurally positioned as an unallocated or reserved leaf slot in the hook pipeline, this space governs stub patterns, deprecated hook routing, and fail-safe handlers that intercept unassigned or retired workflow tokens [src/hooks/sunset-stub.ts:1-127](). 

This page details how the codebase manages placeholder slots, legacy fallback routes, and sunset registries to ensure that unmapped or retired hook entry points cleanly degrade without corrupting active agent state or runtime execution logs [src/hooks/__tests__/sunset-routing-contract.test.ts:80-140]().

Sources: `src/hooks/sunset-stub.ts`, `src/hooks/__tests__/sunset-routing-contract.test.ts`

---

## Stub and Placeholder Routing Architecture

When legacy or unassigned tokens enter the hook dispatch pipeline, they are intercepted by uniform stub resolvers rather than executing uninitialized logic [src/hooks/sunset-stub.ts:1-6](). The primary implementation resides in `src/hooks/sunset-stub.ts`, which maintains the `REMOVED_SKILLS` mapping dictionary [src/hooks/sunset-stub.ts:15-123]().

```mermaid
graph TD
    sub-natural["Natural Language Space"]
    user_input["User Input Token e.g. $ralph, $ultrawork"]:::input
    
    sub-code["Code Entity Space"]
    detector["detectPrimaryKeyword() src/hooks/keyword-detector.ts"]:::code
    stub_resolver["getRemovedSkillInfo() src/hooks/sunset-stub.ts"]:::code
    refusal_recorder["recordSkillActivation() src/hooks/keyword-detector.ts"]:::code
    
    user_input --> detector
    detector -.->|Unrecognized/Retired Token| stub_resolver
    stub_resolver --> refusal_recorder
    
    classDef input fill:none,stroke:#000,stroke-width:1px;
    classDef code fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for stub and placeholder interception.*

Sources: `src/hooks/sunset-stub.ts`, `src/hooks/__tests__/sunset-routing-contract.test.ts`

---

## Key Data Structures and Fallback Flow

The placeholder and sunset mechanisms rely on structured refusal metadata rather than throwing unhandled exceptions. The system guarantees that invocation of retired features records a diagnostic refusal [src/hooks/__tests__/sunset-routing-contract.test.ts:80-140]().

```mermaid
graph TD
    input_eval["Evaluate Trigger Token"]:::code
    is_sunset{"Exists in REMOVED_SKILLS?"}:::code
    emit_diagnostic["Emit Actionable Diagnostic Message"]:::code
    persist_refusal["Record Refusal in skill-active-state.json"]:::code
    bypass_state["Bypass Mode State Projections"]:::code
    
    input_eval --> is_sunset
    is_sunset -->|Yes| emit_diagnostic
    emit_diagnostic --> persist_refusal
    persist_refusal --> bypass_state
    
    classDef code fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution flow for placeholder and sunset stub evaluation.*

### Key Interfaces and Functions

- `RemovedSkillInfo`: Interface defining the replacement skill mapping and human-readable diagnostic message [src/hooks/sunset-stub.ts:8-13]().
- `REMOVED_SKILLS`: A frozen record mapping deprecated skill identifiers (such as `ralph`, `ultrawork`, and `deepsearch`) to their modern equivalents or null replacements [src/hooks/sunset-stub.ts:15-123]().
- `getRemovedSkillInfo(token: string)`: Function returning the structured replacement metadata for any given trigger string [src/hooks/sunset-stub.ts:125-127]().

Sources: `src/hooks/sunset-stub.ts`, `src/hooks/__tests__/sunset-routing-contract.test.ts`

---

# Page: Codex Native Hooks

# Codex Native Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/codex-native-hooks.md](docs/codex-native-hooks.md)
- [src/cli/__tests__/setup-hooks-shared-ownership.test.ts](src/cli/__tests__/setup-hooks-shared-ownership.test.ts)
- [src/config/__tests__/codex-hooks.test.ts](src/config/__tests__/codex-hooks.test.ts)
- [src/config/__tests__/commit-lore-guard.test.ts](src/config/__tests__/commit-lore-guard.test.ts)
- [src/config/codex-hooks.ts](src/config/codex-hooks.ts)
- [src/config/commit-lore-guard.ts](src/config/commit-lore-guard.ts)
- [src/hooks/__tests__/keyword-detector.test.ts](src/hooks/__tests__/keyword-detector.test.ts)
- [src/hooks/keyword-detector.ts](src/hooks/keyword-detector.ts)
- [src/modes/__tests__/base-autoresearch-contract.test.ts](src/modes/__tests__/base-autoresearch-contract.test.ts)
- [src/scripts/__tests__/codex-native-hook.test.ts](src/scripts/__tests__/codex-native-hook.test.ts)
- [src/scripts/codex-native-hook.ts](src/scripts/codex-native-hook.ts)
- [src/scripts/codex-native-pre-post.ts](src/scripts/codex-native-pre-post.ts)
- [src/state/__tests__/workflow-transition.test.ts](src/state/__tests__/workflow-transition.test.ts)
- [src/state/workflow-transition-reconcile.ts](src/state/workflow-transition-reconcile.ts)
- [src/state/workflow-transition.ts](src/state/workflow-transition.ts)

</details>



## Purpose and Scope

This page documents the Codex native hook dispatcher and integration layer within `oh-my-codex`. It covers the lifecycle event mappings (`SessionStart`, `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `PreCompact`, `Stop`), stdin payload normalization, configuration registry via `hooks.json`, pre- and post-tool validators, the lore commit guard, and the conductor write guard.

Sources: `docs/codex-native-hooks.md:1-42` [docs/codex-native-hooks.md](), `src/config/codex-hooks.ts:5-13` [src/config/codex-hooks.ts]()

---

## 1. Native Hook Architecture and Registration

Codex native hooks serve as the primary execution bridge between Codex CLI events and `oh-my-codex` lifecycle management. Registration targets differ based on the hosting Codex version:

- **Plugin-scoped Codex hooks**: Registered via `plugins/oh-my-codex/hooks/hooks.json` for plugin installations on Codex versions supporting `[features].plugin_hooks` [docs/codex-native-hooks.md:38-38]().
- **Legacy/fallback native Codex hooks**: Registered via `.codex/hooks.json` using `omx setup` [docs/codex-native-hooks.md:39-39]().

Managed events are defined in `MANAGED_HOOK_EVENTS`, encompassing `SessionStart`, `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `PreCompact`, `PostCompact`, and `Stop` [src/config/codex-hooks.ts:5-13]().

```mermaid
graph TD
  A["OmxSetupCommand"] --> B["buildManagedCodexHooksConfig"]
  B --> C["MANAGED_HOOK_EVENTS"]
  C --> D["CodexHooksJsonRegistration"]
  D --> E["ManagedCodexHooksConfig"]
```
Sources: `src/config/codex-hooks.ts:5-37` [src/config/codex-hooks.ts](), `docs/codex-native-hooks.md:7-45` [docs/codex-native-hooks.md]()

---

## 2. Event Dispatcher and Payload Normalization

The script `src/scripts/codex-native-hook.ts` acts as the execution target for native hooks. It reads incoming JSON payloads from stdin, subjects them to size guards, and dispatches them to respective handlers.

The native hook CLI enforces a strict 1 MiB payload threshold via `MAX_NATIVE_STDIN_JSON_BYTES` to prevent memory exhaustion while draining excess stream tokens to avoid `EPIPE` exceptions in Codex [docs/codex-native-hooks.md:32-34]().

```mermaid
graph TD
  A["CodexStdinStream"] --> B["MAX_NATIVE_STDIN_JSON_BYTES"]
  B --> C["dispatchCodexNativeHook"]
  C --> D["SessionStartHandler"]
  C --> E["UserPromptSubmitHandler"]
  C --> F["PreToolUseHandler"]
  C --> G["PostToolUseHandler"]
```
Sources: `src/scripts/__tests__/codex-native-hook.test.ts:70-75` [src/scripts/__tests__/codex-native-hook.test.ts](), `src/scripts/codex-native-hook.ts:33-41` [src/scripts/codex-native-hook.ts]()

---

## 3. Pre- and Post-Tool Validators

Tool use events pass through normalization functions defined in `src/scripts/codex-native-pre-post.ts`. 

- `normalizePreToolUsePayload` extracts tool metadata, command strings, identifiers, and flags indicating whether the operation invokes `Bash` [src/scripts/codex-native-pre-post.ts:92-104]().
- `normalizePostToolUsePayload` parses command execution feedback, capturing exit codes, stdout/stderr channels, and raw tool output JSON structures [src/scripts/codex-native-pre-post.ts:106-132]().
- `detectMcpTransportFailure` inspects post-tool responses for disconnected or closed Model Context Protocol (MCP) transport signals [src/scripts/codex-native-pre-post.ts:186-210]().

Sources: `src/scripts/codex-native-pre-post.ts:92-132` [src/scripts/codex-native-pre-post.ts](), `src/scripts/codex-native-pre-post.ts:186-210` [src/scripts/codex-native-pre-post.ts]()

---

## 4. Specialized Guards: Lore Commit and Conductor Write

Native hooks integrate specialized guard logic to protect system consistency:

- **Lore Commit Guard**: Controlled by `OMX_LORE_COMMIT_GUARD_ENV`, it evaluates staged repository modifications to ensure compliance with document-refresh enforcers and lore preservation contracts [src/scripts/codex-native-pre-post.ts:5-9]().
- **Conductor Write Guard**: Validates tool invocation permissions against orchestration states and leadership protocols using `authorizeConductorAction` [src/leader/contract.ts:159-159]().

Sources: `src/scripts/codex-native-pre-post.ts:5-9` [src/scripts/codex-native-pre-post.ts](), `src/leader/contract.ts:158-160` [src/leader/contract.ts]()

---

# Page: notify-hook Overview

# notify-hook Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/qa/release-readiness-0.18.2.md](docs/qa/release-readiness-0.18.2.md)
- [docs/release-notes-0.18.2.md](docs/release-notes-0.18.2.md)
- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/scripts/__tests__/notify-dispatcher.test.ts](src/scripts/__tests__/notify-dispatcher.test.ts)
- [src/scripts/notify-dispatcher.ts](src/scripts/notify-dispatcher.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)

</details>



## Purpose and Scope

The `notify-hook` is a post-turn processing system that executes after every Codex CLI agent turn. It acts as a middleware layer that observes agent activity and implements intelligent automation behaviors including stall detection, turn deduplication, team coordination, and state updates. It serves as the primary bridge between the "Natural Language Space" of agent outputs and the "Code Entity Space" of the OMX orchestration layer [src/scripts/notify-hook.ts:3-19]().

This system is comprised of primary entry points and dispatch wrappers:
1.  **`codex-native-hook.ts`**: The modern entry point for official Codex native hook events (`SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`) [src/scripts/codex-native-hook.ts:120-127]().
2.  **`notify-hook.ts`**: The legacy post-turn notification script triggered via the Codex `notify` configuration [src/scripts/notify-hook.ts:1-6]().
3.  **`notify-dispatcher.ts`**: A wrapper script that runs user notification commands and guards against turn-ended notification storms using identity-scoped coalescing [src/scripts/notify-dispatcher.ts:4-6](), [src/scripts/notify-dispatcher.ts:23-29]().
4.  **`notify-fallback-watcher.ts`**: A background process that ensures hook logic executes even when the native Codex trigger is missed or during idle periods.

Sources: [src/scripts/notify-hook.ts:1-19](), [src/scripts/notify-dispatcher.ts:4-29]()

## Trigger Mechanism and Dispatcher Guard

The hook system integrates into the Codex CLI lifecycle. For modern installs, `omx setup` registers these hooks in `.codex/hooks.json` [docs/codex-native-hooks.md:19-22](). To prevent rapid turn-ended callback storms from overwhelming the runtime, `notify-dispatcher.ts` coalesces rapid notifications using thread/session identity checks and minimum interval windows (`OMX_NOTIFY_DISPATCH_MIN_INTERVAL_MS`) [src/scripts/notify-dispatcher.ts:23-29](), [src/scripts/notify-dispatcher.ts:174-193]().

### Hook Orchestration Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Assistant["AssistantMessage<br/>\"I'm ready to proceed...\""]
        UserPrompt["UserInput<br/>\"$ralplan fix bug\""]
    end

    subgraph "Code Entity Space"
        CodexCLI["CodexCLIRuntime"]
        Dispatcher["NotifyDispatcher<br/>src/scripts/notify-dispatcher.ts"]
        NativeHook["CodexNativeHook<br/>src/scripts/codex-native-hook.ts"]
        NotifyHook["NotifyHookScript<br/>src/scripts/notify-hook.ts"]
        
        CodexCLI -->|"Turn Complete"| Dispatcher
        Dispatcher -->|"Coalesced Dispatch"| NotifyHook
        CodexCLI -->|"Native Event"| NativeHook
    end
    
    Assistant -->|"Captured by"| CodexCLI
    UserPrompt -->|"Intercepted by"| CodexCLI
```
Sources: [src/scripts/notify-dispatcher.ts:4-6](), [src/scripts/notify-hook.ts:1-6]()

**How it fires:**
1.  **Native Hooks**: Triggered during specific lifecycle events like `UserPromptSubmit` [src/scripts/codex-native-hook.ts:124-124]().
2.  **Dispatcher and Legacy Notify**: Turn-ended payloads pass through `acquireTurnDispatchGuard()` in `src/scripts/notify-dispatcher.ts` before spawning `notify-hook.ts` [src/scripts/notify-dispatcher.ts:134-143]().

Sources: [src/scripts/codex-native-hook.ts:120-127](), [src/scripts/notify-dispatcher.ts:134-143]()

## Fallback Watcher and Reliability

The fallback watcher monitors agent logs and state files to maintain orchestration when native CLI hooks are missed or during system stalls [src/scripts/notify-fallback-watcher.ts:120-131]().

### Watcher Responsibilities
- **Stale Detection**: Monitors if leader or worker sessions become stale [src/scripts/notify-fallback-watcher.ts:25-28]().
- **Team Dispatch**: Drains the team dispatch queue via `drainPendingTeamDispatch` [src/scripts/notify-fallback-watcher.ts:10-10]().
- **Auto-Nudge**: Detects permission-seeking prompts and injects continuation commands via tmux [src/scripts/notify-fallback-watcher.ts:12-18]().

Sources: [src/scripts/notify-fallback-watcher.ts:1-41]()

## Turn Deduplication and State Management

To prevent duplicate turn processing across fallback watchers and native triggers, the system implements turn deduplication against recent turns.

### Deduplication Logic and State IO
The hook inspects state scopes using helpers in `src/scripts/notify-hook/state-io.ts` and `src/hooks/session.ts`. Scoped session directories (`resolveBaseScopedStateDir`) isolate mode projections (`team-state.json`, `ralph-state.json`) per session ID [src/scripts/notify-hook/state-io.ts:119-132]().

### State Updates
- **`skill-active-state.json`**: Records active skills and phases [src/scripts/notify-hook/state-io.ts:9-9]().
- **`session.json`**: Reconciles session identifiers [src/hooks/session.ts:72-80]().
- **`team-state.json`**: Updates active team phase and iteration metrics [src/scripts/__tests__/notify-hook-session-scope.test.ts:36-41]().

Sources: [src/scripts/notify-hook/state-io.ts:9-132](), [src/hooks/session.ts:72-80](), [src/scripts/__tests__/notify-hook-session-scope.test.ts:36-41]()

## Processing Pipeline

```mermaid
graph TB
    subgraph "Initialization"
        Start["notify-hook.ts<br/>src/scripts/notify-hook.ts"]
        StateIO["state-io.js<br/>src/scripts/notify-hook/state-io.ts"]
    end

    subgraph "Execution Logic"
        Worker["TeamWorker<br/>src/scripts/notify-hook/team-worker.ts"]
        AutoNudge["maybeAutoNudge<br/>src/scripts/notify-hook/auto-nudge.ts"]
        Dispatch["drainPendingTeamDispatch<br/>src/scripts/notify-hook/team-dispatch.ts"]
        Tmux["handleTmuxInjection<br/>src/scripts/notify-hook/tmux-injection.ts"]
    end

    Start --> StateIO
    StateIO --> Worker
    Worker --> AutoNudge
    AutoNudge --> Dispatch
    Dispatch --> Tmux
```
Sources: [src/scripts/notify-hook.ts:1-19](), [src/scripts/notify-hook/state-io.ts:1-10]()

## Leader vs Worker Context

The notify system distinguishes between **Team Leaders** and **Workers** during post-turn execution [src/scripts/notify-hook.ts:181-188]().

| Context | Hook Behavior | Source |
| :--- | :--- | :--- |
| **Worker** | Updates worker heartbeat files and signals task status to the mailbox. | [src/scripts/notify-hook/team-worker.ts:63-68]() |
| **Leader** | Monitors worker staleness, processes the dispatch queue, and manages global states. | [src/scripts/notify-hook/team-leader-nudge.ts:23-28]() |

Sources: [src/scripts/notify-hook.ts:181-188](), [src/scripts/notify-hook/team-worker.ts:63-68](), [src/scripts/notify-hook/team-leader-nudge.ts:23-28]()

## Key Data Flow Entities

| File Path | Code Entity | Role |
| :--- | :--- | :--- |
| `src/scripts/notify-hook/auto-nudge.ts` | `maybeAutoNudge` | Detects permission prompts and executes tmux injection [src/scripts/notify-hook/auto-nudge.ts:46-51](). |
| `src/scripts/notify-hook/team-dispatch.ts` | `drainPendingTeamDispatch` | Processes pending team dispatch items [src/scripts/notify-hook/team-dispatch.ts:10-10](). |
| `src/scripts/notify-dispatcher.ts` | `acquireTurnDispatchGuard` | Coalesces rapid turn-ended notification storms [src/scripts/notify-dispatcher.ts:134-143](). |
| `src/scripts/notify-hook/state-io.ts` | `resolveScopedStateDir` | Resolves session-scoped directories for state persistence [src/scripts/notify-hook/state-io.ts:153-158](). |

Sources: [src/scripts/notify-hook/auto-nudge.ts:46-51](), [src/scripts/notify-hook/team-dispatch.ts:10-10](), [src/scripts/notify-dispatcher.ts:134-143](), [src/scripts/notify-hook/state-io.ts:153-158]()

---

# Page: Auto-Nudge and Fallback Watcher

# Auto-Nudge and Fallback Watcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prs/dev-fix-ralph-live-pane-invariant.md](docs/prs/dev-fix-ralph-live-pane-invariant.md)
- [src/hooks/__tests__/notify-fallback-watcher.test.ts](src/hooks/__tests__/notify-fallback-watcher.test.ts)
- [src/hooks/__tests__/notify-hook-auto-nudge.test.ts](src/hooks/__tests__/notify-hook-auto-nudge.test.ts)
- [src/hooks/__tests__/notify-hook-cross-worktree-heartbeat.test.ts](src/hooks/__tests__/notify-hook-cross-worktree-heartbeat.test.ts)
- [src/hooks/__tests__/notify-hook-managed-tmux.test.ts](src/hooks/__tests__/notify-hook-managed-tmux.test.ts)
- [src/hooks/__tests__/notify-hook-modules.test.ts](src/hooks/__tests__/notify-hook-modules.test.ts)
- [src/hooks/__tests__/notify-hook-regression-205.test.ts](src/hooks/__tests__/notify-hook-regression-205.test.ts)
- [src/hooks/__tests__/notify-hook-tmux-heal.test.ts](src/hooks/__tests__/notify-hook-tmux-heal.test.ts)
- [src/hooks/__tests__/notify-hook-tmux-scrollback.test.ts](src/hooks/__tests__/notify-hook-tmux-scrollback.test.ts)
- [src/scripts/notify-fallback-watcher.ts](src/scripts/notify-fallback-watcher.ts)
- [src/scripts/notify-hook/auto-nudge.ts](src/scripts/notify-hook/auto-nudge.ts)
- [src/scripts/notify-hook/managed-tmux.ts](src/scripts/notify-hook/managed-tmux.ts)
- [src/scripts/notify-hook/tmux-injection.ts](src/scripts/notify-hook/tmux-injection.ts)

</details>



## Purpose and Scope

The Auto-Nudge System and Fallback Watcher constitute a multi-layered stall detection and background recovery mechanism designed to ensure continuous agent execution when an agent pauses to request permission or encounters an idle timeout. This document details stall pattern detection algorithms, tmux injection pipelines, the background fallback watcher daemon (`notify-fallback-watcher.ts`), nudge limits, cooldown policies, and skill phase transitions.

Sources: [src/scripts/notify-hook/auto-nudge.ts:1-5](), [src/scripts/notify-fallback-watcher.ts:1-18]()

---

## Overview

The Auto-Nudge System evaluates agent turns via `notify-hook` and background polling via `notify-fallback-watcher.ts`. When an agent pauses without progressing or exhibits permission-seeking patterns, the system automatically injects a continuation prompt into the active tmux session.

**Key features:**
- **Opt-Out Enablement**: Enabled by default and configurable through state/config files [src/hooks/__tests__/notify-hook-auto-nudge.test.ts:206-208]().
- **Dual-Plane Evaluation**: Evaluates incoming JSON event payloads from the agent turn and polls actual terminal pane outputs via `capture-pane` [src/scripts/notify-hook/auto-nudge.ts:21-23]().
- **Fallback Watcher Daemon**: A dedicated background process (`notify-fallback-watcher.ts`) that ticks periodically to recover stale sessions even when native turn events fail to fire [src/scripts/notify-fallback-watcher.ts:10-42]().
- **Injection Safety Guards**: Enforces copy-mode checks (`pane_in_mode`), managed session bindings, and per-session rate limits [src/scripts/notify-hook/auto-nudge.ts:21-23](), [src/scripts/notify-hook/tmux-injection.ts:48-65]().

Sources: [src/hooks/__tests__/notify-hook-auto-nudge.test.ts:206-208](), [src/scripts/notify-hook/auto-nudge.ts:21-23](), [src/scripts/notify-fallback-watcher.ts:10-42]()

---

## Architecture

### Component Interaction

The subsystem bridges event hooks, background daemons, and tmux terminal controls.

```mermaid
graph TB
    subgraph "Event Plane"
        NH["notify-hook.js"]
        FW["notify-fallback-watcher.ts"]
        Payload["agent-turn-complete payload"]
    end

    subgraph "Logic Plane"
        Guard["evaluatePaneInjectionReadiness()"]
        Detect["maybeAutoNudge()"]
        Sig["resolveAutoNudgeSignature()"]
    end

    subgraph "Execution Plane"
        Tmux["sendPaneInput()"]
        State["tmux-hook-state.json"]
    end

    NH --> Payload
    FW --> Sig
    Payload --> Detect
    Sig --> Detect
    Detect --> Guard
    Guard -->|"Ready"| Tmux
    Tmux -->|"Update Counters"| State
```
Sources: [src/scripts/notify-fallback-watcher.ts:10-26](), [src/scripts/notify-hook/auto-nudge.ts:20-21](), [src/scripts/notify-hook/team-tmux-guard.ts:21-21]()

### Natural Language to Code Entity Space

This diagram bridges high-level operational concepts to their corresponding code structures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Nudge["Auto-Nudge"]
        Stall["Stall Pattern"]
        Limits["Injection Limits"]
        Phases["Skill Phases"]
    end

    subgraph "Code Entity Space"
        Func1["maybeAutoNudge()"]
        Func2["isBlockedAutoApprovalInput()"]
        File1["tmux-hook-state.json"]
        File2["skill-active-state.json"]
    end

    Nudge --- Func1
    Stall --- Func2
    Limits --- File1
    Phases --- File2
```
Sources: [src/scripts/notify-hook/auto-nudge.ts:12-18](), [src/scripts/notify-hook/auto-nudge.ts:89-99](), [src/scripts/notify-hook/auto-nudge.ts:40-40]()

---

## Fallback Watcher Daemon

The fallback watcher daemon (`src/scripts/notify-fallback-watcher.ts`) operates as a background polling service. It monitors active sessions, processes unhandled team dispatches, steers ralph loops, and ensures nudges occur even if a native hook notification is dropped.

### Daemon Lifecycle and Polling
- **Polling Loop**: Ticks every `pollMs` (default `250ms`, bounded by `idleMaxPollMs`) to check session liveness and staleness [src/scripts/notify-fallback-watcher.ts:127-134]().
- **Lease and Lifetime**: Enforces a maximum lifetime (`maxLifetimeMs`) and authority lease (`authorityLifetimeMs`) to prevent orphaned watchdog processes [src/scripts/notify-fallback-watcher.ts:138-150]().
- **PID File Management**: Writes its process ID atomically to `notify-fallback.pid` under the state directory to coordinate singleton execution [src/scripts/notify-fallback-watcher.ts:157-157]().
- **State Serialization**: Persists fallback state and delivery logs using atomic file renames (`writeJsonObjectAtomically`) under `.omx/state/notify-fallback-state.json` [src/scripts/notify-fallback-watcher.ts:103-112](), [src/scripts/notify-fallback-watcher.ts:156-156]().

Sources: [src/scripts/notify-fallback-watcher.ts:103-157]()

---

## Stall Pattern Detection and Injection Guards

### Stall Pattern Matching
The system evaluates text strings to detect when an agent is awaiting input. Lines containing the system injection marker `[OMX_TMUX_INJECT]` are stripped and ignored to prevent recursive loops [src/scripts/notify-hook/auto-nudge.ts:72-78]().

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| **Default Response** | `continue with the current task only if it is already authorized` | [src/scripts/notify-hook/auto-nudge.ts:43-43]() |
| **Input Normalization** | Strips injection markers and non-alpha characters prior to matching | [src/scripts/notify-hook/auto-nudge.ts:72-78]() |
| **Blocked Inputs** | Disallows auto-approval shortcuts during sensitive flows (e.g., Deep Interview) | [src/scripts/notify-hook/auto-nudge.ts:41-41]() |
| **Marker Ignores** | Filters out `[OMX_TMUX_INJECT]` to prevent feedback self-triggering | [src/scripts/notify-hook/auto-nudge.ts:74-76]() |

Sources: [src/scripts/notify-hook/auto-nudge.ts:41-78]()

### Injection Guards
Before transmitting a prompt, `evaluatePaneInjectionReadiness` verifies execution constraints:
1. **Copy-Mode Guard**: Bails out if `pane_in_mode` is active (`1`), ensuring user scrollback and manual inspection are not interrupted [src/scripts/notify-hook/team-tmux-guard.ts:21-23]().
2. **Managed Session Verification**: Confirms that the target pane belongs to the active managed OMX session [src/scripts/notify-hook/managed-tmux.ts:144-182]().
3. **Anchor Retention**: Retains and re-verifies session anchors against current pane IDs to eliminate target drift [src/scripts/notify-hook/managed-tmux.ts:144-182]().

Sources: [src/scripts/notify-hook/team-tmux-guard.ts:21-23](), [src/scripts/notify-hook/managed-tmux.ts:144-182]()

---

## Tmux Injection Mechanics

### Submission Protocol
The injection pipeline executes a sequence of checks and commands via `sendPaneInput` and tmux buffering routines.

```mermaid
sequenceDiagram
    participant Hook as notify-hook / watcher
    participant Tmux as tmux
    participant Codex as Codex CLI

    Hook->>Tmux: display-message -p -t %99 "#{pane_in_mode}"
    Note right of Tmux: Check if scrolling
    Hook->>Tmux: send-keys -t %99 "yes, proceed [OMX_TMUX_INJECT]"
    Hook->>Tmux: send-keys -t %99 Enter (C-m)
    Tmux->>Codex: Input Submitted
```
Sources: [src/scripts/notify-hook/auto-nudge.ts:20-23](), [src/scripts/notify-hook/team-tmux-guard.ts:21-23](), [src/scripts/notify-hook/managed-tmux.ts:144-172]()

---

## Skill Phase Transitions and Input Locks

Agent progression is recorded in `skill-active-state.json`, regulating how auto-nudges behave across lifecycle boundaries [src/scripts/notify-hook/auto-nudge.ts:40-40]().

### Phase Inference and Normalization
Phases are normalized into strict lifecycle buckets:
- **planning**: Formulating approach and tasks [src/scripts/notify-hook/auto-nudge.ts:49-55]()
- **executing**: Applying patches, writing code, executing commands [src/scripts/notify-hook/auto-nudge.ts:49-55]()
- **reviewing**: Running diagnostics and test suites [src/scripts/notify-hook/auto-nudge.ts:49-55]()
- **completing**: Finalizing summaries and concluding flows [src/scripts/notify-hook/auto-nudge.ts:49-55]()

Sources: [src/scripts/notify-hook/auto-nudge.ts:40-55]()

### Deep-Interview Input Lock
The `deep-interview` skill enforces an **Input Lock** to prevent auto-nudge from automatically answering prompt questions on behalf of the user [src/scripts/notify-hook/auto-nudge.ts:41-42]().
- **Blocked Approval Shortcuts**: Intercepts phrases like `yes`, `y`, `proceed`, and `continue` [src/scripts/notify-hook/auto-nudge.ts:41-41]().
- **Automatic Release**: Automatically unlocks upon encountering error strings (`unable to continue`, `failed`), abort inputs (`abort`, `cancel`), or when the session reaches the `completing` phase [src/scripts/notify-hook/auto-nudge.ts:44-48](), [src/scripts/notify-hook/auto-nudge.ts:114-138]().

Sources: [src/scripts/notify-hook/auto-nudge.ts:41-48](), [src/scripts/notify-hook/auto-nudge.ts:114-138]()

---

# Page: Team Coordination Hooks

# Team Coordination Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contracts/team-runtime-state-contract.md](docs/contracts/team-runtime-state-contract.md)
- [src/hooks/__tests__/notify-hook-all-workers-idle.test.ts](src/hooks/__tests__/notify-hook-all-workers-idle.test.ts)
- [src/hooks/__tests__/notify-hook-team-dispatch.test.ts](src/hooks/__tests__/notify-hook-team-dispatch.test.ts)
- [src/hooks/__tests__/notify-hook-team-leader-nudge.test.ts](src/hooks/__tests__/notify-hook-team-leader-nudge.test.ts)
- [src/hooks/__tests__/notify-hook-team-tmux-guard.test.ts](src/hooks/__tests__/notify-hook-team-tmux-guard.test.ts)
- [src/hooks/__tests__/notify-hook-team-worker-fail-closed.test.ts](src/hooks/__tests__/notify-hook-team-worker-fail-closed.test.ts)
- [src/hooks/__tests__/notify-hook-worker-idle.test.ts](src/hooks/__tests__/notify-hook-worker-idle.test.ts)
- [src/scripts/notify-hook/__tests__/team-worker-posttooluse.test.ts](src/scripts/notify-hook/__tests__/team-worker-posttooluse.test.ts)
- [src/scripts/notify-hook/team-dispatch.ts](src/scripts/notify-hook/team-dispatch.ts)
- [src/scripts/notify-hook/team-leader-nudge.ts](src/scripts/notify-hook/team-leader-nudge.ts)
- [src/scripts/notify-hook/team-tmux-guard.ts](src/scripts/notify-hook/team-tmux-guard.ts)
- [src/scripts/notify-hook/team-worker-posttooluse.ts](src/scripts/notify-hook/team-worker-posttooluse.ts)
- [src/scripts/notify-hook/team-worker-stop.ts](src/scripts/notify-hook/team-worker-stop.ts)
- [src/scripts/notify-hook/team-worker.ts](src/scripts/notify-hook/team-worker.ts)
- [src/team/__tests__/commit-hygiene.test.ts](src/team/__tests__/commit-hygiene.test.ts)
- [src/team/__tests__/events.test.ts](src/team/__tests__/events.test.ts)
- [src/team/__tests__/phase-controller.test.ts](src/team/__tests__/phase-controller.test.ts)
- [src/team/commit-hygiene.ts](src/team/commit-hygiene.ts)
- [src/team/contracts.ts](src/team/contracts.ts)
- [src/team/phase-controller.ts](src/team/phase-controller.ts)
- [src/team/state/events.ts](src/team/state/events.ts)
- [src/team/state/monitor.ts](src/team/state/monitor.ts)
- [src/verification/__tests__/verifier.test.ts](src/verification/__tests__/verifier.test.ts)
- [src/verification/verifier.ts](src/verification/verifier.ts)

</details>



This page documents the technical implementation of team coordination components within the `notify-hook` subsystem. These components handle worker heartbeat updates, team dispatch routing, tmux safety guarding, leader staleness detection, and automated team leader nudging.

Sources: [src/scripts/notify-hook/team-leader-nudge.ts:1-26](), [src/scripts/notify-hook/team-dispatch.ts:1-35](), [src/scripts/notify-hook/team-tmux-guard.ts:1-25]()

## Team Leader Nudge and Staleness Detection

The team leader nudge subsystem evaluates team progress and leader responsiveness. The primary entry point is `maybeNudgeTeamLeader` defined in `src/scripts/notify-hook/team-leader-nudge.ts`. It governs when and how the leader should be reminded of pending team actions or worker states.

### Configuration Thresholds

The nudging engine relies on configurable time windows:
*   **Nudge Interval**: Configured via `OMX_TEAM_LEADER_NUDGE_MS` (default `30,000` ms) to prevent notification flooding [src/scripts/notify-hook/team-leader-nudge.ts:163-169]().
*   **All-Idle Cooldown**: Configured via `OMX_TEAM_LEADER_ALL_IDLE_COOLDOWN_MS` for group idle notifications [src/scripts/notify-hook/team-leader-nudge.ts:171-177]().

### Staleness Signals

Leader staleness is evaluated by aggregating multiple liveness signals across state files and process metrics:
1.  **HUD State**: Reading `last_turn_at` from `hud-state.json`.
2.  **Runtime Activity**: Checking `isLeaderRuntimeStale` from `src/team/leader-activity.ts`.
3.  **Progress Evidence**: Inspecting recent worktree progress via `readLatestTeamProgressEvidenceMs` [src/scripts/notify-hook/team-leader-nudge.ts:23-23]().

```mermaid
graph TD
    subgraph "State_Files_Plane"
        HUD[".omx/state/hud-state.json"]
        Activity[".omx/state/leader-runtime-activity.json"]
    end

    subgraph "Code_Entity_Space"
        StaleFn["isLeaderRuntimeStale()"]
        EvFn["readLatestTeamProgressEvidenceMs()"]
        NudgeFn["maybeNudgeTeamLeader()"]
    end

    HUD --> StaleFn
    Activity --> StaleFn
    StaleFn --> NudgeFn
    EvFn --> NudgeFn
```
Sources: [src/scripts/notify-hook/team-leader-nudge.ts:16-25](), [src/team/leader-activity.ts:1-30]()

---

## Team Dispatch Routing

Team dispatch coordination is managed by `src/scripts/notify-hook/team-dispatch.ts`. It coordinates dispatch queues and routes task allocation updates between leader and worker panes.

### Bridge Execution and Fallbacks

When dispatch requests are processed, `runtimeExec` attempts to route state transitions through the native Rust runtime binary (`resolveRuntimeBinaryPath`), falling back to JavaScript state mutations if `OMX_RUNTIME_BRIDGE=0` or if the binary fails [src/scripts/notify-hook/team-dispatch.ts:37-59]().

```mermaid
graph TD
    subgraph "Dispatch_Layer"
        Req["readBridgeDispatchRequests()"]
        Exec["runtimeExec()"]
        JSFallback["js_state_mutation()"]
    end

    Req --> Exec
    Exec -->|Bridge Active| Success["Rust Runtime Executed"]
    Exec -->|Bridge Failed / Disabled| JSFallback
```
Sources: [src/scripts/notify-hook/team-dispatch.ts:37-154]()

---

## tmux Guard and Pane Safety

The tmux guard subsystem (`src/scripts/notify-hook/team-tmux-guard.ts`) ensures that any programmatic prompt injection or nudge targeting a tmux pane is structurally safe and corresponds to an active agent process.

### Key Validation Functions

*   `verifyExactPaneLive`: Queries exact pane identity proofs via `readExactPaneProof` to confirm the target pane ID and PID are live [src/scripts/notify-hook/team-tmux-guard.ts:56-85]().
*   `verifyExactPaneOwnerLive`: Inspects session option `@omx_team_pane_owner_id` to verify pane ownership authority before any key injection occurs [src/scripts/notify-hook/team-tmux-guard.ts:101-152]().
*   `evaluatePaneInjectionReadiness`: Validates whether a pane is scrolling, running a raw shell (`pane_running_shell`), or ready to accept agent prompts [src/scripts/notify-hook/team-tmux-guard.ts:189-210]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        VerifyLive["verifyExactPaneLive()"]
        VerifyOwner["verifyExactPaneOwnerLive()"]
        EvalReady["evaluatePaneInjectionReadiness()"]
        SendInput["sendPaneInput()"]
    end

    VerifyLive --> VerifyOwner
    VerifyOwner --> EvalReady
    EvalReady -->|Ready| SendInput
    EvalReady -->|Blocked / Shell| Suppressed["Injection Suppressed"]
```
Sources: [src/scripts/notify-hook/team-tmux-guard.ts:56-152](), [src/scripts/notify-hook/team-tmux-guard.ts:189-215]()

---

## Worker Heartbeats and Post-Tool Hygiene

Workers update their operational status on every turn via heartbeat updates recorded in `status.json` [src/scripts/notify-hook/team-worker.ts:152-176]().

### Post-Tool Hygiene (`PostToolUse`)

When a worker completes a tool execution successfully, `handleTeamWorkerPostToolUseSuccess` in `src/scripts/notify-hook/team-worker-posttooluse.ts` performs:
1.  **Auto-Checkpoint**: Commits modified worktree files with message `omx(team): auto-checkpoint worker-N` [src/scripts/notify-hook/__tests__/team-worker-posttooluse.test.ts:60-61]().
2.  **Leader Integration Signal**: Appends a `worker_integration_attempt_requested` event to the team event ledger [src/scripts/notify-hook/__tests__/team-worker-posttooluse.test.ts:63-66]().
3.  **Commit Hygiene Ledger**: Records operational entries via `appendTeamCommitHygieneEntries` [src/scripts/notify-hook/team-worker-posttooluse.ts:6-7]().

Sources: [src/scripts/notify-hook/team-worker.ts:152-176](), [src/scripts/notify-hook/team-worker-posttooluse.ts:17-31](), [src/scripts/notify-hook/__tests__/team-worker-posttooluse.test.ts:48-82]()

---

## Coordination Data Flow

The complete event and synchronization flow between workers, state files, tmux guards, and the leader is illustrated below:

```mermaid
sequenceDiagram
    participant Worker as TeamWorkerPane
    participant Hook as NotifyHookEngine
    participant Guard as TeamTmuxGuard
    participant State as StateFiles
    participant Leader as LeaderPane

    Worker->>Hook: AgentTurnComplete / PostToolUse
    Hook->>State: Update status.json (Heartbeat)
    Hook->>State: Append worker_integration_attempt_requested
    Note over Hook: evaluateLeaderStaleness()
    Hook->>Guard: evaluatePaneInjectionReadiness()
    Guard->>State: verifyExactPaneOwnerLive()
    Guard-->>Hook: Pane Ready Proof
    Hook->>Leader: sendPaneInput() (Nudge / Notification)
```
Sources: [src/scripts/notify-hook/team-worker.ts:152-176](), [src/scripts/notify-hook/team-tmux-guard.ts:101-152](), [src/scripts/notify-hook/team-leader-nudge.ts:106-134]()

---

# Page: Workflow Transitions and Input Locks

# Workflow Transitions and Input Locks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/codex-native-hooks.md](docs/codex-native-hooks.md)
- [src/config/__tests__/commit-lore-guard.test.ts](src/config/__tests__/commit-lore-guard.test.ts)
- [src/config/commit-lore-guard.ts](src/config/commit-lore-guard.ts)
- [src/hooks/__tests__/keyword-detector.test.ts](src/hooks/__tests__/keyword-detector.test.ts)
- [src/hooks/keyword-detector.ts](src/hooks/keyword-detector.ts)
- [src/modes/__tests__/base-autoresearch-contract.test.ts](src/modes/__tests__/base-autoresearch-contract.test.ts)
- [src/question/__tests__/deep-interview.test.ts](src/question/__tests__/deep-interview.test.ts)
- [src/question/__tests__/policy.test.ts](src/question/__tests__/policy.test.ts)
- [src/question/autopilot-wait.ts](src/question/autopilot-wait.ts)
- [src/question/deep-interview.ts](src/question/deep-interview.ts)
- [src/question/policy.ts](src/question/policy.ts)
- [src/scripts/__tests__/codex-native-hook.test.ts](src/scripts/__tests__/codex-native-hook.test.ts)
- [src/scripts/codex-native-hook.ts](src/scripts/codex-native-hook.ts)
- [src/scripts/codex-native-pre-post.ts](src/scripts/codex-native-pre-post.ts)
- [src/state/__tests__/workflow-transition.test.ts](src/state/__tests__/workflow-transition.test.ts)
- [src/state/workflow-transition-reconcile.ts](src/state/workflow-transition-reconcile.ts)
- [src/state/workflow-transition.ts](src/state/workflow-transition.ts)

</details>



## Purpose and Scope

Section 7.5 covers the workflow transition engine, state reconciliation logic, and the deep-interview input lock mechanism. The workflow transition engine manages tracked execution modes (such as `autopilot`, `autoresearch`, `team`, `ultragoal`, `ralph`, `ultrawork`, `ultraqa`, `ralplan`, and `deep-interview`) [src/state/workflow-transition.ts:6-16](), evaluating whether requested mode shifts are valid, overlapping, or require auto-completion [src/state/workflow-transition.ts:81-134](). 

Concurrently, the deep-interview input lock is a gating mechanism that prevents auto-nudge systems and automated agent continuations from bypassing Socratic intake loops with premature approval tokens [src/hooks/keyword-detector.ts:124-132](). Together, these mechanisms maintain state consistency and enforce strict user verification gates across multi-agent pipelines.

---

## Workflow Transition Engine

The workflow transition engine determines how execution modes interact when a new mode is invoked. It normalizes active mode lists, evaluates compatibility, and identifies automatic completion triggers for forward transitions [src/state/workflow-transition.ts:42-134]().

### Tracked Workflow Modes

The system recognizes a fixed set of tracked modes defined in `TRACKED_WORKFLOW_MODES`:

*   `autopilot`
*   `autoresearch`
*   `team`
*   `ultragoal`
*   `ralph`
*   `ultrawork`
*   `ultraqa`
*   `ralplan`
*   `deep-interview` [src/state/workflow-transition.ts:6-16]()

### Transition Evaluation Logic

The core evaluation function `evaluateWorkflowTransition` inspects current active modes against a requested mode [src/state/workflow-transition.ts:81-84](). It categorizes decisions into three distinct kinds:
1.  **`allow`**: The mode is already active or no conflicting modes are running [src/state/workflow-transition.ts:87-106]().
2.  **`auto-complete`**: The requested mode supersedes an existing mode via an allowlisted transition path (e.g., `deep-interview->autopilot` or `ralplan->ultragoal`), causing the source mode to auto-complete [src/state/workflow-transition.ts:22-36](), [src/state/workflow-transition.ts:109-124]().
3.  **`overlap`**: Multiple non-mutually-exclusive modes run concurrently [src/state/workflow-transition.ts:126-134]().

### Natural Language to Code Entity Mapping: Transition Engine

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_ModeCheck["Evaluate Mode Shift"]
        NL_AutoComplete["Auto-Complete Source"]
        NL_ActiveModes["Read Active Modes"]
    end
    
    subgraph "Code_Entity_Space"
        CE_Eval["evaluateWorkflowTransition()<br/>(src/state/workflow-transition.ts:81)"]
        CE_AutoCompleteList["AUTO_COMPLETE_TRANSITIONS<br/>(src/state/workflow-transition.ts:22)"]
        CE_ReadActive["readActiveWorkflowModes()<br/>(src/state/workflow-transition.ts:136)"]
    end
    
    NL_ModeCheck -.-> CE_Eval
    NL_AutoComplete -.-> CE_AutoCompleteList
    NL_ActiveModes -.-> CE_ReadActive
```

**Sources:** [src/state/workflow-transition.ts:22-36](), [src/state/workflow-transition.ts:81-134](), [src/state/workflow-transition.ts:136-162]()

---

## Workflow Reconciliation

When workflow states transition or auto-complete, the reconciliation subsystem updates persisted state files and synchronizes canonical skill registries [src/state/workflow-transition-reconcile.ts:31-185]().

### State Completion and Handoffs

The `completeSourceModeState` function transitions active mode records to terminal states (setting `active: false`, `current_phase: 'completed'`), appends completion notes, records transition metadata, and clears pending question obligations if transitioning out of `deep-interview` [src/state/workflow-transition-reconcile.ts:117-185]().

### Natural Language to Code Entity Mapping: Reconciliation

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Reconcile["Reconcile Transition"]
        NL_CompleteSource["Complete Source State"]
        NL_SyncSkill["Sync Canonical Skill State"]
    end
    
    subgraph "Code_Entity_Space"
        CE_Reconcile["reconcileWorkflowTransition()<br/>(src/state/workflow-transition-reconcile.ts:31)"]
        CE_Complete["completeSourceModeState()<br/>(src/state/workflow-transition-reconcile.ts:117)"]
        CE_Sync["syncCanonicalSkillStateForMode()<br/>(src/state/skill-active.ts:17)"]
    end
    
    NL_Reconcile -.-> CE_Reconcile
    NL_CompleteSource -.-> CE_Complete
    NL_SyncSkill -.-> CE_Sync
```

**Sources:** [src/state/workflow-transition-reconcile.ts:31-36](), [src/state/workflow-transition-reconcile.ts:117-185](), [src/state/skill-active.ts:17-18]()

---

## Deep-Interview Input Lock and Blocked Inputs

The deep-interview input lock is a state-based gate that prevents automated systems from injecting approval responses during active Socratic interviews [skills/deep-interview/SKILL.md:1-8]().

### Lock Schema

Stored as an `input_lock` object within `skill-active-state.json`, the lock structure includes:

| Field | Type | Description |
|-------|------|-------------|
| `active` | `boolean` | Whether the lock is actively enforced [src/hooks/keyword-detector.ts:125]() |
| `scope` | `string` | Lock scope identifier (`"deep-interview-auto-approval"`) [src/hooks/keyword-detector.ts:126]() |
| `acquired_at` | `string` | ISO timestamp of acquisition [src/hooks/keyword-detector.ts:127]() |
| `released_at` | `string` | ISO timestamp of release [src/hooks/keyword-detector.ts:128]() |
| `exit_reason` | `string` | Release reason (`"success"`, `"error"`, `"abort"`, or `"handoff"`) [src/hooks/keyword-detector.ts:129]() |
| `blocked_inputs` | `string[]` | Tokens blocked from automated injection [src/hooks/keyword-detector.ts:130]() |
| `message` | `string` | Explanatory message displayed on violation [src/hooks/keyword-detector.ts:131]() |

### Blocked Approval Inputs

The system prevents auto-nudge mechanisms from injecting auto-approval shortcuts defined in `DEEP_INTERVIEW_BLOCKED_APPROVAL_INPUTS`:
*   `yes`, `y`
*   `proceed`, `continue`
*   `ok`, `sure`
*   `go ahead`
*   `next i should` [src/hooks/keyword-detector.ts:188]()

**Sources:** [src/hooks/keyword-detector.ts:124-132](), [src/hooks/keyword-detector.ts:187-189](), [skills/deep-interview/SKILL.md:1-8]()

---

## Lock Enforcement and Release Conditions

Locks are enforced during notification and fallback watcher checks. 

### Question Enforcement Obligations

The question subsystem tracks pending interview obligations via `DeepInterviewQuestionEnforcementState`, which links active questions to lifecycle outcomes (`askuserQuestion`) [src/question/deep-interview.ts:27-37](). Obligations are created upon asking a question (`createDeepInterviewQuestionObligation`), satisfied when answered (`satisfyDeepInterviewQuestionObligation`), or cleared during handoffs or aborts (`clearDeepInterviewQuestionObligation`) [src/question/deep-interview.ts:83-130]().

### Release Triggers

The input lock releases when:
1.  **Success**: The interview phase transitions to completion.
2.  **Abort**: The user provides explicit cancellation terms (`abort`, `cancel`, `stop`).
3.  **Error**: System or transport failures occur during prompt processing.

```mermaid
sequenceDiagram
    participant Agent as "Agent Turn"
    participant Engine as "Workflow Engine"
    participant Lock as "DeepInterviewInputLock"
    participant State as "skill-active-state.json"
    
    Agent->>Engine: Submit Prompt / Complete Turn
    Engine->>Lock: Check isDeepInterviewAutoApprovalLocked()
    alt Lock Active & Input Blocked
        Lock-->>Engine: Reject Auto-Nudge / Approval Injection
    else Lock Released or Unblocked
        Engine->>State: Persist Transition / Release State
    end
```

**Sources:** [src/hooks/keyword-detector.ts:124-159](), [src/question/deep-interview.ts:27-130]()

---

# Page: Hooks Extensibility and Plugin SDK

# Hooks Extensibility and Plugin SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hooks-extension.md](docs/hooks-extension.md)
- [docs/plugin-bundle-ssot.md](docs/plugin-bundle-ssot.md)
- [src/agents/policy.ts](src/agents/policy.ts)
- [src/catalog/reader.ts](src/catalog/reader.ts)
- [src/cli/__tests__/auth.test.ts](src/cli/__tests__/auth.test.ts)
- [src/cli/__tests__/hooks.test.ts](src/cli/__tests__/hooks.test.ts)
- [src/cli/__tests__/setup-prompts-overwrite.test.ts](src/cli/__tests__/setup-prompts-overwrite.test.ts)
- [src/cli/auth.ts](src/cli/auth.ts)
- [src/cli/hooks.ts](src/cli/hooks.ts)
- [src/hooks/__tests__/notify-hook-native-dispatch-contract.test.ts](src/hooks/__tests__/notify-hook-native-dispatch-contract.test.ts)
- [src/hooks/extensibility/__tests__/dispatcher.test.ts](src/hooks/extensibility/__tests__/dispatcher.test.ts)
- [src/hooks/extensibility/__tests__/loader.test.ts](src/hooks/extensibility/__tests__/loader.test.ts)
- [src/hooks/extensibility/__tests__/runtime.test.ts](src/hooks/extensibility/__tests__/runtime.test.ts)
- [src/hooks/extensibility/__tests__/sdk.test.ts](src/hooks/extensibility/__tests__/sdk.test.ts)
- [src/hooks/extensibility/dispatcher.ts](src/hooks/extensibility/dispatcher.ts)
- [src/hooks/extensibility/loader.ts](src/hooks/extensibility/loader.ts)
- [src/hooks/extensibility/logging.ts](src/hooks/extensibility/logging.ts)
- [src/hooks/extensibility/runtime.ts](src/hooks/extensibility/runtime.ts)
- [src/hooks/extensibility/sdk.ts](src/hooks/extensibility/sdk.ts)
- [src/hooks/extensibility/sdk/paths.ts](src/hooks/extensibility/sdk/paths.ts)
- [src/hooks/extensibility/sdk/runtime-state.ts](src/hooks/extensibility/sdk/runtime-state.ts)
- [src/hooks/extensibility/types.ts](src/hooks/extensibility/types.ts)
- [src/mcp/__tests__/state-paths.test.ts](src/mcp/__tests__/state-paths.test.ts)
- [src/mcp/state-paths.ts](src/mcp/state-paths.ts)
- [src/utils/__tests__/safe-json.test.ts](src/utils/__tests__/safe-json.test.ts)
- [src/utils/safe-json.ts](src/utils/safe-json.ts)

</details>



The purpose of this page is to detail the Hooks Extensibility subsystem (`.omx/hooks/*.mjs`), its plugin architecture, loader, dispatcher, event taxonomy, enablement model, and the full Plugin SDK surface (`sdk.tmux`, `sdk.log`, `sdk.state`, and `sdk.omx` APIs) [src/cli/hooks.ts:10-19](), [src/hooks/extensibility/types.ts:144-160](), [docs/hooks-extension.md:3-9]().

---

## 1. Overview and Enablement

The Hooks Extensibility system provides a decentralized way to extend `omx` functionality using asynchronous JavaScript plugins [docs/hooks-extension.md:3-4](). Unlike the core `notify-hook` logic, which is compiled into the binary or runtime scripts, this system allows users to drop `.mjs` files into a local project directory (`.omx/hooks/*.mjs`) to observe session lifecycles, manage custom namespaced state, and interact with the `tmux` environment [docs/hooks-extension.md:3-9]().

### Enablement Model

Plugins are **enabled by default** [src/cli/hooks.ts:103-103](). Configuration and tuning are managed through environment variables:

| Environment Variable | Description | Default |
| :--- | :--- | :--- |
| `OMX_HOOK_PLUGINS` | Set to `0`, `false`, or `no` to disable all plugin dispatch [src/hooks/extensibility/loader.ts:41-41](). | `1` [src/cli/hooks.ts:102-102]() |
| `OMX_HOOK_PLUGIN_TIMEOUT_MS` | Execution timeout per plugin runner process (clamped between 100ms and 60,000ms) [src/hooks/extensibility/loader.ts:29-31](). | `1500` [docs/hooks-extension.md:52-52]() |
| `OMX_HOOK_DERIVED_SIGNALS` | Set to `1` to enable best-effort derived events like `needs-input` [docs/hooks-extension.md:92-92](). | `0` [docs/hooks-extension.md:92-92]() |

### Plugin Discovery

The loader scans the `.omx/hooks/` directory via `discoverHookPlugins(cwd)` for files ending in `.mjs` [src/hooks/extensibility/loader.ts:87-87](). Each discovered module is assigned a unique `plugin_id` based on its filename [src/hooks/extensibility/loader.ts:10-18](), with a deterministic 8-character hash suffix added if naming collisions occur [src/hooks/extensibility/loader.ts:101-102]().

Sources: [src/cli/hooks.ts:10-20](), [src/hooks/extensibility/loader.ts:29-116](), [docs/hooks-extension.md:3-9]().

---

## 2. Plugin Architecture and Lifecycle

Plugins are executed in isolated worker subprocesses via `spawn` (`src/hooks/extensibility/plugin-runner.js`) to ensure that top-level side effects, blocking operations, or runtime errors in a user plugin do not destabilize the main `omx` execution plane [src/hooks/extensibility/dispatcher.ts:62-104]().

### Data Flow: Event Dispatch to Plugin Execution

The following diagram bridges natural language descriptions to the concrete code entities (`buildHookEvent`, `dispatchHookEvent`, `runPluginRunner`, and `plugin-runner.js`) responsible for executing user plugins.

**Hook Event Propagation and Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Native Event Trigger"] --> NL2["Core Lifecycle Broadcast"]
        NL2 --> NL3["Subprocess Execution & Isolation"]
        NL3 --> NL4["Plugin State & Tmux Effects"]
    end

    subgraph "Code Entity Space"
        CE1["buildHookEvent() @ src/hooks/extensibility/events.ts"] --> CE2["dispatchHookEvent() @ src/hooks/extensibility/dispatcher.ts"]
        CE2 --> CE3["runPluginRunner() @ src/hooks/extensibility/dispatcher.ts"]
        CE3 -- "spawn(process.execPath, [runnerPath])" --> CE4["plugin-runner.js"]
        CE4 -- "import(moduleUrl)" --> CE5["onHookEvent() @ .omx/hooks/*.mjs"]
        CE5 --> CE6["createHookPluginSdk() @ src/hooks/extensibility/sdk.ts"]
        CE6 --> CE7["sdk.state / sdk.tmux / sdk.log / sdk.omx"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE7
```
Sources: [src/hooks/extensibility/dispatcher.ts:62-104](), [src/hooks/extensibility/dispatcher.ts:247-256](), [src/hooks/extensibility/sdk.ts:16-28](), [src/hooks/extensibility/types.ts:144-160]().

### The `onHookEvent` Contract

Every valid plugin module must export an asynchronous function named `onHookEvent(event, sdk)` [src/cli/hooks.ts:51-54](), [src/hooks/extensibility/types.ts:162-164]().

```javascript
// .omx/hooks/sample-plugin.mjs
export async function onHookEvent(event, sdk) {
  if (event.event !== 'turn-complete') return;

  const current = Number((await sdk.state.read('sample-seen-count')) ?? 0);
  const next = Number.isFinite(current) ? current + 1 : 1;
  await sdk.state.write('sample-seen-count', next);

  await sdk.log.info('sample-plugin observed turn-complete', {
    turn_id: event.turn_id,
    seen_count: next,
  });
}
```
Sources: [src/cli/hooks.ts:21-33](), [src/hooks/extensibility/types.ts:162-164]().

---

## 3. SDK Surface Area

The `HookPluginSdk` created by `createHookPluginSdk` provides a sandboxed, high-level API surface for plugins [src/hooks/extensibility/sdk.ts:16-28](), [src/hooks/extensibility/types.ts:144-160]().

### 1. State API (`sdk.state`)
Provides a namespaced key-value store scoped to the plugin [src/hooks/extensibility/sdk.ts:25-25](), [docs/hooks-extension.md:126-126]().
* `read(key, fallback)`: Retrieve a stored value or fallback [src/hooks/extensibility/__tests__/sdk.test.ts:33-44]()
* `write(key, value)`: Persist any JSON-serializable payload [src/hooks/extensibility/__tests__/sdk.test.ts:55-55]()
* `delete(key)`: Remove a specific key [src/hooks/extensibility/__tests__/sdk.test.ts:68-68]()
* `all()`: Retrieve all keys for the plugin namespace [src/hooks/extensibility/__tests__/sdk.test.ts:95-95]()

### 2. Tmux API (`sdk.tmux`)
Allows plugins to interact with terminal multiplexer panes [src/hooks/extensibility/sdk.ts:20-23]().
* `sendKeys({ text, submit })`: Sends input strings to the active or designated tmux pane [src/hooks/extensibility/__tests__/sdk.test.ts:169-169]().
* **Team Safety Gate:** Side effects are automatically skipped in team worker sessions (`OMX_TEAM_WORKER` environment variable set) unless explicitly allowed, ensuring the leader session remains the sole canonical side-effect emitter [src/hooks/extensibility/dispatcher.ts:56-60](), [docs/hooks-extension.md:109-111]().

### 3. OMX Runtime API (`sdk.omx`)
Provides read-only access to core `omx` workspace runtime state files located under `.omx/state/` [src/hooks/extensibility/sdk/runtime-state.ts:77-99](), [docs/hooks-extension.md:127-133]().
* `sdk.omx.session.read()`: Reads session metadata from `session.json` [src/hooks/extensibility/sdk/runtime-state.ts:79-84]()
* `sdk.omx.hud.read()`: Reads heads-up display telemetry from `hud-state.json` [src/hooks/extensibility/sdk/runtime-state.ts:85-87]()
* `sdk.omx.notifyFallback.read()`: Reads background notification worker state [src/hooks/extensibility/sdk/runtime-state.ts:88-92]()
* `sdk.omx.updateCheck.read()`: Reads CLI version update telemetry [src/hooks/extensibility/sdk/runtime-state.ts:93-97]()

### 4. Logging API (`sdk.log`)
Writes structured JSON log entries to `.omx/logs/hooks-YYYY-MM-DD.jsonl` [src/hooks/extensibility/dispatcher.ts:35-54](), [docs/hooks-extension.md:144-146]().
* `info(message, meta)`, `warn(message, meta)`, `error(message, meta)`: Structured logging helpers with automatic timestamp and plugin context injection [src/hooks/extensibility/__tests__/sdk.test.ts:150-152]().

Sources: [src/hooks/extensibility/sdk.ts:16-28](), [src/hooks/extensibility/types.ts:144-160](), [src/hooks/extensibility/sdk/runtime-state.ts:77-99](), [docs/hooks-extension.md:122-146]().

---

## 4. Event Types and Contracts

Events follow a strict schema (`HookEventEnvelope`) to guarantee compatibility across native hooks and derived telemetry [docs/hooks-extension.md:73-86]().

### Event Taxonomy

The `HookEventName` type defines the supported vocabulary [src/hooks/extensibility/types.ts:4-29]():

| Event Name | Source | Description |
| :--- | :--- | :--- |
| `session-start` | `native` | Session launch initiated [src/hooks/extensibility/types.ts:5-5](), [docs/hooks-extension.md:64-64]() |
| `turn-complete` | `native` | LLM turn execution finished [src/hooks/extensibility/types.ts:9-9](), [docs/hooks-extension.md:70-70]() |
| `stop` | `native` | Process termination requested [src/hooks/extensibility/types.ts:6-6](), [docs/hooks-extension.md:68-68]() |
| `session-end` | `native` | Session finalized [src/hooks/extensibility/types.ts:7-7](), [docs/hooks-extension.md:69-69]() |
| `session-idle` | `native` | Session idle timeout reached [src/hooks/extensibility/types.ts:8-8](), [docs/hooks-extension.md:71-71]() |
| `keyword-detector` | `native` | Skill trigger detected in agent output [src/hooks/extensibility/types.ts:5-5](), [docs/hooks-extension.md:65-65]() |
| `needs-input` | `derived` | Parser heuristic detected waiting for prompt input [src/hooks/extensibility/types.ts:25-25](), [docs/hooks-extension.md:97-97]() |
| `pre-tool-use` / `post-tool-use` | `native` / `derived` | Tool execution interception points [src/hooks/extensibility/types.ts:26-27](), [docs/hooks-extension.md:66-67]() |

Sources: [src/hooks/extensibility/types.ts:4-29](), [docs/hooks-extension.md:62-75]().

---

## 5. CLI Tooling

The `omx hooks` command group provides administrative utilities for managing, validating, and testing hook plugins [src/cli/hooks.ts:64-87]().

| Command | Function | Code Reference |
| :--- | :--- | :--- |
| `omx hooks init` | Scaffolds `.omx/hooks/sample-plugin.mjs` | [src/cli/hooks.ts:89-103]() |
| `omx hooks status` | Lists discovered plugins and enablement state | [src/cli/hooks.ts:105-120]() |
| `omx hooks validate` | Verifies export signatures (`onHookEvent`) | [src/cli/hooks.ts:122-144]() |
| `omx hooks test` | Dispatches a synthetic `turn-complete` event | [src/cli/hooks.ts:181-217]() |

### Plugin Validation Pipeline

The diagram below maps natural language administrative requests to the underlying code functions (`hooksCommand`, `discoverHookPlugins`, and `validateHookPluginExport`) performing validation checks.

**Plugin Validation and Testing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User CLI Request"] --> NL2["Validate Export Signatures"]
        NL2 --> NL3["Execute Synthetic Test Event"]
    end

    subgraph "Code Entity Space"
        CE1["hooksCommand() @ src/cli/hooks.ts"] --> CE2["discoverHookPlugins() @ src/hooks/extensibility/loader.ts"]
        CE2 --> CE3["validateHookPluginExport() @ src/cli/hooks.ts"]
        CE3 -- "import(moduleUrl)" --> CE4["Check typeof mod.onHookEvent === 'function'"]
        CE1 --> CE5["testHooks() @ src/cli/hooks.ts"]
        CE5 --> CE6["dispatchHookEvent() @ src/hooks/extensibility/dispatcher.ts"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE3
    NL3 -.-> CE5
```
Sources: [src/cli/hooks.ts:48-62](), [src/cli/hooks.ts:122-144](), [src/cli/hooks.ts:181-217](), [src/hooks/extensibility/loader.ts:85-116]().

---

# Page: State and Persistence

# State and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modes/base.ts](src/modes/base.ts)
- [src/ralplan/__tests__/advisory-activation.test.ts](src/ralplan/__tests__/advisory-activation.test.ts)
- [src/ralplan/advisory-activation-verifier.ts](src/ralplan/advisory-activation-verifier.ts)
- [src/ralplan/advisory-activation.ts](src/ralplan/advisory-activation.ts)
- [src/state/__tests__/operations.test.ts](src/state/__tests__/operations.test.ts)
- [src/state/__tests__/skill-active.test.ts](src/state/__tests__/skill-active.test.ts)
- [src/state/operations.ts](src/state/operations.ts)
- [src/state/skill-active.ts](src/state/skill-active.ts)

</details>



## Purpose and Scope

This document describes oh-my-codex's file-based persistence architecture, including state file organization, locking mechanisms, directory-based leases, and atomic write patterns. It covers how OMX manages durable state across single-agent sessions, team mode coordination, and workflow execution.

For details on the specific directory structure, path resolution utilities, and team scoping, see [State File Architecture](#8.1). For concurrency control, directory-based locks, mode binding leases, and file durability/fsync, see [Locking, Durability and Concurrency](#8.2). For session files, mode state contexts, handoff carriers, and `skill-active-state.json`, see [Session and Mode State](#8.3).

---

## Persistence Architecture Overview

OMX uses a file-based, directory-organized persistence model designed for multi-process coordination without an external database dependency [src/mcp/state-paths.ts:1-7](). State is primarily stored within the `.omx/` directory of a project, which serves as the local authority for runtime data [src/mcp/state-paths.ts:12-26]().

Title: "State Persistence and Scoping Architecture"
```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Global Project State Root"]
        B["Session-Scoped State Isolation"]
        C["Active Skill Registry"]
    end
    
    subgraph "Code Entity Space"
        D["getBaseStateDir() src/mcp/state-paths.ts:12-18"]
        E["resolveWritableStateScope() src/mcp/state-paths.ts:19-25"]
        F["writeSkillActiveStateCopies() src/state/skill-active.ts:15-18"]
    end
    
    A --> D
    B --> E
    C --> F
```
Sources: [src/mcp/state-paths.ts:12-25](), [src/state/skill-active.ts:15-18]()

---

## State Hierarchy and Scoping

State is resolved based on a hierarchy of scopes: Root (Global) and Session-specific subdirectories [src/mcp/state-paths.ts:12-18]().

- **Root Scope**: Shared across all sessions in a project, located in `.omx/state/` [src/mcp/state-paths.ts:12-18]().
- **Session Scope**: Isolated to a specific execution session, located under `.omx/state/sessions/{session_id}/` [src/mcp/state-paths.ts:19-26]().

The system determines active scope via path resolution utilities such as `resolveWritableStateScope` and `resolveRuntimeStateScope` [src/mcp/state-paths.ts:18-20](). When a session identifier is present, state operations prioritize session-specific directories while falling back to root structures for backwards compatibility.

For details, see [State File Architecture](#8.1).

Sources: [src/mcp/state-paths.ts:12-26]()

---

## Mode State Management and Entities

OMX tracks operational progress across standardized workflow modes (e.g., `ralph`, `autopilot`, `team`, `ralplan`, `deep-interview`) using JSON state projections [src/state/operations.ts:67-78]().

| Mode | State File | Primary Responsibility |
|------|------------|------------------------|
| **Ralph** | `ralph-state.json` | Tracks planning phases, iterations, and owner session IDs [src/modes/base.ts:141-145]() |
| **Autopilot** | `autopilot-state.json` | Manages sequential pipeline execution and stage progress [src/modes/base.ts:43-56]() |
| **Team** | `team-state.json` | Tracks high-level team status, workers, and phase [src/modes/base.ts:43-56]() |
| **Ralplan** | `ralplan-state.json` | Governs advisory and active planning workflows [src/ralplan/advisory-activation-verifier.ts:85-90]() |
| **Skill Active** | `skill-active-state.json` | Global registry of currently running skills and active sessions [src/state/skill-active.ts:11-13]() |

For details, see [Session and Mode State](#8.3).

Sources: [src/modes/base.ts:43-56](), [src/state/skill-active.ts:11-13](), [src/ralplan/advisory-activation-verifier.ts:85-90]()

---

## Concurrency, Locking, and Durability

To prevent state corruption in multi-process environments, OMX enforces strict transaction boundaries and atomic file operations across all state writers.

Title: "Atomic State Write and Transaction Lifecycle"
```mermaid
graph TB
    subgraph "Natural Language Space"
        G["Single-Writer Invariant Enforcement"]
        H["Atomic Temporary File Replacement"]
        I["Explicit Mode State Sync"]
    end
    
    subgraph "Code Entity Space"
        J["withStateFileWriteTransaction() src/state/operations.ts:58-60"]
        K["writeAtomicFile() src/state/operations.ts:157-166"]
        L["syncExplicitSessionModeState() src/state/operations.ts:116-151"]
    end
    
    G --> J
    H --> K
    I --> L
```
Sources: [src/state/operations.ts:58-166]()

Every mode projection writer must route through `writeStateFile`, which acquires a mode binding lease lock before executing `writeAtomicFile` via a temporary file rename pattern [src/state/operations.ts:97-166](). Regular files and directory descriptors are verified before syncing state to disk.

For details, see [Locking, Durability and Concurrency](#8.2).

Sources: [src/state/operations.ts:97-166]()

---

# Page: State File Architecture

# State File Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/__tests__/notify-hook-native-dispatch-contract.test.ts](src/hooks/__tests__/notify-hook-native-dispatch-contract.test.ts)
- [src/hooks/extensibility/__tests__/dispatcher.test.ts](src/hooks/extensibility/__tests__/dispatcher.test.ts)
- [src/hooks/extensibility/__tests__/loader.test.ts](src/hooks/extensibility/__tests__/loader.test.ts)
- [src/hooks/extensibility/__tests__/runtime.test.ts](src/hooks/extensibility/__tests__/runtime.test.ts)
- [src/hooks/extensibility/__tests__/sdk.test.ts](src/hooks/extensibility/__tests__/sdk.test.ts)
- [src/hooks/extensibility/dispatcher.ts](src/hooks/extensibility/dispatcher.ts)
- [src/hooks/extensibility/loader.ts](src/hooks/extensibility/loader.ts)
- [src/hooks/extensibility/logging.ts](src/hooks/extensibility/logging.ts)
- [src/hooks/extensibility/runtime.ts](src/hooks/extensibility/runtime.ts)
- [src/hooks/extensibility/sdk.ts](src/hooks/extensibility/sdk.ts)
- [src/hooks/extensibility/sdk/paths.ts](src/hooks/extensibility/sdk/paths.ts)
- [src/hooks/extensibility/sdk/runtime-state.ts](src/hooks/extensibility/sdk/runtime-state.ts)
- [src/hooks/extensibility/types.ts](src/hooks/extensibility/types.ts)
- [src/mcp/__tests__/state-paths.test.ts](src/mcp/__tests__/state-paths.test.ts)
- [src/mcp/state-paths.ts](src/mcp/state-paths.ts)
- [src/modes/base.ts](src/modes/base.ts)
- [src/ralplan/__tests__/advisory-activation.test.ts](src/ralplan/__tests__/advisory-activation.test.ts)
- [src/ralplan/advisory-activation-verifier.ts](src/ralplan/advisory-activation-verifier.ts)
- [src/ralplan/advisory-activation.ts](src/ralplan/advisory-activation.ts)
- [src/state/__tests__/operations.test.ts](src/state/__tests__/operations.test.ts)
- [src/state/__tests__/skill-active.test.ts](src/state/__tests__/skill-active.test.ts)
- [src/state/operations.ts](src/state/operations.ts)
- [src/state/skill-active.ts](src/state/skill-active.ts)
- [src/utils/__tests__/paths.test.ts](src/utils/__tests__/paths.test.ts)
- [src/utils/paths.ts](src/utils/paths.ts)

</details>



## Purpose and Scope

This document specifies the file-based state persistence architecture in `oh-my-codex`, covering the `.omx/` directory layout, session and team scoping, path resolution utilities in `src/mcp/state-paths.ts` [src/mcp/state-paths.ts:1-13](), and atomic state write transactions managed by `src/state/operations.ts` [src/state/operations.ts:97-104](). It details how state isolation, validation, and team synchronization operate across project and user boundaries.

For related persistence mechanics, see [8.2 Locking and Concurrency]() and [8.3 Session and Mode State]().

---

## State Directory Overview

OMX organizes persistence under the `.omx/` root [src/utils/paths.ts:29-35](). The state subsystem maintains mode-specific JSON files, session isolation trees, and multi-agent coordination folders inside `.omx/state/` [src/mcp/state-paths.ts:1-13]().

### Directory Hierarchy

```mermaid
graph TB
    ProjectRoot["Project Root (.)"]
    OMXDir[".omx/"]
    StateDir["state/"]
    SessionsDir["sessions/"]
    TeamDir["team/"]
    
    ProjectRoot --> OMXDir
    OMXDir --> StateDir
    OMXDir --> LogsDir["logs/"]
    
    StateDir --> SessionJSON["session.json"]
    StateDir --> AutopilotState["autopilot-state.json"]
    StateDir --> RalphState["ralph-state.json"]
    StateDir --> TeamDir
    StateDir --> SessionsDir
    
    SessionsDir --> SpecificSession["{session_id}/"]
    SpecificSession --> SessRalph["ralph-state.json"]
    SpecificSession --> SessInterview["deep-interview-state.json"]
    SpecificSession --> SessHud["hud-state.json"]
    
    TeamDir --> TeamNameDir["{team_name}/"]
    TeamNameDir --> ConfigJSON["config.json"]
    TeamNameDir --> ManifestV2["manifest.v2.json"]
    TeamNameDir --> TasksDir["tasks/"]
    TeamNameDir --> WorkersDir["workers/"]
```

**Sources:** [src/mcp/state-paths.ts:1-13](), [src/utils/paths.ts:29-35]()

---

## Scoping and Path Resolution

Path resolution isolates workflows through tiered scoping contexts implemented in `src/mcp/state-paths.ts`.

### Scoping Levels

1. **Global (Root) Scope**: Project-wide shared state located in `.omx/state/` [src/mcp/state-paths.ts:91-102]().
2. **Session Scope**: Execution state isolated to a specific runtime instance located in `.omx/state/sessions/{session_id}/` [src/mcp/state-paths.ts:91-102]().
3. **Team Scope**: Distributed state isolated to a multi-agent team located via `OMX_TEAM_STATE_ROOT` or `.omx/team/{team_name}/` [src/mcp/state-paths.ts:60-65]().

### Resolution Data Flow

The function `resolveRuntimeStateScope` evaluates environment overrides to locate state boundaries, bridging conceptual scopes to precise code functions.

```mermaid
graph TD
    Start["resolveRuntimeStateScope()"] --> CheckTeam{"process.env.OMX_TEAM_STATE_ROOT"}
    CheckTeam -->|Exists| SrcTeam["Source: 'team-env' \n getBaseStateDir()"]
    CheckTeam -->|Absent| CheckState{"process.env.OMX_STATE_ROOT"}
    CheckState -->|Exists| SrcState["Source: 'omx-state-root-env' \n getBaseStateDir()"]
    CheckState -->|Absent| CheckRoot{"process.env.OMX_ROOT"}
    CheckRoot -->|Exists| SrcRoot["Source: 'omx-root-env' \n omxRoot()"]
    CheckRoot -->|Absent| SrcDefault["Source: 'cwd-default' \n join(cwd, '.omx', 'state')"]
```

**Sources:** [src/mcp/state-paths.ts:60-102](), [src/utils/paths.ts:29-35]()

---

## Team State Hierarchy and Mutation Contract

Team state coordinates parallel workers using isolated files under `.omx/team/`. To maintain state consistency, the codebase mandates the **OMX Team Mutation Contract**, routing updates through explicit CLI interfaces rather than direct writes.

### Interop Mutation Mapping

| Mutation Domain | CLI Command / API Entry | Code Entity Implementation |
| :--- | :--- | :--- |
| **Worker Heartbeat** | `omx team api update-worker-heartbeat` | `team_ops.ts:teamUpdateWorkerHeartbeat` [src/team/team-ops.ts:68-83]() |
| **Task Claiming** | `omx team api claim-task` | `team_ops.ts:teamClaimTask` [src/team/team-ops.ts:40-60]() |
| **Worker Messaging** | `omx team api send-message` | `team_ops.ts:teamSendMessage` [src/team/team-ops.ts:90-110]() |

### Worker Worktree State Bridge

When workers execute in isolated git worktrees, `OMX_TEAM_STATE_ROOT` routes their state resolution back to the leader's authority directory.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        WorkerProc["src/team/worker-bootstrap.ts"]
        EnvVar["process.env.OMX_TEAM_STATE_ROOT"]
        Resolver["getBaseStateDir()"]
        Writer["writeStateFile()"]
    end

    subgraph "FileSystemSpace"
        LeaderRoot[".omx/state/team/alpha/"]
        Heartbeat["workers/worker-1/heartbeat.json"]
    end

    WorkerProc --> EnvVar
    EnvVar --> Resolver
    Resolver --> LeaderRoot
    WorkerProc --> Writer
    Writer --> Heartbeat
```

**Sources:** [src/team/worker-bootstrap.ts:70-106](), [src/mcp/state-paths.ts:60-65](), [src/state/operations.ts:102-104]()

---

## State Management MCP Tools and Persistence

Agents interact with state files via the State MCP server. All persistence operations on session-scoped workflow state must execute through `writeStateFile` in `src/state/operations.ts` [src/state/operations.ts:97-104]() to preserve the single-writer invariant and execute atomic file replacement via temporary files.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Tool["state_write"] --> Operation["writeStateFile()"]
        Operation --> Tx["withStateFileWriteTransaction()"]
        Tx --> Atomic["writeAtomicFile()"]
    end

    subgraph "FileSystemSpace"
        Temp["{path}.tmp.{pid}.{rand}"] --> Rename["rename()"]
        Rename --> Final["{mode}-state.json"]
    end

    Atomic --> Temp
    Atomic --> Rename
    Rename --> Final
```

**Sources:** [src/state/operations.ts:97-166]()

---

## Validation, Security, and Path Guards

To protect against path traversal and malformed inputs, `src/mcp/state-paths.ts` enforces strict validation rules:

- **Session ID Validation**: `validateSessionId` ensures identifiers conform to `^[A-Za-z0-9_-]{1,64}$` [src/mcp/state-paths.ts:118-127]().
- **Mode Segment Validation**: `validateStateModeSegment` blocks path separators and `..` traversal sequences [src/mcp/state-paths.ts:130-148]().
- **Filename Validation**: `validateStateFileName` ensures safe file descriptors [src/mcp/state-paths.ts:154-172]().
- **Working Directory Control**: `resolveWorkingDirectoryForState` and `OMX_MCP_WORKDIR_ROOTS` restrict operations to allowed filesystem boundaries [src/mcp/state-paths.ts:60-65]().

**Sources:** [src/mcp/state-paths.ts:118-172]()

---

# Page: Locking, Durability and Concurrency

# Locking, Durability and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/omx-runtime/src/lease_mutex.rs](crates/omx-runtime/src/lease_mutex.rs)
- [src/cli/__tests__/native-hook-claim-journal.test.ts](src/cli/__tests__/native-hook-claim-journal.test.ts)
- [src/cli/native-hook-claim-journal.ts](src/cli/native-hook-claim-journal.ts)
- [src/ralplan/advisory-postconditions.ts](src/ralplan/advisory-postconditions.ts)
- [src/scripts/__tests__/run-test-files.test.ts](src/scripts/__tests__/run-test-files.test.ts)
- [src/scripts/run-test-files.ts](src/scripts/run-test-files.ts)
- [src/state/__tests__/mode-binding-lease.test.ts](src/state/__tests__/mode-binding-lease.test.ts)
- [src/state/__tests__/pinned-atomic-file.test.ts](src/state/__tests__/pinned-atomic-file.test.ts)
- [src/state/__tests__/skill-active-exact-session-transaction.test.ts](src/state/__tests__/skill-active-exact-session-transaction.test.ts)
- [src/state/mode-binding-lease-helper.ts](src/state/mode-binding-lease-helper.ts)
- [src/state/mode-binding-lease.ts](src/state/mode-binding-lease.ts)
- [src/state/pinned-atomic-file.ts](src/state/pinned-atomic-file.ts)
- [src/utils/__tests__/file-durability.test.ts](src/utils/__tests__/file-durability.test.ts)
- [src/utils/file-durability.ts](src/utils/file-durability.ts)

</details>



## Purpose and Scope

This page provides full technical documentation for the locking, durability, and concurrency control mechanisms used across `oh-my-codex`. These systems coordinate multi-agent processes, team workers, state transitions, and file mutations without relying on a centralized database or distributed lock service. 

Topics covered include directory-based locks, canonical mode binding leases, pinned atomic files, filesystem durability (`fsync`) with Windows fallback handling, and stale detection.

---

## 1. Directory-Based Locks and Team State Coordination

Team-mode execution relies on atomic filesystem operations (primarily `mkdir`) to coordinate concurrent access to shared team state files, task claims, mailboxes, and dispatch queues.

### Architecture and Mechanics
All team locks are scoped under the team state root (`.omx/state/team/{name}/`). Lock acquisition creates a dedicated directory (e.g., `.lock` or `.lock.scaling`), leveraging POSIX atomic directory creation semantics.

Key locking entry points and their targets:
- `withTeamLock`: Protects team initialization and core manifest state updates [src/team/state.ts:35-36]().
- `withScalingLock`: Coordinates worker pool scaling operations [src/team/state.ts:49-53]().
- `withTaskClaimLock`: Synchronizes task claims per task identifier [src/team/state.ts:51]().
- `withMailboxLock`: Serializes direct messaging for individual workers [src/team/state.ts:52]().
- `withDispatchLock`: Coordinates the team dispatch queue (`dispatch.json`) [src/team/state.ts:8-12]().

### Diagram: Lock-to-Code Mapping

```mermaid
graph TB
    subgraph "LockFunctions"
        withTeamLock["withTeamLock()"]
        withScalingLock["withScalingLock()"]
        withTaskClaimLock["withTaskClaimLock()"]
        withMailboxLock["withMailboxLock()"]
        withDispatchLock["withDispatchLock()"]
    end

    subgraph "FilesystemTargets"
        TeamDir[".omx/state/team/{name}/.lock"]
        ScalingDir[".omx/state/team/{name}/.lock.scaling"]
        TaskDir[".omx/state/team/{name}/claims/task-{id}.lock"]
        MboxDir[".omx/state/team/{name}/mailbox/.lock-{worker}"]
        DispDir[".omx/state/team/{name}/dispatch/.lock"]
    end

    withTeamLock --> TeamDir
    withScalingLock --> ScalingDir
    withTaskClaimLock --> TaskDir
    withMailboxLock --> MboxDir
    withDispatchLock --> DispDir

    subgraph "ProtectedOperations"
        initTeamState["initTeamState()"]
        claimTask["claimTask()"]
        sendMsg["sendDirectMessage()"]
        enqueueDisp["enqueueDispatchRequest()"]
    end

    withTeamLock -.-> initTeamState
    withScalingLock -.-> initTeamState
    withTaskClaimLock -.-> claimTask
    withMailboxLock -.-> sendMsg
    withDispatchLock -.-> enqueueDisp
```

Sources: [src/team/state.ts:8-36](), [src/team/state.ts:49-53]()

---

## 2. Canonical Mode Binding Leases and Native Mutex

Mode binding leases enforce exclusive execution rights for state files (such as `ralplan-state.json` or session modes) by combining TypeScript-based path validation with a Rust-backed native mutex (`lease-mutex`) [src/state/mode-binding-lease.ts:74-124](), [crates/omx-runtime/src/lease_mutex.rs:12-42]().

### Lease Resolution and Validation
The function `resolveValidatedCanonicalModeBinding` validates that target state paths reside strictly within canonical `.omx/state` structures and builds the corresponding lease path in `.omx-state-locks/` [src/state/mode-binding-lease.ts:74-124]().

### Native Mutex Protocol
`withCanonicalModeBindingLease` spawns the compiled Rust binary `lease-mutex` with expected device and inode numbers to guarantee hard-link and directory ownership semantics [src/state/mode-binding-lease.ts:131-157](), [crates/omx-runtime/src/lease_mutex.rs:12-36](). The child process communicates over standard input/output using JSON messages:
- `assert`: Verifies that the underlying directory and mutex file identity remain unchanged [crates/omx-runtime/src/lease_mutex.rs:87-93]().
- `close`: Releases locks and gracefully exits [crates/omx-runtime/src/lease_mutex.rs:94-112]().

### Diagram: Mode Binding Lease Flow

```mermaid
sequenceDiagram
    participant TS as "withCanonicalModeBindingLease()"
    participant Validate as "resolveValidatedCanonicalModeBinding()"
    participant Mutex as "lease-mutex (Rust Binary)"
    participant Helper as "mode-binding-lease-helper.js"

    TS->>Validate: "Validate path & scope"
    Validate-->>TS: "CanonicalModeBindingIdentity"
    TS->>Mutex: "Spawn lease-mutex with dev/ino"
    Mutex-->>TS: "Ready (ok: true)"
    TS->>Mutex: "Request: assert"
    Mutex-->>TS: "Verified"
    TS->>Helper: "Spawn mode-binding-lease-helper"
    Helper-->>TS: "Ready"
    TS->>Mutex: "Assert persistent lock"
    TS->>Helper: "Assert owner state"
    TS->>TS: "Execute critical section operation()"
    TS->>Mutex: "Close / Release"
```

Sources: [src/state/mode-binding-lease.ts:74-157](), [crates/omx-runtime/src/lease_mutex.rs:12-124]()

---

## 3. Pinned Atomic Files

State files requiring strict atomicity without full directory locks use `pinAtomicFile` [src/state/pinned-atomic-file.ts:1-16](). 

### Implementation Highlights
- **LinuxPinnedAtomicFile**: Uses `O_NOFOLLOW` and file descriptor verification (`dev`, `ino`, `size`, `mtimeMs`, `ctimeMs`) to detect symlink attacks or external modifications [src/state/pinned-atomic-file.ts:68-102]().
- **Replace and Remove**: Modifications occur via a temporary file written with exclusive creation flags (`O_EXCL`), followed by an atomic `link` or `rename` and parent directory synchronization (`sync()`) [src/state/pinned-atomic-file.ts:126-143]().
- **Darwin Client**: On macOS, a specialized helper client manages descriptor-relative atomic file operations [src/state/pinned-atomic-file.ts:7]().

Sources: [src/state/pinned-atomic-file.ts:1-143]()

---

## 4. File Durability, `fsync`, and Degraded Windows Handling

Filesystem durability operations are wrapped to handle platform-specific capabilities gracefully, particularly Windows restrictions around `fsync` on directories and certain file handles [src/utils/file-durability.ts:21-68]().

### Durability Helpers
- `syncRegularFile`: Executes `handle.sync()` and intercepts Windows `EPERM` errors, classifying them as `unsupported-windows-eperm` [src/utils/file-durability.ts:38-49]().
- `syncDirectory`: Synchronizes directory handles with identical capability bounds [src/utils/file-durability.ts:57-68]().
- `emitDegradedDurabilityWarning`: Aggregates durability outcomes and emits a single, non-fatal warning to `stderr` if operations proceed with degraded guarantees on Windows [src/utils/file-durability.ts:90-125]().

### Native Hook Claim Journal Recovery
The native hook claim journal (`native-hook-claim-journal.ts`) uses these durability primitives to persist claim transactions and recover safely if a process crashes during configuration file replacement [src/cli/native-hook-claim-journal.ts:186-206](), [src/cli/__tests__/native-hook-claim-journal.test.ts:54-102]().

Sources: [src/utils/file-durability.ts:21-125](), [src/cli/native-hook-claim-journal.ts:186-206]()

---

## 5. Task Claim, Optimistic Concurrency, and Stale Detection

Team tasks combine locks with optimistic concurrency controls to prevent race conditions during execution.

### Protocol Mechanics
1. **Task Claims**: Workers acquire `withTaskClaimLock` for specific task identifiers [src/team/state.ts:51]().
2. **Version Monotonicity**: Every `TeamTask` object includes a `version` field that increments on mutation, rejecting stale write attempts [src/team/state.ts:183-199]().
3. **Stale Lock Detection**: Locks and leases include timestamp markers. If a process holding a lock or task lease terminates abruptly, staleness detectors reclaim the resource after the threshold expires [src/team/worker-bootstrap.ts:24-28]().

Sources: [src/team/state.ts:51](), [src/team/state.ts:183-199](), [src/team/worker-bootstrap.ts:24-28]()

---

# Page: Session and Mode State

# Session and Mode State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autopilot/__tests__/completion-gate-advisory.test.ts](src/autopilot/__tests__/completion-gate-advisory.test.ts)
- [src/autopilot/completion-gate.ts](src/autopilot/completion-gate.ts)
- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/modes/__tests__/base-autopilot-gates.test.ts](src/modes/__tests__/base-autopilot-gates.test.ts)
- [src/modes/__tests__/base-tmux-pane.test.ts](src/modes/__tests__/base-tmux-pane.test.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)
- [src/state/__tests__/handoff-carrier.test.ts](src/state/__tests__/handoff-carrier.test.ts)
- [src/state/__tests__/mode-state-context.test.ts](src/state/__tests__/mode-state-context.test.ts)
- [src/state/handoff-carrier.ts](src/state/handoff-carrier.ts)
- [src/state/mode-state-context.ts](src/state/mode-state-context.ts)

</details>



## Purpose and Scope

This page details the file-based persistence mechanisms for execution sessions, workflow modes (`ralph`, `autopilot`, `team`, `autoresearch`, `ultraqa`, `ralplan`, `deep-interview`), handoff carriers, and active skill states within the `oh-my-codex` orchestration layer. These components ensure transactional consistency, prevent stale state leakage across agent turns, and validate artifact handoffs between architectural phases.

For broader directory layout and storage patterns, see [8.1 State File Architecture](). For locking mechanisms and file concurrency, see [8.2 Locking, Durability and Concurrency]().

---

## State File Overview

Session and mode state files reside within the `.omx/state/` directory and maintain session-scoped projections under `.omx/state/sessions/{session_id}/` [src/scripts/notify-hook/state-io.ts:119-132]().

| File Name | Storage Scope | Primary Purpose |
|-----------|---------------|-----------------|
| `session.json` | Global (Root State) | Canonical session pointer, PID identity, and process lineage metadata [src/hooks/session.ts:72-95]() |
| `{mode}-state.json` | Session or Global | Active mode status, iteration counters, phases, and stop reasons [src/scripts/__tests__/notify-hook-session-scope.test.ts:36-41]() |
| `skill-active-state.json` | Session or Global | Active skill registrations, input locks, and failure diagnostics [src/hooks/__tests__/sunset-routing-contract.test.ts:123-127]() |
| `handoff_artifacts` | Nested Object | Carrier structure containing durable phase evidence (e.g., `deep_interview`, `ralplan`) [src/state/handoff-carrier.ts:15-20]() |
| `hud-state.json` | Session-Scoped | Turn counts, timestamps, and assistant message caches [src/scripts/notify-hook.ts:176-177]() |
| `metrics.json` | Global | Cumulative and session-scoped token usage and quota metrics [src/hooks/session.ts:83-92]() |

Sources: [src/hooks/session.ts:72-95](), [src/state/handoff-carrier.ts:15-20](), [src/scripts/notify-hook/state-io.ts:119-132]()

---

## Session State Structure (`session.json`)

The selected state root maintains a canonical session pointer (`session.json`) managed transactionally via `writeSessionStart()` and validated against process identities [src/hooks/session.ts:4-7]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Launcher["Launcher Process"]
        SessionManager["Session Management Engine"]
    end

    subgraph "CodeEntitySpace"
        WriteStart["writeSessionStart() [src/hooks/session.ts]"]
        SessionStateStruct["SessionState [src/hooks/session.ts:72]"]
        ReadSession["readSessionState() [src/hooks/session.ts]"]
        StaleCheck["isSessionStale() [src/hooks/session.ts]"]
        JsonTarget[".omx/state/session.json"]
    end

    Launcher -->|"initiates"| WriteStart
    WriteStart -->|"populates"| SessionStateStruct
    SessionStateStruct -->|"persists atomically"| JsonTarget
    ReadSession -->|"validates"| JsonTarget
    JsonTarget -->|"checked by"| StaleCheck

    style WriteStart fill:none
    style SessionStateStruct fill:none
    style ReadSession fill:none
    style StaleCheck fill:none
    style JsonTarget fill:none
```

**Figure 1**: Session lifecycle binding `SessionState` to `.omx/state/session.json`.

Sources: [src/hooks/session.ts:72-95](), [src/hooks/__tests__/session.test.ts:65-73]()

### SessionState Interface

The `SessionState` structure captures runtime identity and lineage metadata [src/hooks/session.ts:72-95]():

```typescript
export interface SessionState {
  session_id: string;
  native_session_id?: string;
  previous_native_session_id?: string;
  native_session_switched_at?: string;
  owner_omx_session_id?: string;
  owner_codex_session_id?: string;
  codex_session_id?: string;
  started_at: string;
  cwd: string;
  state_root?: string;
  pid: number;
  platform?: NodeJS.Platform;
  pid_start_ticks?: number;
  pid_cmdline?: string;
  identity_schema_version?: 2;
  process_identity?: ProcessIdentity;
  tmux_session_name?: string;
  tmux_pane_id?: string;
  launch_lineage_token?: string;
}
```

**Identity Validation and Staleness**: Staleness checks inspect live process observations against recorded PID start ticks and command lines to prevent stale state leakage when PIDs are recycled by the host OS [src/hooks/session.ts:51-64]().

Sources: [src/hooks/session.ts:51-95]()

---

## Mode State Files

Mode state files track execution progress for exclusive workflows such as `autopilot`, `ralph`, `team`, and `ultraqa` [src/scripts/__tests__/notify-hook-session-scope.test.ts:36-41](). Mode states are resolved relative to active session scopes [src/scripts/notify-hook/state-io.ts:119-132]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentTurn["Agent Turn Complete Event"]
        WorkflowState["Active Workflow State Machine"]
    end

    subgraph "CodeEntitySpace"
        NotifyHook["notify-hook.ts [src/scripts/notify-hook.ts]"]
        StateIo["resolveScopedStateDir() [src/scripts/notify-hook/state-io.ts:153]"]
        RalphState[".omx/state/sessions/{id}/ralph-state.json"]
        TeamState[".omx/state/sessions/{id}/team-state.json"]
    end

    AgentTurn -->|"triggers"| NotifyHook
    NotifyHook -->|"resolves scope via"| StateIo
    StateIo -->|"reads/updates"| RalphState
    StateIo -->|"reads/updates"| TeamState

    style NotifyHook fill:none
    style StateIo fill:none
    style RalphState fill:none
    style TeamState fill:none
```

**Figure 2**: Session-scoped mode state resolution and incremental updates.

Sources: [src/scripts/notify-hook.ts:1-70](), [src/scripts/notify-hook/state-io.ts:153-158]()

### Session-Scoped Iteration Updates

During agent turns, state updaters increment iteration metrics inside session-scoped directories [src/scripts/__tests__/notify-hook-session-scope.test.ts:62-89](). For `ralph` workflows, active runs automatically expand `max_iterations` when progressing past thresholds without stalling [src/scripts/__tests__/notify-hook-session-scope.test.ts:91-130]().

Sources: [src/scripts/__tests__/notify-hook-session-scope.test.ts:62-130]()

---

## Handoff Carriers (`handoff_artifacts`)

The `handoff_artifacts` carrier transports structured evidence between workflow phases (e.g., passing `deep_interview` or `ralplan` outputs to downstream execution gates) [src/state/handoff-carrier.ts:1-35]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PhaseTransition["Phase Transition Request"]
        CompletionGate["Autopilot Completion Gate"]
    end

    subgraph "CodeEntitySpace"
        AssertCarrier["assertValidHandoffCarrier() [src/state/handoff-carrier.ts:28]"]
        RequirePersisted["requirePersistedHandoffCarrier() [src/state/handoff-carrier.ts:57]"]
        ValidateTransition["validateAutopilotCompletionTransition() [src/autopilot/completion-gate.ts]"]
    end

    PhaseTransition -->|"supplies payload"| AssertCarrier
    AssertCarrier -->|"ensures plain object"| RequirePersisted
    RequirePersisted -->|"feeds evidence"| ValidateTransition

    style AssertCarrier fill:none
    style RequirePersisted fill:none
    style ValidateTransition fill:none
```

### Carrier Invariant Rules

To prevent forged evidence or corrupted state laundering, carriers enforce strict validation rules via `src/state/handoff-carrier.ts` [src/state/handoff-carrier.ts:15-35]():
1. **Absence vs. Null**: `undefined` and explicit `null` represent legitimate absence and trigger permitted advisory paths [src/state/handoff-carrier.ts:15-20]().
2. **Plain Records Only**: Supplied values must be non-array JavaScript objects (`Object.prototype` or `null` prototype) [src/state/handoff-carrier.ts:15-20]().
3. **Fail-Closed on Corruption**: Arrays, strings, numbers, or malformed types are treated as corruption and throw errors rather than silently coercing into empty objects [src/state/handoff-carrier.ts:51-64]().

Sources: [src/state/handoff-carrier.ts:15-90](), [src/state/__tests__/handoff-carrier.test.ts:18-30]()

---

## Skill Active State and Input Locks (`skill-active-state.json`)

The `skill-active-state.json` file records activated skills, active phases, and interaction locks [src/hooks/__tests__/sunset-routing-contract.test.ts:120-130]().

### Sunset Stub Integration

When deprecated or removed skill tokens (e.g., `$ralph`, `$ultrawork`) are invoked, the system resolves them via `src/hooks/sunset-stub.ts` [src/hooks/sunset-stub.ts:15-123](). 
- **Non-Activating Diagnostics**: Sunset tokens record a refusal state (`active: false`) in `skill-active-state.json` instead of creating active workflow projections, returning actionable migration guidance to the operator [src/hooks/__tests__/sunset-routing-contract.test.ts:80-130]().

Sources: [src/hooks/sunset-stub.ts:15-123](), [src/hooks/__tests__/sunset-routing-contract.test.ts:80-130]()

---

## Metrics and HUD State

Operational metadata and telemetry are persisted via session-scoped metrics files:
- **`metrics.json`**: Tracks session turn counts, input/output token usage, and 5-hour quota consumption percentages [src/hooks/session.ts:83-92]().
- **`hud-state.json`**: Maintains real-time display context including `last_turn_at`, `turn_count`, and `last_agent_output` [src/hooks/session.ts:94-101]().

Sources: [src/hooks/session.ts:76-102]()

---

# Page: Notifications and Observability

# Notifications and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/notifications/__tests__/index.test.ts](src/notifications/__tests__/index.test.ts)
- [src/notifications/__tests__/verbosity.test.ts](src/notifications/__tests__/verbosity.test.ts)
- [src/notifications/config.ts](src/notifications/config.ts)
- [src/notifications/index.ts](src/notifications/index.ts)
- [src/notifications/types.ts](src/notifications/types.ts)
- [src/openclaw/index.ts](src/openclaw/index.ts)
- [src/utils/__tests__/dep-versions.test.ts](src/utils/__tests__/dep-versions.test.ts)

</details>



This page provides a high-level overview of the notification and observability subsystem in oh-my-codex. The system handles lifecycle notifications across multiple messaging platforms, integrates with tmux for environment context, and supports external bridges like OpenClaw for bidirectional messaging.

As a parent page, this section introduces core concepts and points to detailed child pages for specific implementations:
- For platform configurations, webhooks, templating, and dispatch logic, see [Notification Dispatcher](#9.1).
- For tmux session/pane detection, capture utilities, and status reporting, see [tmux Detection and Session Status](#9.2).
- For OpenClaw gateway integration, reply listeners, and external messaging, see [OpenClaw and External Integrations](#9.3).

---

## Notification Pipeline Overview

The notification subsystem triggers structured alerts on session lifecycle events such as starts, stops, idle timeouts, and user prompts [src/notifications/types.ts:10-15](). The central entry point `notifyLifecycle` coordinates configuration evaluation, payload enrichment, and multi-platform dispatch [src/notifications/index.ts:206-240]().

```mermaid
graph TB
    subgraph "Event Triggering"
        Event["NotificationEvent<br/>src/notifications/types.ts"] --> Notify["notifyLifecycle()<br/>src/notifications/index.ts"]
    end
    subgraph "Dispatch Plane"
        Notify --> Dispatch["dispatchNotifications()<br/>src/notifications/dispatcher.ts"]
        Dispatch --> Discord["sendDiscord()<br/>src/notifications/dispatcher.ts"]
        Dispatch --> Telegram["sendTelegram()<br/>src/notifications/dispatcher.ts"]
        Dispatch --> OpenClaw["wakeOpenClaw()<br/>src/openclaw/index.ts"]
    end
```
Sources: [src/notifications/index.ts:206-240](), [src/notifications/types.ts:10-15](), [src/notifications/dispatcher.ts:106-291]()

For details on platform configurations, verbosity filtering, and event routing, see [Notification Dispatcher](#9.1).

Sources: [src/notifications/config.ts:123-182](), [src/notifications/types.ts:1-265]()

---

## tmux Detection and Context Enrichment

To provide operational context in alerts, the observability layer interacts directly with `tmux` sessions [src/notifications/tmux.ts:49-55](). It resolves current session names and pane IDs, captures recent output panes, and strips terminal control codes or UI chrome to produce clean notification text [src/notifications/tmux.ts:14-49]().

```mermaid
graph LR
    subgraph "tmux Environment"
        Sess["getCurrentTmuxSession()<br/>src/notifications/tmux.ts"] --> Pane["getCurrentTmuxPaneId()<br/>src/notifications/tmux.ts"]
        Pane --> Cap["captureTmuxPane()<br/>src/notifications/tmux.ts"]
    end
    subgraph "Sanitization"
        Cap --> Sanit["sanitizeTmuxAlertText()<br/>src/notifications/tmux.ts"]
        Sanit --> Tail["parseTmuxTail()<br/>src/notifications/formatter.ts"]
    end
```
Sources: [src/notifications/tmux.ts:14-55](), [src/notifications/formatter.ts:148-148]()

For details on session registry management, liveness checks, and pane tracking, see [tmux Detection and Session Status](#9.2).

Sources: [src/notifications/tmux.ts:1-200](), [src/notifications/session-registry.ts:1-76]()

---

## External Integrations and Reply Routing

External services integrate through the OpenClaw gateway subsystem [src/openclaw/index.ts:76-175](). The system supports webhook command patterns and background pollers (such as the reply listener daemon) that ingest messaging platform responses and route them back into active terminal panes [src/notifications/reply-listener.ts:1-84]().

For details on OpenClaw gateway configuration, command interpolation, and bidirectional messaging flows, see [OpenClaw and External Integrations](#9.3).

Sources: [src/openclaw/index.ts:1-175](), [src/notifications/reply-listener.ts:1-84]()

---

# Page: Notification Dispatcher

# Notification Dispatcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/__tests__/notify-hook-session-idle-dedupe.test.ts](src/hooks/__tests__/notify-hook-session-idle-dedupe.test.ts)
- [src/hud/__tests__/resource-leak-watch.test.ts](src/hud/__tests__/resource-leak-watch.test.ts)
- [src/notifications/__tests__/dispatcher.test.ts](src/notifications/__tests__/dispatcher.test.ts)
- [src/notifications/__tests__/http-client-resource.test.ts](src/notifications/__tests__/http-client-resource.test.ts)
- [src/notifications/__tests__/http-client.test.ts](src/notifications/__tests__/http-client.test.ts)
- [src/notifications/__tests__/idle-cooldown.test.ts](src/notifications/__tests__/idle-cooldown.test.ts)
- [src/notifications/__tests__/index.test.ts](src/notifications/__tests__/index.test.ts)
- [src/notifications/__tests__/notifier.test.ts](src/notifications/__tests__/notifier.test.ts)
- [src/notifications/__tests__/profiles.test.ts](src/notifications/__tests__/profiles.test.ts)
- [src/notifications/__tests__/session-idle-tail-dedupe.test.ts](src/notifications/__tests__/session-idle-tail-dedupe.test.ts)
- [src/notifications/__tests__/verbosity.test.ts](src/notifications/__tests__/verbosity.test.ts)
- [src/notifications/config.ts](src/notifications/config.ts)
- [src/notifications/dispatcher.ts](src/notifications/dispatcher.ts)
- [src/notifications/http-client.ts](src/notifications/http-client.ts)
- [src/notifications/idle-cooldown.ts](src/notifications/idle-cooldown.ts)
- [src/notifications/index.ts](src/notifications/index.ts)
- [src/notifications/notifier.ts](src/notifications/notifier.ts)
- [src/notifications/types.ts](src/notifications/types.ts)
- [src/openclaw/index.ts](src/openclaw/index.ts)
- [src/scripts/notify-hook/process-runner.ts](src/scripts/notify-hook/process-runner.ts)
- [src/sidecar/__tests__/resource-leak-watch.test.ts](src/sidecar/__tests__/resource-leak-watch.test.ts)
- [src/utils/__tests__/dep-versions.test.ts](src/utils/__tests__/dep-versions.test.ts)
- [src/utils/sleep.ts](src/utils/sleep.ts)

</details>



## Purpose and Scope

The Notification Dispatcher is a platform-agnostic notification system that sends event-based alerts to external services (Discord, Slack, Telegram, and custom webhooks). It is invoked at session lifecycle boundaries and by the hook system to deliver real-time updates about agent activity, session state changes, and input requests.

This document covers the dispatcher's architecture, platform integrations, configuration model, and delivery mechanics. For the script that prevents notification storms during rapid agent turns, see the **Turn-Ended Storm Guard** section below.

---

## System Architecture

The notification dispatcher operates as a **reactive, non-blocking layer** that receives structured event payloads and fans them out to multiple configured platforms. It implements a **fire-and-forget** pattern with strict timeouts to prevent blocking the main agent execution loop.

### Code Entity Map: Notification Flow

The following diagram maps high-level concepts to specific code entities within the `src/notifications/` and `src/openclaw/` directories.

```mermaid
graph TB
    subgraph "Event_Source"
        NotifyHook["notifyLifecycle()<br/>src/notifications/index.ts"]
    end
    
    subgraph "Dispatcher_Core"
        DispatchFn["dispatchNotifications()<br/>src/notifications/dispatcher.ts"]
        ConfigResolver["getNotificationConfig()<br/>src/notifications/config.ts"]
        Formatter["formatNotification()<br/>src/notifications/formatter.ts"]
    end
    
    subgraph "Platform_Senders"
        SendDiscord["sendDiscord()<br/>src/notifications/dispatcher.ts"]
        SendTelegram["sendTelegram()<br/>src/notifications/dispatcher.ts"]
        SendSlack["sendSlack()<br/>src/notifications/dispatcher.ts"]
        SendWebhook["sendWebhook()<br/>src/notifications/dispatcher.ts"]
    end
    
    subgraph "External_Integrations"
        Discord["Discord Webhook"]
        Telegram["Telegram Bot API"]
        Slack["Slack Webhook"]
        OpenClaw["wakeOpenClaw()<br/>src/openclaw/index.ts"]
    end
    
    NotifyHook -->|"NotificationEvent"| DispatchFn
    DispatchFn --> ConfigResolver
    DispatchFn --> Formatter
    DispatchFn --> SendDiscord
    DispatchFn --> SendTelegram
    DispatchFn --> SendSlack
    DispatchFn --> SendWebhook
    
    NotifyHook -->|"OpenClawHookEvent"| OpenClaw
    
    SendDiscord --> Discord
    SendTelegram --> Telegram
    SendSlack --> Slack
```

**Sources:** [src/notifications/index.ts:202-236](), [src/notifications/dispatcher.ts:33-39](), [src/openclaw/index.ts:76-100]()

---

## Configuration Model

Notifications are configured primarily via `~/.codex/.omx-config.json` or project-specific `.omx/notifications.json` files. The system supports a hierarchy of platform defaults and event-specific overrides.

### Configuration Structure (`NotificationConfig`)

| Field | Type | Description |
|-------|------|-------------|
| `desktop` | `boolean` | Enable OS-native desktop notifications. [src/notifications/notifier.ts:17]() |
| `discord` | `object` | Webhook URL for Discord channel integration. [src/notifications/notifier.ts:18-20]() |
| `telegram` | `object` | Bot token and Chat ID for Telegram. [src/notifications/notifier.ts:21-24]() |

### Activation Gates
The dispatcher respects several environment variables for immediate activation or override:
- `OMX_OPENCLAW`: Must be set to `1` to enable OpenClaw gateway dispatch. [src/notifications/index.ts:177]()
- `OMX_IDLE_COOLDOWN_SECONDS`: Overrides the default 60s cooldown for idle notifications. [src/notifications/idle-cooldown.ts:41-47]()

**Sources:** [src/notifications/notifier.ts:16-25](), [src/notifications/idle-cooldown.ts:39-65](), [src/notifications/index.ts:172-183]()

---

## Event Types and Routing

The dispatcher recognizes core lifecycle events. Each can be individually formatted or assigned a custom message template.

| Event Type | Code Symbol | Typical Trigger |
|------------|-------------|-----------------|
| **Session Start** | `session-start` | Initial `omx` launch. |
| **Session Stop** | `session-stop` | Agent pauses for turn completion or iteration limit. |
| **Session End** | `session-end` | Final cleanup/exit. |
| **Session Idle** | `session-idle` | Stall detected (no activity). |
| **Ask User** | `ask-user-question` | Agent explicitly requests input. |

**Sources:** [src/notifications/index.ts:161-170](), [src/notifications/types.ts:10-15]()

---

## Content Formatting and Context Capture

Before dispatch, raw data is transformed into human-readable messages by `formatter.ts`.

### tmux Tail Parsing
For session-related notifications, the dispatcher can capture the last few lines of the active tmux pane to provide context. The `parseTmuxTail()` function cleans the output:
- Strips ANSI escape codes using `ANSI_RE`. [src/notifications/formatter.ts:63]()
- Removes UI chrome (spinners like `●`, `⎿`, `✻`, `·`, `◼`) via `SPINNER_LINE_RE`. [src/notifications/formatter.ts:67]()
- Removes box-drawing characters and HUD status lines using `BOX_DRAWING_RE` and `OMX_HUD_RE`. [src/notifications/formatter.ts:69-70]()
- Enforces a Unicode letter/number density check (minimum 15% via `MIN_ALNUM_RATIO`) to filter out low-value lines. [src/notifications/formatter.ts:75-76]()
- Limits output to the most recent 10 blocks or 1200 characters. [src/notifications/formatter.ts:93-103]()

### Platform-Specific Formatting
- **Discord**: Uses Embeds with color mapping (info: 3447003, success: 3066993, etc.). [src/notifications/notifier.ts:149-158]()
- **Telegram**: Uses Markdown-formatted text with `parse_mode: 'Markdown'`. [src/notifications/notifier.ts:176-183]()
- **Desktop**: Formats commands for `osascript` (macOS), `notify-send` (Linux), or PowerShell (Windows). [src/notifications/notifier.ts:92-112]()

**Sources:** [src/notifications/formatter.ts:59-106](), [src/notifications/notifier.ts:87-114](), [src/notifications/notifier.ts:149-158]()

---

## Cooldowns and Deduplication

To prevent notification flooding, the system implements both time-based cooldowns and content-based deduplication.

### Idle Cooldown Logic
The `idle-cooldown.ts` module manages suppression for `session-idle` events.
- **Fingerprinting**: Captures a hash of the current idle state. If the fingerprint matches the previous dispatch, the notification is suppressed. [src/notifications/idle-cooldown.ts:131-155]()
- **State Persistence**: State is stored in `.omx/state/idle-notif-cooldown.json`, scoped to the session ID if available. [src/notifications/idle-cooldown.ts:71-80]()

**Sources:** [src/notifications/idle-cooldown.ts:1-170]()

---

## OpenClaw and Gateway Integration

The system supports a "Gateway" model for extensibility, primarily used via the OpenClaw integration.

### Code Entity Map: OpenClaw Dispatch

```mermaid
graph LR
    subgraph "OMX_Core"
        Wake["wakeOpenClaw()<br/>src/openclaw/index.ts"]
        Interpolate["interpolateInstruction()<br/>src/openclaw/dispatcher.ts"]
    end
    
    subgraph "Gateway_Dispatchers"
        HTTPGate["wakeGateway()<br/>src/openclaw/dispatcher.ts"]
        CmdGate["wakeCommandGateway()<br/>src/openclaw/dispatcher.ts"]
    end
    
    subgraph "Execution"
        HTTP["requestJson(POST)"]
        CLI["child_process.spawnSync"]
    end
    
    Wake --> Interpolate
    Interpolate -->|"HTTP Config"| HTTPGate
    Interpolate -->|"Command Config"| CmdGate
    HTTPGate --> HTTP
    CmdGate --> CLI
```

### Dispatch Behavior
- **Awaiting Delivery**: Callers may await `ask-user-question` delivery to ensure reply routing stays attached, while other lifecycle events are fire-and-forget. [src/openclaw/index.ts:5-6]()
- **Context Whitelisting**: Only specific fields (e.g., `sessionId`, `prompt`, `question`) are passed to gateways to prevent data leakage. [src/openclaw/index.ts:49-63]()

**Sources:** [src/openclaw/index.ts:76-175](), [src/openclaw/dispatcher.ts:28-34](), [src/openclaw/index.ts:49-63]()

---

# Page: tmux Detection and Session Status

# tmux Detection and Session Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/extensibility/sdk/tmux.ts](src/hooks/extensibility/sdk/tmux.ts)
- [src/notifications/__tests__/config.test.ts](src/notifications/__tests__/config.test.ts)
- [src/notifications/__tests__/formatter.test.ts](src/notifications/__tests__/formatter.test.ts)
- [src/notifications/__tests__/reply-config.test.ts](src/notifications/__tests__/reply-config.test.ts)
- [src/notifications/__tests__/reply-listener.test.ts](src/notifications/__tests__/reply-listener.test.ts)
- [src/notifications/__tests__/session-registry.test.ts](src/notifications/__tests__/session-registry.test.ts)
- [src/notifications/__tests__/session-status.test.ts](src/notifications/__tests__/session-status.test.ts)
- [src/notifications/__tests__/tmux-detector.test.ts](src/notifications/__tests__/tmux-detector.test.ts)
- [src/notifications/__tests__/tmux.test.ts](src/notifications/__tests__/tmux.test.ts)
- [src/notifications/formatter.ts](src/notifications/formatter.ts)
- [src/notifications/reply-listener.ts](src/notifications/reply-listener.ts)
- [src/notifications/session-registry.ts](src/notifications/session-registry.ts)
- [src/notifications/session-status.ts](src/notifications/session-status.ts)
- [src/notifications/tmux-detector.ts](src/notifications/tmux-detector.ts)
- [src/notifications/tmux.ts](src/notifications/tmux.ts)

</details>



## Purpose and Scope

This page documents oh-my-codex's tmux detection, session status reporting, and integration system. It provides full technical details on:
1. **tmux Session & Pane Detection**: Identifying the active tmux session name and pane ID through environment variables and process-tree walking [src/notifications/tmux.ts:75-97]().
2. **Pane Capture and Sanitization**: Capturing recent output lines from tmux panes and sanitizing terminal metadata from alerts [src/notifications/tmux.ts:42-49](), [src/notifications/tmux.ts:175-181]().
3. **Session Status Reporting**: Constructing real-time status diagnostics for external platform integration (e.g., Discord status commands) [src/notifications/session-status.ts:44-46]().
4. **Session Registry and Correlation**: Maintaining a secure, locked JSONL registry mapping external message IDs to tmux pane IDs [src/notifications/session-registry.ts:1-10]().
5. **Secure Pane Interaction**: Safe command injection using literal mode and isolated control key deliveries [src/notifications/tmux-detector.ts:89-113]().

---

## Notification Session Detection

### Detection Strategy

The system utilizes a two-phase detection strategy to locate the active tmux session and pane, even when invoked from background hooks or subprocesses that do not inherit `$TMUX` [src/notifications/tmux.ts:75-97]().

**Natural Language to Code Entity Space: Detection Flow**
```mermaid
graph TD
    Entry["Detection Entry Point"]
    CheckEnv["Check process.env.TMUX and TMUX_PANE"]
    FastPath["Fast Path: getCurrentTmuxSession() / getCurrentTmuxPaneId()"]
    CheckFallback["Check shouldUsePidFallback()"]
    SkipFallback["Skip Fallback: Return null"]
    PidWalk["detectTmuxSessionByPid()"]
    TreeWalk["Walk process tree via ps -o ppid= -p"]
    Match["Match PID to tmux list-panes -a -F"]
    ReturnSession["Return session name / pane ID"]
    
    Entry --> CheckEnv
    CheckEnv -->|"TMUX set"| FastPath
    CheckEnv -->|"TMUX unset"| CheckFallback
    CheckFallback -->|"OMX_TMUX_PID_FALLBACK === '1'"| PidWalk
    CheckFallback -->|"else"| SkipFallback
    FastPath --> ReturnSession
    PidWalk --> TreeWalk
    TreeWalk --> Match
    Match --> ReturnSession
    SkipFallback --> ReturnSession
```
Sources: [src/notifications/tmux.ts:75-97](), [src/notifications/tmux.ts:104-153]()

### Core Detection and Sanitization Functions

| Function / Symbol | File Path & Line Range | Role |
| :--- | :--- | :--- |
| `getCurrentTmuxSession()` | [src/notifications/tmux.ts:75-97]() | Resolves session name via `$TMUX` or process tree fallback. |
| `detectTmuxSessionByPid()` | [src/notifications/tmux.ts:104-153]() | Walks process tree using `ps` to find the owning tmux pane PID. |
| `getTeamTmuxSessions(teamName)` | [src/notifications/tmux.ts:158-172]() | Filters active `omx-team-{sanitized}` sessions from `tmux list-sessions`. |
| `sanitizeTmuxAlertText(raw)` | [src/notifications/tmux.ts:42-49]() | Strips metadata-only HUD and branch segments from alert text. |
| `captureTmuxPaneWithLiveness()` | [src/notifications/tmux.ts:183-207]() | Captures pane content and returns liveness metrics. |

Sources: [src/notifications/tmux.ts:42-49](), [src/notifications/tmux.ts:75-97](), [src/notifications/tmux.ts:158-172](), [src/notifications/tmux.ts:183-207]()

---

## Pane Interaction and Injection

### Secure Command Injection

To prevent command injection when injecting text into a tmux pane, `buildSendPaneArgvs` strictly separates literal text delivery from control keys like `C-m` (Enter) [src/notifications/tmux-detector.ts:89-113]().

**Natural Language to Code Entity Space: Injection Security**
```mermaid
graph TD
    Input["Reply Text: '$(whoami)'"]
    Sanitize["sanitizeReplyInput()"]
    StripNewlines["text.replace(/\\r?\\n/g, ' ')"]
    BuildArgv["buildSendPaneArgvs()"]
    
    subgraph "tmux send-keys sequence"
        Literal["send-keys -t %pane -l -- 'safe text'"]
        Enter1["send-keys -t %pane C-m"]
        Enter2["send-keys -t %pane C-m"]
    end
    
    Input --> Sanitize
    Sanitize --> StripNewlines
    StripNewlines --> BuildArgv
    BuildArgv --> Literal
    Literal --> Enter1
    Enter1 --> Enter2
```
Sources: [src/notifications/tmux-detector.ts:89-113](), [src/notifications/tmux-detector.ts:147-173]()

### Implementation Mechanics

* **Literal Mode**: Employs the `-l` flag and `--` parameter separation so tmux never interprets strings as flags or commands [src/notifications/tmux-detector.ts:98-101]().
* **Double Enter Submission**: Codex CLI runs in raw input mode, requiring two isolated `C-m` keypresses sent sequentially [src/notifications/tmux-detector.ts:103-110]().
* **Worker-Specific Submission**: `getSubmitPresses(workerCli)` handles CLI-specific submit counts (Claude=1, Codex/Other=2) [src/notifications/tmux-detector.ts:123-129]().
* **Pane Content Analysis**: `analyzePaneContent(content)` evaluates whether a pane is running Codex, encountering rate limits (`429`), or blocked, computing a confidence score [src/notifications/tmux-detector.ts:46-72]().

Sources: [src/notifications/tmux-detector.ts:46-72](), [src/notifications/tmux-detector.ts:89-113](), [src/notifications/tmux-detector.ts:123-129]()

---

## Session Status Reporting

The session status system handles real-time user inquiries (such as Discord status commands) by aggregating active skill states, run states, and subagent trackers [src/notifications/session-status.ts:44-46]().

### Status Resolution Logic

* **Command Validation**: `isDiscordStatusCommand(input)` verifies if an incoming message is an exact match for the status command [src/notifications/session-status.ts:44-46]().
* **Skill State Inspection**: `readRelevantSkillState` reads active skill state files (`skill-active-state.json`) and run states (`run-state.json`) to confirm whether an active skill (e.g., `ralph`) is actively executing [src/notifications/session-status.ts:84-140]().
* **Subagent Summary**: `readSubagentSessionSummary` extracts active subagent threads and thread limits for compact status reports [src/notifications/session-status.ts:179-186]().
* **Freshness Auditing**: `formatFreshnessLabel` checks timestamp delta against `DISCORD_STATUS_STALE_AFTER_MS` (5 minutes) to flag stale sessions [src/notifications/session-status.ts:159-177]().

Sources: [src/notifications/session-status.ts:44-46](), [src/notifications/session-status.ts:84-140](), [src/notifications/session-status.ts:159-177](), [src/notifications/session-status.ts:179-186]()

---

## Session Registry and Correlation

To map external notification messages to internal tmux panes for reply handling, the system relies on `session-registry.ts` [src/notifications/session-registry.ts:1-10]().

### Storage and Concurrency Model

* **File Format**: Mappings are appended as JSONL entries to `~/.omx/state/reply-session-registry.jsonl` [src/notifications/session-registry.ts:28]() with secure file permissions (`0600`) [src/notifications/session-registry.ts:30]().
* **Exclusive Locking**: `acquireRegistryLock()` uses atomic file creation (`O_CREAT | O_EXCL`) with PID liveness checks and stale lock recovery (`LOCK_STALE_MS`) to prevent race conditions across parallel workers [src/notifications/session-registry.ts:129-181]().
* **Message Lookup**: `lookupByMessageId(platform, messageId)` scans the registry to return the associated `SessionMapping` record containing the `tmuxPaneId` and `tmuxSessionName` [src/notifications/reply-listener.ts:29]().

Sources: [src/notifications/session-registry.ts:1-57](), [src/notifications/session-registry.ts:129-181]()

---

## Reply Listener Daemon Integration

The background reply listener daemon integrates session detection, registry correlation, and tmux injection [src/notifications/reply-listener.ts:1-14]().

### Security and State Management
* **Input Sanitization**: `sanitizeReplyInput` strips control characters, normalizes newlines to spaces, and escapes shell metacharacters (`$(...)`, `${...}`, backticks) [src/notifications/__tests__/reply-listener.test.ts:136-197]().
* **Environment Isolation**: `createMinimalDaemonEnv()` restricts inherited environment variables to a strict allowlist [src/notifications/reply-listener.ts:48-115]().
* **Daemon Persistence**: Maintains execution states and PIDs in `~/.omx/state/reply-listener-state.json` with automatic log rotation [src/notifications/reply-listener.ts:61-147]().

Sources: [src/notifications/reply-listener.ts:48-147](), [src/notifications/__tests__/reply-listener.test.ts:136-197]()

---

# Page: OpenClaw and External Integrations

# OpenClaw and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/discord-integration.md](docs/discord-integration.md)
- [docs/integrations.html](docs/integrations.html)
- [docs/openclaw-integration.de.md](docs/openclaw-integration.de.md)
- [docs/openclaw-integration.es.md](docs/openclaw-integration.es.md)
- [docs/openclaw-integration.fr.md](docs/openclaw-integration.fr.md)
- [docs/openclaw-integration.it.md](docs/openclaw-integration.it.md)
- [docs/openclaw-integration.ja.md](docs/openclaw-integration.ja.md)
- [docs/openclaw-integration.ko.md](docs/openclaw-integration.ko.md)
- [docs/openclaw-integration.md](docs/openclaw-integration.md)
- [docs/openclaw-integration.pt.md](docs/openclaw-integration.pt.md)
- [docs/openclaw-integration.ru.md](docs/openclaw-integration.ru.md)
- [skills/configure-notifications/SKILL.md](skills/configure-notifications/SKILL.md)
- [src/hooks/__tests__/openclaw-setup-contract.test.ts](src/hooks/__tests__/openclaw-setup-contract.test.ts)
- [src/notifications/__tests__/template-engine.test.ts](src/notifications/__tests__/template-engine.test.ts)
- [src/notifications/template-engine.ts](src/notifications/template-engine.ts)
- [src/openclaw/__tests__/dispatcher.test.ts](src/openclaw/__tests__/dispatcher.test.ts)
- [src/openclaw/__tests__/index.test.ts](src/openclaw/__tests__/index.test.ts)
- [src/openclaw/dispatcher.ts](src/openclaw/dispatcher.ts)
- [src/openclaw/types.ts](src/openclaw/types.ts)

</details>



This page documents the **OpenClaw** gateway integration, the **Reply Listener** system, and external messaging hooks. These components enable oh-my-codex (OMX) to communicate with external platforms (Discord, Telegram, Slack) bidirectionally: sending structured notifications via HTTP or CLI commands and listening for remote replies to inject back into active tmux sessions.

## Purpose and Scope

The external integrations layer bridges asynchronous event notifications from OMX sessions with external messaging fabrics and AI-driven command gateways (such as OpenClaw and Clawdbot agents). It covers gateway configuration, security validation, template interpolation, activation gates, and bidirectional reply flows.

Sources: `[docs/openclaw-integration.md:1-10]()`, `[src/openclaw/types.ts:1-19]()`

---

## 1. OpenClaw Gateway Integration and Activation Gates

The OpenClaw system acts as a flexible notification dispatcher mapping internal OMX hook events to external endpoints. It supports two primary gateway types: `http` (webhooks) and `command` (local CLI execution) `[src/openclaw/types.ts:20-47]().`

### Activation Gates and Security
To prevent accidental external exposure or unauthorized local execution, OpenClaw features require explicit environment variable gating:
*   `OMX_OPENCLAW=1`: Enables the core OpenClaw dispatch pipeline `[docs/openclaw-integration.md:15-15]()`.
*   `OMX_OPENCLAW_COMMAND=1`: Specifically gates the execution of local shell commands via the `command` gateway `[docs/openclaw-integration.md:18-18](), [src/openclaw/dispatcher.ts:191-193]()`.
*   `OMX_OPENCLAW_COMMAND_TIMEOUT_MS`: Global override for command timeouts (clamped between `100`ms and `300000`ms, defaulting to `5000`ms) `[docs/openclaw-integration.md:20-22](), [src/openclaw/dispatcher.ts:32-37]()`.

### Supported Hook Events
OpenClaw listens for standard session lifecycle events defined in `OpenClawHookEvent` `[src/openclaw/types.ts:13-18]()`:
*   `session-start`: Triggered when a new OMX session begins `[src/openclaw/types.ts:14-14]()`.
*   `session-end`: Triggered on successful task completion `[src/openclaw/types.ts:15-15]()`.
*   `session-idle`: Triggered when the agent is waiting for input or stalled `[src/openclaw/types.ts:16-16]()`.
*   `ask-user-question`: Triggered when the agent explicitly requests user feedback `[src/openclaw/types.ts:17-17]()`.
*   `stop`: Triggered when a session is manually interrupted `[src/openclaw/types.ts:18-18]()`.

### Command Dispatcher Data Flow

Title: OpenClaw Dispatcher Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserPrompt["User Prompt/Instruction"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        HookEvent["OpenClawHookEvent (src/openclaw/types.ts)"]
        Config["OpenClawConfig (.omx-config.json)"]
        Dispatcher["wakeGateway / wakeCommandGateway (src/openclaw/dispatcher.ts)"]
        
        subgraph "Gateways"
            HTTP["wakeGateway (src/openclaw/dispatcher.ts)"]
            CMD["wakeCommandGateway (src/openclaw/dispatcher.ts)"]
        end
    end

    UserPrompt --> HookEvent
    HookEvent --> Dispatcher
    Config --> Dispatcher
    Dispatcher -- "interpolateInstruction()" --> Dispatcher
    Dispatcher -- "OMX_OPENCLAW=1" --> HTTP
    Dispatcher -- "OMX_OPENCLAW_COMMAND=1" --> CMD
    CMD -- "shellEscapeArg()" --> Shell["Local Shell / CLI"]
```
Sources: `[src/openclaw/dispatcher.ts:85-136]()`, `[src/openclaw/types.ts:13-70]()`, `[docs/openclaw-integration.md:14-23]()`

---

## 2. Instruction Template Interpolation and Variables

The template engine processes instruction templates using `interpolateInstruction`, replacing placeholder variables with current session and reply context `[src/openclaw/dispatcher.ts:85-92]()`.

### Supported Template Variables
*   `{{projectName}}`: Basename of project directory `[src/openclaw/dispatcher.ts:70-70]()`.
*   `{{projectPath}}`: Full project directory path `[src/openclaw/dispatcher.ts:71-71]()`.
*   `{{sessionId}}`: Unique session identifier `[src/openclaw/dispatcher.ts:72-72]()`.
*   `{{prompt}}`: Prompt text `[src/openclaw/dispatcher.ts:73-73]()`.
*   `{{contextSummary}}`: Context summary for session-end events `[src/openclaw/dispatcher.ts:74-74]()`.
*   `{{question}}`: Question text for ask-user-question events `[src/openclaw/dispatcher.ts:75-75]()`.
*   `{{timestamp}}`: ISO timestamp `[src/openclaw/dispatcher.ts:76-76]()`.
*   `{{event}}`: Hook event name `[src/openclaw/dispatcher.ts:77-77]()`.
*   `{{instruction}}`: Interpolated instruction text `[src/openclaw/dispatcher.ts:78-78]()`.
*   `{{replyChannel}}`, `{{replyTarget}}`, `{{replyThread}}`: Reply context variables derived from environment variables (`OPENCLAW_REPLY_*`) `[src/openclaw/dispatcher.ts:79-81]()`.

Unresolved variables are safely replaced with empty strings `[src/openclaw/dispatcher.ts:83-91]()`.

Sources: `[src/openclaw/dispatcher.ts:67-92]()`, `[src/notifications/template-engine.ts:13-28]()`

---

## 3. External Reply Listener and Bidirectional Messaging

The reply listener subsystem polls external messaging fabrics (Discord and Telegram) for replies to active notification threads, translating remote user responses into shell inputs for running tmux sessions.

### Security and Sanitization
To prevent command injection and unauthorized access, the reply listener enforces strict validation:
1.  **Authorization**: Restricts injection triggers to authorized user IDs (`OMX_REPLY_DISCORD_USER_IDS`) `[skills/configure-notifications/SKILL.md:91-91](), [docs/discord-integration.md:111-112]()`.
2.  **Input Sanitization**: Control characters and shell substitution sequences are stripped or escaped.
3.  **Pane Verification**: Before writing input, target tmux panes are verified for active session presence `[src/notifications/tmux.ts:75-97]()`.

### Bidirectional Messaging Flow

Title: Reply Listener Injection Flow
```mermaid
sequenceDiagram
    participant External as "Discord/Telegram API"
    participant Daemon as "pollDiscordOnce (src/notifications/reply-listener.ts)"
    participant Registry as "lookupByMessageId (src/notifications/session-registry.ts)"
    participant Tmux as "captureTmuxPane (src/notifications/tmux.ts)"
    participant Session as "Active Codex CLI Pane"

    External->>Daemon: "Poll for new messages/replies"
    Daemon->>Registry: "lookupByMessageId(reply_to_id)"
    Registry-->>Daemon: "Return SessionMapping { tmuxPaneId, sessionId }"
    Daemon->>Daemon: "sanitizeReplyInput(text)"
    Daemon->>Tmux: "capturePaneContent(paneId)"
    Tmux-->>Daemon: "Current Pane Text"
    Note over Daemon, Tmux: "Verify session activity"
    Daemon->>Tmux: "sendToPane(paneId, text)"
    Tmux->>Session: "tmux send-keys -t paneId -l -- text"
    Tmux->>Session: "tmux send-keys -t paneId C-m"
```
Sources: `[docs/discord-integration.md:105-134]`, `[skills/configure-notifications/SKILL.md:91-92]()`

---

## 4. Configuration Schema and Clawdbot Agent Workflow

Configurations are housed in `.omx-config.json` under `notifications.openclaw` `[src/openclaw/types.ts:62-70]()`. If both explicit OpenClaw configuration and generic aliases (`custom_webhook_command`, `custom_cli_command`) are present, explicit OpenClaw configuration takes precedence with a warning `[docs/openclaw-integration.md:125-133]()`.

### Production Clawdbot Agent Workflow
For advanced integrations, OMX can route notification events through a `clawdbot agent` CLI invocation delivered to Discord `[skills/configure-notifications/SKILL.md:63-68]()`:
*   **Timeout**: Configured to `120000` ms (2 minutes) to permit agent reasoning loops `[skills/configure-notifications/SKILL.md:67-67]()`.
*   **Non-Blocking Execution**: Appends `|| true` to prevent gateway failures from blocking session termination `[skills/configure-notifications/SKILL.md:64-67]()`.
*   **Audit Logging**: Appends structured JSONL logs via `>> /tmp/omx-openclaw-agent.jsonl` `[skills/configure-notifications/SKILL.md:64-67]()`.

Sources: `[docs/openclaw-integration.md:51-109]`, `[skills/configure-notifications/SKILL.md:62-82]()`

---

## 5. Tmux Interaction and Sanitization Utilities

Low-level terminal inspection is handled by terminal utility functions in `src/notifications/tmux.ts`.

### Session Detection Logic

Title: Tmux Session Detection Logic
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserAction["User types in terminal"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        TMUX_ENV["$TMUX / $TMUX_PANE (process.env)"]
        GetSession["getCurrentTmuxSession (src/notifications/tmux.ts)"]
        Capture["captureTmuxPane (src/notifications/tmux.ts)"]
        Sanitize["sanitizeTmuxAlertText (src/notifications/tmux.ts)"]
    end

    UserAction --> TMUX_ENV
    TMUX_ENV --> GetSession
    GetSession --> Capture
    Capture --> Sanitize
```
Sources: `[src/notifications/tmux.ts:42-97]()`, `[src/notifications/tmux.ts:179-191]()`

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [RELEASE_BODY.md](RELEASE_BODY.md)
- [docs/qa/release-readiness-0.16.1.md](docs/qa/release-readiness-0.16.1.md)
- [docs/release-notes-0.16.1.md](docs/release-notes-0.16.1.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/oh-my-codex/.codex-plugin/plugin.json](plugins/oh-my-codex/.codex-plugin/plugin.json)

</details>



**Purpose**: This page documents the supporting infrastructure of oh-my-codex: configuration generation, model resolution and credentials, native Rust components, the autoresearch system, HUD observability, the wiki knowledge base, interactive questions, the adapt layer and sidecar, the VS Code extension, and development/CI/release infrastructure. These systems provide the foundation for setup automation, execution sandboxing, model orchestration, and multi-interface integration.

For detailed coverage of specific systems, see:
- [Configuration Generator](#10.1) — `config.toml` merging, MCP server registration, feature flags, TOML utilities, and backup system.
- [Model Resolution and Credentials](#10.2) — Model selection hierarchy, reasoning effort allocation, `CODEX_HOME` resolution, `.omx-config.json`, and auth storage/rotation/hotswap.
- [Native Rust Components](#10.3) — `omx-explore`, `omx-sparkshell`, `omx-runtime`, `omx-api`, `omx-mux`, native asset packaging, and hybrid build pipeline.
- [Autoresearch System](#10.4) — `omx autoresearch` command, mission contracts, guided intake, iteration ledger, evaluator pipeline, worktree isolation, and eval suites.
- [HUD (Heads-Up Display)](#10.5) — `omx hud` command, render pipeline, state aggregation, presets, tmux split/reconcile management, and watch owner.
- [Wiki Knowledge Base](#10.6) — Local markdown wiki: ingest/query/lint/lifecycle operations, MCP server integration, storage model, and session hooks.
- [Interactive Question and Coordinator Bridge](#10.7) — Question subsystem: renderer, UI, state, policy, deep-interview question flow, and coordinator bridge for autopilot waits.
- [Adapt Layer and Sidecar](#10.8) — `src/adapt` provider adapters (hermes, openclaw), registry contracts, and sidecar collector/render/tmux surface.
- [VS Code Extension](#10.9) — `packages/vscode-extension`: chat protocol, chat store/view, session manager, transcript, workspace status, and bridge.
- [Development, CI and Release](#10.10) — Test infrastructure, compat fixtures, verification gates, coverage reports, GitHub workflows, and release readiness.

---

## Configuration Generator

The configuration generator merges oh-my-codex settings into the user's existing `~/.codex/config.toml` while preserving user customizations. It handles MCP server registration for first-party services and feature flags.

For details, see [Configuration Generator](#10.1).

**Sources**: [package.json:21-22](), [plugins/oh-my-codex/.codex-plugin/plugin.json:21-30]()

---

## Model Resolution and Credentials

The model resolution system determines which model to use based on mode, environment overrides, and configuration hierarchy. It manages reasoning effort allocation for frontier models, resolves `CODEX_HOME`, and handles secure credential storage and rotation.

For details, see [Model Resolution and Credentials](#10.2).

**Sources**: [src/cli/explore.ts:11-52](), [src/config/models.js:11-18]()

---

## Native Rust Components

OMX utilizes native Rust binaries for performance-critical and security-sensitive tasks across workspace crates, providing sandboxed exploration (`omx-explore`), summarization (`omx-sparkshell`), and core runtime utilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["'Run a sandboxed command safely'"]
    end

    subgraph "Code Entity Space"
        ExploreCmd["src/cli/explore.ts: exploreCommand()"]
        Harness["crates/omx-explore/src/main.rs: ALLOWED_DIRECT_COMMANDS"]
        NativeAsset["src/cli/native-assets.ts: hydrateNativeBinary()"]
    end

    UserAction --> ExploreCmd
    ExploreCmd --> Harness
    ExploreCmd -.-> NativeAsset
```
**Native Execution and Sandbox Flow**
Sources: [src/cli/explore.ts:96](), [crates/omx-explore/src/main.rs:41-43](), [src/cli/native-assets.ts:21-26]()

For details, see [Native Rust Components](#10.3).

---

## Autoresearch System

The autoresearch system provides a supervisor for autonomous research missions. It handles mission contract intake, iteration management, and isolated execution in dedicated git worktrees.

For details, see [Autoresearch System](#10.4).

**Sources**: [CHANGELOG.md:9-10]()

---

## HUD (Heads-Up Display)

The HUD provides real-time observability into the OMX runtime, aggregating state from session files and rendering status to a tmux pane with automated split and reconciliation management.

For details, see [HUD (Heads-Up Display)](#10.5).

**Sources**: [CHANGELOG.md:66-72]()

---

## Wiki Knowledge Base

OMX includes a local markdown-based wiki system that compounds project knowledge across sessions, providing RAG-style context injection and mismatch detection during agent exploration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserView["'Search project docs for setup steps'"]
    end

    subgraph "Code Entity Space"
        ExploreWiki["src/cli/explore.ts: buildExplorePromptWithWikiContext()"]
        WikiQuery["src/cli/explore.ts: queryWiki()"]
        WikiStorage["src/cli/explore.test.ts: writePage()"]
    end

    UserView --> ExploreWiki
    ExploreWiki --> WikiQuery
    WikiQuery -.-> WikiStorage
```
**Wiki Context Retrieval and Storage**
Sources: [src/cli/explore.ts:96](), [src/cli/explore.test.ts:27]()

For details, see [Wiki Knowledge Base](#10.6).

---

## Interactive Question and Coordinator Bridge

The question subsystem manages interactive UI prompts, rendering policies, deep-interview question flows, and the coordinator bridge utilized during autopilot waits.

For details, see [Interactive Question and Coordinator Bridge](#10.7).

**Sources**: [package.json:1-9]()

---

## Adapt Layer and Sidecar

The adapt layer (`src/adapt`) provides provider adapters (such as Hermes and OpenClaw) along with registry contracts and a sidecar telemetry/render/tmux surface.

For details, see [Adapt Layer and Sidecar](#10.8).

**Sources**: [package.json:1-9]()

---

## VS Code Extension

Located in `packages/vscode-extension`, the VS Code extension provides a chat protocol, session manager, transcript storage, workspace status views, and bridge connectors for editor integration.

For details, see [VS Code Extension](#10.9).

**Sources**: [package.json:1-9]()

---

## Development, CI and Release

The codebase is supported by test infrastructure, compatibility fixtures, verification gates, c8 coverage reporting, and GitHub workflows ensuring release readiness and multi-platform validation.

For details, see [Development, CI and Release](#10.10).

**Sources**: [package.json:25-60](), [docs/qa/release-readiness-0.16.1.md:34-43]()

---

# Page: Configuration Generator

# Configuration Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/oh-my-codex/skills/omx-setup/SKILL.md](plugins/oh-my-codex/skills/omx-setup/SKILL.md)
- [skills/omx-setup/SKILL.md](skills/omx-setup/SKILL.md)
- [src/auth/__tests__/config-sessions.test.ts](src/auth/__tests__/config-sessions.test.ts)
- [src/auth/__tests__/hotswap.test.ts](src/auth/__tests__/hotswap.test.ts)
- [src/auth/__tests__/redact.test.ts](src/auth/__tests__/redact.test.ts)
- [src/auth/hotswap.ts](src/auth/hotswap.ts)
- [src/auth/redact.ts](src/auth/redact.ts)
- [src/auth/sessions.ts](src/auth/sessions.ts)
- [src/cli/__tests__/doctor-warning-copy.test.ts](src/cli/__tests__/doctor-warning-copy.test.ts)
- [src/cli/__tests__/setup-install-mode.test.ts](src/cli/__tests__/setup-install-mode.test.ts)
- [src/cli/__tests__/setup-refresh.test.ts](src/cli/__tests__/setup-refresh.test.ts)
- [src/cli/__tests__/setup-scope.test.ts](src/cli/__tests__/setup-scope.test.ts)
- [src/cli/__tests__/uninstall.test.ts](src/cli/__tests__/uninstall.test.ts)
- [src/cli/doctor.ts](src/cli/doctor.ts)
- [src/cli/setup.ts](src/cli/setup.ts)
- [src/cli/uninstall.ts](src/cli/uninstall.ts)
- [src/config/__tests__/generator-idempotent.test.ts](src/config/__tests__/generator-idempotent.test.ts)
- [src/config/__tests__/generator-notify.test.ts](src/config/__tests__/generator-notify.test.ts)
- [src/config/__tests__/mcp-registry.test.ts](src/config/__tests__/mcp-registry.test.ts)
- [src/config/generator.ts](src/config/generator.ts)
- [src/config/mcp-registry.ts](src/config/mcp-registry.ts)
- [src/utils/__tests__/toml.test.ts](src/utils/__tests__/toml.test.ts)
- [src/utils/toml-source.ts](src/utils/toml-source.ts)
- [src/utils/toml.ts](src/utils/toml.ts)

</details>



## Purpose and Scope

The Configuration Generator is responsible for creating and maintaining the `config.toml` file used by the Codex CLI. It implements a safe merging algorithm that adds oh-my-codex (OMX) configuration blocks, feature flags, and MCP server registrations while preserving existing user settings. The generator handles TOML structure constraints, path escaping for cross-platform compatibility, and automatic model/context window seeding for new installations.

The generator is primarily invoked during setup operations in `src/cli/setup.ts` [src/cli/setup.ts:34-46]() and supports both `user` (`~/.codex/config.toml`) and `project` (`./.codex/config.toml`) scopes [src/cli/setup.ts:185-192](). It works alongside uninstallation handlers in `src/cli/uninstall.ts` [src/cli/uninstall.ts:25-34]() to clean up managed blocks.

Sources: [src/cli/setup.ts:34-46](), [src/cli/setup.ts:185-192](), [src/config/generator.ts:1-11](), [src/cli/uninstall.ts:25-34]()

---

## TOML Structure Requirements

The generator must respect TOML's structural constraint: **all bare key-value pairs at the root table must appear before any `[table]` header**. This constraint shapes the entire generation strategy implemented in `src/config/generator.ts` [src/config/generator.ts:5-11]().

### Valid TOML Structure

```toml
# Top-level keys (root table)
notify = ["node", "/path/to/notify-hook.js"]
model_reasoning_effort = "medium"

# Table sections (must come after top-level keys)
[features]
multi_agent = true

[mcp_servers.omx_state]
command = "node"
```

### Invalid TOML Structure

```toml
[features]
multi_agent = true

# ERROR: top-level key after [table] header
notify = ["node", "/path/to/notify-hook.js"]  
```

The generator enforces this ordering by splitting its output into specific segments: top-level keys, feature flags, and table sections [src/config/generator.ts:7-11]().

Sources: [src/config/generator.ts:1-11]()

---

## Configuration Generation Process

The `buildMergedConfig` function implements a multi-phase generation strategy that safely merges OMX configuration into existing `config.toml` files [src/config/generator.ts:45-73]().

### Configuration Assembly Flow

The diagram below maps natural language intents regarding configuration generation to the concrete code entities in `src/config/generator.ts` and `src/cli/setup.ts`.

Title: "Configuration Generation Natural Language to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
    NL1["Merge OMX config without losing user edits"]
    NL2["Strip stale OMX root keys and sections"]
    NL3["Inject feature flags and developer instructions"]
    end

    subgraph "Code Entity Space"
    CE1["buildMergedConfig(existingConfig, pkgRoot, options)"]
    CE2["stripOmxTopLevelKeys(config)"]
    CE3["stripExistingOmxBlocks(config)"]
    CE4["upsertFeatureFlags(config)"]
    CE5["getOmxTopLevelLines(...)"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE1 --> CE3
    CE2 --> CE4
    CE3 --> CE5
```
Sources: [src/config/generator.ts:45-73](), [src/cli/setup.ts:59-82]()

### Configuration Pipeline Architecture

Title: "Configuration Pipeline Execution Flow"
```mermaid
graph TB
    Start["buildMergedConfig(existingConfig, pkgRoot)"]
    
    StripTop["stripOmxTopLevelKeys(config)<br/>Remove managed root keys"]
    
    StripBlocks["stripExistingOmxBlocks(config)<br/>Remove old [mcp_servers] blocks"]
    
    UpsertFeat["upsertFeatureFlags(config)<br/>Set feature flags"]
    
    GenTop["getOmxTopLevelLines(...)<br/>Create notify & instructions"]
    
    GenTables["getOmxTablesBlock(...)<br/>Create MCP & TUI tables"]
    
    Final["Join: [TopLevel] + [Remainder] + [Tables]"]
    
    Start --> StripTop
    StripTop --> StripBlocks
    StripBlocks --> UpsertFeat
    UpsertFeat --> GenTop
    GenTop --> GenTables
    GenTables --> Final
```
Sources: [src/config/generator.ts:45-73](), [src/config/generator.ts:87-92]()

### Function Signature

```typescript
export function buildMergedConfig(
  existingConfig: string,
  pkgRoot: string,
  options: MergeOptions = {},
): string
```

The function takes the existing `config.toml` content, the package root (to resolve script paths), and options like `modelOverride` or `statusLinePreset` [src/config/generator.ts:45-73](). It returns the final merged TOML string [src/config/generator.ts:45-73]().

Sources: [src/config/generator.ts:45-73]()

---

## Component Operations

### Top-Level Keys Management

OMX manages specific keys that must live at the TOML root. These are defined in `OMX_TOP_LEVEL_KEYS` [src/config/generator.ts:88-92]().

| Key | Type | Purpose |
|-----|------|---------|
| `notify` | Array | Path to notification dispatcher hooks [src/config/generator.ts:89-89]() |
| `model_reasoning_effort` | String | Default reasoning tier (default: "medium") [src/config/generator.ts:90-90]() |
| `developer_instructions` | String | System prompt regarding OMX orchestration via `OMX_DEVELOPER_INSTRUCTIONS` [src/config/generator.ts:91-91](), [src/config/generator.ts:103-105]() |

#### Model and Context Seeding

For fresh configurations, the generator applies defaults such as `DEFAULT_SETUP_MODEL` and behavioral guidance [src/config/generator.ts:94-101]().

Sources: [src/config/generator.ts:88-105]()

---

### Feature Flag and Hook Registration

The generator ensures that the Codex CLI has the necessary features enabled, integrating with `codex-feature-flags.ts` [src/config/codex-feature-flags.ts:1-28]().

Title: "Feature Flag and Hook Registration Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
    NL1["Enable Codex hooks support"]
    NL2["Enable goal workflows"]
    NL3["Enable plugin-scoped hooks"]
    end

    subgraph "Code Entity Space"
    CE1["hooks = true"]
    CE2["goals = true"]
    CE3["plugin_hooks = true"]
    FN1["upsertPluginModeRuntimeFeatureFlags()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> FN1
    CE2 --> FN1
    CE3 --> FN1
```
Sources: [src/config/generator.ts:72-72](), [src/config/codex-feature-flags.ts:1-28]()

---

### MCP Server Registration

OMX registers first-party MCP servers to provide state, memory, and code intelligence. These are handled via `omx-first-party-mcp.ts` and integrated in `src/config/generator.ts` [src/config/generator.ts:30-32]().

| Server Identifier | Purpose |
|-------------------|---------|
| `omx_state` | Session and mode state persistence [src/config/generator.ts:30-32]() |
| `omx_memory` | Project-level memory and notepad [src/config/generator.ts:30-32]() |
| `omx_code_intel` | Language server and AST tools [src/config/generator.ts:30-32]() |
| `omx_trace` | Execution timeline and tracing [src/config/generator.ts:30-32]() |
| `omx_wiki` | Project knowledge base management [src/config/generator.ts:30-32]() |

Sources: [src/config/generator.ts:30-32](), [src/config/omx-first-party-mcp.ts:1-30]()

---

### Backup and Idempotency

The generator is designed to be fully idempotent:
1. **Markers**: OMX sections are wrapped in clear comment boundaries (`# oh-my-codex (OMX) Configuration` and `# End oh-my-codex`) [src/config/__tests__/generator-idempotent.test.ts:77-86]().
2. **Stripping**: The `stripExistingOmxBlocks` function removes any content between these markers before re-inserting the latest configuration [src/config/generator.ts:19-25]().
3. **Backup Integration**: `omx setup` and `omx uninstall` back up modified configuration files into structured backup directories prior to writing changes [src/cli/__tests__/setup-refresh.test.ts:125-125]().

Sources: [src/config/__tests__/generator-idempotent.test.ts:77-86](), [src/config/generator.ts:19-25](), [src/cli/__tests__/setup-refresh.test.ts:125-125]()

---

# Page: Model Resolution and Credentials

# Model Resolution and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/omx-config-schema-routing.md](docs/reference/omx-config-schema-routing.md)
- [docs/shared/agent-tiers.md](docs/shared/agent-tiers.md)
- [src/agents/__tests__/definitions.test.ts](src/agents/__tests__/definitions.test.ts)
- [src/agents/__tests__/native-config.test.ts](src/agents/__tests__/native-config.test.ts)
- [src/agents/definitions.ts](src/agents/definitions.ts)
- [src/agents/native-config.ts](src/agents/native-config.ts)
- [src/auth/__tests__/config-sessions.test.ts](src/auth/__tests__/config-sessions.test.ts)
- [src/auth/__tests__/hotswap.test.ts](src/auth/__tests__/hotswap.test.ts)
- [src/auth/__tests__/quota-rotation.test.ts](src/auth/__tests__/quota-rotation.test.ts)
- [src/auth/__tests__/redact.test.ts](src/auth/__tests__/redact.test.ts)
- [src/auth/__tests__/storage.test.ts](src/auth/__tests__/storage.test.ts)
- [src/auth/config.ts](src/auth/config.ts)
- [src/auth/hotswap.ts](src/auth/hotswap.ts)
- [src/auth/index.ts](src/auth/index.ts)
- [src/auth/paths.ts](src/auth/paths.ts)
- [src/auth/quota-detector.ts](src/auth/quota-detector.ts)
- [src/auth/redact.ts](src/auth/redact.ts)
- [src/auth/rotation.ts](src/auth/rotation.ts)
- [src/auth/sessions.ts](src/auth/sessions.ts)
- [src/auth/storage.ts](src/auth/storage.ts)
- [src/autopilot/__tests__/planner-routing.test.ts](src/autopilot/__tests__/planner-routing.test.ts)
- [src/autopilot/planner-routing.ts](src/autopilot/planner-routing.ts)
- [src/cli/__tests__/doctor-spark-routing.test.ts](src/cli/__tests__/doctor-spark-routing.test.ts)
- [src/config/__tests__/models.test.ts](src/config/__tests__/models.test.ts)
- [src/config/models.ts](src/config/models.ts)
- [src/team/__tests__/model-contract.test.ts](src/team/__tests__/model-contract.test.ts)
- [src/team/model-contract.ts](src/team/model-contract.ts)
- [src/utils/__tests__/agents-model-table.test.ts](src/utils/__tests__/agents-model-table.test.ts)
- [src/utils/__tests__/platform-command.test.ts](src/utils/__tests__/platform-command.test.ts)
- [src/utils/__tests__/toml.test.ts](src/utils/__tests__/toml.test.ts)
- [src/utils/agents-model-table.ts](src/utils/agents-model-table.ts)
- [src/utils/platform-command.ts](src/utils/platform-command.ts)
- [src/utils/toml-source.ts](src/utils/toml-source.ts)
- [src/utils/toml.ts](src/utils/toml.ts)

</details>



Model Resolution and Credentials defines how `oh-my-codex` resolves configuration directories (`CODEX_HOME`), selects models across different execution contexts (including the `gpt-6-astra` and `gpt-6-sol` model classes) [src/config/models.ts:113-118](), allocates reasoning effort (`CANONICAL_REASONING_EFFORTS`) [src/config/models.ts:42-43](), inherits team worker launch arguments (`resolveTeamWorkerLaunchArgs`) [src/team/model-contract.ts:64-70](), generates native agent TOML configurations (`generateAgentToml`) [src/agents/native-config.ts:13-15](), and manages authentication storage, rotation, hotswap, and secret redaction (`redactAuthSecrets`) [src/auth/redact.ts:13-27]().

---

## CODEX_HOME and Setup Scope Resolution

The system resolves `CODEX_HOME` to determine where to read configuration files, prompts, and skills. This resolution is fundamental as it determines whether OMX operates in **User Scope** or **Project Scope**.

### Resolution Flow

```mermaid
flowchart TD
    Start["resolveCodexHomeForLaunch"] --> CheckPref["readPersistedSetupScope"]
    CheckPref --> CheckScope{"scope === 'project'?"}
    CheckScope -->|Yes| ProjectPaths["resolveProjectLocalCodexHomeForLaunch"]
    CheckScope -->|No| UserPaths["resolveCodexHomeForLaunch"]
```

**Precedence:**
1. **Explicit `CODEX_HOME` environment variable**: Highest priority [src/utils/paths.ts:14-16]().
2. **Persisted Setup Scope**: Read from `.omx/setup-scope.json` via `readPersistedSetupScope()` [src/cli/codex-home.ts:31-41](). If `scope` is `"project"`, `CODEX_HOME` is resolved to the current directory's `.codex/` folder [src/cli/codex-home.ts:66]().
3. **Default User Scope**: Defaults to `~/.codex/` [src/utils/paths.ts:14-16]().

Sources: [src/utils/paths.ts:1-16](), [src/cli/codex-home.ts:31-66](), [src/config/models.ts:28-32]()

---

## .omx-config.json and Model Selection Hierarchy

The system supports an optional `.omx-config.json` file located in `CODEX_HOME` [src/config/models.ts:78-88](). This file allows users to override environment variables, define mode-specific models, and customize per-agent reasoning effort without modifying the main `config.toml`.

### Precedence Hierarchy for Main Model
1. **Mode-specific key** (e.g., `"team"`) in `.omx-config.json` `models` block [src/config/models.ts:13-16]().
2. **"default" key** in `.omx-config.json` `models` block [src/config/models.ts:13-16]().
3. **`OMX_DEFAULT_FRONTIER_MODEL`** environment variable [src/config/models.ts:72-72]().
4. **`DEFAULT_FRONTIER_MODEL`** (hardcoded fallback: `gpt-6-astra`) [src/config/models.ts:113-113]().

### Configuration Schema
The `OmxConfigFile` interface defines the structure for these overrides:
- `env`: Key-value pairs of environment variables to inject [src/config/models.ts:37-40]().
- `models`: Mapping of modes to model names [src/config/models.ts:33-35]().
- `agentReasoning`: Per-agent role reasoning effort overrides [src/config/models.ts:60-60]().
- `agentModels`: Per-agent model overrides [src/config/models.ts:61-61]().

Sources: [src/config/models.ts:33-64](), [src/config/models.ts:78-118]()

---

## Reasoning Effort Allocation

OMX dynamically allocates reasoning effort (e.g., `low`, `medium`, `high`, `xhigh`) based on the agent's role definition in `AGENT_DEFINITIONS` [src/agents/definitions.ts:52-52](). This allows the system to optimize for cost and latency on simple tasks while utilizing maximum intelligence for complex orchestration.

### Default Agent Role Mapping

| Agent Type | Default Reasoning Effort | Default Model Lane |
|:---|:---|:---|
| `explore` | `low` [src/agents/definitions.ts:57-57]() | `DEFAULT_SPARK_MODEL` [src/config/models.ts:115-115]() |
| `executor` | `medium` [src/agents/definitions.ts:33-33]() | `DEFAULT_FRONTIER_MODEL` [src/config/models.ts:113-113]() |
| `architect` | `xhigh` [src/agents/definitions.ts:88-88]() | `DEFAULT_FRONTIER_MODEL` [src/config/models.ts:113-113]() |

### Reasoning and Model Resolution Flow

```mermaid
flowchart TD
    subgraph "model-contract.ts"
        Resolve["resolveAgentReasoningEffort"]
        CheckOverride["getAgentReasoningOverride"]
        Fallback["AGENT_DEFINITIONS"]
    end

    subgraph "models.ts"
        ReadJSON["readOmxConfigFile"]
        Extract["readAgentReasoningOverrides"]
    end

    Resolve --> CheckOverride
    CheckOverride --> ReadJSON
    ReadJSON --> Extract
    Extract -- "If found" --> Resolve
    Extract -- "Not found" --> Fallback
```

Sources: [src/team/model-contract.ts:1-11](), [src/config/models.ts:149-155](), [src/agents/definitions.ts:52-95]()

---

## Team Worker Launch Argument Resolution

Team worker model resolution follows a strict precedence hierarchy that merges explicit environment overrides, inherited leader flags, and fallback defaults to produce a single canonical `--model` flag via `resolveTeamWorkerLaunchArgs` [src/team/model-contract.ts:146-154]().

### Argument Precedence Hierarchy

| Priority | Source | Description |
|:---|:---|:---|
| **1 (High)** | **Env/Explicit Model** | `--model` flag found in the worker's specific `existingRaw` configuration [src/team/model-contract.ts:146-154](). |
| **2** | **Inherited Model** | The `--model` used by the team leader, passed down via `inheritedArgs` [src/team/model-contract.ts:156-165](). |
| **3 (Low)** | **Fallback Model** | Role-based default (e.g., Spark model for low-complexity agents) [src/team/model-contract.ts:177-186](). |

### Launch Logic Implementation
The function `resolveTeamWorkerLaunchArgs` handles the logic of stripping duplicate or orphan `--model` flags and ensuring only the highest-priority selection is emitted [src/team/model-contract.ts:146-217]().

Sources: [src/team/model-contract.ts:146-217](), [src/team/__tests__/model-contract.test.ts:146-187]()

---

## Native Agent Config Generation

When installing agents into the `.codex/agents/` directory, OMX generates TOML files via `generateAgentToml` that bake in the resolved model and reasoning effort [src/agents/native-config.ts:13-15]().

### TOML Injection Logic
1. **Model Injection**: The system resolves the model based on the agent's class (frontier, standard, or fast) by checking `OMX_DEFAULT_*` environment variables or `.omx-config.json` via `resolveFrontierModel()` and `resolveStandardModel()` [src/agents/native-config.ts:158-175]().
2. **Reasoning Injection**: It applies the `model_reasoning_effort` key based on the agent's definition or overrides in `.omx-config.json` via `getAgentReasoningOverride()` [src/agents/native-config.ts:16-16]().
3. **Provider Overrides**: Active provider environment keys are resolved to ensure workers have necessary credentials [src/agents/native-config.ts:14-14]().

Sources: [src/agents/native-config.ts:13-178](), [src/agents/__tests__/native-config.test.ts:78-120]()

---

## Authentication Storage, Rotation, Hotswap, and Secret Redaction

To maintain security when interacting with external CLI providers and APIs, OMX implements robust secret redaction, credential storage, rotation, and hotswap safety checks.

### Secret Redaction Pipeline

```mermaid
flowchart TD
    RawStderr["RawStderrStream"] --> Write["createAuthStderrRedactor.write"]
    Write --> Decoder["StringDecoder"]
    Decoder --> DropCheck{"dropping === true?"}
    DropCheck -->|Yes| Window["appendSecretBoundaryWindow"]
    DropCheck -->|No| LenCheck{"pending.length > MAX_STDERR_RECORD_LENGTH"}
    LenCheck -->|Yes| Suppress["Emit Oversized Record Suppressed Warning"]
    LenCheck -->|No| Redact["redactAuthSecrets"]
    Redact --> Emit["emitSafeText"]
```

### Key Functions and Modules
- **`redactAuthSecrets(value: unknown): string`**: Scans error messages and text streams using `SECRET_PATTERNS` to mask sensitive OAuth tokens (`access_token`, `refresh_token`, `id_token`), `Bearer` tokens, API keys (`sk-...`), and session tokens, replacing them with `[REDACTED]` [src/auth/redact.ts:5-27]().
- **`createAuthStderrRedactor(emit)`**: Manages streaming stderr chunks using `StringDecoder`, ensuring multiline JSON token values are safely suppressed or redacted even across chunk boundaries without leaking secrets [src/auth/redact.ts:53-108]().
- **Boundary Window Management**: Uses `appendSecretBoundaryWindow()` to retain a rolling tail window (`SECRET_BOUNDARY_WINDOW_LENGTH`) of suppressed output, preventing incomplete pretty-printed token fields from prematurely triggering unmasked releases [src/auth/redact.ts:34-50]().

Sources: [src/auth/redact.ts:1-108](), [src/auth/__tests__/redact.test.ts:1-129]()

---

# Page: Native Rust Components

# Native Rust Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/omx-api/src/lib.rs](crates/omx-api/src/lib.rs)
- [crates/omx-api/tests/cli.rs](crates/omx-api/tests/cli.rs)
- [crates/omx-explore/src/main.rs](crates/omx-explore/src/main.rs)
- [crates/omx-runtime-core/src/dispatch.rs](crates/omx-runtime-core/src/dispatch.rs)
- [crates/omx-runtime-core/src/engine.rs](crates/omx-runtime-core/src/engine.rs)
- [crates/omx-runtime/Cargo.toml](crates/omx-runtime/Cargo.toml)
- [crates/omx-runtime/src/main.rs](crates/omx-runtime/src/main.rs)
- [crates/omx-runtime/tests/execution.rs](crates/omx-runtime/tests/execution.rs)
- [crates/omx-sparkshell/Cargo.toml](crates/omx-sparkshell/Cargo.toml)
- [crates/omx-sparkshell/src/codex_bridge.rs](crates/omx-sparkshell/src/codex_bridge.rs)
- [crates/omx-sparkshell/src/exec.rs](crates/omx-sparkshell/src/exec.rs)
- [crates/omx-sparkshell/src/main.rs](crates/omx-sparkshell/src/main.rs)
- [crates/omx-sparkshell/src/prompt.rs](crates/omx-sparkshell/src/prompt.rs)
- [crates/omx-sparkshell/src/redaction.rs](crates/omx-sparkshell/src/redaction.rs)
- [crates/omx-sparkshell/src/threshold.rs](crates/omx-sparkshell/src/threshold.rs)
- [crates/omx-sparkshell/tests/execution.rs](crates/omx-sparkshell/tests/execution.rs)
- [src/cli/__tests__/api.test.ts](src/cli/__tests__/api.test.ts)
- [src/cli/__tests__/explore.test.ts](src/cli/__tests__/explore.test.ts)
- [src/cli/__tests__/native-assets.test.ts](src/cli/__tests__/native-assets.test.ts)
- [src/cli/__tests__/sparkshell-cli.test.ts](src/cli/__tests__/sparkshell-cli.test.ts)
- [src/cli/api.ts](src/cli/api.ts)
- [src/cli/explore.ts](src/cli/explore.ts)
- [src/cli/native-assets.ts](src/cli/native-assets.ts)
- [src/cli/sparkshell.ts](src/cli/sparkshell.ts)
- [src/native-assets/policy.ts](src/native-assets/policy.ts)
- [src/runtime/__tests__/bridge.test.ts](src/runtime/__tests__/bridge.test.ts)
- [src/runtime/__tests__/process-tree.test.ts](src/runtime/__tests__/process-tree.test.ts)
- [src/runtime/bridge.ts](src/runtime/bridge.ts)
- [src/runtime/process-tree.ts](src/runtime/process-tree.ts)
- [src/verification/__tests__/native-release-manifest.test.ts](src/verification/__tests__/native-release-manifest.test.ts)

</details>



The oh-my-codex (OMX) ecosystem utilizes a hybrid architecture where high-level orchestration is handled by TypeScript/Node.js, while performance-critical, security-sensitive, and low-level system operations are implemented in Native Rust. These components provide the execution muscles, secure sandboxing, output summarization, and atomic state coordination primitives for the orchestrator.

---

## 1. omx-explore Harness

The `omx-explore-harness` is a specialized read-only shell sandbox. While the direct command surface is hard-deprecated and replaced by normal repository inspection tools or `omx sparkshell` [src/cli/explore.ts:8-12](), the underlying Rust binary (`crates/omx-explore/src/main.rs`) manages constrained sandboxed execution paths.

### Implementation and Constraints
- **Platform Limitations**: The built-in explore harness is not fully supported on Windows because its allowlist runtime relies on POSIX `sh`/`bash` wrappers [src/cli/explore.ts:42-49](), [crates/omx-explore/src/main.rs:38-39](). Setting `OMX_EXPLORE_BIN` allows overriding this default [src/cli/explore.ts:42-49]().
- **Direct Allowlist**: Restricts execution to safe binaries such as `rg`, `grep`, `ls`, `find`, `wc`, `cat`, `head`, `tail`, `pwd`, and `printf` [crates/omx-explore/src/main.rs:41-43]().
- **Process & Output Limits**: Enforces process count limits (defaulting to 96) and output byte caps (defaulting to 8MB) to protect system resources [crates/omx-explore/src/main.rs:16-23]().

### Data Flow: Explore Command & Harness Resolution

**Diagram: Natural Language to Explore Harness Execution**
```mermaid
graph TD
    UserQuery["UserNaturalLanguagePrompt"] --> TSCLI["exploreCommand (src/cli/explore.ts)"]
    TSCLI --> DeprecationCheck["CheckDeprecatedSurface"]
    DeprecationCheck -- "Throws/Help" --> Exit["TombstoneError"]
    
    subgraph "Native Binary Resolution"
        Resolver["resolvePackagedExploreHarnessCommand"] --> MetaCheck["omx-explore-harness.meta.json"]
        MetaCheck --> Binary["omx-explore-harness (crates/omx-explore/src/main.rs)"]
    end
    
    Binary --> Sandbox["AllowlistEnvironment"]
    Sandbox --> AllowedCmds["ALLOWED_DIRECT_COMMANDS"]
    AllowedCmds --> OS["OperatingSystemExecution"]
```
Sources: [src/cli/explore.ts:8-96](), [crates/omx-explore/src/main.rs:13-43]()

---

## 2. omx-sparkshell Summarizer

`omx-sparkshell` (`crates/omx-sparkshell/src/main.rs`) is a native utility designed for output summarization, secret redaction, and direct terminal/tmux pane interaction. It avoids Node.js overhead when processing heavy command outputs.

### Key Capabilities
- **Execution Modes**: Supports direct argument vector execution (`Command`), explicit shell scripts (`--shell`), and live `tmux` pane tail capturing (`--tmux-pane`) [crates/omx-sparkshell/src/main.rs:29-33]().
- **Secret Redaction**: Automatically scans and redacts sensitive credentials or token-like patterns before dispatching output content to LLM summarizers [crates/omx-sparkshell/src/main.rs:101-102]().
- **Threshold-Aware Summarization**: When output lines exceed configured thresholds (via `read_line_threshold`), `omx-sparkshell` invokes `summarize_output` using model fallbacks; otherwise, it passes raw output through [crates/omx-sparkshell/src/main.rs:108-154]().

Sources: [crates/omx-sparkshell/src/main.rs:28-157](), [src/cli/sparkshell.ts:107-173]()

---

## 3. omx-runtime and omx-runtime-core

`omx-runtime` (`crates/omx-runtime/src/main.rs`) and its underlying core engine (`omx-runtime-core`) provide authoritative state control, persistence, and locking primitives.

### Subcommands and Operations
The `omx-runtime` binary acts as a multi-call CLI binary exposing several core subcommands:
- `schema`: Dumps JSON contracts or text summaries of runtime schemas [crates/omx-runtime/src/main.rs:26-42]().
- `snapshot`: Serializes the current `RuntimeEngine` state and backlog metrics [crates/omx-runtime/src/main.rs:43-60]().
- `exec`: Processes a JSON `RuntimeCommand` input, updates state under an exclusive file lock, compacts events, and outputs a `RuntimeEvent` [crates/omx-runtime/src/main.rs:73-127]().
- `lease-mutex`: Coordinates process-level and directory-based mutual exclusion leases with inode/device verification [crates/omx-runtime/src/main.rs:128](), [crates/omx-runtime/tests/execution.rs:2-150]().

### TypeScript Runtime Bridge
The TypeScript side interfaces with `omx-runtime` via `src/runtime/bridge.ts`, which wraps binary execution and parses generated compatibility JSON files [src/runtime/bridge.ts:1-7]().

**Diagram: Runtime Bridge & Rust Engine Architecture**
```mermaid
graph TD
    TSBridge["RuntimeBridge (src/runtime/bridge.ts)"] -- "execCommand(cmd)" --> RuntimeBinary["omx-runtime binary (crates/omx-runtime/src/main.rs)"]
    
    subgraph "Rust Runtime Engine"
        RuntimeBinary --> EngineCore["RuntimeEngine (omx-runtime-core)"]
        EngineCore --> MutexLock["FileLock / lease_mutex"]
        EngineCore --> EventLog["events.json / snapshot.json"]
    end
    
    EventLog -- "Compatibility JSON" --> TSBridge
    RuntimeBinary -- "RuntimeEvent" --> TSBridge
```
Sources: [src/runtime/bridge.ts:1-90](), [crates/omx-runtime/src/main.rs:16-140](), [crates/omx-runtime/tests/execution.rs:2-150]()

---

## 4. omx-api and omx-mux Integration

Lower-level platform integration is split into specialized crates within the Rust workspace:
- **`omx-api`**: Provides HTTP and request client handling primitives for communicating with local or remote Codex endpoints.
- **`omx-mux`**: Manages multiplexer adapters (such as `TmuxAdapter`) for inspecting liveness, managing panes, and formatting capture arguments [crates/omx-runtime/src/main.rs:4](), [crates/omx-runtime/src/main.rs:61-72]().

Sources: [crates/omx-runtime/src/main.rs:4](), [crates/omx-runtime/src/main.rs:61-72]()

---

## 5. Native Asset Packaging and Hybrid Build Pipeline

To support diverse target platforms without forcing users to compile Rust locally, OMX uses a managed native asset hydration and caching pipeline.

### Hydration & Caching Pipeline
1. **Binary Resolution**: The CLI inspects environment overrides (`OMX_RUNTIME_BINARY`, `OMX_SPARKSHELL_BIN`), managed local caches, package-relative paths, and repository-local build artifacts [src/cli/sparkshell.ts:107-138](), [src/runtime/bridge.ts:168-178]().
2. **Native Asset Manifests**: Production releases publish binaries alongside `native-release-manifest.json` entries containing SHA-256 integrity digests [src/cli/native-assets.ts:16-37]().
3. **Libc Preference Detection**: On Linux systems, `resolveLinuxNativeLibcPreference` probes runtime loaders (`ldd`, `getconf`, or musl loader directories) to choose between `musl` and `glibc` builds [src/cli/native-assets.ts:135-153]().

Sources: [src/cli/native-assets.ts:1-176](), [src/cli/sparkshell.ts:107-173](), [src/runtime/bridge.ts:168-178]()

---

# Page: Autoresearch System

# Autoresearch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO.md](DEMO.md)
- [docs/contracts/autoresearch-ux-deep-interview-review.md](docs/contracts/autoresearch-ux-deep-interview-review.md)
- [missions/README.md](missions/README.md)
- [missions/astra-default-evaluation/configs/astra-defaults.json](missions/astra-default-evaluation/configs/astra-defaults.json)
- [missions/astra-default-evaluation/configs/mixed-luna-light-roles.json](missions/astra-default-evaluation/configs/mixed-luna-light-roles.json)
- [missions/astra-default-evaluation/configs/terra-override.json](missions/astra-default-evaluation/configs/terra-override.json)
- [missions/astra-default-evaluation/examples/stage-transition/configs/continue-pair.json](missions/astra-default-evaluation/examples/stage-transition/configs/continue-pair.json)
- [missions/astra-default-evaluation/examples/stage-transition/configs/split-pair.json](missions/astra-default-evaluation/examples/stage-transition/configs/split-pair.json)
- [missions/astra-default-evaluation/examples/stage-transition/records.json](missions/astra-default-evaluation/examples/stage-transition/records.json)
- [missions/astra-default-evaluation/examples/stage-transition/report.md](missions/astra-default-evaluation/examples/stage-transition/report.md)
- [missions/astra-default-evaluation/fixtures/code-reviewer-known-defect.json](missions/astra-default-evaluation/fixtures/code-reviewer-known-defect.json)
- [missions/astra-default-evaluation/fixtures/executor-bounded-change.json](missions/astra-default-evaluation/fixtures/executor-bounded-change.json)
- [missions/astra-default-evaluation/fixtures/explore-locate-stop-nudge.json](missions/astra-default-evaluation/fixtures/explore-locate-stop-nudge.json)
- [missions/astra-default-evaluation/fixtures/sparkshell-exit-status.json](missions/astra-default-evaluation/fixtures/sparkshell-exit-status.json)
- [missions/astra-default-evaluation/fixtures/sparkshell-failing-tests.json](missions/astra-default-evaluation/fixtures/sparkshell-failing-tests.json)
- [missions/astra-default-evaluation/fixtures/team-worker-delegated-task.json](missions/astra-default-evaluation/fixtures/team-worker-delegated-task.json)
- [missions/astra-default-evaluation/mission.md](missions/astra-default-evaluation/mission.md)
- [missions/astra-default-evaluation/stage-transitions.md](missions/astra-default-evaluation/stage-transitions.md)
- [playground/.gitignore](playground/.gitignore)
- [playground/README.md](playground/README.md)
- [src/autoresearch/__tests__/contracts.test.ts](src/autoresearch/__tests__/contracts.test.ts)
- [src/autoresearch/__tests__/runtime-parity-extra.test.ts](src/autoresearch/__tests__/runtime-parity-extra.test.ts)
- [src/autoresearch/__tests__/runtime.test.ts](src/autoresearch/__tests__/runtime.test.ts)
- [src/autoresearch/contracts.ts](src/autoresearch/contracts.ts)
- [src/autoresearch/runtime.ts](src/autoresearch/runtime.ts)
- [src/cli/__tests__/autoresearch-guided.test.ts](src/cli/__tests__/autoresearch-guided.test.ts)
- [src/cli/__tests__/autoresearch.test.ts](src/cli/__tests__/autoresearch.test.ts)
- [src/cli/autoresearch-guided.ts](src/cli/autoresearch-guided.ts)
- [src/cli/autoresearch-intake.ts](src/cli/autoresearch-intake.ts)
- [src/cli/autoresearch.ts](src/cli/autoresearch.ts)
- [src/cli/omx.ts](src/cli/omx.ts)
- [src/evals/astra-defaults/__tests__/report.test.ts](src/evals/astra-defaults/__tests__/report.test.ts)
- [src/evals/astra-defaults/__tests__/stage-transition.test.ts](src/evals/astra-defaults/__tests__/stage-transition.test.ts)
- [src/evals/astra-defaults/report.ts](src/evals/astra-defaults/report.ts)
- [src/evals/astra-defaults/suite.ts](src/evals/astra-defaults/suite.ts)
- [src/evals/astra-defaults/types.ts](src/evals/astra-defaults/types.ts)
- [src/evals/astra-defaults/usage.ts](src/evals/astra-defaults/usage.ts)
- [src/question/__tests__/client.test.ts](src/question/__tests__/client.test.ts)
- [src/question/__tests__/types.test.ts](src/question/__tests__/types.test.ts)
- [src/question/client.ts](src/question/client.ts)
- [src/scripts/demo-team-e2e.sh](src/scripts/demo-team-e2e.sh)
- [src/scripts/eval/eval-astra-defaults.ts](src/scripts/eval/eval-astra-defaults.ts)

</details>



The **Autoresearch System** is a high-level orchestration mode designed for autonomous, evaluator-driven code optimization and research tasks. It implements a thin-supervisor pattern that manages a loop of candidate generation, automated evaluation, and stateful commit management (keep/discard/reset) within isolated git worktrees.

## Overview and Purpose

The direct CLI launcher `omx autoresearch` is hard-deprecated; direct execution, resume, run, and bare mission directory arguments are no longer supported on the CLI and fail intentionally [src/cli/autoresearch.ts:4-11](). Instead, users employ the `$autoresearch` skill for the persistent validator-gated execution loop and `$deep-interview --autoresearch` for artifact creation or refinement [src/cli/autoresearch.ts:4-11](). The underlying codebase continues to drive the automated iteration runtime, mission contracts, ledger tracking, and evaluator pipelines.

Key capabilities include:
* **Deep-Interview Intake**: A Socratic clarification workflow utilizing `deep-interview` to solidify mission requirements and evaluator commands before execution [src/cli/autoresearch-guided.ts:213-225]().
* **Worktree Isolation**: Candidate edits occur inside a dedicated git worktree to protect the primary repository [src/autoresearch/runtime.ts:206-213]().
* **Iteration Ledger**: A durable JSON ledger (`iteration-ledger.json`) tracking every iteration, evaluation verdict, and commit state [src/autoresearch/runtime.ts:53-67]().
* **Evaluator Pipeline**: Support for custom shell evaluators that return JSON results containing `pass`, `score`, and diagnostics [src/autoresearch/runtime.ts:33-43]().
* **Showcases and Eval Suites**: Bundled demo code in `playground/`, mission definitions in `missions/`, and formal evaluation suites like `eval-astra-defaults.ts` [playground/README.md:1-17](), [src/scripts/eval/eval-astra-defaults.ts:1-10]().

Sources: [src/cli/autoresearch.ts:4-11](), [src/cli/autoresearch-guided.ts:213-225](), [src/autoresearch/runtime.ts:206-213](), [src/autoresearch/runtime.ts:53-67](), [src/autoresearch/runtime.ts:33-43](), [playground/README.md:1-17](), [src/scripts/eval/eval-astra-defaults.ts:1-10]().

---

## Mission Contract Format

An autoresearch mission is housed in a dedicated directory containing two mandatory documents: `mission.md` and `sandbox.md` [src/autoresearch/__tests__/runtime.test.ts:31-39]().

### mission.md
Defines the natural language instructions and optimization goals for the agentic worker [src/cli/autoresearch-intake.ts:118-120]().

### sandbox.md
Defines technical execution boundaries and embeds evaluator configurations within YAML frontmatter [src/autoresearch/contracts.ts:32-37]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `evaluator.command` | String | Shell command invoked to execute the evaluation (e.g., `node eval.js`) [src/autoresearch/contracts.ts:34](). |
| `evaluator.format` | String | Output serialization format, required to be `json` [src/autoresearch/contracts.ts:63](). |
| `evaluator.keep_policy` | String | Acceptance policy governing whether a candidate commit is retained: `pass_only` or `score_improvement` [src/autoresearch/contracts.ts:79-89](). |

Sources: [src/autoresearch/__tests__/runtime.test.ts:31-39](), [src/cli/autoresearch-intake.ts:118-120](), [src/autoresearch/contracts.ts:32-37](), [src/autoresearch/contracts.ts:63](), [src/autoresearch/contracts.ts:79-89]().

---

## Natural Language Space to Code Entity Mapping: Intake

The intake subsystem bridges high-level user goals expressed in natural language with the structured TypeScript code entities that manage mission materialization.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL["User Topic & Evaluation Intent"]
        MD["mission.md"]
        SD["sandbox.md"]
    end

    subgraph "Code_Entity_Space"
        DI["runDeepInterviewQuestion()"]
        WA["writeAutoresearchDeepInterviewArtifacts()"]
        MC["loadAutoresearchMissionContract()"]
        PR["prepareAutoresearchRuntime()"]
    end

    NL -- "$deep-interview" --> DI
    DI -- "write artifacts" --> WA
    WA -- "generates" --> MD
    WA -- "generates" --> SD
    MD -- "parsed by" --> MC
    SD -- "parsed by" --> MC
    MC -- "contract object" --> PR
```

Sources: [src/cli/autoresearch-guided.ts:163-175](), [src/cli/autoresearch-intake.ts:241-255](), [src/autoresearch/contracts.ts:9-15](), [src/autoresearch/runtime.ts:100-110]().

---

## Deep-Interview Intake

When initializing or refining a mission, the system engages a guided intake flow implemented in `src/cli/autoresearch-guided.ts` and `src/cli/autoresearch-intake.ts` [src/cli/autoresearch-guided.ts:13-19]().

### Intake Workflow
1. **Seed Parsing**: Initial CLI flags (such as `--topic`, `--evaluator`, and `--slug`) are extracted via `parseInitArgs()` [src/cli/__tests__/autoresearch-guided.test.ts:135-151]().
2. **Socratic Prompting**: The system executes `buildAutoresearchDeepInterviewPrompt()` to prompt the user or agent for missing details regarding the task boundary and evaluation command [src/cli/autoresearch-guided.ts:213-225]().
3. **Launch Readiness Check**: `isLaunchReadyEvaluatorCommand()` verifies that the evaluator command is concrete rather than a placeholder string [src/cli/autoresearch-guided.test.ts:15-19]().
4. **Artifact Materialization**: `writeAutoresearchDeepInterviewArtifacts()` saves the finalized specification files into `.omx/specs/` [src/cli/autoresearch-intake.ts:241-255]().

Sources: [src/cli/autoresearch-guided.ts:13-19](), [src/cli/__tests__/autoresearch-guided.test.ts:135-151](), [src/cli/autoresearch-guided.ts:213-225](), [src/cli/__tests__/autoresearch-guided.test.ts:15-19](), [src/cli/autoresearch-intake.ts:241-255]().

---

## Execution Pipeline, Worktree Isolation, and Iteration Loop

Execution occurs within dedicated git worktrees managed by `src/autoresearch/runtime.ts` [src/autoresearch/runtime.ts:16-30]().

### Worktree Isolation Mechanics
* **Dependency Linking**: `ensureAutoresearchWorktreeDependencies()` symlinks `node_modules` from the main repository root into the isolated worktree [src/autoresearch/runtime.ts:207-213]().
* **Exclude Management**: `ensureRuntimeExcludes()` writes local ignore rules (`results.tsv`, `run.log`, `.omx/`) to the worktree's git info exclude file [src/autoresearch/runtime.ts:189-204]().
* **Bypass Flags**: `normalizeAutoresearchCodexArgs()` enforces the inclusion of `--dangerously-bypass-approvals-and-sandbox` (or `--madmax`) for autonomous execution [src/cli/autoresearch.ts:43-70]().

### Natural Language Space to Code Entity Mapping: Execution Loop

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MI["Mission Objectives & Sandbox Constraints"]
        EV["Evaluator Shell Output"]
    end

    subgraph "Code_Entity_Space"
        RT["materializeAutoresearchMissionToWorktree()"]
        PR["prepareAutoresearchRuntime()"]
        CP["processAutoresearchCandidate()"]
        LE["iteration-ledger.json"]
    end

    MI -- "instantiates" --> RT
    RT -- "sets up" --> PR
    PR -- "executes agent turn & eval" --> EV
    EV -- "parsed & checked" --> CP
    CP -- "records state" --> LE
```

Sources: [src/autoresearch/runtime.ts:100-115](), [src/autoresearch/runtime.ts:14-16]().

---

## Iteration Ledger and Manifest

Run states and historical records are persisted under `.omx/logs/autoresearch/{run-id}/` [playground/README.md:90-93]().

### manifest.json
Described by the `AutoresearchRunManifest` interface, it tracks authoritative run metadata including `run_id`, `baseline_commit`, `last_kept_commit`, `iteration`, and run `status` (`running`, `stopped`, `completed`, `failed`) [src/autoresearch/runtime.ts:70-99]().

### iteration-ledger.json
Contains an array of `AutoresearchLedgerEntry` objects [src/autoresearch/runtime.ts:54-68](). Each entry records:
* `iteration`: Sequence integer [src/autoresearch/runtime.ts:55]().
* `decision`: `baseline`, `keep`, `discard`, `ambiguous`, `noop`, `abort`, `interrupted`, or `error` [src/autoresearch/runtime.ts:57]().
* `evaluator`: An `AutoresearchEvaluationRecord` containing pass/fail status, numerical score, exit code, and captured stdout/stderr [src/autoresearch/runtime.ts:33-43]().
* `kept_commit`: The git commit hash retained after evaluation [src/autoresearch/runtime.ts:62]().

Sources: [playground/README.md:90-93](), [src/autoresearch/runtime.ts:70-99](), [src/autoresearch/runtime.ts:54-68](), [src/autoresearch/runtime.ts:55](), [src/autoresearch/runtime.ts:57](), [src/autoresearch/runtime.ts:33-43](), [src/autoresearch/runtime.ts:62]().

---

## Evaluator Pipeline and Keep Policies

The evaluator pipeline executes the command specified in `sandbox.md`, parses its output, and applies keep policies defined in `src/autoresearch/contracts.ts` and `src/autoresearch/runtime.ts` [src/autoresearch/contracts.ts:79-89]().

* **Pass-Only Policy (`pass_only`)**: Retains a candidate commit if and only if `pass: true` is returned by the evaluator [src/autoresearch/contracts.ts:81]().
* **Score-Improvement Policy (`score_improvement`)**: Retains a candidate commit if `pass: true` and the numerical `score` strictly exceeds the previous incumbent's score [src/autoresearch/contracts.ts:82-88]().
* **Evaluation Parsing**: `parseEvaluatorResult()` handles raw JSON parsing from stdout, validating schema compliance and surfacing parse errors into the evaluation record [src/autoresearch/contracts.ts:105-130]().

Sources: [src/autoresearch/contracts.ts:79-89](), [src/autoresearch/contracts.ts:81](), [src/autoresearch/contracts.ts:82-88](), [src/autoresearch/contracts.ts:105-130]().

---

## Showcase, Demo Bundles, and Evaluation Suites

The repository provides demonstration bundles under `playground/` and `missions/`, alongside formal evaluation suites like `src/evals/astra-defaults/` [playground/README.md:1-17](), [src/scripts/eval/eval-astra-defaults.ts:1-10]().

### Showcase Index
| Showcase | Mission Path | Evaluator Script | Representative Result |
| :--- | :--- | :--- | :--- |
| OMX Self-Optimization | `missions/in-action-cat-shellout-demo/` | `scripts/eval-in-action-cat-shellout-demo.js` | Behavior-preserving cleanup [playground/README.md:29](). |
| Kaggle Tabular ML | `missions/ml-kaggle-model-optimization/` | `scripts/eval-ml-kaggle-model-optimization.py` | ROC AUC improved from `0.9458` to `0.9977` [playground/README.md:30](). |
| Noisy Bayes-Opt | `missions/noisy-bayesopt-highdim/` | `scripts/eval-noisy-bayesopt-highdim.py` | Score improved from `2.833` to `4.760` [playground/README.md:31](). |
| Latent Subspace | `missions/noisy-latent-subspace-discovery/` | `scripts/eval-noisy-latent-subspace-discovery.py` | Score improved from `3.702` to `4.176` [playground/README.md:32](). |
| Adaptive Sorting | `missions/adaptive-sort-optimization/` | `scripts/eval-adaptive-sort-optimization.py` | Score improved from `2.120` to `9.411` [playground/README.md:33](). |

### Evaluation Suites (`astra-defaults`)
The `src/evals/astra-defaults/` subsystem and `eval-astra-defaults.ts` validate model-agnostic task fixtures (`fixtures/*.json`) against pinned comparison configurations (`configs/*.json`) [missions/astra-default-evaluation/mission.md:9-13](), [src/scripts/eval/eval-astra-defaults.ts:1-19](). It computes deterministic baselines, checks expected response text, and renders markdown evaluation reports via `renderReport()` [src/evals/astra-defaults/report.ts:125-130](), [src/scripts/eval/eval-astra-defaults.ts:24-28]().

Sources: [playground/README.md:1-33](), [src/evals/astra-defaults/report.ts:125-130](), [src/scripts/eval/eval-astra-defaults.ts:1-19](), [missions/astra-default-evaluation/mission.md:9-13]().

---

## Key Functions and Classes

| Entity | Location | Role / Purpose |
| :--- | :--- | :--- |
| `prepareAutoresearchRuntime` | [src/autoresearch/runtime.ts:14]() | Initializes the run directory, manifest, and baseline evaluation records. |
| `processAutoresearchCandidate` | [src/autoresearch/runtime.ts:15]() | Compares candidate evaluator output against `keep_policy` and decides commit retention. |
| `loadAutoresearchMissionContract` | [src/autoresearch/contracts.ts:9]() | Parses and validates `mission.md` and `sandbox.md` files. |
| `parseEvaluatorResult` | [src/autoresearch/contracts.ts:105]() | Extracts and validates JSON evaluation payloads from shell stdout. |
| `normalizeAutoresearchCodexArgs` | [src/cli/autoresearch.ts:43]() | Ensures sandbox bypass flags are present for autonomous worker invocations. |
| `writeAutoresearchDeepInterviewArtifacts` | [src/cli/autoresearch-intake.ts:241]() | Materializes refined mission specifications from deep-interview sessions. |
| `loadSuite` & `renderReport` | [src/evals/astra-defaults/suite.ts:1]() / [src/evals/astra-defaults/report.ts:125]() | Loads test suites and generates markdown reports for model evaluation fixtures. |

Sources: [src/autoresearch/runtime.ts:14](), [src/autoresearch/runtime.ts:15](), [src/autoresearch/contracts.ts:9](), [src/autoresearch/contracts.ts:105](), [src/cli/autoresearch.ts:43](), [src/cli/autoresearch-intake.ts:241](), [src/evals/astra-defaults/suite.ts:1](), [src/evals/astra-defaults/report.ts:125]().

---

# Page: HUD (Heads-Up Display)

# HUD (Heads-Up Display)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bench-hud-cpu/Dockerfile](scripts/bench-hud-cpu/Dockerfile)
- [scripts/bench-hud-cpu/README.md](scripts/bench-hud-cpu/README.md)
- [scripts/bench-hud-cpu/RESULTS.md](scripts/bench-hud-cpu/RESULTS.md)
- [scripts/bench-hud-cpu/compare.sh](scripts/bench-hud-cpu/compare.sh)
- [scripts/bench-hud-cpu/hook-slots.cjs](scripts/bench-hud-cpu/hook-slots.cjs)
- [scripts/bench-hud-cpu/inspect-tmux-hook-format.sh](scripts/bench-hud-cpu/inspect-tmux-hook-format.sh)
- [scripts/bench-hud-cpu/mac-cpu-preload.cjs](scripts/bench-hud-cpu/mac-cpu-preload.cjs)
- [scripts/bench-hud-cpu/mac-cpu.mjs](scripts/bench-hud-cpu/mac-cpu.mjs)
- [scripts/bench-hud-cpu/run-in-container.sh](scripts/bench-hud-cpu/run-in-container.sh)
- [scripts/bench-hud-cpu/trace-preload.cjs](scripts/bench-hud-cpu/trace-preload.cjs)
- [scripts/bench-hud-cpu/trace-tmux.sh](scripts/bench-hud-cpu/trace-tmux.sh)
- [src/hud/__tests__/authority.test.ts](src/hud/__tests__/authority.test.ts)
- [src/hud/__tests__/hud-tmux-injection.test.ts](src/hud/__tests__/hud-tmux-injection.test.ts)
- [src/hud/__tests__/index.test.ts](src/hud/__tests__/index.test.ts)
- [src/hud/__tests__/reconcile.test.ts](src/hud/__tests__/reconcile.test.ts)
- [src/hud/__tests__/render.test.ts](src/hud/__tests__/render.test.ts)
- [src/hud/__tests__/state.test.ts](src/hud/__tests__/state.test.ts)
- [src/hud/__tests__/tmux-split-realtmux.test.ts](src/hud/__tests__/tmux-split-realtmux.test.ts)
- [src/hud/__tests__/tmux.test.ts](src/hud/__tests__/tmux.test.ts)
- [src/hud/__tests__/watch-owner.test.ts](src/hud/__tests__/watch-owner.test.ts)
- [src/hud/__tests__/watch-realtmux.test.ts](src/hud/__tests__/watch-realtmux.test.ts)
- [src/hud/authority.ts](src/hud/authority.ts)
- [src/hud/constants.ts](src/hud/constants.ts)
- [src/hud/index.ts](src/hud/index.ts)
- [src/hud/reconcile.ts](src/hud/reconcile.ts)
- [src/hud/render.ts](src/hud/render.ts)
- [src/hud/state.ts](src/hud/state.ts)
- [src/hud/tmux.ts](src/hud/tmux.ts)
- [src/hud/types.ts](src/hud/types.ts)
- [src/hud/watch-owner.ts](src/hud/watch-owner.ts)
- [src/scripts/build-sparkshell.ts](src/scripts/build-sparkshell.ts)

</details>



The OMX HUD (Heads-Up Display) provides a real-time, high-density status line for monitoring multi-agent orchestration, resource consumption, and session lifecycle. It is designed to run either as a standalone CLI command or as a persistent `tmux` status bar/pane, aggregating state from multiple background processes into a unified view.

## Overview

The HUD operates by polling file-based state markers located in the `.omx/state/` directory [src/hud/state.ts:4-5](). It visualizes the current phase of execution for various modes (Ralph, Autopilot, Team, etc.) and integrates system-level metrics like token usage and Git context.

### Key Features
*   **State Aggregation**: Collects data from `ralph-state.json`, `team-state.json`, `autopilot-state.json`, and other mode-specific state files [src/hud/state.ts:49-52]().
*   **Preset Modes**: Supports `minimal`, `focused` (default), and `full` rendering modes to balance information density [src/hud/render.ts:189-205]().
*   **tmux Integration**: Automatically manages `tmux` split panes and registers hooks for window resizing [src/hud/tmux.ts:150-161]().
*   **Authority Lease**: While in watch mode, the HUD performs "authority ticks" to maintain session liveness and ownership of notification hooks [src/hud/index.ts:180]().

**Sources:** [src/hud/index.ts:1-31](), [src/hud/state.ts:1-52](), [src/hud/types.ts:143-146]()

---

## Render Pipeline

The render pipeline transforms raw JSON state into a formatted ANSI string. It follows a modular architecture where specific "Element Renderers" are selected based on the active preset.

### Data Flow Diagram: Natural Language to Code Entity

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1[""Is Ralph running?""]
        NL2[""Show me token usage""]
        NL3[""What git branch am I on?""]
        NL4[""Is the interview input locked?""]
        NL5[""Show me active goals""]
    end

    subgraph "Code Entity Space (.omx/state/)"
        A1["ralph-state.json"]
        A2["metrics.json"]
        A3["session.json"]
        A4["deep-interview-state.json"]
        A5["ultragoal/goals.json"]
    end

    subgraph "Logic Layer (src/hud/state.ts)"
        B["readAllState()"]
        C["readHudConfig()"]
        G["readGitBranch()"]
    end

    subgraph "Render Layer (src/hud/render.ts)"
        D["renderHud()"]
        E1["renderRalph()"]
        E2["renderTokens()"]
        E3["renderGitBranch()"]
        E4["renderDeepInterview()"]
        E5["renderUltragoal()"]
    end

    NL1 --> E1
    NL2 --> E2
    NL3 --> E3
    NL4 --> E4
    NL5 --> E5

    A1 & A2 & A3 & A4 & A5 --> B
    B --> D
    G --> B
    C --> D
    D --> E1 & E2 & E3 & E4 & E5
    E1 & E2 & E3 & E4 & E5 --> F["ANSI Formatted Statusline"]
```
**Sources:** [src/hud/state.ts:241-305](), [src/hud/render.ts:52-163](), [src/hud/render.ts:185-188]()

### Preset Modes
The HUD supports three presets defined in `HudPreset` [src/hud/types.ts:175-176]():

| Preset | Elements Included |
| :--- | :--- |
| `minimal` | Git Branch, Ralph, Ultrawork, Ralplan, Deep Interview, Autoresearch, Ultraqa, Team, Turns [src/hud/render.ts:192-193]() |
| `focused` | Everything in `minimal` + Autopilot, Tokens, Quota, Session Duration, Last Activity [src/hud/render.ts:195-201]() |
| `full` | Everything in `focused` + Total Lifetime Turns [src/hud/render.ts:203-207]() |

**Sources:** [src/hud/types.ts:175-176](), [src/hud/render.ts:189-207]()

---

## Command Usage

The `omx hud` command is the primary entry point for interacting with the display.

```bash
# One-time render to stdout
omx hud

# Continuous polling (1s interval) with screen clearing
omx hud --watch

# Open as a tmux split pane
omx hud --tmux

# Use a specific information density preset
omx hud --preset=minimal

# Reconcile tmux panes (cleanup orphans, resize)
omx hud --reconcile-tmux
```
**Sources:** [src/hud/index.ts:1-53]()

### CLI Argument Handling
The `hudCommand` function extracts operational parameters from the command line [src/hud/index.ts:1-53]():
*   `--watch`: Enables `watchRenderLoop` which polls at regular intervals [src/hud/index.ts:57-82]().
*   `--preset=X`: Overrides the default preset configuration [src/hud/index.ts:1-12]().
*   `--tmux`: Triggers `tmux` environment detection and pane creation [src/hud/index.ts:1-12]().
*   `--reconcile-tmux`: Invokes reconciliation routines to fix layout issues [src/hud/index.ts:1-12]().

**Sources:** [src/hud/index.ts:1-53]()

---

## Implementation Details

### State Aggregation (`HudRenderContext`)
The HUD aggregates diverse state into a single `HudRenderContext` object [src/hud/types.ts:153-173](). This context includes:
*   **Version**: Resolved via version helper routines [src/hud/state.ts:11]().
*   **Git Context**: Resolved via Git layout utilities [src/hud/state.ts:10]().
*   **Ultragoal**: Deep inspection of goal states to calculate progress percentages and active indices [src/hud/state.ts:13-17]().
*   **Mode States**: Polled via state file readers, which handle session-scoped state paths [src/hud/state.ts:14-16]().

**Sources:** [src/hud/state.ts:7-17](), [src/hud/types.ts:153-173]()

### tmux Authority and Lease System
The HUD manages a lease system to ensure UI consistency and prevent "stacked" HUD strips [src/hud/reconcile.ts:34-83]():
1.  **Orphan Reaping**: `reapOrphanedSessionHudPanes` kills HUD panes whose leader pane is no longer alive [src/hud/reconcile.ts:106-141]().
2.  **Resize Hooks**: `registerHudResizeHook` uses `set-hook` to listen for window changes, triggering a HUD resize or reconciliation [src/hud/tmux.ts:335-364]().
3.  **Environment Sync**: The HUD builds a runtime environment that includes session identifiers and leader pane markers to track ownership [src/hud/tmux.ts:60-80]().

**Sources:** [src/hud/reconcile.ts:34-83](), [src/hud/tmux.ts:60-80]()

### State Mapping: Code Entities

```mermaid
classDiagram
    class CLI_Entry {
        <<Function>>
        watchRenderLoop(render, options) [src/hud/index.ts]
        hudCommand(args, deps) [src/hud/index.ts]
    }
    class State_Readers {
        <<Module>>
        readAllState(cwd, config) [src/hud/state.ts]
        readAuthoritativeModeState(cwd, mode) [src/hud/state.ts]
        readUltragoalState(cwd) [src/hud/state.ts]
    }
    class Rendering_Engine {
        <<Module>>
        renderHud(ctx, preset, options) [src/hud/render.ts]
        getHudRenderMaxLines(ctx) [src/hud/render.ts]
    }
    class Tmux_Manager {
        <<Module>>
        reconcileHudForPromptSubmit(cwd, deps) [src/hud/reconcile.ts]
        registerHudResizeHook(hudPaneId, leaderId) [src/hud/tmux.ts]
    }
    class HudRenderContext {
        <<Interface>>
        +RalphStateForHud ralph
        +UltragoalStateForHud ultragoal
        +HudMetrics metrics
        +SessionStateForHud session
        [src/hud/types.ts]
    }

    CLI_Entry --> State_Readers : "Invokes"
    State_Readers --> HudRenderContext : "Populates"
    CLI_Entry --> Rendering_Engine : "Passes context to"
    Tmux_Manager --> CLI_Entry : "Spawns via tmux"
    Rendering_Engine ..> HudRenderContext : "Consumes"
```
**Sources:** [src/hud/index.ts:57-82](), [src/hud/state.ts:7-17](), [src/hud/render.ts:3-10](), [src/hud/reconcile.ts:5-6](), [src/hud/types.ts:153-173]()

### HUD Dynamic CWD Resolution
Long-running HUD watch processes must handle directory renames (common in some agent workflows). `resolveHudWatchCwd` compares the launch path to the process's live working directory to detect when the directory has diverged, ensuring the HUD continues reading the correct project state [src/hud/index.ts:135-166]().

**Sources:**
*   [src/hud/index.ts:135-166]()
*   [src/hud/render.ts:1-188]()
*   [src/hud/state.ts:1-240]()
*   [src/hud/tmux.ts:1-178]()
*   [src/hud/reconcile.ts:1-153]()
*   [src/hud/types.ts:1-180]()

---

# Page: Wiki Knowledge Base

# Wiki Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/wiki-feature.md](docs/wiki-feature.md)
- [skills/wiki/SKILL.md](skills/wiki/SKILL.md)
- [src/cli/__tests__/mcp-parity.test.ts](src/cli/__tests__/mcp-parity.test.ts)
- [src/cli/mcp-parity.ts](src/cli/mcp-parity.ts)
- [src/mcp/__tests__/wiki-server.test.ts](src/mcp/__tests__/wiki-server.test.ts)
- [src/mcp/wiki-server.ts](src/mcp/wiki-server.ts)
- [src/wiki/__tests__/session-hooks.test.ts](src/wiki/__tests__/session-hooks.test.ts)
- [src/wiki/__tests__/slug-nonascii.test.ts](src/wiki/__tests__/slug-nonascii.test.ts)
- [src/wiki/lifecycle.ts](src/wiki/lifecycle.ts)
- [src/wiki/lint.ts](src/wiki/lint.ts)
- [src/wiki/storage.ts](src/wiki/storage.ts)

</details>



The **Wiki Knowledge Base** is a local, markdown-centric documentation system designed to bridge the gap between project-specific context and agent execution. It enables agents to ingest, query, and maintain persistent project knowledge that compounds across sessions, providing a long-term memory layer that is more structured than the transient Notepad but more flexible than hardcoded prompts.

## Overview and Storage Model

The wiki system operates as a first-class workflow within OMX, utilizing local markdown storage for portability and human readability. Unlike vector-heavy RAG architectures, it explicitly avoids vector embeddings, favoring a deterministic keyword, tag, and category-based retrieval model [skills/wiki/SKILL.md:56-56](), [docs/wiki-feature.md:7-9]().

### Storage Structure
Wiki state is project-local and lives under the `omx_wiki/` directory at the repository root [docs/wiki-feature.md:7-7](). This path was backported from legacy `.omx/wiki/` to ensure knowledge can be easily committed and shared via Git [docs/wiki-feature.md:7-7]().
- **Content Pages**: `omx_wiki/*.md` — Individual knowledge entries [skills/wiki/SKILL.md:45-45]().
- **Catalog/Index**: `omx_wiki/index.md` — A generated catalog of all pages, protected by a reserved-file guard [src/wiki/storage.ts:26-30]().
- **Operation Log**: `omx_wiki/log.md` — An append-only log of all wiki operations [skills/wiki/SKILL.md:47-47]().
- **Environment Context**: `omx_wiki/environment.md` — Reserved for project-wide environment details [src/wiki/storage.ts:28-29]().

### Core Constraints
The implementation enforces several safety and localization guards:
- **Unicode-safe slugging**: Page names are converted to URL-safe slugs via `titleToSlug()` without losing non-Latin character support, including CJK and accented Latin [src/wiki/storage.ts:245-260](), [src/wiki/__tests__/slug-nonascii.test.ts:5-37]().
- **CRLF-safe parsing**: Frontmatter parsing in `parseFrontmatter()` handles Windows and Unix line endings consistently by normalizing to `\n` [src/wiki/storage.ts:113-115]().
- **No Vector Embeddings**: Search is strictly limited to keyword and tag matching [skills/wiki/SKILL.md:56-56]().

Sources: [skills/wiki/SKILL.md:44-57](), [docs/wiki-feature.md:1-35](), [src/wiki/storage.ts:26-30](), [src/wiki/__tests__/slug-nonascii.test.ts:5-37]()

## MCP Server Integration

The wiki is exposed to AI agents via a dedicated Model Context Protocol (MCP) server registered as `omx-wiki` [src/mcp/wiki-server.ts:27-30]().

### Tool Surface
The `omx-wiki` server (implemented in `src/mcp/wiki-server.ts`) exposes eight stabilized tools [src/mcp/__tests__/wiki-server.test.ts:16-25](). These tools are also available via the CLI-first parity surface: `omx wiki <tool> --input <json> --json` [src/cli/mcp-parity.ts:236-250]().

| Tool | Description | Key Arguments |
| :--- | :--- | :--- |
| `wiki_ingest` | Merges new knowledge into existing pages or creates new ones. | `title`, `content`, `tags`, `category` |
| `wiki_query` | Keyword and tag-based search with relevance scoring. | `query`, `tags`, `category`, `limit` |
| `wiki_lint` | Runs health checks (broken links, malformed frontmatter). | `workingDirectory` |
| `wiki_add` | Quick-add a single page (atomic write). | `title`, `content` |
| `wiki_list` | Returns the full index of pages. | `workingDirectory` |
| `wiki_read` | Reads the raw content of a specific page. | `page` (filename) |
| `wiki_delete` | Removes a page and updates the index. | `page` (filename) |
| `wiki_refresh` | Regenerates the `index.md` and checks for stale pages. | `workingDirectory` |

Sources: [src/mcp/wiki-server.ts:60-164](), [src/mcp/__tests__/wiki-server.test.ts:16-25](), [src/cli/mcp-parity.ts:191-213]()

### Legacy Fallback
The server maintains a read-only compatibility fallback. If `omx_wiki/` is absent but legacy `.omx/wiki/` exists, `isLegacyWikiFallbackActive()` returns true [src/wiki/storage.ts:84-86](). Tools like `wiki_add` will write to the new canonical path even if a legacy slug exists [src/mcp/__tests__/wiki-server.test.ts:63-87](), while `wiki_delete` and `wiki_refresh` leave the legacy fallback read-only [src/mcp/__tests__/wiki-server.test.ts:89-142]().

Sources: [src/wiki/storage.ts:84-96](), [src/mcp/__tests__/wiki-server.test.ts:63-142]()

## Lifecycle and Session Hooks

The wiki is integrated into the OMX session lifecycle via `src/wiki/lifecycle.ts`. This ensures that knowledge is both surfaced at the start of a session and captured at the end.

### SessionStart (Native & Bounded)
When a session begins, `onSessionStart()` reads `omx_wiki/` to surface brief context [src/wiki/lifecycle.ts:40-51]().
- If legacy fallback is active, it provides a summary indicating the read-only status [src/wiki/lifecycle.ts:53-60]().
- If `feedProjectMemoryOnStart` is enabled, it synchronizes `project-memory.json` into `environment.md` [src/wiki/lifecycle.ts:68-70](), [src/wiki/lifecycle.ts:188-210]().

### SessionEnd (Non-Blocking Capture)
At the end of a session, `onSessionEnd()` can capture session metadata as `session-log-*` pages [src/wiki/lifecycle.ts:89-108]().
- **Auto-Capture**: If `wiki.autoCapture` is enabled, it writes a page with the session ID and timestamp [src/wiki/lifecycle.ts:95-127]().
- **Bounded Execution**: The operation is protected by `withWikiLock()` and a 3-second timeout to remain non-blocking [src/wiki/lifecycle.ts:90-111]().

### Compaction Hooks
- **onPreCompact()**: Surfaces the current page count and latest update timestamp to inform the compaction context [src/wiki/lifecycle.ts:145-164]().
- **onPostCompact()**: Provides a nudge to the agent to promote significant compaction findings to the repository `omx_wiki/` [src/wiki/lifecycle.ts:170-182]().

Sources: [src/wiki/lifecycle.ts:40-186](), [skills/wiki/SKILL.md:52-54]()

## Technical Architecture

### Natural Language Space to Code Entity Mapping

The following diagram bridges natural language inputs and skill triggers to the internal TypeScript functions and storage paths in the codebase.

Title: "Natural Language Space to Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Prompt: 'wiki query authentication'"]
        NL2["Prompt: 'wiki lint'"]
        NL3["Prompt: 'wiki ingest'"]
    end

    subgraph "MCPControlPlane"
        Server["src/mcp/wiki-server.ts"]
        Handler["handleWikiToolCallWithOptions()"]
        QueryFn["queryWiki()"]
        LintFn["lintWiki()"]
        IngestFn["ingestKnowledge()"]
    end

    subgraph "CodeEntitySpace"
        Storage["src/wiki/storage.ts"]
        Lifecycle["src/wiki/lifecycle.ts"]
        Lock["withWikiLock()"]
        Atomic["atomicWriteFileSync()"]
    end

    NL1 -->|Triggers| Server
    NL2 -->|Triggers| Server
    NL3 -->|Triggers| Server

    Server -->|Dispatches| Handler
    Handler -->|Calls| QueryFn
    Handler -->|Calls| LintFn
    Handler -->|Calls| IngestFn

    QueryFn -->|Reads| Storage
    LintFn -->|Reads| Storage
    IngestFn -->|Uses| Lock
    Lock -->|Calls| Atomic
    Atomic -->|Writes| Storage
    Lifecycle -->|Hooks| Storage
```
Sources: [src/mcp/wiki-server.ts:170-211](), [src/wiki/storage.ts:31-110](), [src/wiki/lint.ts:38-44](), [src/wiki/lifecycle.ts:40-143]()

### Concurrency and Persistence

The wiki uses a directory-based locking mechanism to ensure atomic operations during multi-agent access.

Title: "Wiki Persistence and Concurrency Model"
```mermaid
sequenceDiagram
    participant CLI as "omx wiki add"
    participant ST as "src/wiki/storage.ts"
    participant LOCK as ".wiki-lock/"
    participant FS as "Node.js fs"

    CLI->>ST: withWikiLock(root, fn)
    ST->>LOCK: mkdirSync(lockPath, {recursive: false}) [Atomic]
    Note over LOCK: Lock Acquired
    ST->>FS: atomicWriteFileSync(path, content)
    FS->>FS: write(tmpPath)
    FS->>FS: rename(tmpPath, targetPath)
    ST->>ST: updateIndexUnsafe(root)
    ST->>LOCK: rmSync(lockPath, {recursive: true, force: true})
    Note over LOCK: Lock Released
    ST-->>CLI: Operation Complete
```
Sources: [src/wiki/storage.ts:31-74](), [src/wiki/storage.ts:104-110]()

## Operations and Routing

### Routing Contract
To prevent false positives in agent routing, the system follows an explicit routing contract defined in the skill catalog:
- **Preferred Syntax**: Explicitly prefer `$wiki` or specific sub-commands in prompts [skills/wiki/SKILL.md:4-4]().
- **Verbs**: Allow clear task verbs such as `wiki query`, `wiki add`, `wiki read`, `wiki delete`, `wiki ingest`, and `wiki lint` [skills/wiki/SKILL.md:4-4]().
- **Avoidance**: Implicit activation on the bare noun `wiki` without clear command context is discouraged.

### Configuration and Setup
Wiki behavior is configured via `.omx-config.json` under the `wiki` key, defining properties such as `enabled`, `autoCapture`, `staleDays`, and `maxPageSize` [src/wiki/lifecycle.ts:22-38](), [src/wiki/lint.ts:38-44]().

Sources: [skills/wiki/SKILL.md:1-5](), [src/wiki/lifecycle.ts:22-38](), [src/wiki/lint.ts:38-44]()

---

# Page: Interactive Question and Coordinator Bridge

# Interactive Question and Coordinator Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/question-coordinator-bridge.md](docs/question-coordinator-bridge.md)
- [src/cli/__tests__/question.test.ts](src/cli/__tests__/question.test.ts)
- [src/cli/question.ts](src/cli/question.ts)
- [src/question/__tests__/deep-interview.test.ts](src/question/__tests__/deep-interview.test.ts)
- [src/question/__tests__/policy.test.ts](src/question/__tests__/policy.test.ts)
- [src/question/__tests__/renderer.test.ts](src/question/__tests__/renderer.test.ts)
- [src/question/__tests__/state.test.ts](src/question/__tests__/state.test.ts)
- [src/question/__tests__/ui.test.ts](src/question/__tests__/ui.test.ts)
- [src/question/autopilot-wait.ts](src/question/autopilot-wait.ts)
- [src/question/deep-interview.ts](src/question/deep-interview.ts)
- [src/question/policy.ts](src/question/policy.ts)
- [src/question/renderer.ts](src/question/renderer.ts)
- [src/question/state.ts](src/question/state.ts)
- [src/question/types.ts](src/question/types.ts)
- [src/question/ui.ts](src/question/ui.ts)

</details>



The interactive question subsystem provides a blocking user-prompting mechanism within `oh-my-codex`. It manages structured questionnaires (single-answerable, multi-answerable, or free-text "Other"), renders interactive terminal user interfaces (TUIs) inside tmux or TTY sessions, enforces policy guardrails (blocking worker or active execution contexts), coordinates deep-interview flows, and bridges autopilot waits via file-backed state coordination.

---

## 1. CLI Entrypoint and Argument Parsing

The question CLI surface is exposed via the `omx question` command. It supports parsing raw JSON inputs (`--input`), submitting bounded answers by ID (`--answer-question-id`), running in internal TUI rendering mode (`--ui`), and emitting machine-readable payloads (`--json`) [src/cli/question.ts:41-84]().

Arguments are parsed by `parseQuestionArgs`, which extracts flags such as `--help`, `--json`, `--ui`, `--input`, `--state-path`, `--answer-question-id`, `--answer`, and `--session-id` [src/cli/question.ts:86-171]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User/Agent Question Request"] --> B["OMX CLI Command Dispatch"]
    end
    subgraph "Code Entity Space"
      B --> C["parseQuestionArgs(args: string[])\n[src/cli/question.ts:86-171]()"]
      C --> D{"Arguments Check"}
      D -->|"--ui"| E["runQuestionUi(statePath, deps)\n[src/question/ui.ts]()"]
      D -->|"--input"| F["createQuestionRecord(...) / runOmxQuestion(...)\n[src/question/state.ts:82-122]()"]
      D -->|"--answer-question-id"| G["submitQuestionAnswerById(...)\n[src/question/state.ts]()"]
    end
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px

    Title["Figure 1.1: Question CLI Dispatch Flow"]
```
Sources: `src/cli/question.ts:41-171`

---

## 2. State Management and Persistence

Question records are stored as JSON files under session-scoped directories managed by `src/question/state.ts`. The state directory hierarchy follows `.omx/state/sessions/<session_id>/questions/<question_id>.json` [src/question/state.ts:54-70]().

Key functions managing persistence include:
- `createQuestionRecord`: Normalizes input using `normalizeQuestionInput`, generates a unique question ID (`buildQuestionId`), writes the initial record with `status: 'pending'`, and optionally emits correlation events [src/question/state.ts:82-122]() [src/question/types.ts:183-194]().
- `updateQuestionRecord`: Reads, modifies, and atomically writes the updated record back to disk [src/question/state.ts:124-133]().
- `markQuestionPrompting` and `markQuestionAnswered`: Transition question records through their lifecycle phases (`prompting`, `answered`) while handling locking via `withQuestionSubmitLock` [src/question/state.ts:135-180]().
- `submitQuestionAnswerById`: Binds answers by ID and runs validation checks against the option schema [src/question/state.ts:507-538]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Question Submission"] --> B["Create Record"]
    end
    subgraph "Code Entity Space"
      B --> C["createQuestionRecord(cwd, input, sessionId)\n[src/question/state.ts:82-122]()"]
      C --> D["normalizeQuestionInput(input)\n[src/question/types.ts:183-194]()"]
      D --> E["writeAtomic(recordPath, json)\n[src/question/state.ts:71-74]()"]
      E --> F["markQuestionAnswered(recordPath, answer)\n[src/question/state.ts:159-167]()"]
    end
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px

    Title["Figure 2.1: Question Persistence Architecture"]
```
Sources: `src/question/state.ts:54-180`, `src/question/types.ts:183-194`

---

## 3. Renderer Strategies and Window Topology

The renderer subsystem determines how the question UI is presented to the user based on execution environment signals [src/question/renderer.ts:17-136]().

Strategy selection is performed by `resolveQuestionRendererStrategy`, which evaluates:
- Test override flags (`OMX_QUESTION_TEST_RENDERER`) [src/question/renderer.ts:126]()
- Native Windows psmux bridges (`windows-psmux-shell-pane`) [src/question/renderer.ts:127]()
- Explicit host pane return bridges (`windows-console`) [src/question/renderer.ts:128]()
- Tmux presence (`inside-tmux`) [src/question/renderer.ts:129-131]()
- Interactive terminal TTY fallback (`inline-tty`) [src/question/renderer.ts:132-134]()
- Unsupported states [src/question/renderer.ts:135]()

Cleanup of pane renderers after answering is handled by `closeQuestionRenderer`, which targets specific tmux pane IDs to ensure stale prompts do not persist [src/question/renderer.ts:134-166]() [src/cli/__tests__/question.test.ts]().

Sources: `src/question/renderer.ts:17-166`

---

## 4. Interactive User Interface (UI)

The interactive TUI (`src/question/ui.ts`) renders question frames, captures keyboard inputs, and processes selections.

- `renderInteractiveQuestionFrame` and `renderQuestionWizardFrame`: Produce string frames containing option indices, labels, inline descriptions, and navigation instructions [src/question/ui.ts:90-116]() [src/cli/__tests__/question.test.ts]().
- `applyInteractiveSelectionKey`: Handles single-select cursor navigation (`up`, `down`) and multi-select toggles (`space`, `enter`), ensuring validation constraints are met before submission [src/question/ui.ts:163-220]().
- `runQuestionUi`: Manages the interactive prompt loop, raw mode settings on stdin, and writes final answers back via state records [src/question/ui.ts:400-529]().

Sources: `src/question/ui.ts:1-530`

---

## 5. Question Policy and Guardrails

Before rendering a question or allowing submission, `evaluateQuestionPolicy` verifies that the current session context is legally permitted to prompt the user [src/question/policy.ts]().

Policy checks block:
1. Worker contexts (`OMX_TEAM_WORKER` environment variable set), which throw `worker_blocked` [src/cli/__tests__/question.test.ts:69-92]() [src/question/__tests__/policy.test.ts:42-48]().
2. Canonical active team leader sessions owning execution state (`team_blocked`) [src/question/__tests__/policy.test.ts:50-80]().
3. Active execution-like workflows (`active_execution_mode_blocked`) [src/question/__tests__/policy.test.ts:81-91]().

Sources: `src/question/policy.ts`, `src/question/__tests__/policy.test.ts`

---

## 6. Deep-Interview Question Flow

Deep-interview questions integrate user inquiries directly into the autopilot interview flow using obligation trackers (`src/question/deep-interview.ts`).

- `createDeepInterviewQuestionObligation`: Initializes an enforcement obligation linked to a terminal lifecycle outcome (`askuserQuestion`) [src/question/deep-interview.ts:83-93]().
- `runDeepInterviewQuestion`: Manages the execution of questions originating from the deep-interview phase, tracking pending obligations until answered and satisfying or clearing them based on process outcomes [src/question/deep-interview.ts:1-357]() [src/question/__tests__/deep-interview.test.ts]().

Sources: `src/question/deep-interview.ts:1-358`, `src/question/__tests__/deep-interview.test.ts`

---

## 7. Coordinator Bridge and Autopilot Integration

The coordinator bridge (`src/question/autopilot-wait.ts`) synchronizes autopilot execution loops with pending user questions. When autopilot enters a deep-interview wait state, it claims waiting ownership using `claimAutopilotDeepInterviewQuestionWaiting` and monitors state files until the question record is resolved [src/cli/__tests__/question.test.ts:148-162]() [src/question/autopilot-wait.ts]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Autopilot Deep Interview Pause"] --> B["Claim Waiting State"]
    end
    subgraph "Code Entity Space"
      B --> C["claimAutopilotDeepInterviewQuestionWaiting(...)\n[src/question/autopilot-wait.ts]()"]
      C --> D["readAutopilotDeepInterviewQuestionWaitState(...)\n[src/question/autopilot-wait.ts]()"]
      D --> E["resolveAutopilotDeepInterviewQuestionWaiting(...)\n[src/question/autopilot-wait.ts]()"]
      E --> F["markQuestionAnswered(...)\n[src/question/state.ts:159-167]()"]
    end
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px

    Title["Figure 7.1: Autopilot Coordinator Bridge Flow"]
```
Sources: `src/question/autopilot-wait.ts`, `src/cli/__tests__/question.test.ts:148-162`

---

# Page: Adapt Layer and Sidecar

# Adapt Layer and Sidecar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapt.md](docs/adapt.md)
- [src/adapt/__tests__/foundation.test.ts](src/adapt/__tests__/foundation.test.ts)
- [src/adapt/__tests__/hermes.test.ts](src/adapt/__tests__/hermes.test.ts)
- [src/adapt/contracts.ts](src/adapt/contracts.ts)
- [src/adapt/hermes.ts](src/adapt/hermes.ts)
- [src/adapt/index.ts](src/adapt/index.ts)
- [src/adapt/openclaw.ts](src/adapt/openclaw.ts)
- [src/adapt/registry.ts](src/adapt/registry.ts)
- [src/cli/__tests__/adapt.test.ts](src/cli/__tests__/adapt.test.ts)
- [src/cli/adapt.ts](src/cli/adapt.ts)
- [src/hud/__tests__/resource-leak-watch.test.ts](src/hud/__tests__/resource-leak-watch.test.ts)
- [src/notifications/__tests__/dispatcher.test.ts](src/notifications/__tests__/dispatcher.test.ts)
- [src/notifications/__tests__/http-client-resource.test.ts](src/notifications/__tests__/http-client-resource.test.ts)
- [src/notifications/__tests__/http-client.test.ts](src/notifications/__tests__/http-client.test.ts)
- [src/notifications/__tests__/notifier.test.ts](src/notifications/__tests__/notifier.test.ts)
- [src/notifications/__tests__/profiles.test.ts](src/notifications/__tests__/profiles.test.ts)
- [src/notifications/dispatcher.ts](src/notifications/dispatcher.ts)
- [src/notifications/http-client.ts](src/notifications/http-client.ts)
- [src/notifications/notifier.ts](src/notifications/notifier.ts)
- [src/scripts/notify-hook/process-runner.ts](src/scripts/notify-hook/process-runner.ts)
- [src/sidecar/__tests__/resource-leak-watch.test.ts](src/sidecar/__tests__/resource-leak-watch.test.ts)
- [src/utils/sleep.ts](src/utils/sleep.ts)

</details>



The Adapt Layer (`src/adapt/`) serves as the OMX-owned surface for persistent external-agent adaptation, enabling `oh-my-codex` to interoperate with external ecosystems such as OpenClaw, Hermes, and Herdr without maintaining a bidirectional control plane or mutating external runtime internals [docs/adapt.md:1-46](). This page details the architectural contracts, target-specific provider adapters, subcommands, path resolution rules, and sidecar/tmux integration surfaces.

---

## 1. Adapt Layer Architecture and Contracts

The adapt subsystem is structured around strict capability ownership boundaries and decoupled artifact storage [docs/adapt.md:5-11](). All adapter state and reports are maintained under target-specific subdirectories (`.omx/adapters/<target>/`), ensuring isolation from core OMX state (`.omx/state/`) [docs/adapt.md:9-10]().

### Capability Ownership Model
Capabilities are categorized into three ownership tiers defined in `src/adapt/contracts.ts`:
- `omx-owned`: Artifacts and logic fully controlled by OMX (e.g., adapter paths, init execution) [src/adapt/registry.ts:25-31]().
- `shared-contract`: Interoperability schemas shared between OMX and external adapters (e.g., foundation reporting, envelope structure, planning link) [src/adapt/registry.ts:32-46]().
- `target-observed`: External evidence read directly from target configuration, environment, or state stores (e.g., gateway observation, persistent sessions) [src/adapt/registry.ts:58-90]().

```mermaid
graph TD
    subcode["src/adapt/contracts.ts"]
    subreg["src/adapt/registry.ts"]
    subidx["src/adapt/index.ts"]
    subcli["src/cli/adapt.ts"]

    CLI["omx adapt <target>"] --> subcli
    subcli --> subidx
    subidx --> subreg
    subreg --> subcode

    subidx --> |"buildAdaptEnvelope"| Env["AdaptEnvelope"]
    subidx --> |"buildAdaptProbeReport"| Probe["AdaptProbeReport"]
    subidx --> |"buildAdaptStatusReport"| Status["AdaptStatusReport"]
    subreg --> |"listAdaptTargets"| Targets["openclaw | hermes | herdr"]
```
*Figure 1: Adapt Layer Component Dispatch and Contract Flow.*

Sources: `src/adapt/contracts.ts:1-190](), `src/adapt/registry.ts:1-137](), `src/adapt/index.ts:1-125]()

---

## 2. Provider Adapters (`openclaw`, `hermes`, `herdr`)

The registry (`src/adapt/registry.ts`) defines descriptors for three primary integration targets, each implementing specialized observation and bridging logic [src/adapt/registry.ts:48-124]().

### OpenClaw Adapter
The OpenClaw adapter observes local OpenClaw configuration, environment variables (`OMX_OPENCLAW`, `OMX_OPENCLAW_CONFIG`), and gateway wiring [docs/adapt.md:12-16](). It validates hook mappings and command-gateway opt-in rules (`OMX_OPENCLAW_COMMAND=1`) [docs/adapt.md:48]().
- **Path Resolution**: `src/adapt/openclaw.ts` manages adapter config (`adapter.json`), envelopes (`envelope.json`), and probe/status reports under `.omx/adapters/openclaw/` [src/adapt/__tests__/foundation.test.ts:52-74]().

### Hermes Adapter
The Hermes adapter provides a foundation seam for reading external Hermes ACP, gateway, and persistent-session data [src/adapt/registry.ts:74-98]().
- **Evidence Discovery**: Inspects external Hermes state via `HERMES_HOME` and overrideable source roots (`OMX_ADAPT_HERMES_ROOT`) without vendoring or mutating external runtime files [docs/adapt.md:50]().

### Herdr Adapter
The Herdr adapter is an opt-in lifecycle/status bridge designed to report OMX execution and Team states to a containing Herdr pane [src/adapt/registry.ts:99-124]().
- **Pane Detection**: Detects `HERDR_ENV=1`, `HERDR_PANE_ID`, and `HERDR_SOCKET_PATH` [docs/adapt.md:54]().
- **Semantic Mapping**: Emits monotonically increasing per-source sequence numbers (`seq`) and releases authority upon reaching terminal states [docs/adapt.md:55-56](). The bridge is strictly best-effort and non-blocking [docs/adapt.md:57]().

```mermaid
graph TD
    TargetSelector["src/adapt/registry.ts:listAdaptTargets"] --> OpenClaw["openclaw adapter: src/adapt/openclaw.ts"]
    TargetSelector --> Hermes["hermes adapter: src/adapt/hermes.ts"]
    TargetSelector --> Herdr["herdr adapter: src/adapt/herdr.ts"]

    OpenClaw --> |"buildOpenClawEnvelope"| OpenClawEnv["OpenClaw Metadata & Hooks"]
    Hermes --> |"collectHermesEvidence"| HermesStore["HERMES_HOME / state.db"]
    Herdr --> |"collectHerdrEvidence"| HerdrSocket["HERDR_SOCKET_PATH / Pane API"]
```
*Figure 2: Target-Specific Provider Adapters and Evidence Collection.*

Sources: `src/adapt/registry.ts:48-124](), `src/adapt/index.ts:15-39](), `docs/adapt.md:12-59]()

---

## 3. Subcommands and Execution Flow

The adapt command surface provides five core subcommands implemented across `src/adapt/index.ts` and target modules [docs/adapt.md:7]().

| Subcommand | Function (`src/adapt/index.ts`) | Action Description |
| :--- | :--- | :--- |
| `probe` | `buildAdaptProbeReport()` / `buildAdaptProbeReportForTarget()` | Gathers local runtime and environment evidence, producing a structured probe report [src/adapt/index.ts:126-182](). |
| `status` | `buildAdaptStatusReport()` / `buildAdaptStatusReportForTarget()` | Evaluates initialization state, configuration presence, and runtime health [src/adapt/index.ts:184-236](). |
| `init` | `initAdaptFoundation()` / target initializers | Materializes OMX-owned adapter foundation files under `.omx/adapters/<target>/` (previewed unless `--write` is specified) [src/adapt/__tests__/foundation.test.ts:115-127](). |
| `envelope` | `buildAdaptEnvelope()` / `buildAdaptEnvelopeForTarget()` | Generates a unified communication envelope linking planning artifacts (PRDs and test specs) with target metadata [src/adapt/__tests__/foundation.test.ts:76-97](). |
| `doctor` | `buildOpenClawDoctorReport()` / target diagnostics | Scans for configuration anomalies, missing permissions, or invalid hook wiring. |

### Path Resolution Utilities
Path derivation is centralized in `src/adapt/paths.ts` (tested in `src/adapt/__tests__/foundation.test.ts`):
```typescript
export interface AdaptPathSet {
  adapterRoot: string;      // .omx/adapters/<target>
  configPath: string;       // .omx/adapters/<target>/adapter.json
  envelopePath: string;     // .omx/adapters/<target>/envelope.json
  reportsDir: string;       // .omx/adapters/<target>/reports
  probeReportPath: string;  // .omx/adapters/<target>/reports/probe.json
  statusReportPath: string; // .omx/adapters/<target>/reports/status.json
}
```
[src/adapt/contracts.ts:38-45](), [src/adapt/__tests__/foundation.test.ts:52-74]()

Sources: `src/adapt/contracts.ts:38-45](), `src/adapt/index.ts:80-236](), `src/adapt/__tests__/foundation.test.ts:52-165]()

---

## 4. Sidecar, Render, and tmux Surface

The sidecar collector, render pipeline, and tmux interaction surfaces operate concurrently with agent execution to aggregate telemetry and maintain display state.

### Sidecar Collector & Render Surface
- **Collector**: Gathers metrics, process identities, and resource utilization from active worker panes and MCP servers.
- **Render Pipeline**: Serializes aggregated state into structured formats consumed by the HUD or external integrations.
- **tmux Integration**: Manages pane splitting, authority leases, and capture-pane buffers. Subprocess execution for tmux interactions utilizes robust timeout handling and process cleanup (e.g., `runProcess` in `src/scripts/notify-hook/process-runner.ts`) [src/scripts/notify-hook/process-runner.ts:7-75]().

```mermaid
graph TD
    tmux["tmux Session / Panes"] --> |"capture-pane / IPC"| Collector["Sidecar Collector"]
    Collector --> |"Aggregate Metrics"| StateStore[".omx/state/"]
    StateStore --> |"Render Pipeline"| HUD["HUD & UI Surface"]
    Subproc["src/scripts/notify-hook/process-runner.ts"] --> |"Spawn & Timeout Guard"| tmux
```
*Figure 3: Sidecar Collector, Render, and tmux Interaction Surface.*

Sources: `src/scripts/notify-hook/process-runner.ts:7-75]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [RELEASE_BODY.md](RELEASE_BODY.md)
- [docs/qa/release-readiness-0.16.1.md](docs/qa/release-readiness-0.16.1.md)
- [docs/release-notes-0.16.1.md](docs/release-notes-0.16.1.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/oh-my-codex/.codex-plugin/plugin.json](plugins/oh-my-codex/.codex-plugin/plugin.json)

</details>



## Purpose and Scope

This page documents the technical implementation of the VS Code extension subsystem located in `packages/vscode-extension` and bridged via `src/vscode`. The extension serves as the primary integrated development environment (IDE) interface for `oh-my-codex` (`omx`), providing a native chat protocol, interactive chat store and view components, session management and transcript rendering, workspace status monitoring, and the core IDE bridge communication layer.

Sources: [`package.json:1-97`](), [`plugins/oh-my-codex/.codex-plugin/plugin.json:1-31`]()

---

## Architecture and Subsystems

The VS Code extension bridges the natural language interactions of developers inside the editor with the multi-agent orchestration capabilities of the `omx` CLI and runtime. 

```mermaid
graph TD
    UserQuery["UserNaturalLanguagePrompt"] --> ChatView["ChatViewProvider"]
    ChatView --> ChatProtocol["ChatProtocolHandler"]
    ChatProtocol --> ChatStore["ChatStoreManager"]
    ChatStore --> SessionManager["SessionManager"]
    SessionManager --> VscodeBridge["SrcVscodeBridge"]
    VscodeBridge --> WorkspaceStatus["WorkspaceStatusProvider"]
```

Sources: [`package.json:1-22`](), [`plugins/oh-my-codex/.codex-plugin/plugin.json:20-31`]()

### Chat Protocol and Store

The chat protocol defines the message serialization, streaming event envelopes, and bidirectional communication schemas between the VS Code extension webview UI and the background extension host daemon. 
* **Chat Protocol**: Handles message formatting, command translation, and error propagation.
* **Chat Store**: Manages persistent conversation history, optimistic UI updates, and synchronization with local session states.

Sources: [`package.json:1-35`](), [`plugins/oh-my-codex/.codex-plugin/plugin.json:1-31`]()

### Session Manager, Transcripts, and Workspace Status

```mermaid
graph LR
    ExtensionHost["ExtensionHostDaemon"] --> SessionManager["SessionManager"]
    SessionManager --> TranscriptRenderer["TranscriptRenderer"]
    SessionManager --> WorkspaceStatus["WorkspaceStatusProvider"]
    WorkspaceStatus --> StatusBar["VscodeStatusBar"]
```

Sources: [`package.json:1-35`](), [`Cargo.toml:1-11`]()

* **Session Manager**: Tracks active Codex execution threads, session tokens, and metadata binding leases.
* **Transcript Viewer**: Renders structured conversation transcripts, tool outputs, and agent handoff records into readable markdown and JSON representations.
* **Workspace Status**: Monitors repository state, `.omx/` directory configurations, active workflow modes (such as Ralph or Team execution), and updates the VS Code status bar.

Sources: [`CHANGELOG.md:1-30`](), [`package.json:1-35`]()

### The `src/vscode` Bridge

The `src/vscode` bridge acts as the inter-process communication (IPC) layer linking the extension host to the core `omx` CLI binary and background runtime services. It normalizes environment variables, manages spawn lifecycles for underlying Rust and Node processes, and routes telemetry and notification events.

Sources: [`package.json:1-35`](), [`plugins/oh-my-codex/.codex-plugin/plugin.json:1-31`]()

---

# Page: Development, CI and Release

# Development, CI and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/dev-merge-issue-close.cjs](.github/scripts/dev-merge-issue-close.cjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/dev-merge-issue-close.yml](.github/workflows/dev-merge-issue-close.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [COVERAGE.md](COVERAGE.md)
- [crates/omx-runtime/src/lease_mutex.rs](crates/omx-runtime/src/lease_mutex.rs)
- [docs/_config.yml](docs/_config.yml)
- [docs/prs/dev-ci-slowness-cleanup.md](docs/prs/dev-ci-slowness-cleanup.md)
- [docs/qa/release-readiness-0.21.5.md](docs/qa/release-readiness-0.21.5.md)
- [docs/release-notes-0.21.5.md](docs/release-notes-0.21.5.md)
- [plugins/oh-my-codex/hooks/codex-native-hook.mjs](plugins/oh-my-codex/hooks/codex-native-hook.mjs)
- [plugins/oh-my-codex/hooks/hooks.json](plugins/oh-my-codex/hooks/hooks.json)
- [plugins/oh-my-codex/templates/AGENTS.md](plugins/oh-my-codex/templates/AGENTS.md)
- [src/catalog/__tests__/plugin-bundle-ssot.test.ts](src/catalog/__tests__/plugin-bundle-ssot.test.ts)
- [src/cli/__tests__/codex-plugin-layout.test.ts](src/cli/__tests__/codex-plugin-layout.test.ts)
- [src/cli/__tests__/package-bin-contract.test.ts](src/cli/__tests__/package-bin-contract.test.ts)
- [src/cli/__tests__/plugin-cache-stale-lock.test.ts](src/cli/__tests__/plugin-cache-stale-lock.test.ts)
- [src/cli/__tests__/plugin-cache-symlink-provenance-3552.test.ts](src/cli/__tests__/plugin-cache-symlink-provenance-3552.test.ts)
- [src/cli/__tests__/plugin-launcher-provenance-3558.test.ts](src/cli/__tests__/plugin-launcher-provenance-3558.test.ts)
- [src/cli/__tests__/plugin-skill-contract-links.test.ts](src/cli/__tests__/plugin-skill-contract-links.test.ts)
- [src/cli/__tests__/sparkshell-packaging.test.ts](src/cli/__tests__/sparkshell-packaging.test.ts)
- [src/cli/plugin-marketplace.ts](src/cli/plugin-marketplace.ts)
- [src/ralplan/advisory-postconditions.ts](src/ralplan/advisory-postconditions.ts)
- [src/scripts/__tests__/run-test-files.test.ts](src/scripts/__tests__/run-test-files.test.ts)
- [src/scripts/generate-catalog-docs.ts](src/scripts/generate-catalog-docs.ts)
- [src/scripts/run-test-files.ts](src/scripts/run-test-files.ts)
- [src/scripts/sync-plugin-mirror.ts](src/scripts/sync-plugin-mirror.ts)
- [src/scripts/test-sparkshell.ts](src/scripts/test-sparkshell.ts)
- [src/state/__tests__/mode-binding-lease.test.ts](src/state/__tests__/mode-binding-lease.test.ts)
- [src/state/__tests__/pinned-atomic-file.test.ts](src/state/__tests__/pinned-atomic-file.test.ts)
- [src/state/__tests__/skill-active-exact-session-transaction.test.ts](src/state/__tests__/skill-active-exact-session-transaction.test.ts)
- [src/state/mode-binding-lease-helper.ts](src/state/mode-binding-lease-helper.ts)
- [src/state/mode-binding-lease.ts](src/state/mode-binding-lease.ts)
- [src/state/pinned-atomic-file.ts](src/state/pinned-atomic-file.ts)
- [src/team/__tests__/orchestrator.test.ts](src/team/__tests__/orchestrator.test.ts)
- [src/team/orchestrator.ts](src/team/orchestrator.ts)
- [src/verification/__tests__/ci-rust-gates.test.ts](src/verification/__tests__/ci-rust-gates.test.ts)
- [src/verification/__tests__/ci-trusted-publish.test.ts](src/verification/__tests__/ci-trusted-publish.test.ts)
- [src/verification/__tests__/dev-merge-issue-close-workflow.test.ts](src/verification/__tests__/dev-merge-issue-close-workflow.test.ts)
- [src/verification/__tests__/explore-harness-release-workflow.test.ts](src/verification/__tests__/explore-harness-release-workflow.test.ts)
- [src/verification/__tests__/pr-check-workflow.test.ts](src/verification/__tests__/pr-check-workflow.test.ts)
- [src/verification/__tests__/publish-npm-manual-retired.test.ts](src/verification/__tests__/publish-npm-manual-retired.test.ts)

</details>



This page documents the development workflow, test infrastructure, CI/CD pipelines, plugin mirror synchronization, release validation, and contribution patterns for the `oh-my-codex` codebase.

---

## Development Workflow and Architecture

The project employs a hybrid architecture combining a TypeScript/Node.js orchestration and CLI layer with high-performance native Rust components (`omx-api`, `omx-explore`, `omx-mux`, `omx-runtime-core`, `omx-runtime`, `omx-sparkshell`). Build, test, and verification tasks are orchestrated via npm scripts defined in `package.json` [src/cli/__tests__/package-bin-contract.test.ts:1-70]().

### Core Build and Script Contracts

| Script Name | Underlying Command / Target | Role / Purpose |
|-------------|----------------------------|----------------|
| `build` | `tsc` | Compiles TypeScript source files under `src/` into JavaScript modules in `dist/` [src/cli/__tests__/package-bin-contract.test.ts:39-40]() |
| `build:explore:release` | `node dist/scripts/build-explore-harness.js` | Bundles the native explore harness for distribution [src/cli/__tests__/package-bin-contract.test.ts:42]() |
| `sync:plugin` | `node dist/scripts/sync-plugin-mirror.js` | Synchronizes skills, hooks, and bundle assets into the local Codex plugin mirror [src/cli/__tests__/package-bin-contract.test.ts:46]() |
| `verify:plugin-bundle` | `node dist/scripts/sync-plugin-mirror.js --check` | Enforces structural bundle parity between source registries and `plugins/oh-my-codex` [src/cli/__tests__/package-bin-contract.test.ts:47-48]() |
| `verify:native-agents` | `node dist/scripts/verify-native-agents.js` | Validates agent catalog manifests and prompt inventory completeness [src/cli/__tests__/package-bin-contract.test.ts:49]() |

**Diagram: Hybrid Development & Code Execution Flow**
```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        DevPrompt["Developer Code Edit"]
        TestExec["Local Test Execution"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        TSSource["src/**/*.ts"] -->|"tsc / npm run build"| TSDist["dist/**/*.js"]
        RustSource["crates/**/*.rs"] -->|"cargo build"| NativeBin["bin/native/ / target/"]
        
        TSTestRunner["src/scripts/run-test-files.ts"] -->|"node --test"| TSDist
        PluginSync["src/scripts/sync-plugin-mirror.ts"] -->|"syncs"| PluginMirror["plugins/oh-my-codex/"]
    end

    DevPrompt --> TSSource
    DevPrompt --> RustSource
    TSDist --> TestExec
    NativeBin --> TestExec
```
Sources: [src/cli/__tests__/package-bin-contract.test.ts:27-70](), [src/scripts/sync-plugin-mirror.ts:1-20]()

---

## Test Infrastructure and Verification Gates

The testing harness relies on Node.js native test runner (`node:test`) with strict assertions (`node:assert/strict`), alongside Cargo's workspace test suite [src/cli/__tests__/codex-plugin-layout.test.ts:1-3], [src/verification/__tests__/ci-rust-gates.test.ts:1-6]. Test execution is managed by per-file process isolation wrappers [src/scripts/run-test-files.ts:1-150]().

### Critical Verification Gates

1. **Package Bin Contract**: Validates that `package.json` exposes `{ bin: { omx: 'dist/cli/omx.js' } }` and avoids hardcoding platform-specific native binary paths into npm package tarballs [src/cli/__tests__/package-bin-contract.test.ts:27-40]().
2. **Team & State Critical Coverage**: Enforces minimum test coverage thresholds (e.g., lines ≥ 78%, functions ≥ 90%, branches ≥ 70%, statements ≥ 78%) for core modules via `c8` (`dist/team/**/*.js` and `dist/state/**/*.js`) [src/cli/__tests__/package-bin-contract.test.ts:64-70]().
3. **Plugin Boundary Validation**: Ensures plugin manifests (`plugins/oh-my-codex/.codex-plugin/plugin.json`), hook launchers (`plugins/oh-my-codex/hooks/codex-native-hook.mjs`), and marketplace bindings remain strictly synchronized [src/cli/__tests__/package-bin-contract.test.ts:84-86]().

**Diagram: Test Execution & Coverage Gate Architecture**
```mermaid
graph TD
    subgraph Natural_Language_Space ["Verification Policy"]
        QualityGate["Team Critical Coverage Gate"]
        PluginGate["Plugin Boundary Gate"]
    end

    subgraph Code_Entity_Space ["Test & Coverage Entities"]
        TestScript["src/scripts/run-test-files.ts"] -->|"executes"| TestFiles["dist/**/*.test.js"]
        C8Engine["c8 --check-coverage"] -->|"inspects"| TeamDist["dist/team/**/*.js"]
        C8Engine -->|"inspects"| StateDist["dist/state/**/*.js"]
        PluginTest["src/cli/__tests__/codex-plugin-layout.test.ts"] -->|"asserts"| PluginMirrorScript["src/scripts/sync-plugin-mirror.ts"]
    end

    QualityGate --> C8Engine
    PluginGate --> PluginTest
```
Sources: [src/cli/__tests__/package-bin-contract.test.ts:56-86](), [src/cli/__tests__/codex-plugin-layout.test.ts:1-170](), [src/scripts/run-test-files.ts:1-150]()

---

## Continuous Integration (CI) Workflows & Lane Detection

The CI workflow [.github/workflows/ci.yml:1-1024] uses an intelligent diff-classification engine to optimize test execution on pull requests and pushes [.github/workflows/ci.yml:24-181].

### Path Classification Rules
An inline Node.js classifier analyzes changed files (`changed-files.tsv`) to activate specific test lanes [.github/workflows/ci.yml:96-181]:
- **Docs (`isDocs`)**: Matches `docs/`, `missions/`, and top-level markdown guidelines [.github/workflows/ci.yml:126-131]().
- **TypeScript (`isTs`)**: Matches `src/` TypeScript sources, compat fixtures, and playground bundles [.github/workflows/ci.yml:133-137]().
- **Rust (`isRust`)**: Matches `crates/`, `Cargo.lock`, and `Cargo.toml` [.github/workflows/ci.yml:139-141]().
- **Native (`isNative`)**: Matches `dist-workspace.toml` and native crates (`omx-api`, `omx-explore`, `omx-mux`, `omx-runtime`, `omx-sparkshell`) [.github/workflows/ci.yml:143-146]().
- **Shared Config (`isSharedConfig`)**: Matches GitHub workflows, prompt templates, skills, Biome configs, and package manifests [.github/workflows/ci.yml:148-160]().
- **GJC Planning Evidence (`isGjcPlanningEvidence`)**: Bypasses full-suite test triggers for benign runtime artifacts under `.gjc/plans/`, `.gjc/ultragoal/`, or quality gates [.github/workflows/ci.yml:162-166]().

Sources: [.github/workflows/ci.yml:24-181](), [src/verification/__tests__/ci-rust-gates.test.ts:36-160]()

---

## Plugin Mirror Synchronization and Verification

The `oh-my-codex` CLI and plugin distribution system maintain a mirror of skills, prompt templates, and hook rosters inside `plugins/oh-my-codex/` [src/scripts/sync-plugin-mirror.ts:1-186].

### Plugin Bundle Synchronizer
- **Script Entry Point**: `src/scripts/sync-plugin-mirror.ts` [src/cli/__tests__/codex-plugin-layout.test.ts:147]()
- **Launcher Contract**: Verifies that `plugins/oh-my-codex/hooks/codex-native-hook.mjs` contains the required contract markers (`omx-plugin-hook-launcher:v1` and `omx-plugin-hook-routing-only:v1`) and lacks prohibited runtime side-effects [src/scripts/sync-plugin-mirror.ts:60-163]().
- **Skill Mirror Assertion**: Validates skill mirrors via `assertSkillMirror` and `compareSkillMirror` against the canonical skill catalog [src/scripts/sync-plugin-mirror.ts:13-15]().

Sources: [src/scripts/sync-plugin-mirror.ts:1-226](), [src/cli/__tests__/codex-plugin-layout.test.ts:137-182]()

---

## Release Infrastructure and QA Readiness

Releases are governed by `.github/workflows/release.yml` and triggered by version tags matching `v*` [.github/workflows/release.yml:1-272].

### Release Pipeline Stages
1. **Version Sync (`verify-version-sync`)**: Asserts that `package.json`, workspace `Cargo.toml`, individual crate manifests (`crates/*/Cargo.toml`), and the release tag are mutually synchronized and that the tag is an ancestor of `origin/main` [.github/workflows/release.yml:20-101]().
2. **Native Compilation (`build-native`)**: Cross-compiles native crates across matrix targets (`x86_64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-gnu`, `aarch64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-pc-windows-msvc`) using `cargo-dist` [.github/workflows/release.yml:102-163]().
3. **Publishing & OIDC Attestation (`publish-native-assets`)**: Generates release manifests, attaches assets via `softprops/action-gh-release`, and dispatches trusted OIDC-based npm publishing with SLSA provenance [docs/qa/release-readiness-0.21.5.md:34-36]().

Sources: [.github/workflows/release.yml:1-272](), [docs/qa/release-readiness-0.21.5.md:1-52]()

---

## Contribution Patterns and Document Refresh Rules

Contributions must follow established testing, commit messaging, and documentation refresh protocols outlined in `CONTRIBUTING.md` [CONTRIBUTING.md:1-170].

### Local Pre-Deploy Verification
Contributors must execute the verification sequence locally before opening a pull request targeting `dev` [CONTRIBUTING.md:58-70]:
```bash
npm ci
npm run lint
npm run check:no-unused
npx tsc --noEmit
npm test
```

### Document-Refresh Enforcement
OMX features an agent-and-contributor document-refresh warning helper for spec-driven changes. Modifying core subsystems requires updating corresponding documentation or including an explicit bypass acknowledgement in the commit message [CONTRIBUTING.md:100-134]:
- **Native Hooks (`src/scripts/codex-native-hook.ts`, etc.)** → Refresh `docs/codex-native-hooks.md` [CONTRIBUTING.md:110-113]().
- **CLI / Operator Logic (`src/cli/**`)** → Refresh `README.md` or getting started guides [CONTRIBUTING.md:116-117]().
- **Prompt Guidance (`src/hooks/**`)** → Refresh `docs/prompt-guidance-contract.md` [CONTRIBUTING.md:118-119]().
- **Explicit Bypass**: `Document-refresh: not-needed | <reason>` [CONTRIBUTING.md:129-134]().

Sources: [CONTRIBUTING.md:1-169]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agents.html](docs/agents.html)
- [docs/getting-started.html](docs/getting-started.html)
- [docs/index.html](docs/index.html)
- [omx-capabilities.lock.json](omx-capabilities.lock.json)
- [prompts/executor.md](prompts/executor.md)
- [prompts/explore-harness.md](prompts/explore-harness.md)
- [prompts/explore.md](prompts/explore.md)
- [prompts/qa-tester.md](prompts/qa-tester.md)
- [prompts/verifier.md](prompts/verifier.md)
- [skills/team/SKILL.md](skills/team/SKILL.md)
- [skills/worker/SKILL.md](skills/worker/SKILL.md)
- [src/hooks/__tests__/prompt-guidance-contract.test.ts](src/hooks/__tests__/prompt-guidance-contract.test.ts)
- [src/team/__tests__/worker-bootstrap.test.ts](src/team/__tests__/worker-bootstrap.test.ts)
- [src/team/worker-bootstrap.ts](src/team/worker-bootstrap.ts)
- [templates/AGENTS.md](templates/AGENTS.md)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used throughout the **oh-my-codex (OMX)** codebase. It serves as a reference for onboarding engineers to understand internal nomenclature, data models, and implementation details.

## Core Concepts

### AGENTS.md
The top-level operating contract for an OMX-managed workspace [templates/AGENTS.md:8-11](). It defines the authority model, delegation rules, and operating principles that govern all agent behavior. It uses XML-like tags to structure guidance for the LLM, including sections for `<operating_principles>` and `<delegation_rules>` [templates/AGENTS.md:22-47](). During setup, OMX ensures user-authored guidance in this file is managed safely.
- **Sources:** [templates/AGENTS.md:1-47]()

### Team Mode
A multi-agent execution environment where a leader agent coordinates multiple worker agents across parallel `tmux` panes [skills/team/SKILL.md:3-10](). Team mode uses a file-based state system to track tasks, claims, and worker heartbeats [skills/team/SKILL.md:25-26](). It supports isolation through git worktrees to prevent workspace contamination and coordinate parallel progress.
- **Sources:** [skills/team/SKILL.md:1-35]()

### MCP (Model Context Protocol)
A standardized protocol used by OMX to provide tools and resources to agents. OMX implements several MCP servers, including the State Server for managing workflow persistence and the Team Server for programmatic worker spawning and status monitoring. Servers are managed via a bootstrap system that handles lifecycle and process cleanup.
- **Sources:** [docs/index.html:68-68]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Auto-Nudge** | A background mechanism that detects when an agent is stalling and injects commands to proceed. | [src/team/__tests__/worker-bootstrap.test.ts:1-30]() |
| **Claim** | An exclusive lock on a `TeamTask` acquired by a worker to prevent concurrent execution. | [src/team/worker-bootstrap.ts:86-90]() |
| **Dispatch** | Routing a message or instruction to a specific worker's inbox or mailbox via `tmux`. | [src/team/worker-bootstrap.ts:75-84]() |
| **HUD (Heads-Up Display)** | A dedicated `tmux` pane showing real-time status of the team, managed by `omx hud`. | [docs/index.html:75-77]() |
| **Madmax** | A launch flag (`--madmax`) that maps to Codex CLI approval bypass for high-velocity execution. | [README.md:77-78]() |
| **Ralph** | A persistence-first workflow mode (`omx ralph`) that ensures task completion through iteration. | [docs/getting-started.html:55-58]() |
| **Ralplan** | A planning-first gate that redirects underspecified prompts to a consensus planning phase. | [templates/AGENTS.md:59-61]() |
| **Sparkshell** | A native utility (`omx sparkshell`) used to summarize large outputs for agent consumption. | [omx-capabilities.lock.json:141-142]() |
| **Ultragoal** | A mode (`$ultragoal`) that turns launches into durable Codex goals with validation ledgers. | [skills/team/SKILL.md:37-43]() |
| **Worktree Mode** | A team strategy where workers operate in isolated git worktrees to prevent workspace pollution. | [src/team/worker-bootstrap.ts:136-147]() |

**Sources:** [README.md:70-78](), [templates/AGENTS.md:56-68](), [src/team/worker-bootstrap.ts:51-117]()

---

## System Architecture Diagrams

### From Natural Language to Code Entities (Team Execution Launch)
This diagram illustrates how high-level team natural language requests map to specific functions and state initialization routines in the TypeScript layer.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""$team implement auth workflow"""]
        B[""omx team 3:executor 'task'"""]
    end

    subgraph "CodeEntitySpace"
        C["teamCommand()"]
        D["writeTeamWorkerInstructionsFile()"]
        E["generateWorkerRootAgentsContent()"]
        F["writeWorkerWorktreeRootAgentsFile()"]
    end

    subgraph "PersistenceSpace"
        G[".omx/state/team/config.json"]
        H[".omx/state/team/manifest.v2.json"]
        I[".omx/state/team/tasks/task-1.json"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```
**Sources:** [skills/team/SKILL.md:14-26](), [src/team/worker-bootstrap.ts:51-157]()

### From Natural Language to Code Entities (Worker Claim and Task Lifecycle)
This diagram shows how worker instructions and natural language signals translate into claim-safe API calls and task transitions within the worker runtime.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A[""worker reads inbox"""]
        B[""worker claims task"""]
    end

    subgraph "CodeEntitySpace"
        C["generateWorkerRootAgentsContent()"]
        D["buildWorkerRootAgentsContent()"]
        E["omx team api claim-task"]
        F["omx team api transition-task-status"]
    end

    subgraph "PersistenceSpace"
        G["workers/worker-1/inbox.md"]
        H["tasks/task-<id>.json"]
        I["workers/worker-1/status.json"]
    end

    A --> C
    C --> D
    D --> G
    B --> E
    E --> H
    H --> F
    F --> I
```
**Sources:** [src/team/worker-bootstrap.ts:51-117](), [skills/worker/SKILL.md:19-44]()

---

## State & Data Objects

### TeamTask
The atomic unit of work in Team Mode.
- **Implementation:** Managed via task JSON files in the team state root [src/team/worker-bootstrap.ts:25-26]().
- **Key Fields:** Tracked via `task_id`, `status` (e.g., `pending`, `in_progress`, `completed`, `failed`), `claim_token`, and result evidence [src/team/worker-bootstrap.ts:86-90]().
- **Sources:** [src/team/worker-bootstrap.ts:25-36]()

### TeamConfig
The metadata and configuration schema for an active multi-agent session.
- **Implementation:** Stored in team configuration files and resolved through environment variables like `OMX_TEAM_STATE_ROOT` [src/team/worker-bootstrap.ts:17-18]().
- **Key Fields:** Contains worker mappings, team name, leader current working directory (`leaderCwd`), and worktree root paths [src/team/worker-bootstrap.ts:58-70]().
- **Sources:** [src/team/worker-bootstrap.ts:51-70]()

### TeamPhase
The operational state of the team orchestrator and workers.
- **Values:** Governed by lifecycle states such as initialization, ACK, task claiming, execution loop, verification, and shutdown [skills/worker/SKILL.md:21-43]().
- **Sources:** [skills/worker/SKILL.md:19-47]()

---

## Native Components

| Component | Description | Source |
|:---|:---|:---|
| `omx-explore-harness` | A Rust-based harness for high-speed codebase exploration and sandboxed shell execution. | [omx-capabilities.lock.json:53-53]() |
| `omx-sparkshell` | A native utility for summarizing terminal output and executing shell commands. | [omx-capabilities.lock.json:141-142]() |
| `omx-runtime-core` | Core primitives for authority management and team orchestration. | [README.md:1-10]() |

**Sources:** [README.md:1-42](), [omx-capabilities.lock.json:50-145]()
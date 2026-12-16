<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 1 Overview · fetched 2026-11-19 -->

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


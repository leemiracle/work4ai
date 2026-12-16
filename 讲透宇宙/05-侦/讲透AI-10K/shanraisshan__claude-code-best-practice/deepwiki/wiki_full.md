# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



## Purpose

This wiki documents the **claude-code-best-practice** repository, a comprehensive reference implementation demonstrating production-grade patterns, configurations, and workflows for Claude Code development [README.md:1-7](). The repository serves as both a learning resource and a working example of the Command → Agent → Skill orchestration pattern, hierarchical configuration management, and extensibility mechanisms [README.md:22-37](), [CLAUDE.md:5-7]().

For quick setup instructions, see **Getting Started**. For deep dives into individual concepts, see **Core Concepts**, **Configuration System**, and **Architecture Patterns**.

**Sources:** [README.md:1-8](), [CLAUDE.md:5-7]()

## What This Repository Provides

The `claude-code-best-practice` repository is a fully functional Claude Code project that demonstrates:

- **80+ built-in slash commands** and custom command implementations for workflow orchestration [best-practice/claude-commands.md:39-41](), [README.md:27]().
- **5 official agent types** (including `general-purpose`, `Explore`, `Plan`, `statusline-setup`, and `claude-code-guide`) plus custom agents with isolated contexts and persistent memory [best-practice/claude-subagents.md:40-49](), [README.md:26]().
- **9 official bundled skills** (including `simplify`, `batch`, `debug`, `loop`, `claude-api`, `fewer-permission-prompts`, `run`, `verify`, and `run-skill-generator`) [best-practice/claude-skills.md:39-51]().
- **Hierarchical settings** with a 5-level precedence model (Managed > CLI > local > project > user) [best-practice/claude-settings.md:32-43]().
- **Hooks system** with 17+ lifecycle events (such as `PreToolUse`, `SessionStart`, `PostToolUse`) for deterministic automation [best-practice/claude-settings.md:6](), [CLAUDE.md:43]().
- **MCP server integration** connecting to external tools via `.claude/settings.json` and `.mcp.json` [README.md:31]().
- **Memory systems** using `CLAUDE.md` files, `.claude/rules/` for path-scoped instructions, and agent-specific memory [README.md:35](), [CLAUDE.md:94-95]().
- **Real-world workflows** including the Weather Orchestrator, Presentation Curator, and self-evolution patterns [CLAUDE.md:11-18](), [CLAUDE.md:33-35]().

The repository is actively maintained with self-evolving documentation agents that detect drift and maintain accuracy across versions [best-practice/claude-settings.md:3-6](), [changelog/best-practice/claude-settings/changelog.md:13-64]().

**Sources:** [README.md:22-53](), [best-practice/claude-settings.md:3-51](), [CLAUDE.md:5-82](), [best-practice/claude-commands.md:39-41](), [best-practice/claude-subagents.md:40-49](), [best-practice/claude-skills.md:39-51]()

## Repository Architecture

### Directory Structure Mapping

The following diagram maps conceptual systems to their physical locations in the repository:

**Repository Map: Logic to Code Entities**

```mermaid
graph TB
    subgraph [".claude/_Directory"]
        commands["commands/<br/>weather-orchestrator.md<br/>Custom workflow commands"]
        agents["agents/<br/>presentation-vibe-coding.md<br/>Sub-agent definitions"]
        skills["skills/<br/>weather-fetcher/SKILL.md<br/>Knowledge modules"]
        hooks["hooks/<br/>scripts/hooks.py<br/>Event-driven handlers"]
        settings["settings.json<br/>Project configuration"]
        settingsLocal["settings.local.json<br/>Personal overrides"]
        rules["rules/<br/>presentation.md<br/>Modular instructions"]
    end
    
    subgraph ["Root_Directory"]
        claudemd["CLAUDE.md<br/>Project memory"]
        mcpjson[".mcp.json<br/>MCP server config"]
        readme["README.md<br/>Entry point"]
    end
    
    subgraph ["Best_Practice_Docs"]
        bpSettings["best-practice/claude-settings.md"]
        bpMemory["best-practice/claude-memory.md"]
        bpCommands["best-practice/claude-commands.md"]
        bpAgents["best-practice/claude-subagents.md"]
        bpSkills["best-practice/claude-skills.md"]
    end
    
    subgraph ["Workflow_Examples"]
        orchestration["orchestration-workflow/<br/>weather.svg<br/>output.md"]
        presentation["presentation/<br/>vibe-coding-to-agentic-engineering/"]
    end
    
    commands --> orchestration
    agents --> presentation
    skills --> orchestration
    settings --> bpSettings
    claudemd --> bpMemory
    rules --> agents
    
    readme --> commands
    readme --> agents
    readme --> skills
```

**Sources:** [README.md:22-37](), [CLAUDE.md:9-46](), [.claude/rules/presentation.md:1-16]()

### Configuration Hierarchy

The repository demonstrates the complete 5-level settings precedence model [best-practice/claude-settings.md:32-43](), [CLAUDE.md:75-82]():

| Precedence | File/Source | Scope | Git Tracked | Description |
|------------|-------------|-------|-------------|-------------|
| 1 (Highest) | **Managed settings** | Organization | N/A | `managed-settings.json`, MDM profiles (plist), or Registry policies. Cannot be overridden [best-practice/claude-settings.md:38-51](). |
| 2 | **CLI arguments** | Session | N/A | Temporary single-session overrides (e.g., `--model`, `--agent`) [best-practice/claude-settings.md:39](). |
| 3 | `.claude/settings.local.json` | Project | No | Personal project-specific settings (git-ignored) [best-practice/claude-settings.md:40](). |
| 4 | `.claude/settings.json` | Project | Yes | Team-shared settings committed to the repo [best-practice/claude-settings.md:41](). |
| 5 (Lowest) | `~/.claude/settings.json` | User | N/A | Global personal defaults for the user [best-practice/claude-settings.md:42](). |

**Sources:** [best-practice/claude-settings.md:32-51](), [CLAUDE.md:75-82]()

## Core Orchestration Pattern

### Command → Agent → Skill Flow

The repository demonstrates the fundamental orchestration pattern where commands coordinate agents and skills [CLAUDE.md:11-18]():

**Workflow Entity Interaction Diagram**

```mermaid
graph LR
    User["User types<br/>/weather-orchestrator"]
    Cmd["weather-orchestrator.md<br/>Command<br/>(.claude/commands/)"]
    Agent["weather-agent.md<br/>Agent<br/>(.claude/agents/)"]
    AgentSkill["weather-fetcher/SKILL.md<br/>Agent Skill<br/>(preloaded into agent)"]
    StandaloneSkill["weather-svg-creator/SKILL.md<br/>Standalone Skill<br/>(invoked via Skill tool)"]
    API["Open-Meteo API"]
    Output["weather.svg<br/>output.md"]
    
    User --> Cmd
    Cmd -->|"1. AskUserQuestion tool"| User
    Cmd -->|"2. Agent tool<br/>(spawn subagent)"| Agent
    Cmd -->|"3. Skill tool<br/>(invoke skill)"| StandaloneSkill
    
    Agent -.->|"Preloaded via skills: field"| AgentSkill
    Agent -->|"WebFetch tool"| API
    StandaloneSkill -->|"Write tool"| Output
```

**Execution Flow:**

1. **Command** ([.claude/commands/weather-orchestrator.md:1-59]()) orchestrates the workflow, handling user interaction and positional arguments.
2. **Agent** ([.claude/agents/presentation-claude-gemini.md:1-112]()) executes domain-specific tasks in an isolated context. In v2.1.63, the `Task` tool was renamed to `Agent` [changelog/best-practice/claude-subagents/changelog.md:29-30]().
3. **Agent Skill** provides domain knowledge, preloaded into the agent context via the `skills:` frontmatter field [best-practice/claude-subagents.md:28]().
4. **Standalone Skill** ([.claude/skills/weather-svg-creator/SKILL.md]()) performs atomic functions, invoked via the `Skill` tool [CLAUDE.md:16]().

**Sources:** [CLAUDE.md:11-18](), [best-practice/claude-subagents.md:19-37](), [.claude/commands/weather-orchestrator.md:1-59](), [changelog/best-practice/claude-subagents/changelog.md:29-30]()

## Extension Mechanisms

The repository demonstrates four primary extension points [README.md:22-37]():

```mermaid
graph TB
    subgraph ["Core_System"]
        Core["Claude Code CLI"]
    end
    
    subgraph ["Extension_Point_1:_Hooks"]
        Hooks[".claude/hooks/"]
        HookDesc["17+ lifecycle events<br/>scripts/hooks.py<br/>PreToolUse, SessionStart"]
    end
    
    subgraph ["Extension_Point_2:_MCP_Servers"]
        MCP[".mcp.json<br/>playwright<br/>tavily<br/>context7"]
        MCPDesc["stdio & http types<br/>External tool integration<br/>mcp__server__tool syntax"]
    end
    
    subgraph ["Extension_Point_3:_Settings"]
        Settings[".claude/settings.json<br/>permissions<br/>modelOverrides<br/>sandbox"]
        SettingsDesc["5-level hierarchy<br/>Managed settings.d/<br/>Power-ups system"]
    end
    
    subgraph ["Extension_Point_4:_Plugins"]
        Plugins["Plugin bundles<br/>Skills + Agents +<br/>Hooks + MCP"]
        PluginsDesc["/plugin command<br/>Marketplace support"]
    end
    
    Core --> Hooks
    Core --> MCP
    Core --> Settings
    Core --> Plugins
    
    Hooks --> HookDesc
    MCP --> MCPDesc
    Settings --> SettingsDesc
    Plugins --> PluginsDesc
```

### Hooks System

Event-driven scripts that execute outside the agentic loop [CLAUDE.md:37-46](). Events are configured in `.claude/settings.json` and include triggers like `PreToolUse`, `Notification`, and `SessionEnd` [CLAUDE.md:43]().

### MCP Servers

Model Context Protocol integrations for external systems [README.md:31](). Configuration is managed in `.claude/settings.json` or `.mcp.json`, allowing Claude to access tools via the `mcp__*` prefix [best-practice/claude-settings.md:21-22]().

### Settings and Permissions

Hierarchical configuration controlling `permissions.allow/deny` rules, `modelOverrides` for cloud providers, and `sandbox` isolation [best-practice/claude-settings.md:15-28]().

### Plugins

Bundled distributions combining commands, agents, skills, hooks, and MCP servers, manageable via the `/plugin` command [README.md:32](), [best-practice/claude-commands.md:26]().

**Sources:** [README.md:22-37](), [best-practice/claude-settings.md:15-28](), [CLAUDE.md:37-46](), [best-practice/claude-commands.md:26]()

## Memory and Context Management

The repository demonstrates three memory systems [README.md:35]():

### CLAUDE.md and Rules Hierarchy

```mermaid
graph TB
    Global["~/.claude/CLAUDE.md<br/>Global user context<br/>Always loaded"]
    Root["CLAUDE.md<br/>Repository root<br/>Loaded at startup"]
    Component["component/CLAUDE.md<br/>Component-specific<br/>Lazy loaded"]
    Rules[".claude/rules/*.md<br/>Modular instructions<br/>Path-scoped via YAML"]
    
    Session["Session Context"]
    
    Global --> Session
    Root --> Session
    Component -.->|"When accessed"| Session
    Rules -.->|"Matching path access"| Session
```

- **Global**: `~/.claude/CLAUDE.md` - Always loaded for all sessions.
- **Root**: `CLAUDE.md` - Project-wide overview and critical patterns [CLAUDE.md:1-120]().
- **Rules**: `.claude/rules/` - Modular instructions with `paths:` YAML frontmatter for lazy-loading [CLAUDE.md:95](), [.claude/rules/presentation.md:1-4]().

### Agent Memory

Agents maintain persistent knowledge in memory files (scopes: `user`, `project`, or `local`) via the `memory` frontmatter field [best-practice/claude-subagents.md:31]().

### Auto-Memory

System-learned patterns stored in `~/.claude/projects/<project>/memory/` [README.md:35]().

**Sources:** [README.md:35](), [CLAUDE.md:1-120](), [.claude/rules/presentation.md:1-4](), [best-practice/claude-subagents.md:31]()

## Key Concepts Summary

### Commands vs Agents vs Skills

| Concept | File Pattern | Context | Invocation | Purpose |
|---------|--------------|---------|------------|---------|
| **Commands** | `.claude/commands/<name>.md` | Existing session | User types `/name` [README.md:27](). | Workflow orchestration |
| **Agents** | `.claude/agents/<name>.md` | Isolated context | `Agent(agent_type)` [best-practice/claude-subagents.md:23](). | Autonomous execution |
| **Skills** | `.claude/skills/<name>/SKILL.md` | Preloaded or Forked | `/name` or `Skill` tool [best-practice/claude-skills.md:31-32](). | Knowledge injection |

**Sources:** [README.md:26-28](), [best-practice/claude-subagents.md:23](), [best-practice/claude-skills.md:31-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [tutorial/day0/README.md](tutorial/day0/README.md)
- [tutorial/day0/assets/login.png](tutorial/day0/assets/login.png)
- [tutorial/day0/linux.md](tutorial/day0/linux.md)
- [tutorial/day0/mac.md](tutorial/day0/mac.md)
- [tutorial/day0/windows.md](tutorial/day0/windows.md)

</details>



This page provides a high-level guide for setting up Claude Code and navigating the `claude-code-best-practice` repository. It covers installation pathways, the repository's structural conventions, and the core configuration hierarchy.

For deep dives into specific subsystems, refer to the child pages:
*   [Installation and Authentication](#2.1) — Detailed OS-specific setup for Linux, macOS, and Windows, plus the three login methods (OAuth, API Key, Team Invite).
*   [Repository Structure](#2.2) — In-depth explanation of the `.claude/` directory, file conventions, and the roles of `best-practice/`, `implementation/`, and `tutorial/` directories.

## Quick Start

To begin using this reference repository, ensure your environment meets the prerequisites and follow the setup steps.

1.  **Install Node.js**: Version 18 or higher is required [[tutorial/day0/README.md:24-24](), [tutorial/day0/linux.md:7-7](), [tutorial/day0/linux.md:87-87]()].
2.  **Install Claude Code**: 
    *   **macOS**: `brew install --cask claude-code` [[tutorial/day0/mac.md:22-22]()].
    *   **Linux/Windows**: `npm install -g @anthropic-ai/claude-code` [[tutorial/day0/linux.md:92-92](), [tutorial/day0/windows.md:22-22]()].
3.  **Authenticate**: Run `claude` and choose between **Claude.ai account** (OAuth), **Anthropic API Key**, or **Team Invite** [[tutorial/day0/README.md:30-61]()].
4.  **Clone & Launch**:
    ```bash
    git clone https://github.com/shanraisshan/claude-code-best-practice.git
    cd claude-code-best-practice
    claude
    ```

**Sources:** [tutorial/day0/README.md:1-61](), [tutorial/day0/linux.md:7-92](), [tutorial/day0/mac.md:20-23](), [tutorial/day0/windows.md:7-22]()

## Repository Structure Overview

The repository follows Claude Code's standard directory conventions, serving as both a documentation source and a functional implementation.

### Directory Structure Diagram

```mermaid
graph TB
    root["Repository Root"]
    
    claude[".claude/"]
    commands[".claude/commands/"]
    agents[".claude/agents/"]
    skills[".claude/skills/"]
    hooks[".claude/hooks/"]
    settings[".claude/settings.json"]
    rules[".claude/rules/"]
    
    weather_cmd["weather-orchestrator.md"]
    weather_agent["weather-agent.md"]
    weather_fetcher["weather-fetcher/SKILL.md"]
    
    claudemd["CLAUDE.md"]
    best_practice["best-practice/"]
    implementation["implementation/"]
    tutorial["tutorial/"]
    
    root --> claude
    root --> claudemd
    root --> best_practice
    root --> implementation
    root --> tutorial
    
    claude --> commands
    claude --> agents
    claude --> skills
    claude --> hooks
    claude --> settings
    claude --> rules
    
    commands --> weather_cmd
    agents --> weather_agent
    skills --> weather_fetcher
```

### Key Components

| Path | Type | Purpose |
|------|------|---------|
| `.claude/commands/` | Directory | User-invocable prompt templates for workflow orchestration [[README.md:27]()] |
| `.claude/agents/` | Directory | Autonomous actors with isolated contexts, custom tools, and persistent identity [[README.md:26]()] |
| `.claude/skills/` | Directory | Reusable knowledge units with context forking and progressive disclosure [[README.md:28]()] |
| `.claude/hooks/` | Directory | Lifecycle event handlers (e.g., `SessionStart`, `PreToolUse`) [[README.md:30]()] |
| `.claude/rules/` | Directory | Path-scoped instructions that extend `CLAUDE.md` [[README.md:35]()] |
| `CLAUDE.md` | File | Primary repository context and persistent memory [[README.md:35]()] |

For a detailed breakdown of every directory, see [Repository Structure](#2.2).

**Sources:** [README.md:22-40](), [best-practice/claude-settings.md:31-58]()

## Code Entity Mapping

This diagram bridges the gap between high-level development concepts and the specific code entities implemented in this repository.

### Mapping: Concepts to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        task["'Execute Weather Workflow'"]
        actor["'The Orchestrator'"]
        tool["'API Data Fetcher'"]
        config["'System Policy'"]
    end
    
    subgraph "Code Entity Space"
        command[".claude/commands/weather-orchestrator.md"]
        agent[".claude/agents/weather-agent.md"]
        skill[".claude/skills/weather-fetcher/SKILL.md"]
        settings[".claude/settings.json"]
    end
    
    task --- command
    actor --- agent
    tool --- skill
    config --- settings
    
    command -.->|"orchestrates"| agent
    agent -.->|"preloads"| skill
```

### Mapping: Infrastructure to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        auth["'Login Method'"]
        perms["'Tool Access'"]
        context["'Project Rules'"]
        history["'Undo/Rewind'"]
    end
    
    subgraph "Code Entity Space"
        oauth["Claude.ai OAuth"]
        permissions["permissions.allow / deny"]
        claudemd["CLAUDE.md"]
        checkpointing["git-based checkpointing"]
    end
    
    auth --- oauth
    perms --- permissions
    context --- claudemd
    history --- checkpointing
```

**Sources:** [README.md:24-36](), [best-practice/claude-settings.md:69](), [tutorial/day0/README.md:30-61]()

## Configuration Hierarchy

Claude Code utilizes a 5-level precedence model for settings. Understanding this is critical for managing team-wide vs. personal configurations and security policies.

```mermaid
graph TD
    managed["1. Managed Settings (IT Policy)<br/>managed-settings.json"]
    cli["2. CLI Arguments<br/>--model, --permission-mode"]
    local["3. Project Local<br/>.claude/settings.local.json"]
    project["4. Project Shared<br/>.claude/settings.json"]
    user["5. Global User<br/>~/.claude/settings.json"]

    managed -->|Overrides| cli
    cli -->|Overrides| local
    local -->|Overrides| project
    project -->|Overrides| user
```

*   **Managed settings**: Organization-enforced policies delivered via MDM (macOS plist `com.anthropic.claudecode`), Registry (Windows `HKLM\SOFTWARE\Policies\ClaudeCode`), or file-based drops (`/etc/claude-code/managed-settings.json`) [[best-practice/claude-settings.md:44-51]()]. This tier includes the `managed-settings.d/` drop-in directory for independent policy fragments (v2.1.83) [[best-practice/claude-settings.md:49]()].
*   **`.claude/settings.json`**: Project-level settings intended to be committed to Git for team consistency [[best-practice/claude-settings.md:41]()].
*   **`.claude/settings.local.json`**: Personal project-specific overrides that are not shared with the team [[best-practice/claude-settings.md:40]()].
*   **Array Merging**: Settings like `permissions.allow` are **concatenated and deduplicated** across all scopes rather than replaced [[best-practice/claude-settings.md:67-68]()].

**Sources:** [best-practice/claude-settings.md:32-68](), [changelog/best-practice/claude-settings/changelog.md:20-20](), [changelog/best-practice/claude-settings/changelog.md:46-46]()

---

# Page: Installation and Authentication

# Installation and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [tutorial/day0/README.md](tutorial/day0/README.md)
- [tutorial/day0/assets/login.png](tutorial/day0/assets/login.png)
- [tutorial/day0/linux.md](tutorial/day0/linux.md)
- [tutorial/day0/mac.md](tutorial/day0/mac.md)
- [tutorial/day0/windows.md](tutorial/day0/windows.md)

</details>



This page provides a step-by-step technical guide for installing Claude Code on Linux, macOS, and Windows, followed by the three primary authentication pathways: Claude.ai OAuth, API Key, and Team Invites.

## Step 1: Installation by Operating System

Claude Code requires **Node.js v18 or higher** and **npm** [tutorial/day0/linux.md:7-7](). The installation method varies by platform to ensure correct permission handling and path configuration.

### Linux Setup
The recommended approach for Linux is using **fnm** (Fast Node Manager) to avoid `sudo` permission issues with global npm packages [tutorial/day0/linux.md:13-13]().

1.  **Install fnm**: `curl -fsSL https://fnm.vercel.app/install | bash` [tutorial/day0/linux.md:30-30]().
2.  **Reload Shell**: `source ~/.bashrc` (or `~/.zshrc`) [tutorial/day0/linux.md:33-33]().
3.  **Install Node.js**: `fnm install 24` (or the version specified on nodejs.org) [tutorial/day0/linux.md:36-37]().
4.  **Install Claude Code**:
    ```bash
    npm install -g @anthropic-ai/claude-code
    ```
    [tutorial/day0/linux.md:92-92]()

*Note: If using a system package manager like `apt`, `dnf`, or `pacman`, verify that `node --version` returns v18 or higher [tutorial/day0/linux.md:56-57]().*

### macOS Setup
The simplest method on macOS is using **Homebrew** [tutorial/day0/mac.md:10-10]().

1.  **Install via Homebrew**:
    ```bash
    brew install --cask claude-code
    ```
    [tutorial/day0/mac.md:21-23]()
2.  **Verify**: `claude --version` [tutorial/day0/mac.md:27-28]().

### Windows Setup
Windows users should use the official Node.js installer [tutorial/day0/windows.md:9-9]().

1.  **Install Node.js**: Download and run the `.msi` from [nodejs.org](https://nodejs.org) [tutorial/day0/windows.md:8-11]().
2.  **Verify Environment**: Open a **new** terminal (PowerShell or Windows Terminal) to ensure the PATH is updated [tutorial/day0/windows.md:14-14]().
3.  **Install Claude Code**: Run `npm install -g @anthropic-ai/claude-code` [tutorial/day0/windows.md:21-23]().
4.  **Permissions**: If errors occur, run your terminal as **Administrator** [tutorial/day0/windows.md:24-24]().

**Sources:** [tutorial/day0/linux.md:1-119](), [tutorial/day0/mac.md:1-33](), [tutorial/day0/windows.md:1-34]()

---

## Step 2: Authentication Pathways

Upon running `claude` for the first time, the CLI initiates the authentication flow [tutorial/day0/README.md:34-34]().

### Authentication Flow Diagram
This diagram maps the user's choice in the CLI to the internal authentication mechanisms.

```mermaid
graph TD
    Start["Run 'claude' command"]
    Choice{"Select Login Method"}
    
    subgraph "OAuth_Pathway"
        OAuth["Claude.ai account"]
        Browser["Open Browser"]
        Token["OAuth Token Exchange"]
    end
    
    subgraph "API_Key_Pathway"
        KeySelect["Anthropic API Key"]
        KeyInput["Input sk-ant-..."]
        KeyStore["~/.claude/settings.json"]
    end
    
    subgraph "Team_Pathway"
        Invite["Team Invite Email"]
        Dashboard["Anthropic Dashboard"]
        AutoKey["Auto-generated Key"]
    end
    
    Start --> Choice
    Choice -->|"Method 1: Subscription"| OAuth
    OAuth --> Browser
    Browser --> Token
    
    Choice -->|"Method 2a: Team"| KeySelect
    Invite --> Dashboard
    Dashboard --> AutoKey
    AutoKey --> KeyInput
    
    Choice -->|"Method 2b: Manual"| KeySelect
    KeySelect --> KeyInput
    KeyInput --> KeyStore
```

### 1. Claude.ai OAuth (Subscription)
This is for users with **Claude Pro** or **Claude Max** subscriptions [tutorial/day0/README.md:36-36]().
*   **Process**: Select **Claude.ai account** in the terminal. A browser window opens for authorization [tutorial/day0/README.md:38-39]().
*   **Result**: The session is linked to your Claude.ai web subscription [tutorial/day0/README.md:40-40]().

### 2. Team Invite
For users joined to an Anthropic Organization via a team administrator [tutorial/day0/README.md:42-44]().
*   **Process**: Accept the email invite and create an account. In the CLI, select **Anthropic API Key** [tutorial/day0/README.md:46-48]().
*   **Automation**: Keys are typically auto-generated on the dashboard for team members, requiring no manual configuration of key strings [tutorial/day0/README.md:49-50]().

### 3. Manual API Key
For users with direct access to an Anthropic API Key [tutorial/day0/README.md:52-54]().
*   **Process**: Select **Anthropic API Key** and paste your key (prefixed with `sk-ant-`) [tutorial/day0/README.md:57-58]().
*   **Persistence**: The key is stored permanently in `~/.claude/settings.json`; you will not be prompted again for subsequent sessions [tutorial/day0/README.md:59-59]() [best-practice/claude-settings.md:42-42]().

**Sources:** [tutorial/day0/README.md:30-61](), [best-practice/claude-settings.md:42-42]()

---

## Data Flow: CLI to Auth Entity Mapping

This diagram bridges the Natural Language login process to the specific code entities and files involved in maintaining the authenticated state.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserChoice["'Select Anthropic API Key'"]
        PasteKey["'Paste sk-ant-...'"]
    end
    
    subgraph "Code_Entity_Space"
        AuthCLI["claude-code-auth-handler"]
        SettingsFile["~/.claude/settings.json"]
        DoctorCmd["claude doctor"]
    end
    
    UserChoice --> AuthCLI
    PasteKey --> AuthCLI
    AuthCLI -->|"Writes apiKey to"| SettingsFile
    DoctorCmd -->|"Reads/Validates"| SettingsFile
```

### Persistence and Verification
After installation and authentication, use the following commands to verify the environment. Note that as of v2.1.126, interactive configuration changes via `/config` are persisted to the global `~/.claude/settings.json` file [best-practice/claude-settings.md:55-55]().

| Command | Purpose |
| :--- | :--- |
| `node --version` | Ensure Node.js is v18+ [tutorial/day0/README.md:24-24]() |
| `claude --version` | Confirm CLI installation [tutorial/day0/README.md:25-25]() |
| `claude doctor` | Check network, connectivity, and credential validity [tutorial/day0/linux.md:108-109]() |
| `/config` | Interactively edit and persist settings to `~/.claude/settings.json` [best-practice/claude-settings.md:55-55]() |

**Sources:** [tutorial/day0/README.md:24-25](), [tutorial/day0/linux.md:108-109](), [tutorial/day0/windows.md:28-29](), [best-practice/claude-settings.md:55-55]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/markdown-docs.md](.claude/rules/markdown-docs.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [best-practice/claude-mcp.md](best-practice/claude-mcp.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



This page documents the organizational layout of the `claude-code-best-practice` repository. The structure is designed to separate conceptual "Best Practice" guidance from technical "Implementation" details, while providing a sandbox for live reports, tutorials, and automated configuration.

## Core Directory Layout

The repository follows a strict modular structure to maintain documentation standards and ensure that Claude Code can effectively navigate the codebase using its hierarchical context loading system.

| Directory | Purpose | Key Contents |
|-----------|---------|--------------|
| `best-practice/` | High-level architectural guidance | Markdown files detailing the "why" and "how-to" for Claude Code features [README.md:24-35](). |
| `implementation/` | Technical reference and examples | Deep dives into specific feature implementations and code-level details [README.md:24-31](). |
| `reports/` | Dynamic analysis and status | Generated or maintained reports on settings, environment variables, and agent memory [.claude/rules/markdown-docs.md:15-19](). |
| `tips/` | Community and expert advice | Practical snippets and workflows from the Claude Code community [.claude/rules/markdown-docs.md:20](). |
| `videos/` | Multimedia transcripts | Transcripts and notes from key interviews and demonstrations [README.md:105](). |
| `tutorial/` | Educational material | Structured learning paths for mastering Claude Code workflows [README.md:37](). |
| `.claude/` | Tool Configuration | The "brain" of the repo containing agents, commands, skills, and rules [README.md:24-33](). |
| `changelog/` | History Tracking | Category-specific historical records of changes to best practices and settings [.claude/rules/markdown-docs.md:21](). |
| `presentation/` | Interactive Slide Decks | Multi-level journey presentations (Vibe Coding, Claude & Gemini) [.claude/rules/presentation.md:1-17](). |

Sources: [README.md:6-37](), [.claude/rules/markdown-docs.md:10-21](), [.claude/rules/presentation.md:1-17]()

## Data Flow and Orchestration

The repository is structured to facilitate a **Command → Agent → Skill** orchestration pattern. User-invoked commands reside in `.claude/commands/`, which delegate complex tasks to specialized agents in `.claude/agents/`. These agents utilize reusable logic stored in `.claude/skills/`.

### Repository Orchestration Logic
Title: Repository Orchestration Flow
```mermaid
graph TD
    subgraph "User Interface Space"
        User["User Input"]
        SlashCmd["Slash Commands"]
    end

    subgraph "Code Entity Space (.claude/)"
        subgraph "Commands (.claude/commands/)"
            WOrch[".claude/commands/weather-orchestrator.md"]
        end

        subgraph "Agents (.claude/agents/)"
            WAgent[".claude/agents/weather-agent.md"]
            PresVibe[".claude/agents/presentation-vibe-coding.md"]
            PresGem[".claude/agents/presentation-claude-gemini.md"]
        end

        subgraph "Skills (.claude/skills/)"
            SkillWF[".claude/skills/weather-fetcher/SKILL.md"]
            SkillSVG[".claude/skills/weather-svg-creator/SKILL.md"]
        end
    end

    User --> SlashCmd
    SlashCmd -- "invokes" --> WOrch
    
    WOrch -- "Agent tool" --> WAgent
    WAgent -- "preloads" --> SkillWF
    WOrch -- "Skill tool" --> SkillSVG
    
    subgraph "Rules (.claude/rules/)"
        PresRule[".claude/rules/presentation.md"]
    end

    PresRule -- "delegates via Agent tool" --> PresVibe
    PresRule -- "delegates via Agent tool" --> PresGem
```
Sources: [.claude/commands/weather-orchestrator.md:1-59](), [.claude/rules/presentation.md:8-24](), [CLAUDE.md:11-18](), [CLAUDE.md:49-56]()

## The `.claude/` Directory

The `.claude/` directory is the most critical component of the repository structure; it defines the custom behavior of Claude Code within this project.

### Sub-directory Breakdown
*   **`agents/`**: Contains `.md` files defining autonomous actors. Each agent has its own isolated context, custom tools, and persistent identity defined in YAML frontmatter [README.md:26](). Examples include `presentation-vibe-coding` [.claude/agents/presentation-vibe-coding.md:1-22]() and `presentation-claude-gemini` [.claude/agents/presentation-claude-gemini.md:1-18]().
*   **`commands/`**: Contains `.md` files that act as prompt templates. These are injected into the existing session context when invoked via `/command-name` [README.md:27](). The `weather-orchestrator` command defines an execution contract for fetching weather [CLAUDE.md:13]().
*   **`skills/`**: Contains subdirectories for knowledge units. Each skill must have a `SKILL.md` file. Skills are auto-discoverable and can be configured with `context: fork` to run in an isolated subagent [README.md:28](), [CLAUDE.md:20-32]().
*   **`rules/`**: Contains path-scoped instructions that extend `CLAUDE.md`. These are modular and help organize complex project requirements [README.md:35](). For example, `presentation.md` rules scope instructions to the `presentation/**` path [.claude/rules/presentation.md:1-4]().
*   **`settings.json`**: The project-level configuration file. It defines permissions, model overrides, and hook events [README.md:33](), [best-practice/claude-settings.md:41]().
*   **`hooks/`**: Contains scripts and configuration for lifecycle event handlers that run outside the agentic loop. Logs are typically ignored via `.gitignore` [README.md:30](), [CLAUDE.md:36-43]().

Sources: [README.md:24-35](), [best-practice/claude-settings.md:32-59](), [CLAUDE.md:11-43](), [.claude/rules/presentation.md:1-4]()

## Documentation and Reports

The repository uses a hierarchical documentation system. Every factual statement or configuration update is tracked through the `reports/` and `changelog/` directories.

### Documentation Standards Mapping
Title: Documentation Hierarchy and Standards
```mermaid
graph LR
    subgraph "Natural Language Space"
        BP["Best Practice Docs"]
        Imp["Implementation Docs"]
        Rep["System Reports"]
        Tips["Community Tips"]
    end

    subgraph "Code Entity Space"
        BP_Dir["best-practice/*.md"]
        Imp_Dir["implementation/*.md"]
        Rep_Dir["reports/*.md"]
        Tips_Dir["tips/*.md"]
        Rule_MD[".claude/rules/markdown-docs.md"]
    end

    Rule_MD -- "Enforces Standards" --> BP_Dir
    Rule_MD -- "Enforces Standards" --> Imp_Dir
    Rule_MD -- "Enforces Standards" --> Rep_Dir
    Rule_MD -- "Enforces Standards" --> Tips_Dir

    BP_Dir -- "References" --> Imp_Dir
    Rep_Dir -- "Tracks Concepts" --> BP_Dir
```
Sources: [.claude/rules/markdown-docs.md:1-28](), [changelog/best-practice/claude-settings/changelog.md:1-30]()

### Key Files in `reports/` and `changelog/`
*   **`changelog/best-practice/claude-settings/changelog.md`**: Tracks historical changes to the settings architecture across Claude Code versions (e.g., v2.1.69 to v2.1.145), documenting missing settings, environment variables, and changed defaults [changelog/best-practice/claude-settings/changelog.md:13-65]().
*   **`changelog/agent-collections/changelog.md`**: Tracks updates to external agent repository stars and counts, such as the `msitarzewski/agency-agents` repository [changelog/agent-collections/changelog.md:1-51]().

Sources: [changelog/best-practice/claude-settings/changelog.md:1-65](), [changelog/agent-collections/changelog.md:1-51]()

## Configuration Hierarchy

The repository structure supports a 5-level precedence model for settings, ensuring flexible overrides from global defaults to project-specific local needs.

| Priority | Level | Location | Purpose |
|----------|-------|----------|---------|
| 1 | Managed | `managed-settings.json` | Organization-enforced policies (MDM/Registry) [best-practice/claude-settings.md:38](). |
| 2 | CLI Args | `claude --model ...` | Temporary single-session overrides [best-practice/claude-settings.md:39](). |
| 3 | Project Local | `.claude/settings.local.json` | Personal project-specific (git-ignored) [best-practice/claude-settings.md:40](). |
| 4 | Project | `.claude/settings.json` | Team-shared settings (committed to git) [best-practice/claude-settings.md:41](). |
| 5 | User Global | `~/.claude/settings.json` | Global personal defaults [best-practice/claude-settings.md:42](). |

Managed settings are organization-enforced and cannot be overridden by lower levels [best-practice/claude-settings.md:44](). This includes MDM profiles on macOS and Registry policies on Windows [best-practice/claude-settings.md:46-47]().

Sources: [best-practice/claude-settings.md:32-59](), [CLAUDE.md:75-82]()

## External Integrations

The repository includes configuration for the Model Context Protocol (MCP) to extend Claude's capabilities with external tools.

*   **`.mcp.json`**: Located at the root, this file configures servers like `playwright` for browser automation, `context7` for documentation fetching, and `deepwiki` for repository analysis [.mcp.json:1-25]().
*   **Ignored Artifacts**: The `.gitignore` file excludes verification artifacts like Playwright screenshots (`.playwright-mcp/`, `*-check.png`) and hook logs [.gitignore:4-10]().

Sources: [.mcp.json:1-25](), [.gitignore:4-10]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This document explains the fundamental building blocks of the Claude Code architecture. It introduces the three primary user-facing constructs (Commands, Agents, Skills) and two supporting systems (Memory, Rules) that form the foundation of all Claude Code workflows.

For detailed configuration of these systems, see [Configuration System](#4). For implementation patterns and examples, see [Architecture Patterns](#6).

---

## Overview

Claude Code is built around five core concepts that work together to enable sophisticated AI-assisted development workflows:

```mermaid
graph TB
    Commands["[.claude/commands/]<br/>Commands"]
    Agents["[.claude/agents/]<br/>Sub-Agents"]
    Skills["[.claude/skills/]<br/>Skills"]
    Memory["[CLAUDE.md]<br/>Memory"]
    Rules["[.claude/rules/]<br/>Rules"]
    
    Commands -->|"orchestrates"| Agents
    Commands -->|"invokes"| Skills
    Agents -->|"preloads"| Skills
    Memory -->|"provides context"| Commands
    Memory -->|"provides context"| Agents
    Rules -->|"extends"| Memory
    Agents -->|"writes to"| AgentMemory["Agent MEMORY.md"]
```

**Sources:** [README.md:22-35](), [best-practice/claude-commands.md:32-33]()

---

## The Three Primary Constructs

### Commands
**Location:** `.claude/commands/<name>.md` [best-practice/claude-commands.md:21]()

**Purpose:** User-invoked prompt templates that orchestrate workflows in the existing conversation context [best-practice/claude-commands.md:6]().

Commands are markdown files containing instructions and frontmatter configuration. When invoked with `/command-name`, the command's content is injected into the current context. They are the primary entry point for user-defined automated workflows.

**Key Characteristics:**
- **Execution:** Runs in the main conversation context [best-practice/claude-commands.md:6]().
- **Orchestration:** Can coordinate multiple agents and skills using the `Agent` and `Skill` tools [best-practice/claude-commands.md:32-33]().
- **Interface:** User-invocable via `/` prefix in the CLI [best-practice/claude-commands.md:21]().
- **Built-ins:** 80 official built-in commands available for system management, including `/login`, `/config`, and `/permissions` [best-practice/claude-commands.md:39-65]().

For complete documentation, see [Commands](#3.1).

**Sources:** [best-practice/claude-commands.md:1-65]()

### Sub-Agents
**Location:** `.claude/agents/<name>.md` [best-practice/claude-subagents.md:26]()

**Purpose:** Autonomous actors that execute tasks in fresh, isolated contexts with custom tools, permissions, models, and persistent memory [best-practice/claude-subagents.md:6]().

Agents run in separate contexts from the main conversation. Each agent has its own configuration, tool allowlist, model selection, and optional persistent memory (`MEMORY.md`). Agents can maintain knowledge across sessions via their own memory scopes [best-practice/claude-subagents.md:31]().

**Key Characteristics:**
- **Isolated Context:** Does not share the main conversation history [best-practice/claude-subagents.md:6]().
- **Custom Permissions:** Restricted tool access via `tools` and `disallowedTools` fields [best-practice/claude-subagents.md:23-24]().
- **Persistence:** Can maintain a `MEMORY.md` file in `user`, `project`, or `local` scopes [best-practice/claude-subagents.md:31]().
- **Advanced Execution:** Can run in the background (`background: true`), within temporary git worktrees (`isolation: "worktree"`), or with specific `effort` levels (`low`, `medium`, `high`, `max`) [best-practice/claude-subagents.md:32-34]().

For complete documentation, see [Agents and Subagents](#3.2).

**Sources:** [best-practice/claude-subagents.md:1-37](), [README.md:26]()

### Skills
**Location:** `.claude/skills/<name>/SKILL.md` [README.md:28]()

**Purpose:** Configurable, preloadable, and auto-discoverable knowledge units [best-practice/claude-skills.md:6]().

Skills provide domain expertise or reusable capabilities. They are specifically designed for **progressive disclosure**, loading detailed instructions only when the specific skill is relevant to the task at hand [best-practice/claude-skills.md:28]().

**Key Characteristics:**
- **Two Patterns:** Can be preloaded into agent contexts via the `skills` field or invoked as standalone commands [best-practice/claude-skills.md:27-28]().
- **Auto-Discovery:** Claude can automatically discover and invoke skills based on the `description` and `paths` glob patterns [best-practice/claude-skills.md:22-34]().
- **Context Forking:** Can be configured to run in an isolated subagent context via `context: fork` [best-practice/claude-skills.md:31]().

For complete documentation, see [Skills](#3.3).

**Sources:** [best-practice/claude-skills.md:1-48](), [README.md:28]()

---

## Supporting Systems

### Memory Systems
**Locations:** `CLAUDE.md`, `.claude/rules/`, `~/.claude/rules/`, `~/.claude/projects/<project>/memory/` [README.md:35]()

**Purpose:** Persistent context management providing project-specific knowledge, coding conventions, and learned patterns.

Memory systems maintain context across sessions through hierarchical loading. This includes manually maintained `CLAUDE.md` files for project standards and "Auto Memory" which tracks session history and project-specific learnings automatically in the project-specific memory directory [README.md:35]().

For complete documentation, see [Memory Systems](#3.4).

**Sources:** [README.md:35](), [changelog/best-practice/concepts/changelog.md:23]()

### Rules
**Location:** `.claude/rules/` [README.md:35]()

**Purpose:** Modular, path-scoped instructions that extend `CLAUDE.md`.

Rules allow for better organization by splitting instructions into focused modules. They are particularly powerful because they can be **path-scoped**, applying only when Claude is working within specific directories of a project, effectively extending the base memory provided by `CLAUDE.md` [README.md:35]().

For complete documentation, see [Rules](#3.5).

**Sources:** [README.md:35]()

---

## Directory Structure

The `.claude/` directory is the central hub for custom configurations and definitions.

```mermaid
graph TB
    subgraph ".claude/"
        commands["[commands/]<br/>weather-orchestrator.md"]
        agents["[agents/]<br/>weather-agent.md<br/>presentation-curator.md"]
        skills["[skills/]<br/>simplify/SKILL.md"]
        rules["[rules/]<br/>api-conventions.md"]
        hooks["[hooks/]<br/>audio-feedback.py"]
        settings["settings.json<br/>settings.local.json"]
    end
    
    root["Project Root"]
    claudemd["CLAUDE.md"]
    
    root --> commands
    root --> agents
    root --> skills
    root --> rules
    root --> hooks
    root --> settings
    root --> claudemd
```

**Sources:** [README.md:26-35](), [best-practice/claude-settings.md:40-42]()

---

## The Orchestration Pattern

The fundamental workflow pattern in Claude Code bridges user intent to autonomous execution: **Command → Agent → Skill**.

```mermaid
graph TB
    User["User Types<br/>/weather-orchestrator"]
    
    subgraph "Command Layer"
        Cmd["[.claude/commands/weather-orchestrator.md]<br/>model: haiku<br/>Orchestrates workflow"]
    end
    
    subgraph "Agent Layer"
        Agent["[.claude/agents/weather-agent.md]<br/>model: inherit<br/>tools: Read, Edit, Bash<br/>skills: [weather-fetcher]"]
    end
    
    subgraph "Skill Layer"
        AgentSkill["[.claude/skills/weather-fetcher/SKILL.md]<br/>user-invocable: false<br/>Preloaded at agent startup"]
        StandaloneSkill["[.claude/skills/simplify/SKILL.md]<br/>Invoked via Skill tool"]
    end
    
    User -->|"1. Invokes"| Cmd
    Cmd -->|"2. Agent tool"| Agent
    Cmd -->|"3. Skill tool"| StandaloneSkill
    Agent -.->|"Preloaded context"| AgentSkill
```

**Execution Flow:**
1. **Command Execution:** The command runs in the main context, often using a specific model effort level to plan the orchestration [best-practice/claude-commands.md:30-31]().
2. **Agent Spawning:** The command uses the `Agent` tool (formerly `Task`) to spawn a specialized subagent (e.g., `weather-agent`) with specific tools and model [best-practice/claude-subagents.md:23]().
3. **Skill Application:** The agent starts with preloaded domain knowledge from its `skills` list [best-practice/claude-subagents.md:28](), while the command can invoke additional standalone skills via the `Skill` tool.

**Sources:** [best-practice/claude-commands.md:17-35](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-skills.md:17-36]()

---

## Comparison Matrix

| Aspect | Commands | Agents | Skills |
|--------|----------|--------|--------|
| **Location** | `.claude/commands/<name>.md` | `.claude/agents/<name>.md` | `.claude/skills/<name>/SKILL.md` |
| **Context** | Existing conversation | Fresh isolated context | Existing or isolated |
| **Invocation** | User via `/command` | `Agent` tool / Proactive | `Skill` tool / Preloaded |
| **Purpose** | Workflow orchestration | Autonomous task execution | Domain knowledge injection |
| **Persistence** | Session-based | Optional `MEMORY.md` | No dedicated persistence |
| **Model** | Session default / Override | Explicit override / Inherit | Session default / Override |

**Sources:** [best-practice/claude-commands.md:17-35](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-skills.md:17-36]()

---

## Built-in Components

Claude Code includes numerous pre-configured components that implement these concepts:

- **Built-in Commands:** 80 official commands including `/login`, `/config`, `/context`, `/permissions`, and `/rewind` [best-practice/claude-commands.md:39-65]().
- **Official Agents:** 5 types including `general-purpose`, `Explore` (haiku, read-only), `Plan`, `statusline-setup`, and `claude-code-guide` [best-practice/claude-subagents.md:40-49]().
- **Bundled Skills:** 9 core skills including `simplify` (refactoring), `batch` (bulk ops), `debug`, `loop` (recurring tasks), `claude-api`, `fewer-permission-prompts`, `run`, `verify`, and `run-skill-generator` [best-practice/claude-skills.md:39-51]().

**Sources:** [best-practice/claude-commands.md:39-65](), [best-practice/claude-subagents.md:40-49](), [best-practice/claude-skills.md:39-51](), [changelog/best-practice/claude-skills/changelog.md:185]()

---

# Page: Commands

# Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/official.svg](!/tags/official.svg)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/agents/workflows/best-practice/workflow-claude-subagents-agent.md](.claude/agents/workflows/best-practice/workflow-claude-subagents-agent.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/commands/workflows/best-practice/workflow-claude-commands.md](.claude/commands/workflows/best-practice/workflow-claude-commands.md)
- [.claude/commands/workflows/best-practice/workflow-claude-skills.md](.claude/commands/workflows/best-practice/workflow-claude-skills.md)
- [.claude/commands/workflows/best-practice/workflow-claude-subagents.md](.claude/commands/workflows/best-practice/workflow-claude-subagents.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



Commands are user-invoked prompt templates that inject knowledge into the existing conversation context. They serve as workflow orchestration entry points, allowing users to trigger pre-defined prompts via slash-command syntax (`/command-name`). Commands differ from agents (which run in isolated contexts) and skills (which are invocable knowledge units) by operating within the main session context and coordinating multi-step workflows [best-practice/claude-commands.md:1-6]().

For information about sub-agents and their isolated execution contexts, see **3.2 Agents and Subagents**. For reusable knowledge units, see **3.3 Skills**.

---

## Command Architecture

The command system bridges user intent in "Natural Language Space" to specific tool executions in "Code Entity Space."

### System Flow: Natural Language to Code Execution
```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        "User_REPL"["User types '/name' in REPL"] -- "Slash Command" --> "Registry"["Registry"]
        "CLI_Flag"["User runs 'claude --command name'"] -- "CLI Flag" --> "Registry"
        "Auto_Discovery"["Claude suggests command based on 'description'"] -- "Auto-Discovery" --> "Registry"
    end
    
    subgraph "Command Registry & Configuration"
        "Registry" -- "Lookup" --> "CommandRegistry"["CommandRegistry"]
        "CommandRegistry" -- "Parse" --> "YAMLFrontmatterParser"["YAMLFrontmatterParser"]
        "YAMLFrontmatterParser" -- "Set Params" --> "ExecutionConfig"["ExecutionConfig"]
    end
    
    subgraph "Code Entity Space (Execution)"
        "ExecutionConfig" -- "Inject" --> "MainSessionContext"["MainSessionContext"]
        "MainSessionContext" -- "Invoke" --> "ToolOrchestrator"["ToolOrchestrator"]
        "ToolOrchestrator" -- "Spawn" --> "AgentTool"["AgentTool"]
        "ToolOrchestrator" -- "Load" --> "SkillTool"["SkillTool"]
        "ToolOrchestrator" -- "Interact" --> "AskUserQuestion"["AskUserQuestion"]
    end
```
**Sources:** [best-practice/claude-commands.md:17-35](), [best-practice/claude-skills.md:17-35]()

---

## Frontmatter Configuration

Custom commands support 15 frontmatter fields to control orchestration behavior. While they share many fields with skills, commands are primarily used for top-level session orchestration.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | No | Display name and `/slash-command` identifier. Defaults to filename [best-practice/claude-commands.md:21]() |
| `description` | string | Rec. | What the command does. Used for autocomplete and auto-discovery [best-practice/claude-commands.md:22]() |
| `when_to_use` | string | No | Additional context for invocation; appended to description [best-practice/claude-commands.md:23]() |
| `argument-hint` | string | No | Hint shown in autocomplete (e.g., `[issue-number]`) [best-practice/claude-commands.md:24]() |
| `arguments` | string/list | No | Named positional arguments for `$name` substitution in command content [best-practice/claude-commands.md:25]() |
| `disable-model-invocation` | boolean | No | Set `true` to prevent Claude from auto-invoking this command [best-practice/claude-commands.md:26]() |
| `user-invocable` | boolean | No | Set `false` to hide from the `/` menu (background knowledge only) [best-practice/claude-commands.md:27]() |
| `paths` | string/list | No | Glob patterns that limit when this command is activated [best-practice/claude-commands.md:28]() |
| `allowed-tools` | string | No | Tools allowed without permission prompts when active [best-practice/claude-commands.md:29]() |
| `model` | string | No | Model to use (e.g., `haiku`, `sonnet`, `opus`) [best-practice/claude-commands.md:30]() |
| `effort` | string | No | Override model effort level (`low`, `medium`, `high`, `xhigh`, `max`) [best-practice/claude-commands.md:31]() |
| `context` | string | No | Set to `fork` to run in an isolated subagent context [best-practice/claude-commands.md:32]() |
| `agent` | string | No | Subagent type when `context: fork` is set (default: `general-purpose`) [best-practice/claude-commands.md:33]() |
| `shell` | string | No | Shell for code blocks (`bash` or `powershell`) [best-practice/claude-commands.md:34]() |
| `hooks` | object | No | Lifecycle hooks scoped to this command [best-practice/claude-commands.md:35]() |

**Sources:** [best-practice/claude-commands.md:17-35](), [best-practice/claude-skills.md:17-35](), [changelog/best-practice/claude-commands/changelog.md:88-91]()

---

## Built-in Slash Commands

Claude Code includes over 80 built-in slash commands organized by functional category [best-practice/claude-commands.md:39]().

### Auth & Billing
| Command | Tag | Description |
|---------|-----|-------------|
| `/login` | Auth | Sign in to your Anthropic account [best-practice/claude-commands.md:43]() |
| `/logout` | Auth | Sign out from your Anthropic account [best-practice/claude-commands.md:44]() |
| `/upgrade` | Auth | Open the upgrade page to switch to a higher plan tier [best-practice/claude-commands.md:47]() |
| `/setup-bedrock` | Auth | Configure Amazon Bedrock authentication (requires `CLAUDE_CODE_USE_BEDROCK=1`) [best-practice/claude-commands.md:45]() |
| `/setup-vertex` | Auth | Configure Google Vertex AI authentication (requires `CLAUDE_CODE_USE_VERTEX=1`) [best-practice/claude-commands.md:46]() |

### Configuration & UI
| Command | Tag | Description |
|---------|-----|-------------|
| `/config` | Config | Open Settings interface. Alias: `/settings` [best-practice/claude-commands.md:49]() |
| `/color [color\|default]` | Config | Set prompt bar color for current session [best-practice/claude-commands.md:48]() |
| `/keybindings` | Config | Open or create your keybindings configuration file [best-practice/claude-commands.md:51]() |
| `/permissions` | Config | Manage allow, ask, and deny rules. Alias: `/allowed-tools` [best-practice/claude-commands.md:52]() |
| `/statusline` | Config | Configure Claude Code's status line [best-practice/claude-commands.md:57]() |
| `/theme` | Config | Change the color theme [best-practice/claude-commands.md:60]() |
| `/voice [hold\|tap\|off]` | Config | Toggle push-to-talk voice dictation [best-practice/claude-commands.md:62]() |
| `/tui [default\|fullscreen]` | Config | Set the terminal UI renderer and relaunch [best-practice/claude-commands.md:61]() |

### Context & Usage
| Command | Tag | Description |
|---------|-----|-------------|
| `/context` | Context | Visualize current context usage as a colored grid [best-practice/claude-commands.md:63]() |
| `/cost` | Context | Show token usage statistics (Alias for `/usage`) [best-practice/claude-commands.md:64]() |
| `/extra-usage` | Context | Configure extra usage for rate limit overflow [best-practice/claude-commands.md:65]() |
| `/insights` | Context | Generate a report analyzing your Claude Code sessions [best-practice/claude-commands.md:66]() |
| `/usage` | Context | Show plan usage limits and rate limit status [best-practice/claude-commands.md:70]() |
| `/compact` | Context | Manually trigger context compaction to free up tokens [best-practice/claude-commands.md:72]() |

### Extensions & Skills
| Command | Tag | Description |
|---------|-----|-------------|
| `/agents` | Extensions | Manage and list custom subagents [best-practice/claude-commands.md:78]() |
| `/hooks` | Extensions | Manage hook configurations for tool events [best-practice/claude-commands.md:80]() |
| `/mcp` | Extensions | Manage Model Context Protocol server connections [best-practice/claude-commands.md:82]() |
| `/plugin` | Extensions | Manage Claude Code plugins [best-practice/claude-commands.md:83]() |
| `/skills` | Extensions | List available skills [best-practice/claude-commands.md:85]() |

**Sources:** [best-practice/claude-commands.md:39-85](), [changelog/best-practice/claude-commands/changelog.md:23-28]()

---

## Workflow Orchestration Pattern

Commands act as the primary orchestrators in the **Command → Agent → Skill** pattern. This bridges the gap between high-level user requests and low-level technical execution.

### Orchestration Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        "UserRequest"["User Request"] -- "'/weather-orchestrator'" --> "CommandEntity"["CommandEntity"]
    end

    subgraph "Code Entity Space (Orchestration)"
        "CommandEntity" -- "source: .claude/commands/weather-orchestrator.md" --> "AgentTool"["AgentTool"]
        "AgentTool" -- "invokes" --> "AgentEntity"["AgentEntity"]
        "AgentEntity" -- "source: .claude/agents/weather-agent.md" --> "SkillTool"["SkillTool"]
        "SkillTool" -- "loads" --> "SkillEntity"["SkillEntity"]
        "SkillEntity" -- "source: .claude/skills/weather-svg-creator" --> "BashTool"["BashTool"]
    end

    subgraph "Execution Tools"
        "BashTool" -- "executes" --> "Terminal"["Terminal"]
        "ReadTool" -- "accesses" --> "Filesystem"["Filesystem"]
    end

    "AgentEntity" -- "uses" --> "ReadTool"
```
**Sources:** [CLAUDE.md:11-18](), [.claude/commands/weather-orchestrator.md:1-59](), [best-practice/claude-subagents.md:23-35]()

### Implementation Detail: The `Agent()` and `Skill()` Tools
When a command is executed, Claude uses specialized tools to manage the transition between contexts:
*   **`Agent(subagent_type)`**: (Formerly `Task()`) Invokes a subagent in an isolated context. This tool allows the main session to delegate complex multi-step work to specialized actors [best-practice/claude-subagents.md:23](), [changelog/best-practice/claude-subagents/changelog.md:29-30]().
*   **`Skill(skill_name)`**: Invokes a reusable knowledge unit. Skills are injected into the existing context but can also be forked into subagents via the `context: fork` field [best-practice/claude-skills.md:31-32]().

**Sources:** [best-practice/claude-subagents.md:23-35](), [best-practice/claude-skills.md:17-35](), [CLAUDE.md:49-54]()

---

## Command Discovery and Activation

1.  **Manual Trigger**: Users invoke commands via `/` in the terminal or using the `--command` CLI flag.
2.  **Auto-Discovery**: Claude monitors user prompts; if a prompt aligns with a command's `description` or `when_to_use` trigger phrases, Claude suggests it automatically [best-practice/claude-commands.md:22-23]().
3.  **Path-Scoped Activation**: Using the `paths` field, commands can be restricted to specific directories. Claude loads the command knowledge only when working with files matching these patterns [best-practice/claude-commands.md:28]().
4.  **Context Forking**: By setting `context: fork`, a command automatically spawns a subagent (defaulting to `general-purpose`) to execute its logic. This prevents long orchestration histories from polluting the main session's context window [best-practice/claude-commands.md:32-33]().

**Sources:** [best-practice/claude-commands.md:17-36](), [best-practice/claude-subagents.md:42-50]()

---

# Page: Agents and Subagents

# Agents and Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/how-to-implement.svg](!/tags/how-to-implement.svg)
- [!/tags/how-to-use.svg](!/tags/how-to-use.svg)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)
- [implementation/claude-commands-implementation.md](implementation/claude-commands-implementation.md)
- [implementation/claude-skills-implementation.md](implementation/claude-skills-implementation.md)
- [implementation/claude-subagents-implementation.md](implementation/claude-subagents-implementation.md)
- [orchestration-workflow/orchestration-workflow.gif](orchestration-workflow/orchestration-workflow.gif)
- [orchestration-workflow/orchestration-workflow.svg](orchestration-workflow/orchestration-workflow.svg)

</details>



This page documents the agent system in Claude Code: how to define agent files, what each frontmatter field controls, how agents are invoked at runtime, and the conceptual distinction between the main Claude instance and subagents. For the composition pattern that puts agents to work inside commands, see **6.1 Command → Agent → Skill Orchestration**. For the persistent memory system available to agents, see **6.2 Agent Memory Architecture**.

---

## What Is an Agent?

In Claude Code, an **agent** (also called a **subagent**) is a named, autonomous actor operating in a fresh, isolated context with its own tool allowlist, model selection, permission mode, and optionally preloaded skills and persistent identity through memory [best-practice/claude-subagents.md:6](). Agents are defined as Markdown files in `.claude/agents/` and are typically invoked via the `Agent` tool (renamed from `Task` in v2.1.63; `Task(...)` still works as an alias) [best-practice/claude-subagents.md:23](), [changelog/best-practice/claude-subagents/changelog.md:29-30]().

There are two primary roles an agent definition can fill:

| Role | How Set | Effect |
|------|---------|--------|
| **Main agent** | `agent` key in `settings.json` or `--agent` flag | Replaces the default Claude instance for the entire session [best-practice/claude-subagents.md:35](). |
| **Subagent** | Invoked via `Agent` tool | Runs as an isolated subprocess with its own context, returning results to the caller [best-practice/claude-subagents.md:23](). |

The main Claude session is itself an agent, but it uses the `general-purpose` type by default unless explicitly assigned a custom definition via settings [best-practice/claude-subagents.md:44]().

**Sources:** [best-practice/claude-subagents.md:6-23](), [changelog/best-practice/claude-subagents/changelog.md:29-31](), [changelog/best-practice/claude-subagents/changelog.md:112]()

---

## Agent Definition Files

Agent definitions live in `.claude/agents/<name>.md`. The filename determines the default identifier, but the `name` frontmatter field is the definitive unique identifier [best-practice/claude-subagents.md:21]().

**File layout example:**
```
.claude/agents/
├── weather-agent.md
├── statusline-setup.md
├── presentation-vibe-coding.md
└── workflows/
    └── best-practice/
        ├── workflow-concepts-agent.md
        └── workflow-claude-settings-agent.md
```

Each file consists of:
1. A **YAML frontmatter** block declaring metadata, tools, permissions, and model overrides [best-practice/claude-subagents.md:17-36]().
2. A **Markdown body** serving as the agent's system prompt — defining its persona and specific task instructions [CLAUDE.md:58-73]().

**Sources:** [best-practice/claude-subagents.md:21](), [CLAUDE.md:58-73](), [implementation/claude-subagents-implementation.md:22-59]()

---

## Frontmatter Fields

Claude Code supports 16 frontmatter fields for configuring agent behavior [best-practice/claude-subagents.md:17-36]().

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Unique identifier using lowercase letters and hyphens [best-practice/claude-subagents.md:21](). |
| `description` | string | Yes | When to invoke. Use `"PROACTIVELY"` for auto-invocation by Claude [best-practice/claude-subagents.md:22](). |
| `tools` | string/list | No | Allowlist of tools. Supports `Agent(agent_type)` syntax to restrict spawnable subagents [best-practice/claude-subagents.md:23](). |
| `disallowedTools` | string/list | No | Tools to explicitly deny, removed from inherited list [best-practice/claude-subagents.md:24](). |
| `model` | string | No | Model: `sonnet`, `opus`, `haiku`, full ID, or `inherit` [best-practice/claude-subagents.md:25](). |
| `permissionMode` | string | No | Mode: `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, or `plan` [best-practice/claude-subagents.md:26](). |
| `maxTurns` | integer | No | Maximum agentic turns before the subagent stops [best-practice/claude-subagents.md:27](). |
| `skills` | list | No | Skill names to preload into context at startup [best-practice/claude-subagents.md:28](). |
| `mcpServers` | list | No | MCP servers for this subagent (names or inline configs) [best-practice/claude-subagents.md:29](). |
| `hooks` | object | No | Lifecycle hooks scoped to this subagent [best-practice/claude-subagents.md:30](). |
| `memory` | string | No | Persistent memory scope: `user`, `project`, or `local` [best-practice/claude-subagents.md:31](). |
| `background` | boolean | No | If `true`, always runs as a background task [best-practice/claude-subagents.md:32](). |
| `effort` | string | No | Effort level override: `low`, `medium`, `high`, `xhigh`, `max` [best-practice/claude-subagents.md:33](). |
| `isolation` | string | No | Set to `"worktree"` to run in a temporary git worktree [best-practice/claude-subagents.md:34](). |
| `initialPrompt` | string | No | Auto-submitted as first turn when running as main session agent [best-practice/claude-subagents.md:35](). |
| `color` | string | No | CLI output color for transcript distinction (e.g., `green`, `blue`) [best-practice/claude-subagents.md:36](). |

**Sources:** [best-practice/claude-subagents.md:17-36](), [changelog/best-practice/claude-subagents/changelog.md:84](), [changelog/best-practice/claude-subagents/changelog.md:112]()

---

## Official Agent Types

Claude Code bundles five official agent types with specialized configurations [best-practice/claude-subagents.md:40-49]().

| Agent | Model | Tools | Description |
|-------|-------|-------|-------------|
| `general-purpose` | inherit | All | Default for complex multi-step tasks and autonomous work [best-practice/claude-subagents.md:44](). |
| `Explore` | haiku | Read-only | Fast codebase search (no Write or Edit tools) [best-practice/claude-subagents.md:45](). |
| `Plan` | inherit | Read-only | Pre-planning research and implementation design in plan mode [best-practice/claude-subagents.md:46](). |
| `statusline-setup` | sonnet | Read, Edit | Configures the user's Claude Code status line setting [best-practice/claude-subagents.md:47](). |
| `claude-code-guide` | haiku | Specialized | Answers questions about Claude Code features and SDK [best-practice/claude-subagents.md:48](). |

**Sources:** [best-practice/claude-subagents.md:40-49](), [changelog/best-practice/claude-subagents/changelog.md:138]()

---

## Invocation and Data Flow

Subagents are invoked using the `Agent` tool. This tool handles the initialization of the isolated context, model selection, and skill preloading.

**Diagram: Natural Language Space to Code Entity Space (Invocation)**

```mermaid
graph TD
    User["'Update the GDG presentation'"] -- "matches paths rule" --> RuleFile[".claude/rules/presentation.md"]
    
    subgraph "Code Entity Space"
        RuleFile -- "delegates via Agent tool" --> AgentTool["Agent(subagent_type='presentation-claude-gemini')"]
        AgentTool -- "loads definition" --> AgentFile[".claude/agents/presentation-claude-gemini.md"]
        AgentFile -- "preloads" --> SkillFile[".claude/skills/weather-fetcher/SKILL.md"]
        AgentFile -- "reads/writes" --> MemoryStore["~/.claude/projects/PROJECT_ID/memory/"]
    end
    
    AgentFile -- "executes tool" --> WriteTool["Write('presentation/.../index.html')"]
```

**Sources:** [best-practice/claude-subagents.md:23](), [.claude/rules/presentation.md:10-24](), [implementation/claude-subagents-implementation.md:22-40](), [changelog/best-practice/concepts/changelog.md:23]()

---

## Agent Memory System

The `memory` field enables persistent identity across sessions. Unlike the main session's auto-memory, agent memory is scoped specifically to that agent [best-practice/claude-subagents.md:31]().

| Scope | Location | Versioned | Use Case |
|-------|----------|-----------|----------|
| `user` | `~/.claude/agent-memory/<name>/` | No | Global knowledge across all projects [best-practice/claude-subagents.md:31](). |
| `project` | `.claude/agent-memory/<name>/` | Yes | Team-shared project-specific knowledge [best-practice/claude-subagents.md:31](). |
| `local` | `.claude/agent-memory-local/<name>/` | No | Personal project-specific notes [best-practice/claude-subagents.md:31](). |

**Diagram: Memory and Context Injection**

```mermaid
flowchart LR
    subgraph "Filesystem Storage"
        MemoryMD["MEMORY.md (Agent Scoped)"]
        ClaudeMD["CLAUDE.md (Project Scoped)"]
    end

    subgraph "Agent Execution Context"
        SystemPrompt["System Prompt (Body + Memory + Skills)"]
        ToolSet["Allowed Tools (Frontmatter + Inherited)"]
    end

    MemoryMD -- "Injected as persistent state" --> SystemPrompt
    ClaudeMD -- "Injected as project context" --> SystemPrompt
    AgentFile[".claude/agents/weather-agent.md"] -- "Body text injected" --> SystemPrompt
```

**Sources:** [best-practice/claude-subagents.md:31](), [CLAUDE.md:66-69](), [implementation/claude-subagents-implementation.md:22-59]()

---

## Implementation Details

### Tool Restriction and Inheritance
Agents inherit all session tools by default. Using the `tools` field creates an explicit allowlist, while `disallowedTools` removes specific tools from the inherited or specified set [best-practice/claude-subagents.md:23-24]().

### Proactive Invocation
When an agent's `description` contains the keyword `"PROACTIVELY"`, the main Claude session is instructed to automatically spawn that agent when a relevant task is identified, enabling autonomous multi-agent coordination [best-practice/claude-subagents.md:22](). This is used in the presentation system to route edits to specialized agents [CLAUDE.md:33-35]().

### Skill Preloading
The `skills` field in an agent's frontmatter performs "context injection." Unlike the standalone `Skill` tool which might run in a separate context fork, preloaded skills are fully available within the agent's primary system prompt [best-practice/claude-subagents.md:28](), [CLAUDE.md:18]().

**Sources:** [best-practice/claude-subagents.md:17-36](), [CLAUDE.md:33-35](), [CLAUDE.md:18](), [implementation/claude-subagents-implementation.md:38-39]()

---

# Page: Skills

# Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/video-presentation-transcript/1-video-workflow.html](!/video-presentation-transcript/1-video-workflow.html)
- [!/video-presentation-transcript/1-video-workflow.md](!/video-presentation-transcript/1-video-workflow.md)
- [.claude/skills/presentation/presentation-structure/SKILL.md](.claude/skills/presentation/presentation-structure/SKILL.md)
- [.claude/skills/presentation/presentation-styling/SKILL.md](.claude/skills/presentation/presentation-styling/SKILL.md)
- [.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md](.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md)
- [.claude/skills/weather-svg-creator/SKILL.md](.claude/skills/weather-svg-creator/SKILL.md)
- [.claude/skills/weather-svg-creator/examples.md](.claude/skills/weather-svg-creator/examples.md)
- [.claude/skills/weather-svg-creator/reference.md](.claude/skills/weather-svg-creator/reference.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



Skills are configurable, preloadable, and auto-discoverable knowledge units that inject instructions and capabilities into Claude Code's context. They exist in two distinct patterns: **agent skills** (preloaded into agent context via frontmatter) and **standalone skills** (invoked directly via the Skill tool or slash commands). Skills provide progressive disclosure of domain knowledge and enable reusable capabilities across commands and agents.

For command orchestration patterns, see [3.1 Commands](). For agent configuration and skill preloading, see [3.2 Agents and Subagents](). For memory and context management, see [3.4 Memory Systems]().

---

## Skill Types

Claude Code supports two distinct skill patterns with different invocation and context injection behaviors:

**Skill Invocation and Context Flow**
```mermaid
graph TB
    subgraph "Skill_Types"
        AgentSkill["Agent Skill (Preloaded)"]
        StandaloneSkill["Standalone Skill (Invoked)"]
    end
    
    subgraph "Agent_Context"
        AgentDef["Agent Frontmatter (skills: [skill-name])"]
        AgentContext["Agent Isolated Context (Full skill content injected)"]
    end
    
    subgraph "Invocation_Mechanisms"
        SkillTool["Skill Tool: Skill(skill: name)"]
        SlashCmd["Slash Command: /skill-name"]
    end
    
    subgraph "Example_Agent_Skill"
        WFSkill[".claude/skills/internal-logic/SKILL.md (user-invocable: false)"]
        WFAgent[".claude/agents/specialized-agent.md (skills: [internal-logic])"]
    end
    
    subgraph "Example_Standalone_Skill"
        WSSkill[".claude/skills/weather-svg-creator/SKILL.md (user-invocable: true)"]
        WSCommand["/weather-orchestrator (Skill(skill: weather-svg-creator))"]
    end
    
    AgentSkill --> AgentDef
    AgentDef --> AgentContext
    AgentSkill -.->|"Hidden from menu"| WFSkill
    WFSkill --> WFAgent
    
    StandaloneSkill --> SkillTool
    StandaloneSkill --> SlashCmd
    StandaloneSkill -.->|"Example"| WSSkill
    WSSkill --> WSCommand
```

**Pattern Comparison:**

| Pattern | Invocation | Context Injection | `user-invocable` | Example |
|---------|-----------|------------------|------------------|---------|
| **Agent Skill** | Preloaded via `skills:` frontmatter | Full content injected at agent startup | `false` (hidden from `/` menu) | `vibe-to-agentic-framework` |
| **Standalone Skill** | Explicit via Skill tool or `/command` | Loaded when invoked | `true` (default) | `weather-svg-creator` |

**Agent Skills** serve as domain knowledge injected into agent context at startup [best-practice/claude-subagents.md:28-28](). They are not directly invocable by users and exist solely to provide instructions to specific agents. The `user-invocable: false` frontmatter field hides them from the slash command menu [best-practice/claude-skills.md:27-27]().

**Standalone Skills** are explicitly invoked via the Skill tool or as slash commands. They appear in the `/` menu autocomplete and can be called from commands, agents, or directly by users [best-practice/claude-skills.md:21-22]().

**Sources:** [best-practice/claude-skills.md:1-53](), [best-practice/claude-subagents.md:28-28](), [.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:1-4]()

---

## File Structure and Discovery

Skills follow a mandatory directory structure with a `SKILL.md` file containing YAML frontmatter and markdown instructions.

**Code Entity Space to Natural Language Mapping**
```mermaid
graph LR
    subgraph "File_System"
        GlobalSkillsDir["~/.claude/skills/"]
        ProjectSkillsDir[".claude/skills/"]
        SkillDir["{skill-name}/"]
        SkillFile["SKILL.md"]
    end
    
    subgraph "SKILL_md_Structure"
        Frontmatter["YAML Frontmatter (name, description, user-invocable, paths)"]
        Body["Markdown Body (Instructions, Task, Rules)"]
    end
    
    subgraph "System_Interface"
        AutoDiscover["Auto-discovery (via description and paths)"]
        SlashMenu["Slash Command Menu (/name)"]
        SkillToolInvoke["Skill Tool (Skill(skill: name))"]
    end
    
    GlobalSkillsDir --> SkillDir
    ProjectSkillsDir --> SkillDir
    SkillDir --> SkillFile
    SkillFile --> Frontmatter
    SkillFile --> Body
    
    Frontmatter -.->|"If user-invocable: true"| SlashMenu
    Frontmatter --> AutoDiscover
    Body --> SkillToolInvoke
```

### Discovery Mechanisms
Unlike `CLAUDE.md` files which walk up the directory tree, skills are discovered via nested directory scanning.

1.  **Fixed Locations**: Scanned from `~/.claude/skills/` (Global) and `.claude/skills/` (Project) [best-practice/claude-skills.md:21-21]().
2.  **Nested Discovery**: In monorepos, Claude scans for `.claude/skills/` in subdirectories relative to the files being edited [best-practice/claude-skills.md:60-60]().
3.  **On-Demand Loading**: Skill descriptions are loaded into context initially, but full content is only loaded when the skill is invoked [best-practice/claude-skills.md:22-22]().

**Sources:** [best-practice/claude-skills.md:21-60](), [.claude/skills/weather-svg-creator/SKILL.md:1-4]()

---

## Frontmatter Configuration

Skills support 15 frontmatter fields for configuration [best-practice/claude-skills.md:17-17]():

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | No | Display name and `/slash-command` identifier [best-practice/claude-skills.md:21-21]() |
| `description` | string | Recommended | What the skill does; used for auto-discovery [best-practice/claude-skills.md:22-22]() |
| `when_to_use` | string | No | Trigger phrases/example requests for auto-invocation [best-practice/claude-skills.md:23-23]() |
| `argument-hint` | string | No | Hint shown during autocomplete [best-practice/claude-skills.md:24-24]() |
| `arguments` | string/list | No | Named positional arguments for `$name` substitution in content [best-practice/claude-skills.md:25-25]() |
| `disable-model-invocation` | boolean | No | Prevents Claude from automatically invoking this skill [best-practice/claude-skills.md:26-26]() |
| `user-invocable` | boolean | No | If `false`, skill is background knowledge for agents only [best-practice/claude-skills.md:27-27]() |
| `allowed-tools` | string | No | Tools allowed without prompts when skill is active [best-practice/claude-skills.md:28-28]() |
| `model` | string | No | Model override for this skill (haiku, sonnet, opus) [best-practice/claude-skills.md:29-29]() |
| `effort` | string | No | Model effort level (low, medium, high, xhigh, max) [best-practice/claude-skills.md:30-30]() |
| `context` | string | No | Set to `fork` to run in isolated subagent context [best-practice/claude-skills.md:31-31]() |
| `agent` | string | No | Subagent type when `context: fork` is used [best-practice/claude-skills.md:32-32]() |
| `hooks` | object | No | Lifecycle hooks scoped to this skill [best-practice/claude-skills.md:33-33]() |
| `paths` | string/list | No | Glob patterns for auto-activation based on active files [best-practice/claude-skills.md:34-34]() |
| `shell` | string | No | Shell for `!command` blocks (`bash` or `powershell`) [best-practice/claude-skills.md:35-35]() |

**Sources:** [best-practice/claude-skills.md:17-36](), [changelog/best-practice/claude-skills/changelog.md:151-171]()

---

## Official Bundled Skills

Claude Code includes 9 official bundled skills available by default [best-practice/claude-skills.md:39-42]():

| Skill | Description |
|-------|-------------|
| `simplify` | Review changed code for reuse, quality, and efficiency; refactors duplication [best-practice/claude-skills.md:43-43]() |
| `batch` | Run commands across multiple files in bulk [best-practice/claude-skills.md:44-44]() |
| `debug` | Debug failing commands or code issues [best-practice/claude-skills.md:45-45]() |
| `loop` | Run a prompt or slash command on a recurring interval (up to 3 days) [best-practice/claude-skills.md:46-46]() |
| `claude-api` | Triggers on Anthropic SDK imports to help build Claude-powered apps [best-practice/claude-skills.md:47-47]() |
| `fewer-permission-prompts` | Scans transcripts for common read-only Bash/MCP calls to auto-populate settings [best-practice/claude-skills.md:48-48]() |
| `run` | Launch and drive the project's app to see changes working in real-time [best-practice/claude-skills.md:49-49]() |
| `verify` | Build and run the app to confirm code changes without tests [best-practice/claude-skills.md:50-50]() |
| `run-skill-generator` | Teaches `/run` and `/verify` how to build and launch the project [best-practice/claude-skills.md:51-51]() |

**Sources:** [best-practice/claude-skills.md:39-51](), [changelog/best-practice/claude-skills/changelog.md:185-185]()

---

## Repository Examples

### Standalone Skill Pattern
Skills like `weather-svg-creator` are designed to be invoked as standalone units. It specifies its purpose in the frontmatter `description` [.claude/skills/weather-svg-creator/SKILL.md:2-3]() and provides detailed markdown instructions for creating SVG cards [.claude/skills/weather-svg-creator/SKILL.md:10-19](). It utilizes reference files for templates and design specs [.claude/skills/weather-svg-creator/reference.md:1-34]() and includes examples for Celsius and Fahrenheit inputs [.claude/skills/weather-svg-creator/examples.md:1-80]().

### Agent Skill Pattern
The `vibe-to-agentic-framework` skill is a conceptual knowledge unit used to teach the progression from "vibe coding" to "agentic engineering" [.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:8-14](). It defines a 4-level journey system (Low, Medium, High, Pro) used within the presentation-curator agent workflow [.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:22-27]().

### Orchestration Research Agents
The repository includes specialized research agents that monitor documentation drift for skills and commands:
- `workflow-claude-skills-agent`: Analyzes drift in skill frontmatter and bundled skills [changelog/best-practice/claude-skills/changelog.md:1-192]().
- `workflow-claude-subagents-agent`: Research agent that fetches Claude Code docs and analyzes drift in frontmatter and official agents [changelog/best-practice/claude-subagents/changelog.md:1-150]().

**Sources:** [best-practice/claude-skills.md:1-53](), [best-practice/claude-subagents.md:28-28](), [.claude/skills/weather-svg-creator/SKILL.md:1-20](), [.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:1-30](), [changelog/best-practice/claude-skills/changelog.md:1-192](), [changelog/best-practice/claude-subagents/changelog.md:1-150]()

---

# Page: Memory Systems

# Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/boris-cherny.svg](!/tags/boris-cherny.svg)
- [!/tags/orchestration-workflow-hd.svg](!/tags/orchestration-workflow-hd.svg)
- [!/tags/orchestration-workflow.svg](!/tags/orchestration-workflow.svg)
- [!/tags/thariq.svg](!/tags/thariq.svg)
- [.claude/agent-memory/weather-agent/MEMORY.md](.claude/agent-memory/weather-agent/MEMORY.md)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/agents/time-agent.md](.claude/agents/time-agent.md)
- [.claude/agents/weather-agent.md](.claude/agents/weather-agent.md)
- [.claude/agents/workflows/best-practice/workflow-claude-commands-agent.md](.claude/agents/workflows/best-practice/workflow-claude-commands-agent.md)
- [.claude/agents/workflows/best-practice/workflow-claude-skills-agent.md](.claude/agents/workflows/best-practice/workflow-claude-skills-agent.md)
- [.claude/agents/workflows/best-practice/workflow-concepts-agent.md](.claude/agents/workflows/best-practice/workflow-concepts-agent.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/skills/weather-fetcher/SKILL.md](.claude/skills/weather-fetcher/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [best-practice/claude-memory.md](best-practice/claude-memory.md)
- [orchestration-workflow/output.md](orchestration-workflow/output.md)
- [orchestration-workflow/weather.svg](orchestration-workflow/weather.svg)
- [reports/claude-agent-memory.md](reports/claude-agent-memory.md)

</details>



This document covers the memory systems in Claude Code: **CLAUDE.md files** for static project context, **agent memory** (MEMORY.md) for persistent learning, **auto-memory** for the main session, and the **memory scopes** that control where data is stored.

---

## Overview

Claude Code provides three complementary memory systems to manage persistent context and knowledge:

| System | Written By | Read By | Persistence | Purpose |
|--------|-----------|---------|-------------|---------|
| **CLAUDE.md** | You (manual) | Main Claude + all agents | Static files | Project context, conventions, guidelines |
| **Agent Memory** | Agent (automatic) | That specific agent | Per-session files | Agent-specific knowledge accumulation |
| **Auto-memory** | Main Claude (auto) | Main Claude only | User profile | Per-project per-user learning |

These systems work together: `CLAUDE.md` provides universal project context, agent memory enables autonomous learning for subagents, and auto-memory maintains continuity for the primary session.

Sources: [best-practice/claude-memory.md:1-112](), [reports/claude-agent-memory.md:61-70]()

---

## CLAUDE.md Files

`CLAUDE.md` files provide **static project context** that is loaded into Claude's working memory. They contain instructions, conventions, and domain knowledge specific to your project [CLAUDE.md:1-7]().

### File Locations and Hierarchy

Claude Code supports a hierarchical loading system that spans from global user settings to specific project components.

**CLAUDE.md Loading Hierarchy:**

```mermaid
graph TB
    subgraph "Global_Context_(All_Projects)"
        ["GlobalFile"]["~/.claude/CLAUDE.md"]
    end
    
    subgraph "Project_Repository_Root"
        ["RootFile"]["/mymonorepo/CLAUDE.md<br/>(Shared Conventions)"]
    end
    
    subgraph "Component_Context_(Lazy_Loaded)"
        ["Frontend"]["/frontend/CLAUDE.md"]
        ["Backend"]["/backend/CLAUDE.md"]
        ["API"]["/api/CLAUDE.md"]
    end
    
    ["GlobalFile"] -->|"Loaded_in_all_sessions"| ["RootFile"]
    ["RootFile"] -->|"Ancestor_loading_(Always)"| ["Frontend"]
    ["RootFile"] -->|"Ancestor_loading_(Always)"| ["Backend"]
    ["RootFile"] -->|"Ancestor_loading_(Always)"| ["API"]
    
    ["Frontend"] -.->|"Sibling_Isolation"| ["Backend"]
    ["Backend"] -.->|"Sibling_Isolation"| ["API"]
```

**File Hierarchy Definitions:**
- `~/.claude/CLAUDE.md` — Global instructions applied to every Claude Code session regardless of project [CLAUDE.md:80]().
- `CLAUDE.md` — Project root instructions containing repository-wide guidelines [CLAUDE.md:1-7]().
- `component/CLAUDE.md` — Component-specific instructions that load only when interacting with that component [CLAUDE.md:95-97]().

Sources: [CLAUDE.md:75-82](), [best-practice/claude-memory.md:30-112]()

### Loading Behavior: Ancestor vs Descendant

The system uses distinct mechanisms for loading `CLAUDE.md` files based on the current working directory (CWD):

| Location | Load Timing | Behavior |
|----------|-------------|----------|
| **Ancestor** | Immediate at startup | Claude walks **UP** the directory tree and loads every `CLAUDE.md` found [best-practice/claude-memory.md:34-37](). |
| **CWD** | Immediate at startup | The `CLAUDE.md` in your starting directory is always loaded [best-practice/claude-memory.md:68](). |
| **Descendant** | Lazy (on access) | Files in subdirectories are **NOT** loaded until Claude reads/edits files in those folders [best-practice/claude-memory.md:38-41](). |
| **Sibling** | Never | Files in parallel directory branches are never loaded into the current context [best-practice/claude-memory.md:95](). |

Sources: [best-practice/claude-memory.md:30-106](), [CLAUDE.md:95-97]()

### The 200-Line Limit Strategy

Claude Code performs most reliably when context files are concise. While `CLAUDE.md` has a soft recommendation for brevity (under 200 lines) to ensure reliable adherence [CLAUDE.md:94](), the agent memory system uses a hard **200-line threshold** for its primary memory file [reports/claude-agent-memory.md:47]().

**Best Practices for Content:**
- **Overview**: High-level repository purpose and coding standards [CLAUDE.md:5-7]().
- **Component Patterns**: Framework-specific patterns in component-level `CLAUDE.md` files [CLAUDE.md:95-97]().
- **Maintenance**: Perform manual `/compact` at ~50% context usage to keep memory efficient [CLAUDE.md:98]().

Sources: [CLAUDE.md:90-102](), [reports/claude-agent-memory.md:47-51]()

---

## Agent Memory (MEMORY.md)

Introduced in **v2.1.33**, agent memory allows subagents to maintain their own persistent knowledge stores across different sessions and projects [reports/claude-agent-memory.md:14-16]().

### Implementation and Data Flow

When a subagent with memory is invoked, it follows a specific lifecycle to retrieve and update its knowledge.

**Agent Memory Lifecycle:**

```mermaid
sequenceDiagram
    participant User
    participant Agent as ".claude/agents/weather-agent.md"
    participant MEMORY as ".claude/agent-memory/weather-agent/MEMORY.md"
    
    User->>Agent: Invoke weather-agent
    
    Note over Agent,MEMORY: Initialization
    Agent->>MEMORY: Read first 200 lines
    MEMORY-->>Agent: Previous Readings & API Config
    
    Note over Agent: Execution
    Agent->>Agent: Skill(weather-fetcher)
    
    Note over Agent,MEMORY: Persistence
    Agent->>MEMORY: Write new reading (Step 55)
    Agent->>MEMORY: Update topic-specific files
    
    Agent-->>User: Complete Weather Report
```

**Key Implementation Details:**
1. **Startup Injection**: The first 200 lines of the agent's `MEMORY.md` are injected into its system prompt [reports/claude-agent-memory.md:47]().
2. **Auto-Enabled Tools**: Agents with memory are automatically granted `Read`, `Write`, and `Edit` permissions for their memory directory [reports/claude-agent-memory.md:48]().
3. **Autonomous Curation**: If `MEMORY.md` exceeds 200 lines, the agent is instructed to move details into topic-specific files [reports/claude-agent-memory.md:50-51]().

Sources: [reports/claude-agent-memory.md:45-57](), [.claude/agents/weather-agent.md:55](), [.claude/agent-memory/weather-agent/MEMORY.md:1-21]()

### Memory Scopes

Memory can be stored in three distinct scopes, mirroring the settings hierarchy [reports/claude-agent-memory.md:41]():

| Scope | Path | Shared? | Best For |
|-------|------|---------|----------|
| `user` | `~/.claude/agent-memory/<name>/` | No | Cross-project patterns [reports/claude-agent-memory.md:37](). |
| `project` | `.claude/agent-memory/<name>/` | Yes | Team-shared knowledge [reports/claude-agent-memory.md:38](). |
| `local` | `.claude/agent-memory-local/<name>/` | No | Personal project-specific notes [reports/claude-agent-memory.md:39](). |

Sources: [reports/claude-agent-memory.md:33-41]()

### Configuration in Agent Frontmatter

Memory is enabled via the `memory` field in the agent's YAML frontmatter [reports/claude-agent-memory.md:18-24]().

**Example Configuration (Weather Agent):**
```yaml
---
name: weather-agent
model: sonnet
memory: project
skills:
  - weather-fetcher
---
```
[.claude/agents/weather-agent.md:1-13]()

The `memory` field determines where the agent looks for its `MEMORY.md` file and where it persists new information [reports/claude-agent-memory.md:68]().

Sources: [.claude/agents/weather-agent.md:1-13](), [reports/claude-agent-memory.md:18-29]()

---

## Memory vs. Skills vs. Rules

The following diagram bridges Natural Language concepts to the specific Code Entities used in the repository's memory architecture.

**Memory System Entity Map:**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["Static"]["'How we code here'"]
        ["Dynamic"]["'What I learned last time'"]
        ["Instructional"]["'How to call the API'"]
    end

    subgraph "Code_Entity_Space"
        ["CLAUDEMD"]["CLAUDE.md"]
        ["AgentFile"][".claude/agents/weather-agent.md"]
        ["MemFile"][".claude/agent-memory/weather-agent/MEMORY.md"]
        ["SkillFile"][".claude/skills/weather-fetcher/SKILL.md"]
    end

    ["Static"] --> ["CLAUDEMD"]
    ["Dynamic"] --> ["AgentFile"]
    ["AgentFile"] -->|"updates/reads"| ["MemFile"]
    ["Instructional"] --> ["SkillFile"]
```

**Usage Matrix:**

| Requirement | Recommended Entity | Source |
|-------------|-------------------|--------|
| Universal project overview | `CLAUDE.md` | [CLAUDE.md:5-7]() |
| Agent-specific learning | `memory: <scope>` | [reports/claude-agent-memory.md:68]() |
| Reusable tool-like logic | `SKILL.md` | [.claude/skills/weather-fetcher/SKILL.md:1-7]() |
| Timezone/Static constraints | Agent System Prompt | [.claude/agents/time-agent.md:40-45]() |

Sources: [CLAUDE.md:1-122](), [reports/claude-agent-memory.md:61-70](), [.claude/skills/weather-fetcher/SKILL.md:1-7]()

---

## Summary of Best Practices

1. **Memory Curation**: Let the agent move specific data to topic files (e.g., `react-patterns.md`) once `MEMORY.md` hits 200 lines [reports/claude-agent-memory.md:50-51]().
2. **Explicit Instructions**: Include `"Before starting, review your memory. After completing, update your memory..."` in agent prompts to ensure persistence [reports/claude-agent-memory.md:98]().
3. **Scope Selection**: Use `user` scope for cross-project knowledge (like `code-reviewer`) and `project` scope for team-shared technical decisions (like `api-developer`) [reports/claude-agent-memory.md:78-92]().
4. **Self-Evolution**: Specialized agents like `presentation-claude-gemini` should update their own memory and "Learnings" section after every execution to prevent knowledge drift [.claude/agents/presentation-claude-gemini.md:96-103]().

Sources: [reports/claude-agent-memory.md:96-101](), [.claude/agents/presentation-claude-gemini.md:96-112]()

---

# Page: Rules

# Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/markdown-docs.md](.claude/rules/markdown-docs.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [best-practice/claude-mcp.md](best-practice/claude-mcp.md)

</details>



The `.claude/rules/` directory system provides modular, path-scoped instructions that extend `CLAUDE.md`. Rules enable splitting large instruction sets into focused, manageable files that apply conditionally based on file paths being accessed [CLAUDE.md:94-95](), [.claude/rules/presentation.md:1-4](), [.claude/rules/markdown-docs.md:1-4]().

For information about the hierarchical `CLAUDE.md` loading system, see [Memory Systems](3.4). For broader context management patterns, see [CLAUDE.md Files](5.1).

---

## Purpose and Scope

Rules are markdown files stored in `.claude/rules/` directories that provide context-specific instructions to Claude Code. Unlike `CLAUDE.md` files which load based on directory hierarchy at startup, rules are path-scoped—they activate only when Claude accesses files matching their glob patterns defined in the file frontmatter [CLAUDE.md:95](), [.claude/rules/presentation.md:1-4](), [.claude/rules/markdown-docs.md:1-4]().

### When to Use Rules

| Use Case | Rule Files | CLAUDE.md |
|----------|------------|-----------|
| **Splitting large instructions** | ✓ (Recommended > 200 lines) | - |
| **Path-specific conventions** | ✓ (e.g., `presentation/**`) | - |
| **Language-specific guidelines** | ✓ (e.g., `**/*.md`) | - |
| **Component-specific patterns** | ✓ | - |
| **Repository-wide conventions** | - | ✓ |
| **Always-loaded context** | - | ✓ |
| **Project structure overview** | - | ✓ |

**Sources:** [CLAUDE.md:94-95](), [.claude/rules/presentation.md:1-4](), [.claude/rules/markdown-docs.md:1-4]()

---

## Directory Structure

Rules files can exist at multiple levels to provide a balance between global preferences and project-specific requirements.

```text
~/.claude/rules/                    # Global rules (all sessions)
/project/.claude/rules/             # Project rules (this repository)
/project/component/.claude/rules/   # Component rules (this subtree)
```

### Rules Precedence and Scoping

Title: "Rules Precedence and Scoping"

```mermaid
graph TB
    Global["~/.claude/rules/<br/>Global rules<br/>(all sessions)"]
    ProjectRoot["/project/.claude/rules/<br/>Project-level rules<br/>(repository-wide)"]
    ComponentA["/project/frontend/.claude/rules/<br/>Component rules<br/>(frontend-scoped)"]
    ComponentB["/project/backend/.claude/rules/<br/>Component rules<br/>(backend-scoped)"]
    
    Global -->|"Lower precedence"| ProjectRoot
    ProjectRoot -->|"Lower precedence"| ComponentA
    ProjectRoot -->|"Lower precedence"| ComponentB
```

**Precedence**: Component rules override project rules, which override global rules. This mirrors the configuration hierarchy where project-scoped settings override global settings [CLAUDE.md:75-80]().

**Sources:** [CLAUDE.md:75-80](), [.claude/rules/presentation.md:1-4](), [.claude/rules/markdown-docs.md:1-4]()

---

## File Format

Rules files are standard markdown. They use a YAML frontmatter block to define the `paths` for glob matching [.claude/rules/presentation.md:1-4](). If frontmatter is omitted, the rule loads into every session like a `CLAUDE.md` file [CLAUDE.md:95]().

### Path-Scoped Rule File Example

```markdown
---
paths:
  - "**/*.md"
---

# Markdown Docs

## Documentation Standards

- Keep files focused and concise — one topic per file
- Use relative links between docs
```

**Sources:** [CLAUDE.md:95](), [.claude/rules/markdown-docs.md:1-12]()

---

## Loading Mechanism

Rules are injected into the context dynamically when specific files are read or edited, rather than being loaded entirely at startup [CLAUDE.md:95]().

### Context Injection Flow: CLAUDE.md vs Rules

Title: "Context Injection Flow: CLAUDE.md vs Rules"

```mermaid
graph TB
    subgraph "Startup_Loading"
        Startup["Session Start"]
        WalkUp["Walk UP directory tree<br/>Load all CLAUDE.md"]
        
        Startup --> WalkUp
    end
    
    subgraph "Dynamic_Rules_Loading"
        FileEvent["File Access Event<br/>(Read/Write/Edit)"]
        GlobMatch["Match file path against<br/>.claude/rules/*.md frontmatter paths"]
        Inject["Inject matching rule<br/>into Active Context"]
        
        FileEvent --> GlobMatch
        GlobMatch --> Inject
    end
```

**Sources:** [CLAUDE.md:94-95](), [.claude/rules/markdown-docs.md:1-4](), [.claude/rules/presentation.md:1-4]()

---

## Memory System Architecture

Rules complement the broader memory system consisting of `CLAUDE.md` files and agent memory [CLAUDE.md:69]().

Title: "Claude Code Memory Architecture"

```mermaid
graph TB
    subgraph "Always_Loaded_Context"
        GlobalCLAUDE["~/.claude/CLAUDE.md"]
        ProjectCLAUDE["/project/CLAUDE.md"]
    end
    
    subgraph "Path_Scoped_Context"
        ProjectRules["/project/.claude/rules/*.md"]
        ComponentRules["/project/component/.claude/rules/*.md"]
    end
    
    subgraph "Agent_Specific_Context"
        AgentMemory["MEMORY.md<br/>(Project-scoped)"]
    end
    
    GlobalCLAUDE -->|"Startup"| SessionContext["Active Session Context"]
    ProjectCLAUDE -->|"Startup"| SessionContext
    
    ProjectRules -->|"On Path Match"| SessionContext
    ComponentRules -->|"On Path Match"| SessionContext
    
    AgentMemory -->|"Persistent Identity"| AgentContext["Agent Context"]
    SessionContext -->|"Inherited"| AgentContext
```

**Sources:** [CLAUDE.md:69](), [CLAUDE.md:94-95](), [.claude/rules/presentation.md:1-4](), [.claude/rules/markdown-docs.md:1-4]()

---

## Use Cases and Patterns

### Pattern 1: Delegation Rules
Rules can enforce architectural patterns, such as mandating that certain files only be edited by specific agents. This prevents knowledge drift and ensures specialized skills are utilized [.claude/rules/presentation.md:28-30]().

**Example: Presentation Delegation**
The presentation rule ensures all changes to presentation HTML files are handled by specialized agents like `presentation-vibe-coding` or `presentation-claude-gemini` [.claude/rules/presentation.md:6-16]().

Title: "Rule to Agent Delegation Flow"

```mermaid
graph LR
    User["User Request"] --> RuleMatch["Rule Match:<br/>.claude/rules/presentation.md"]
    RuleMatch --> Delegate["Invoke Agent Tool"]
    Delegate --> Agent1["Agent(subagent_type='presentation-vibe-coding')"]
    Delegate --> Agent2["Agent(subagent_type='presentation-claude-gemini')"]
    Delegate --> Agent3["Agent(subagent_type='presentation-claude-code')"]
```

**Sources:** [.claude/rules/presentation.md:1-26](), [.claude/agents/presentation-vibe-coding.md:2-3](), [.claude/agents/presentation-claude-gemini.md:2-3]()

### Pattern 2: Documentation Standards
Rules can enforce formatting and structural conventions across the repository, such as link types and file locations [.claude/rules/markdown-docs.md:8-21]().

```markdown
---
paths:
  - "**/*.md"
---

# Markdown Docs

## Structure Conventions
- Best practice docs go in best-practice/
- Implementation docs go in implementation/
```

**Sources:** [.claude/rules/markdown-docs.md:1-21]()

---

## Implementation Details: Presentation Rules

The codebase implements a strict routing logic within `.claude/rules/presentation.md` to map specific file paths to specialized subagents.

| File Path | Responsible Agent | Logic Source |
|-----------|-------------------|--------------|
| `presentation/vibe-coding-to-agentic-engineering/**` | `presentation-vibe-coding` | [.claude/rules/presentation.md:14]() |
| `presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/**` | `presentation-claude-gemini` | [.claude/rules/presentation.md:15]() |
| `presentation/claude-code-best-practice/**` | `presentation-claude-code` | [.claude/rules/presentation.md:16]() |

Title: "Path-to-Agent Entity Mapping"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserReq["'Update the GDG presentation'"]
    end

    subgraph "Code_Entity_Space_Rules"
        RuleFile[".claude/rules/presentation.md"]
        RuleLogic["Delegation Rule: Route by Path"]
    end

    subgraph "Code_Entity_Space_Agents"
        AgentGemini[".claude/agents/presentation-claude-gemini.md"]
        AgentVibe[".claude/agents/presentation-vibe-coding.md"]
    end

    UserReq --> RuleFile
    RuleFile --> RuleLogic
    RuleLogic -->|"path: presentation/2026-04-25-gdg-..."| AgentGemini
    RuleLogic -->|"path: presentation/vibe-coding-..."| AgentVibe
```

**Sources:** [.claude/rules/presentation.md:10-24](), [.claude/agents/presentation-claude-gemini.md:1-3](), [.claude/agents/presentation-vibe-coding.md:1-3]()

---

## Best Practices

1.  **Keep it Focused**: Maintain rules under 200 lines for maximum model adherence (mirrors `CLAUDE.md` best practices) [CLAUDE.md:94]().
2.  **Use Narrow Scopes**: Use specific `paths` patterns (e.g., `presentation/**`) to minimize context noise [.claude/rules/presentation.md:2-3]().
3.  **Delegate via Rules**: Use rules to instruct Claude to delegate tasks to specialized agents via the `Agent` tool [.claude/rules/presentation.md:17-24]().
4.  **Version Control**: Commit `.claude/rules/` to the repository to ensure team-wide consistency [.claude/rules/markdown-docs.md:13-21]().

**Sources:** [CLAUDE.md:94-95](), [.claude/rules/presentation.md:1-29](), [.claude/rules/markdown-docs.md:1-28]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



The Configuration System in Claude Code provides a hierarchical, multi-level settings architecture that controls permissions, model selection, MCP server integration, hooks, sandbox isolation, UI customization, and environment variables. This system manages over 80 settings and 180+ environment variables to orchestrate autonomous agent behavior. [best-practice/claude-settings.md:6-6]()

For information about individual settings fields and their values, see [Settings Hierarchy](#4.1). For permission-specific configuration, see [Permissions System](#4.2). For sandbox isolation settings, see [Sandbox Security](#4.3). For environment variables configurable via `settings.json`, see [Environment Variables](#4.4). For model selection and aliases, see [Model Configuration](#4.5).

---

## Settings Hierarchy and Precedence

Claude Code implements a five-level settings hierarchy with an additional managed policy layer. Settings from higher-priority sources override those from lower-priority sources, except for array values (like `permissions.allow`) which are **concatenated and deduplicated** across scopes. Deny rules always take precedence regardless of source level. [best-practice/claude-settings.md:32-61]()

**Natural Language to Code Entity: Settings Precedence (Diagram 1)**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Org["Organizational Policy"]
        NL_Sess["Session Flag"]
        NL_Local["Personal Project Preference"]
        NL_Team["Team Standard"]
        NL_Global["Global Default"]
    end

    subgraph "Code_Entity_Space"
        Managed["1. managed-settings.json<br/>(Highest Priority)"]
        CLI["2. Command Line Args<br/>(e.g. --model)"]
        Local["3. .claude/settings.local.json"]
        Project["4. .claude/settings.json"]
        User["5. ~/.claude/settings.json"]
    end

    NL_Org --> Managed
    NL_Sess --> CLI
    NL_Local --> Local
    NL_Team --> Project
    NL_Global --> User

    Managed --> Merger["Settings Merger Logic"]
    CLI --> Merger
    Local --> Merger
    Project --> Merger
    User --> Merger

    Merger --> Runtime["Effective Config"]
```
Sources: [best-practice/claude-settings.md:32-61](), [changelog/best-practice/claude-settings/changelog.md:20-20]()

### Managed Settings Internal Precedence

Within the managed tier, precedence is strictly enforced. Delivery methods include MDM profiles, Registry policies, and file-based configurations using the `managed-settings.d/` drop-in directory pattern (v2.1.83). Precedence within the managed tier follows: server-managed > MDM/OS-level policies > file-based > HKCU registry. [best-practice/claude-settings.md:44-51]()

| Priority | Source | Location |
|----------|--------|----------|
| 1 | Server-managed | Remote delivery |
| 2 | MDM profiles | macOS: `com.anthropic.claudecode` plist |
| 3 | Registry policies | Windows: `HKLM\SOFTWARE\Policies\ClaudeCode` |
| 4 | File-based | `managed-settings.d/*.json` + `managed-settings.json` |

Sources: [best-practice/claude-settings.md:44-51]()

---

## Configuration Files

**Configuration File Locations and Roles (Table 1)**

| File Path | Scope | Shared? | Git Tracking | Purpose |
|-----------|-------|---------|--------------|---------|
| `managed-settings.json` | Organization | Yes | No | Enforced security policies [best-practice/claude-settings.md:38]() |
| `.claude/settings.local.json` | Project | No | No | Personal project overrides [best-practice/claude-settings.md:40]() |
| `.claude/settings.json` | Project | Yes | Yes | Team-shared configuration [.claude/settings.json:1-85]() |
| `~/.claude/settings.json` | User | N/A | N/A | Global personal defaults [best-practice/claude-settings.md:42]() |

### Managed Settings File Paths

| Platform | Path |
|----------|------|
| macOS | `/Library/Application Support/ClaudeCode/managed-settings.json` |
| Linux/WSL | `/etc/claude-code/managed-settings.json` |
| Windows | `C:\Program Files\ClaudeCode\managed-settings.json` |

Sources: [best-practice/claude-settings.md:48-53]()

---

## Configuration Loading and Merging

**Configuration Loading Flow (Diagram 2)**

```mermaid
graph LR
    Startup["Claude Code Startup"]
    
    LoadManaged["Load Managed Settings"]
    LoadCLI["Parse CLI Arguments"]
    LoadLocal["Load .claude/settings.local.json"]
    LoadProject["Load .claude/settings.json"]
    LoadUser["Load ~/.claude/settings.json"]
    
    Merge["Merge All Sources"]
    
    ArrayConcat["Array Fields:<br/>Concatenate + Deduplicate"]
    ObjectMerge["Object Fields:<br/>Deep merge"]
    DenyPrecedence["Deny Rules:<br/>Absolute Priority"]
    
    Runtime["Runtime Configuration"]
    
    Startup --> LoadManaged
    Startup --> LoadCLI
    Startup --> LoadLocal
    Startup --> LoadProject
    Startup --> LoadUser
    
    LoadManaged --> Merge
    LoadCLI --> Merge
    LoadLocal --> Merge
    LoadProject --> Merge
    LoadUser --> Merge
    
    Merge --> ArrayConcat
    Merge --> ObjectMerge
    Merge --> DenyPrecedence
    
    ArrayConcat --> Runtime
    ObjectMerge --> Runtime
    DenyPrecedence --> Runtime
```
Sources: [best-practice/claude-settings.md:32-61](), [changelog/best-practice/claude-settings/changelog.md:46-46]()

---

## Configuration Domains

The configuration system controls several major functional domains:

**Natural Language to Code Entity: Configuration Domains (Diagram 3)**

```mermaid
graph TB
    subgraph "NL_Concept"
        NL_Perm["Who can do what?"]
        NL_Mod["Which model is used?"]
        NL_Tool["External Tooling"]
        NL_Hook["Lifecycle Triggers"]
        NL_Sand["Execution Barrier"]
        NL_UI["Visual Theme"]
    end

    subgraph "Code_Setting_Keys"
        Permissions["permissions.allow<br/>permissions.deny"]
        Models["model<br/>modelOverrides"]
        MCP["mcpServers<br/>.mcp.json"]
        Hooks["hooks.PreToolUse<br/>hooks.SessionStart"]
        Sandbox["sandbox.enabled<br/>sandbox.filesystem"]
        UI["statusLine<br/>spinnerVerbs"]
    end

    NL_Perm --> Permissions
    NL_Mod --> Models
    NL_Tool --> MCP
    NL_Hook --> Hooks
    NL_Sand --> Sandbox
    NL_UI --> UI
```
Sources: [best-practice/claude-settings.md:64-231](), [.claude/settings.json:2-88]()

### Permissions Domain
Controls tool access via `allow`, `ask`, and `deny` rules. Patterns support wildcards like `Edit(*)` or `Bash(*)`. Specific dangerous patterns like `Bash(rm *)` or `Bash(kill *)` are typically placed in the `ask` array to require manual confirmation. [.claude/settings.json:2-56]()

### Model Domain
Controls selection via the `model` key (e.g., `"sonnet"`, `"opus"`, `"haiku"`) and `modelOverrides` for provider-specific IDs like Bedrock ARNs. [best-practice/claude-settings.md:71-79](), [changelog/best-practice/claude-settings/changelog.md:55-55]()

### MCP Domain
Integrates Model Context Protocol servers via `.mcp.json` or `settings.json`. Managed by flags like `enableAllProjectMcpServers` and `allowManagedMcpServersOnly`. [.claude/settings.json:85-85](), [README.md:29-29](), [changelog/best-practice/claude-settings/changelog.md:17-17]()

### Hooks Domain
Configures handlers for lifecycle events including `PreToolUse`, `SessionStart`, and `SubagentStart`. There are 27 official hook events available as of v2.1.145, including `InstructionsLoaded` and `PermissionDenied`. [.claude/settings.json:86-260](), [.claude/hooks/HOOKS-README.md:4-35]()

### Sandbox Domain
Controls execution isolation and filesystem access via `sandbox.filesystem.allowWrite`, `denyRead`, etc., using path prefix semantics (`//`, `~/`, `/`, `./`). [changelog/best-practice/claude-settings/changelog.md:21-21]()

### UI Domain
Customizes the terminal experience using `statusLine`, `spinnerVerbs`, `spinnerTipsOverride`, and `outputStyle`. [.claude/settings.json:57-75]()

---

## Environment Variables

Claude Code supports variables set in the shell or via the `env` field in `settings.json`. [.claude/settings.json:82-84]()

| Variable | Scope | Purpose |
|----------|-------|---------|
| `ANTHROPIC_API_KEY` | Runtime | Primary authentication [best-practice/claude-settings.md:6-6]() |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | Runtime | Memory compaction threshold (default 80%) [.claude/settings.json:83-83]() |
| `CLAUDE_CODE_MAX_OUTPUT_TOKENS` | Runtime | Controls response length [changelog/best-practice/claude-settings/changelog.md:39-39]() |
| `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS` | Startup | Disables git-related system prompts [changelog/best-practice/claude-settings/changelog.md:18-18]() |
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` | Startup | Enables experimental agent team hooks (15-17) [.claude/hooks/HOOKS-README.md:37-37]() |

---

## Related Pages

- **Settings Hierarchy** — [Settings Hierarchy](#4.1) — Detailed precedence model
- **Permissions System** — [Permissions System](#4.2) — Pattern matching and modes
- **Sandbox Security** — [Sandbox Security](#4.3) — Isolation and proxy settings
- **Environment Variables** — [Environment Variables](#4.4) — Startup vs Runtime variables
- **Model Configuration** — [Model Configuration](#4.5) — Selection, effort, and aliases
- **Project Structure** — [Project Structure](#4.6) — Organization of the `.claude/` directory

Sources: [best-practice/claude-settings.md:1-43](), [README.md:20-37]()

---

# Page: Settings Hierarchy

# Settings Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [reports/claude-agent-sdk-vs-cli-system-prompts.md](reports/claude-agent-sdk-vs-cli-system-prompts.md)
- [reports/claude-global-vs-project-settings.md](reports/claude-global-vs-project-settings.md)
- [reports/claude-in-chrome-v-chrome-devtools-mcp.md](reports/claude-in-chrome-v-chrome-devtools-mcp.md)
- [reports/claude-skills-for-larger-mono-repos.md](reports/claude-skills-for-larger-mono-repos.md)

</details>



This page explains Claude Code's configuration precedence model: a 5-level user-writable override chain plus an organization-enforced policy layer. Understanding this hierarchy is essential for correctly configuring team settings, personal overrides, and temporary session modifications.

For the complete list of available settings fields and their types, see [11.5 Settings Fields Reference](). For permission-specific precedence rules, see [4.2 Permissions System]().

---

## Overview

Claude Code resolves settings through a priority chain where higher-priority layers override lower ones. There are 6 total layers:

| Priority | Location | Scope | Shared? | Purpose |
|----------|----------|-------|---------|---------|
| **0 (Policy)** | `managed-settings.json` or MDM/Registry | Organization | Yes | Security policies that cannot be overridden [best-practice/claude-settings.md:38]() |
| **1** | Command line arguments | Session | N/A | Temporary single-session overrides [best-practice/claude-settings.md:39]() |
| **2** | `.claude/settings.local.json` | Project | No (ignored) | Personal project-specific [best-practice/claude-settings.md:40]() |
| **3** | `.claude/settings.json` | Project | Yes (committed) | Team-shared settings [best-practice/claude-settings.md:41]() |
| **4** | `~/.claude/settings.local.json` | User | N/A | Personal global overrides [reports/claude-global-vs-project-settings.md:77]() |
| **5** | `~/.claude/settings.json` | User | N/A | Global personal defaults [best-practice/claude-settings.md:42]() |

**Sources:** [best-practice/claude-settings.md:32-43](), [reports/claude-global-vs-project-settings.md:68-80](), [changelog/best-practice/claude-settings/changelog.md:46]()

---

## Priority Chain Diagram

The following diagram illustrates the flow of configuration data from the most restrictive policy layer down to the user's global defaults.

**Figure 1: Configuration Precedence Flow**
```mermaid
graph TB
    subgraph "High Precedence (Overrides Lower)"
        PolicyLayer["Policy Layer (managed-settings.json, MDM, Registry)"] --> CLIArgs["Priority 1: CLI Arguments (--settings, --model, etc)"]
        CLIArgs --> ProjectLocal["Priority 2: .claude/settings.local.json (git-ignored)"]
    end

    subgraph "Low Precedence"
        ProjectShared["Priority 3: .claude/settings.json (committed)"] --> UserLocal["Priority 4: ~/.claude/settings.local.json"]
        UserLocal --> UserGlobal["Priority 5: ~/.claude/settings.json"]
    end
    
    Final["Final Resolved Configuration"]
    
    ProjectLocal --> ProjectShared
    UserGlobal --> Final
    
    PolicyLayer -.->|"Enforces deny rules, managed settings"| Final
    CLIArgs -.-> Final
    ProjectLocal -.-> Final
    ProjectShared -.-> Final
    UserLocal -.-> Final
```

**Sources:** [best-practice/claude-settings.md:32-59](), [reports/claude-global-vs-project-settings.md:68-80]()

---

## Policy Layer (Priority 0)

The policy layer is organization-enforced and **cannot be overridden** by any user-writable settings [best-practice/claude-settings.md:44]().

### File-Based: `managed-settings.json` and `.d/` Fragments
As of v2.1.83, Claude Code supports a drop-in directory `managed-settings.d/` alongside the main file for independent policy fragments [best-practice/claude-settings.md:49]().
- **macOS:** `/Library/Application Support/ClaudeCode/managed-settings.json` [best-practice/claude-settings.md:48]()
- **Linux/WSL:** `/etc/claude-code/managed-settings.json` [best-practice/claude-settings.md:48]()
- **Windows:** `C:\Program Files\ClaudeCode\managed-settings.json` [best-practice/claude-settings.md:48]()

Following systemd conventions, `managed-settings.json` is merged first as the base, then all `*.json` files in `managed-settings.d/` are sorted alphabetically and merged on top [best-practice/claude-settings.md:49](). Within the file-based tier, scalar values are overridden, while arrays are concatenated and de-duplicated [best-practice/claude-settings.md:49]().

### Managed-only Settings
Certain keys are only effective or typically restricted to the managed layer:
- `allowManagedPermissionRulesOnly`: If `true`, ignores all user/project `allow`, `ask`, `deny` rules [changelog/best-practice/claude-settings/changelog.md:38]().
- `allow_remote_sessions`: Controls Remote Control/web session access (defaults to `true`) [changelog/best-practice/claude-settings/changelog.md:56]().
- `allowManagedMcpServersOnly`: Restricts MCP usage to organization-approved servers [best-practice/claude-settings.md:49](), [changelog/best-practice/claude-settings/changelog.md:17]().
- `policyHelper`: An admin-deployed executable that computes managed settings dynamically at startup (v2.1.136+) [best-practice/claude-settings.md:62]().
- `parentSettingsBehavior`: Controls whether settings from an embedding host process (SDK parent) apply when an admin-deployed tier is present [best-practice/claude-settings.md:61]().

### Platform-Specific Delivery
- **macOS MDM**: Property list at `com.anthropic.claudecode` [best-practice/claude-settings.md:46]().
- **Windows Registry**: `HKLM\SOFTWARE\Policies\ClaudeCode` (Admin) and `HKCU\SOFTWARE\Policies\ClaudeCode` (User-level, lowest policy priority) [best-practice/claude-settings.md:47]().

**Sources:** [best-practice/claude-settings.md:44-63](), [changelog/best-practice/claude-settings/changelog.md:38-56]()

---

## Priority 1: CLI Arguments

Session-specific overrides passed as command-line flags. These apply only to the current invocation.

| Flag | Setting Affected |
|------|------------------|
| `--settings <PATH\|JSON>` | Entire settings object override |
| `--model <NAME>` | `model` [best-practice/claude-settings.md:78]() |
| `--permission-mode <MODE>`| `permissions.defaultMode` |
| `--agent <NAME>` | `agent` [best-practice/claude-settings.md:79]() |

**Sources:** [best-practice/claude-settings.md:39, 78-79](), [README.md:37]()

---

## Project Settings (Priority 2 & 3)

### Priority 2: Project Local Settings
**File:** `.claude/settings.local.json`
Git-ignored file for personal preferences within a specific project [best-practice/claude-settings.md:40](). This is ideal for setting `env` variables that contain local paths or personal API keys not shared with the team.

### Priority 3: Project Shared Settings
**File:** `.claude/settings.json`
Version-controlled team configuration. This file is committed to the repository to ensure all team members share the same base configuration [best-practice/claude-settings.md:41]().

**Example from this repository:**
- **General**: Configures `$schema` for validation and sets `model` overrides [best-practice/claude-settings.md:77-78]().
- **Cleanup**: Sets `cleanupPeriodDays` to `30` for session transcript maintenance [best-practice/claude-settings.md:82]().

**Sources:** [best-practice/claude-settings.md:40-41, 77-82](), [reports/claude-global-vs-project-settings.md:75-76]()

---

## Merge Behavior and Precedence Rules

### Array Settings: Concatenated
Array-valued settings (e.g., `permissions.allow`) are **concatenated and deduplicated** across all priority levels [best-practice/claude-settings.md:67](). This ensures that project-specific permissions add to, rather than replace, global permissions.

**Figure 2: Array Concatenation Logic**
```mermaid
graph LR
    subgraph "Priority 5: User Global"
        UserGlobalPermissions["permissions.allow: ['Edit(*)', 'Write(*)']"]
    end
    
    subgraph "Priority 3: Project Shared"
        ProjectSharedPermissions["permissions.allow: ['Bash', 'WebFetch(*)']"]
    end
    
    subgraph "Final Resolved"
        FinalPermissions["permissions.allow: ['Edit(*)', 'Write(*)', 'Bash', 'WebFetch(*)']"]
    end
    
    UserGlobalPermissions --> FinalPermissions
    ProjectSharedPermissions --> FinalPermissions
```

### Scalar Settings: Replaced
Non-array settings (e.g., `model`, `language`, `cleanupPeriodDays`) use standard precedence where the highest priority level replaces the value from lower levels [best-practice/claude-settings.md:51]().

### Deny Rules: Safety Precedence
`deny` rules have the highest safety precedence. They cannot be overridden by lower-priority `allow` or `ask` rules [best-practice/claude-settings.md:65](). If a managed policy denies a path, no local `settings.json` can allow it.

**Sources:** [best-practice/claude-settings.md:51-67]()

---

## Implementation and Data Flow

The configuration system loads settings sequentially at startup, merging them into an active session state.

**Figure 3: Startup Configuration Resolution**
```mermaid
graph TD
    StartupProcess["Startup Process"] --> LoadPolicy["Load Policy Layer (managed-settings.json, MDM, Registry)"]
    LoadPolicy --> LoadUserGlobal["Load Priority 5 (~/.claude/settings.json)"]
    LoadUserGlobal --> LoadUserLocal["Load Priority 4 (~/.claude/settings.local.json)"]
    LoadUserLocal --> LoadProjectShared["Load Priority 3 (.claude/settings.json)"]
    LoadProjectShared --> LoadProjectLocal["Load Priority 2 (.claude/settings.local.json)"]
    LoadProjectLocal --> ParseCLI["Parse Priority 1 (CLI Flags)"]
    
    ParseCLI --> ActiveSessionConfig["Active Session Config (Deep Merge Objects, Concatenate Arrays)"]
    
    ActiveSessionConfig --> PermissionSystem["Permission System (Enforce Deny > Allow)"]
    ActiveSessionConfig --> EnvVars["Environment Variables (Populate 'env' field)"]
    ActiveSessionConfig --> StatusLineSetup["Status Line Setup (Apply theme/colors)"]
```

**Sources:** [best-practice/claude-settings.md:32-67](), [reports/claude-global-vs-project-settings.md:68-80]()

---

## Verifying Active Configuration

To inspect the currently resolved configuration and diagnose hierarchy issues, use the following commands:
- `/config`: Displays the active settings as resolved by the hierarchy [README.md:33](). As of v2.1.126, changes made through the interactive Config UI are persisted to `~/.claude/settings.json` [best-practice/claude-settings.md:55]().
- `/doctor`: Runs environment diagnostics and checks for configuration issues, including managed policy violations [README.md:37]().
- `/usage`: Checks plan limits and rate limit status which may be affected by managed `availableModels` [README.md:37](), [best-practice/claude-settings.md:87]().

**Sources:** [README.md:33-37](), [best-practice/claude-settings.md:55, 87]()

---

# Page: Permissions System

# Permissions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



The permissions system controls what tools and operations Claude can perform through a rule-based allow/ask/deny configuration. This system provides granular control over file access, bash command execution, web requests, agent spawning, skill invocation, and MCP server tool usage.

For settings hierarchy and precedence levels, see **4.1 Settings Hierarchy**. For sandbox security controls that work alongside permissions, see **4.3 Sandbox Security**. For MCP server configuration, see **7.2 MCP Servers**.

---

## Permission Structure

Permissions are configured in the `permissions` object within `settings.json` [[.claude/settings.json:3-56]](). The system uses three rule arrays that are evaluated in order:

| Field | Type | Purpose | Priority |
|-------|------|---------|----------|
| `deny` | array | Block tool use entirely | Highest |
| `ask` | array | Require user confirmation | Medium |
| `allow` | array | Execute without prompting | Lowest |

Additional configuration fields control permission behavior:

| Field | Type | Description |
|-------|------|-------------|
| `additionalDirectories` | array | Extra directories Claude can access [[best-practice/claude-settings.md:172]]() |
| `defaultMode` | string | Default permission mode on startup [[best-practice/claude-settings.md:181]]() |
| `disableBypassPermissionsMode` | boolean | Prevent bypass mode activation [[best-practice/claude-settings.md:185]]() |
| `allowManagedPermissionRulesOnly` | boolean | Only managed rules apply; user/project rules ignored [[best-practice/claude-settings.md:182]]() |
| `allow_remote_sessions` | boolean | Allow Remote Control and web sessions [[best-practice/claude-settings.md:183]]() |

Sources: [[.claude/settings.json:3-56]](), [[best-practice/claude-settings.md:172-185]]()

---

## Permission Evaluation Flow

Title: Permission Decision Logic
```mermaid
graph TB
    Request["Tool Request<br/>(e.g., Bash, Edit, Agent)"]
    
    subgraph "Evaluation Chain"
        Managed["Check Managed Rules<br/>(allowManagedPermissionRulesOnly)"]
        Deny["Check deny rules<br/>(highest precedence)"]
        Ask["Check ask rules<br/>(medium precedence)"]
        Allow["Check allow rules<br/>(lowest precedence)"]
    end
    
    subgraph "Permission Mode"
        ModeCheck["Check defaultMode"]
        Plan["plan: read-only"]
        BypassPerms["bypassPermissions: skip all"]
        AcceptEdits["acceptEdits: auto-accept file edits"]
        DontAsk["dontAsk: auto-deny unless allowed"]
        Default["default: standard prompts"]
        Auto["auto: dynamic mode"]
    end
    
    subgraph "Outcomes"
        Block["DENIED<br/>Tool blocked"]
        Prompt["ASK USER<br/>Show permission prompt"]
        Execute["ALLOWED<br/>Execute tool"]
    end
    
    Request --> Managed
    Managed -->|"Managed rules only"| Deny
    Managed -->|"Normal flow"| ModeCheck
    
    ModeCheck --> Plan
    ModeCheck --> BypassPerms
    ModeCheck --> AcceptEdits
    ModeCheck --> DontAsk
    ModeCheck --> Default
    ModeCheck --> Auto
    
    Plan --> Deny
    BypassPerms --> Execute
    AcceptEdits --> Deny
    DontAsk --> Deny
    Default --> Deny
    Auto --> Deny
    
    Deny -->|"Match found"| Block
    Deny -->|"No match"| Ask
    
    Ask -->|"Match found"| Prompt
    Ask -->|"No match"| Allow
    
    Allow -->|"Match found"| Execute
    Allow -->|"No match"| Prompt
    
    Prompt -->|"User approves"| Execute
    Prompt -->|"User denies"| Block
```

**Evaluation order:** Managed policy checks happen first if `allowManagedPermissionRulesOnly` is enabled [[best-practice/claude-settings.md:182]](). Rules are checked in order: `deny` rules first, then `ask`, then `allow`. The first matching rule wins [[best-practice/claude-settings.md:65]](). If no rules match, behavior depends on the permission mode.

Sources: [[best-practice/claude-settings.md:65-182]](), [[changelog/best-practice/claude-settings/changelog.md:38]]()

---

## Permission Modes

Permission modes alter the default behavior of the permission system:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `default` | Standard permission checking with prompts | Normal development |
| `acceptEdits` | Auto-accept file edits without asking | Rapid iteration |
| `dontAsk` | Auto-denies tools unless pre-approved via `permissions.allow` rules [[changelog/best-practice/claude-settings/changelog.md:54]]() | Restricted environments |
| `plan` | Read-only mode, no modifications | Planning phase |
| `bypassPermissions` | Skip all permission checks | **Dangerous** - use with caution |
| `auto` | Dynamic permission management [[best-practice/claude-settings.md:195]]() | Subagent automation |

Permission modes can be set via:
- `permissions.defaultMode` in `settings.json` [[best-practice/claude-settings.md:181]]()
- `--permission-mode` CLI flag [[best-practice/claude-settings.md:213]]()
- `/permissions` command during session
- `permissionMode` field in agent frontmatter [[best-practice/claude-settings.md:195]]()

Sources: [[best-practice/claude-settings.md:181-213]](), [[changelog/best-practice/claude-settings/changelog.md:54-59]]()

---

## Tool Permission Syntax

Each tool type has a specific syntax pattern for permission rules. Patterns support wildcards (`*`) for flexible matching.

### Tool Syntax Reference

Title: Natural Language to Tool Permission Syntax
```mermaid
graph LR
    subgraph "File Operations"
        Read["Read(path pattern)<br/>Read(./secrets/**)"]
        Edit["Edit(path pattern)<br/>Edit(src/**)"]
        Write["Write(path pattern)<br/>Write(*.md)"]
        NotebookEdit["NotebookEdit(pattern)<br/>NotebookEdit(*)"]
    end
    
    subgraph "Execution"
        Bash["Bash(command pattern)<br/>Bash(npm run *)<br/>Bash(git * main)"]
    end
    
    subgraph "Network"
        WebFetch["WebFetch(domain:pattern)<br/>WebFetch(domain:example.com)"]
        WebSearch["WebSearch<br/>(global)"]
    end
    
    subgraph "Orchestration"
        Agent["Agent(name)<br/>Agent(researcher)<br/>Agent(*)"]
        Skill["Skill(skill-name)<br/>Skill(weather-fetcher)"]
        Task["Task(agent-name)<br/>Task(Explore)"]
    end
    
    subgraph "MCP"
        MCPUnder["mcp__server__tool<br/>mcp__context7__*"]
        MCPParen["MCP(server:tool)<br/>MCP(github:*)"]
    end
```

### Bash Wildcard Patterns

Bash permission patterns support `*` at any position [[.claude/settings.json:33-54]]():

| Pattern | Matches | Example |
|---------|---------|---------|
| `Bash(npm *)` | Commands starting with `npm` | `npm install`, `npm run build` |
| `Bash(* install)` | Commands ending with `install` | `npm install`, `pip install` |
| `Bash(git * main)` | Commands with `git` prefix and `main` suffix | `git push origin main` |
| `Bash(*)` | All bash commands | Equivalent to `Bash` |

Sources: [[.claude/settings.json:33-54]](), [[best-practice/claude-settings.md:215-237]](), [[changelog/best-practice/claude-settings/changelog.md:22]]()

---

## Permission Rule Examples

### Example Configuration

```json
{
  "permissions": {
    "allow": [
      "Edit(*)",
      "Write(*)",
      "Bash(npm run *)",
      "WebFetch(domain:*)",
      "mcp__*",
      "Agent(*)",
      "Skill(*)"
    ],
    "ask": [
      "Bash(rm *)",
      "Bash(npm install *)"
    ],
    "deny": [
      "Read(.env)",
      "Bash(curl *)"
    ]
  }
}
```

### Pattern Matching Examples

Title: Tool Request to Code-Defined Permission Matcher
```mermaid
graph TB
    subgraph "Request: Bash(npm install react)"
        R1["Tool: Bash"]
        R1A["Arg: npm install react"]
    end
    
    subgraph "Rule Evaluation"
        Deny1["deny: Bash(curl *)<br/>NO MATCH"]
        Ask1["ask: Bash(npm install *)<br/>MATCH → ASK USER"]
    end
    
    subgraph "Request: Edit(src/App.tsx)"
        R2["Tool: Edit"]
        R2A["Path: src/App.tsx"]
    end
    
    subgraph "Rule Evaluation 2"
        Deny2["deny: (no Edit rules)<br/>NO MATCH"]
        Ask2["ask: (no Edit rules)<br/>NO MATCH"]
        Allow2["allow: Edit(*)<br/>MATCH → EXECUTE"]
    end
    
    subgraph "Request: Read(.env)"
        R3["Tool: Read"]
        R3A["Path: .env"]
    end
    
    subgraph "Rule Evaluation 3"
        Deny3["deny: Read(.env)<br/>EXACT MATCH → BLOCK"]
    end
    
    R1 --> Deny1
    R1A --> Deny1
    Deny1 --> Ask1
    
    R2 --> Deny2
    R2A --> Deny2
    Deny2 --> Ask2
    Ask2 --> Allow2
    
    R3 --> Deny3
    R3A --> Deny3
```

Sources: [[.claude/settings.json:4-55]](), [[best-practice/claude-settings.md:238-262]]()

---

## Settings Hierarchy Integration

Permissions are merged across the settings hierarchy [[best-practice/claude-settings.md:32-52]]():

Title: Hierarchical Permission Merging
```mermaid
graph TB
    subgraph "Settings Sources (Highest to Lowest)"
        Managed["1. Managed Settings<br/>managed-settings.json<br/>CANNOT BE OVERRIDDEN"]
        CLI["2. CLI Arguments<br/>--allowedTools<br/>--disallowedTools"]
        Local["3. .claude/settings.local.json<br/>Personal project settings"]
        Project["4. .claude/settings.json<br/>Team-shared settings"]
        User["5. ~/.claude/settings.json<br/>Global user defaults"]
    end
    
    subgraph "Array Merge Behavior"
        Concat["Arrays are CONCATENATED<br/>and DEDUPLICATED"]
        DenyPrecedence["deny rules have<br/>highest safety precedence"]
    end
    
    subgraph "Final Permission Set"
        FinalDeny["Combined deny rules"]
        FinalAsk["Combined ask rules"]
        FinalAllow["Combined allow rules"]
    end
    
    Managed --> Concat
    CLI --> Concat
    Local --> Concat
    Project --> Concat
    User --> Concat
    
    Concat --> DenyPrecedence
    DenyPrecedence --> FinalDeny
    DenyPrecedence --> FinalAsk
    DenyPrecedence --> FinalAllow
```

**Important:** `deny` rules from any level cannot be overridden by lower-priority `allow` or `ask` rules [[best-practice/claude-settings.md:65]](). Array settings (e.g., `permissions.allow`) are concatenated and deduplicated across all scopes [[best-practice/claude-settings.md:67]]().

Sources: [[best-practice/claude-settings.md:32-68]]()

---

## MCP Server Permissions

MCP tools follow the `mcp__<server>__<tool>` naming convention in permission rules [[.claude/settings.json:11-19]](). Additionally, the `MCP(server:tool)` syntax is supported [[changelog/best-practice/claude-settings/changelog.md:22]]().

Title: MCP Tool Mapping to Permission Rules
```mermaid
graph LR
    subgraph "MCP Server Definition"
        MCPDef["mcpServers:<br/>  context7: {...}<br/>  playwright: {...}"]
    end
    
    subgraph "Generated Tool Names"
        Context7["mcp__context7__search_docs"]
        Playwright["mcp__playwright__browser_snapshot"]
    end
    
    subgraph "Permission Rules"
        AllMCP["mcp__*<br/>(all MCP tools)"]
        OneServer["mcp__context7__*<br/>(all context7 tools)"]
        OneTool["mcp__playwright__browser_snapshot<br/>(specific tool)"]
    end
    
    MCPDef --> Context7
    MCPDef --> Playwright
    
    Context7 --> AllMCP
    Context7 --> OneServer
    
    Playwright --> AllMCP
    Playwright --> OneTool
```

Sources: [[.claude/settings.json:11-19]](), [[best-practice/claude-settings.md:229]](), [[changelog/best-practice/claude-settings/changelog.md:22]]()

---

## Integration with Hooks

Permission requests trigger the `PermissionRequest` hook event [[.claude/settings.json:100]](). This allows for external systems to be alerted when manual approval is required [[.claude/hooks/HOOKS-README.md:10]](). If a tool is denied by the auto-mode classifier, the `PermissionDenied` hook is triggered [[.claude/hooks/HOOKS-README.md:35]]().

Title: Permission Request Hook Flow
```mermaid
graph TD
    subgraph "Claude Code Core"
        Request["Tool Permission Check"]
        Trigger["Trigger PermissionRequest Hook"]
        Denied["Trigger PermissionDenied Hook"]
    end
    
    subgraph "Hook Execution (hooks.py)"
        Script["python3 hooks.py"]
        Args["Event: PermissionRequest<br/>Args: permission_suggestions"]
        DeniedArgs["Event: PermissionDenied<br/>Args: tool_name, reason"]
        Sound["Play sound:<br/>permissionrequest.wav"]
    end
    
    Request --> Trigger
    Request --> Denied
    Trigger --> Script
    Denied --> Script
    Script --> Args
    Script --> DeniedArgs
    Args --> Sound
```

Sources: [[.claude/settings.json:100-112]](), [[.claude/hooks/HOOKS-README.md:10-35]](), [[.claude/hooks/scripts/hooks.py:33-58]]()

---

# Page: Sandbox Security

# Sandbox Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



## Purpose and Scope

This document covers Claude Code's bash command sandboxing system, which provides filesystem and network isolation for the `Bash` tool. The sandbox restricts file access, network connections, and command execution to prevent unintended system modifications or data exfiltration.

For general permission rules and tool access control, see [4.2 Permissions System](). For overall security architecture including managed security policies, see [4.1 Settings Hierarchy]().

---

## Overview

The sandbox isolates bash commands executed by Claude. When enabled, all bash commands run in a restricted environment with configurable filesystem and network access. Commands can be selectively excluded from sandboxing for operations that require host access (like `git` or `docker`), and violation warnings can be suppressed for specific patterns.

The sandbox is **disabled by default** and must be explicitly enabled via `sandbox.enabled: true` in `settings.json` [best-practice/claude-settings.md:323]().

**Key capabilities:**
- **Filesystem restrictions**: Deny read/write to sensitive paths using prefix semantics [best-practice/claude-settings.md:341-343]().
- **Network isolation**: Domain allowlisting/denylisting and managed domain enforcement [best-practice/claude-settings.md:334-335]().
- **Socket control**: Unix socket access management [best-practice/claude-settings.md:336-337]().
- **Proxy routing**: Support for HTTP and SOCKS5 proxies [best-practice/claude-settings.md:338-339]().
- **Command exclusion**: Ability to run specific trusted commands outside the sandbox [best-practice/claude-settings.md:329]().
- **Violation handling**: Suppression of warnings for known safe patterns [best-practice/claude-settings.md:332]().

Sources: [best-practice/claude-settings.md:319-360](), [changelog/best-practice/claude-settings/changelog.md:21-25]()

---

## Sandbox Settings Structure

Title: Sandbox Configuration Schema
```mermaid
graph TB
    Root["sandbox"]
    
    Root --> Enabled["enabled<br/>(boolean)"]
    Root --> AutoAllow["autoAllowBashIfSandboxed<br/>(boolean)"]
    Root --> Excluded["excludedCommands<br/>(array)"]
    Root --> AllowUnsandboxed["allowUnsandboxedCommands<br/>(boolean)"]
    Root --> IgnoreViolations["ignoreViolations<br/>(object)"]
    Root --> WeakerNested["enableWeakerNestedSandbox<br/>(boolean)"]
    Root --> WeakerNetwork["enableWeakerNetworkIsolation<br/>(boolean)"]
    
    Root --> Filesystem["filesystem"]
    Root --> Network["network"]
    
    Filesystem --> AllowWrite["allowWrite<br/>(array)"]
    Filesystem --> DenyWrite["denyWrite<br/>(array)"]
    Filesystem --> DenyRead["denyRead<br/>(array)"]
    
    Network --> AllowedDomains["allowedDomains<br/>(array)"]
    Network --> DeniedDomains["deniedDomains<br/>(array)"]
    Network --> AllowUnixSockets["allowUnixSockets<br/>(array)"]
    Network --> AllowAllUnixSockets["allowAllUnixSockets<br/>(boolean)"]
    Network --> AllowLocalBinding["allowLocalBinding<br/>(boolean)"]
    Network --> HttpProxyPort["httpProxyPort<br/>(number)"]
    Network --> SocksProxyPort["socksProxyPort<br/>(number)"]
    Network --> AllowManagedDomainsOnly["allowManagedDomainsOnly<br/>(boolean)"]
```

**Sandbox Settings Hierarchy**

All sandbox settings are nested under the `sandbox` key in `settings.json` [best-practice/claude-settings.md:323-345](). The structure separates filesystem controls (`sandbox.filesystem`) from network controls (`sandbox.network`). Managed settings (Tier 1) can enforce these keys, preventing local overrides [best-practice/claude-settings.md:38]().

Sources: [best-practice/claude-settings.md:323-345](), [best-practice/claude-settings.md:38](), [changelog/best-practice/claude-settings/changelog.md:17]()

---

## Filesystem Isolation

### Path Prefix Semantics

Title: Sandbox Path Resolution Logic
```mermaid
graph LR
    subgraph "Path_Prefix_Types"
        Absolute["// prefix<br/>Absolute path"]
        Home["~/ prefix<br/>Home directory"]
        Project["/ prefix<br/>Project root"]
        Cwd["./ prefix<br/>Current working directory"]
    end
    
    subgraph "Resolution_Examples"
        Ex1["//etc/passwd<br/>→ /etc/passwd"]
        Ex2["~/Documents<br/>→ /Users/user/Documents"]
        Ex3["/src/utils<br/>→ /project/src/utils"]
        Ex4["./temp<br/>→ /project/src/temp"]
    end
    
    Absolute --> Ex1
    Home --> Ex2
    Project --> Ex3
    Cwd --> Ex4
```

**Path Prefix Resolution**

The sandbox uses four prefix types to specify filesystem paths [changelog/best-practice/claude-settings/changelog.md:21](). These prefixes determine how relative paths are interpreted when evaluating access rules.

### Filesystem Settings

| Setting | Type | Description |
|---------|------|-------------|
| `sandbox.filesystem.allowWrite` | array | Path prefixes where write operations are permitted [best-practice/claude-settings.md:341]() |
| `sandbox.filesystem.denyWrite` | array | Path prefixes where write operations are blocked [best-practice/claude-settings.md:342]() |
| `sandbox.filesystem.denyRead` | array | Path prefixes where read operations are blocked [best-practice/claude-settings.md:343]() |

**Evaluation order:** `deny` rules have highest safety precedence and cannot be overridden by lower-priority `allow` or `ask` rules [best-practice/claude-settings.md:65]().

**Example configuration:**

```json
{
  "sandbox": {
    "enabled": true,
    "filesystem": {
      "denyRead": [
        ".env",
        "./secrets/**",
        "~/.ssh/**"
      ],
      "denyWrite": [
        ".env",
        "//etc/**"
      ],
      "allowWrite": [
        "/tmp/**",
        "./build/**",
        "./dist/**"
      ]
    }
  }
}
```

Sources: [best-practice/claude-settings.md:341-343](), [changelog/best-practice/claude-settings/changelog.md:21](), [best-practice/claude-settings.md:65]()

---

## Network Isolation

Title: Network Request Validation Flow
```mermaid
graph TB
    Request["Bash Network Request"]
    
    Request --> CheckManagedOnly{"allowManagedDomainsOnly?"}
    CheckManagedOnly -->|Yes| ManagedList{"Domain in<br/>managed allowlist?"}
    CheckManagedOnly -->|No| CheckDeny{"Domain in<br/>deniedDomains?"}
    
    ManagedList -->|Yes| CheckProxy
    ManagedList -->|No| Block1["Block Request"]
    
    CheckDeny -->|Yes| Block2["Block Request"]
    CheckDeny -->|No| CheckAllow{"Domain in<br/>allowedDomains?"}
    
    CheckAllow -->|Yes| CheckProxy{"Proxy configured?"}
    CheckAllow -->|No - Empty list| AllowDirect["Allow Direct"]
    CheckAllow -->|No - List exists| Block3["Block Request"]
    
    CheckProxy -->|httpProxyPort set| RouteHTTP["Route via HTTP Proxy"]
    CheckProxy -->|socksProxyPort set| RouteSOCKS["Route via SOCKS5 Proxy"]
    CheckProxy -->|No proxy| AllowDirect2["Allow Direct"]
```

**Network Request Evaluation Flow**

The sandbox evaluates network requests in this order: managed-domain enforcement, denylist checks, allowlist checks, and finally proxy routing [best-practice/claude-settings.md:333-340](). If `allowedDomains` is empty, all domains are permitted unless `allowManagedDomainsOnly` is true.

### Network Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `sandbox.network.allowedDomains` | array | `[]` | Domain allowlist [best-practice/claude-settings.md:334]() |
| `sandbox.network.deniedDomains` | array | `[]` | Domain denylist [best-practice/claude-settings.md:335]() |
| `sandbox.network.allowUnixSockets` | array | `[]` | Specific Unix socket paths accessible [best-practice/claude-settings.md:336]() |
| `sandbox.network.allowAllUnixSockets` | boolean | `false` | Allow all Unix sockets [best-practice/claude-settings.md:337]() |
| `sandbox.network.allowLocalBinding` | boolean | `false` | Allow binding to localhost ports (macOS only) [best-practice/claude-settings.md:340]() |
| `sandbox.network.httpProxyPort` | number | - | HTTP proxy port (1-65535) [best-practice/claude-settings.md:338]() |
| `sandbox.network.socksProxyPort` | number | - | SOCKS5 proxy port (1-65535) [best-practice/claude-settings.md:339]() |
| `sandbox.network.allowManagedDomainsOnly` | boolean | `false` | Restrict to managed allowlist [best-practice/claude-settings.md:333]() |

Sources: [best-practice/claude-settings.md:333-340](), [changelog/best-practice/claude-settings/changelog.md:17]()

---

## Excluded Commands

Title: Sandbox Exclusion Logic
```mermaid
graph TB
    BashExec["Bash Tool Invocation"]
    
    BashExec --> CheckSandbox{"sandbox.enabled?"}
    CheckSandbox -->|No| RunDirect["Run Directly"]
    
    CheckSandbox -->|Yes| CheckExcluded{"Command in<br/>excludedCommands?"}
    CheckExcluded -->|Yes| CheckUnsandboxedAllowed{"allowUnsandboxed<br/>Commands?"}
    CheckExcluded -->|No| RunSandboxed["Run in Sandbox"]
    
    CheckUnsandboxedAllowed -->|true| RunDirect2["Run Directly<br/>(no isolation)"]
    CheckUnsandboxedAllowed -->|false| Block["Block Execution"]
    
    RunSandboxed --> ApplyFilesystem["Apply filesystem restrictions"]
    RunSandboxed --> ApplyNetwork["Apply network restrictions"]
```

**Command Execution Decision Tree**

Commands in `excludedCommands` bypass sandbox isolation if `allowUnsandboxedCommands` is true [best-practice/claude-settings.md:329-330](). This is necessary for tools that require full system access (e.g., `git`, `docker`, `npm`).

### Exclusion Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `sandbox.excludedCommands` | array | `[]` | Commands to run outside sandbox [best-practice/claude-settings.md:329]() |
| `sandbox.allowUnsandboxedCommands` | boolean | `true` | Allow `dangerouslyDisableSandbox` flag [best-practice/claude-settings.md:330]() |

Sources: [best-practice/claude-settings.md:329-330]()

---

## Proxy Configuration

The sandbox routes network traffic through HTTP or SOCKS5 proxies using specific ports [best-practice/claude-settings.md:338-339]().

### Proxy Settings

| Setting | Type | Port Range | Description |
|---------|------|------------|-------------|
| `sandbox.network.httpProxyPort` | number | 1-65535 | HTTP proxy port [best-practice/claude-settings.md:338]() |
| `sandbox.network.socksProxyPort` | number | 1-65535 | SOCKS5 proxy port [best-practice/claude-settings.md:339]() |

**Proxy behavior:**
- HTTP proxy takes precedence if both are configured.
- `CLAUDE_CODE_PROXY_RESOLVES_HOSTS` env var allows proxy-side DNS resolution [best-practice/claude-settings.md:661]().
- Environment variables can be injected via the `env` field in `settings.json` to influence proxy behavior [best-practice/claude-settings.md:82-84]().

Sources: [best-practice/claude-settings.md:338-339](), [best-practice/claude-settings.md:661](), [.claude/settings.json:82-84]()

---

## Violation Handling

The `sandbox.ignoreViolations` setting suppresses violation warnings for specific command/path patterns [best-practice/claude-settings.md:332]().

### Ignore Violations Structure

```json
{
  "sandbox": {
    "enabled": true,
    "ignoreViolations": {
      "command-pattern": [
        "path-prefix-1",
        "path-prefix-2"
      ]
    }
  }
}
```

**Type:** Object mapping command patterns to arrays of path prefixes. Note that this key is noted as "unverified" in some reports as it does not appear in all official documentation tiers [changelog/best-practice/claude-settings/changelog.md:25,45,62]().

Sources: [best-practice/claude-settings.md:332](), [changelog/best-practice/claude-settings/changelog.md:25,45,62]()

---

## Weaker Isolation Modes

| Setting | Type | Default | Platform | Description |
|---------|------|---------|----------|-------------|
| `sandbox.enableWeakerNestedSandbox` | boolean | `false` | All | Weaker sandbox for Docker/nested environments [best-practice/claude-settings.md:331]() |
| `sandbox.enableWeakerNetworkIsolation` | boolean | `false` | macOS | (macOS only) Allow access to system TLS trust; reduces security [changelog/best-practice/claude-settings/changelog.md:41]() |

Sources: [best-practice/claude-settings.md:331](), [changelog/best-practice/claude-settings/changelog.md:41]()

---

## Integration with Permission System

Title: Permission vs Sandbox Execution Pipeline
```mermaid
graph TB
    ToolRequest["Bash Tool Request"]
    
    ToolRequest --> PermCheck["Permission System Check"]
    PermCheck --> PermDeny{"Denied?"}
    PermDeny -->|Yes| Block1["Block - Permission Denied"]
    PermDeny -->|No| PermAsk{"Ask?"}
    
    PermAsk -->|Yes| UserPrompt["Prompt User"]
    PermAsk -->|No - Allow| SandboxCheck{"sandbox.enabled?"}
    
    UserPrompt --> UserDecision{"User Approves?"}
    UserDecision -->|No| Block2["Block - User Rejected"]
    UserDecision -->|Yes| SandboxCheck
    
    SandboxCheck -->|No| Execute1["Execute Command"]
    SandboxCheck -->|Yes| ApplyIsolation["Apply Sandbox Isolation"]
    ApplyIsolation --> Execute2["Execute in Sandbox"]
```

**Auto-Allow Behavior**

When `autoAllowBashIfSandboxed: true`, bash commands auto-approve if the sandbox is enabled, even if permission rules specify `ask` [best-practice/claude-settings.md:328](). This provides a balance between user friction and system safety by relying on the sandbox's technical isolation rather than human approval for every command.

Sources: [best-practice/claude-settings.md:328](), [.claude/settings.json:3-56]()

---

## Sources

- [best-practice/claude-settings.md:32-61]() (Settings Hierarchy & Precedence)
- [best-practice/claude-settings.md:319-360]() (Sandbox Core Settings)
- [changelog/best-practice/claude-settings/changelog.md:17,21,25,41,45,62]() (Sandbox Field Updates & Prefix Semantics)
- [.claude/settings.json:3-56]() (Example Permission Rules)
- [best-practice/claude-settings.md:661]() (Proxy DNS Resolution Env Var)
- [.claude/settings.json:82-84]() (Environment Variable configuration via env field)

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



Environment variables in Claude Code control startup behavior, runtime configuration, and dynamic credential generation. This page documents the three categories of environment variables: **startup-only** (shell-level configuration before launch), **runtime** (configurable via `settings.json`), and **dynamic helpers** (scripts that generate values on-demand).

For CLI flags and subcommands, see [8.1 CLI Startup Flags](). For the complete settings hierarchy, see [4.1 Settings Hierarchy]().

---

## Environment Variable Categories

Claude Code recognizes two distinct categories of environment variables based on when they are evaluated:

### Startup-Only Environment Variables

Startup-only variables must be set in your shell environment **before** launching Claude Code. They cannot be configured via the `env` field in `settings.json` and are read once at process initialization [[best-practice/claude-cli-startup-flags.md:206-220]]().

**Common Startup-Only Variables:**

| Variable | Description | Example |
|----------|-------------|---------|
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` | Enable experimental agent teams (required for hooks 15-17) [[.claude/hooks/HOOKS-README.md:37-37]]() | `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1 claude` |
| `CLAUDE_CODE_NO_FLICKER` | Enable "No Flicker" fullscreen mode [[README.md:49-49]]() | `CLAUDE_CODE_NO_FLICKER=1 claude` |
| `CLAUDE_CODE_TMPDIR` | Override temp directory for internal files | `CLAUDE_CODE_TMPDIR=/custom/tmp claude` |
| `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD` | Enable additional directory CLAUDE.md loading | `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1 claude` |
| `DISABLE_AUTOUPDATER` | Disable auto-updates | `DISABLE_AUTOUPDATER=1 claude` |
| `USE_BUILTIN_RIPGREP` | Use system ripgrep instead of built-in (Alpine Linux) | `USE_BUILTIN_RIPGREP=0 claude` |
| `CLAUDE_CODE_SIMPLE` | Enable simple mode (Bash + Edit tools only) | `CLAUDE_CODE_SIMPLE=1 claude` |
| `CLAUDE_BASH_NO_LOGIN` | Skip login shell for `BashTool` | `CLAUDE_BASH_NO_LOGIN=1 claude` |
| `CLAUDE_CODE_USE_POWERSHELL_TOOL` | Enable PowerShell tool on Windows (v2.1.84) [[best-practice/claude-settings.md:89-89]]() | `CLAUDE_CODE_USE_POWERSHELL_TOOL=1 claude` |

**Sources:** [[best-practice/claude-cli-startup-flags.md:206-220]](), [[best-practice/claude-settings.md:89-89]](), [[README.md:49-49]](), [[.claude/hooks/HOOKS-README.md:37-37]]()

### Runtime Environment Variables

Runtime variables can be configured via the `env` field in `settings.json` and are evaluated at runtime, allowing configuration through the settings hierarchy. As of v2.1.145, Claude Code supports **180+ environment variables** via this mechanism [[best-practice/claude-settings.md:6-7]]().

**Example Runtime Variables:**

| Variable | Description | Configuration Level |
|----------|-------------|---------------------|
| `ANTHROPIC_API_KEY` | API key for authentication | User, Project, Local |
| `CLAUDE_CODE_USE_BEDROCK` | Use AWS Bedrock (set to `1`) | User, Project, Local, Managed |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | Auto-compact threshold percentage (1-100) [[.claude/settings.json:83-83]]() | User, Project, Local |
| `MAX_THINKING_TOKENS` | Max tokens for extended thinking | User, Project, Local |
| `CLAUDE_CODE_EFFORT_LEVEL` | Set effort level: `high`, `medium`, `low` | User, Project, Local |
| `CLAUDE_CODE_SHELL` | Override automatic shell detection | User, Project, Local |
| `BASH_MAX_TIMEOUT_MS` | Bash command timeout in milliseconds | User, Project, Local |
| `CLAUDE_CODE_MAX_OUTPUT_TOKENS` | Override default max output tokens [[changelog/best-practice/claude-settings/changelog.md:39-39]]() | User, Project, Local |

**Sources:** [[best-practice/claude-settings.md:6-7]](), [[.claude/settings.json:83-84]](), [[changelog/best-practice/claude-settings/changelog.md:39-39]]()

---

## Configuration via settings.json

Runtime environment variables are set using the `env` field in `settings.json`. This allows users to avoid wrapper scripts by embedding environment configuration directly into the JSON settings files [[best-practice/claude-settings.md:6-7]]().

**Runtime Environment Variable Data Flow**
```mermaid
graph TB
    subgraph "Configuration_Sources"
        User["~/.claude/settings.json"] --> Merger["Settings_Merger"]
        Project[".claude/settings.json"] --> Merger
        Local[".claude/settings.local.json"] --> Merger
        Managed["managed-settings.json"] --> Merger
    end
    
    Merger -->|"Populate"| EnvVars["process.env"]
    EnvVars --> Runtime["Claude_Code_Runtime"]
    
    ShellEnv["Shell_Environment<br/>(Startup-Only_Vars)"] -.->|"Read_at_launch"| Runtime
```

**Example Configuration:**

The `env` field in `settings.json` allows direct mapping of environment variable keys to values [[.claude/settings.json:82-84]]():

```json
{
  "env": {
    "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "80"
  }
}
```

**Sources:** [[best-practice/claude-settings.md:6-7]](), [[.claude/settings.json:82-84]]()

### Environment Variable Precedence

Environment variables set via the `env` field follow the standard settings hierarchy precedence. However, variables set directly in the shell before launch generally take precedence over `settings.json` values as they populate `process.env` before the configuration loader initializes.

**Settings Precedence Model**
```mermaid
graph TB
    subgraph "Settings_Hierarchy_Precedence"
        ManagedTier["1. Managed_Settings<br/>(Registry/Plist/File)"]
        CLI_Args["2. CLI_Arguments<br/>(--model, etc)"]
        LocalFile["3. .claude/settings.local.json"]
        ProjectFile["4. .claude/settings.json"]
        UserFile["5. ~/.claude/settings.json"]
    end
    
    ManagedTier --> Merge["Env_Vars_Merger"]
    CLI_Args --> Merge
    LocalFile --> Merge
    ProjectFile --> Merge
    UserFile --> Merge
    
    Merge --> ProcessEnv["Final_process.env_State"]
```

**Merging Behavior:**
- Environment variables from all levels are **merged** across scopes.
- Array-based settings (like `permissions.allow`) are **concatenated and deduplicated** across scopes [[best-practice/claude-settings.md:67-67]]().
- Managed settings (e.g., from `/etc/claude-code/managed-settings.json`) have the highest safety precedence and cannot be overridden by lower-priority rules [[best-practice/claude-settings.md:44-51]]().

**Sources:** [[best-practice/claude-settings.md:32-68]](), [[changelog/best-practice/claude-settings/changelog.md:20-20]]()

---

## Dynamic Helpers

Dynamic helpers are shell scripts or commands defined in `settings.json` that generate authentication tokens, credentials, or headers at runtime. They enable secure credential rotation and dynamic provider integration without process restarts.

### apiKeyHelper

Generates authentication tokens sent as the `X-Api-Key` header. The script must output the raw token string to stdout.

**Configuration:**
```json
{
  "apiKeyHelper": {
    "path": "/bin/generate_temp_api_key.sh"
  }
}
```

**apiKeyHelper Execution Flow**
```mermaid
sequenceDiagram
    participant Runtime as "Claude_Code_Runtime"
    participant Helper as "apiKeyHelper_Script"
    participant API as "Anthropic_API"
    
    Runtime->>Helper: Execute script
    Helper->>Helper: Generate/Fetch token
    Helper-->>Runtime: Output token to stdout
    Runtime->>API: Request with X-Api-Key header
    API-->>Runtime: Response
```

**Managed Policy Key:**
The `policyHelper` key in managed settings allows admins to deploy an executable that computes managed settings dynamically at startup [[best-practice/claude-settings.md:62-62]]().

**Sources:** [[best-practice/claude-settings.md:62-62]]()

### awsCredentialExport

Generates AWS credentials as JSON output. This is primarily used for AWS Bedrock authentication.

**Configuration:**
```json
{
  "awsAuthRefresh": "aws sso login --profile myprofile",
  "awsCredentialExport": "/bin/generate_aws_grant.sh"
}
```

**AWS Credential Flow**
```mermaid
graph LR
    Trigger["Bedrock_Auth_Needed"]
    Refresh["awsAuthRefresh_Script"]
    Export["awsCredentialExport_Script"]
    Creds["AWS_Credentials_JSON"]
    Bedrock["Bedrock_API_Call"]
    
    Trigger --> Refresh
    Refresh -->|"Updates_~/.aws/_session"| Export
    Export --> Creds
    Creds --> Bedrock
```

**Sources:** [[best-practice/claude-settings.md:26-26]]()

### otelHeadersHelper

Generates OpenTelemetry headers for API requests to support tracing and observability in enterprise environments.

**Debouncing:**
The `CLAUDE_CODE_OTEL_HEADERS_HELPER_DEBOUNCE_MS` environment variable controls the minimum interval between helper invocations to prevent performance degradation [[changelog/best-practice/claude-settings/changelog.md:60-60]]().

**Sources:** [[changelog/best-practice/claude-settings/changelog.md:60-60]]()

---

## Common Environment Variables Reference

### Authentication and Cloud Providers

| Variable | Description | Category |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Primary API key for authentication | Runtime |
| `CLAUDE_CODE_USE_BEDROCK` | Enable AWS Bedrock provider (set to `1`) | Runtime |
| `CLAUDE_CODE_USE_VERTEX` | Enable Google Vertex AI provider (set to `1`) | Runtime |
| `CLAUDE_CODE_USE_FOUNDRY` | Enable Microsoft Foundry provider (set to `1`) [[changelog/best-practice/claude-settings/changelog.md:39-39]]() | Runtime |
| `ANTHROPIC_CUSTOM_HEADERS` | Custom headers in `Name: Value` format (newline-separated) [[changelog/best-practice/claude-settings/changelog.md:58-58]]() | Runtime |

**Sources:** [[changelog/best-practice/claude-settings/changelog.md:39-39]](), [[changelog/best-practice/claude-settings/changelog.md:58-58]]()

### Context and Model Behavior

| Variable | Description | Category |
|----------|-------------|----------|
| `ANTHROPIC_MODEL` | Override default model (alias or full ID) | Runtime |
| `CLAUDE_CODE_SUBAGENT_MODEL` | Set model specifically for subagents [[changelog/best-practice/claude-settings/changelog.md:63-63]]() | Runtime |
| `CLAUDE_CODE_EFFORT_LEVEL` | Set reasoning effort: `high`, `medium`, `low` | Runtime |
| `MAX_THINKING_TOKENS` | Max tokens for extended thinking (default: system) | Runtime |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | Threshold percentage to trigger context compaction [[.claude/settings.json:83-83]]() | Runtime |
| `CLAUDE_CODE_DISABLE_1M_CONTEXT` | Force standard context window size [[changelog/best-practice/claude-settings/changelog.md:18-18]]() | Runtime |

**Sources:** [[.claude/settings.json:83-84]](), [[changelog/best-practice/claude-settings/changelog.md:18-18]](), [[changelog/best-practice/claude-settings/changelog.md:63-63]]()

### Feature Toggles and System Controls

| Variable | Description | Category |
|----------|-------------|----------|
| `CLAUDE_CODE_DISABLE_AUTO_MEMORY` | Disable persistent auto-memory updates [[changelog/best-practice/claude-settings/changelog.md:39-39]]() | Runtime |
| `CLAUDE_CODE_DISABLE_MCP` | Disable all MCP server connections | Runtime |
| `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS` | Remove git-related system prompt instructions [[changelog/best-practice/claude-settings/changelog.md:18-18]]() | Runtime |
| `CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING` | Disable dynamic model thinking adjustments [[changelog/best-practice/claude-settings/changelog.md:18-18]]() | Runtime |
| `CLAUDE_CODE_DISABLE_FAST_MODE` | Prevent use of Fast Mode (Opus 4.6) [[changelog/best-practice/claude-settings/changelog.md:39-39]]() | Runtime |
| `CLAUDE_CODE_SHELL` | Override shell detection (e.g., `/bin/zsh`) | Runtime |
| `CLAUDE_CONFIG_DIR` | Override directory for configuration files [[changelog/best-practice/claude-settings/changelog.md:39-39]]() | Runtime |

**Sources:** [[changelog/best-practice/claude-settings/changelog.md:18-18]](), [[changelog/best-practice/claude-settings/changelog.md:39-39]]()

---

## Environment Variable Ownership

Environment variables are documented across different files based on their primary configuration method:

**Environment Variable Source Mapping**
```mermaid
graph TB
    subgraph "Settings_Best_Practice"
        RuntimeVars["Runtime_Environment_Variables<br/>(Configurable_via_env_field)"]
        Helpers["Dynamic_Helpers<br/>(policyHelper, etc)"]
    end
    
    subgraph "CLI_Startup_Reference"
        StartupVars["Startup-Only_Variables<br/>(Shell_environment_only)"]
    end
    
    SettingsJSON[".claude/settings.json"]
    ShellEnv["Shell_Environment"]
    
    SettingsJSON -->|"env field"| RuntimeVars
    SettingsJSON -->|"Managed fields"| Helpers
    ShellEnv -->|"Before launch"| StartupVars
```

**Ownership Boundaries:**
- **[[best-practice/claude-settings.md:6-7]]()**: Mentions 180+ environment variables via the `env` field.
- **[[best-practice/claude-cli-startup-flags.md:206-220]]()**: Catalog of startup-only variables that modify core process initialization.

**Sources:** [[best-practice/claude-settings.md:6-7]](), [[best-practice/claude-cli-startup-flags.md:206-220]]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



Model configuration in Claude Code controls which AI model processes your requests, how much reasoning effort it applies, and how requests are routed to cloud providers. This page documents model selection, aliases, effort levels, context window options, and provider-specific overrides.

For information about model settings at the agent level, see [3.2. Agents and Subagents](). For CLI flags that override model selection, see [8.1. CLI Startup Flags](). For the complete settings reference including all model-related fields, see [11.5. Settings Fields Reference]().

---

## Model Aliases

Claude Code provides human-friendly aliases that map to specific model versions. These aliases automatically track the latest released version in each model family.

| Alias | Model Family | Current Version | Use Case |
|-------|-------------|-----------------|----------|
| `"default"` | Recommended | Varies by plan | Platform-selected best model for your subscription [best-practice/claude-settings.md:78-78]() |
| `"sonnet"` | Sonnet | Claude Sonnet 4.6 | Balanced performance and speed [changelog/best-practice/claude-settings/changelog.md:19-19]() |
| `"opus"` | Opus | Claude Opus 4.6 | Maximum reasoning capability [changelog/best-practice/claude-settings/changelog.md:77-77]() |
| `"haiku"` | Haiku | Latest Haiku | Fast responses for simple tasks [best-practice/claude-settings.md:78-78]() |
| `"sonnet[1m]"` | Sonnet | Claude Sonnet 4.6 | 1M token context window [best-practice/claude-settings.md:406-414]() |
| `"opusplan"` | Hybrid | Opus for planning, Sonnet for execution | Two-phase workflow [best-practice/claude-settings.md:406-414]() |

**Sources:** [best-practice/claude-settings.md:78-78](), [best-practice/claude-settings.md:406-414](), [README.md:33-33](), [changelog/best-practice/claude-settings/changelog.md:19-77]()

---

## Model Selection Hierarchy

Models can be configured at multiple levels with a clear precedence order. Managed settings (organization-enforced) always take the highest priority and cannot be overridden by users.

### Model Selection Precedence Chain

Title: Precedence of Model Configuration Sources
```mermaid
graph TB
    subgraph "High Precedence"
        Managed["Managed Settings<br/>(MDM / Registry / File)"]
    end

    subgraph "Session & Project"
        CLI["--model CLI flag<br/>(e.g. claude --model opus)"]
        AgentFM["Agent Frontmatter<br/>(model: haiku)"]
        SettingsLocal["settings.local.json<br/>(Personal Project)"]
        SettingsProject["settings.json<br/>(Team Project)"]
    end

    subgraph "User Defaults"
        SettingsUser["~/.claude/settings.json<br/>(Global User)"]
        DefaultModel["Default<br/>(Platform recommendation)"]
    end
    
    Managed --> CLI
    CLI --> AgentFM
    AgentFM --> SettingsLocal
    SettingsLocal --> SettingsProject
    SettingsProject --> SettingsUser
    SettingsUser --> DefaultModel
```

**Precedence (highest to lowest):**
1. **Managed settings:** Organization-enforced policies via macOS plist (`com.anthropic.claudecode`), Windows Registry (`HKLM\SOFTWARE\Policies\ClaudeCode`), or `managed-settings.json` [best-practice/claude-settings.md:32-51]().
2. **CLI arguments:** The `--model` flag used during startup [best-practice/claude-settings.md:39-39]().
3. **Agent frontmatter:** The `model` field defined in an agent's markdown file (e.g., `.claude/agents/researcher.md`) [best-practice/claude-subagents.md:25-25]().
4. **Local settings:** `.claude/settings.local.json` (git-ignored, personal project overrides) [best-practice/claude-settings.md:40-40]().
5. **Project settings:** `.claude/settings.json` (committed, team-shared) [best-practice/claude-settings.md:41-41]().
6. **User settings:** `~/.claude/settings.json` (global personal defaults) [best-practice/claude-settings.md:42-42]().

**Sources:** [best-practice/claude-settings.md:32-51](), [best-practice/claude-subagents.md:25-25]()

---

## Effort Levels

Effort levels control the depth of reasoning computation the model applies. This feature is primarily available for Claude 3.7/4.6 models (Sonnet and Opus) on Pro, Max, Team, and Enterprise plans.

| Effort | Reasoning Depth | Response Speed | Best For |
|--------|----------------|----------------|----------|
| **Max** | Maximum extended thinking | Slowest | Most complex architectural decisions and deep debugging (Opus 4.6 only) [best-practice/claude-subagents.md:33-33]() |
| **XHigh** | Extreme reasoning | Very Slow | Deep research and high-stakes verification [best-practice/claude-skills.md:30-30]() |
| **High** | Deep extended thinking | Slower | Complex problem-solving and refactoring |
| **Medium** | Balanced reasoning | Moderate | General development tasks (default for Max/Team) [changelog/best-practice/claude-settings/changelog.md:19-19]() |
| **Low** | Minimal reasoning | Fastest | Simple operations, quick queries, and boilerplate |

**Adjustment Mechanisms:**
- **Command:** Use `/effort [low|medium|high|max|auto]` within a session [best-practice/claude-commands.md:42-42]().
- **Interactive:** Run `/model` and use **← →** arrow keys to cycle through available effort levels [best-practice/claude-settings.md:448-450]().
- **Agent/Skill Override:** Set the `effort` field in agent or skill frontmatter [best-practice/claude-subagents.md:33-33](), [best-practice/claude-skills.md:30-30]().
- **Global Default:** The default effort level was updated from "High" to "Medium" for Max/Team subscribers in v2.1.68 [changelog/best-practice/claude-settings/changelog.md:19-19]() and reflected in v2.1.126 [best-practice/claude-settings.md:3-3]().
- **Power-up:** The "Dial the model" power-up (Lesson 10) provides an interactive tutorial on setting effort [README.md:51-51]().

**Sources:** [best-practice/claude-settings.md:442-456](), [changelog/best-practice/claude-settings/changelog.md:19-19](), [best-practice/claude-subagents.md:33-33](), [best-practice/claude-skills.md:30-30](), [best-practice/claude-commands.md:42-42](), [README.md:51-51]()

---

## Context Window Options

Claude Code supports standard and extended context windows to handle various codebase sizes.

| Option | Token Limit | Availability | Use Case |
|--------|-------------|--------------|----------|
| Standard | ~200,000 tokens | All plans | Standard feature development and debugging |
| 1M Context | 1,000,000 tokens | Max, Team, Enterprise | Monorepos, large-scale migrations, and deep codebase analysis |

**1M Context Management:**
- Enabled for Opus 4.6 as of v2.1.75 [changelog/best-practice/claude-settings/changelog.md:77-77]().
- Can be force-disabled via environment variable `CLAUDE_CODE_DISABLE_1M_CONTEXT=1` to control costs [best-practice/claude-settings.md:618-618]().
- **Visualization:** Use the `/context` command to view a usage grid and identify "hot" files consuming the budget [best-practice/claude-commands.md:63-63]().
- **Compaction:** The `/compact` command manually triggers context compression [best-practice/claude-commands.md:105-105](). Auto-compaction triggers based on usage thresholds (defaulting to 80% in some implementations) [README.md:35-35]().

**Sources:** [best-practice/claude-settings.md:456-456](), [changelog/best-practice/claude-settings/changelog.md:77-77](), [best-practice/claude-settings.md:618-618](), [best-practice/claude-commands.md:63-63](), [README.md:35-35]()

---

## Model Overrides for Cloud Providers

The `modelOverrides` setting allows mapping standard Anthropic model IDs to specific provider resource identifiers, such as AWS Bedrock ARNs or GCP Vertex resource paths.

### Cloud Provider Model Routing

Title: Data Flow for Provider Overrides
```mermaid
graph TB
    Selection["User selects Model ID<br/>(e.g. claude-opus-4-6)"]
    CheckOverride{"modelOverrides<br/>entry exists?"}
    
    subgraph "Routing Logic"
        UseOverride["Route to Provider Resource<br/>(e.g. Bedrock ARN)"]
        UseDefault["Route to Anthropic API<br/>(api.anthropic.com)"]
    end
    
    Selection --> CheckOverride
    CheckOverride -->|Yes| UseOverride
    CheckOverride -->|No| UseDefault
    
    UseOverride --> Provider["AWS Bedrock / GCP Vertex / Azure Foundry"]
```

**Example Configuration:**
```json
{
  "modelOverrides": {
    "claude-opus-4-6": "arn:aws:bedrock:us-east-1:123456789:inference-profile/anthropic.claude-opus-4-6-v1:0",
    "claude-sonnet-4-6": "arn:aws:bedrock:us-east-1:123456789:inference-profile/anthropic.claude-sonnet-4-6-v1:0"
  }
}
```

**Sources:** [best-practice/claude-settings.md:423-438](), [changelog/best-practice/claude-settings/changelog.md:55-55]()

---

## Model Environment Variables

Environment variables provide low-level control over model behavior and can be injected via the `env` field in `settings.json`.

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_MODEL` | Overrides the default model selection [best-practice/claude-settings.md:603-603](). |
| `ANTHROPIC_DEFAULT_HAIKU_MODEL` | Specifies a custom model ID for Haiku-class tasks [best-practice/claude-settings.md:605-605](). |
| `CLAUDE_CODE_SUBAGENT_MODEL` | Sets the model for all spawned subagents globally [best-practice/claude-settings.md:673-673](). |
| `CLAUDE_CODE_EFFORT_LEVEL` | Runtime override for effort (`low`, `medium`, `high`, `max`) [best-practice/claude-settings.md:614-614](). |
| `CLAUDE_CODE_MAX_OUTPUT_TOKENS` | Limits the maximum tokens per response (up to 64,000) [best-practice/claude-settings.md:615-615](). |
| `MAX_THINKING_TOKENS` | Sets the budget for internal reasoning (extended thinking) [best-practice/claude-settings.md:604-604](). |
| `CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING` | Disables the model's ability to adjust reasoning dynamically [best-practice/claude-settings.md:617-617](). |

**Sources:** [best-practice/claude-settings.md:603-673]()

---

## Agent Model Inheritance

Subagents typically inherit the model configuration of their parent session to ensure consistency, but this can be explicitly overridden for specialized tasks.

### Subagent Model Flow

Title: Model Selection Flow in Subagents
```mermaid
graph TB
    MainSession["Main Session<br/>(model: sonnet, effort: medium)"]
    
    subgraph "Inheritance Patterns"
        SubInherit["Subagent A<br/>(model: inherit)"]
        SubOverride["Subagent B<br/>(model: haiku)"]
    end
    
    MainSession -->|"Default Behavior"| SubInherit
    MainSession -.->|"Frontmatter Override"| SubOverride
    
    SubInherit --> ExecSonnet["Executes with Sonnet"]
    SubOverride --> ExecHaiku["Executes with Haiku"]
```

**Agent Frontmatter `model` values:**
- `"inherit"` (default): Uses the parent session's model and effort settings [best-practice/claude-subagents.md:25-25]().
- Alias (`"haiku"`, `"sonnet"`, `"opus"`): Forces the subagent to use a specific family [best-practice/claude-subagents.md:25-25]().
- Full Model ID: Forces a specific pinned version (e.g., `claude-3-5-sonnet-20241022`) [best-practice/claude-subagents.md:25-25]().

**Sources:** [best-practice/claude-subagents.md:25-25](), [best-practice/claude-settings.md:673-673]()

---

## Cloud Provider Authentication

Claude Code supports major cloud providers for enterprise model inference.

### AWS Bedrock
- **Enablement:** Set `CLAUDE_CODE_USE_BEDROCK=1` [best-practice/claude-settings.md:608-608]().
- **Credentialing:** Uses `awsAuthRefresh` scripts for dynamic credential rotation and `awsCredentialExport` to provide credentials to child processes [best-practice/claude-settings.md:559-570]().
- **Wizard:** Configure via `/setup-bedrock` [best-practice/claude-commands.md:45-45]().

### Google Vertex AI
- **Enablement:** Set `CLAUDE_CODE_USE_VERTEX=1` [best-practice/claude-settings.md:609-609]().
- **Wizard:** Configure via `/setup-vertex` [best-practice/claude-commands.md:46-46]().

### Microsoft Azure Foundry
- **Enablement:** Set `CLAUDE_CODE_USE_FOUNDRY=1` [best-practice/claude-settings.md:610-610]().
- **Config:** Requires `ANTHROPIC_FOUNDRY_API_KEY`, `ANTHROPIC_FOUNDRY_BASE_URL`, and `ANTHROPIC_FOUNDRY_RESOURCE` [best-practice/claude-settings.md:650-652]().

**Sources:** [best-practice/claude-settings.md:559-652](), [best-practice/claude-commands.md:45-46]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitignore](.claude/.gitignore)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/hooks/sounds/notification/notification.mp3](.claude/hooks/sounds/notification/notification.mp3)
- [.claude/hooks/sounds/notification/notification.wav](.claude/hooks/sounds/notification/notification.wav)
- [.claude/rules/markdown-docs.md](.claude/rules/markdown-docs.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [best-practice/claude-mcp.md](best-practice/claude-mcp.md)

</details>



This page documents the standard directory structure and file organization patterns used in Claude Code projects. It covers the `.claude/` directory layout, configuration file locations, gitignore patterns, and how files are organized across different scopes (global, project, package-level).

## Directory Structure Overview

Claude Code projects follow a standardized directory structure with the `.claude/` directory at the project root containing all Claude-specific configuration and extension files [CLAUDE.md:3-7](). While many features exist at both global and project levels, specific state like credentials and task lists are exclusively global.

### Standard `.claude/` Directory Layout

```
.claude/
├── settings.json                    # Team-shared configuration [CLAUDE.md:79]
├── settings.local.json              # Personal overrides (git-ignored) [CLAUDE.md:78]
├── managed-settings.json            # Org policies (read-only) [CLAUDE.md:76]
├── CLAUDE.md                        # Project-level context [CLAUDE.md:1]
├── skills/                          # Project-level skills [CLAUDE.md:20]
│   └── <skill-name>/
│       └── SKILL.md                 # Skill definition with YAML frontmatter [CLAUDE.md:21]
├── agents/                          # Subagent definitions [CLAUDE.md:58]
│   └── <agent-name>.md              # Agent definition with YAML frontmatter
├── commands/                        # Command definitions [CLAUDE.md:13]
│   └── <command-name>.md            # Command definition
├── rules/                           # Modular instruction files [CLAUDE.md:95]
│   └── <rule-name>.md               # Rule with optional frontmatter for path-scoping
├── hooks/                           # Hook system files [CLAUDE.md:37]
│   ├── scripts/
│   │   └── hooks.py                 # Centralized hook handler [CLAUDE.md:38]
│   ├── config/
│   │   ├── hooks-config.json        # Team hook configuration [CLAUDE.md:39]
│   │   └── hooks-config.local.json  # Personal overrides (git-ignored) [CLAUDE.md:40]
│   └── sounds/                      # Audio assets organized by hook event [CLAUDE.md:41]
```

**Diagram: Claude Code Project Directory Structure**

```mermaid
graph TB
    subgraph "Project_Root"
        ROOT["/"]
        CLAUDE_MD_ROOT["CLAUDE.md"]
        MCP_CONFIG[".mcp.json"]
    end
    
    subgraph ".claude_Directory"
        CLAUDE_DIR[".claude/"]
        SETTINGS["settings.json<br/>(team-shared)"]
        SETTINGS_LOCAL["settings.local.json<br/>(git-ignored)"]
        CLAUDE_MD_DIR["CLAUDE.md<br/>(project context)"]
    end
    
    subgraph "Extension_Points"
        SKILLS_DIR["skills/"]
        AGENTS_DIR["agents/"]
        COMMANDS_DIR["commands/"]
        RULES_DIR["rules/"]
        HOOKS_DIR["hooks/"]
    end
    
    subgraph "Skills_Structure"
        SKILL_FOLDER["weather-fetcher/"]
        SKILL_MD["SKILL.md"]
    end
    
    subgraph "Hooks_Structure"
        HOOKS_SCRIPTS["scripts/hooks.py"]
        HOOKS_CONFIG["config/hooks-config.json"]
        HOOKS_SOUNDS["sounds/"]
    end
    
    ROOT --> CLAUDE_MD_ROOT
    ROOT --> MCP_CONFIG
    ROOT --> CLAUDE_DIR
    
    CLAUDE_DIR --> SETTINGS
    CLAUDE_DIR --> SETTINGS_LOCAL
    CLAUDE_DIR --> CLAUDE_MD_DIR
    CLAUDE_DIR --> SKILLS_DIR
    CLAUDE_DIR --> AGENTS_DIR
    CLAUDE_DIR --> COMMANDS_DIR
    CLAUDE_DIR --> RULES_DIR
    CLAUDE_DIR --> HOOKS_DIR
    
    SKILLS_DIR --> SKILL_FOLDER
    SKILL_FOLDER --> SKILL_MD
    
    HOOKS_DIR --> HOOKS_SCRIPTS
    HOOKS_DIR --> HOOKS_CONFIG
    HOOKS_DIR --> HOOKS_SOUNDS
```
Sources: [CLAUDE.md:1-46](), [.claude/.gitignore:1-7]()

## File Organization Patterns

### Configuration Hierarchy

Configuration files follow a six-level precedence model where organization-enforced policies (`managed-settings.json`) cannot be overridden by users [CLAUDE.md:75-81]().

| Priority | File | Location | Purpose |
|----------|------|----------|---------|
| 1 | Managed | `managed-settings.json` | Organization-enforced policies [CLAUDE.md:76]() |
| 2 | CLI Flags | N/A | Single-session overrides [CLAUDE.md:77]() |
| 3 | Project Local | `.claude/settings.local.json` | Personal project-specific overrides [CLAUDE.md:78]() |
| 4 | Project Team | `.claude/settings.json` | Team-shared settings (committed) [CLAUDE.md:79]() |
| 5 | Global | `~/.claude/settings.json` | Global personal defaults [CLAUDE.md:80]() |
| 6 | Hook Local | `hooks-config.local.json` | Personal hook overrides [CLAUDE.md:81]() |

Sources: [CLAUDE.md:75-81]()

### Skills Organization

Skills use a directory-per-skill pattern with `SKILL.md` as the definition file [CLAUDE.md:20-21](). Skills can be preloaded into agents via the `skills:` field or invoked via the `Skill` tool [CLAUDE.md:14-18]().

**Skill Definition Structure** (YAML frontmatter in `SKILL.md` [CLAUDE.md:21-31]()):

| Field | Description |
|-------|-------------|
| `name` | Display name and `/slash-command` [CLAUDE.md:22]() |
| `description` | When to invoke (recommended for auto-discovery) [CLAUDE.md:23]() |
| `argument-hint` | Autocomplete hint (e.g., `[issue-number]`) [CLAUDE.md:24]() |
| `user-invocable` | Set `false` to hide from `/` menu [CLAUDE.md:26]() |
| `context` | Set to `fork` to run in isolated subagent context [CLAUDE.md:29]() |
| `allowed-tools` | Tools allowed without permission prompts [CLAUDE.md:27]() |

Sources: [CLAUDE.md:20-32]()

### Agents Organization

Agents are stored as individual markdown files in `.claude/agents/` [CLAUDE.md:58-74](). They define autonomous actors with specific tool permissions and models.

**Agent Configuration Example** [.claude/agents/presentation-claude-gemini.md:1-18]():
```yaml
---
name: presentation-claude-gemini
description: PROACTIVELY use this agent whenever the user wants to update the presentation
allowedTools:
  - "Bash(*)"
  - "Read"
  - "Write"
  - "Edit"
  - "Agent"
  - "mcp__*"
model: sonnet
color: cyan
---
```

Sources: [CLAUDE.md:58-74](), [.claude/agents/presentation-claude-gemini.md:1-18]()

### Hooks Organization

The hooks system manages lifecycle events (e.g., `PreToolUse`, `SessionStart`) and can trigger scripts or audio feedback [CLAUDE.md:37-43](). Hook logs and local configs are typically ignored by git to prevent leaking sensitive data [.claude/.gitignore:5-6]().

**Diagram: Hook System and Sound Integration**

```mermaid
graph LR
    subgraph "Claude_Code_Engine"
        EVENT["Hook Event<br/>(e.g. TaskCompleted)"]
    end

    subgraph "Hook_Configuration"
        SETTINGS_HOOKS[".claude/settings.json"]
        HOOK_CONFIG[".claude/hooks/config/hooks-config.json"]
    end

    subgraph "Execution_Layer"
        HOOK_PY[".claude/hooks/scripts/hooks.py"]
        SOUNDS[".claude/hooks/sounds/"]
    end

    EVENT --> SETTINGS_HOOKS
    SETTINGS_HOOKS --> HOOK_PY
    HOOK_PY --> HOOK_CONFIG
    HOOK_PY --> SOUNDS
```
Sources: [CLAUDE.md:36-46](), [.claude/.gitignore:5-6]()

## Model Context Protocol (MCP) Configuration

MCP servers are configured in `.mcp.json` at the project root [best-practice/claude-mcp.md:35](). Servers can be scoped at the User, Project, or Subagent level [best-practice/claude-mcp.md:113-124]().

**Diagram: MCP Configuration and Tool Mapping**

```mermaid
graph TD
    subgraph "Configuration_Files"
        MCP_JSON[".mcp.json"]
        AGENT_MD[".claude/agents/presentation-claude-gemini.md"]
    end

    subgraph "MCP_Server_Registry"
        PLAYWRIGHT["playwright (npx @playwright/mcp)"]
        CONTEXT7["context7 (npx @upstash/context7-mcp)"]
        DEEPWIKI["deepwiki (npx deepwiki-mcp)"]
    end

    subgraph "Code_Entity_Space"
        MCP_TOOL_1["mcp__playwright__take_screenshot"]
        MCP_TOOL_2["mcp__context7__query"]
    end

    MCP_JSON --> PLAYWRIGHT
    MCP_JSON --> CONTEXT7
    MCP_JSON --> DEEPWIKI
    AGENT_MD -- "allowedTools: mcp__*" --> PLAYWRIGHT
    PLAYWRIGHT --> MCP_TOOL_1
    CONTEXT7 --> MCP_TOOL_2
```
Sources: [.mcp.json:1-25](), [best-practice/claude-mcp.md:92-109](), [.claude/agents/presentation-claude-gemini.md:15]()

## Best Practices for Structure

### Directory Organization
- **CLAUDE.md Size**: Keep under 200 lines for reliable model adherence [CLAUDE.md:94]().
- **Command Entry Points**: Use `.claude/commands/` for workflow orchestration entry points, such as the `weather-orchestrator` [CLAUDE.md:13]().
- **Rule Scoping**: Use `paths:` YAML frontmatter in `.claude/rules/*.md` to ensure rules are only loaded when Claude touches matching files [CLAUDE.md:95]().
- **Rule Delegation**: Use `.claude/rules/` to route specific file patterns to specialized agents, such as `presentation.md` routing to `presentation-vibe-coding` [.claude/rules/presentation.md:1-24]().
- **Markdown Standards**: Keep documentation files focused and use relative links between them [.claude/rules/markdown-docs.md:9-11]().

### Context Optimization
- **Modular Rules**: Keep rules focused; without `paths:` frontmatter, they load into every session like CLAUDE.md [CLAUDE.md:95]().
- **Subagent Orchestration**: Use the `Agent` tool (renamed from `Task` in v2.1.63) for delegation [CLAUDE.md:50]().
- **Progressive Disclosure**: Create feature-specific subagents with skills rather than large general-purpose agents [CLAUDE.md:97]().

Sources: [CLAUDE.md:90-101](), [.claude/rules/presentation.md:1-24](), [.claude/rules/markdown-docs.md:1-20]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



Context management in Claude Code controls how project-specific information, instructions, and memory are loaded into the AI's working memory. This system determines what Claude "knows" about your codebase, team conventions, and ongoing work at any given time, balancing persistent knowledge with the constraints of the 1M token context window.

This page covers the overall context management architecture. For detailed information about specific subsystems, see:
- **CLAUDE.md loading mechanics** → [CLAUDE.md Files](#5.1)
- **Context budget optimization** → [Context Budget Management](#5.2)  
- **Monorepo-specific patterns** → [Monorepo Support](#5.3)
- **Agent-specific memory** → [Agent Memory Architecture](#6.2)

---

## Context Types

Claude Code maintains several distinct types of context, each serving different purposes and scopes:

| Context Type | Location | Scope | Loading | Purpose |
|--------------|----------|-------|---------|---------|
| **CLAUDE.md** | `CLAUDE.md`, `~/.claude/CLAUDE.md` | Project-wide instructions | Hierarchical (ancestor + descendant) | Team conventions, coding standards, architecture patterns |
| **Rules** | `.claude/rules/*.md`, `~/.claude/rules/` | Path-scoped instructions | Modular (on-demand via `paths:`) | Organized instruction modules that extend CLAUDE.md |
| **Agent Memory** | `~/.claude/projects/<project>/memory/` | Agent-scoped persistent storage | Automatic / Project-scoped | Learned patterns, agent-specific knowledge |
| **Auto-memory** | `~/.claude/projects/*/memory/` | Session-specific learned patterns | Automatic | Accumulated insights from past sessions |
| **Main Context** | In-session conversation | Current session only | Real-time | Active conversation, command executions, skill invocations |

**Sources:** [README.md:35](), [best-practice/claude-settings.md:32-42](), [CLAUDE.md:69-70]()

---

## Context Loading Architecture

### Hierarchical Loading Flow

```mermaid
graph TB
    subgraph "Session Startup"
        Start["claude command executed"]
        CWD["Identify Current Working Directory"]
        Start --> CWD
    end
    
    subgraph "Ancestor Loading (UP)"
        Global["~/.claude/CLAUDE.md"]
        Parent["Parent directory CLAUDE.md"]
        Root["Project root CLAUDE.md"]
        Current["CWD CLAUDE.md"]
        
        CWD -->|"Walk UP tree"| Current
        Current --> Root
        Root --> Parent
        Parent --> Global
    end
    
    subgraph "Rules Loading"
        GlobalRules["~/.claude/rules/*.md"]
        ProjectRules[".claude/rules/*.md"]
        
        Global --> GlobalRules
        Root --> ProjectRules
    end
    
    subgraph "Descendant Loading (Lazy)"
        FileAccess["File read/edit in subdirectory"]
        SubdirCLAUDE["subdirectory/CLAUDE.md"]
        
        FileAccess -->|"Triggers"| SubdirCLAUDE
    end
    
    subgraph "Context Assembly"
        MainCtx["Main Context"]
        
        Current --> MainCtx
        Root --> MainCtx
        Parent --> MainCtx
        Global --> MainCtx
        ProjectRules --> MainCtx
        GlobalRules --> MainCtx
        SubdirCLAUDE -.->|"When accessed"| MainCtx
    end
```

**Diagram: Context Loading Hierarchy During Session Startup**

The loading process follows a two-phase strategy:

1. **Startup Phase (Ancestor Loading)**: Claude Code walks UP from the current working directory to the filesystem root, loading every `CLAUDE.md` file it encounters. This ensures that project-root and global instructions are always available. [best-practice/claude-settings.md:32-42]()

2. **Runtime Phase (Descendant Loading)**: `CLAUDE.md` files and rules in subdirectories BELOW the current working directory are loaded lazily—only when Claude reads or edits files in those subdirectories. [CLAUDE.md:95]()

Users can explicitly exclude specific `CLAUDE.md` files from this loading process using the `claudeMdExcludes` setting in `settings.json`. [best-practice/claude-settings.md:81]()

**Sources:** [README.md:35](), [best-practice/claude-settings.md:32-43](), [best-practice/claude-settings.md:81](), [CLAUDE.md:95]()

---

## Context Budget and the 1M Token Window

Claude Code operates with a 1 million token context window. Context consumption is managed through a hierarchy of system instructions, project files, and conversation history.

```mermaid
graph LR
    subgraph "Context Budget Allocation"
        Total["1M Token Window"]
        
        System["System Instructions<br/>(Claude Code internals)"]
        CLAUDE["CLAUDE.md Files<br/>(Ancestor + Descendant)"]
        Rules["Rules Files<br/>(.claude/rules/)"]
        Memory["Auto-memory<br/>(Learned patterns)"]
        Conversation["Active Conversation<br/>(Messages + Tool Results)"]
        
        Total --> System
        Total --> CLAUDE
        Total --> Rules
        Total --> Memory
        Total --> Conversation
    end
    
    subgraph "Compaction Strategy"
        Monitor["/usage command"]
        Threshold["50% usage threshold"]
        Manual["/compact command"]
        Auto["Auto-compaction"]
        
        Monitor --> Threshold
        Threshold -->|"Recommended"| Manual
        Threshold -->|"Automatic at higher %"| Auto
    end
```

**Diagram: Context Budget Allocation and Compaction Flow**

### Context Usage Thresholds

| Usage Level | Behavior | Recommendation |
|-------------|----------|----------------|
| 0-50% | Normal operation | Continue working |
| 50-75% | **Manual compaction recommended** | Run `/compact` at ~50% context usage [CLAUDE.md:98]() |
| 75-90% | Performance degradation begins | `/compact` or `/clear` required |
| 90-100% | **Agent dumb zone** — quality degrades significantly | `/clear` to start fresh session |

The **agent dumb zone** phenomenon occurs when context usage exceeds ~75%. Claude's responses become less accurate and may ignore critical instructions as the context window fills up.

**Sources:** [README.md:52](), [CLAUDE.md:98](), [changelog/best-practice/claude-settings/changelog.md:39]()

---

## Main Context vs Isolated Context

Claude Code maintains two distinct context environments to ensure task focus and prevent history pollution.

### Main Context (Shared)

Used by **Commands** and **Skills** executed in the primary session. 
- **Commands**: Prompt templates that run within the main conversation context. [README.md:27](), [.claude/commands/weather-orchestrator.md:1-8]()
- **Skills**: Preloadable knowledge units that extend the primary context. [README.md:28](), [CLAUDE.md:21-32]()

### Isolated Context (Per-Agent)

Used by **Subagents** spawned via the `Agent` tool (formerly `Task`). [README.md:26](), [CLAUDE.md:50]()
- **Fresh context**: Subagents run in isolated contexts with specific permissions and models. [README.md:26]()
- **Agent Memory**: Persistent memory scope can be configured for agents (`user`, `project`, or `local`). [CLAUDE.md:69]()
- **Tooling**: Subagents can be restricted to specific tools using the `allowedTools` or `disallowedTools` fields in their frontmatter. [CLAUDE.md:61-62](), [.claude/agents/presentation-claude-gemini.md:4-15]()
- **Isolation Mode**: Setting `isolation: "worktree"` forces the agent to run in a temporary git worktree, isolating filesystem changes. [CLAUDE.md:72]()

```mermaid
graph TB
    subgraph "Subagent Environment"
        AGENT["Agent(...) Tool Call"]
        
        subgraph "Isolated Context Assembly"
            AMEM["MEMORY.md<br/>(Persistent Scope)"]
            ACLAUDE["CLAUDE.md<br/>(CWD Context)"]
            ASKILLS["skills: field<br/>(Preloaded)"]
            AMODEL["model: field<br/>(Override)"]
            AWORK["isolation: worktree<br/>(Filesystem Isolation)"]
        end
        
        AGENT --> AMEM
        AGENT --> ACLAUDE
        AGENT --> ASKILLS
        AGENT --> AMODEL
        AGENT --> AWORK
        
        AMEM --> RUN["Autonomous Execution"]
        ACLAUDE --> RUN
        ASKILLS --> RUN
        AMODEL --> RUN
        AWORK --> RUN
    end
```

**Diagram: Isolated Context Assembly for Subagents**

**Sources:** [README.md:26](), [CLAUDE.md:50-73](), [.claude/agents/presentation-claude-gemini.md:1-18](), [.claude/agents/presentation-vibe-coding.md:1-22]()

---

## Context Engineering Best Practices

### CLAUDE.md Size Limits

| Recommendation | Limit | Reason |
|----------------|-------|--------|
| **Per-file size** | < 150-200 lines | Ensures reliable instruction-following; prevents instruction dilution [CLAUDE.md:94]() |
| **Total CLAUDE.md count** | Minimize | Each additional file increases context consumption |
| **Rules vs CLAUDE.md** | Use `.claude/rules/` | Modularize path-scoped guidelines to keep CLAUDE.md lean [README.md:35]() |

**Sources:** [README.md:35](), [CLAUDE.md:94]()

### When to Use Each Context Mechanism

| Use Case | Mechanism | Example |
|----------|-----------|---------|
| **Project-wide conventions** | Root `CLAUDE.md` | Commit formats, PR templates [README.md:35]() |
| **Component-specific patterns** | Subdir `CLAUDE.md` | Frontend vs Backend standards |
| **Organized instruction modules** | `.claude/rules/` | Path-scoped modular instructions via `paths:` YAML [CLAUDE.md:95](), [.claude/rules/presentation.md:1-4]() |
| **Persistent agent knowledge** | `MEMORY.md` | Agent-learned patterns [CLAUDE.md:69]() |
| **One-off workflows** | `.claude/commands/` | Custom slash commands [README.md:27](), [.claude/commands/weather-orchestrator.md:10-22]() |

**Sources:** [README.md:27-35](), [CLAUDE.md:95](), [.claude/rules/presentation.md:1-4]()

---

## Context Management Commands

Claude Code provides several slash commands for context management:

| Command | Purpose | Usage |
|---------|---------|-------|
| `/usage` | View current context usage breakdown | Monitor consumption by source |
| `/compact` | Manually compact conversation history | Recommended at 50% usage [CLAUDE.md:98]() |
| `/clear` | Reset context mid-session | Start fresh when switching tasks |
| `/rewind` | Undo recent changes and conversation | Recover from checkpointing [README.md:36]() |
| `/status` | View agent and task status | Track background context execution |

**Sources:** [README.md:36, 52](), [best-practice/claude-settings.md:28](), [CLAUDE.md:98]()

---

## Memory Limitations and Non-Determinism

A critical reality of working with Claude Code's context management is that the presence of files like `MEMORY.md` or `CLAUDE.md` does not guarantee perfect adherence.

- Instructions are **probabilistic suggestions**, not hard constraints.
- Context overload (approaching the 1M token limit) directly reduces instruction adherence.
- Critical constraints should be verified with **Plan Mode** (`/plan`) and explicit verification steps. [CLAUDE.md:99]()

**Sources:** [README.md:48](), [CLAUDE.md:99](), [changelog/best-practice/claude-settings/changelog.md:59]()

---

# Page: CLAUDE.md Files

# CLAUDE.md Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/boris-cherny.svg](!/tags/boris-cherny.svg)
- [!/tags/orchestration-workflow-hd.svg](!/tags/orchestration-workflow-hd.svg)
- [!/tags/orchestration-workflow.svg](!/tags/orchestration-workflow.svg)
- [!/tags/thariq.svg](!/tags/thariq.svg)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/agents/time-agent.md](.claude/agents/time-agent.md)
- [.claude/agents/workflows/best-practice/workflow-claude-commands-agent.md](.claude/agents/workflows/best-practice/workflow-claude-commands-agent.md)
- [.claude/agents/workflows/best-practice/workflow-claude-skills-agent.md](.claude/agents/workflows/best-practice/workflow-claude-skills-agent.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-memory.md](best-practice/claude-memory.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



This page details the hierarchical CLAUDE.md loading system, which provides persistent project context to Claude Code. It covers the global, project root, and component-level files, explaining the ancestor/descendant loading patterns and their role in context management.

---

## Overview

CLAUDE.md files are the primary mechanism for providing human-authored, persistent context to Claude Code. Unlike the transient context gathered during a chat session, these files serve as a "source of truth" for project-specific instructions, architectural patterns, and coding standards [CLAUDE.md:1-3]().

**Key functions:**
- **Repository Guidance**: Provides high-level overviews of the codebase and its intended use as a reference implementation [CLAUDE.md:5-8]().
- **Workflow Definitions**: Documents complex orchestrations, such as the **Command → Agent → Skill** architecture for the weather system [CLAUDE.md:11-18]().
- **Context Optimization**: Allows for modularizing instructions so that only relevant data is loaded based on the current working directory [CLAUDE.md:94-95]().
- **Adherence Strategy**: Establishes a framework where critical repository-wide guidelines (like the 200-line limit) propagate to all sessions [CLAUDE.md:94-94]().

**Sources:** [CLAUDE.md:1-18](), [CLAUDE.md:94-95]()

---

## Loading Mechanisms

Claude Code implements a loading strategy to balance comprehensive context with token efficiency. This is achieved through two distinct patterns: **Ancestor Loading** and **Descendant Loading**.

### Ancestor Loading (Startup Context)

When a Claude Code session is initialized, the engine performs an upward traversal of the filesystem. It automatically loads every `CLAUDE.md` file found from the current working directory (CWD) up to the filesystem root. Additionally, it loads global configuration from `~/.claude/CLAUDE.md` and team/local settings from the `.claude/` directory [CLAUDE.md:75-80]().

**Startup Context Resolution Diagram**
This diagram maps the filesystem structure to the `Claude_Code_Engine` entities responsible for context assembly.

```mermaid
graph BT
    subgraph "Filesystem_Entity_Space"
        GlobalFile["~/.claude/CLAUDE.md"]
        RootFile["/project/CLAUDE.md"]
        SubDirFile["/project/src/CLAUDE.md"]
    end
    
    subgraph "Claude_Code_Engine_Space"
        SessionInit["Session_Startup_Handler"]
        PathWalker["FileSystem_Upward_Traversal"]
        ActiveContext["Active_Session_Context"]
    end
    
    SessionInit --> PathWalker
    PathWalker -.->|"Finds"| SubDirFile
    PathWalker -.->|"Finds"| RootFile
    PathWalker -.->|"Finds"| GlobalFile
    
    SubDirFile -->|"Inject_Instructions"| ActiveContext
    RootFile -->|"Inject_Instructions"| ActiveContext
    GlobalFile -->|"Inject_Instructions"| ActiveContext
```

**Sources:** [CLAUDE.md:75-80]()

### Descendant Loading (Lazy Context)

Files located in subdirectories *below* the CWD are not loaded at startup. Instead, they are "lazy-loaded" only when the agent interacts with those specific directories (e.g., via `Read` or `Write` tools). This behavior mirrors how rules in `.claude/rules/*.md` with `paths:` YAML frontmatter are only loaded when Claude touches matching files [CLAUDE.md:95-95]().

| Scenario (CWD: `/root/`) | File Path | Loaded at Launch? | Trigger for Loading |
| :--- | :--- | :--- | :--- |
| **Ancestor** | `/CLAUDE.md` | Yes | Startup Traversal |
| **CWD** | `/root/CLAUDE.md` | Yes | Startup Traversal |
| **Descendant** | `/root/src/CLAUDE.md` | No | Interaction with `/root/src/` |
| **Sibling** | `/other/CLAUDE.md` | No | Never (unless CWD changes) |

**Sources:** [CLAUDE.md:94-95]()

---

## Context Hierarchy and Precedence

CLAUDE.md files work in tandem with other memory and rule systems. While CLAUDE.md provides general project context, specialized agents and rules provide modular instructions.

**Context Entity Mapping Diagram**
This diagram bridges the "Natural Language" instructions found in markdown files to the functional "Code Entities" that utilize them.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLAUDE_MD["CLAUDE.md<br/>(General Instructions)"]
        RULES_MD[".claude/rules/*.md<br/>(Path-Scoped Rules)"]
        AGENT_MD[".claude/agents/*.md<br/>(Agent-Specific Context)"]
    end
    
    subgraph "Code_Entity_Space"
        MainClaude["Main_Claude_Session"]
        SubAgent["Agent_Tool_Executor"]
        WorkflowAgent["workflow-claude-commands-agent"]
        TimeAgent["time-agent-pkt"]
    end
    
    CLAUDE_MD -->|"Context_Source"| MainClaude
    CLAUDE_MD -->|"Context_Source"| SubAgent
    RULES_MD -->|"Triggered_by_Path"| MainClaude
    AGENT_MD -->|"Configures"| WorkflowAgent
    AGENT_MD -->|"Configures"| TimeAgent
    WorkflowAgent -.->|"Uses"| SubAgent
    TimeAgent -.->|"Uses"| SubAgent
```

### System Comparison

| System | Primary Role | File Path | Source |
| :--- | :--- | :--- | :--- |
| **CLAUDE.md** | General Project Context | `**/CLAUDE.md` | [CLAUDE.md:1-3]() |
| **Rules** | Modular/Path-Scoped | `.claude/rules/*.md` | [CLAUDE.md:95-95]() |
| **Agents** | Specialized Tasks | `.claude/agents/*.md` | [.claude/agents/time-agent.md:1-3]() |
| **Settings** | Tool/Env Config | `.claude/settings.json` | [CLAUDE.md:79-79]() |

**Sources:** [CLAUDE.md:1-3](), [CLAUDE.md:79-95](), [.claude/agents/time-agent.md:1-3]()

---

## Best Practices for Maintenance

To maintain high adherence and prevent context bloat, follow these repository-tested patterns:

1.  **Keep it Concise**: Maintain CLAUDE.md under 200 lines per file for reliable adherence by the model [CLAUDE.md:94-94]().
2.  **Path-Scoped Rules**: Use `.claude/rules/*.md` with `paths:` YAML frontmatter for instructions that should only load when touching specific files [CLAUDE.md:95-95](), [.claude/rules/presentation.md:1-4]().
3.  **Read-Only Research**: For documentation maintenance, use specialized agents like `workflow-claude-commands-agent` or `workflow-claude-skills-agent` to analyze drift without modifying files [.claude/agents/workflows/best-practice/workflow-claude-commands-agent.md:22-29](), [.claude/agents/workflows/best-practice/workflow-claude-skills-agent.md:22-29]().
4.  **Timezone Awareness**: Use specialized agents like `time-agent-pkt` to handle environmental context (like time) rather than hardcoding it into project-wide instructions [.claude/agents/time-agent.md:20-26]().
5.  **Separate Commits**: When committing changes (including updates to CLAUDE.md), create separate commits per file to keep history clean [CLAUDE.md:110-113]().
6.  **Context Optimization**: Perform manual `/compact` at ~50% context usage to manage the active context window effectively [CLAUDE.md:98-98]().
7.  **Managed Exclusions**: Use the `claudeMdExcludes` setting in `settings.json` to skip specific `CLAUDE.md` files (e.g., in `vendor/` directories) when loading memory [best-practice/claude-settings.md:81-81]().

**Sources:** [CLAUDE.md:94-113](), [.claude/rules/presentation.md:1-4](), [.claude/agents/workflows/best-practice/workflow-claude-commands-agent.md:22-29](), [.claude/agents/time-agent.md:20-26](), [best-practice/claude-settings.md:81-81]()

---

# Page: Context Budget Management

# Context Budget Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-code.md](.claude/agents/presentation-claude-code.md)
- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)
- [presentation/claude-code-best-practice/index.html](presentation/claude-code-best-practice/index.html)

</details>



This page documents how Claude Code manages context budgets, including visualization tools, manual and automatic compaction strategies, and techniques for avoiding context-related performance degradation. For information about CLAUDE.md file loading and hierarchical context injection, see [5.1 CLAUDE.md Files](). For monorepo-specific context patterns, see [5.3 Monorepo Support]().

## Purpose and Scope

Context budget management controls how much conversation history, code, and metadata Claude Code retains during a session. Effective management is critical for maintaining model performance and avoiding the **"agent dumb zone"**—a state where the model becomes less coherent as its context window fills.

Key management mechanisms include:
- **Visualization**: Using `/context` to monitor usage [best-practice/claude-commands.md:63-63]().
- **Compaction**: Using `/compact` to summarize history [best-practice/claude-commands.md:125-125]().
- **Isolation**: Using subagents to offload context-heavy tasks [best-practice/claude-subagents.md:23-24]().
- **Billing Awareness**: Monitoring token consumption via `/usage` or `/cost` [best-practice/claude-commands.md:64-64]().
- **Thresholds**: Managing the 1M context window and adaptive thinking limits [best-practice/claude-settings.md:85-87]().

Sources: [best-practice/claude-commands.md:63-125](), [best-practice/claude-subagents.md:23-24](), [best-practice/claude-settings.md:85-87]()

## Context Visualization

### The `/context` Command
The `/context` command displays current context usage as a colored grid. It provides optimization suggestions for context-heavy tools, memory bloat, and capacity warnings [best-practice/claude-commands.md:63-63](). Users can also monitor context usage via the customizable status bar configured via the `/statusline` command [best-practice/claude-commands.md:57-57]().

**Context Data Flow and Entity Mapping**
The following diagram bridges the user-facing command to the internal context categories tracked by the system.

```mermaid
graph TD
    subgraph "User_Interface"
        [Cmd]:::code["/context command"] --> Logic["ContextAnalyzer.logic"]
        [StatusLine]:::code["/statusline configuration"] --> Logic
    end

    subgraph "Context_Categories"
        [Transcripts]:::code["Session Transcripts"]
        [FileBuffer]:::code["File Contents (Read/Grep/Edit)"]
        [ClaudeMD]:::code["CLAUDE.md Hierarchy"]
        [ToolSchemas]:::code["Tool Definitions"]
        [SystemPrompt]:::code["System Instructions"]
    end

    Logic --> [Transcripts]
    Logic --> [FileBuffer]
    Logic --> [ClaudeMD]
    Logic --> [ToolSchemas]
    Logic --> [SystemPrompt]

    [Transcripts] --> Display["Colored Grid Output"]
    [FileBuffer] --> Display
    [ClaudeMD] --> Display
    [ToolSchemas] --> Display
    [SystemPrompt] --> Display

    classDef code font-family:monospace,font-weight:bold;
```

**Context Component Breakdown:**

| Component | Code Entity / Category | Description |
|-----------|-----------------------|-------------|
| **Conversation** | `Transcripts` | History of user turns and assistant responses stored in session logs [best-practice/claude-commands.md:63-63](). |
| **Files** | `FileBuffer` | Contents of files read via `Read`, `Grep`, or `Edit` tools. |
| **Memory** | `CLAUDE.md` | Project-specific context and modular rules from `.claude/rules/` [README.md:35-35](). |
| **Tools** | `ToolSchemas` | Definitions of available tools (Bash, Read, Write, etc.). |
| **System** | `SystemPrompt` | Core instructions, safety guardrails, and environment snapshots. |

Sources: [best-practice/claude-commands.md:57-63](), [README.md:35-35]()

## Manual Compaction

### The `/compact` Command
The `/compact` command compresses conversation history to free context window space while preserving semantic meaning. It is a critical tool for maintaining model "intelligence" during long sessions [best-practice/claude-commands.md:125-125](). 

**Compaction Workflow**

```mermaid
graph TB
    Start["User invokes /compact"]
    Threshold{"Usage Analysis"}
    Summarize["Summarizer (Model-based)"]
    History["Conversation History"]
    NewState["Compacted Session State"]
    
    Start --> Threshold
    Threshold -- "Trigger" --> Summarize
    
    History --> Summarize
    Summarize --> NewState
    NewState --> Done["Session Resumed"]

    subgraph "Preserved_Entities"
        [Decisions]:::code["Architectural Decisions"]
        [Changes]:::code["Code Changes Summary"]
        [Rules]:::code["Active .claude/rules/"]
    end
    Summarize -.-> [Decisions]
    Summarize -.-> [Changes]
    Summarize -.-> [Rules]

    classDef code font-family:monospace,font-weight:bold;
```

**Key Commands for Manual Management:**

| Command | Function |
|---------|----------|
| `/compact` | Summarizes the current conversation to free space [best-practice/claude-commands.md:125-125](). |
| `/clear` | Resets context entirely (Aliases: `/reset`, `/new`) [best-practice/claude-commands.md:123-123](). |
| `/rewind [N]` | Reverts to a previous checkpoint, removing recent context (Alias: `/checkpoint`) [best-practice/claude-commands.md:132-132](). |
| `/btw <q>` | Side-chain question that does not add to the main conversation context [best-practice/claude-commands.md:114-114](). |

Sources: [best-practice/claude-commands.md:114-132]()

## Auto-Compaction

Claude Code triggers automatic compaction when context usage crosses critical thresholds. This process ensures the model remains operational even if the user does not manually compact history.

| Threshold | Action |
|-----------|--------|
| **High Usage** | **Soft Auto-Compaction**: Summarizes middle segments of history to maintain coherence. |
| **Critical Usage** | **Emergency Compaction**: Aggressively drops older turns, preserving only the most recent context and core instructions. |

*Note: While auto-compaction prevents session failure, it often leads to loss of nuance. Proactive manual compaction using `/compact` is the recommended best practice [best-practice/claude-commands.md:125-125]().*

### Related Settings
- `CLAUDE_CODE_DISABLE_AUTO_MEMORY`: Can be used to disable the automatic memory system if context bloat from `MEMORY.md` becomes an issue [changelog/best-practice/claude-settings/changelog.md:39-39]().
- `CLAUDE_CODE_DISABLE_1M_CONTEXT`: Forces the agent into smaller context limits, potentially triggering compaction sooner [changelog/best-practice/claude-settings/changelog.md:18-18]().
- `cleanupPeriodDays`: Controls the age cutoff for startup sweeps of inactive session transcripts and orphaned subagent worktrees [best-practice/claude-settings.md:82-82]().

Sources: [best-practice/claude-commands.md:125-125](), [changelog/best-practice/claude-settings/changelog.md:18-39](), [best-practice/claude-settings.md:82-82]()

## The Agent Dumb Zone

The **"agent dumb zone"** refers to the performance degradation observed as the context window fills. Symptoms include missed instructions, hallucinations, and failure to follow `CLAUDE.md` rules.

### Performance Degradation Spectrum

```mermaid
graph LR
    subgraph "Optimal_Zone (0-50%)"
        A["High Accuracy<br/>Strict Rule Following"]
    end
    subgraph "Warning_Zone (50-75%)"
        B["Minor Hallucinations<br/>Missed Nuance"]
    end
    subgraph "Dumb_Zone (>75%)"
        C["Severe Confusion<br/>Tool Loop Failures"]
    end

    A --> B --> C
```

### Mitigation Strategies
1. **Compact Early**: Run `/compact` manually before reaching the critical limit [best-practice/claude-commands.md:125-125]().
2. **Subagent Offloading**: Use the `Agent(agent_type)` syntax in the `tools` field to fork complex subtasks into fresh contexts [best-practice/claude-subagents.md:23-23]().
3. **Context Forking**: Use the `context: fork` frontmatter in commands or skills to run them in isolated subagent contexts [best-practice/claude-commands.md:32-32](), [best-practice/claude-skills.md:31-31]().
4. **Effort Level Tuning**: Increase the `effort` level (e.g., `high`, `xhigh`, or `max`) for complex reasoning in large contexts [best-practice/claude-subagents.md:33-33]().

Sources: [best-practice/claude-commands.md:32-125](), [best-practice/claude-subagents.md:23-33](), [best-practice/claude-skills.md:31-31]()

## Context Budget Strategies

### Subagent Context Isolation
Subagents provide a fresh context budget (0% usage) for specialized tasks, preventing "context pollution" in the main session. Built-in agents like `Explore` and `Plan` use optimized models (e.g., Haiku) and read-only toolsets to perform research without bloating the main context [best-practice/claude-subagents.md:45-46]().

```mermaid
graph TD
    Main["Main Session (Context: 70%)"]
    Sub["Subagent (Context: 0%)"]
    
    Main -- "Agent(agent_type='Explore')" --> Sub
    Sub -- "Read/Grep Results" --> Sub
    Sub -- "Final Summary" --> Main
    
    subgraph "Fresh_Budget_Entities"
        [MEMORY.md]:::code["MEMORY.md (Project Scope)"]
        [Rules]:::code[".claude/rules/"]
    end
    [MEMORY.md] -.-> Sub
    [Rules] -.-> Sub

    classDef code font-family:monospace,font-weight:bold;
```

**Context Isolation Benefits:**
- **Clean Main Session**: The subagent's internal tool calls (e.g., recursive `Grep` or multiple `Read` calls) do not bloat the main session context.
- **Task Isolation**: Use `isolation: "worktree"` in subagent frontmatter to run tasks in a temporary git worktree, preventing uncommitted changes from cluttering the main session [best-practice/claude-subagents.md:34-34]().
- **Progressive Disclosure**: Only the final result of a subagent's work is injected back into the main context, keeping the main budget focused on high-level orchestration.

Sources: [best-practice/claude-subagents.md:34-46](), [best-practice/claude-commands.md:32-33]()

---

# Page: Monorepo Support

# Monorepo Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [reports/claude-agent-sdk-vs-cli-system-prompts.md](reports/claude-agent-sdk-vs-cli-system-prompts.md)
- [reports/claude-global-vs-project-settings.md](reports/claude-global-vs-project-settings.md)
- [reports/claude-in-chrome-v-chrome-devtools-mcp.md](reports/claude-in-chrome-v-chrome-devtools-mcp.md)
- [reports/claude-skills-for-larger-mono-repos.md](reports/claude-skills-for-larger-mono-repos.md)

</details>



This page documents how Claude Code manages context in monorepo structures, specifically focusing on the discovery and loading patterns for `CLAUDE.md` files and **Skills**. It details the three primary loading behaviors: **ancestor loading** (immediate), **descendant loading** (lazy), and **sibling isolation**, as well as the specialized discovery mechanism for Skills in large-scale repositories.

---

## CLAUDE.md Loading Mechanisms

Claude Code uses a directory-tree-based algorithm to determine which `CLAUDE.md` files to load into context. The behavior depends on the file's position relative to the Current Working Directory (`$CWD`).

### Ancestor Loading: Upward Traversal

When Claude Code starts, it walks **upward** from the `$CWD` toward the filesystem root, loading every `CLAUDE.md` file it encounters. These files are loaded **immediately at startup**.

```mermaid
graph BT
    subgraph "Ancestor_Loading_Startup"
        CWD["$CWD/packages/frontend/"]
        Parent1["$CWD/packages/CLAUDE.md"]
        Parent2["$CWD/CLAUDE.md (Repo Root)"]
        Global["~/.claude/CLAUDE.md (Global)"]
        
        CWD -->|"walks up"| Parent1
        Parent1 -->|"walks up"| Parent2
        Parent2 -->|"walks up"| Global
    end
```
**Title:** Ancestor CLAUDE.md files load immediately via upward directory traversal.

This ensures that repository-wide conventions (like commit formats or global architectural rules) are always present, regardless of which sub-package you are working in.

**Sources:** [reports/claude-global-vs-project-settings.md:55-57](), [reports/claude-skills-for-larger-mono-repos.md:14-16](), [reports/claude-skills-for-larger-mono-repos.md:145-147]()

---

### Descendant Loading: Lazy Loading

`CLAUDE.md` files located in subdirectories **below** the `$CWD` are **not loaded at startup**. They are included only when Claude reads or edits files within those specific subdirectories. This is known as **lazy loading**. This also applies to modular rules in `.claude/rules/*.md` that use the `paths:` YAML frontmatter.

```mermaid
graph TD
    subgraph "Descendant_Loading_Lazy"
        RootCWD["$CWD/mymonorepo/"]
        Frontend["frontend/CLAUDE.md<br/>(Not Loaded)"]
        Backend["backend/CLAUDE.md<br/>(Not Loaded)"]
        Rules["'.claude/rules/presentation.md'<br/>(Lazy Loaded via 'paths:')"]
        
        RootCWD -.->|"Loaded only when<br/>accessing frontend/*"| Frontend
        RootCWD -.->|"Loaded only when<br/>accessing backend/*"| Backend
        RootCWD -.->|"Loaded only when<br/>accessing presentation/**"| Rules
    end
```
**Title:** Descendant CLAUDE.md files and path-scoped rules load lazily when their directory is accessed.

**Sources:** [reports/claude-skills-for-larger-mono-repos.md:148-148](), [CLAUDE.md:94-95](), [.claude/rules/presentation.md:1-4]()

---

### Sibling Isolation

If Claude Code is started within a specific package directory (e.g., `frontend/`), `CLAUDE.md` files in sibling directories (e.g., `backend/`) will **never load**, as they are neither ancestors nor descendants of the session's starting point. This prevents "cross-contamination" of package-specific logic.

**Sources:** [reports/claude-skills-for-larger-mono-repos.md:116-117](), [.claude/agents/presentation-claude-gemini.md:24-24]()

---

## Skill Discovery in Monorepos

Skills follow a different discovery mechanism than `CLAUDE.md`. While they do not "walk up" the tree (no ancestor loading), they support **automatic discovery from nested directories**.

### Discovery Logic

| Mechanism | Behavior |
|-----------|----------|
| **Standard Locations** | Loaded from `.claude/skills/` at the project root or `~/.claude/skills/` for personal use. [reports/claude-skills-for-larger-mono-repos.md:18-27]() |
| **Nested Discovery** | When working with files in a subdirectory (e.g., `packages/frontend/`), Claude looks for skills in `packages/frontend/.claude/skills/`. [reports/claude-skills-for-larger-mono-repos.md:29-33]() |
| **On-Demand Loading** | Only skill **descriptions** are kept in context initially. Full content is loaded only when the skill is invoked via the `Skill` tool. [reports/claude-skills-for-larger-mono-repos.md:93-98]() |
| **Agent Preloading** | Subagents can explicitly preload skills via the `skills:` frontmatter field, bypassing lazy discovery. [CLAUDE.md:66-66](), [.claude/agents/presentation-vibe-coding.md:18-22]() |

### Skill Discovery and Content Loading Flow

This diagram bridges the gap between user intent and the underlying file system operations performed by the skill discovery engine.

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        UserAction["'Edit App.tsx in frontend'"]
        InvokeAction["'Run the react-patterns skill'"]
    end

    subgraph "Code_Entity_Space"
        direction LR
        FileAccess["fs.readFile('packages/frontend/src/App.tsx')"] --> Discovery["Search 'packages/frontend/.claude/skills/'"]
        Discovery --> LoadDesc["Add SKILL.md descriptions to Context"]
        LoadDesc --> UserInvoke["Execute 'Skill' tool"]
        UserInvoke --> FullLoad["Load full SKILL.md content"]
    end

    UserAction --> FileAccess
    InvokeAction --> UserInvoke
```
**Title:** Mapping user actions to the internal skill discovery and content loading flow.

**Sources:** [reports/claude-skills-for-larger-mono-repos.md:14-16](), [reports/claude-skills-for-larger-mono-repos.md:29-33](), [reports/claude-skills-for-larger-mono-repos.md:93-98](), [.claude/commands/weather-orchestrator.md:45-47]()

---

## Monorepo Context Strategy

### Hierarchical Inheritance Model

The system is designed to provide **vertical propagation** of rules and **horizontal isolation** of component logic. This is supported by the `managed-settings.json` policy layer which enforces organization-wide rules that cannot be overridden by local configurations.

```mermaid
graph TD
    subgraph "Context_Hierarchy"
        Managed["'managed-settings.json'<br/>Org Policy"]
        Global["Global '~/.claude/CLAUDE.md'<br/>Personal Prefs"]
        Root["Repo Root 'CLAUDE.md'<br/>Shared Standards"]
        PkgA["Package A 'CLAUDE.md' + Skills<br/>Domain Logic"]
        PkgB["Package B 'CLAUDE.md' + Skills<br/>Domain Logic"]

        Managed --> Global
        Global --> Root
        Root --> PkgA
        Root --> PkgB
        
        PkgA -.-|"Isolated"| PkgB
    end
```
**Title:** Hierarchical context inheritance with horizontal component isolation.

**Sources:** [reports/claude-global-vs-project-settings.md:28-32](), [reports/claude-global-vs-project-settings.md:68-82](), [CLAUDE.md:75-80]()

### Best Practices for Organization

1.  **Root .claude/skills/**: Store shared workflows, repository-wide conventions, and shared patterns here. [reports/claude-skills-for-larger-mono-repos.md:133-134]()
2.  **Package-Specific Skills**: Place framework-specific patterns or testing utilities unique to a package in the package's own `.claude/skills/` directory. [reports/claude-skills-for-larger-mono-repos.md:135-136]()
3.  **Concise Descriptions**: Keep skill descriptions short, as they are always in context up to the character budget (default 15,000 chars). [reports/claude-skills-for-larger-mono-repos.md:139-140](), [reports/claude-skills-for-larger-mono-repos.md:124-126]()
4.  **Namespacing**: Consider prefixing skill names with package names (e.g., `frontend-review`) to avoid confusion in large repos. [reports/claude-skills-for-larger-mono-repos.md:141-142]()
5.  **Lazy Loading Strategy**: Put component-specific instructions in component-level `CLAUDE.md` files or scoped rules to prevent irrelevant context from bloating the session. [CLAUDE.md:94-97]()
6.  **Subagent Delegation**: In large monorepos, use specialized subagents for different packages to maintain focus and avoid context contamination. [CLAUDE.md:97-97](), [.claude/rules/presentation.md:8-10]()

---

## Scenario Comparison

### Running Claude from Root vs. Package

| File/Skill | Started at `/` | Started at `/packages/frontend/` |
|------------|----------------|----------------------------------|
| `Root/CLAUDE.md` | ✅ Startup | ✅ Startup (Ancestor) |
| `frontend/CLAUDE.md` | ⏳ Lazy (on file access) | ✅ Startup (CWD) |
| `backend/CLAUDE.md` | ⏳ Lazy (on file access) | ❌ Never (Sibling) |
| `frontend/Skill` | ⏳ Discovered on access | ✅ Discovered at Startup |

**Sources:** [reports/claude-skills-for-larger-mono-repos.md:63-91](), [reports/claude-skills-for-larger-mono-repos.md:145-152]()

---

## Character Budget Considerations

In large monorepos with many packages and skills, the character budget for skill descriptions (default 15,000 characters) may be exceeded. 

*   **Diagnostics**: Run `/context` to check for warnings about excluded skills. [reports/claude-skills-for-larger-mono-repos.md:128]()
*   **Adjustment**: This limit can be adjusted via the `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment variable. [reports/claude-skills-for-larger-mono-repos.md:129]()
*   **Token Efficiency**: Different tools consume varying amounts of context. For example, `Playwright MCP` uses ~6.8% of context while `Chrome DevTools MCP` uses ~9.5%. [reports/claude-in-chrome-v-chrome-devtools-mcp.md:189-193]()
*   **System Prompt Overhead**: The CLI uses a modular system prompt (~269+ base tokens) which expands as tools and project context are loaded. [reports/claude-agent-sdk-vs-cli-system-prompts.md:24-36]()

**Sources:** [reports/claude-skills-for-larger-mono-repos.md:124-129](), [reports/claude-in-chrome-v-chrome-devtools-mcp.md:189-200](), [reports/claude-agent-sdk-vs-cli-system-prompts.md:24-36]()

---

## Sources
- [CLAUDE.md:66-97]()
- [reports/claude-skills-for-larger-mono-repos.md:1-152]()
- [reports/claude-global-vs-project-settings.md:28-82]()
- [reports/claude-in-chrome-v-chrome-devtools-mcp.md:189-200]()
- [reports/claude-agent-sdk-vs-cli-system-prompts.md:22-44]()
- [.claude/rules/presentation.md:1-10]()
- [.claude/agents/presentation-vibe-coding.md:18-22]()
- [.claude/agents/presentation-claude-gemini.md:24-24]()
- [.claude/commands/weather-orchestrator.md:45-47]()

---

# Page: Architecture Patterns

# Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/how-to-implement.svg](!/tags/how-to-implement.svg)
- [!/tags/how-to-use.svg](!/tags/how-to-use.svg)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [implementation/claude-commands-implementation.md](implementation/claude-commands-implementation.md)
- [implementation/claude-skills-implementation.md](implementation/claude-skills-implementation.md)
- [implementation/claude-subagents-implementation.md](implementation/claude-subagents-implementation.md)
- [orchestration-workflow/orchestration-workflow.gif](orchestration-workflow/orchestration-workflow.gif)
- [orchestration-workflow/orchestration-workflow.svg](orchestration-workflow/orchestration-workflow.svg)

</details>



This page documents the advanced architectural patterns and real-world implementation examples demonstrated in the `claude-code-best-practice` repository. These patterns represent battle-tested approaches for building maintainable, context-efficient Claude Code workflows.

The repository showcases seven primary architectural patterns:

1.  **Command → Agent → Skill Orchestration** — The core three-tier pattern for complex workflows.
2.  **Agent Memory Architecture** — Persistent learning across sessions via memory scopes (user/project/local).
3.  **Weather Orchestration Example** — The canonical implementation of the orchestration pattern.
4.  **Self-Evolution and Documentation Maintenance** — A meta-pattern where agents maintain the repository's own documentation.
5.  **Presentation Curator System** — A specialized agent system with structure validation and self-evolution.
6.  **Agent Teams** — Coordination between multiple independent Claude Code sessions via shared task lists.
7.  **The Harness Architecture** — The deterministic execution layer (agents, skills, hooks, commands) that provides leverage beyond simple prompting.

Sources: [CLAUDE.md:9-18](), [CLAUDE.md:49-56](), [README.md:22-39]()

## System Architecture Overview

The repository demonstrates a layered architecture where orchestration patterns sit at the core, supported by configuration, memory, and automation systems. The following diagram bridges the natural language concepts to the specific code entities used in the system.

```mermaid
graph TB
    subgraph "Interface_Space"
        CLI["claude_CLI"]
        Slash["/weather-orchestrator<br/>(Slash_Command)"]
    end
    
    subgraph "Code_Entity_Space_(Orchestration)"
        Commands[".claude/commands/weather-orchestrator.md<br/>(Entry_Point)"]
        Agents[".claude/agents/weather-agent.md<br/>(Execution_Context)"]
        Skills[".claude/skills/weather-fetcher/SKILL.md<br/>(Domain_Knowledge)"]
        
        Commands -->|"delegates_via<br/>Agent()_tool"| Agents
        Commands -->|"invokes_via<br/>Skill()_tool"| SkillSVG[".claude/skills/weather-svg-creator/SKILL.md"]
        Agents -->|"preloads_via<br/>'skills'_frontmatter"| Skills
    end
    
    subgraph "Supporting_Systems"
        Memory["CLAUDE.md<br/>MEMORY.md"]
        Config[".claude/settings.json<br/>(Permissions/Hooks)"]
        Hooks[".claude/hooks/scripts/hooks.py<br/>(Event_Handler)"]
    end
    
    CLI --> Slash
    Slash --> Commands
    
    Memory -.provides_context.-> Commands
    Memory -.provides_context.-> Agents
    Config -.configures.-> Commands
    Config -.configures.-> Agents
    Hooks -.triggers_on.-> Commands
    Hooks -.triggers_on.-> Agents
```

**Figure: High-Level Architecture Layers**

| Layer | File Locations | Purpose |
| :--- | :--- | :--- |
| **Interface** | CLI, slash commands | User interaction entry points |
| **Orchestration** | `.claude/commands/`, `.claude/agents/`, `.claude/skills/` | Core workflow execution |
| **Supporting** | `CLAUDE.md`, `.claude/settings.json`, `.claude/hooks/` | Context, configuration, and automation |

Sources: [CLAUDE.md:11-16](), [CLAUDE.md:20-32](), [CLAUDE.md:37-43](), [CLAUDE.md:75-82]()

## 6.1 Command → Agent → Skill Orchestration

The foundational architecture of this repository is the three-tier orchestration pattern. It separates user interaction (Commands) from autonomous execution (Agents) and specialized domain knowledge (Skills).

*   **Commands**: Entry points defined in `.claude/commands/` that handle user input and coordinate sub-tasks using the `AskUserQuestion` and `Agent` tools [[.claude/commands/weather-orchestrator.md:1-59]]().
*   **Agents**: Autonomous actors defined in `.claude/agents/` that execute in isolated contexts using the `Agent` tool (formerly `Task`) [[CLAUDE.md:49-56]]().
*   **Skills**: Reusable instruction units in `.claude/skills/` that can be preloaded into agents or invoked directly via the `Skill` tool [[CLAUDE.md:20-32]]().

For details, see [Command → Agent → Skill Orchestration](#6.1).

Sources: [CLAUDE.md:49-56](), [CLAUDE.md:11-18]()

## 6.2 Agent Memory Architecture

Agent memory provides subagents with a persistent markdown-based knowledge store (`MEMORY.md`). This allows agents to "remember" patterns and decisions across different sessions [[CLAUDE.md:69]](). The system supports different scopes to manage how knowledge is shared or isolated.

| Scope | Location | Version Controlled | Best For |
| :--- | :--- | :--- | :--- |
| `user` | `~/.claude/agent-memory/` | No | Cross-project knowledge |
| `project` | `.claude/agent-memory/` | Yes | Team-shared project knowledge |
| `local` | `.claude/agent-memory-local/` | No | Personal project knowledge |

For details, see [Agent Memory Architecture](#6.2).

Sources: [CLAUDE.md:69](), [README.md:35]()

## 6.3 Weather Orchestration Example

The weather system is the primary reference implementation for the Command → Agent → Skill pattern [[CLAUDE.md:11-18]](). It demonstrates how a single command can orchestrate an agent with preloaded skills to fetch data and then use a standalone skill to generate visual output.

```mermaid
sequenceDiagram
    participant User
    participant Cmd as ".claude/commands/weather-orchestrator.md"
    participant Agent as ".claude/agents/weather-agent.md"
    participant SkillF as ".claude/skills/weather-fetcher/SKILL.md"
    participant SkillS as ".claude/skills/weather-svg-creator/SKILL.md"
    
    User->>Cmd: Invoke /weather-orchestrator
    Cmd->>User: AskUserQuestion (Celsius or Fahrenheit?)
    User-->>Cmd: Celsius
    Cmd->>Agent: Agent(subagent_type="weather-agent")
    Note over Agent,SkillF: Agent has weather-fetcher preloaded
    Agent->>SkillF: Follow instructions to fetch from Open-Meteo
    SkillF-->>Agent: 26.2°C
    Agent-->>Cmd: Return temperature=26.2, unit=Celsius
    Cmd->>SkillS: Skill(skill="weather-svg-creator")
    SkillS->>SkillS: Write weather.svg & output.md
    SkillS-->>Cmd: Success
    Cmd-->>User: Display Output Summary
```

For details, see [Weather Orchestration Example](#6.3).

Sources: [.claude/commands/weather-orchestrator.md:24-50](), [CLAUDE.md:11-18](), [implementation/claude-subagents-implementation.md:86-99]()

## 6.4 Self-Evolution and Documentation Maintenance

This pattern ensures that `CLAUDE.md` and related rules stay updated as the tool evolves. Specialized agents are instructed to update their own knowledge (Skills and Agent definitions) after every execution to prevent knowledge drift [[.claude/agents/presentation-claude-gemini.md:96-104]](). This is facilitated by multi-phase research workflows that verify codebase changes against documentation.

For details, see [Self-Evolution and Documentation Maintenance](#6.4).

Sources: [CLAUDE.md:86-89](), [.claude/agents/presentation-claude-gemini.md:96-104](), [.claude/agents/presentation-vibe-coding.md:76-107]()

## 6.5 Presentation Curator System

The presentation curation system uses specialized agents to maintain interactive slide decks [[.claude/rules/presentation.md:1-31]](). The system routes requests based on the target path to ensure specialized handling for different presentation types (e.g., `presentation-vibe-coding` vs `presentation-claude-gemini`). These agents follow a rigorous workflow:
1. **Understand Current State**: Read existing structure and level systems [[.claude/agents/presentation-claude-gemini.md:68-75]]().
2. **Apply Changes**: Modify content while maintaining sequential slide numbering [[.claude/agents/presentation-claude-gemini.md:77-83]]().
3. **Verify Integrity**: Validate `data-slide` sequences and level transitions [[.claude/agents/presentation-claude-gemini.md:85-95]]().
4. **Self-Evolution**: Update their own "Learnings" section to maintain internal state [[.claude/agents/presentation-claude-gemini.md:96-112]]().

For details, see [Presentation Curator System](#6.5).

Sources: [.claude/rules/presentation.md:8-27](), [.claude/agents/presentation-claude-gemini.md:1-112](), [.claude/agents/presentation-vibe-coding.md:1-120]()

## 6.6 Agent Teams

The Agent Teams pattern involves multiple independent Claude Code sessions coordinating via a shared task list [[CLAUDE.md:99-101]](). This differs from single-session subagents by allowing true parallel execution and long-running task management. The pattern is implemented through a human-gated task list workflow for multi-step engineering tasks, ensuring that large tasks are broken down into subtasks small enough to complete under context limits [[CLAUDE.md:99-102]]().

For details, see [Agent Teams](#6.6).

Sources: [CLAUDE.md:99-102](), [README.md:26]()

## 6.7 The Harness Architecture

The Harness Architecture explains why Claude Code's ecosystem (agents, skills, hooks, commands) is not just "prompts in disguise." It represents a deterministic execution layer that provides leverage prompts alone cannot replicate [[README.md:22-39]](). By combining a 1M context window with structured tools and lifecycle hooks, the harness creates a stable environment for agentic engineering [[best-practice/claude-settings.md:6-28]]().

For details, see [The Harness Architecture](#6.7).

Sources: [README.md:22-39](), [best-practice/claude-settings.md:6-68](), [CLAUDE.md:47-84]()

---

# Page: Command → Agent → Skill Orchestration

# Command → Agent → Skill Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/anthropic-academy.svg](!/tags/anthropic-academy.svg)
- [!/tags/developed-by.svg](!/tags/developed-by.svg)
- [!/tags/how-to-implement.svg](!/tags/how-to-implement.svg)
- [!/tags/how-to-use.svg](!/tags/how-to-use.svg)
- [.claude/agent-memory/weather-agent/MEMORY.md](.claude/agent-memory/weather-agent/MEMORY.md)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/agents/weather-agent.md](.claude/agents/weather-agent.md)
- [.claude/agents/workflows/best-practice/workflow-concepts-agent.md](.claude/agents/workflows/best-practice/workflow-concepts-agent.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/skills/weather-fetcher/SKILL.md](.claude/skills/weather-fetcher/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [implementation/claude-commands-implementation.md](implementation/claude-commands-implementation.md)
- [implementation/claude-skills-implementation.md](implementation/claude-skills-implementation.md)
- [implementation/claude-subagents-implementation.md](implementation/claude-subagents-implementation.md)
- [orchestration-workflow/orchestration-workflow.gif](orchestration-workflow/orchestration-workflow.gif)
- [orchestration-workflow/orchestration-workflow.md](orchestration-workflow/orchestration-workflow.md)
- [orchestration-workflow/orchestration-workflow.svg](orchestration-workflow/orchestration-workflow.svg)
- [orchestration-workflow/output.md](orchestration-workflow/output.md)
- [orchestration-workflow/weather.svg](orchestration-workflow/weather.svg)

</details>



This document explains the fundamental orchestration pattern in Claude Code where **commands** coordinate workflows, **agents** execute specialized tasks, and **skills** provide reusable capabilities. This three-layer architecture enables complex, multi-step workflows with clear separation of concerns.

---

## Architecture Overview

The orchestration pattern consists of three distinct layers that work together to execute workflows:

```mermaid
graph TB
    User["User Input<br/>/weather-orchestrator"]
    
    subgraph "Command Layer"
        Cmd[".claude/commands/weather-orchestrator.md<br/>---<br/>description: workflow entry point<br/>model: haiku"]
    end
    
    subgraph "Agent Layer"
        Agent[".claude/agents/weather-agent.md<br/>---<br/>name: weather-agent<br/>model: sonnet<br/>tools: Read, Skill<br/>skills: [weather-fetcher]<br/>memory: project"]
    end
    
    subgraph "Skill Layer"
        AgentSkill[".claude/skills/weather-fetcher/SKILL.md<br/>---<br/>name: weather-fetcher<br/>user-invocable: false<br/><br/>AGENT SKILL<br/>Preloaded into agent context"]
        
        Skill[".claude/skills/weather-svg-creator/SKILL.md<br/>---<br/>name: weather-svg-creator<br/>user-invocable: true<br/><br/>STANDALONE SKILL<br/>Invoked via Skill tool"]
    end
    
    User -->|"/weather-orchestrator"| Cmd
    Cmd -->|"1. AskUserQuestion tool"| User
    Cmd -->|"2. Agent tool<br/>subagent_type: weather-agent"| Agent
    Cmd -->|"3. Skill tool<br/>skill: weather-svg-creator"| Skill
    
    Agent -->|"Preloaded at startup via skills: field"| AgentSkill
    
    Agent -->|"Returns temperature value"| Cmd
    Skill -->|"Creates SVG and output.md"| Cmd
```

**Diagram: Three-Layer Orchestration Architecture**

Sources: [implementation/claude-subagents-implementation.md:86-97](), [orchestration-workflow/orchestration-workflow.md:25-30](), [CLAUDE.md:11-18]()

---

## Command Layer: Workflow Orchestration

Commands serve as entry points that orchestrate multi-step workflows. They coordinate user interaction, agent invocation, and skill execution. Unlike agents or skills, commands are **never auto-invoked**; they require explicit user initiation via the `/` menu.

### File Structure

Commands are markdown files in `.claude/commands/` with YAML frontmatter.

**Example**: [`.claude/commands/weather-orchestrator.md`](.claude/commands/weather-orchestrator.md)
```yaml
---
description: Fetch Dubai weather and create an SVG weather card
model: haiku
allowed-tools:
  - AskUserQuestion
  - Agent
  - Skill
---
```
[`.claude/commands/weather-orchestrator.md:1-8`]()

### Key Responsibilities

1. **User Interaction**: Use the `AskUserQuestion` tool to gather input (e.g., Celsius vs Fahrenheit). [`.claude/commands/weather-orchestrator.md:26-29`]()
2. **Agent Delegation**: Use the `Agent` tool (formerly `Task`) to invoke subagents with isolated contexts. [`.claude/commands/weather-orchestrator.md:30-39`](), [CLAUDE.md:49-53]()
3. **Skill Invocation**: Use the `Skill` tool to invoke standalone skills inline for specific outputs. [`.claude/commands/weather-orchestrator.md:43-49`]()
4. **Execution Contract**: Commands can enforce strict guardrails, such as forbidding the use of `Bash` for specific tasks to ensure the agent/skill pattern is followed. [`.claude/commands/weather-orchestrator.md:14-22`]()

Sources: [`.claude/commands/weather-orchestrator.md:10-59`](), [CLAUDE.md:11-13]()

---

## Agent Layer: Task Execution

Agents are autonomous actors with isolated contexts. They are best for multi-step tasks that require exploration or domain-specific tool restrictions.

### File Structure

Agents are markdown files in `.claude/agents/` with YAML frontmatter.

**Example**: [`.claude/agents/weather-agent.md`](.claude/agents/weather-agent.md)
```yaml
---
name: weather-agent
description: Use this agent PROACTIVELY when you need to fetch weather data...
allowedTools:
  - "Read"
  - "Skill"
model: sonnet
color: green
maxTurns: 5
permissionMode: acceptEdits
memory: project
skills:
  - weather-fetcher
---
```
[`implementation/claude-subagents-implementation.md:25-40`](), [`.claude/agents/weather-agent.md:1-13`]()

### Key Characteristics

1. **Isolated Context**: Fresh context separate from the main conversation window. [`orchestration-workflow/orchestration-workflow.md:103`]()
2. **Preloaded Skills**: Skills listed in the `skills:` field are injected into the agent's context at startup as domain knowledge. [`implementation/claude-subagents-implementation.md:38-39`](), [CLAUDE.md:66]()
3. **Persistent Memory**: Can maintain knowledge across sessions using `memory: user|project|local`. [CLAUDE.md:69](), [`.claude/agent-memory/weather-agent/MEMORY.md:1-21`]()
4. **Tool Restrictions**: Fine-grained control over which tools the agent can use via `allowedTools` or `disallowedTools`. [CLAUDE.md:61-62](), [`.claude/agents/weather-agent.md:4-6`]()

### Agent Invocation Flow

```mermaid
graph TB
    subgraph "CommandExecutionSpace"
        AgentTool["Agent tool<br/>subagent_type: 'weather-agent'<br/>prompt: 'Fetch temp'"]
    end
    
    subgraph "AgentExecutionSpace"
        AgentContext["Isolated Context<br/>---<br/>System Prompt<br/>+ Agent Instructions<br/>+ Preloaded weather-fetcher Content<br/>+ Agent Memory (MEMORY.md)<br/>---<br/>User Prompt from caller"]
        
        AgentTools["Allowed Tools<br/>Read, Skill"]
    end
    
    AgentTool --> AgentContext
    AgentContext --> AgentTools
    AgentTools -->|"Returns result to Command"| Result["Temperature: 89.3°F"]
```

**Diagram: Agent Invocation Flow**

Sources: [`implementation/claude-subagents-implementation.md:24-57`](), [`orchestration-workflow/orchestration-workflow.md:94-103`](), [`.claude/commands/weather-orchestrator.md:30-41`]()

---

## Skill Layer: Reusable Capabilities

Skills are configurable knowledge units that come in two distinct patterns: **agent skills** (preloaded) and **standalone skills** (invoked).

### Two Skill Patterns

| Pattern | Invocation | Example | `user-invocable` | Purpose |
|---------|-----------|---------|------------------|---------|
| **Agent Skill** | Preloaded via `skills:` field | `weather-fetcher` | `false` | Domain knowledge for agents |
| **Standalone Skill** | Invoked via `Skill` tool | `weather-svg-creator` | `true` | Explicit task execution |

[`orchestration-workflow/orchestration-workflow.md:14-18`](), [CLAUDE.md:18](), [`implementation/claude-skills-implementation.md:96-99`]()

### Agent Skill Pattern
Agent skills provide background knowledge for specific agents. They are often hidden from the `/` menu to prevent direct user invocation.

**Key Characteristics**:
- Full content injected into agent context at startup. [`orchestration-workflow/orchestration-workflow.md:103`]()
- Set `user-invocable: false` in frontmatter. [`implementation/claude-skills-implementation.md:69`](), [CLAUDE.md:26]()
- Provides detailed instructions for the agent to follow using its available tools (e.g., API URLs for `WebFetch`). [`implementation/claude-skills-implementation.md:81-85`](), [`.claude/agents/weather-agent.md:59-67`]()

### Standalone Skill Pattern
Standalone skills are reusable procedures that Claude can auto-invoke or users can trigger.

**Key Characteristics**:
- Invoked explicitly via `Skill` tool in commands. [`.claude/commands/weather-orchestrator.md:43-49`]()
- Operates in the main conversation context, inheriting data from previous steps. [`orchestration-workflow/orchestration-workflow.md:166-167`](), [`.claude/commands/weather-orchestrator.md:49`]()
- User-invocable via `/skill-name` (if `user-invocable: true`). [CLAUDE.md:22-26]()

Sources: [`orchestration-workflow/orchestration-workflow.md:107-123`](), [CLAUDE.md:20-32]()

---

## Execution Flow

The complete workflow shows how the three layers interact in the weather example:

```mermaid
sequenceDiagram
    participant U as User
    participant C as /weather-orchestrator<br/>(Command)
    participant A as weather-agent<br/>(Agent)
    participant AS as weather-fetcher<br/>(Agent Skill)
    participant S as weather-svg-creator<br/>(Skill)
    
    U->>C: /weather-orchestrator
    
    Note over C: Step 1: User Input
    C->>U: AskUserQuestion(unit?)
    U->>C: "Fahrenheit"
    
    Note over C: Step 2: Agent Invocation
    C->>A: Agent(subagent_type: weather-agent)
    
    Note over A: Agent starts with<br/>preloaded skill content
    A->>AS: Read preloaded instructions
    AS->>A: "Use WebFetch for Open-Meteo"
    
    A->>A: Skill(weather-fetcher)
    A->>C: Return: "89.3°F"
    
    Note over C: Step 3: Skill Invocation
    C->>S: Skill(weather-svg-creator)
    
    Note over S: Accesses context to get<br/>temperature value
    S->>S: Write(weather.svg)
    S->>S: Write(output.md)
    
    S->>C: Complete
    C->>U: "Weather card created!"
```

**Diagram: Complete Weather Workflow Execution**

Sources: [`orchestration-workflow/orchestration-workflow.md:124-140`](), [`.claude/commands/weather-orchestrator.md:24-59`](), [`implementation/claude-subagents-implementation.md:47-58`]()

---

## Context Flow and Isolation

Understanding context boundaries is critical for effective orchestration:

```mermaid
graph TB
    subgraph "MainContextSpace"
        MainConv["Main Conversation Window<br/>---<br/>User: /weather-orchestrator<br/>User: Fahrenheit<br/>Agent result: 89.3°F"]
    end
    
    subgraph "AgentContextSpace"
        AgentCtx["Agent Context<br/>---<br/>System: weather-agent<br/>Preloaded: weather-fetcher<br/>Memory: MEMORY.md<br/>Prompt: Fetch temp"]
    end
    
    subgraph "SkillContextSpace"
        SkillCtx["Skill Context<br/>---<br/>Inherits main conversation<br/>Sees '89.3°F' from previous step"]
    end
    
    MainConv -->|"Agent tool creates<br/>isolated context"| AgentCtx
    AgentCtx -->|"Returns result string"| MainConv
    MainConv -->|"Skill tool runs<br/>in-session"| SkillCtx
    SkillCtx -->|"Modifies session/files"| MainConv
```

**Diagram: Context Isolation vs. Sharing**

Sources: [`orchestration-workflow/orchestration-workflow.md:103`](), [`.claude/commands/weather-orchestrator.md:30-49`](), [CLAUDE.md:29-30]()

---

## Summary of Distinctions

| Feature | Command | Agent | Skill |
|---------|---------|-------|-------|
| **Invocation** | User only (`/`) | `Agent` tool or Proactive | `Skill` tool or Slash command |
| **Context** | Main Session | Isolated Fork | Main Session (default) |
| **Memory** | None | Persistent `MEMORY.md` | None |
| **Preloading** | No | Can preload Skills | No |
| **Best For** | Entry points & Orchestration | Autonomous multi-step tasks | Reusable procedures |

Sources: [`orchestration-workflow/orchestration-workflow.md:25-30`](), [CLAUDE.md:21-31](), [CLAUDE.md:66-69]()

---

# Page: Agent Memory Architecture

# Agent Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agent-memory/weather-agent/MEMORY.md](.claude/agent-memory/weather-agent/MEMORY.md)
- [.claude/agents/weather-agent.md](.claude/agents/weather-agent.md)
- [.claude/agents/workflows/best-practice/workflow-concepts-agent.md](.claude/agents/workflows/best-practice/workflow-concepts-agent.md)
- [.claude/skills/weather-fetcher/SKILL.md](.claude/skills/weather-fetcher/SKILL.md)
- [orchestration-workflow/output.md](orchestration-workflow/output.md)
- [orchestration-workflow/weather.svg](orchestration-workflow/weather.svg)
- [reports/claude-agent-memory.md](reports/claude-agent-memory.md)

</details>



This document describes the persistent memory system for subagents, introduced in Claude Code v2.1.33 (February 2026). Agent memory enables individual agents to learn, remember, and build knowledge across sessions by storing information in markdown files that are automatically injected into their context on each invocation. [reports/claude-agent-memory.md:1-16]()

For project-wide context shared by all agents, see **CLAUDE.md Files (5.1)**. For the broader orchestration pattern, see **Command → Agent → Skill Orchestration (6.1)**.

---

## Memory Storage Architecture

Agent memory uses a file-based storage system with three distinct scopes, each mapping to a specific directory location. [reports/claude-agent-memory.md:33-41]()

### Memory Scopes and Storage Locations

The following diagram illustrates the relationship between memory scopes and the filesystem.

```mermaid
graph TB
    subgraph "UserScope [User Scope Storage (Global)]"
        UserDir["~/.claude/agent-memory/<agent-name>/"]
        UserMem["MEMORY.md"]
        UserTopic1["topic-specific-file-1.md"]
        
        UserDir --> UserMem
        UserDir --> UserTopic1
    end
    
    subgraph "ProjectScope [Project Scope Storage (Shared)]"
        ProjDir[".claude/agent-memory/<agent-name>/"]
        ProjMem["MEMORY.md"]
        ProjTopic1["readings.md"]
        
        ProjDir --> ProjMem
        ProjDir --> ProjTopic1
    end
    
    subgraph "LocalScope [Local Scope Storage (Private)]"
        LocalDir[".claude/agent-memory-local/<agent-name>/"]
        LocalMem["MEMORY.md"]
        
        LocalDir --> LocalMem
    end
    
    subgraph "VersionControl [Version Control]"
        Git["git repository"]
        GitIgnore[".gitignore"]
    end
    
    ProjDir -. "tracked by" .-> Git
    UserDir -. "outside repo" .-> GitIgnore
    LocalDir -. "ignored by" .-> GitIgnore
```

**Sources:** [reports/claude-agent-memory.md:33-41](), [reports/claude-agent-memory.md:52-57]()

---

## Memory Scopes

Agent memory supports three scopes that control storage location, version control, and sharing behavior:

| Scope | Storage Location | Version Controlled | Shared Across Users | Shared Across Projects | Best For |
|-------|------------------|-------------------|---------------------|------------------------|----------|
| `user` | `~/.claude/agent-memory/<agent-name>/` | No | No | Yes | Cross-project knowledge (recommended default) |
| `project` | `.claude/agent-memory/<agent-name>/` | Yes | Yes | No | Team-shared project-specific knowledge |
| `local` | `.claude/agent-memory-local/<agent-name>/` | No (git-ignored) | No | No | Personal project-specific notes |

### Scope Selection Guidelines

**User Scope** (`user`)
- Default and recommended for most agents. [reports/claude-agent-memory.md:37]()
- Knowledge persists across all projects where the agent is used.
- Example: A `code-reviewer` agent builds a catalog of patterns across all codebases. [reports/claude-agent-memory.md:18-29]()

**Project Scope** (`project`)
- Knowledge is checked into git and shared with the team. [reports/claude-agent-memory.md:38]()
- Useful for project-specific architectural decisions or conventions.
- Example: The `weather-agent` in this repository uses project scope to track temperature readings. [.claude/agents/weather-agent.md:11](), [.claude/agent-memory/weather-agent/MEMORY.md:1-21]()

**Local Scope** (`local`)
- Personal notes within a project that should not be shared. [reports/claude-agent-memory.md:39]()
- Automatically git-ignored via `.claude/agent-memory-local/`.
- The scope hierarchy mirrors the settings hierarchy (`~/.claude/settings.json` → `.claude/settings.json` → `.claude/settings.local.json`). [reports/claude-agent-memory.md:41]()

**Sources:** [reports/claude-agent-memory.md:33-41](), [.claude/agent-memory/weather-agent/MEMORY.md:1-21](), [.claude/agents/weather-agent.md:1-13]()

---

## Memory Loading and Injection Flow

The following diagram illustrates how memory files from the filesystem are loaded into the agent's context during a typical workflow.

```mermaid
sequenceDiagram
    participant User
    participant Command as "Command Context"
    participant Agent as "Agent Execution"
    participant MemoryFS as "MEMORY.md (Storage)"
    participant SystemPrompt as "Agent System Prompt"
    
    User->>Command: "Invoke Command"
    Command->>Agent: "Initialize Agent"
    
    Note over Agent: "Agent startup begins"
    
    Agent->>MemoryFS: "Read MEMORY.md (Scoped)"
    MemoryFS-->>Agent: "Load Knowledge Content"
    
    Agent->>SystemPrompt: "Inject first 200 lines into system prompt"
    
    Note over Agent: "Tools auto-enabled:<br/>Read, Write, Edit"
    
    Agent->>Agent: "Execute task"
    
    Agent->>MemoryFS: "Edit(MEMORY.md) with new data"
    MemoryFS-->>Agent: "Knowledge updated"
    
    alt "MEMORY.md > 200 lines"
        Agent->>MemoryFS: "Write(topic-file.md) + Curation"
    end
    
    Agent-->>Command: "Return result"
```

### Injection Mechanism

1. **Startup Phase**: Upon invocation, the agent checks its `memory` field in the frontmatter. [reports/claude-agent-memory.md:18-25]()
2. **Auto-Injection**: The first 200 lines of `MEMORY.md` are automatically injected into the agent's system prompt. [reports/claude-agent-memory.md:47]()
3. **Tool Privileges**: The agent is granted `Read`, `Write`, and `Edit` permissions for its memory directory automatically. [reports/claude-agent-memory.md:48-49]()
4. **Knowledge Partitioning**: If the 200-line limit is reached, the agent partitions knowledge into specific files (e.g., `react-patterns.md`) and updates the primary `MEMORY.md` with pointers or summaries. [reports/claude-agent-memory.md:50-57]()

**Sources:** [reports/claude-agent-memory.md:45-51](), [reports/claude-agent-memory.md:18-25]()

---

## Agent Memory vs Other Memory Systems

Agent memory is one of four memory systems in Claude Code, each serving a different purpose. [reports/claude-agent-memory.md:61-68]()

| System | Who Writes | Who Reads | Scope | Storage |
|--------|------------|-----------|-------|---------|
| **CLAUDE.md** | Human (manual) | Main Claude + all agents | Project | Project Root |
| **Auto-memory** | Main Claude (auto) | Main Claude only | Per-project per-user | `~/.claude/` |
| **`/memory` command** | Human (via editor) | Main Claude only | Per-project per-user | `~/.claude/` |
| **Agent memory** | The agent itself | That specific agent only | Configurable | `agent-memory/` |

### Context Composition: Entity Space to Context Space

The following diagram bridges the gap between codebase entities (files) and the LLM's context window, showing how specific files like `MEMORY.md` and `CLAUDE.md` transform into the system prompt.

```mermaid
graph LR
    subgraph "CodeEntitySpace [Code Entity Space (Filesystem)]"
        CM["CLAUDE.md"]
        AM["MEMORY.md"]
        SK["SKILL.md"]
        Rules[".claude/rules/*.md"]
    end
    
    subgraph "AgentContext [Natural Language Space (LLM Context)]"
        ProjectContext["Project Context"]
        AgentMem["Agent Memory"]
        PreloadedSkills["Preloaded Skills"]
        RuleSet["Path-Scoped Rules"]
    end
    
    CM -- "Loaded via Ancestor/Descendant logic" --> ProjectContext
    AM -- "Scoped injection (first 200 lines)" --> AgentMem
    SK -- "Preloaded via frontmatter" --> PreloadedSkills
    Rules -- "Modular extension" --> RuleSet
    
    subgraph "SystemPrompt [Final System Prompt]"
        Prompt["Unified Instructions"]
    end
    
    ProjectContext --> Prompt
    AgentMem --> Prompt
    PreloadedSkills --> Prompt
    RuleSet --> Prompt
```

**Sources:** [reports/claude-agent-memory.md:61-70](), [.claude/agent-memory/weather-agent/MEMORY.md:1-21](), [.claude/skills/weather-fetcher/SKILL.md:1-5](), [.claude/agents/weather-agent.md:12-13]()

---

## Practical Implementation: Weather Agent

The `weather-agent` demonstrates project-scoped memory by maintaining a history of environmental data and API configurations. [.claude/agent-memory/weather-agent/MEMORY.md:1-21]()

### Agent Configuration
The agent is configured to use the `project` memory scope in its frontmatter:
```yaml
---
name: weather-agent
...
memory: project
skills:
  - weather-fetcher
---
```
[.claude/agents/weather-agent.md:1-13]()

### MEMORY.md Content Structure
The `weather-agent` stores both static configuration and dynamic logs:
- **API Configuration**: Coordinates (latitude 25.2048, longitude 55.2708) and Open-Meteo URL patterns for Celsius and Fahrenheit. [.claude/agent-memory/weather-agent/MEMORY.md:3-9]()
- **Recent Readings**: A markdown table tracking temperature trends over time, including specific dates and values. [.claude/agent-memory/weather-agent/MEMORY.md:10-21]()

**Example Data Point:**
- 2026-04-16 | 23.8 | Celsius [.claude/agent-memory/weather-agent/MEMORY.md:19-20]()

**Sources:** [.claude/agent-memory/weather-agent/MEMORY.md:1-21](), [.claude/agents/weather-agent.md:1-13]()

---

## Best Practices

- **Explicit Memory Prompts**: Include instructions like `"Before starting, review your memory. After completing, update your memory with what you learned."` in the agent's prompt. [reports/claude-agent-memory.md:98]()
- **Scope Selection**: Use `user` for generic agents (e.g., `code-reviewer`) to build cross-project expertise, and `project` for agents handling specific local data. [reports/claude-agent-memory.md:100]()
- **Hybrid Knowledge**: Combine **skills** (static knowledge/instructions) with **memory** (dynamic knowledge/data) for robust agent behavior. [reports/claude-agent-memory.md:92]()
- **Pruning**: Periodically review `MEMORY.md` files to ensure the first 200 lines contain the most relevant context for the agent's current objectives. [reports/claude-agent-memory.md:50-51]()
- **Context Limits**: Adhere to the 200-line injection limit for `MEMORY.md` to prevent context degradation. [reports/claude-agent-memory.md:47]()

**Sources:** [reports/claude-agent-memory.md:92-100](), [reports/claude-agent-memory.md:47-51]()

---

# Page: Weather Orchestration Example

# Weather Orchestration Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/how-to-implement.svg](!/tags/how-to-implement.svg)
- [!/tags/how-to-use.svg](!/tags/how-to-use.svg)
- [.claude/agent-memory/weather-agent/MEMORY.md](.claude/agent-memory/weather-agent/MEMORY.md)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/agents/weather-agent.md](.claude/agents/weather-agent.md)
- [.claude/agents/workflows/best-practice/workflow-concepts-agent.md](.claude/agents/workflows/best-practice/workflow-concepts-agent.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/skills/weather-fetcher/SKILL.md](.claude/skills/weather-fetcher/SKILL.md)
- [.claude/skills/weather-svg-creator/SKILL.md](.claude/skills/weather-svg-creator/SKILL.md)
- [.claude/skills/weather-svg-creator/examples.md](.claude/skills/weather-svg-creator/examples.md)
- [.claude/skills/weather-svg-creator/reference.md](.claude/skills/weather-svg-creator/reference.md)
- [CLAUDE.md](CLAUDE.md)
- [implementation/claude-commands-implementation.md](implementation/claude-commands-implementation.md)
- [implementation/claude-skills-implementation.md](implementation/claude-skills-implementation.md)
- [implementation/claude-subagents-implementation.md](implementation/claude-subagents-implementation.md)
- [orchestration-workflow/orchestration-workflow.gif](orchestration-workflow/orchestration-workflow.gif)
- [orchestration-workflow/orchestration-workflow.svg](orchestration-workflow/orchestration-workflow.svg)
- [orchestration-workflow/output.md](orchestration-workflow/output.md)
- [orchestration-workflow/weather.svg](orchestration-workflow/weather.svg)

</details>



This page documents the weather orchestration implementation, which serves as the reference example of the **Command → Agent → Skill** orchestration pattern in the repository. This example demonstrates two distinct skill invocation patterns: agent skills (preloaded via `skills:` frontmatter) and standalone skills (invoked via the `Skill` tool).

For information about the theoretical orchestration pattern, see **6.1 Command → Agent → Skill Orchestration**. For agent memory architecture details, see **6.2 Agent Memory Architecture**.

## Overview

The weather orchestration fetches the current temperature for Dubai, UAE and generates an SVG weather card. The implementation spans multiple configuration files and demonstrates the complete workflow from user interaction through data fetching to visual output generation.

**Sources:** [CLAUDE.md:11-18](), [implementation/claude-subagents-implementation.md:16-18]()

## System Architecture

The following diagram maps the primary components to their file locations and shows their relationships:

### Weather System Entity Map
```mermaid
graph TB
    subgraph "User_Interface"
        User["User Input"]
    end
    
    subgraph "Command_Layer"
        Cmd["/weather-orchestrator<br/>.claude/commands/weather-orchestrator.md<br/>model: haiku"]
    end
    
    subgraph "Agent_Layer"
        Agent["weather-agent<br/>.claude/agents/weather-agent.md<br/>model: sonnet<br/>skills: [weather-fetcher]<br/>memory: project"]
        AgentMem["MEMORY.md<br/>.claude/agent-memory/weather-agent/"]
    end
    
    subgraph "Skill_Layer"
        AgentSkill["weather-fetcher (Agent Skill)<br/>.claude/skills/weather-fetcher/SKILL.md<br/>user-invocable: false"]
        Skill["weather-svg-creator (Standalone Skill)<br/>.claude/skills/weather-svg-creator/SKILL.md"]
    end
    
    subgraph "External_Systems"
        API["Open-Meteo API<br/>api.open-meteo.com/v1/forecast"]
    end
    
    subgraph "Output_Files"
        SVG["weather.svg<br/>orchestration-workflow/"]
        MD["output.md<br/>orchestration-workflow/"]
    end
    
    User -->|"/weather-orchestrator"| Cmd
    Cmd -->|"AskUserQuestion tool"| User
    Cmd -->|"Agent tool"| Agent
    Cmd -->|"Skill tool"| Skill
    
    Agent -->|"Preloaded at startup"| AgentSkill
    Agent -->|"Skill tool"| AgentSkill
    AgentSkill -->|"WebFetch tool"| API
    Agent -->|"Read/Write"| AgentMem
    
    Skill -->|"Write files"| SVG
    Skill -->|"Write files"| MD
```

**Sources:** [.claude/commands/weather-orchestrator.md:1-8](), [.claude/agents/weather-agent.md:1-13](), [.claude/skills/weather-svg-creator/SKILL.md:1-4](), [implementation/claude-subagents-implementation.md:94-98]()

## Execution Flow

The following sequence diagram shows the complete execution flow with tool invocations:

### Orchestration Sequence
```mermaid
sequenceDiagram
    participant User
    participant WeatherOrchestrator as "/weather-orchestrator"
    participant AskTool as "AskUserQuestion Tool"
    participant AgentTool as "Agent Tool"
    participant WeatherAgent as "weather-agent"
    participant SkillTool_A as "Skill Tool (Internal)"
    participant WeatherFetcher as "weather-fetcher skill"
    participant OpenMeteo as "Open-Meteo API"
    participant SkillTool_S as "Skill Tool (External)"
    participant SVGCreator as "weather-svg-creator"
    participant Files as "Output Files"
    
    User->>WeatherOrchestrator: Invoke /weather-orchestrator
    WeatherOrchestrator->>AskTool: Ask temperature unit preference
    AskTool->>User: Celsius or Fahrenheit?
    User-->>AskTool: Celsius
    
    WeatherOrchestrator->>AgentTool: subagent_type: "weather-agent"<br/>prompt: "Fetch temperature in Celsius"
    AgentTool->>WeatherAgent: Create agent instance
    Note over WeatherAgent,WeatherFetcher: Preloaded skill injected at startup
    WeatherAgent->>SkillTool_A: skill: "weather-fetcher"
    SkillTool_A->>WeatherFetcher: Execute fetch logic
    WeatherFetcher->>OpenMeteo: WebFetch API call
    OpenMeteo-->>WeatherFetcher: JSON response {temperature_2m: 26.2}
    WeatherFetcher-->>SkillTool_A: Return "26.2°C"
    SkillTool_A-->>WeatherAgent: Temperature data
    WeatherAgent-->>AgentTool: Return "26.2°C"
    AgentTool-->>WeatherOrchestrator: Temperature data
    
    WeatherOrchestrator->>SkillTool_S: skill: "weather-svg-creator"
    SkillTool_S->>SVGCreator: Invoke with context (temp data)
    SVGCreator->>Files: Write weather.svg
    SVGCreator->>Files: Write output.md
    SVGCreator-->>SkillTool_S: Files created
    SkillTool_S-->>WeatherOrchestrator: Complete
    
    WeatherOrchestrator-->>User: Summary output
```

**Sources:** [.claude/commands/weather-orchestrator.md:24-50](), [.claude/agents/weather-agent.md:51-71](), [orchestration-workflow/orchestration-workflow.svg:1-78]()

## Component Breakdown

### Command: weather-orchestrator

The command serves as the orchestration entry point, coordinating the three-step workflow. It specifically uses the `haiku` model for cost-efficient routing and strictly enforces a delegation contract.

**File:** [.claude/commands/weather-orchestrator.md:1-59]()

**Frontmatter configuration:**
```yaml
description: Fetch Dubai weather and create an SVG weather card
model: haiku
allowed-tools:
  - AskUserQuestion
  - Agent
  - Skill
```

**Execution Contract:** The command orchestrates the entire workflow: it asks the user for their temperature unit preference, invokes the `weather-agent` via the `Agent` tool, and then invokes the `weather-svg-creator` skill via the `Skill` tool [.claude/commands/weather-orchestrator.md:14-22]().

**Key workflow steps:**

| Step | Tool | Purpose | Source |
|------|------|---------|-------|
| Step 1 | `AskUserQuestion` | Get temperature unit preference from user | [.claude/commands/weather-orchestrator.md:26-29]() |
| Step 2 | `Agent` | Invoke `weather-agent` to fetch temperature | [.claude/commands/weather-orchestrator.md:30-42]() |
| Step 3 | `Skill` | Invoke `weather-svg-creator` to generate SVG | [.claude/commands/weather-orchestrator.md:43-50]() |

**Sources:** [.claude/commands/weather-orchestrator.md:1-59]()

### Agent: weather-agent

The agent executes the weather data fetching workflow using its preloaded skill. It is configured with `sonnet` and persistent project-scoped memory.

**Key configuration details (Frontmatter):**

| Field | Value | Purpose | Source |
|-------|-------|---------|--------|
| `model` | `sonnet` | High-intelligence model for data handling | [.claude/agents/weather-agent.md:7]() |
| `memory` | `project` | Persistent memory stored in `.claude/agent-memory/weather-agent/` | [.claude/agents/weather-agent.md:11]() |
| `skills` | `[weather-fetcher]` | Preloads agent skill at startup | [.claude/agents/weather-agent.md:12-13]() |
| `allowedTools`| `Read`, `Skill` | Restricted toolset to prevent direct API calls | [.claude/agents/weather-agent.md:4-6]() |

**Sources:** [.claude/agents/weather-agent.md:1-35](), [implementation/claude-subagents-implementation.md:20-59]()

### Skills: Two Distinct Patterns

#### Pattern 1: Agent Skill (weather-fetcher)

The `weather-fetcher` demonstrates the **agent skill pattern** — preloaded knowledge that provides instructions to the agent.

**Key characteristic:** The agent is forbidden from fetching weather data itself via Bash or WebFetch; it MUST invoke the `weather-fetcher` skill via the `Skill` tool [.claude/agents/weather-agent.md:43-49]().

**API Configuration in Memory:** The agent stores provider details for Open-Meteo and Dubai coordinates in its memory file [.claude/agent-memory/weather-agent/MEMORY.md:3-9]().

**Sources:** [CLAUDE.md:15](), [.claude/agents/weather-agent.md:53-56]()

#### Pattern 2: Standalone Skill (weather-svg-creator)

The `weather-svg-creator` demonstrates the **standalone skill pattern** — invoked explicitly via the `Skill` tool by the orchestrator command.

**File:** [.claude/skills/weather-svg-creator/SKILL.md:1-30]()

**Task details** ([.claude/skills/weather-svg-creator/SKILL.md:10-19]()):
1. Receive temperature value and unit from calling context.
2. Use SVG template from `reference.md`.
3. Write SVG content to `orchestration-workflow/weather.svg`.
4. Write summary to `orchestration-workflow/output.md`.

**Sources:** [.claude/skills/weather-svg-creator/SKILL.md:1-30](), [CLAUDE.md:16]()

## Output Files

### weather.svg

Generated SVG card displaying the temperature with visual formatting.

**File:** [orchestration-workflow/weather.svg:1-6]()

**SVG structure:**
- Dark background rectangle (`#1a1a2e`).
- Temperature unit label (`#8892b0`).
- Large temperature display (42px, bold, `#ccd6f6`).
- Location label with accent color (`#64ffda`).

**Sources:** [orchestration-workflow/weather.svg:1-6]()

### output.md

Markdown summary of the weather query results.

**File:** [orchestration-workflow/output.md:1-13]()

**Content structure:**
- Temperature value (e.g., 89.3°F).
- Location (Dubai, UAE).
- Unit (Fahrenheit).
- Embedded SVG card reference: `![Weather Card](weather.svg)`.

**Sources:** [orchestration-workflow/output.md:1-13]()

## Agent Memory

The agent maintains persistent memory across invocations when `memory: project` is configured [.claude/agents/weather-agent.md:11]().

### Memory Architecture
```mermaid
graph LR
    subgraph "Agent_Process"
        WA["weather-agent"]
    end
    
    subgraph "Storage_Scopes"
        ProjScope[".claude/agent-memory/ (project)"]
    end
    
    WA <--> ProjScope
    ProjScope --- MemFile["MEMORY.md<br/>.claude/agent-memory/weather-agent/MEMORY.md"]
```

**Memory characteristic:** The agent updates its memory with reading details for historical tracking [.claude/agents/weather-agent.md:55](). It uses `MEMORY.md` to store provider configuration and a table of recent readings [.claude/agent-memory/weather-agent/MEMORY.md:10-21]().

**Sources:** [.claude/agents/weather-agent.md:51-56](), [.claude/agent-memory/weather-agent/MEMORY.md:1-21]()

## Key Patterns Demonstrated

### 1. Tool Invocation Hierarchy

```mermaid
graph TD
    User["User Invocation<br/>/weather-orchestrator"]
    
    AskTool["AskUserQuestion Tool<br/>Get user input"]
    AgentTool["Agent Tool<br/>subagent_type: weather-agent<br/>Isolated context"]
    SkillTool["Skill Tool<br/>skill: weather-svg-creator<br/>Current context"]
    
    User --> AskTool
    User --> AgentTool
    User --> SkillTool
    
    AskTool -.->|Returns to| User
    AgentTool -.->|Returns to| User
    SkillTool -.->|Returns to| User
```

**Key distinction:** 
- `Agent` tool creates isolated context with its own allowed tools (`Read`, `Skill`) and project memory [.claude/agents/weather-agent.md:4-11]().
- `Skill` tool executes in current context, allowing `weather-svg-creator` to access the temperature returned by the agent in Step 2 [.claude/skills/weather-svg-creator/SKILL.md:12]().

**Sources:** [.claude/commands/weather-orchestrator.md:32-49](), [.claude/agents/weather-agent.md:4-11]()

### 2. Model Selection Strategy

| Component | Model | Rationale | Source |
|-----------|-------|-----------|--------|
| Command | `haiku` | Lightweight orchestration, simple workflow logic. | [.claude/commands/weather-orchestrator.md:3]() |
| Agent | `sonnet` | High-intelligence model for reliable tool use and data extraction. | [.claude/agents/weather-agent.md:7]() |

**Cost optimization:** Use lighter models (`haiku`) for orchestration and standard data fetching tasks, while using stronger models (`sonnet`) for complex agentic logic and tool use.

**Sources:** [.claude/commands/weather-orchestrator.md:3](), [.claude/agents/weather-agent.md:7]()

### 3. Execution Guardrails

The `weather-agent` implementation includes a **fail-closed guardrail**: if the Skill tool invocation does not return a numeric temperature, the agent is forbidden from attempting to fetch the data itself [.claude/agents/weather-agent.md:69](). This enforces the separation of concerns between the agent and its skills. Similarly, the orchestrator command will not proceed to Step 3 if the agent fails to return a valid temperature [.claude/commands/weather-orchestrator.md:41]().

**Sources:** [.claude/agents/weather-agent.md:43-50](), [.claude/commands/weather-orchestrator.md:41]()

---

# Page: Self-Evolution and Documentation Maintenance

# Self-Evolution and Documentation Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/official.svg](!/tags/official.svg)
- [.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md](.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md)
- [.claude/agents/workflows/best-practice/workflow-claude-subagents-agent.md](.claude/agents/workflows/best-practice/workflow-claude-subagents-agent.md)
- [.claude/commands/workflows/best-practice/workflow-claude-commands.md](.claude/commands/workflows/best-practice/workflow-claude-commands.md)
- [.claude/commands/workflows/best-practice/workflow-claude-settings.md](.claude/commands/workflows/best-practice/workflow-claude-settings.md)
- [.claude/commands/workflows/best-practice/workflow-claude-skills.md](.claude/commands/workflows/best-practice/workflow-claude-skills.md)
- [.claude/commands/workflows/best-practice/workflow-claude-subagents.md](.claude/commands/workflows/best-practice/workflow-claude-subagents.md)
- [changelog/best-practice/claude-settings/verification-checklist.md](changelog/best-practice/claude-settings/verification-checklist.md)
- [changelog/best-practice/claude-subagents/verification-checklist.md](changelog/best-practice/claude-subagents/verification-checklist.md)

</details>



## Purpose and Scope

This page documents the architectural patterns used by Claude Code agents to maintain documentation accuracy and synchronize with external system changes. It covers two primary mechanisms:

1.  **Self-Evolution Pattern**: Agents automatically update their own preloaded skills and "Learnings" sections after modifying a target system to prevent knowledge drift.
2.  **Multi-Phase Research Workflows**: Specialized agents (e.g., `workflow-claude-settings-agent`, `workflow-claude-subagents-agent`) that perform automated drift detection by comparing local reports against official documentation and changelogs.

These systems ensure that the repository's best practices, settings references, and agent capabilities remain current with the rapidly evolving Claude Code ecosystem.

---

## Documentation Research Workflows

The repository employs a structured "Workflow Changelog" system to maintain high-fidelity documentation. This is orchestrated through commands that launch specialized research agents.

### The Settings Research Stack

The `workflow-claude-settings` command coordinates a multi-agent research operation to audit the `best-practice/claude-settings.md` report.

**Orchestration Logic:**
The command launches two agents in parallel: `workflow-claude-settings-agent` (a specialized researcher) and the official `claude-code-guide` (for general web knowledge). It then reads a `verification-checklist.md` to ensure all historical drift rules are satisfied.

Title: Settings Research Orchestration
```mermaid
graph TD
    subgraph "OrchestrationLayer"
        CMD[".claude/commands/workflows/best-practice/workflow-claude-settings.md"]
    end

    subgraph "ParallelResearchAgents"
        Agent1[".claude/agents/workflows/best-practice/workflow-claude-settings-agent.md"]
        Agent2["OfficialAgent:claude-code-guide"]
    end

    subgraph "VerificationAndHistory"
        Checklist["changelog/best-practice/claude-settings/verification-checklist.md"]
        Changelog["changelog/best-practice/claude-settings/changelog.md"]
    end

    CMD -->|"Phase0:Launch(Tasktool)"| Agent1
    CMD -->|"Phase0:Launch(Tasktool)"| Agent2
    CMD -->|"Phase0.5:Read"| Checklist
    CMD -->|"Phase1:ReadHistory"| Changelog
    
    Agent1 -->|"Phase3:MergeAndVerify"| CMD
    Agent2 -->|"Phase3:MergeAndVerify"| CMD
    Checklist -->|"ExecuteRules"| CMD
    
    CMD -->|"Phase4:Update"| Report["best-practice/claude-settings.md"]
```
Sources: [`.claude/commands/workflows/best-practice/workflow-claude-settings.md:16-98`](), [`.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md:30-143`]()

### Multi-Phase Execution Logic

Research agents follow a strict phase-gated process to ensure data integrity:

1.  **Phase 1: Fetch External Data**: Uses `WebFetch` to pull from `code.claude.com/docs/en/settings`, `cli-reference`, and the official GitHub `CHANGELOG.md`. [`.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md:30-38`]()
2.  **Phase 2: Read Local State**: Scans `best-practice/claude-settings.md`, `CLAUDE.md`, and related startup flag reports like `best-practice/claude-cli-startup-flags.md`. [`.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md:40-50`]()
3.  **Phase 3: Analysis**: Compares external keys, types, and defaults against local tables. It specifically flags missing keys, deprecated settings, and syntax changes in permissions or MCP configurations. [`.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md:52-141`]()

---

## Verification Checklist System

To prevent regression and ensure depth of analysis, the workflows utilize a hierarchical verification checklist.

### Depth Levels of Verification

The system defines five levels of scrutiny for every documentation rule as defined in `verification-checklist.md`:

| Depth | Meaning | Implementation Example |
| :--- | :--- | :--- |
| `exists` | File/Section presence | "Does the report have a Sandbox Settings table?" |
| `presence-check` | Item existence | "Is the `ConfigChange` event in the Hook Events table?" |
| `content-match` | Word-for-word comparison | "Does the `model` setting description match official docs?" |
| `field-level` | Exhaustive field audit | "Verify every individual field from docs is in the table." |
| `cross-file` | Inter-document sync | "Does CLAUDE.md match the report's hook events?" |

Sources: [`changelog/best-practice/claude-settings/verification-checklist.md:5-14`]()

### Rule Accumulation and Evolution

Rules are not static; they accumulate based on past "drifts" caught during execution. For example, if a setting's scope (e.g., "Managed only") was missed in a previous run, a new `field-level` rule (Rule 1E) is appended to the checklist to prevent future misses. [`changelog/best-practice/claude-settings/verification-checklist.md:21-30`]()

---

## The Self-Evolution Pattern

While research workflows maintain repository-wide documentation, individual agents use the **Self-Evolution Pattern** to maintain their own specialized knowledge.

### Knowledge Drift Lifecycle

Without self-evolution, agents rely on static skills that describe a system at a point in time. When agents modify that system, their knowledge becomes stale.

Title: Knowledge Drift Lifecycle
```mermaid
graph TB
    Initial["InitialState:AgentSkillDescribesV1"]
    AgentRun1["AgentRun1:ModifiesSystemToV2"]
    Drift1["DriftBegins:SkillStillDescribesV1"]
    AgentRun2["AgentRun2:UsesOutdatedV1Skill"]
    Failure["Failure:AgentCannotCompleteTask"]
    
    Initial --> AgentRun1
    AgentRun1 --> Drift1
    Drift1 --> AgentRun2
    AgentRun2 --> Failure
```
Sources: [`.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md:22-26`](), [`changelog/best-practice/claude-settings/verification-checklist.md:3-4`]()

### Implementation: Domain-Specific Drift Detection

Specialized agents like `workflow-claude-commands-agent`, `workflow-claude-skills-agent`, and `workflow-claude-subagents-agent` monitor specific architectural domains for drift in frontmatter fields or official bundled entities.

Title: Specialized Research Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prompt1["'Check for command drift'"]
        Prompt2["'Check for skill drift'"]
        Prompt3["'Check for subagent drift'"]
    end

    subgraph "CodeEntitySpace"
        CmdAgent[".claude/agents/workflows/best-practice/workflow-claude-commands-agent.md"]
        SkillCmd[".claude/commands/workflows/best-practice/workflow-claude-skills.md"]
        SubAgent[".claude/agents/workflows/best-practice/workflow-claude-subagents-agent.md"]
        SubCheck["changelog/best-practice/claude-subagents/verification-checklist.md"]
        CmdReport["best-practice/claude-commands.md"]
        SubReport["best-practice/claude-subagents.md"]
    end

    Prompt1 --> CmdAgent
    Prompt2 --> SkillCmd
    Prompt3 --> SubAgent
    SubAgent -->|"Verify"| SubCheck
    CmdAgent -->|"Read/Analyze"| CmdReport
    SubAgent -->|"Read/Analyze"| SubReport
```
Sources: [`.claude/commands/workflows/best-practice/workflow-claude-commands.md:20-35`](), [`.claude/commands/workflows/best-practice/workflow-claude-skills.md:20-35`](), [`.claude/agents/workflows/best-practice/workflow-claude-subagents-agent.md:33-63`](), [`changelog/best-practice/claude-subagents/verification-checklist.md:1-5`]()

### Self-Update Workflow Steps

1.  **Inspect Actual State**: Agents re-read modified files to capture current states.
2.  **Update Metadata**: Agents update the "Last Updated" badge at the top of report files using `date` commands to reflect the exact sync time. [`.claude/commands/workflows/best-practice/workflow-claude-subagents.md:102-108`]()
3.  **Cross-Doc Consistency**: Modifications to canonical claims (like settings hierarchy) must be synced across `CLAUDE.md` and reports. [`.claude/commands/workflows/best-practice/workflow-claude-settings.md:135-136`]()
4.  **Append Learnings**: Agents record discoveries in their own "Learnings" section or the project's verification checklist. [`.claude/commands/workflows/best-practice/workflow-claude-settings.md:91`]()

---

## Maintenance Best Practices

### Mandatory Changelog Appending
Workflows must always append (never overwrite) findings to the local changelog (e.g., `changelog/best-practice/claude-settings/changelog.md`). This creates a history of items marked as `NEW`, `RECURRING`, or `RESOLVED`. [`.claude/commands/workflows/best-practice/workflow-claude-settings.md:73-84`](), [`.claude/commands/workflows/best-practice/workflow-claude-subagents.md:70-98`]()

### Verification Gates
Before completing an evolution cycle, agents must verify structural integrity against the checklist:
*   **Field Completeness**: Verify every individual frontmatter field from official docs is accounted for (Rule 1A). [`changelog/best-practice/claude-subagents/verification-checklist.md:23`]()
*   **Priority Order**: Verify the resolution hierarchy (Scope and Priority) matches current CLI behavior (Rule 4A). [`changelog/best-practice/claude-subagents/verification-checklist.md:58`]()
*   **Bidirectional Check**: Verify modes in the report exist in docs AND modes in docs exist in the report (Rule 3C). [`changelog/best-practice/claude-settings/verification-checklist.md:55`]()
*   **File Scope Check**: Verify keys belong in `settings.json` versus `~/.claude.json` (Rule 1H). [`changelog/best-practice/claude-settings/verification-checklist.md:30`]()
*   **Agent Completeness**: Verify the "Official Claude Agents" table lists all built-in types including `claude-code-guide` and `statusline-setup` (Rule 7A). [`changelog/best-practice/claude-subagents/verification-checklist.md:89`]()

Sources:
- `changelog/best-practice/claude-settings/verification-checklist.md:1-120`
- `.claude/agents/workflows/best-practice/workflow-claude-settings-agent.md:20-143`
- `.claude/commands/workflows/best-practice/workflow-claude-settings.md:6-120`
- `.claude/commands/workflows/best-practice/workflow-claude-commands.md:6-141`
- `.claude/commands/workflows/best-practice/workflow-claude-skills.md:6-139`
- `.claude/commands/workflows/best-practice/workflow-claude-subagents.md:6-137`
- `changelog/best-practice/claude-subagents/verification-checklist.md:1-103`
- `.claude/agents/workflows/best-practice/workflow-claude-subagents-agent.md:20-84`

---

# Page: Presentation Curator System

# Presentation Curator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/video-presentation-transcript/1-video-workflow.html](!/video-presentation-transcript/1-video-workflow.html)
- [!/video-presentation-transcript/1-video-workflow.md](!/video-presentation-transcript/1-video-workflow.md)
- [.claude/agents/presentation-claude-code.md](.claude/agents/presentation-claude-code.md)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/skills/presentation/presentation-structure/SKILL.md](.claude/skills/presentation/presentation-structure/SKILL.md)
- [.claude/skills/presentation/presentation-styling/SKILL.md](.claude/skills/presentation/presentation-styling/SKILL.md)
- [.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md](.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [presentation/claude-code-best-practice/index.html](presentation/claude-code-best-practice/index.html)

</details>



## Purpose and Scope

The Presentation Curator System is a specialized multi-agent architecture designed to maintain interactive slide decks within the repository. It uses a delegation pattern where a global rule routes presentation-related requests to specific agents—`presentation-vibe-coding`, `presentation-claude-gemini`, or `presentation-claude-code`—based on the target file path [[.claude/rules/presentation.md:1-17]](). This system ensures that each presentation maintains its unique structural invariants, styling patterns, and pedagogical frameworks through a five-step workflow involving preloaded skills and self-evolution [[.claude/agents/presentation-claude-code.md:80-104]]().

For general information about agents and the orchestration pattern, see [6.1. Command → Agent → Skill Orchestration](). For the broader self-evolution pattern, see [6.4. Self-Evolution and Documentation Maintenance]().

## System Overview

The system is governed by a delegation rule in `.claude/rules/presentation.md` [[.claude/rules/presentation.md:1-5]](). This rule prevents general-purpose agents from editing presentation HTML directly, instead mandating the use of the `Agent` tool to invoke specialized curators [[.claude/rules/presentation.md:10-17]]().

**Key Components:**
- **Delegation Rule**: Routes traffic to the correct agent based on the presentation path (e.g., routing `presentation/claude-code-best-practice/` requests to `presentation-claude-code`) [[.claude/rules/presentation.md:12-16]]().
- **Specialized Agents**: Distinct agents with isolated contexts and custom preloaded skills, such as `presentation-vibe-coding` [[.claude/agents/presentation-vibe-coding.md:1-21]]().
- **Domain-Specific Skills**: Modular knowledge units covering framework narratives (`vibe-to-agentic-framework`), technical structures, and CSS styling [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:1-5]]().
- **Verification-Driven**: Employs rigorous integrity checklists (up to 12 points) after every modification to ensure sequentiality and valid metadata [[.claude/agents/presentation-vibe-coding.md:60-74]]().
- **Self-Updating**: Automatically records edge cases and findings in the agent's memory (Learnings section) after execution to prevent knowledge drift [[.claude/agents/presentation-vibe-coding.md:76-108]]().

Sources: [[.claude/rules/presentation.md:1-31]](), [[.claude/agents/presentation-vibe-coding.md:1-120]](), [[.claude/agents/presentation-claude-code.md:1-104]]()

## Agent Definitions and Tooling

Curator agents are configured with the `sonnet` model for high-reasoning tasks and possess full filesystem, research, and sub-agent toolsets [[.claude/agents/presentation-claude-code.md:4-16]]().

### Technical Configuration Comparison

| Field | Vibe Coding Agent | Claude Code (Canonical) Agent | Claude-Gemini Agent |
|-------|-------------------|-------------------------------|---------------------|
| **Target File** | `presentation/vibe-coding-to-agentic-engineering/index.html` [[.claude/rules/presentation.md:14]]() | `presentation/claude-code-best-practice/index.html` [[.claude/rules/presentation.md:16]]() | `presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html` [[.claude/rules/presentation.md:15]]() |
| **Audience** | Technical (Engineers) [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:8-16]]() | Mixed (Practitioners & Non-engineers) [[.claude/agents/presentation-claude-code.md:36-43]]() | Non-Technical (PMs/Ops/First-time users) [[.claude/agents/presentation-claude-gemini.md:26-28]]() |
| **Journey System** | 4-Level (Low to Pro) [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:22-27]]() | Level-badge only (Simple) [[.claude/agents/presentation-claude-code.md:51-53]]() | 7-Level (2-Day Journey Bar) [[.claude/agents/presentation-claude-gemini.md:110]]() |
| **Preloaded Skills** | Framework, Structure, Styling [[.claude/agents/presentation-vibe-coding.md:18-21]]() | (Inlined instructions + verification) [[.claude/agents/presentation-claude-code.md:80-104]]() | (Inlined instructions + verification) [[.claude/agents/presentation-claude-gemini.md:66-95]]() |

Sources: [[.claude/agents/presentation-vibe-coding.md:1-21]](), [[.claude/agents/presentation-claude-code.md:1-104]](), [[.claude/agents/presentation-claude-gemini.md:1-112]](), [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:1-30]]()

### Code-to-Entity Mapping: Delegation Flow

This diagram shows how the `Agent` tool is used to bridge the gap between user requests and specific curator agents via the delegation rule defined in the codebase.

Title: "Presentation System Delegation & Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User: 'Add a slide to the canonical deck'"]
        MainAgent["Main Claude Session"]
    end

    subgraph "Code Entity Space: Rules"
        RuleFile[".claude/rules/presentation.md"]
    end

    subgraph "Code Entity Space: Curators"
        VibeAgent[".claude/agents/presentation-vibe-coding.md"]
        CanonicalAgent[".claude/agents/presentation-claude-code.md"]
        GeminiAgent[".claude/agents/presentation-claude-gemini.md"]
    end

    subgraph "Target Files"
        VibeHTML["presentation/vibe-coding-to-agentic-engineering/index.html"]
        CanonicalHTML["presentation/claude-code-best-practice/index.html"]
        GeminiHTML["presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html"]
    end

    User --> MainAgent
    MainAgent -.->|"Consults paths:"| RuleFile
    MainAgent -->|"Invokes Agent(subagent_type)"| CanonicalAgent
    CanonicalAgent -->|"Edits"| CanonicalHTML
    VibeAgent -->|"Edits"| VibeHTML
    GeminiAgent -->|"Edits"| GeminiHTML
```

Sources: [[.claude/rules/presentation.md:1-24]](), [[.claude/agents/presentation-claude-code.md:20-27]]()

## Preloaded Skills and Frameworks

The agents rely on modular skills to maintain consistency across the deck's narrative and technical implementation.

### 1. Conceptual Framework (`vibe-to-agentic-framework`)
Used by the vibe-coding agent to maintain the "Vibe Coding to Agentic Engineering" narrative [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:6-16]]().
- **4-Level Journey**: Maps levels (Low/Medium/High/Pro) to visual heights (25%/50%/75%/100%) [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:22-27]]().
- **Running Example**: Uses a `TodoApp Monorepo` to demonstrate the transition from unstructured (vibe) to structured (agentic) development [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:31-71]]().

### 2. Structural Integrity (`presentation-structure`)
Defines the HTML requirements for the interactive components [[.claude/skills/presentation/presentation-structure/SKILL.md:6-8]]().
- **Slide Format**: Requires `data-slide` (sequential number) and `data-level` (transition point) attributes on slide `div` elements [[.claude/skills/presentation/presentation-structure/SKILL.md:16-29]]().
- **Renumbering**: Strict rules for sequential re-indexing and updating `goToSlide(N)` calls in the Table of Contents slide [[.claude/skills/presentation/presentation-structure/SKILL.md:69-75]]().

### 3. Visual Styling (`presentation-styling`)
Documents the CSS library including layout classes like `.two-col`, content blocks like `.trigger-box` and `.how-to-trigger`, and code block syntax highlighting spans (`.comment`, `.key`, `.string`, `.cmd`) [[.claude/skills/presentation/presentation-styling/SKILL.md:10-53]]().

Sources: [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:1-106]](), [[.claude/skills/presentation/presentation-structure/SKILL.md:1-90]](), [[.claude/skills/presentation/presentation-styling/SKILL.md:1-107]]()

## The Five-Step Workflow

All curator agents follow a standardized execution loop to ensure structural safety and content consistency [[.claude/agents/presentation-claude-code.md:80-104]]().

### Step 1: Read the Current State
The agent reads the target HTML file (e.g., `index.html`) to identify the current total slide count, `data-level` assignments, and TOC `goToSlide(N)` targets [[.claude/agents/presentation-claude-code.md:82-90]]().

### Step 2: Apply Changes
The agent modifies slide content, inserts new slide divs with correct sequential numbering, or reorders existing sections. It also handles level changes in the `LEVEL_LABELS` or `LEVELS` maps [[.claude/agents/presentation-claude-code.md:92-99]]().

### Step 3: Match Styling
Ensures new content uses correct CSS classes. For the canonical deck, this includes using `.analogy-box` (purple) and `.trigger-box` (grey) [[.claude/agents/presentation-claude-code.md:55-68]](). It restyles imported slides from other decks to match the current deck's specific CSS classes [[.claude/agents/presentation-claude-code.md:99]]().

### Step 4: Verify Integrity
A checklist confirms sequentiality of `data-slide`, validity of `data-level` against the JS configuration, and ensures no `.level-badge` or `.weight-badge` is hardcoded in HTML [[.claude/agents/presentation-claude-gemini.md:85-95]]() [[.claude/skills/presentation/presentation-styling/SKILL.md:73]]().

### Step 5: Self-Evolution
The agent appends a short entry to its **Learnings** section to record new conventions, edge cases, or changes to level definitions discovered during the task [[.claude/agents/presentation-vibe-coding.md:105-108]]().

Sources: [[.claude/agents/presentation-claude-code.md:80-104]](), [[.claude/agents/presentation-vibe-coding.md:34-108]]()

## Architectural Diagram: Code to Memory Mapping

This diagram illustrates how the Curator Agent maps implementation details (HTML/JS) back to its own persistent memory (Skills and Markdown files) to prevent knowledge drift.

Title: "Presentation Curator Code-to-Memory Loop"
```mermaid
graph LR
    subgraph "Implementation Space (Code)"
        HTML["presentation/index.html"]
        JS["Inline JS (LEVELS/LEVEL_LABELS)"]
    end

    subgraph "Agent Memory Space (MD)"
        CuratorAgent[".claude/agents/presentation-vibe-coding.md"]
        StructureSkill[".claude/skills/presentation/presentation-structure/SKILL.md"]
        StylingSkill[".claude/skills/presentation/presentation-styling/SKILL.md"]
    end

    HTML -->|"1. Parse data-slide ranges"| CuratorAgent
    CuratorAgent -->|"2. Update Transition Tables"| StructureSkill
    CuratorAgent -->|"3. Match CSS Classes"| StylingSkill
    JS -.->|"Validates Level Keys"| HTML
    StructureSkill -.->|"Renumbering Rules"| HTML
```

Sources: [[.claude/agents/presentation-vibe-coding.md:80-96]](), [[.claude/skills/presentation/presentation-structure/SKILL.md:49-61]]()

## Learnings and Constraints

The system records historical findings to prevent regressions:
- **Level Sync**: Changes to levels must be updated in the `LEVELS` map, the `.journey-ticks` labels, and `data-level` attributes simultaneously [[.claude/agents/presentation-claude-gemini.md:44]]().
- **Badge Logic**: Manual `.level-badge` or `.weight-badge` in HTML causes duplicates as they are JS-injected at runtime [[.claude/agents/presentation-vibe-coding.md:71]]() [[.claude/skills/presentation/presentation-styling/SKILL.md:73]]().
- **Analogy Selection**: For non-technical audiences, specific analogies like "Claude's Desk" for Context and "Employee Handbook" for CLAUDE.md are preferred [[.claude/agents/presentation-claude-gemini.md:111]]().
- **TOC Maintenance**: Every `onclick="goToSlide(N)"` reference in the Table of Contents must be updated if slides are reordered [[.claude/agents/presentation-claude-gemini.md:63]]().

Sources: [[.claude/agents/presentation-claude-gemini.md:105-112]](), [[.claude/agents/presentation-vibe-coding.md:110-120]](), [[.claude/skills/presentation/presentation-styling/SKILL.md:73-107]]()

---

# Page: Agent Teams

# Agent Teams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-teams/.claude/agents/time-agent.md](agent-teams/.claude/agents/time-agent.md)
- [agent-teams/.claude/commands/time-orchestrator.md](agent-teams/.claude/commands/time-orchestrator.md)
- [agent-teams/.claude/skills/time-fetcher/SKILL.md](agent-teams/.claude/skills/time-fetcher/SKILL.md)
- [agent-teams/.claude/skills/time-svg-creator/SKILL.md](agent-teams/.claude/skills/time-svg-creator/SKILL.md)
- [agent-teams/.claude/skills/time-svg-creator/examples.md](agent-teams/.claude/skills/time-svg-creator/examples.md)
- [agent-teams/.claude/skills/time-svg-creator/reference.md](agent-teams/.claude/skills/time-svg-creator/reference.md)
- [agent-teams/agent-teams-prompt.md](agent-teams/agent-teams-prompt.md)
- [agent-teams/output/dubai-time.svg](agent-teams/output/dubai-time.svg)
- [agent-teams/output/output.md](agent-teams/output/output.md)
- [implementation/assets/impl-agent-teams.png](implementation/assets/impl-agent-teams.png)
- [implementation/claude-agent-teams-implementation.md](implementation/claude-agent-teams-implementation.md)

</details>



The **Agent Teams** pattern involves spawning multiple independent Claude Code sessions that coordinate through a shared task list to build complex systems. This differs from standard subagents, which are isolated context forks within a single session. In an Agent Team, each "teammate" operates with its own full context window, loading its own `CLAUDE.md`, MCP servers, and specialized skills while collaborating on a unified project goal [implementation/claude-agent-teams-implementation.md:20-21]().

## Overview and Implementation

Agent Teams are enabled via an experimental environment variable and are best utilized in multi-pane terminal environments like `tmux` or iTerm2. This allows a "Lead" agent to delegate work to specialized "Teammates" who work in parallel [implementation/claude-agent-teams-implementation.md:42-54]().

### Key Characteristics
*   **Independent Contexts**: Each teammate gets its own full context window, avoiding the "agent dumb zone" caused by context saturation in single-session multi-tasking [implementation/claude-agent-teams-implementation.md:20-21]().
*   **Parallel Execution**: Teammates can implement different components (e.g., a Command, an Agent, and a Skill) simultaneously [implementation/claude-agent-teams-implementation.md:64-84]().
*   **Shared Task List**: Coordination is handled through a shared task list where teammates agree on data contracts and interface specifications [implementation/claude-agent-teams-implementation.md:88-94]().

### Setup and Activation
To use Agent Teams, the environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` must be set to `1` [implementation/claude-agent-teams-implementation.md:53-53]().

```bash
# Example setup using tmux
tmux new -s dev
CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1 claude
```

**Sources:**
* `implementation/claude-agent-teams-implementation.md:20-21, 42-54, 64-94`()

---

## The Time Orchestration Example

The `agent-teams` directory contains a workflow built entirely by an agent team. It implements a **Command → Agent → Skill** pipeline to fetch and visualize the current time in Dubai [implementation/claude-agent-teams-implementation.md:34-34]().

### Team Structure
The team for this project consisted of three specialized roles defined in the initial team prompt [agent-teams/agent-teams-prompt.md:14-53]():
1.  **Command Architect**: Responsible for designing the orchestration logic in `agent-teams/.claude/commands/time-orchestrator.md` [agent-teams/agent-teams-prompt.md:16-26]().
2.  **Agent Engineer**: Responsible for the `time-agent` logic and its preloaded `time-fetcher` skill [agent-teams/agent-teams-prompt.md:28-40]().
3.  **Skill Designer**: Responsible for the `time-svg-creator` skill, templates, and example pairs [agent-teams/agent-teams-prompt.md:42-53]().

### Data Flow Diagram: Natural Language to Code Entities
This diagram shows how the team coordinated the data contract between different code entities defined in the `agent-teams/.claude/` directory.

**Title: Time Orchestration Data Contract**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P["agent-teams-prompt.md"] -- "Defines Teammates" --> CL["Shared Task List"]
    end

    subgraph "CodeEntitySpace"
        CMD["time-orchestrator.md<br/>(Command)"]
        AGT["time-agent.md<br/>(Agent)"]
        SKL_F["time-fetcher/SKILL.md<br/>(Skill)"]
        SKL_V["time-svg-creator/SKILL.md<br/>(Skill)"]
        
        CMD -- "Invoke via Agent tool" --> AGT
        AGT -- "Preloads" --> SKL_F
        SKL_F -- "Executes date command" --> AGT
        AGT -- "Returns {time, timezone, formatted}" --> CMD
        CMD -- "Invoke via Skill tool" --> SKL_V
        SKL_V -- "Writes SVG" --> OUT["dubai-time.svg"]
    end

    CL -. "Agree on data contract" .-> CMD
    CL -. "Agree on data contract" .-> AGT
    CL -. "Agree on data contract" .-> SKL_V
```
**Sources:**
* `implementation/claude-agent-teams-implementation.md:64-102`()
* `agent-teams/.claude/commands/time-orchestrator.md:12-35`()
* `agent-teams/.claude/agents/time-agent.md:1-24`()
* `agent-teams/agent-teams-prompt.md:1-61`()

---

## Contrast: Subagents vs. Agent Teams

While both patterns involve delegation, they serve different architectural needs.

| Feature | Subagents (Standard) | Agent Teams (Parallel) |
| :--- | :--- | :--- |
| **Context** | Isolated fork of the parent session | Completely independent session context [implementation/claude-agent-teams-implementation.md:20-21]() |
| **Execution** | Usually sequential within one UI | Parallel (multi-pane/multi-session) [implementation/claude-agent-teams-implementation.md:71-71]() |
| **Coordination** | Managed by parent agent | Shared Task List + agreed contracts [implementation/claude-agent-teams-implementation.md:88-89]() |
| **Configuration** | Inherits parent settings | Loads its own `.claude/` settings/skills [implementation/claude-agent-teams-implementation.md:20-21]() |
| **Use Case** | Tool execution, specific sub-tasks | Building entire systems/architectures [implementation/claude-agent-teams-implementation.md:40-40]() |

**Sources:**
* `implementation/claude-agent-teams-implementation.md:20-21, 40-40, 71-71, 88-89`()

---

## Implementation Detail: Command → Agent → Skill

The Agent Team built the time orchestrator using the standard orchestration pattern. The `Command` acts as the controller, the `Agent` as the data provider, and the `Skill` as the renderer.

### Execution Flow
1.  **Entry**: User runs `/time-orchestrator` [implementation/claude-agent-teams-implementation.md:31-31]().
2.  **Delegation**: The command uses the `Agent` tool to call `time-agent` [agent-teams/.claude/commands/time-orchestrator.md:14-17]().
3.  **Specialized Knowledge**: `time-agent` (configured with `haiku` model) executes a bash command `TZ='Asia/Dubai' date '+%Y-%m-%d %H:%M:%S %Z'` [agent-teams/.claude/agents/time-agent.md:16-16]().
4.  **Transformation**: The command passes the returned data (`time`, `timezone`, `formatted`) to the `time-svg-creator` skill [agent-teams/.claude/commands/time-orchestrator.md:31-33]().
5.  **Persistence**: The skill writes the final SVG to `agent-teams/output/dubai-time.svg` [agent-teams/.claude/skills/time-svg-creator/SKILL.md:18-18]().

### Visualizing the Result
The final output is a stylized SVG card showing the time in Dubai [agent-teams/output/dubai-time.svg:1-14]().

**Title: Orchestration Tool Interactions**
```mermaid
sequenceDiagram
    participant U as User
    participant C as time-orchestrator (Command)
    participant A as time-agent (Agent)
    participant S as time-svg-creator (Skill)

    U->>C: /time-orchestrator
    C->>A: Agent(subagent_type="time-agent")
    Note over A: haiku model executes bash date
    A-->>C: {time, timezone, formatted}
    C->>S: Skill(skill="time-svg-creator", args)
    S->>S: Write agent-teams/output/dubai-time.svg
    S-->>C: Success
    C->>U: Summary written to output.md
```

**Sources:**
* `implementation/claude-agent-teams-implementation.md:31-34`()
* `agent-teams/.claude/commands/time-orchestrator.md:1-52`()
* `agent-teams/.claude/agents/time-agent.md:1-24`()
* `agent-teams/.claude/skills/time-svg-creator/SKILL.md:1-26`()
* `agent-teams/output/dubai-time.svg:1-14`()

---

# Page: The Harness Architecture

# The Harness Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-code.md](.claude/agents/presentation-claude-code.md)
- [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html](presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html)
- [presentation/assets/concepts/context/context-window.jpeg](presentation/assets/concepts/context/context-window.jpeg)
- [presentation/assets/concepts/context/context.jpg](presentation/assets/concepts/context/context.jpg)
- [presentation/assets/concepts/context/lost-in-the-middle.png](presentation/assets/concepts/context/lost-in-the-middle.png)
- [presentation/assets/concepts/skills/skill-created.jpg](presentation/assets/concepts/skills/skill-created.jpg)
- [presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg](presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg)
- [presentation/claude-code-best-practice/index.html](presentation/claude-code-best-practice/index.html)
- [reports/why-harness-is-important.md](reports/why-harness-is-important.md)

</details>



The Harness Architecture explains why Claude Code's core primitives (agents, skills, hooks, and commands) are not merely "prompts in disguise." While the underlying Large Language Model (LLM) ultimately processes tokens, the harness serves as a deterministic execution layer, context architecture system, and orchestration engine that provides leverage far beyond what standalone prompts can achieve.

## Purpose and Scope

This page details the technical implementation of the Claude Code harness. It explores the transition from the "Natural Language Space" (where the user provides intent) to the "Code Entity Space" (where the harness executes deterministic logic). It covers the architectural capabilities—such as context isolation, lazy-loading of rules, and lifecycle hooks—that differentiate an agentic system from a simple chatbot interface.

## The Deterministic Execution Layer

The harness acts as a wrapper around the model, managing everything that happens before tokens are sent and after they are generated. In a standard chatbot, the user's prompt is essentially the entire context. In Claude Code, the user's input is a small fraction of the "Effective Context" assembled by the harness [reports/why-harness-is-important.md:61-70]().

### Context Assembly Logic
The harness constructs the final inference payload by aggregating multiple sources:
1.  **Project Context**: `CLAUDE.md` (project conventions) [reports/why-harness-is-important.md:77-77]().
2.  **Environment Context**: Current working directory, git status, and platform metadata [reports/why-harness-is-important.md:81-81]().
3.  **Modular System Prompts**: Over 110 internal prompt fragments loaded conditionally based on activated features [reports/why-harness-is-important.md:51-51](), [reports/why-harness-is-important.md:79-79]().
4.  **Tool Definitions**: JSON schemas for available functions [reports/why-harness-is-important.md:80-80]().
5.  **Session Memory**: History and files read via `Read` or `Grep` tools [reports/why-harness-is-important.md:82-83]().

**Sources:** [reports/why-harness-is-important.md:51-51](), [reports/why-harness-is-important.md:71-85]()

## Harness Capabilities vs. Prompt Instructions

The following table identifies ten architectural capabilities of the harness that operate at layers inaccessible to natural language prompts [reports/why-harness-is-important.md:40-40]().

| Capability | Technical Implementation | Why Prompts Cannot Replicate |
| :--- | :--- | :--- |
| **Context Isolation** | Subagents run in separate, isolated context windows [reports/why-harness-is-important.md:44-44](). | A prompt fills one window; N parallel subagents provide ~N× effective context. |
| **Tool Restrictions** | `allowedTools` / `disallowedTools` frontmatter enforcement [reports/why-harness-is-important.md:45-45](). | Prompts are advisory; harness-level "Deny" rules cannot be ignored by the model. |
| **Lazy-loading** | `paths:` frontmatter in `.claude/rules/` triggers conditional loading [reports/why-harness-is-important.md:46-46](). | Prompts are static; they cannot conditionally load based on runtime file access. |
| **Hooks** | Shell execution at lifecycle events (e.g., `PreToolUse`, `PostToolUse`) [reports/why-harness-is-important.md:47-47](). | Prompts cannot intercept their own tool calls or block them deterministically. |
| **Model Routing** | `model:` field in agent frontmatter routes to specific endpoints [reports/why-harness-is-important.md:48-48](). | No token in a prompt can change the physical model (Haiku vs. Opus) answering. |
| **Parallelism** | Concurrent execution of multiple subagents [reports/why-harness-is-important.md:49-49](). | Prompts are sequential; the harness manages scheduling and result collection. |
| **Persistence** | Memory system and settings hierarchy persist across conversations [reports/why-harness-is-important.md:50-50](). | Prompt context dies with the session; the harness persists state across restarts. |
| **Modular Prompts** | Conditional injection of 110+ system prompt fragments [reports/why-harness-is-important.md:51-51](). | Users cannot hand-author or swap internal CLI prompt fragments. |
| **Skill Preloading** | `skills:` field injects full skill content into subagent context [reports/why-harness-is-important.md:52-52](). | Users cannot "pre-stuff" another agent's starting context. |
| **Classification** | `auto` permission mode uses background classifiers [reports/why-harness-is-important.md:53-53](). | Prompts cannot add a pre-execution safety/verification layer to itself. |

**Sources:** [reports/why-harness-is-important.md:42-53](), [reports/why-harness-is-important.md:129-131]()

## Natural Language to Code Entity Mapping

The harness bridges the gap between user intent and the codebase. The following diagrams illustrate how high-level intent is decomposed into specific code entities.

### Orchestration Workflow: Intent to Code Execution
This diagram shows the flow from a user-invoked `Command` through an `Agent` to a specific `Skill` implementation and the underlying tools.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent (Slash Command)"]
    end

    subgraph "Harness (Execution Layer)"
        Command["commands/weather-orchestrator"]
        Agent["agents/weather-agent"]
        Skill["skills/weather-svg-creator"]
    end

    subgraph "Code Entity Space (Deterministic)"
        Bash["Bash Tool (run_shell_command)"]
        Fetch["WebFetch Tool (web_fetch)"]
        FileSystem["FileSystem (weather.svg)"]
    end

    User -->|"invokes"| Command
    Command -->|"orchestrates"| Agent
    Agent -->|"activates"| Skill
    Agent -->|"calls"| Fetch
    Skill -->|"writes to"| FileSystem
    Agent -->|"executes"| Bash
```
**Sources:** [presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg:23-75](), [presentation/claude-code-best-practice/index.html:52-53]()

### The Presentation Curator Mapping
This illustrates how the `presentation-claude-code` agent maps natural language requests to the single-file HTML structure of the best-practice deck.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'Add a slide about hooks'"]
    end

    subgraph "Harness Agent"
        AgentProc["agents/presentation-claude-code.md"]
    end

    subgraph "Code Entity Space"
        HTML["presentation/claude-code-best-practice/index.html"]
        JS["updateLevelBadge() Function"]
        CSS[".trigger-box / .analogy-box Classes"]
        DOM["data-slide / data-level Attributes"]
    end

    Req --> AgentProc
    AgentProc -->|"Edits"| HTML
    AgentProc -->|"Validates"| DOM
    AgentProc -->|"Applies"| CSS
    AgentProc -->|"Updates"| JS
```
**Sources:** [.claude/agents/presentation-claude-code.md:2-18](), [.claude/agents/presentation-claude-code.md:46-68](), [.claude/agents/presentation-claude-code.md:94-100]()

## Context Architecture and the "Dumb Zone"

A critical role of the harness is managing the context window to prevent the "Agent Dumb Zone"—a phenomenon where the model loses coherence as it nears its context limit [presentation/claude-code-best-practice/index.html:51-53]().

### The Compaction Cycle
The harness manages this through a deterministic lifecycle:
1.  **Monitoring**: Tracks token usage against the limit (e.g., 1M context window) [presentation/claude-code-best-practice/index.html:51-53]().
2.  **Triggering**: At a defined threshold, the harness invokes the `/compact` command.
3.  **Summarization**: It uses a specialized agent to summarize history while preserving critical state in `MEMORY.md`.
4.  **Context Forking**: Creating a new session with the summarized context to restore model performance.

```mermaid
graph LR
    subgraph "Context Management"
        A["Active Session"] --> B{"Token Threshold?"}
        B -- "Yes" --> C["/compact Command"]
        C --> D["Update MEMORY.md"]
        D --> E["Context Fork / New Session"]
        E --> A
    end
```
**Sources:** [presentation/claude-code-best-practice/index.html:51-53](), [reports/why-harness-is-important.md:44-44]()

## Summary of Leverage

The leverage provided by the harness is defined by the following relationship:
`Output Quality = f(Effective Context, Model Capability, Iteration Loop)` [reports/why-harness-is-important.md:106-106]()

While the user provides a sliver of the context, the harness controls the assembly of the **Effective Context** and manages the **Iteration Loop** (via tools and hooks) entirely. Confusing the "prompts" with the "harness" ignores the deterministic systems that enable production-grade engineering [reports/why-harness-is-important.md:103-109](), [reports/why-harness-is-important.md:20-22]().

**Sources:** [reports/why-harness-is-important.md:103-109](), [reports/why-harness-is-important.md:20-22]()

---

# Page: Extension Mechanisms

# Extension Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/rules/markdown-docs.md](.claude/rules/markdown-docs.md)
- [.claude/settings.json](.claude/settings.json)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [LICENSE](LICENSE)
- [best-practice/claude-mcp.md](best-practice/claude-mcp.md)

</details>



**Purpose**: This page provides an overview of the four primary extensibility systems in Claude Code: Hooks for lifecycle automation, MCP Servers for external tool integration, Plugins for distributable bundles, and Codex CLI for cross-model verification. These systems enable customization and capability expansion without modifying core Claude Code functionality.

**Scope**: This page covers the architectural relationship between extension mechanisms and how they integrate with the orchestration layer. For detailed implementation guides, see:
- Hooks System implementation: [Hooks System](#7.1)
- MCP Servers configuration: [MCP Servers](#7.2)
- Plugin architecture: [Plugins and Distribution](#7.3)
- Codex CLI integration: [Codex CLI Integration](#7.4)

---

## Extension Architecture Overview

Claude Code provides four complementary extension mechanisms that operate at different layers of the system.

Title: Extension Mechanism Interaction Architecture
```mermaid
graph TB
    subgraph "CoreSystem"["Core System"]
        ["Orchestration"] --> ["Tools"]
        ["Orchestration"] --> ["Subagents"]
    end
    
    subgraph "ExtensionMechanisms"["Extension Mechanisms"]
        ["Hooks"]
        ["MCP"]
        ["Plugins"]
        ["Codex_CLI"]
    end
    
    subgraph "CodeEntities"["Code Entities"]
        ["settings.json"]
        ["mcp.json"]
        ["hooks.py"]
        ["config.toml"]
    end

    ["settings.json"] -- "configures" --> ["Hooks"]
    ["mcp.json"] -- "defines" --> ["MCP"]
    ["config.toml"] -- "configures" --> ["Codex_CLI"]
    
    ["Plugins"] -- "bundles" --> ["Hooks"]
    ["Plugins"] -- "bundles" --> ["MCP"]
    
    ["Hooks"] -- "intercepts" --> ["Orchestration"]
    ["MCP"] -- "provides tools to" --> ["Orchestration"]
    ["Codex_CLI"] -- "verifies" --> ["Orchestration"]
    
    ["hooks.py"] -- "implements" --> ["Hooks"]
```

**Extension Mechanism Comparison**

| Mechanism | Configuration | Execution Context | Distribution | Use Case |
|-----------|--------------|-------------------|--------------|----------|
| **Hooks** | `.claude/settings.json` [[.claude/settings.json:86-87]()] | Deterministic scripts outside agentic loop | Project or Plugin | Audio feedback, logging, validation, approval gates |
| **MCP Servers** | `.mcp.json` [[.mcp.json:1-2]()] | Process spawned on demand (stdio/http) | Project or User | Browser automation, web search, library documentation |
| **Plugins** | `~/.claude/plugins/` | Combined bundle (Skills + Agents + Hooks) | Plugin marketplace | Reusable complex workflows |
| **Codex CLI** | `.codex/config.toml` | External verification process | Local Project | Multi-model QA, implementation verification, plan review |

**Sources**: [.claude/settings.json:86-258](), [.mcp.json:1-25](), [.claude/hooks/HOOKS-README.md:4-35](), [best-practice/claude-mcp.md:33-43]()

---

## Hooks System Overview

Hooks are deterministic scripts that execute at 27 lifecycle events [[.claude/hooks/HOOKS-README.md:4-35]()] running **outside the agentic loop** to provide predictable behavior. They are configured in `settings.json` [[.claude/settings.json:87-258]()] and can be globally disabled via `disableAllHooks` [[.claude/settings.json:2]()]. The system also supports agent-specific hooks for 6 core events [[.claude/hooks/HOOKS-README.md:46]()].

### Hook Configuration Structure

Title: Hook Lifecycle Mapping to Code
```mermaid
graph LR
    subgraph "LifecycleEvents"["Lifecycle Events"]
        ["PreToolUse"]
        ["PostToolUse"]
        ["SessionStart"]
        ["SubagentStart"]
        ["Elicitation"]
    end
    
    subgraph "Implementation"
        ["hooks.py"]
    end
    
    subgraph "Configuration"
        ["settings.json"]
        ["hooks-config.json"]
    end

    ["settings.json"] -- "maps event to" --> ["hooks.py"]
    ["hooks-config.json"] -- "toggles" --> ["hooks.py"]
    ["PreToolUse"] -. "triggers" .-> ["hooks.py"]
    ["PostToolUse"] -. "triggers" .-> ["hooks.py"]
    ["Elicitation"] -. "triggers" .-> ["hooks.py"]
```

**Key Hook Event Categories**

| Category | Events | Common Use Cases |
|----------|--------|------------------|
| **Tool Lifecycle** | `PreToolUse`, `PostToolUse`, `PermissionRequest` | Sound effects for tool calls, git commit detection [[.claude/hooks/scripts/hooks.py:32-35]()] [[.claude/hooks/scripts/hooks.py:75-77]()] |
| **Session Lifecycle** | `SessionStart`, `SessionEnd`, `PreCompact` | Environment initialization, audio feedback [[.claude/hooks/scripts/hooks.py:41-44]()] |
| **MCP Integration** | `Elicitation`, `ElicitationResult` | Handling user input requests from MCP servers [[.claude/hooks/scripts/hooks.py:53-54]()] |
| **Agent Lifecycle** | `SubagentStart`, `SubagentStop` | Monitoring autonomous task progress [[.claude/hooks/scripts/hooks.py:39-40]()] |

For details, see [Hooks System](#7.1).

**Sources**: [.claude/settings.json:2-258](), [.claude/hooks/HOOKS-README.md:7-35](), [.claude/hooks/scripts/hooks.py:29-77](), [.claude/hooks/config/hooks-config.json:1-28]()

---

## MCP Servers Overview

Model Context Protocol (MCP) servers extend Claude Code with external tools through `stdio` or `http` transport [[best-practice/claude-mcp.md:37-43]()]. MCP tools follow the `mcp__<server>__<tool>` naming convention for permission rules [[.claude/settings.json:11-19]()].

### MCP Configuration and Permissions

Title: MCP Tool Permission Flow
```mermaid
graph TD
    subgraph "UserInput"["User Input"]
        ["Prompt"]
    end
    
    subgraph "ClaudeCodeLogic"["Claude Code Logic"]
        ["PermissionChecker"]
    end
    
    subgraph "MCPInfrastructure"["MCP Infrastructure"]
        ["playwright_server"]
        ["context7_server"]
        ["deepwiki_server"]
    end

    ["Prompt"] --> ["PermissionChecker"]
    ["PermissionChecker"] -- "allows mcp__playwright__*" --> ["playwright_server"]
    ["PermissionChecker"] -- "allows mcp__context7__*" --> ["context7_server"]
    ["PermissionChecker"] -- "allows mcp__deepwiki__*" --> ["deepwiki_server"]
```

**Recommended MCP Servers**: [[.mcp.json:1-25]()]
- **Playwright**: Browser automation for implementation and UI testing [[best-practice/claude-mcp.md:24]()]
- **Context7**: Fetches up-to-date library documentation [[best-practice/claude-mcp.md:23]()]
- **DeepWiki**: Architecture and relationship documentation for GitHub repos [[best-practice/claude-mcp.md:26]()]

**Auto-Approval Settings**:
- `enableAllProjectMcpServers`: Auto-approve all servers in `.mcp.json` without prompting [[.claude/settings.json:85]()].

For details, see [MCP Servers](#7.2).

**Sources**: [.mcp.json:1-25](), [.claude/settings.json:11-19](), [.claude/settings.json:85](), [best-practice/claude-mcp.md:17-28](), [best-practice/claude-mcp.md:82-90]()

---

## Plugins and Distribution Overview

Plugins are distributable bundles that package skills, agents, hooks, and MCP servers into a single unit. They enable sharing complete autonomous behaviors across teams.

**Plugin Components**:
- **Bundling**: Packages skills, agents, and hooks defined in the `.claude/` directory structure [[.claude/rules/markdown-docs.md:15-22]()].
- **Lifecycle Integration**: Hooks bundled in plugins can intercept session events to provide specialized feedback or logging [[.claude/hooks/scripts/hooks.py:10-13]()].
- **Management**: Handled via the `/plugin` slash command.

For details, see [Plugins and Distribution](#7.3).

**Sources**: [.claude/settings.json:87-258](), [.claude/hooks/scripts/hooks.py:10-13](), [best-practice/claude-mcp.md:113-124]()

---

## Codex CLI Integration Overview

Codex CLI provides a complementary extension layer focused on multi-model verification. While Claude Code handles the implementation, Codex CLI (often running different models like GPT-4o) provides independent QA and plan review.

**Key Integration Points**:
- **Directory Structure**: Uses a `.codex/` directory for configuration and hooks.
- **Session Injection**: Uses `SessionStart` hooks to inject project context or instructions into the Claude session [[.claude/hooks/HOOKS-README.md:20-21]()].
- **Cross-Model Workflow**: Claude Code (Implementer) <-> Codex CLI (Reviewer/Verifier).

For details, see [Codex CLI Integration](#7.4).

**Sources**: [.claude/hooks/HOOKS-README.md:20-21](), [.claude/hooks/scripts/hooks.py:43-44]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/settings.json](.claude/settings.json)
- [CLAUDE.md](CLAUDE.md)

</details>



The Hooks System provides deterministic, event-driven scripts that execute outside Claude's agentic loop at specific lifecycle points. Hooks enable external automation, monitoring, logging, and custom platform integrations (like audio feedback) triggered by Claude Code events without modifying Claude's decision-making process.

For information about MCP servers (external tool integration), see [MCP Servers](). For plugin distribution, see [Plugins and Distribution]().

---

## Overview

Hooks are shell commands or scripts that run synchronously or asynchronously when specific Claude Code events occur. Unlike tools that Claude chooses to invoke, hooks fire automatically and deterministically at predefined lifecycle moments.

**Key Characteristics:**
- **External to Loop:** Execute outside the agentic loop — Claude doesn't control when they run [[.claude/hooks/HOOKS-README.md:1-5]]().
- **Deterministic:** Always fire when their specific event occurs [[.claude/hooks/HOOKS-README.md:5-6]]().
- **Isolated Execution:** Run in separate processes with configurable timeouts and async options [[.claude/settings.json:93-94]]().
- **Configurable Persistence:** Can be set to run `once` per session or every time the event triggers [[.claude/settings.json:212-239]]().

Sources: [[.claude/hooks/HOOKS-README.md:1-6]](), [[.claude/settings.json:93-239]]()

---

## Hook Event Types

Claude Code supports 27 distinct hook event types spanning session lifecycle, tool execution, agent coordination, and system state changes.

### Lifecycle Architecture

The following diagram maps the logical lifecycle stages to the specific code-level hook identifiers defined in the configuration.

Title: "Claude Code Hook Lifecycle Mapping"
```mermaid
graph TB
    subgraph "Session Lifecycle"
        Setup["Setup<br/>(v2.1.10+)"]
        SessionStart["SessionStart"]
        SessionEnd["SessionEnd"]
    end
    
    subgraph "Tool Execution"
        PreToolUse["PreToolUse"]
        PostToolUse["PostToolUse"]
        PostToolUseFailure["PostToolUseFailure"]
        PermissionRequest["PermissionRequest"]
        PermissionDenied["PermissionDenied"]
    end
    
    subgraph "Agent Coordination"
        SubagentStart["SubagentStart"]
        SubagentStop["SubagentStop"]
        TeammateIdle["TeammateIdle<br/>(Experimental)"]
        TaskCreated["TaskCreated<br/>(Experimental)"]
        TaskCompleted["TaskCompleted<br/>(Experimental)"]
    end
    
    subgraph "User Interaction & MCP"
        UserPromptSubmit["UserPromptSubmit"]
        Notification["Notification"]
        Elicitation["Elicitation"]
        ElicitationResult["ElicitationResult"]
    end
    
    subgraph "System State"
        PreCompact["PreCompact"]
        PostCompact["PostCompact"]
        Stop["Stop"]
        StopFailure["StopFailure"]
        ConfigChange["ConfigChange"]
        CwdChanged["CwdChanged"]
        FileChanged["FileChanged"]
    end
    
    subgraph "Git & Context"
        WorktreeCreate["WorktreeCreate"]
        WorktreeRemove["WorktreeRemove"]
        InstructionsLoaded["InstructionsLoaded"]
    end
```

Sources: [[.claude/hooks/HOOKS-README.md:7-35]](), [[.claude/settings.json:86-258]]()

### Event Catalog

| # | Hook | Description | Options |
|:-:|------|-------------|---------|
| 1 | `PreToolUse` | Runs before tool calls (can block them) | `async`, `timeout`, `tool_use_id` |
| 2 | `PermissionRequest` | Runs when Claude Code requests user permission | `async`, `timeout`, `permission_suggestions` |
| 3 | `PostToolUse` | Runs after tool calls complete successfully | `async`, `timeout`, `tool_response` |
| 4 | `PostToolUseFailure` | Runs after tool calls fail | `async`, `error`, `is_interrupt` |
| 5 | `UserPromptSubmit` | Runs when user submits a prompt | `async`, `prompt` |
| 6 | `Notification` | Runs when Claude Code sends notifications | `async`, `message`, `title` |
| 7 | `Stop` | Runs when Claude Code finishes responding | `async`, `last_assistant_message` |
| 8 | `SubagentStart` | Runs when subagent tasks start | `async`, `agent_id`, `agent_type` |
| 9 | `SubagentStop` | Runs when subagent tasks complete | `async`, `agent_transcript_path` |
| 10 | `PreCompact` | Runs before context compaction | `async`, `once`, `compact_trigger` |
| 11 | `PostCompact` | Runs after context compaction | `async`, `compact_trigger` |
| 12 | `SessionStart` | Runs when session starts or resumes | `async`, `once`, `model` |
| 13 | `SessionEnd` | Runs when session terminates | `async`, `once`, `reason` |
| 14 | `Setup` | Runs during `/setup` or `--init` | `async`, `timeout: 30000` |
| 15-17 | `TeammateIdle` / `TaskCreated` / `TaskCompleted` | Experimental Agent Teams hooks | Requires `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` |
| 18 | `ConfigChange` | Runs when a configuration file changes | `async`, `file_path`, `source` |
| 19-20 | `WorktreeCreate` / `WorktreeRemove` | Custom VCS setup/teardown for worktrees | `async`, `worktree_path` |
| 21 | `InstructionsLoaded` | Runs when `CLAUDE.md` or rules are loaded | `async`, `file_path`, `load_reason` |
| 22-23 | `Elicitation` / `ElicitationResult` | MCP server user-input requests | `async`, `mcp_server_name` |
| 24 | `StopFailure` | Runs when turn ends due to API error | `async`, `error`, `error_details` |
| 25 | `CwdChanged` | Runs when working directory changes | `async`, `old_cwd`, `new_cwd` |
| 26 | `FileChanged` | Runs when watched files change | `async`, `matcher` required |
| 27 | `PermissionDenied` | Runs after auto mode classifier denies tool call | `async`, `tool_name`, `reason` |

Sources: [[.claude/hooks/HOOKS-README.md:7-35]](), [[.claude/settings.json:86-258]]()

---

## Configuration and Control

Hooks are configured in `.claude/settings.json` and can be toggled globally or granularly via local overrides.

### Configuration Schema

The hierarchy of hook definitions follows a nested structure where each event type maps to an array of hook configurations.

Title: "Hook Configuration Data Flow"
```mermaid
graph LR
    Settings["settings.json"] --> HooksKey["'hooks': {}"]
    HooksKey --> EventArray["Event Name (e.g. 'PreToolUse')"]
    EventArray --> HookWrapper["Wrapper Object"]
    HookWrapper --> InnerHooks["'hooks': []"]
    InnerHooks --> Config["Hook Config Object"]
    
    Config --> Type["'type': 'command'"]
    Config --> Cmd["'command': string"]
    Config --> TO["'timeout': ms"]
    Config --> AS["'async': bool"]
    Config --> ON["'once': bool"]
```

Sources: [[.claude/settings.json:86-258]]()

### Global and Local Toggles
1.  **Global Kill Switch:** Set `"disableAllHooks": true` in `.claude/settings.local.json` to silence all hooks across the project [[.claude/settings.json:2]]().
2.  **Granular Control:** The repository uses a dedicated config file at `.claude/hooks/config/hooks-config.json` to enable/disable specific events (e.g., `"disableLogging": true`) [[.claude/hooks/config/hooks-config.json:1-30]]().
3.  **Precedence:** Local settings files override project settings, allowing individual developers to opt-out of specific hooks without affecting the team [[.claude/hooks/HOOKS-README.md:88-105]]().

Sources: [[.claude/settings.json:2]](), [[.claude/hooks/HOOKS-README.md:88-105]](), [[.claude/hooks/config/hooks-config.json:1-30]]()

---

## Audio Feedback Integration

A primary use case for hooks in this repository is providing audio feedback. This is implemented via a Python handler (`hooks.py`) that maps hook events to specific sound files.

### Data Flow: Event to Audio

The diagram below shows how a system event triggers the Python entity and results in platform-specific audio output.

Title: "Audio Hook Execution Sequence"
```mermaid
sequenceDiagram
    participant CC as "Claude Code (System)"
    participant Py as "hooks.py (Python Entity)"
    participant Map as "HOOK_SOUND_MAP"
    participant OS as "Platform Audio Player"

    CC->>Py: Trigger Hook (e.g. SessionStart)
    Note over Py: Parse --event and --agent args
    Py->>Map: Look up sound folder for event
    Map-->>Py: "sessionstart"
    Py->>Py: get_audio_player()
    Note over Py: Darwin: afplay<br/>Linux: paplay/aplay<br/>Windows: winsound
    Py->>OS: Play .wav/.mp3 from sounds/sessionstart/
    OS-->>CC: Audible Feedback
```

Sources: [[.claude/hooks/scripts/hooks.py:31-59]](), [[.claude/hooks/scripts/hooks.py:79-121]](), [[.claude/hooks/scripts/hooks.py:146-154]]()

### Implementation Details
-   **Bash Pattern Matching:** The `hooks.py` script includes a `BASH_PATTERNS` list to detect specific commands within a `PreToolUse` hook. For example, `git commit` triggers a specialized `pretooluse-git-committing` sound [[.claude/hooks/scripts/hooks.py:73-77]]().
-   **Agent-Specific Sounds:** When a subagent fires a hook, the script uses `AGENT_HOOK_SOUND_MAP` to play sounds from `agent_*` folders, providing distinct feedback for subagent actions [[.claude/hooks/scripts/hooks.py:61-71]]().
-   **Platform Support:**
    -   **macOS:** Uses `afplay` [[.claude/hooks/scripts/hooks.py:88-90]]().
    -   **Linux:** Prioritizes `paplay`, then `aplay`, `ffplay`, or `mpg123` [[.claude/hooks/scripts/hooks.py:91-115]]().
    -   **Windows:** Uses the native `winsound` module for WAV files [[.claude/hooks/scripts/hooks.py:116-118]](), [[.claude/hooks/scripts/hooks.py:169-179]]().

Sources: [[.claude/hooks/scripts/hooks.py:61-121]](), [[.claude/hooks/scripts/hooks.py:169-179]]()

---

## Hooks in Agent Lifecycle

Agents can define hooks within their frontmatter to customize behavior during their specific execution. While the official documentation lists general hooks, testing in this repo confirms that **6 hooks** fire within subagent sessions [[.claude/hooks/HOOKS-README.md:46]]():
1.  `PreToolUse`
2.  `PostToolUse`
3.  `PermissionRequest`
4.  `PostToolUseFailure`
5.  `Stop`
6.  `SubagentStop`

These are configured via the `hooks` field in the agent's Markdown file and are scoped to that agent's execution context [[CLAUDE.md:68]]().

Sources: [[.claude/hooks/HOOKS-README.md:46]](), [[.claude/hooks/scripts/hooks.py:10-13]](), [[CLAUDE.md:68]]()

---

## Sources
- [[.claude/settings.json:1-258]]()
- [[.claude/hooks/HOOKS-README.md:1-46]]()
- [[.claude/hooks/scripts/hooks.py:1-191]]()
- [[.claude/hooks/config/hooks-config.json:1-30]]()
- [[CLAUDE.md:1-120]]()

---

# Page: MCP Servers

# MCP Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/markdown-docs.md](.claude/rules/markdown-docs.md)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [LICENSE](LICENSE)
- [best-practice/claude-mcp.md](best-practice/claude-mcp.md)
- [reports/claude-agent-sdk-vs-cli-system-prompts.md](reports/claude-agent-sdk-vs-cli-system-prompts.md)
- [reports/claude-global-vs-project-settings.md](reports/claude-global-vs-project-settings.md)
- [reports/claude-in-chrome-v-chrome-devtools-mcp.md](reports/claude-in-chrome-v-chrome-devtools-mcp.md)
- [reports/claude-skills-for-larger-mono-repos.md](reports/claude-skills-for-larger-mono-repos.md)

</details>



## Purpose and Scope

This document explains Model Context Protocol (MCP) server configuration in Claude Code. MCP servers extend Claude Code with external tools, APIs, databases, and services that Claude can invoke during execution. This page covers server configuration syntax, transport types (stdio vs HTTP), scoping hierarchy, permission patterns, and the specific example servers implemented in this repository, including a comparison of browser automation options.

For information about lifecycle automation, see [Hooks System](7.1). For the broader permission system that controls MCP tool execution, see [Permissions System](4.2).

Sources: [best-practice/claude-mcp.md:1-6]()

---

## What are MCP Servers

MCP servers are external processes or HTTP endpoints that expose tools to Claude Code through the Model Context Protocol. Each server provides one or more tools (functions) that Claude can invoke to access capabilities beyond its built-in tools like `Edit`, `Bash`, and `WebFetch`.

Common use cases:
- **Browser automation** (Playwright) - UI testing, screenshots, and navigation [best-practice/claude-mcp.md:24-24]().
- **Live debugging** (Claude in Chrome) - inspect console logs, network requests, and DOM state [best-practice/claude-mcp.md:25-25]().
- **Documentation retrieval** (Context7, DeepWiki) - fetch fresh library docs and repo architecture [best-practice/claude-mcp.md:23-26]().

Sources: [best-practice/claude-mcp.md:17-28](), [reports/claude-in-chrome-v-chrome-devtools-mcp.md:12-36]()

---

## Configuration File Structure

### .mcp.json Format

MCP servers are configured in `.mcp.json` at the project root or in `~/.claude.json` for user-scoped servers [best-practice/claude-mcp.md:35-36](). The file contains a single `mcpServers` object mapping server names to their connection configuration [.mcp.json:1-25]().

**MCP Configuration Flow**
```mermaid
graph TB
    subgraph "Configuration_Files"
        ProjectMCP[".mcp.json<br/>(repo root)"]
        UserMCP["~/.claude.json<br/>mcpServers key"]
        AgentMCP["Agent frontmatter<br/>mcpServers field"]
    end
    
    subgraph "Server_Definitions"
        ServerName["Server Name<br/>(e.g. 'playwright')"]
        ServerConfig["Server Config<br/>{command, args} or {type, url}"]
    end
    
    ProjectMCP --> ServerName
    UserMCP --> ServerName
    AgentMCP --> ServerName
    ServerName --> ServerConfig
    
    subgraph "Runtime"
        ClaudeCode["Claude Code Process"]
        MCPServer["MCP Server Process/HTTP"]
    end
    
    ServerConfig --> ClaudeCode
    ClaudeCode -->|"stdio/http"| MCPServer
```

Sources: [.mcp.json:1-25](), [best-practice/claude-mcp.md:33-46](), [best-practice/claude-mcp.md:113-125]()

### Server Types

MCP servers use two transport mechanisms [best-practice/claude-mcp.md:37-43]():

| Type | Description | Connection | Example |
|------|-------------|------------|---------|
| **stdio** | Local process spawned by Claude Code | stdin/stdout pipes | `npx`, `python`, binary |
| **http** | Remote endpoint accessed via HTTP | HTTP/SSE transport | REST APIs, hosted services |

**stdio server configuration:**
In this repository, `playwright`, `context7`, and `deepwiki` are configured as stdio servers using `npx` [.mcp.json:3-23]().

**http server configuration:**
HTTP servers connect to a remote URL. The documentation recommends using environment variable expansion for secrets [best-practice/claude-mcp.md:69-80]().

**Transport Layer Comparison**
```mermaid
graph LR
    subgraph "stdio_Transport"
        CC1["Claude Code"]
        Process["Local Process<br/>npx/python/binary"]
        CC1 -->|"spawn"| Process
        Process -->|"stdout"| CC1
        CC1 -->|"stdin"| Process
    end
    
    subgraph "HTTP_Transport"
        CC2["Claude Code"]
        HTTP["HTTP Endpoint<br/>Remote Server"]
        CC2 -->|"HTTP/SSE"| HTTP
        HTTP -->|"Response"| CC2
    end
```

Sources: [.mcp.json:1-25](), [best-practice/claude-mcp.md:37-67]()

---

## Server Scoping Hierarchy

MCP servers can be defined at three levels with a clear precedence order [best-practice/claude-mcp.md:113-123](). Project-level settings in `.mcp.json` take precedence over global user settings in `~/.claude.json` [reports/claude-global-vs-project-settings.md:64-64]().

**Scoping Precedence**
```mermaid
graph TB
    User["User Scope<br/>~/.claude.json<br/>mcpServers key"]
    Project["Project Scope<br/>.mcp.json<br/>(repo root)"]
    Agent["Agent Scope<br/>Agent frontmatter<br/>mcpServers field"]
    
    User -->|"overridden by"| Project
    Project -->|"overridden by"| Agent
    
    subgraph "Precedence_Hierarchy"
        P3["1. Agent (highest)"]
        P2["2. Project"]
        P1["3. User (lowest)"]
    end
```

| Scope | Location | Purpose | Committed to Git |
|-------|----------|---------|------------------|
| **User** | `~/.claude.json` (`mcpServers` key) | Personal servers across all projects | No [reports/claude-global-vs-project-settings.md:46-47]() |
| **Project** | `.mcp.json` (repo root) | Team-shared servers for this repository | Yes [reports/claude-global-vs-project-settings.md:143-143]() |
| **Agent** | Agent frontmatter (`mcpServers` field) | Servers scoped to a specific subagent | Yes [best-practice/claude-mcp.md:121-121]() |

Sources: [best-practice/claude-mcp.md:113-125](), [reports/claude-global-vs-project-settings.md:39-64]()

---

## Permission System Integration

### mcp__server__tool Naming Convention

MCP tools follow a structured naming pattern in permission rules: `mcp__<server-name>__<tool-name>` [best-practice/claude-mcp.md:94-94](). This naming convention allows granular control over which external tools Claude can execute.

**Permission Evaluation Flow**
```mermaid
graph TB
    Tool["MCP Tool Invocation<br/>mcp__playwright__browser_snapshot"]
    
    subgraph "Permission_Check_Order"
        Deny["1. Check deny rules"]
        Allow["2. Check allow rules"]
        Ask["3. Check ask rules"]
        Prompt["4. Prompt user"]
    end
    
    Tool --> Deny
    Deny -->|"denied"| Reject["❌ Rejected"]
    Deny -->|"not denied"| Allow
    Allow -->|"allowed"| Execute["✓ Execute"]
    Allow -->|"not allowed"| Ask
    Ask -->|"ask rule matches"| Prompt
    Ask -->|"no rule"| Default["Default: Ask"]
    Prompt --> Execute
    Default --> Prompt
```

### Permission Patterns

The repository recommends standard permission patterns for MCP tools:
- `mcp__*`: Wildcard to allow all MCP tools [best-practice/claude-mcp.md:100]().
- `mcp__context7__*`: Allow all tools from the `context7` server [best-practice/claude-mcp.md:101]().
- `mcp__playwright__browser_snapshot`: Granular permission for a specific tool [best-practice/claude-mcp.md:102]().

Sources: [best-practice/claude-mcp.md:92-110]()

---

## MCP Settings

Settings for controlling MCP server approval are configured in `.claude/settings.json` [best-practice/claude-mcp.md:82-84]():

| Key | Type | Description |
|-----|------|-------------|
| `enableAllProjectMcpServers` | boolean | Auto-approve all `.mcp.json` servers without prompting [best-practice/claude-mcp.md:88]() |
| `enabledMcpjsonServers` | array | Allowlist of specific server names to auto-approve [best-practice/claude-mcp.md:89]() |
| `disabledMcpjsonServers` | array | Blocklist of specific server names to reject [best-practice/claude-mcp.md:90]() |

Sources: [best-practice/claude-mcp.md:82-91]()

---

## Repository Examples and Comparison

The repository defines primary MCP servers in `.mcp.json` [.mcp.json:1-25]().

**Example Server Mapping**
```mermaid
graph TB
    subgraph "Project_MCP_Servers"
        MCPFile[".mcp.json"]
    end
    
    subgraph "stdio_Servers"
        Playwright["playwright<br/>npx -y @playwright/mcp"]
        Context7["context7<br/>npx -y @upstash/context7-mcp"]
        DeepWiki["deepwiki<br/>npx -y deepwiki-mcp"]
    end
    
    subgraph "Capabilities"
        P_Tools["Browser automation<br/>Screenshots<br/>Form testing"]
        C_Tools["Fetch library docs<br/>Prevent hallucinations"]
        D_Tools["GitHub repo structure<br/>Architecture docs"]
    end
    
    MCPFile --> Playwright
    MCPFile --> Context7
    MCPFile --> DeepWiki
    
    Playwright --> P_Tools
    Context7 --> C_Tools
    DeepWiki --> D_Tools
```

### 1. Playwright
**Type:** stdio  
**Configuration:** `npx -y @playwright/mcp@0.0.70` [.mcp.json:3-8]().  
**Purpose:** Browser automation for testing and UI verification. It enables screenshots, navigation, and form testing [best-practice/claude-mcp.md:24](). Artifacts like screenshots are excluded from git via `.gitignore` [.gitignore:4-6]().

### 2. Context7
**Type:** stdio  
**Configuration:** `npx -y @upstash/context7-mcp@2.1.8` [.mcp.json:10-15]().  
**Purpose:** Fetches up-to-date library documentation into context to prevent hallucinations from outdated training data [best-practice/claude-mcp.md:23]().

### 3. DeepWiki
**Type:** stdio  
**Configuration:** `npx -y deepwiki-mcp@0.0.6` [.mcp.json:17-22]().  
**Purpose:** Fetches structured wiki-style documentation for any GitHub repository, covering architecture and API surfaces [best-practice/claude-mcp.md:26]().

### 4. Browser Automation Comparison

When selecting a tool for browser-based tasks, three primary options exist:

| Feature | Claude in Chrome | Chrome DevTools MCP | Playwright MCP |
|---------|------------------|---------------------|----------------|
| **Architecture** | Browser extension | CDP + Puppeteer | Accessibility tree |
| **Token Usage** | ~15.4k tokens [reports/claude-in-chrome-v-chrome-devtools-mcp.md:29]() | ~19.0k tokens [reports/claude-in-chrome-v-chrome-devtools-mcp.md:22]() | ~13.7k tokens [reports/claude-in-chrome-v-chrome-devtools-mcp.md:35]() |
| **Best For** | Manual testing assist | Deep debugging/Perf | UI Testing/E2E |
| **CI/CD** | Poor | Excellent | Excellent |

Playwright MCP is identified as the most token-efficient option (~13.7k tokens), while Chrome DevTools MCP provides the deepest debugging capabilities including network request inspection and performance traces [reports/claude-in-chrome-v-chrome-devtools-mcp.md:42-57, 124-142, 189-194]().

Sources: [.mcp.json:1-25](), [best-practice/claude-mcp.md:17-29](), [reports/claude-in-chrome-v-chrome-devtools-mcp.md:16-58, 124-142, 189-202](), [.gitignore:4-6]()

---

# Page: Plugins and Distribution

# Plugins and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This page documents the Claude Code plugin system, which enables packaging and distributing reusable bundles of commands, agents, skills, hooks, and MCP servers. Plugins provide a standardized way to share complex Claude Code configurations across projects and teams.

For information about the individual components that plugins bundle, see [Commands (3.1)](./3.1), [Agents and Subagents (3.2)](./3.2), [Skills (3.3)](./3.3), [Hooks System (7.1)](./7.1), and [MCP Servers (7.2)](./7.2).

---

## Plugin Architecture

Plugins are distributable packages that bundle multiple Claude Code extension mechanisms into a single installable unit. A plugin can contain any combination of the following components:

| Component | Location in Plugin | Purpose |
|-----------|-------------------|---------|
| **Commands** | `.claude/commands/*.md` | User-invocable workflow orchestrators [best-practice/claude-commands.md:21-25]() |
| **Agents** | `.claude/agents/*.md` | Autonomous actors with isolated contexts [best-practice/claude-subagents.md:21-24]() |
| **Skills** | `.claude/skills/*/SKILL.md` | Reusable knowledge units and capabilities [best-practice/claude-skills.md:21-26]() |
| **Hooks** | `.claude/hooks/*.js` | Event-driven scripts for lifecycle events [best-practice/claude-subagents.md:30]() |
| **MCP Servers** | `.mcp.json` | External tool and API integrations [changelog/best-practice/concepts/changelog.md:31]() |

**Plugin Component Integration**

Title: Plugin Component Integration
```mermaid
graph TB
    subgraph PluginPackage["Plugin Package"]
        Commands[".claude/commands/*.md"]
        Agents[".claude/agents/*.md"]
        Skills[".claude/skills/*/SKILL.md"]
        Hooks[".claude/hooks/"]
        MCPConfig[".mcp.json"]
    end
    
    subgraph Installation["User Installation"]
        PluginCmd["/plugin install"]
        LocalProject[".claude/ directory"]
    end
    
    subgraph Distribution["Distribution Channels"]
        Marketplace["Official Marketplace code.claude.com"]
        GitHub["GitHub Repository"]
        LocalFile["Local Directory"]
    end
    
    Marketplace --> PluginCmd
    GitHub --> PluginCmd
    LocalFile --> PluginCmd
    
    PluginCmd --> Commands
    PluginCmd --> Agents
    PluginCmd --> Skills
    PluginCmd --> Hooks
    PluginCmd --> MCPConfig
    
    Commands --> LocalProject
    Agents --> LocalProject
    Skills --> LocalProject
    Hooks --> LocalProject
    MCPConfig --> LocalProject
```

Sources: [best-practice/claude-commands.md:21-33](), [best-practice/claude-subagents.md:21-31](), [best-practice/claude-skills.md:21-34](), [changelog/best-practice/concepts/changelog.md:31-41]()

---

## Plugin Management Commands

Claude Code provides built-in commands for plugin lifecycle management. These are categorized under the "Extensions" tag [best-practice/claude-commands.md:112-121]().

| Command | Description | Availability |
|---------|-------------|--------------|
| `/plugin` | Manage Claude Code plugins — install, list, update, remove [best-practice/claude-commands.md:115]() | v2.1.74+ |
| `/reload-plugins` | Reload installed plugins without restarting the CLI [best-practice/claude-commands.md:118]() | v2.1.63+ |
| `/skills` | List available skills across all installed plugins [best-practice/claude-commands.md:119]() | v2.1.74+ |
| `/hooks` | Manage hook configurations for tool events [best-practice/claude-commands.md:114]() | v2.1.74+ |

**Plugin Management Flow**

Title: CLI Plugin Lifecycle
```mermaid
graph LR
    User["User"]
    
    User -->|"/plugin install"| Install["Install Plugin"]
    User -->|"/plugin list"| List["List Installed"]
    User -->|"/plugin update"| Update["Update Plugin"]
    User -->|"/plugin remove"| Remove["Remove Plugin"]
    User -->|"/reload-plugins"| Reload["Reload Without Restart"]
    
    Install --> DotClaude[".claude/ directory"]
    Update --> DotClaude
    Reload --> Runtime["CLI Runtime"]
    Remove --> Cleanup["Remove Files"]
    List --> Display["Show Installed Plugins"]
```

Sources: [best-practice/claude-commands.md:112-121](), [changelog/best-practice/claude-commands/changelog.md:24-27]()

---

## Plugin Structure and Discovery

A plugin follows the standard `.claude/` directory structure. When a plugin is installed, Claude Code scans these directories to register the included entities into the active session.

**Entity Mapping: Files to Code Space**

Title: Plugin Entity Discovery
```mermaid
graph TD
    subgraph Filesystem["Filesystem Space"]
        CmdFile["/commands/refactor.md"]
        AgentFile["/agents/reviewer.md"]
        SkillFile["/skills/simplify/SKILL.md"]
        HookFile["/hooks/pre-tool.js"]
    end

    subgraph CodeEntities["Claude Code Entity Space"]
        SlashCmd["SlashCommand Registry"]
        AgentType["AgentType Registry"]
        SkillReg["Skill Registry"]
        HookReg["HookRegistry"]
    end

    CmdFile -- "frontmatter.name" --> SlashCmd
    AgentFile -- "frontmatter.name" --> AgentType
    SkillFile -- "frontmatter.name" --> SkillReg
    HookFile -- "exports.handler" --> HookReg
```

Sources: [best-practice/claude-commands.md:21](), [best-practice/claude-subagents.md:21](), [best-practice/claude-skills.md:21]()

---

## Distribution Channels

Plugins can be distributed through three primary channels:

### 1. Official Marketplace
The official Claude Code marketplace hosts curated plugins. Users can discover them via the `/plugin` command [best-practice/claude-commands.md:115](). Access can be restricted using settings such as `blockedMarketplaces` and `pluginTrustMessage` [best-practice/claude-settings.md:86]().

### 2. Community Repositories and Skill Collections
Plugins and skills are frequently hosted in GitHub repositories. Notable collections include:

| Repository | Stats | Key Components |
|------------|-------|----------------|
| **anthropics/skills** | 138k stars | 17 core skills [changelog/skill-collections/changelog.md:97]() |
| **ECC (Everything Claude Code)** | 101k stars | 28 agents, 60 commands, 125 skills [changelog/development-workflows/changelog.md:82-83]() |
| **Superpowers** | 107k stars | 5 agents, 14 core skills [changelog/development-workflows/changelog.md:81]() |
| **mattpocock/skills** | 97k stars | 24 active skills [changelog/skill-collections/changelog.md:96]() |
| **gstack** | 41k stars | 27 skills [changelog/development-workflows/changelog.md:84-85]() |
| **Get Shit Done** | 38k stars | 18 agents, 52 commands [changelog/development-workflows/changelog.md:67-68]() |

### 3. Local Installation
For development, plugins can be installed from local directories using the `/plugin` command.

**Plugin Source Resolution**

Title: Plugin Installation Logic
```mermaid
graph TB
    PluginInstall["/plugin install &lt;source&gt;"]
    
    PluginInstall --> CheckSource{"Source Type?"}
    
    CheckSource -->|"marketplace name"| Marketplace["Fetch from code.claude.com"]
    CheckSource -->|"github:user/repo"| GitHub["Clone from GitHub"]
    CheckSource -->|"file path"| Local["Copy from local directory"]
    
    Marketplace --> Validate["Validate .claude/ Structure"]
    GitHub --> Validate
    Local --> Validate
    
    Validate --> Copy["Copy to project .claude/"]
    Copy --> Register["Register Components"]
```

Sources: [best-practice/claude-commands.md:115](), [best-practice/claude-skills.md:53](), [changelog/skill-collections/changelog.md:96-100](), [changelog/development-workflows/changelog.md:81-85]()

---

## Creating Custom Plugins

To create a custom plugin, developers must follow the frontmatter requirements for each component type to ensure proper discovery and execution.

### Frontmatter Configuration
Components within a plugin use frontmatter to define their behavior:

- **Commands**: Use `name`, `description`, `allowed-tools`, and `effort` [best-practice/claude-commands.md:21-31]().
- **Skills**: Use `name`, `description`, `when_to_use`, `paths`, and `shell` for auto-activation [best-practice/claude-skills.md:21-35]().
- **Agents**: Use `name`, `description`, `tools`, `model`, `memory`, and `initialPrompt` [best-practice/claude-subagents.md:21-35]().

### Example: Ralph Wiggum Loop Plugin
The **Ralph Wiggum Loop** plugin is a notable example of a long-running autonomous development plugin that utilizes the `/loop` command and associated skills.

| Component | Role |
|-----------|------|
| **Command** | `/loop` entry point [best-practice/claude-commands.md:105]() |
| **Skill** | `loop` logic for recurring intervals (up to 3 days) [best-practice/claude-skills.md:46]() |
| **Agent** | Autonomous executor (`general-purpose`) [best-practice/claude-subagents.md:44]() |

Sources: [best-practice/claude-subagents.md:17-36](), [best-practice/claude-skills.md:17-47](), [best-practice/claude-commands.md:17-35](), [best-practice/claude-commands.md:105]()

---

# Page: Codex CLI Integration

# Codex CLI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/config.toml](.codex/config.toml)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/HOOKS-README.md](.codex/hooks/HOOKS-README.md)
- [.codex/hooks/config/hooks-config.json](.codex/hooks/config/hooks-config.json)
- [.codex/hooks/logs/.gitkeep](.codex/hooks/logs/.gitkeep)
- [.codex/hooks/scripts/hooks.py](.codex/hooks/scripts/hooks.py)
- [.codex/hooks/sounds/PermissionRequest/PermissionRequest.mp3](.codex/hooks/sounds/PermissionRequest/PermissionRequest.mp3)
- [.codex/hooks/sounds/PermissionRequest/PermissionRequest.wav](.codex/hooks/sounds/PermissionRequest/PermissionRequest.wav)
- [.codex/hooks/sounds/PostCompact/PostCompact.mp3](.codex/hooks/sounds/PostCompact/PostCompact.mp3)
- [.codex/hooks/sounds/PostCompact/PostCompact.wav](.codex/hooks/sounds/PostCompact/PostCompact.wav)
- [.codex/hooks/sounds/PreCompact/PreCompact.mp3](.codex/hooks/sounds/PreCompact/PreCompact.mp3)
- [.codex/hooks/sounds/PreCompact/PreCompact.wav](.codex/hooks/sounds/PreCompact/PreCompact.wav)
- [.codex/hooks/sounds/SessionStart/SessionStart.mp3](.codex/hooks/sounds/SessionStart/SessionStart.mp3)
- [.codex/hooks/sounds/SessionStart/SessionStart.wav](.codex/hooks/sounds/SessionStart/SessionStart.wav)
- [.codex/hooks/sounds/Stop/Stop.mp3](.codex/hooks/sounds/Stop/Stop.mp3)
- [.codex/hooks/sounds/Stop/Stop.wav](.codex/hooks/sounds/Stop/Stop.wav)
- [development-workflows/cross-model-workflow/assets/cross-model-workflow.png](development-workflows/cross-model-workflow/assets/cross-model-workflow.png)
- [development-workflows/cross-model-workflow/cross-model-workflow.md](development-workflows/cross-model-workflow/cross-model-workflow.md)
- [reports/assets/llm-degradation-2.png](reports/assets/llm-degradation-2.png)
- [reports/assets/llm-degradation.png](reports/assets/llm-degradation.png)

</details>



The Codex CLI integration provides a secondary, verification-heavy model layer that complements Claude Code's implementation-focused workflow. While Claude Code (Anthropic) is utilized for autonomous implementation and complex orchestration, Codex CLI (OpenAI/GPT-based) serves as a "QA Auditor" and "Context Verifier." This integration is managed through a dedicated `.codex/` directory structure and a specialized hook system.

## 1. The .codex/ Directory Structure

The `.codex/` directory acts as the central configuration and asset hub for Codex CLI, paralleling the `.claude/` directory used by Claude Code.

| Directory/File | Purpose |
|:---|:---|
| `config.toml` | Primary configuration file for Codex CLI settings and features [[.codex/config.toml:1-3]](). |
| `hooks.json` | Registration of lifecycle events like `SessionStart`, `PreToolUse`, and `Stop` [[.codex/hooks.json:1-101]](). |
| `hooks/scripts/` | Contains `hooks.py`, the main execution engine for all Codex events [[.codex/hooks/scripts/hooks.py:1-18]](). |
| `hooks/config/` | Stores `hooks-config.json` (team defaults) and `hooks-config.local.json` (personal overrides) [[.codex/hooks/HOOKS-README.md:174-181]](). |
| `hooks/sounds/` | Audio assets (WAV/MP3) played during specific lifecycle events [[.codex/hooks/scripts/hooks.py:35-44]](). |
| `hooks/logs/` | JSON Lines formatted logs of hook executions [[.codex/hooks/HOOKS-README.md:172-172]](). |

**Sources:** [[.codex/hooks/HOOKS-README.md:1-181]](), [[.codex/hooks.json:1-101]](), [[.codex/config.toml:1-3]](), [[.codex/hooks/scripts/hooks.py:1-115]]()

## 2. Hook System Comparison

Codex CLI utilizes a specialized hook architecture featuring 8 primary events compared to Claude Code's 22+ events. It focuses on session lifecycle, tool usage, and context management.

### Codex CLI Events (8 Total)
1.  **`SessionStart`**: Runs once at startup. Used for context injection and audio feedback [[.codex/hooks/HOOKS-README.md:10-10]](). Requires Codex CLI v0.114.0+ [[.codex/hooks/HOOKS-README.md:7-7]]().
2.  **`PreToolUse`**: Triggered before a tool executes [[.codex/hooks/HOOKS-README.md:11-11]](). Requires Codex CLI v0.117.0+ [[.codex/hooks/HOOKS-README.md:8-8]]().
3.  **`PermissionRequest`**: Runs when Codex requests approval for sensitive operations [[.codex/hooks/HOOKS-README.md:12-12]](). Requires Codex CLI v0.122.0+ [[.codex/hooks/HOOKS-README.md:9-9]]().
4.  **`PostToolUse`**: Triggered after a tool completes [[.codex/hooks/HOOKS-README.md:13-13]](). Requires Codex CLI v0.117.0+ [[.codex/hooks/HOOKS-README.md:10-10]]().
5.  **`Stop`**: Triggered when the CLI session is terminated [[.codex/hooks/HOOKS-README.md:14-14]](). Requires Codex CLI v0.114.0+ [[.codex/hooks/HOOKS-README.md:11-11]]().
6.  **`UserPromptSubmit`**: Triggered when the user submits a prompt [[.codex/hooks/HOOKS-README.md:15-15]](). Requires Codex CLI v0.116.0+ [[.codex/hooks/HOOKS-README.md:12-12]]().
7.  **`PreCompact`**: Triggered before context compaction [[.codex/hooks/HOOKS-README.md:16-16]](). Requires Codex CLI v0.130.0+ [[.codex/hooks/HOOKS-README.md:13-13]]().
8.  **`PostCompact`**: Triggered after context compaction [[.codex/hooks/HOOKS-README.md:17-17]](). Requires Codex CLI v0.130.0+ [[.codex/hooks/HOOKS-README.md:14-14]]().

### Data Flow Architecture
The integration bridges the "Natural Language Space" (User Instructions) to the "Code Entity Space" (System State) through `stdout` injection during the `SessionStart` event.

**Codex Hook Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Model["GPT-5.4 / Codex Model"]
    end

    subgraph "Code Entity Space"
        CLI["Codex CLI Engine"]
        ConfigJSON["hooks.json"]
        ConfigTOML["config.toml"]
        Script["hooks.py"]
        Audio["Audio Player (afplay/paplay/winsound)"]
    end

    CLI -->|Read| ConfigTOML
    CLI -->|Trigger --hook| Script
    Script -->|Read| ConfigJSON
    Script -->|Invoke| Audio
    Script -->|Output Context to stdout| CLI
    CLI -->|Inject Context| Model
    Model -->|Response| User
```
**Sources:** [[.codex/hooks/HOOKS-README.md:19-31]](), [[.codex/hooks.json:1-101]](), [[.codex/hooks/scripts/hooks.py:60-98]]()

## 3. Configuration Formats

### config.toml
The configuration file manages global behavior such as `sandbox_mode` and `approval_policy` [[.codex/config.toml:1-2]]().

```toml
sandbox_mode = "danger-full-access"
approval_policy = "never"
```
*Source: [[.codex/config.toml:1-3]]()*

### hooks.json
Session lifecycle and tool hooks are registered in a JSON format that supports matchers and status messages. The `SessionStart` hook specifically targets the `startup` matcher [[.codex/hooks.json:3-15]]().

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "^startup$",
        "hooks": [
          {
            "type": "command",
            "command": "python3 .codex/hooks/scripts/hooks.py --hook SessionStart",
            "timeout": 10,
            "statusMessage": "Loading project context"
          }
        ]
      }
    ]
  }
}
```
*Source: [[.codex/hooks.json:1-101]]()*

## 4. SessionStart Context Injection

A critical feature of the Codex integration is the ability to inject dynamic system state into the model's context window at startup. The `SessionStart` hook in `hooks.py` gathers environment data and writes it to `stdout`, which the Codex CLI then feeds directly into the model's context window [[.codex/hooks/HOOKS-README.md:33-40]]().

**Injected Entities:**
*   **Temporal Context**: Current date and time [[.codex/hooks/HOOKS-README.md:36-36]]().
*   **VCS State**: Current Git branch and working tree status (clean vs. uncommitted changes) [[.codex/hooks/HOOKS-README.md:37-38]]().
*   **Filesystem State**: Absolute path of the working directory [[.codex/hooks/HOOKS-README.md:39-39]]().

**Sources:** [[.codex/hooks/HOOKS-README.md:33-40]](), [[.codex/hooks/scripts/hooks.py:35-44]]()

## 5. Cross-Model Workflow

The integration enables a high-reliability development cycle by alternating between Claude Code and Codex CLI. This "Two-Key" verification system ensures that Claude's implementations are reviewed by a different model architecture (GPT-based).

**Workflow Implementation Diagram**
```mermaid
sequenceDiagram
    participant U as User
    participant CC as "Claude Code (Opus 4.6)"
    participant CX as "Codex CLI (GPT-5.4)"
    participant FS as "plans/ (Filesystem)"

    Note over U, FS: STEP 1: PLAN (Claude Code)
    U->>CC: Open in plan mode
    CC->>U: AskUserQuestion (Interview)
    CC->>FS: Create plans/feature-name.md
    
    Note over U, FS: STEP 2: QA REVIEW (Codex CLI)
    U->>CX: Review plan against codebase
    CX->>FS: Insert "Codex Finding" & Phase 2.5
    
    Note over U, FS: STEP 3: IMPLEMENT (Claude Code)
    U->>CC: Execute phase-by-phase implementation
    CC->>FS: Update Codebase & Run Test Gates
    
    Note over U, FS: STEP 4: VERIFY (Codex CLI)
    U->>CX: Verify implementation against original plan
    CX-->>U: Final Validation Report
```

### Key Workflow Rules
*   **Non-Destructive Review**: Codex CLI is instructed to add "Codex Finding" headings and intermediate phases (e.g., "Phase 2.5") rather than rewriting Claude's original phases [[development-workflows/cross-model-workflow/cross-model-workflow.md:25-28]]().
*   **Model Specialization**: Claude Code handles the autonomous implementation [[development-workflows/cross-model-workflow/cross-model-workflow.md:34-38]](), while Codex CLI provides the "outside-in" verification of the plan and the final code [[development-workflows/cross-model-workflow/cross-model-workflow.md:42-46]]().

**Sources:** [[development-workflows/cross-model-workflow/cross-model-workflow.md:1-49]](), [[.codex/hooks/HOOKS-README.md:6-17]]()

---

# Page: CLI and Interfaces

# CLI and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [best-practice/claude-cli-startup-flags.md](best-practice/claude-cli-startup-flags.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



Claude Code provides three primary interfaces for interacting with the system, designed to bridge natural language intent with technical execution.

| Interface | Access Method | Best For |
|-----------|---------------|----------|
| **CLI** | `claude` terminal command | Interactive development, local iteration, and shell-integrated workflows. [best-practice/claude-cli-startup-flags.md:191-191]() |
| **Browser** | claude.ai/code | Team collaboration, remote access, and long-running task monitoring. [best-practice/claude-cli-startup-flags.md:47-47]() |
| **Agent SDK** | `@anthropic-ai/agent-sdk` | Automation, CI/CD, and custom programmatic integrations. [best-practice/claude-cli-startup-flags.md:80-80]() |

This page documents the **command-line interface** architecture, invocation patterns, and interactive features. For detailed reference:
- [CLI Startup Flags](#8.1) — Catalog all startup flags (`--model`, `--permission-mode`, `--print`, `--settings`, etc.) and subcommands (`claude agents`, `claude doctor`, `claude mcp`).
- [Built-in Slash Commands](#8.2) — Reference all 80+ built-in commands organized by category (Auth, Config, Context, Debug, Export, Extensions, Memory, Model, Project, Remote, Session).
- [Power-ups](#8.3) — Document the `/powerup` interactive lesson system (introduced v2.1.90) covering 10 built-in lessons including file references, modes, and MCP.
- [Usage and Rate Limits](#8.4) — Explain subscription plans (Pro, Max 5x, Max 20x), extra usage billing, `/usage` and `/cost` commands, fast mode billing, and the 5-hour rolling window.

**Sources:** [best-practice/claude-cli-startup-flags.md:5-33](), [best-practice/claude-commands.md:39-41](), [best-practice/claude-skills.md:39-53]()

---

## CLI Invocation Modes

The `claude` command supports several primary invocation modes to suit different development contexts:

| Invocation | Mode | Use Case |
|------------|------|----------|
| `claude` | **Interactive REPL** | Standard development sessions with multi-turn conversations and tool usage. [best-practice/claude-cli-startup-flags.md:191-191]() |
| `claude "message"` | **Interactive with prompt** | Start a session and immediately submit an initial task or question. [best-practice/claude-cli-startup-flags.md:192-192]() |
| `claude --print "message"` | **Headless (SDK mode)** | Single-shot execution for automation pipelines, printing results to stdout. [best-practice/claude-cli-startup-flags.md:80-80]() |

**Common Startup Flags:**
- `--continue` (`-c`) — Continue the most recent conversation in the current directory. [best-practice/claude-cli-startup-flags.md:41-41]()
- `--model <NAME>` — Set model with alias (`sonnet`, `opus`, `haiku`) or full model ID. [best-practice/claude-cli-startup-flags.md:56-56]()
- `--permission-mode <MODE>` — Begin in specified mode: `default`, `plan`, `acceptEdits`, `auto`, `dontAsk`, or `bypassPermissions`. [best-practice/claude-subagents.md:26-26]()
- `--worktree` (`-w`) — Start Claude in an isolated git worktree for safe experimentation. [best-practice/claude-cli-startup-flags.md:125-125]()
- `--agent <NAME>` — Specify a specialized agent for the session (e.g., `Explore`, `Plan`). [best-practice/claude-cli-startup-flags.md:104-104]()

**Sources:** [best-practice/claude-cli-startup-flags.md:41-192](), [best-practice/claude-subagents.md:25-26]()

---

## CLI Architecture

The CLI serves as the orchestration layer that maps user intent to the "Code Entity Space" of tools, files, and agents.

**Diagram: CLI Request Flow (Natural Language to Code Entity Space)**

```mermaid
graph TB
    User["User Intent (Natural Language)"]
    
    subgraph CLI["claude Command Architecture"]
        Entry["CLI Entry Point"]
        FlagParser["Flag Parser<br/>--model, --agent, --settings"]
        SettingsLoader["Settings Loader<br/>settings.json"]
        ContextBuilder["Context Builder"]
    end
    
    subgraph CodeEntities["Code Entity Space"]
        CLAUDEmd["CLAUDE.md<br/>Project Context"]
        Rules["Rules<br/>.claude/rules/*.md"]
        Skills["Skills Registry<br/>.claude/skills/"]
        Subagents["Agent Registry<br/>general-purpose, Explore, Plan"]
    end
    
    subgraph Runtime["Runtime Execution"]
        Engine["Claude Engine<br/>sonnet/opus/haiku"]
        Tools["Tool Registry<br/>Read, Write, Edit, Bash"]
        Perms["Permission System<br/>permissionMode"]
    end
    
    User -->|"claude 'fix bug'"| Entry
    Entry --> FlagParser
    FlagParser --> SettingsLoader
    
    SettingsLoader --> ContextBuilder
    CLAUDEmd --> ContextBuilder
    Rules --> ContextBuilder
    Skills --> ContextBuilder
    Subagents --> ContextBuilder
    
    ContextBuilder --> Engine
    Engine --> Tools
    Engine --> Perms
    
    Tools -.->|"Modifies"| CodeEntities
```

**Sources:** [best-practice/claude-cli-startup-flags.md:104-116](), [best-practice/claude-subagents.md:17-49](), [best-practice/claude-skills.md:17-35](), [changelog/best-practice/concepts/changelog.md:22-24]()

---

## Session Management

Sessions are persisted locally in `~/.claude/sessions/` to allow for continuity, branching, and remote synchronization.

**Diagram: CLI Session Lifecycle**

```mermaid
graph LR
    New["New Session<br/>claude"]
    SessionFile["Session JSON<br/>~/.claude/sessions/"]
    Running["Active Session<br/>/effort, /model"]
    Saved["Persisted State<br/>Exit or /branch"]
    
    Resume["Resume<br/>--resume / --continue"]
    
    Remote["Remote Session<br/>--remote"]
    Cloud["claude.ai/code"]
    Teleport["Teleport<br/>--teleport"]
    
    New --> SessionFile
    SessionFile --> Running
    Running --> Saved
    
    Saved --> Resume
    Resume --> Running
    
    Running --> Remote
    Remote --> Cloud
    Cloud --> Teleport
    Teleport --> SessionFile
```

**Key Session Operations:**
- **Resumption**: Using `--continue` or `--resume` to pick up where a previous session left off. [best-practice/claude-cli-startup-flags.md:41-42]()
- **Branching**: The `/branch` (alias `/fork`) command creates a new session ID from the current state to experiment without polluting the main history. [best-practice/claude-commands.md:53-53](), [best-practice/claude-commands.md:92-92]()
- **Remote Sync**: `--remote` pushes the session to the web, while `--teleport` pulls a web session back to the local terminal. [best-practice/claude-cli-startup-flags.md:47-48]()

**Sources:** [best-practice/claude-cli-startup-flags.md:41-48](), [best-practice/claude-commands.md:53-54](), [best-practice/claude-commands.md:92-92]()

---

## Interactive Slash Commands and Power-ups

Within the interactive REPL, users can invoke 80+ built-in slash commands to control the session, manage context, and configure the environment.

| Category | Description |
|----------|-------------|
| **Auth** | Login, logout, and plan upgrades (`/login`, `/upgrade`). [best-practice/claude-commands.md:43-47]() |
| **Config** | UI and permission settings (`/config`, `/permissions`, `/theme`, `/voice`). [best-practice/claude-commands.md:48-62]() |
| **Context** | Token usage and context visualization (`/context`, `/usage`, `/insights`). [best-practice/claude-commands.md:63-65]() |
| **Debug** | Diagnostics and background task management (`/doctor`, `/tasks`). [best-practice/claude-commands.md:66-70]() |
| **Extensions**| Plugin and MCP management (`/mcp`, `/plugin`, `/skills`). [best-practice/claude-commands.md:72-76]() |
| **Memory** | Managing project-specific knowledge and auto-memory (`/memory`). [best-practice/claude-commands.md:77-78]() |
| **Model** | Controlling LLM parameters (`/effort`, `/fast`, `/plan`). [best-practice/claude-commands.md:79-86]() |
| **Session** | Navigation and session state control (`/clear`, `/branch`, `/rewind`). [best-practice/claude-commands.md:90-98]() |

**Power-ups:**
Introduced in v2.1.90, the `/powerup` command launches an interactive lesson system. It covers essential workflows such as background tasks, effective use of CLAUDE.md, and Model Context Protocol (MCP) integration. [best-practice/claude-commands.md:68-68](), [changelog/best-practice/claude-subagents/changelog.md:134-140]()

For complete command reference, see [Built-in Slash Commands](#8.2) and [Power-ups](#8.3).

**Sources:** [best-practice/claude-commands.md:41-98](), [changelog/best-practice/claude-subagents/changelog.md:134-140]()

---

## Usage and Rate Limits

Claude Code tracks usage through several mechanisms to ensure performance and manage costs.

| Feature | Description |
|---------|-------------|
| **Subscription Plans** | Pro and Max plans provide varying tiers of high-priority message limits. |
| **Rolling Window** | Usage limits typically operate on a 5-hour rolling window. |
| **Extra Usage** | Optional pay-as-you-go billing allows users to continue working past subscription limits. [best-practice/claude-commands.md:23-23](), [best-practice/claude-commands.md:65-65]() |
| **Fast Mode** | A high-speed execution mode configured via `/fast` or settings. [best-practice/claude-commands.md:81-81]() |
| **Monitoring** | Use `/usage` (or `/cost`) to see current plan status and token statistics. [best-practice/claude-commands.md:63-65]() |

For details on billing and monitoring, see [Usage and Rate Limits](#8.4).

**Sources:** [best-practice/claude-commands.md:63-65](), [best-practice/claude-commands.md:81-81]()

---

# Page: CLI Startup Flags

# CLI Startup Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-cli-startup-flags.md](best-practice/claude-cli-startup-flags.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



This page documents command-line flags and environment variables that control Claude Code's behavior at startup. These flags take highest precedence in the configuration hierarchy and can override settings from all other sources.

**Scope:** This page covers flags passed to the `claude` binary at invocation time (e.g., `claude --model opus --print "query"`), top-level subcommands (e.g., `claude doctor`), and startup-only environment variables that cannot be configured through `settings.json`. For runtime slash commands executed within an active session, see [Built-in Slash Commands](8.2). For settings configurable through `settings.json`, see [Settings Hierarchy](4.1).

**Relationship to Configuration System:** CLI flags occupy Priority Level 2 in the configuration hierarchy, overriding all file-based settings including project local, project shared, and user global configurations. They cannot override Priority Level 1 **Managed settings** enforced by organization administrators via MDM, Registry, or server-side policy [best-practice/claude-settings.md:32-51]().

---

## Configuration Hierarchy Position

CLI startup flags represent the highest user-controllable priority in Claude Code's configuration system, executing before any session state is established.

Title: "Configuration Precedence and Startup Logic"
```mermaid
graph TB
    subgraph "Configuration Precedence (High to Low)"
        ManagedPolicy["managed-settings.json<br/>(Org Policy - Enforced)"]
        CLIFlags["--flags<br/>(CLI Arguments)"]
        ProjectLocal[".claude/settings.local.json<br/>(Personal Project)"]
        ProjectShared[".claude/settings.json<br/>(Team Shared)"]
        UserGlobal["~/.claude/settings.json<br/>(Global Defaults)"]
    end
    
    subgraph "Startup Phase"
        Binary["claude binary"]
        ArgParser["Argument Parser"]
        ConfigLoader["Configuration Loader"]
        SessionInit["Session Initialization"]
    end
    
    Binary --> ArgParser
    ArgParser --> CLIFlags
    CLIFlags --> ConfigLoader
    ProjectLocal --> ConfigLoader
    ProjectShared --> ConfigLoader
    UserGlobal --> ConfigLoader
    ConfigLoader --> SessionInit
    ManagedPolicy -.enforces.-> SessionInit
    
    CLIFlags -.overrides.-> ProjectLocal
    CLIFlags -.overrides.-> ProjectShared
    CLIFlags -.overrides.-> UserGlobal
    ManagedPolicy -.cannot be overridden.-> CLIFlags
```
**Sources:** [best-practice/claude-settings.md:32-43](), [best-practice/claude-cli-startup-flags.md:168-172]()

---

## Startup Process Flow

CLI flags control the initialization sequence, determining which components load and how they configure themselves.

Title: "CLI Invocation to Session Initialization"
```mermaid
graph LR
    subgraph "Invocation Types"
        Interactive["claude<br/>Interactive REPL"]
        Query["claude 'query'<br/>REPL with Prompt"]
        Print["claude --print<br/>Headless Mode"]
        Subcommand["claude doctor<br/>Subcommand"]
    end
    
    subgraph "Flag Processing"
        SessionFlags["--continue<br/>--resume<br/>--session-id"]
        ModelFlags["--model<br/>--fallback-model<br/>--betas"]
        PermFlags["--allowedTools<br/>--disallowedTools<br/>--permission-mode"]
        OutputFlags["--print<br/>--output-format<br/>--json-schema"]
        AgentFlags["--agent<br/>--agents"]
        MCPFlags["--mcp-config<br/>--strict-mcp-config"]
    end
    
    subgraph "Initialization"
        SessionLoad["Session Persistence<br/>Load or Create"]
        ModelSelect["Model Selection<br/>API Configuration"]
        PermSetup["Permission System<br/>Rule Compilation"]
        MCPInit["MCP Server<br/>Startup"]
        HookExec["Hooks Execution<br/>SessionStart Event"]
    end
    
    Interactive --> SessionFlags
    Query --> SessionFlags
    Print --> OutputFlags
    Subcommand --> ModelFlags
    
    SessionFlags --> SessionLoad
    ModelFlags --> ModelSelect
    PermFlags --> PermSetup
    MCPFlags --> MCPInit
    SessionLoad --> HookExec
    ModelSelect --> HookExec
    PermSetup --> HookExec
    MCPInit --> HookExec
```
**Sources:** [best-practice/claude-cli-startup-flags.md:36-201]()

---

## Session Management Flags

These flags control session persistence, resume behavior, and session lifecycle.

| Flag | Short | Type | Description |
|------|-------|------|-------------|
| `--continue` | `-c` | boolean | Resume most recent conversation in current directory [best-practice/claude-cli-startup-flags.md:41]() |
| `--resume` | `-r` | string/boolean | Resume session by ID/name or show interactive picker [best-practice/claude-cli-startup-flags.md:42]() |
| `--from-pr` | | string | Resume sessions linked to GitHub PR (number or URL) [best-practice/claude-cli-startup-flags.md:43]() |
| `--fork-session` | | boolean | Create new session ID when resuming (branching) [best-practice/claude-cli-startup-flags.md:44]() |
| `--session-id` | | string | Use specific UUID session identifier [best-practice/claude-cli-startup-flags.md:45]() |
| `--no-session-persistence` | | boolean | Disable persistence (print mode only) [best-practice/claude-cli-startup-flags.md:46]() |
| `--remote` | | boolean | Create web session on claude.ai [best-practice/claude-cli-startup-flags.md:47]() |
| `--teleport` | | boolean | Resume web session in local terminal [best-practice/claude-cli-startup-flags.md:48]() |

Title: "Session Loading and Forking Logic"
```mermaid
graph TB
    Start["claude invocation"]
    CheckContinue{"--continue<br/>flag?"}
    CheckResume{"--resume<br/>flag?"}
    CheckSessionID{"--session-id<br/>flag?"}
    CheckPersist{"--no-session-<br/>persistence?"}
    
    LoadRecent["Load most recent<br/>session in cwd"]
    LoadSpecific["Load specified<br/>session by ID/name"]
    UseCustomID["Use provided<br/>UUID session"]
    CreateNew["Create new<br/>session"]
    NoSave["Create ephemeral<br/>session (no save)"]
    
    CheckFork{"--fork-session?"}
    CreateBranch["Create new UUID<br/>fork from loaded"]
    UseSameID["Use loaded<br/>session ID"]
    
    Start --> CheckContinue
    CheckContinue -->|yes| LoadRecent
    CheckContinue -->|no| CheckResume
    CheckResume -->|yes| LoadSpecific
    CheckResume -->|no| CheckSessionID
    CheckSessionID -->|yes| UseCustomID
    CheckSessionID -->|no| CheckPersist
    CheckPersist -->|yes| NoSave
    CheckPersist -->|no| CreateNew
    
    LoadRecent --> CheckFork
    LoadSpecific --> CheckFork
    CheckFork -->|yes| CreateBranch
    CheckFork -->|no| UseSameID
```
**Sources:** [best-practice/claude-cli-startup-flags.md:39-48]()

---

## Model Configuration Flags

These flags override model selection and API configuration at startup.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--model` | string | `"default"` | Model alias (`sonnet`, `opus`, `haiku`) or full ID [best-practice/claude-cli-startup-flags.md:56]() |
| `--fallback-model` | string | - | Auto-fallback when default overloaded (print mode) [best-practice/claude-cli-startup-flags.md:57]() |
| `--betas` | string | - | Comma-separated beta headers (API key users only) [best-practice/claude-cli-startup-flags.md:58]() |

**Note on Sonnet 4.6:** Claude Code supports Sonnet 4.6 and uses "Medium" as the default effort level for Max/Team subscribers [changelog/best-practice/claude-settings/changelog.md:19]() [best-practice/claude-settings.md:120-125]().

---

## Permissions and Security Flags

These flags control the permission system, tool access, and security boundaries at startup.

| Flag | Type | Description |
|------|------|-------------|
| `--dangerously-skip-permissions` | boolean | Bypass ALL permission prompts (dangerous) [best-practice/claude-cli-startup-flags.md:66]() |
| `--allow-dangerously-skip-permissions` | boolean | Enable bypass mode as option without activating [best-practice/claude-cli-startup-flags.md:67]() |
| `--permission-mode` | string | Start in mode: `default`, `plan`, `acceptEdits`, `bypassPermissions` [best-practice/claude-cli-startup-flags.md:68]() |
| `--allowedTools` | string | Tools executing without prompts (permission rule syntax) [best-practice/claude-cli-startup-flags.md:69]() |
| `--disallowedTools` | string | Tools removed from model context entirely [best-practice/claude-cli-startup-flags.md:70]() |
| `--tools` | string | Restrict built-in tools (use `""` to disable all) [best-practice/claude-cli-startup-flags.md:71]() |

Title: "Permission Rule Compilation from CLI"
```mermaid
graph TB
    subgraph "Tool Permission Patterns"
        Bash["Bash(npm run *)<br/>Bash(git * main)"]
        Read["Read(.env)<br/>Read(./secrets/**)"]
        Edit["Edit(src/**)<br/>Edit(*.ts)"]
        MCP["MCP(github:*)<br/>mcp__server__tool"]
        Agent["Agent(researcher)<br/>Agent(*)"]
    end
    
    subgraph "Flag Examples"
        AllowedFlag["--allowedTools<br/>'Edit(*),Write(*),Bash(npm run *)'"]
        DisallowedFlag["--disallowedTools<br/>'Read(.env),Bash(curl *)'"]
    end
    
    subgraph "Runtime Effect"
        AllowedList["Compiled Allowed List:<br/>Auto-approve patterns"]
        DeniedList["Compiled Denied List:<br/>Block patterns"]
        ModelContext["Model Context:<br/>Visible tools"]
    end
    
    Bash --> AllowedFlag
    Read --> DisallowedFlag
    AllowedFlag --> AllowedList
    DisallowedFlag --> DeniedList
    DeniedList --> ModelContext
    AllowedList --> ModelContext
```
**Sources:** [best-practice/claude-cli-startup-flags.md:66-72](), [changelog/best-practice/claude-settings/changelog.md:22]()

---

## Output and Format Flags

These flags control output mode, format, and streaming behavior.

| Flag | Type | Description |
|------|------|-------------|
| `--print` | boolean | Print response without interactive mode (headless/SDK) [best-practice/claude-cli-startup-flags.md:80]() |
| `--output-format` | string | Format: `text`, `json`, `stream-json` [best-practice/claude-cli-startup-flags.md:81]() |
| `--json-schema` | string | Get validated JSON matching schema (print mode only) [best-practice/claude-cli-startup-flags.md:83]() |
| `--verbose` | boolean | Enable verbose logging with full turn-by-turn output [best-practice/claude-cli-startup-flags.md:85]() |

Title: "Output Mode Selection Logic"
```mermaid
graph TB
    Start["claude invocation"]
    PrintFlag{"--print<br/>flag?"}
    
    Interactive["Interactive REPL<br/>Terminal UI"]
    Headless["Headless Mode<br/>SDK-style output"]
    
    OutputFormat{"--output-format"}
    Text["text format<br/>Human-readable"]
    JSON["json format<br/>Structured final"]
    StreamJSON["stream-json<br/>Event stream"]
    
    SchemaFlag{"--json-schema<br/>provided?"}
    ValidatedJSON["Validated JSON<br/>Schema conformance"]
    
    Start --> PrintFlag
    PrintFlag -->|no| Interactive
    PrintFlag -->|yes| Headless
    Headless --> OutputFormat
    OutputFormat -->|text| Text
    OutputFormat -->|json| JSON
    OutputFormat -->|stream-json| StreamJSON
    JSON --> SchemaFlag
    SchemaFlag -->|yes| ValidatedJSON
    SchemaFlag -->|no| JSON
```
**Sources:** [best-practice/claude-cli-startup-flags.md:80-85]()

---

## Agent and Subagent Flags

These flags configure agent behavior and team display modes.

| Flag | Type | Description |
|------|------|-------------|
| `--agent` | string | Specify agent name for the current session [best-practice/claude-cli-startup-flags.md:104]() |
| `--agents` | string | Define custom subagents dynamically via JSON [best-practice/claude-cli-startup-flags.md:105]() |
| `--teammate-mode` | string | Set agent team display: `auto`, `in-process`, `tmux` [best-practice/claude-cli-startup-flags.md:106]() |

**Teammate Mode:** In `"auto"` mode, Claude Code automatically uses split panes if running in `tmux` or `iTerm2`, otherwise falling back to sequential in-process execution [best-practice/claude-cli-startup-flags.md:106](). This mode controls how multiple subagents are visualized during execution [changelog/best-practice/claude-settings/changelog.md:37]().

---

## Subcommands

Claude Code provides top-level subcommands for management tasks.

| Subcommand | Description |
|------------|-------------|
| `claude agents` | List configured agents [best-practice/claude-cli-startup-flags.md:193]() |
| `claude auth` | Manage authentication (login, logout, status, etc.) [best-practice/claude-cli-startup-flags.md:194]() |
| `claude doctor` | Run diagnostics and check configuration issues [best-practice/claude-cli-startup-flags.md:195]() |
| `claude mcp` | Configure MCP servers (`add`, `remove`, `list`, etc.) [best-practice/claude-cli-startup-flags.md:197]() |
| `claude plugin` | Manage plugins (list, install, uninstall) [best-practice/claude-cli-startup-flags.md:198]() |
| `claude update` | Update to latest version [best-practice/claude-cli-startup-flags.md:201]() |

Title: "Subcommand Routing Architecture"
```mermaid
graph TB
    Binary["claude binary"]
    
    subgraph "Handlers"
        DiagnosticRunner["doctor: diagnostics.run()"]
        MCPManager["mcp: mcp.configure()"]
        AuthManager["auth: auth.login()"]
        AgentLister["agents: agents.list()"]
        PluginManager["plugin: plugins.manage()"]
    end
    
    Binary --> Doctor["claude doctor"]
    Binary --> MCP["claude mcp"]
    Binary --> Auth["claude auth"]
    Binary --> Agents["claude agents"]
    Binary --> Plugin["claude plugin"]
    
    Doctor --> DiagnosticRunner
    MCP --> MCPManager
    Auth --> AuthManager
    Agents --> AgentLister
    Plugin --> PluginManager
```
**Sources:** [best-practice/claude-cli-startup-flags.md:189-201]()

---

## Environment Variables

Startup-only environment variables control low-level engine behavior. These are typically set in the shell before launching the CLI.

| Variable | Description |
|----------|-------------|
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` | Enable experimental agent teams (set to `1`) [best-practice/claude-cli-startup-flags.md:205]() |
| `CLAUDE_CODE_USE_POWERSHELL_TOOL` | Use PowerShell as primary shell on Windows [best-practice/claude-settings.md:81]() |
| `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS` | Disable built-in git context in system prompt [best-practice/claude-settings.md:82]() |
| `CLAUDE_CODE_MAX_OUTPUT_TOKENS` | Override default output token limit [best-practice/claude-cli-startup-flags.md:213]() |
| `CLAUDE_CONFIG_DIR` | Custom directory for global settings and sessions [best-practice/claude-cli-startup-flags.md:215]() |
| `DISABLE_AUTOUPDATER` | Disable auto-updates [best-practice/claude-cli-startup-flags.md:208]() |

**Sources:** [best-practice/claude-cli-startup-flags.md:203-221](), [best-practice/claude-settings.md:80-85](), [changelog/best-practice/claude-settings/changelog.md:39]()

---

# Page: Built-in Slash Commands

# Built-in Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This page provides a comprehensive reference for all 60 built-in slash commands available in Claude Code's interactive REPL. These commands are typed at the `>` prompt during an active session to control behavior, manage context, configure settings, and invoke workflows.

Built-in commands are implemented in the core Claude Code CLI and are always available regardless of project configuration. Custom commands defined in `.claude/commands/` and user-invocable skills from `.claude/skills/` also appear in the slash command menu but are covered in pages 3.1 and 3.3.

For CLI startup flags used when launching Claude Code from the terminal, see page 8.1.

**Sources:** [best-practice/claude-commands.md:1-25]()

## Complete Command Reference

Claude Code includes 60 built-in slash commands organized into 11 functional categories.

### Auth (5)

| Command | Description |
|---------|-------------|
| `/login` | Sign in to your Anthropic account [best-practice/claude-commands.md:43]() |
| `/logout` | Sign out from your Anthropic account [best-practice/claude-commands.md:44]() |
| `/setup-bedrock` | Configure Amazon Bedrock authentication (visible when `CLAUDE_CODE_USE_BEDROCK=1`) [best-practice/claude-commands.md:45]() |
| `/setup-vertex` | Configure Google Vertex AI authentication (visible when `CLAUDE_CODE_USE_VERTEX=1`) [best-practice/claude-commands.md:46]() |
| `/upgrade` | Open the upgrade page to switch to a higher plan tier [best-practice/claude-commands.md:47]() |

**Sources:** [best-practice/claude-commands.md:43-47](), [changelog/best-practice/claude-commands/changelog.md:28-28]()

### Config (15)

| Command | Description |
|---------|-------------|
| `/color [color\|default]` | Set the prompt bar color for the current session [best-practice/claude-commands.md:48]() |
| `/config` | Open the Settings interface. Alias: `/settings` [best-practice/claude-commands.md:49]() |
| `/focus` | Toggle focus view (shows only last prompt, tool summary, and response) [best-practice/claude-commands.md:50]() |
| `/keybindings` | Open or create your keybindings configuration file [best-practice/claude-commands.md:51]() |
| `/permissions` | Manage tool permission rules. Alias: `/allowed-tools` [best-practice/claude-commands.md:52]() |
| `/privacy-settings` | View and update your privacy settings (Pro/Max only) [best-practice/claude-commands.md:53]() |
| `/radio` | Open Claude FM lo-fi radio in your browser [best-practice/claude-commands.md:54]() |
| `/sandbox` | Toggle sandbox mode on supported platforms [best-practice/claude-commands.md:55]() |
| `/scroll-speed` | Adjust mouse wheel scroll speed interactively [best-practice/claude-commands.md:56]() |
| `/statusline` | Configure Claude Code's status line UI [best-practice/claude-commands.md:57]() |
| `/stickers` | Order physical Claude Code stickers [best-practice/claude-commands.md:58]() |
| `/terminal-setup` | Configure terminal keybindings for shortcuts [best-practice/claude-commands.md:59]() |
| `/theme` | Change the color theme (includes light, dark, and daltonized variants) [best-practice/claude-commands.md:60]() |
| `/tui [default\|fullscreen]` | Set terminal UI renderer and relaunch session [best-practice/claude-commands.md:61]() |
| `/voice [hold\|tap\|off]` | Toggle push-to-talk voice dictation [best-practice/claude-commands.md:62]() |

**Common Usage:**
- Use `/permissions` with wildcard syntax (`Bash(npm run *)`, `Edit(/docs/**)`) instead of `bypassPermissions` [best-practice/claude-commands.md:52]().
- Use `/sandbox` to enforce filesystem and network isolation [best-practice/claude-commands.md:55]().
- Use `/color` to visually distinguish between different project sessions or branches [best-practice/claude-commands.md:48]().
- **v2.1.126 Update:** Changes made via `/config` now persist to `~/.claude/settings.json` instead of being memory-only [best-practice/claude-settings.md:55-56]().

**Sources:** [best-practice/claude-commands.md:48-62](), [changelog/best-practice/claude-commands/changelog.md:41-42](), [changelog/best-practice/claude-commands/changelog.md:68-70](), [best-practice/claude-settings.md:55-56]()

### Context (7)

| Command | Description |
|---------|-------------|
| `/context` | Visualize current context usage as a colored grid [best-practice/claude-commands.md:63]() |
| `/cost` | Show token usage statistics. Alias for `/usage` [best-practice/claude-commands.md:64]() |
| `/extra-usage` | Configure extra usage for when rate limits are hit [best-practice/claude-commands.md:65]() |
| `/insights` | Generate a report analyzing sessions and project areas [best-practice/claude-commands.md:66]() |
| `/stats` | Visualize daily usage and session history. Alias for `/usage` [best-practice/claude-commands.md:67]() |
| `/status` | Open the Settings interface (Status tab) [best-practice/claude-commands.md:68]() |
| `/usage` | Show plan usage limits and rate limit status [best-practice/claude-commands.md:69]() |

**Common Usage:**
- Use `/context` to monitor token usage and prevent the "agent dumb zone" [best-practice/claude-commands.md:63]().
- Use `/usage` to check the 5-hour rolling window limits [best-practice/claude-commands.md:69]().
- Use `/extra-usage` to enable pay-as-you-go billing for high-intensity tasks [best-practice/claude-commands.md:65]().

**Sources:** [best-practice/claude-commands.md:63-69](), [changelog/best-practice/claude-commands/changelog.md:25-25]()

### Debug (6)

| Command | Description |
|---------|-------------|
| `/doctor` | Diagnose and verify installation and settings [best-practice/claude-commands.md:70]() |
| `/feedback [report]` | Submit feedback or report a bug. Alias: `/bug` [best-practice/claude-commands.md:71]() |
| `/help` | Show help and available commands [best-practice/claude-commands.md:72]() |
| `/powerup` | Interactive lessons teaching Claude Code features [best-practice/claude-commands.md:73]() |
| `/release-notes` | View the changelog in an interactive picker [best-practice/claude-commands.md:74]() |
| `/tasks` | List and manage background tasks. Alias: `/bashes` [best-practice/claude-commands.md:75]() |

**Sources:** [best-practice/claude-commands.md:70-75]()

### Export (2)

| Command | Description |
|---------|-------------|
| `/copy [N]` | Copy assistant response to clipboard with code block picker [best-practice/claude-commands.md:76]() |
| `/export [filename]` | Export the current conversation to a file or clipboard [best-practice/claude-commands.md:77]() |

**Sources:** [best-practice/claude-commands.md:76-77](), [changelog/best-practice/claude-commands/changelog.md:71-71]()

### Extensions (8)

| Command | Description |
|---------|-------------|
| `/agents` | Manage custom subagents (view, create, edit, delete) [best-practice/claude-commands.md:78]() |
| `/chrome` | Manage Claude in Chrome browser integration [best-practice/claude-commands.md:79]() |
| `/hooks` | Manage hook configurations for tool events [best-practice/claude-commands.md:80]() |
| `/ide` | Connect to IDE integration [best-practice/claude-commands.md:81]() |
| `/mcp` | Manage Model Context Protocol (MCP) server connections [best-practice/claude-commands.md:82]() |
| `/plugin` | Manage Claude Code plugins [best-practice/claude-commands.md:83]() |
| `/reload-plugins` | Reload installed plugins without restarting [best-practice/claude-commands.md:84]() |
| `/skills` | List available skills [best-practice/claude-commands.md:85]() |

**Sources:** [best-practice/claude-commands.md:78-85](), [changelog/best-practice/claude-commands/changelog.md:24-27]()

### Memory (1)

| Command | Description |
|---------|-------------|
| `/memory` | Edit CLAUDE.md files, manage auto-memory, and view entries [best-practice/claude-commands.md:86]() |

**Sources:** [best-practice/claude-commands.md:86-86]()

### Model (5)

| Command | Description |
|---------|-------------|
| `/effort [level]` | Set model effort level (`low`, `medium`, `high`, `max`) [best-practice/claude-commands.md:87]() |
| `/fast` | Toggle fast mode (uses Claude Opus 4.6 for faster output) [best-practice/claude-commands.md:88]() |
| `/model` | Switch the active model (haiku, sonnet, opus) [best-practice/claude-commands.md:89]() |
| `/plan` | Enter read-only planning mode [best-practice/claude-commands.md:90]() |
| `/schedule` | Manage cloud routines and scheduled tasks [best-practice/claude-commands.md:91]() |

**Sources:** [best-practice/claude-commands.md:87-91](), [changelog/best-practice/claude-commands/changelog.md:42-42]()

### Project (6)

| Command | Description |
|---------|-------------|
| `/add-dir` | Add additional working directories to the session [best-practice/claude-commands.md:92]() |
| `/diff` | Open an interactive diff viewer for uncommitted changes [best-practice/claude-commands.md:93]() |
| `/init` | Initialize a new project with a CLAUDE.md guide [best-practice/claude-commands.md:94]() |
| `/pr-comments` | Review or reply to pull-request comments [best-practice/claude-commands.md:95]() |
| `/review` | Deprecated, replaced by `code-review` marketplace plugin [best-practice/claude-commands.md:96]() |
| `/security-review` | Run a focused security review on current changes [best-practice/claude-commands.md:97]() |

**Sources:** [best-practice/claude-commands.md:92-97](), [changelog/best-practice/claude-commands/changelog.md:32-32]()

### Remote (4)

| Command | Description |
|---------|-------------|
| `/desktop` | Continue session in the Desktop app. Alias: `/app` [best-practice/claude-commands.md:98]() |
| `/install-github-app` | Install the GitHub app for PR workflows [best-practice/claude-commands.md:99]() |
| `/install-slack-app` | Install the Slack app for sharing [best-practice/claude-commands.md:100]() |
| `/mobile` | Show QR code for the mobile app. Alias: `/ios`, `/android` [best-practice/claude-commands.md:101]() |

**Sources:** [best-practice/claude-commands.md:98-101](), [changelog/best-practice/claude-commands/changelog.md:44-44]()

### Session (8)

| Command | Description |
|---------|-------------|
| `/btw <question>` | Ask a side question without adding to conversation history [best-practice/claude-commands.md:102]() |
| `/clear` | Clear conversation history. Alias: `/reset`, `/new` [best-practice/claude-commands.md:103]() |
| `/compact [prompt]` | Compress conversation to free up context window [best-practice/claude-commands.md:104]() |
| `/exit` | Exit the REPL. Alias: `/quit` [best-practice/claude-commands.md:105]() |
| `/branch` | Fork conversation into a new session. Alias: `/fork` [best-practice/claude-commands.md:106]() |
| `/rename <name>` | Rename the current session [best-practice/claude-commands.md:107]() |
| `/resume [session]` | Resume a previous conversation. Alias: `/continue` [best-practice/claude-commands.md:108]() |
| `/rewind` | Rewind conversation/code to an earlier point. Alias: `/checkpoint` [best-practice/claude-commands.md:109]() |

**Sources:** [best-practice/claude-commands.md:102-109](), [changelog/best-practice/claude-commands/changelog.md:23-23](), [changelog/best-practice/claude-commands/changelog.md:69-69]()

## Input Modes and Special Prefixes

The Claude Code REPL uses prefix characters to route input before it reaches the model.

| Prefix | Mode | Description | Example |
|--------|------|-------------|---------|
| `/` | Command | Triggers autocomplete for built-in/custom commands and skills [best-practice/claude-commands.md:111]() | `/compact` |
| `!` | Bash | Runs shell commands directly via the `Bash` tool [best-practice/claude-commands.md:112]() | `!npm test` |
| `@` | File | Triggers file path autocomplete for context [best-practice/claude-commands.md:113]() | `@CLAUDE.md` |

**Sources:** [best-practice/claude-commands.md:111-113]()

## Implementation and Data Flow

Built-in commands are handled by the core REPL loop. When a slash command is detected, it bypasses standard LLM reasoning to execute local logic or specialized subagents.

### Command Resolution Logic

This diagram maps user input to the internal resolution hierarchy.

**Command Resolution Hierarchy**
```mermaid
graph TD
    "Input[\"User types /cmd\"]" --> "Parser[\"Command Parser\"]"
    "Parser" --> "BuiltInCheck{\"Is Built-in?\"}"
    "BuiltInCheck" -- "Yes" --> "InternalHandler[\"Execute CLI Internal Logic\"]"
    "BuiltInCheck" -- "No" --> "CustomCmdCheck{\"Is .claude/commands/*.md?\"}"
    "CustomCmdCheck" -- "Yes" --> "LoadCmd[\"Load Command Context\"]"
    "CustomCmdCheck" -- "No" --> "SkillCheck{\"Is .claude/skills/*/SKILL.md?\"}"
    "SkillCheck" -- "Yes" --> "UserInvocable{\"user-invocable: true?\"}"
    "UserInvocable" -- "Yes" --> "LoadSkill[\"Load Skill Context\"]"
    "UserInvocable" -- "No" --> "NotFound[\"Command Not Found\"]"
    "SkillCheck" -- "No" --> "NotFound"
    "LoadCmd" --> "SpawnAgent[\"Spawn general-purpose Subagent\"]"
    "LoadSkill" --> "SpawnAgent"
    "InternalHandler" --> "UpdateUI[\"Update REPL State\"]"
    "SpawnAgent" --> "UpdateUI"
```
**Sources:** [best-practice/claude-commands.md:19-35](), [best-practice/claude-skills.md:19-35]()

### Subagent Command Spawning

Certain commands (and skills with `context: fork` set in frontmatter) run in isolated subagent contexts.

**Subagent Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant REPL as "REPL Session"
    participant Agent as "Subagent (general-purpose)"
    participant Tools as "Tool Executor"

    User->>REPL: /simplify (Skill)
    REPL->>REPL: Check context: fork [best-practice/claude-skills.md:31]
    REPL->>Agent: Create Subagent Context
    Note over Agent: Inherits tools unless disallowedTools set [best-practice/claude-subagents.md:23]
    REPL->>Agent: Inject Skill content into prompt
    Agent->>Tools: Read/Edit files
    Tools-->>Agent: Results
    Agent-->>REPL: Task Complete
    REPL->>User: Display summary/diff
```
**Sources:** [best-practice/claude-skills.md:31-32](), [best-practice/claude-subagents.md:44-44](), [best-practice/claude-subagents.md:23-24]()

## Frontmatter Configuration

Custom commands and skills use frontmatter to define behavior. While built-in commands are hardcoded, they share the same execution patterns as these fields.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Identifier used for the `/slash-command` [best-practice/claude-commands.md:21]() |
| `description` | string | Shown in autocomplete and used for auto-discovery [best-practice/claude-commands.md:22]() |
| `when_to_use` | string | Context for Claude to invoke the skill [best-practice/claude-commands.md:23]() |
| `arguments` | list | Named positional arguments for `$name` substitution [best-practice/claude-commands.md:25]() |
| `model` | string | Model override for the command (e.g., `haiku`) [best-practice/claude-commands.md:30]() |
| `effort` | string | Effort level override (`low`, `medium`, `high`, `max`) [best-practice/claude-commands.md:31]() |
| `context` | string | Set to `fork` to run in an isolated subagent [best-practice/claude-commands.md:32]() |
| `agent` | string | Subagent type if `context: fork` (default: `general-purpose`) [best-practice/claude-commands.md:33]() |
| `paths` | list | Glob patterns for auto-activation (Skills only) [best-practice/claude-skills.md:34]() |
| `shell` | string | Shell selection (`bash` or `powershell`) [best-practice/claude-commands.md:34]() |

**Sources:** [best-practice/claude-commands.md:19-35](), [best-practice/claude-skills.md:19-35](), [changelog/best-practice/claude-commands/changelog.md:88-89]()

---

# Page: Power-ups

# Power-ups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [best-practice/assets/claude-power-ups/dial-the-model-1.png](best-practice/assets/claude-power-ups/dial-the-model-1.png)
- [best-practice/assets/claude-power-ups/dial-the-model-2.png](best-practice/assets/claude-power-ups/dial-the-model-2.png)
- [best-practice/assets/claude-power-ups/dial-the-model-3.png](best-practice/assets/claude-power-ups/dial-the-model-3.png)
- [best-practice/assets/claude-power-ups/powerup-menu.png](best-practice/assets/claude-power-ups/powerup-menu.png)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-power-ups.md](best-practice/claude-power-ups.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



The `/powerup` command is an interactive lesson system introduced in Claude Code v2.1.90 [best-practice/claude-power-ups.md:5-5](). It provides a guided onboarding experience through ten built-in lessons designed to teach users advanced features and workflows that are frequently overlooked during standard CLI usage [best-practice/claude-power-ups.md:5-5]().

## System Overview

The Power-up system functions as a progressive disclosure mechanism, using animated terminal demos to illustrate complex behaviors like model dialing, subagent orchestration, and background task management [best-practice/claude-power-ups.md:5-5](), [best-practice/claude-power-ups.md:48-52]().

### Interactive Lesson Catalog

The system includes 10 core lessons available via the interactive `/powerup` menu [best-practice/claude-power-ups.md:25-42]():

| # | Power-up | Technical Focus | Associated Commands/Tools |
|---|----------|-----------------|---------------------------|
| 1 | Talk to your codebase | Contextual file referencing | `@` file picker, line references [best-practice/claude-power-ups.md:33-33]() |
| 2 | Steer with modes | Intent-based execution | `shift+tab`, plan, auto [best-practice/claude-power-ups.md:34-34]() |
| 3 | Undo anything | State restoration | `/rewind`, `Esc-Esc` [best-practice/claude-power-ups.md:35-35]() |
| 4 | Run in the background | Parallel execution | tasks, `/tasks` [best-practice/claude-power-ups.md:36-36]() |
| 5 | Teach Claude your rules | Persistent instruction sets | `CLAUDE.md`, `/memory` [best-practice/claude-power-ups.md:37-37]() |
| 6 | Extend with tools | Protocol-based extensions | MCP, `/mcp` [best-practice/claude-power-ups.md:38-38]() |
| 7 | Automate your workflow | Lifecycle event handling | skills, hooks [best-practice/claude-power-ups.md:39-39]() |
| 8 | Multiply yourself | Recursive agent spawning | subagents, `/agents` [best-practice/claude-power-ups.md:40-40]() |
| 9 | Code from anywhere | Remote session management | `/remote-control`, `/teleport` [best-practice/claude-power-ups.md:41-41]() |
| 10 | Dial the model | Performance/Cost optimization | `/model`, `/effort` [best-practice/claude-power-ups.md:42-42]() |

Sources: [best-practice/claude-power-ups.md:31-42]()

## Implementation Logic

The Power-up system is implemented as a specialized command handler that triggers a menu-driven UI [best-practice/claude-power-ups.md:18-21]().

### User Interaction Flow

Title: Power-up Lesson Execution Flow
```mermaid
graph TD
    "User"["User Input"] -- "/powerup" --> "CmdHandler"["CommandHandler"]
    "CmdHandler" --> "Menu"["Power-up Menu UI"]
    "Menu" -- "Selection (1-10)" --> "LessonEngine"["Lesson Engine"]
    "LessonEngine" --> "Demo"["Animated Terminal Demo"]
    "Demo" --> "ToolSim"["Tool Simulation"]
    "ToolSim" --> "Explanation"["Natural Language Guidance"]
    "Explanation" --> "StateUpdate"["Session State Update"]
```
Sources: [best-practice/claude-power-ups.md:18-21](), [best-practice/claude-power-ups.md:48-60]()

### Technical Detail: Model Dialing
The "Dial the model" power-up (Lesson 10) demonstrates the transition between standard reasoning and high-effort reasoning [best-practice/claude-power-ups.md:48-52](). It specifically teaches the use of `/effort` to toggle "Thinking" modes where the model generates internal hypotheses before providing a final answer [best-practice/claude-power-ups.md:55-60](). This maps directly to the `effort` field in subagent frontmatter which supports `low`, `medium`, `high`, `xhigh`, and `max` levels [best-practice/claude-subagents.md:33-33]().

Title: Model Dialing State Transitions
```mermaid
graph LR
    subgraph "Code Entity Space"
        "EFFORT"["/effort command"]
        "MODEL"["/model command"]
        "CONFIG"["settings.json: modelOverrides"]
        "AGENT_FRONT"["Agent Frontmatter: effort"]
    end

    subgraph "Natural Language Space"
        "THINK"["'Thinking deeply'"]
        "HYPO"["'Showing hypotheses'"]
        "HIGH"["'Effort: High'"]
    end

    "EFFORT" --> "HIGH"
    "AGENT_FRONT" --> "HIGH"
    "HIGH" --> "THINK"
    "THINK" --> "HYPO"
    "MODEL" --> "CONFIG"
```
Sources: [best-practice/claude-power-ups.md:46-60](), [best-practice/claude-commands.md:42-42](), [best-practice/claude-subagents.md:33-33]()

## Visual Reference and UI Mapping

The menu provides a centralized entry point for all lessons, mapping visual cues to CLI commands [best-practice/claude-power-ups.md:27-29]().

Title: Power-up Menu and CLI Command Mapping
```mermaid
graph TD
    subgraph "UI Component Space"
        "MENU_IMG"["powerup-menu.png"]
        "DIAL_1"["dial-the-model-1.png"]
        "DIAL_2"["dial-the-model-2.png"]
        "DIAL_3"["dial-the-model-3.png"]
    end

    subgraph "Functional Command Space"
        "POWERUP"["/powerup command"]
        "REWIND"["/rewind command"]
        "TASKS"["/tasks command"]
        "AGENTS"["/agents command"]
        "EFFORT_CMD"["/effort command"]
        "MEMORY_CMD"["/memory command"]
    end

    "POWERUP" --> "MENU_IMG"
    "MENU_IMG" --> "DIAL_1"
    "DIAL_1" --> "DIAL_2"
    "DIAL_2" --> "DIAL_3"
    "DIAL_3" --> "EFFORT_CMD"
    
    "MENU_IMG" -. "Lesson 3" .-> "REWIND"
    "MENU_IMG" -. "Lesson 4" .-> "TASKS"
    "MENU_IMG" -. "Lesson 5" .-> "MEMORY_CMD"
    "MENU_IMG" -. "Lesson 8" .-> "AGENTS"
```
Sources: [best-practice/claude-power-ups.md:27-29](), [best-practice/claude-power-ups.md:50-60](), [best-practice/assets/claude-power-ups/powerup-menu.png:1-1](), [best-practice/assets/claude-power-ups/dial-the-model-1.png:1-1]()

## Integration with Core Systems

The power-ups are not isolated tutorials but interact directly with the underlying Claude Code primitives:

*   **Subagents**: Lesson 8 ("Multiply yourself") introduces the recursive agent spawning system, explaining how subagents are managed via the `/agents` command [best-practice/claude-power-ups.md:40-40](). The `tools` field in agent frontmatter supports the `Agent(agent_type)` syntax to restrict spawnable subagents [best-practice/claude-subagents.md:23-23]().
*   **Skills and Hooks**: Lesson 7 ("Automate your workflow") demonstrates how to extend Claude with reusable logic via skills and lifecycle hooks [best-practice/claude-power-ups.md:39-39](). Skills can be preloaded into agent context via the `skills` frontmatter field [best-practice/claude-subagents.md:28-28]().
*   **Memory Management**: Lesson 5 ("Teach Claude your rules") focuses on the `CLAUDE.md` hierarchy and the `/memory` command for persistent context [best-practice/claude-power-ups.md:37-37](). The `/memory` command allows users to edit memory files and toggle auto-memory [best-practice/claude-commands.md:56-56]().
*   **Remote Control**: Lesson 9 ("Code from anywhere") covers the `/remote-control` (alias `/rc`) and `/teleport` commands used to bridge local sessions with remote interfaces on claude.ai [best-practice/claude-power-ups.md:41-41](), [best-practice/claude-commands.md:59-59]().
*   **Model Configuration**: Lesson 10 ("Dial the model") teaches the use of the `/effort` command [best-practice/claude-commands.md:42-42]() and the `effort` frontmatter field in agents [best-practice/claude-subagents.md:33-33]() to control reasoning depth.

Sources: [best-practice/claude-power-ups.md:31-42](), [best-practice/claude-subagents.md:23-33](), [best-practice/claude-commands.md:42-59]()

---

# Page: Usage and Rate Limits

# Usage and Rate Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This document covers Claude Code's subscription tiers, rate limiting model, usage monitoring commands, and billing mechanisms. It explains how to track consumption, configure overflow billing with extra usage, and understand the 5-hour rolling window rate limit system.

---

## Subscription Plans and Tiers

Claude Code operates on subscription-based plans with different usage multipliers. Each plan has rate limits that reset on a rolling 5-hour window.

| Plan | Usage Multiplier | Available Commands | Billing Model |
|------|------------------|-------------------|---------------|
| **Pro** | 1x baseline | `/usage`, `/extra-usage`, `/upgrade` | Subscription + optional extra usage |
| **Max 5x** | 5x baseline | `/usage`, `/extra-usage` | Subscription + optional extra usage |
| **Max 20x** | 20x baseline | `/usage`, `/extra-usage` | Subscription + optional extra usage |
| **API Key** | Pay-per-token | `/cost`, `/stats` | API token billing only |

**Sources:** [best-practice/claude-commands.md:43-47](), [best-practice/claude-commands.md:62-63](), [changelog/best-practice/concepts/changelog.md:23-23]()

---

## Rate Limiting Model

Claude Code enforces rate limits using a **5-hour rolling window**. When you hit your plan's limit, requests are blocked unless extra usage is configured.

### Rate Limit Resolution Flow

The following diagram illustrates how the system decides whether to process a request via subscription quota or extra usage.

Title: Rate Limit Decision Logic
```mermaid
graph LR
    "UserRequest"["User Request"]
    "CheckWindow"["Check 5-hour rolling window"]
    "CheckLimit"{"Usage < plan limit?"}
    "CheckExtra"{"Extra usage enabled?"}
    "Process"["Process request (subscription)"]
    "ProcessExtra"["Process request (extra usage billing)"]
    "Block"["Block request"]
    
    "UserRequest" --> "CheckWindow"
    "CheckWindow" --> "CheckLimit"
    "CheckLimit" -->|"Yes"| "Process"
    "CheckLimit" -->|"No"| "CheckExtra"
    "CheckExtra" -->|"Yes"| "ProcessExtra"
    "CheckExtra" -->|"No"| "Block"
```

**Key characteristics:**
- **Limit reset:** Every 5 hours from first usage in the window.
- **Rolling window:** Not calendar-based, moves with usage patterns. [changelog/best-practice/concepts/changelog.md:23-23]()
- **Overflow mechanism:** Extra usage bypasses blocks with pay-as-you-go billing at standard API rates. [best-practice/claude-commands.md:63-63]()

**Sources:** [best-practice/claude-commands.md:63-63](), [changelog/best-practice/concepts/changelog.md:23-23]()

---

## Usage Monitoring Commands

Multiple built-in slash commands provide visibility into consumption and costs based on the user's authentication method and plan.

### Command Availability by User Type

Title: Usage Command Mapping
```mermaid
graph TB
    subgraph "Subscription Users (Pro, Max 5x, Max 20x)"
        "UsageCmd"["/usage"]
        "ExtraCmd"["/extra-usage"]
        "UpgradeCmd"["/upgrade"]
    end
    
    subgraph "API Key Users"
        "CostCmd"["/cost"]
        "StatsCmd"["/stats"]
    end
    
    "UsageCmd" --> "CheckPlan"["Shows plan limits, rate limit status, and remaining capacity"]
    "ExtraCmd" --> "ConfigExtra"["Configure pay-as-you-go and set spending caps"]
    "CostCmd" --> "ShowCost"["Session spending and token breakdown"]
    "UpgradeCmd" --> "OpenUpgrade"["Open page to switch to higher plan tier"]
```

**Sources:** [best-practice/claude-commands.md:47-47](), [best-practice/claude-commands.md:62-63](), [best-practice/claude-commands.md:124-124]()

### `/usage` Command

Displays current plan limits and rate limit status. Shows remaining capacity before hitting the next rate limit boundary. [best-practice/claude-commands.md:124-124]()

**Available to:** Pro, Max 5x, Max 20x subscription users.

### `/extra-usage` Command

Configures **pay-as-you-go overflow billing** to continue working when subscription rate limits are hit. Prevents blocking by automatically billing overflow tokens at standard API rates. [best-practice/claude-commands.md:63-63]()

**Configuration details:**
- **Overflow billing:** Bypasses rate limit blocks.
- **Spending Caps:** Can be configured to prevent unexpected costs.
- **Availability:** Only available for Pro and Max plan subscribers. [best-practice/claude-commands.md:53-53]()

**Sources:** [best-practice/claude-commands.md:53-53](), [best-practice/claude-commands.md:63-63]()

### `/cost` and `/stats` Commands

Shows token usage and spending for the current session. These commands are typically aliases or specialized for users paying via API keys. [best-practice/claude-commands.md:62-64]()

**Displayed metrics:**
- Total session cost (USD)
- Token usage breakdown
- Alias: `/stats` also opens the usage interface. [best-practice/claude-commands.md:64-64]()

**Sources:** [best-practice/claude-commands.md:62-64]()

---

## Fast Mode and Effort Levels

The system supports different operational modes and model behaviors that impact token consumption and billing.

### Fast Mode Billing
Fast mode allows for higher-speed interactions. It can be enabled via the `/fast` command or the `"fastMode": true` setting in `settings.json`. [README.md:52-52]() [best-practice/claude-settings.md:88-88]()

**Per-session opt-in:** Admins can enforce a per-session opt-in for fast mode via the `fastModePerSessionOptIn` setting. [best-practice/claude-settings.md:88-88]()

### Effort Levels
Users can override the model's effort level via the `/effort` command or the `effort` frontmatter field in agents and commands. This influences the depth of reasoning and token count. [best-practice/claude-commands.md:31-31](), [best-practice/claude-subagents.md:33-33]()

| Effort Level | Description |
|--------------|-------------|
| `low`        | Fast, concise responses. |
| `medium`     | Standard balance (Default for Max/Team). [changelog/best-practice/claude-settings/changelog.md:19-19]() |
| `high`       | Deep reasoning, more thorough. |
| `xhigh`      | Extended reasoning (v2.1.80+). [changelog/best-practice/claude-subagents/changelog.md:84-84]() |
| `max`        | Maximum effort (Opus 4.6 only). [best-practice/claude-subagents.md:33-33]() |

**Sources:** [best-practice/claude-subagents.md:33-33](), [best-practice/claude-commands.md:31-31](), [best-practice/claude-commands.md:42-42](), [changelog/best-practice/claude-subagents/changelog.md:84-84](), [changelog/best-practice/claude-settings/changelog.md:19-19]()

---

## CLI Budget and Turn Limits

Claude Code provides execution controls to prevent runaway costs or infinite loops, especially during autonomous operations or when running in headless mode.

| Parameter | Type | Description |
|-----------|------|-------------|
| `maxTurns` | integer | Maximum number of agentic turns before the subagent stops. [best-practice/claude-subagents.md:27-27]() |
| `-p` | flag | Headless mode flag; often requires strict turn or budget limits. [changelog/best-practice/concepts/changelog.md:29-29]() |

**Sources:** [best-practice/claude-subagents.md:27-27](), [changelog/best-practice/concepts/changelog.md:29-29]()

---

## Usage Flow Summary

The complete flow from request to billing across different account types, mapping user commands to billing logic.

Title: End-to-End Usage Flow
```mermaid
graph TB
    "RequestStart"["User request"]
    "CheckAuth"{"Authentication method?"}
    
    subgraph "Subscription Path"
        "CheckLimitSub"{"Within plan rate limit?"}
        "UseSub"["Use subscription quota"]
        "CheckExtraConf"{"Extra usage configured?"}
        "UseExtra"["Bill to extra usage at API rates"]
        "BlockSub"["Block request"]
    end
    
    subgraph "API Key Path"
        "CheckAPIKey"{"Valid API Key?"}
        "BillAPI"["Bill to API key at standard rates"]
        "BlockAPI"["Stop: invalid or no funds"]
    end
    
    "RequestStart" --> "CheckAuth"
    "CheckAuth" -->|"Subscription"| "CheckLimitSub"
    "CheckAuth" -->|"API key"| "CheckAPIKey"
    
    "CheckLimitSub" -->|"Yes"| "UseSub"
    "CheckLimitSub" -->|"No"| "CheckExtraConf"
    
    "CheckExtraConf" -->|"Yes"| "UseExtra"
    "CheckExtraConf" -->|"No"| "BlockSub"
    
    "CheckAPIKey" -->|"Yes"| "BillAPI"
    "CheckAPIKey" -->|"No"| "BlockAPI"
```

**Sources:** [best-practice/claude-commands.md:62-63](), [best-practice/claude-subagents.md:25-26]()

---

## Managed Settings and Privacy

Organizations can enforce usage policies via managed settings, and subscribers on higher tiers gain additional privacy controls.

- **Privacy Settings:** Available only for Pro and Max plan subscribers via `/privacy-settings`. [best-practice/claude-commands.md:53-53]()
- **Model Overrides:** Subagents and commands can be pinned to specific models (`haiku`, `sonnet`, `opus`) to manage performance and costs. [best-practice/claude-subagents.md:25-25](), [best-practice/claude-commands.md:30-30]()
- **Managed Usage Limits:** Admins can restrict model selection via `availableModels` in `settings.json` or `managed-settings.json`. [best-practice/claude-settings.md:87-87]()
- **Managed-only policy keys:** `parentSettingsBehavior` and `policyHelper` control how admin-deployed settings are merged or dynamically computed at startup. [best-practice/claude-settings.md:61-62]()

**Sources:** [best-practice/claude-commands.md:53-53](), [best-practice/claude-subagents.md:25-25](), [best-practice/claude-commands.md:30-30](), [best-practice/claude-settings.md:61-62](), [best-practice/claude-settings.md:87-87]()

---

# Page: Development Workflows

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/a.svg](!/tags/a.svg)
- [!/tags/c.svg](!/tags/c.svg)
- [!/tags/s.svg](!/tags/s.svg)
- [.claude/agents/development-workflows-research-agent.md](.claude/agents/development-workflows-research-agent.md)
- [.claude/commands/workflows/development-workflows.md](.claude/commands/workflows/development-workflows.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



This page documents the structured development methodologies and workflow patterns used within the `claude-code-best-practice` repository. It traces the conceptual progression from unstructured "vibe coding" to repeatable, automated agentic engineering.

This is a **PARENT** page. For deep technical details on specific workflows, refer to the child pages linked in each section.

---

## The Progression Model: Vibe to Agentic

The repository defines a journey framework that illustrates progressive adoption of Claude Code features, moving from 0% (unstructured) to 100% (full agentic engineering).

### Journey Levels and Artifacts

As a project matures, it accumulates specific configuration entities in the `.claude/` directory and project root.

| Stage | Level | Key Code Entities | Focus |
| :--- | :--- | :--- | :--- |
| **Stage 1** | Low | `/plan`, `@file`, `/compact` | Better prompting and context management |
| **Stage 2** | Medium | `CLAUDE.md`, `.claude/rules/*.md` | Persistent project memory and rules |
| **Stage 3** | High | `/model`, `/rpi:*`, Task lists | Structured workflows and phase gates |
| **Stage 4** | Pro | `.claude/skills/`, `.claude/agents/` | Domain knowledge and autonomous actors |

For a detailed walkthrough of this journey, see **[Vibe Coding to Agentic Engineering Journey](#9.1)**.

**Diagram: Intent to Code Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space (User Intent)"]
        Intent["'Build a feature'"]
        Refine["'Follow our style'"]
        Auto["'Do it autonomously'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (System Implementation)"]
        Rules[".claude/rules/"]
        Memory["CLAUDE.md"]
        Agents[".claude/agents/"]
        Skills[".claude/skills/"]
    end

    Intent -- "Stage 1: Basic" --> Memory
    Refine -- "Stage 2: Medium" --> Rules
    Auto -- "Stage 4: Pro" --> Agents
    Auto -- "Stage 4: Pro" --> Skills
```
Sources: [README.md:26-35](), [best-practice/claude-settings.md:78-79]()

---

## Core Workflow Patterns

### 1. Cross-Model Development Workflow
This workflow leverages the strengths of different models by alternating between `Claude Code` (typically using Sonnet or Opus for planning/implementation) and `Codex CLI` (for QA and verification). It utilizes a four-step cycle: **PLAN → QA REVIEW → IMPLEMENT → VERIFY**. This is supported by the `modelOverrides` setting which allows mapping Anthropic IDs to provider-specific IDs [best-practice/claude-settings.md:55-55]().

For details, see **[Cross-Model Development Workflow](#9.2)**.

Sources: [README.md:33-37](), [best-practice/claude-settings.md:78-79](), [changelog/best-practice/claude-settings/changelog.md:55-55]()

### 2. Plan Mode and Phase-Gated Development
The `/plan` command triggers a read-only exploration mode. Claude uses the `Plan` agent type to understand the codebase without making changes. Plans are often managed through the `plansDirectory` setting, which defaults to `~/.claude/plans` [changelog/best-practice/claude-settings/changelog.md:40-40](). Each phase is protected by a "test gate"—a verification step that must pass before the next phase begins.

For details, see **[Plan Mode and Phase-Gated Development](#9.3)**.

**Diagram: Plan Mode Execution Flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "Claude Code (Plan Mode)"
    participant FS as "~/.claude/plans/{feature}.md"

    U->>C: "/plan Add new feature"
    Note over C: "Interview via AskUserQuestion"
    C->>C: "Research Codebase"
    C->>FS: "Create plan file"
    FS-->>U: "Phased plan with test gates"
    U->>C: "Approve & Start Implementation"
    Note over C: "Execute Phase-by-Phase"
```
Sources: [changelog/best-practice/claude-settings/changelog.md:40-40](), [README.md:48-48]()

### 3. Scheduled Tasks and Long-Running Workflows
For tasks that exceed a single session, Claude Code provides the `/loop` command (via the `loop` skill). This allows for autonomous execution for extended periods, with state management and side-chain conversations via `/btw`. The repository includes a `development-workflows.md` command that demonstrates launching agents to perform research in parallel [.claude/commands/workflows/development-workflows.md:7-8](). These long-running tasks are subject to cleanup policies defined by `cleanupPeriodDays` [best-practice/claude-settings.md:82-82]().

For details, see **[Scheduled Tasks and Long-Running Workflows](#9.4)**.

Sources: [.claude/commands/workflows/development-workflows.md:5-8](), [README.md:28-29](), [best-practice/claude-settings.md:82-82]()

### 4. RPI (Research-Plan-Implement) Workflow
A rigorous three-phase workflow designed for complex engineering tasks. It employs a multi-agent team structure and enforces strict validation gates between the Research, Planning, and Implementation phases. The repository utilizes the `development-workflows-research-agent` to facilitate the research phase by analyzing external repositories [.claude/agents/development-workflows-research-agent.md:1-4](). This agent uses tools like `WebFetch` and `mcp__*` to gather data [.claude/agents/development-workflows-research-agent.md:6-17]().

For details, see **[RPI Workflow](#9.5)**.

Sources: [.claude/commands/workflows/development-workflows.md:100-142](), [.claude/agents/development-workflows-research-agent.md:22-26]()

---

## Workflow Orchestration
Advanced workflows in this repository often involve parallel execution and multi-agent coordination. For example, the `development-workflows.md` command orchestrates a research phase by spawning multiple `development-workflows-research-agent` subagents to audit external repositories simultaneously [.claude/commands/workflows/development-workflows.md:100-102]().

**Diagram: Parallel Research Orchestration**

```mermaid
flowchart TD
    Cmd[".claude/commands/workflows/development-workflows.md"]
    A1["subagent_type: 'development-workflows-research-agent'"]
    A2["subagent_type: 'development-workflows-research-agent'"]
    Report["README.md Table Update"]

    Cmd -- "spawn (Phase 1)" --> A1
    Cmd -- "spawn (Phase 1)" --> A2
    A1 -- "WebFetch(*) GitHub API" --> Cmd
    A2 -- "WebFetch(*) GitHub API" --> Cmd
    Cmd -- "Phase 2: Compare & Merge" --> Report
```
Sources: [.claude/commands/workflows/development-workflows.md:100-103](), [.claude/agents/development-workflows-research-agent.md:6-17]()

### Research Protocol Implementation
The research workflow follows a strict protocol defined in the agent configuration, including fetching star counts via `https://api.github.com/repos/{owner}/{repo}`, counting agents in `.claude/agents/`, and identifying unique workflow features [.claude/agents/development-workflows-research-agent.md:32-83](). The agent operates under `permissionMode: bypassPermissions` to ensure uninterrupted data collection [.claude/agents/development-workflows-research-agent.md:19-19]().

Sources: [.claude/agents/development-workflows-research-agent.md:30-113](), [.claude/agents/development-workflows-research-agent.md:19-19]()

---

# Page: Vibe Coding to Agentic Engineering Journey

# Vibe Coding to Agentic Engineering Journey

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/video-presentation-transcript/1-video-workflow.html](!/video-presentation-transcript/1-video-workflow.html)
- [!/video-presentation-transcript/1-video-workflow.md](!/video-presentation-transcript/1-video-workflow.md)
- [.claude/agents/presentation-claude-code.md](.claude/agents/presentation-claude-code.md)
- [.claude/skills/presentation/presentation-structure/SKILL.md](.claude/skills/presentation/presentation-structure/SKILL.md)
- [.claude/skills/presentation/presentation-styling/SKILL.md](.claude/skills/presentation/presentation-styling/SKILL.md)
- [.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md](.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md)
- [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html](presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html)
- [presentation/assets/concepts/context/context-window.jpeg](presentation/assets/concepts/context/context-window.jpeg)
- [presentation/assets/concepts/context/context.jpg](presentation/assets/concepts/context/context.jpg)
- [presentation/assets/concepts/context/lost-in-the-middle.png](presentation/assets/concepts/context/lost-in-the-middle.png)
- [presentation/assets/concepts/skills/skill-created.jpg](presentation/assets/concepts/skills/skill-created.jpg)
- [presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg](presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg)
- [presentation/claude-code-best-practice/index.html](presentation/claude-code-best-practice/index.html)

</details>



## Purpose and Scope

This page documents the structured progression framework for evolving from unstructured "vibe coding" (ad-hoc prompting with minimal configuration) to systematic "agentic engineering" (fully configured, reproducible AI-assisted development). The framework defines maturity levels and maps specific Claude Code techniques to each level as presented in the interactive slide decks at `presentation/claude-code-best-practice/index.html` [[presentation/claude-code-best-practice/index.html:7]()] and `presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html` [[presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini:7]()].

The journey emphasizes that the transition is **incremental and cumulative**, where each best practice builds on the previous ones to transform Claude Code from a stateless tool into a context-aware engineering system [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:15-16]()].

## Journey Framework

The framework defines discrete levels representing increasing sophistication. Each level introduces new configuration techniques and patterns to reduce entropy in the codebase.

### Maturity Levels

The presentation uses a 4-level scoring system mapped to specific slide ranges and `data-level` attributes.

| Level | Order | Color | Journey Bar Height | Description |
|-------|-------|-------|--------------------|-------------|
| **Low** | 1 | Red/orange (`hsl(0, 70%, 45%)`) | 25% | Vibe coding territory — no structure |
| **Medium** | 2 | Yellow (`hsl(40, 70%, 45%)`) | 50% | Structured workflows, some automation |
| **High** | 3 | Light green (`hsl(80, 70%, 45%)`) | 75% | Domain knowledge, skills, custom agents |
| **Pro** | 4 | Deep green (`hsl(120, 70%, 45%)`) | 100% | Full agentic engineering, multi-agent teams |

**Sources:** [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:22-27]()], [[.claude/skills/presentation/presentation-structure/SKILL.md:40-44]()]

### Journey Bar and Badge Implementation

The presentation logic manages visual feedback based on the current maturity level. The `updateLevelBadge()` function in the presentation's `<script>` block injects a `.level-badge` span onto the active section divider's `<h1>` when `data-level` changes [[presentation/claude-code-best-practice/index.html:51-51]()].

```mermaid
graph LR
    subgraph "Navigation_Logic"
        DS["data-slide"] --> G["goToSlide(n)"]
        DL["data-level"] --> UB["updateLevelBadge()"]
    end

    subgraph "Visual_Elements"
        LB[".level-badge"] --> L["LEVEL_LABELS_map"]
        SD[".section-slide_h1"] --> LB
    end

    UB --> LB
```

**Sources:** [[presentation/claude-code-best-practice/index.html:51-53]()], [[.claude/agents/presentation-claude-code.md:51-53]()], [[.claude/skills/presentation/presentation-structure/SKILL.md:89-90]()]

## Running Example: TodoApp Monorepo

The journey is illustrated using a "TodoApp" monorepo transformation to make the "vibe-coding problem" concrete. Without structure, Claude produces random endpoints; with full configuration, it follows established project patterns [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:68-71]()].

### Project Evolution

```mermaid
graph TD
    subgraph "Level:_Pro_(Agentic_Engineering)"
        ROOT["todoapp/"]
        
        subgraph "Global_Configuration"
            CL["CLAUDE.md_(Project_Root)"]
            DOTC[".claude/"]
            AG["agents/_(Subagents)"]
            SK["skills/_(Domain_Knowledge)"]
            CM["commands/_(Slash_Commands)"]
            RL["rules/_(Modular_Instructions)"]
            SJ["settings.json"]
        end
        
        subgraph "backend/_(FastAPI)"
            BCM["CLAUDE.md_(Backend)"]
            BPY["main.py"]
        end
        
        subgraph "frontend/_(Next.js)"
            FCM["CLAUDE.md_(Frontend)"]
            FTS["api.ts"]
        end
        
        ROOT --> DOTC
        ROOT --> BCM
        ROOT --> FCM
        DOTC --> AG
        DOTC --> SK
        DOTC --> CM
        DOTC --> RL
    end
```

**Sources:** [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:49-66]()], [[.claude/agents/presentation-claude-code.md:55-68]()]

## Level Progression Details

### Level 1: Low (Better Prompting)
Focuses on improving input quality without persistent configuration.
- **Techniques**: Specific file references with `@files`, using `/plan` mode for exploration, and manual `/compact` for context management [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:91-94]()].
- **Outcome**: Reduces hallucinations immediately but remains stateless; each session starts from zero [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:96]()].

### Level 2: Medium (Project Memory)
Introduces the first layer of persistent project knowledge.
- **CLAUDE.md**: The "README for Claude" establishing tech stack and conventions. Focus on keeping content under 150 lines [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:100-101]()].
- **Rules**: Path-scoped conventions in `.claude/rules/` that apply automatically to matching files [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:102]()].
- **Task Lists**: Using structured task lists to prevent scope drift and ensure completeness [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:108]()].

### Level 3: High (Domain Knowledge)
Transitions from general knowledge to specialized capabilities.
- **Skills**: Reusable knowledge units in `.claude/skills/` that load domain expertise on demand [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:14]()].
- **Subagents**: Specialized workers with isolated contexts and specific tool permissions (e.g., `allowedTools: ["Bash(*)", "WebSearch(*)"]`) [[.claude/agents/presentation-claude-code.md:4-15]()].

### Level 4: Pro (Agentic Engineering)
Claude operates as a fully orchestrated system.
- **Commands**: Orchestration templates in `.claude/commands/` that chain Agents and Skills together [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:14]()].
- **Hooks**: Automation of lifecycle events (e.g., `SessionStart`, `PreToolUse`) [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:14]()].
- **MCP Servers**: Connecting Claude to external tools and databases via the Model Context Protocol [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:14]()].

**Sources:** [[.claude/skills/presentation/vibe-to-agentic-framework/SKILL.md:89-110]()], [[.claude/agents/presentation-claude-code.md:4-15]()]

## Orchestration Example: Weather Orchestrator

The "Weather Orchestrator" example demonstrates the transition from manual execution to automated orchestration where a command coordinates an agent and a skill [[presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg:1-75]()].

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "commands/weather-orchestrator"
    participant A as "agents/weather-agent"
    participant S as "skills/weather-svg-creator"

    U->>C: Invoke command
    C->>A: Spawn agent (@agent)
    A->>A: Fetch data (web_fetch)
    A-->>C: Temperature data
    C->>S: Activate skill (activate_skill)
    S-->>C: weather.svg generated
    C-->>U: Final Output (SVG Card)
```

**Sources:** [[presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg:23-75]()], [[.claude/agents/presentation-claude-code.md:3-15]()]

## Presentation Maintenance

The presentation system is supported by specialized agents that define its structure.

- **presentation-claude-code agent**: Specialized for modifying the **canonical reusable** best-practices deck at `presentation/claude-code-best-practice/index.html` [[.claude/agents/presentation-claude-code.md:22]()]. It ensures slides are renumbered sequentially and `data-level` attributes are maintained [[.claude/agents/presentation-claude-code.md:94-97]()].
- **Styling Components**: The system uses reusable styled boxes like `.trigger-box` (neutral), `.analogy-box` (purple), `.how-to-trigger` (green), and `.warning-box` (orange) [[presentation/claude-code-best-practice/index.html:56-61]()].
- **Syntax Highlighting**: Code samples use a custom `.code-block` class with spans for `.comment`, `.key`, `.string`, and `.cmd` [[presentation/claude-code-best-practice/index.html:41-46]()].

**Sources:** [[.claude/agents/presentation-claude-code.md:1-100]()], [[presentation/claude-code-best-practice/index.html:41-68]()], [[.claude/skills/presentation/presentation-styling/SKILL.md:37-53]()]

---

# Page: Cross-Model Development Workflow

# Cross-Model Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/config.toml](.codex/config.toml)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/HOOKS-README.md](.codex/hooks/HOOKS-README.md)
- [.codex/hooks/config/hooks-config.json](.codex/hooks/config/hooks-config.json)
- [.codex/hooks/scripts/hooks.py](.codex/hooks/scripts/hooks.py)
- [.codex/hooks/sounds/PermissionRequest/PermissionRequest.mp3](.codex/hooks/sounds/PermissionRequest/PermissionRequest.mp3)
- [.codex/hooks/sounds/PermissionRequest/PermissionRequest.wav](.codex/hooks/sounds/PermissionRequest/PermissionRequest.wav)
- [.codex/hooks/sounds/PostCompact/PostCompact.mp3](.codex/hooks/sounds/PostCompact/PostCompact.mp3)
- [.codex/hooks/sounds/PostCompact/PostCompact.wav](.codex/hooks/sounds/PostCompact/PostCompact.wav)
- [.codex/hooks/sounds/PreCompact/PreCompact.mp3](.codex/hooks/sounds/PreCompact/PreCompact.mp3)
- [.codex/hooks/sounds/PreCompact/PreCompact.wav](.codex/hooks/sounds/PreCompact/PreCompact.wav)
- [changelog/cross-model-workflows/changelog.md](changelog/cross-model-workflows/changelog.md)
- [development-workflows/cross-model-workflow/assets/cross-model-workflow.png](development-workflows/cross-model-workflow/assets/cross-model-workflow.png)
- [development-workflows/cross-model-workflow/cross-model-workflow.md](development-workflows/cross-model-workflow/cross-model-workflow.md)
- [reports/assets/llm-degradation-2.png](reports/assets/llm-degradation-2.png)
- [reports/assets/llm-degradation.png](reports/assets/llm-degradation.png)

</details>



## Purpose and Scope

The Cross-Model Development Workflow is a rigorous four-step methodology that alternates between **Claude Code** (utilizing Anthropic's Claude 3.5/3.7 Sonnet or Opus) and **Codex CLI** (utilizing OpenAI's GPT-4o or GPT-5 series). This workflow is designed to minimize "vibe coding" by introducing formal planning, independent peer review, and verification gates. By switching models between planning/implementation and review/verification, the system leverages the unique architectural understanding and instruction-following strengths of different LLM families to catch hallucinations and integration gaps.

**Sources:** [development-workflows/cross-model-workflow/cross-model-workflow.md:1-5](), [development-workflows/cross-model-workflow/cross-model-workflow.md:12-13](), [development-workflows/cross-model-workflow/cross-model-workflow.md:22-23]()

---

## The Four-Step Workflow

The workflow utilizes two distinct terminal sessions to maintain clean context boundaries and prevent model bias.

### Workflow Architecture
The following diagram illustrates the data flow between "Natural Language Space" (Requirements/Plans) and "Code Entity Space" (Source files/Tests).

**Diagram: Cross-Model Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Req["User Requirements"]
        Plan["plans/{feature}.md<br/>(Initial Phases)"]
        ReviewedPlan["plans/{feature}.md<br/>(with 'Codex Finding')"]
    end

    subgraph "Code_Entity_Space"
        Codebase["Project Files<br/>(src/, lib/)"]
        Tests["Test Gates<br/>(tests/)"]
    end

    subgraph "Terminal_1: Claude_Code (Opus 4.6)"
        Step1["STEP 1: PLAN<br/>(Plan Mode)"]
        Step3["STEP 3: IMPLEMENT<br/>(Full Mode)"]
    end

    subgraph "Terminal_2: Codex_CLI (GPT-5.4)"
        Step2["STEP 2: QA REVIEW"]
        Step4["STEP 4: VERIFY"]
    end

    Req --> Step1
    Step1 --> Plan
    Plan --> Step2
    Codebase -.-> Step2
    Step2 --> ReviewedPlan
    ReviewedPlan --> Step3
    Step3 --> Codebase
    Step3 --> Tests
    Codebase --> Step4
    Tests --> Step4
    ReviewedPlan --> Step4
```

**Sources:** [development-workflows/cross-model-workflow/cross-model-workflow.md:7-49]()

---

## Step 1: PLAN (Claude Code)

### Execution Environment
*   **Command:** `claude --plan` or `/plan` inside a session.
*   **Mechanism:** Claude enters a read-only state where it cannot modify the filesystem but can use the `AskUserQuestion` tool to interview the developer [development-workflows/cross-model-workflow/cross-model-workflow.md:14-15]().
*   **Goal:** To produce a phased implementation strategy with explicit "test gates" [development-workflows/cross-model-workflow/cross-model-workflow.md:16]().

### Implementation Details
Claude analyzes the existing project structure (informed by `CLAUDE.md`) and generates a markdown file.
*   **File Path:** `plans/{feature-name}.md` [development-workflows/cross-model-workflow/cross-model-workflow.md:18]().
*   **Structure:** Must include numbered phases (e.g., Phase 1, Phase 2) and specific shell commands for verification (Test Gates).

**Sources:** [development-workflows/cross-model-workflow/cross-model-workflow.md:12-18]()

---

## Step 2: QA REVIEW (Codex CLI)

### Execution Environment
*   **Command:** `codex` (Terminal 2).
*   **Model:** GPT-5.4 [development-workflows/cross-model-workflow/cross-model-workflow.md:23]().
*   **Mechanism:** Codex reviews the plan against the actual codebase to identify missing dependencies or architectural conflicts [development-workflows/cross-model-workflow/cross-model-workflow.md:25]().

### The "Codex Finding" Pattern
Codex is instructed **never** to rewrite Claude's original phases [development-workflows/cross-model-workflow/cross-model-workflow.md:28](). Instead, it supplements the plan by:
1.  Inserting intermediate phases (e.g., **Phase 2.5**) [development-workflows/cross-model-workflow/cross-model-workflow.md:26]().
2.  Adding headings labeled `## Codex Finding` [development-workflows/cross-model-workflow/cross-model-workflow.md:27]().
3.  Identifying edge cases Claude might have missed due to its internal context management.

**Sources:** [development-workflows/cross-model-workflow/cross-model-workflow.md:22-30]()

---

## Step 3: IMPLEMENT (Claude Code)

### Execution Environment
*   **Command:** `claude` (Normal mode).
*   **Process:** The developer starts a **fresh session** to ensure the context window is focused entirely on implementation [development-workflows/cross-model-workflow/cross-model-workflow.md:36]().
*   **Flow:**
    1.  Claude reads the `plans/{feature-name}.md` (including Codex's updates).
    2.  It executes changes phase-by-phase [development-workflows/cross-model-workflow/cross-model-workflow.md:37]().
    3.  After each phase, it **must** run the specified Test Gate command [development-workflows/cross-model-workflow/cross-model-workflow.md:38]().

### Code-to-Plan Association
**Diagram: Implementation Logic**
```mermaid
graph LR
    subgraph "Plan_Entities"
        P1["Phase 1: API Setup"]
        P2["Phase 2: Logic"]
        TG["Test Gate: 'npm test'"]
    end

    subgraph "Code_Entities"
        F1["src/api.ts"]
        F2["src/logic.ts"]
        T1["tests/feature.test.ts"]
    end

    P1 -->|Implements| F1
    P2 -->|Implements| F2
    TG -->|Validates| T1
```

**Sources:** [development-workflows/cross-model-workflow/cross-model-workflow.md:34-38]()

---

## Step 4: VERIFY (Codex CLI)

### Execution Environment
*   **Command:** `codex` (Terminal 2).
*   **Goal:** Independent verification of the final state [development-workflows/cross-model-workflow/cross-model-workflow.md:45]().
*   **Process:** Codex compares the modified codebase against the original requirements and the updated plan [development-workflows/cross-model-workflow/cross-model-workflow.md:46]().

Codex looks for:
*   **Plan Adherence:** Did Claude skip any "Codex Findings"?
*   **Regression:** Did the implementation break existing patterns?
*   **Test Integrity:** Do the test gates actually cover the logic, or are they "hollow" tests?

**Sources:** [development-workflows/cross-model-workflow/cross-model-workflow.md:42-46]()

---

## Hook Integration (Codex CLI)

To facilitate this workflow, Codex CLI utilizes a specialized hook system to provide audio-visual feedback and context injection during the review/verify stages.

### Hook Configuration
The system uses `.codex/hooks.json` to register lifecycle events and `.codex/hooks/scripts/hooks.py` to execute them. Codex CLI provides **8 hooks** via the `hooks.json` configuration [.codex/hooks/HOOKS-README.md:6-17]().

| Hook Event | Trigger | Action |
| :--- | :--- | :--- |
| `SessionStart` | Starting `codex` | Injects Git branch, working tree status, and plays sound [.codex/hooks/HOOKS-README.md:10,33-40]() |
| `PreToolUse` | Before tool execution | Plays `PreToolUse` sound [.codex/hooks/HOOKS-README.md:11]() |
| `PermissionRequest` | Sensitive operation | Plays `PermissionRequest` sound [.codex/hooks/HOOKS-README.md:12]() |
| `PostToolUse` | After tool execution | Plays `PostToolUse` sound [.codex/hooks/HOOKS-README.md:13]() |
| `Stop` | Closing session | Plays `Stop` sound [.codex/hooks/HOOKS-README.md:14]() |
| `UserPromptSubmit` | User submits prompt | Plays `UserPromptSubmit` sound [.codex/hooks/HOOKS-README.md:15]() |
| `PreCompact` | Before compaction | Plays `PreCompact` sound [.codex/hooks/HOOKS-README.md:16]() |
| `PostCompact` | After compaction | Plays `PostCompact` sound [.codex/hooks/HOOKS-README.md:17]() |

### Hook Data Flow and Code Entities
This diagram bridges the hook logic to the underlying Python implementation and configuration files.

**Diagram: Codex Hook System Implementation**
```mermaid
graph TD
    CodexEngine["Codex CLI Engine"]
    HooksJson[".codex/hooks.json"]
    HooksPy[".codex/hooks/scripts/hooks.py"]
    
    subgraph "Function: play_sound"
        AudioPlayer["get_audio_player()"]
        SndMap["HOOK_SOUND_MAP"]
    end

    subgraph "Configuration_Files"
        HooksConfig[".codex/hooks/config/hooks-config.json"]
        ConfigToml[".codex/config.toml"]
    end

    CodexEngine -->|Trigger| HooksJson
    HooksJson -->|Exec --hook| HooksPy
    HooksPy -->|Calls| AudioPlayer
    HooksPy -->|Checks| HooksConfig
    HooksPy -->|Lookup| SndMap
    ConfigToml -->|Settings| CodexEngine
```

**Sources:** [.codex/hooks.json:1-101](), [.codex/hooks/HOOKS-README.md:8-17](), [.codex/hooks/scripts/hooks.py:32-56](), [.codex/config.toml:1-2](), [.codex/hooks/HOOKS-README.md:72-142]()

---

## Best Practices for Cross-Model Success

1.  **Context Boundaries:** Always start a new session when moving from Step 1 to Step 3. This prevents planning "chatter" from consuming the context window during heavy coding [development-workflows/cross-model-workflow/cross-model-workflow.md:36]().
2.  **Terminal Discipline:** Keep Terminal 1 dedicated to Claude (The "Doer") and Terminal 2 dedicated to Codex (The "Checker") [development-workflows/cross-model-workflow/cross-model-workflow.md:14,24]().
3.  **Plan Integrity:** If Step 2 (QA Review) reveals a massive architectural flaw, return to Step 1 rather than trying to fix it during implementation.
4.  **Audio Feedback:** Use the hook system in `.codex/hooks/` to stay alerted during long-running implementation or verification tasks [.codex/hooks/scripts/hooks.py:5-14]().
5.  **Local Overrides:** Use `.codex/hooks/config/hooks-config.local.json` to silence sounds or disable logging without affecting the team repository [.codex/hooks/scripts/hooks.py:161-193]().
6.  **Full Access Mode:** Ensure `sandbox_mode = "danger-full-access"` is set in `.codex/config.toml` for Codex to properly review the codebase [.codex/config.toml:1]().

**Sources:** [development-workflows/cross-model-workflow/cross-model-workflow.md:5-48](), [.codex/hooks/HOOKS-README.md:144-181](), [.codex/hooks/scripts/hooks.py:161-217](), [.codex/config.toml:1]()

---

# Page: Plan Mode and Phase-Gated Development

# Plan Mode and Phase-Gated Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This page documents the `/plan` command and read-only planning mode in Claude Code, which enables interactive requirement gathering and phase-gated implementation workflows. Plan mode allows Claude to interview you about requirements, explore the codebase in read-only mode, and produce structured implementation plans with test gates before any code is written.

---

## Plan Mode Overview

Plan mode is a read-only session mode where Claude cannot write or edit files. Instead, Claude focuses on understanding requirements through interactive questioning and producing implementation plans. This separation of planning from implementation prevents premature code changes and encourages thoughtful design.

**Plan Mode Workflow**

```mermaid
graph TB
    Start["User: /plan or /plan {feature-name}"]
    Interview["Claude uses AskUserQuestion tool<br/>Interactive requirement gathering"]
    Explore["Claude reads codebase<br/>No Write or Edit tools<br/>permissionMode: plan"]
    Design["Claude designs approach<br/>Identifies phases and dependencies"]
    Output["Output: plans/{feature-name}.md<br/>Phased plan with test gates"]
    NewSession["User starts new session<br/>to implement plan"]
    
    Start --> Interview
    Interview --> Explore
    Explore --> Design
    Design --> Output
    Output --> NewSession
```

Sources: [best-practice/claude-subagents.md:26](), [best-practice/claude-subagents.md:46]()

---

## The /plan Command

The `/plan` command initiates a planning session. It can be invoked with or without a feature name. While not listed as a standalone slash command in the primary 60+ command reference, it is a core functional mode triggered by the CLI.

| Command Syntax | Behavior |
|----------------|----------|
| `/plan` | Starts planning session without pre-defined output file |
| `/plan {feature-name}` | Starts planning session, outputs to `plans/{feature-name}.md` |

**Permission Mode Behavior**

When plan mode is active, Claude operates with `permissionMode: plan`, which restricts available tools. This mode is one of the documented permission levels alongside `default`, `acceptEdits`, `auto`, `dontAsk`, and `bypassPermissions` [best-practice/claude-subagents.md:26]().

**Natural Language to Code Entity Space: Permission Mapping**

```mermaid
graph LR
    subgraph "PlanModeSpace [permissionMode: plan]"
        Read["Tool: Read"]
        Glob["Tool: Glob"]
        Grep["Tool: Grep"]
        WebFetch["Tool: WebFetch"]
        AskUser["Tool: AskUserQuestion"]
    end
    
    subgraph "RestrictedSpace [Blocked Tools]"
        Write["Tool: Write"]
        Edit["Tool: Edit"]
        Bash["Tool: Bash"]
    end
    
    PlanMode["'plan' mode"] --> Read
    PlanMode --> Glob
    PlanMode --> Grep
    PlanMode --> WebFetch
    PlanMode --> AskUser
    PlanMode -.->|Blocks| Write
    PlanMode -.->|Blocks| Edit
    PlanMode -.->|Blocks| Bash
```

Sources: [best-practice/claude-subagents.md:26](), [best-practice/claude-subagents.md:46](), [changelog/best-practice/claude-subagents/changelog.md:147]()

---

## The Plan Agent Type

Claude Code includes a built-in `Plan` agent type specifically designed for planning workflows. This agent can be invoked explicitly or used as a model for custom planning agents.

**Plan Agent Specification**

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `Plan` | Official agent type identifier [best-practice/claude-subagents.md:46]() |
| `model` | `inherit` | Uses session model (typically Sonnet or Opus) [best-practice/claude-subagents.md:46]() |
| `tools` | Read-only (no Write, Edit) | Prevents code changes during planning [best-practice/claude-subagents.md:46]() |
| `description` | "Pre-planning research in plan mode..." | Automatic invocation criteria [best-practice/claude-subagents.md:46]() |

**Natural Language to Code Entity Space: Agent Invocation**

```mermaid
graph TB
    User["'I want to plan a feature'"]
    PlanAgent["Agent Entity: 'Plan'<br/>file: built-in<br/>model: inherit"]
    Codebase["Tool: Read / Glob / Grep<br/>Search Architecture"]
    Interview["Tool: AskUserQuestion<br/>Clarify Requirements"]
    PlanOutput["File: plans/{feature}.md<br/>Implementation Strategy"]
    
    User --> PlanAgent
    PlanAgent --> Codebase
    PlanAgent --> Interview
    Codebase --> PlanOutput
    Interview --> PlanOutput
```

Sources: [best-practice/claude-subagents.md:22-26](), [best-practice/claude-subagents.md:46]()

---

## Plans Directory Structure

Implementation plans are stored in the `plans/` directory. By default, this is located at `~/.claude/plans`, but it can be overridden in `settings.json` [changelog/best-practice/claude-settings/changelog.md:40]().

**Default Directory Layout**

```
project-root/
├── .claude/
│   └── settings.json          # May configure plansDirectory
├── plans/                     # If configured locally
│   ├── authentication.md      
│   └── api-refactor.md        
└── src/
```

**Settings Configuration**

The plans directory location is customized via the `plansDirectory` key. Additionally, v2.1.81 introduced a toggle for the "clear context" option specifically for the plan acceptance screen [changelog/best-practice/claude-commands/changelog.md:88]().

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `plansDirectory` | string | `~/.claude/plans` | Directory where `/plan` outputs are stored [changelog/best-practice/claude-settings/changelog.md:40]() |
| `showClearContextOnPlanAccept` | boolean | `false` | Show "clear context" option on plan accept screen (v2.1.81) [changelog/best-practice/claude-commands/changelog.md:88]() |

Sources: [best-practice/claude-subagents.md:46](), [changelog/best-practice/claude-settings/changelog.md:40](), [changelog/best-practice/claude-commands/changelog.md:88]()

---

## Phase-Gated Development Pattern

Phase-gated development structures implementation into discrete phases, each with explicit test gates that must pass before proceeding. This is often integrated with the **RPI (Research -> Plan -> Implement)** workflow [best-practice/claude-subagents.md:46]().

**Phase Structure**

```mermaid
graph TB
    subgraph "Phase 1: Foundation"
        P1["Implementation tasks"]
        T1["Test Gates:<br/>• Unit tests<br/>• Schema checks"]
        P1 --> T1
    end
    
    subgraph "Phase 2: Core Features"
        P2["Implementation tasks"]
        T2["Test Gates:<br/>• Integration tests<br/>• Logic verification"]
        P2 --> T2
    end
    
    T1 -->|Gates Pass| P2
    T1 -.->|Gates Fail| P1
```

**Example Plan Structure (`plans/auth.md`)**

```markdown
# Feature Name: User Authentication

## Phase 1: Database Schema
- Create users table with email, password_hash
- Add indexes on email field

### Test Gates
- [ ] Unit test: Table creation succeeds
- [ ] Unit test: Email uniqueness constraint works

## Phase 2: Authentication Logic
- Implement password hashing with bcrypt
- Add login/logout endpoints

### Test Gates
- [ ] Unit test: Password hashing is secure
- [ ] Integration test: Login flow works end-to-end
```

Sources: [best-practice/claude-subagents.md:46]()

---

## AskUserQuestion Tool

The `AskUserQuestion` tool enables Claude to conduct interactive interviews during plan mode. This tool pauses execution and prompts the user for information. This is critical for the "interview" stage of the planning process [best-practice/claude-subagents.md:46]().

**Interview Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant AskUserQuestion
    participant Plan
    
    User->>Claude: /plan authentication
    Claude->>AskUserQuestion: "What auth methods should we support?"
    AskUserQuestion->>User: Display question
    User->>AskUserQuestion: "Email and OAuth"
    AskUserQuestion->>Claude: User response
    Claude->>Plan: Generate phased plan
    Plan->>User: plans/authentication.md
```

Sources: [best-practice/claude-subagents.md:46-48]()

---

## Best Practices

1.  **Always Start with Plan Mode**: Begin every significant feature with `/plan` to avoid premature implementation. This creates a checkpoint in `plans/` that can be reviewed [best-practice/claude-subagents.md:46]().
2.  **Use Minimal Specs + Interviews**: Provide a brief initial prompt and let Claude interview you using `AskUserQuestion` to fill in details [best-practice/claude-subagents.md:46]().
3.  **Separate Planning from Implementation**: Create the plan in one session using the `Plan` agent, then start a fresh session (or use the `general-purpose` agent) to execute the implementation phases [best-practice/claude-subagents.md:44-46]().
4.  **Define Explicit Test Gates**: Each phase must have measurable pass/fail criteria (e.g., "Unit test: User.create() returns user object").
5.  **Configure Local Storage**: Set `"plansDirectory": "./plans"` in `.claude/settings.json` to keep feature plans version-controlled within the project repository [best-practice/claude-settings.md:41]().

Sources: [best-practice/claude-subagents.md:44-46](), [best-practice/claude-settings.md:41]()

---

# Page: Scheduled Tasks and Long-Running Workflows

# Scheduled Tasks and Long-Running Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)
- [implementation/assets/impl-loop-1.png](implementation/assets/impl-loop-1.png)
- [implementation/assets/impl-loop-2.png](implementation/assets/impl-loop-2.png)
- [implementation/claude-goal-implementation.md](implementation/claude-goal-implementation.md)
- [implementation/claude-scheduled-tasks-implementation.md](implementation/claude-scheduled-tasks-implementation.md)

</details>



This page documents Claude Code's capabilities for scheduling recurring tasks and managing autonomous long-running development workflows. These features enable continuous monitoring, periodic execution, and sustained autonomous work beyond typical interactive sessions.

---

## Overview

Claude Code provides several mechanisms for scheduled and long-running work, ranging from built-in skills for simple repetition to condition-based autonomous loops.

| Mechanism | Duration | Environment | Use Case | Invocation |
|-----------|----------|-------------|----------|------------|
| **Loop Skill** | Up to 3 days | Local Session | Recurring monitoring, polling, scheduled checks | `/loop` command |
| **Goal Command** | Condition-based | Local Session | Non-stop work until a specific state is achieved | `/goal` command |
| **Ralph Wiggum Loop Plugin** | Task-driven | Local Session | Autonomous development, iterative refinement | `/plugin` |
| **Side-Chain Conversations** | Session duration | Local Session | Quick side questions without polluting main context | `/btw` |

**Sources:** [implementation/claude-scheduled-tasks-implementation.md:31-32](), [implementation/claude-goal-implementation.md:84](), [best-practice/claude-commands.md:126](), [best-practice/claude-skills.md:46]()

---

## Loop Skill Architecture

### Core Mechanism
The `loop` skill is a built-in capability used to run a prompt or slash command on a recurring interval [best-practice/claude-skills.md:46](). It coordinates internal cron tools to manage these schedules within a local session [implementation/claude-scheduled-tasks-implementation.md:60]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["'/loop 1m tell current time'"]
    end

    subgraph "Code Entity Space"
        LoopSkill["Skill: loop"]
        CronCreate["Tool: CronCreate"]
        CronJob["Cron Schedule: '*/1 * * * *'"]
        Hooks["Hooks: UserPromptSubmit / Stop"]
    end

    UserPrompt --> LoopSkill
    LoopSkill --> CronCreate
    CronCreate --> CronJob
    CronJob -->|"Triggers Iteration"| Hooks
    Hooks -->|"Executes"| UserPrompt
```
**Diagram: Loop Skill Execution and Hook Integration**  
**Sources:** [implementation/claude-scheduled-tasks-implementation.md:28-30](), [implementation/claude-scheduled-tasks-implementation.md:43](), [implementation/claude-scheduled-tasks-implementation.md:60](), [best-practice/claude-skills.md:46]()

### Implementation Details
- **Granularity**: The minimum granularity is 1 minute; `1m` maps to the cron expression `*/1 * * * *` [implementation/claude-scheduled-tasks-implementation.md:30]().
- **Persistence**: Jobs are session-scoped and reside in memory; they terminate when the Claude process exits [implementation/claude-scheduled-tasks-implementation.md:32]().
- **Auto-Expiration**: Recurring tasks automatically expire after 3 days [implementation/claude-scheduled-tasks-implementation.md:31]().
- **Lifecycle Events**: Each iteration triggers async `UserPromptSubmit` and `Stop` hooks—the same system used throughout the repository for notifications [implementation/claude-scheduled-tasks-implementation.md:43]().

---

## Goal-Driven Workflows (/goal)

The `/goal <condition>` command (v2.1.139+) keeps Claude working across multiple turns until a specific condition is satisfied [implementation/claude-goal-implementation.md:84](). Unlike the time-driven `/loop`, `/goal` is state-driven and ensures the agent persists until the user's intent is met.

```mermaid
graph TD
    subgraph "Natural Language Space"
        GoalPrompt["'/goal tests pass and coverage > 80%'"]
    end

    subgraph "Code Entity Space"
        GoalCommand["Command: /goal"]
        HaikuEvaluator["Model: haiku (Evaluator)"]
        TaskLoop["Continuous Execution Loop"]
    end

    GoalPrompt --> GoalCommand
    GoalCommand --> TaskLoop
    TaskLoop --> HaikuEvaluator
    HaikuEvaluator -->|"Condition Not Met"| TaskLoop
    HaikuEvaluator -->|"Condition Met"| Exit["Stop Execution"]
```
**Diagram: Goal Command Condition Evaluation**  
**Sources:** [implementation/claude-goal-implementation.md:84](), [best-practice/claude-commands.md:19]()

### Implementation Details
- **Evaluator**: Claude Code uses a Haiku-evaluated condition to check if the goal holds [implementation/claude-goal-implementation.md:84]().
- **Persistence**: Runs nonstop until completion, allowing for complex multi-turn engineering tasks [implementation/claude-goal-implementation.md:70]().
- **Intervention**: Can be cleared manually with `/goal clear` [implementation/claude-goal-implementation.md:80]().

---

## Ralph Wiggum Loop Plugin

The Ralph Wiggum Loop plugin facilitates autonomous, long-running development workflows that iterate until a specific goal is achieved. It is listed as a community-maintained "Hot" concept for autonomous development [changelog/best-practice/concepts/changelog.md:74]().

### Comparison: Loop Skill vs Goal vs Ralph Wiggum

| Feature | Loop Skill | Goal Command | Ralph Wiggum Loop |
|---------|------------|--------------|-------------------|
| **Trigger** | Time-based (Cron) | Condition-based | Task-driven |
| **Duration** | 3 days maximum | Until satisfied | Until satisfied |
| **Evaluator** | None (Static) | Haiku | Autonomous Agent |
| **Implementation**| Built-in Skill | Built-in Command | Plugin via `/plugin` |

**Sources:** [implementation/claude-scheduled-tasks-implementation.md:31-32](), [implementation/claude-goal-implementation.md:84](), [changelog/best-practice/concepts/changelog.md:74]()

---

## Side-Chain Conversations (/btw)

The `/btw <question>` command allows for parallel side-chain inquiries that do not interfere with the primary conversation context.

- **Context Isolation**: Side-chain questions are asked without adding the exchange to the main conversation history [best-practice/claude-commands.md:126]().
- **Use Case**: Asking for explanations of code or facts while a long-running agent is mid-workflow without polluting the context window [best-practice/claude-commands.md:126]().
- **Efficiency**: Categorized as a Session management command [best-practice/claude-commands.md:126]().

---

## Best Practices

1. **Session Persistence**: Ensure the terminal session remains active for `/loop` tasks as they are session-scoped and reside in memory [implementation/claude-scheduled-tasks-implementation.md:32]().
2. **Notification Hooks**: Leverage the `UserPromptSubmit` and `Stop` hooks to trigger system alerts or audio feedback when long-running tasks complete iterations [implementation/claude-scheduled-tasks-implementation.md:43]().
3. **Goal Drafting**: Let the agent draft the `/goal` prompt by asking it to analyze the session intent and repository history before starting the loop [implementation/claude-goal-implementation.md:60-62]().
4. **Resource Management**: Manually cancel loops that are no longer needed via `cron cancel <job-id>` to conserve tokens and rate limits [implementation/claude-scheduled-tasks-implementation.md:33]().
5. **Background Execution**: Utilize the `background: true` frontmatter field for custom subagents that perform long-running background tasks [best-practice/claude-subagents.md:32]().

**Sources:** [implementation/claude-scheduled-tasks-implementation.md:31-43](), [implementation/claude-goal-implementation.md:60-62](), [best-practice/claude-subagents.md:32]()

---

# Page: RPI Workflow

# RPI Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/a.svg](!/tags/a.svg)
- [!/tags/c.svg](!/tags/c.svg)
- [!/tags/s.svg](!/tags/s.svg)
- [.claude/agents/development-workflows-research-agent.md](.claude/agents/development-workflows-research-agent.md)
- [.claude/commands/workflows/development-workflows.md](.claude/commands/workflows/development-workflows.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



The **Research → Plan → Implement (RPI)** workflow is a structured, multi-phase development methodology designed to transition from "Vibe Coding" to "Agentic Engineering." It utilizes a specialized team of autonomous agents with distinct roles and validation gates to ensure that code changes are technically sound, aligned with project constitutions, and follow architectural standards.

## Workflow Overview

The RPI workflow operates through three distinct phases, each managed by specific agents and producing version-controlled artifacts within a dedicated `rpi/` directory structure. This ensures a clear audit trail of decision-making from initial requirement to final code review.

### Phase 1: Research (Discovery & Alignment)
In this phase, the system analyzes raw requirements and validates them against the project's core identity.
*   **Requirement Parsing**: Unstructured requests are converted into structured data by the `requirement-parser` [.claude/agents/workflows/rpi/requirement-parser.md:144-154]().
*   **Constitutional Validation**: The proposal is checked against the project's mission and "No Anti-Pattern" rules by the `constitutional-validator` [.claude/agents/workflows/rpi/constitutional-validator.md:8-18]().
*   **CTO Advisory**: Technical risks are assessed, and the critical "Platform vs. Product" distinction is enforced by the `technical-cto-advisor` [.claude/agents/workflows/rpi/technical-cto-advisor.md:10-25]().

### Phase 2: Plan (Specification & Design)
The research findings are transformed into actionable technical specifications.
*   **Product Management**: Creation of a PRD (`pm.md`) with clear acceptance criteria and success metrics [.claude/agents/workflows/rpi/product-manager.md:12-16]().
*   **Senior Engineering**: Technical breakdown into reversible slices and TDD-first plans [.claude/agents/workflows/rpi/senior-software-engineer.md:10-15]().
*   **Documentation**: Formalizing the architecture and updating relevant project docs using the `documentation-analyst-writer` [.claude/agents/workflows/rpi/documentation-analyst-writer.md:7-15]().

### Phase 3: Implement (Execution & Verification)
The approved plan is executed with rigorous quality controls.
*   **Implementation**: Small, test-driven commits following the "Adopt > Adapt > Invent" principle [.claude/agents/workflows/rpi/senior-software-engineer.md:7-8]().
*   **Code Review**: Meticulous review for correctness, security, and maintainability, resulting in a `review.md` report [.claude/agents/workflows/rpi/code-reviewer.md:10-23]().
*   **Final Validation**: Verification against the original success metrics and acceptance criteria.

**Sources:** [README.md:29-35](), [.claude/agents/workflows/rpi/requirement-parser.md:144-154](), [.claude/agents/workflows/rpi/constitutional-validator.md:115-172](), [.claude/agents/workflows/rpi/technical-cto-advisor.md:123-150](), [.claude/agents/workflows/rpi/senior-software-engineer.md:6-16]()

## Multi-Agent Team Structure

The RPI workflow relies on a specialized team of agents, each defined in `.claude/agents/` with specific models and roles.

| Agent | Role | Primary Responsibility | Model |
| :--- | :--- | :--- | :--- |
| `requirement-parser` | Analyst | Extracts goals, constraints, and metadata from raw input [.claude/agents/workflows/rpi/requirement-parser.md:8-20](). | `sonnet` |
| `constitutional-validator` | Auditor | Ensures alignment with mission and "Platform vs Product" rules [.claude/agents/workflows/rpi/constitutional-validator.md:8-18](). | `opus` |
| `technical-cto-advisor` | Strategist | Evaluates technical risk, stack alignment, and ROI [.claude/agents/workflows/rpi/technical-cto-advisor.md:26-32](). | `opus` |
| `product-manager` | Architect | Produces the `pm.md` (PRD) with functional requirements [.claude/agents/workflows/rpi/product-manager.md:1-16](). | `opus` |
| `senior-software-engineer` | Implementer | Plans reversible slices and executes TDD-first coding [.claude/agents/workflows/rpi/senior-software-engineer.md:1-16](). | `opus` |
| `documentation-analyst-writer` | Scribe | Maintains consistency with `CLAUDE.md` and standards [.claude/agents/workflows/rpi/documentation-analyst-writer.md:7-15](). | `opus` |
| `code-reviewer` | Validator | Provides the `review.md` report with blockers [.claude/agents/workflows/rpi/code-reviewer.md:1-23](). | `opus` |

**Sources:** [README.md:26-27](), [.claude/agents/workflows/rpi/requirement-parser.md:1-6](), [.claude/agents/workflows/rpi/constitutional-validator.md:1-6](), [.claude/agents/workflows/rpi/technical-cto-advisor.md:1-6](), [.claude/agents/workflows/rpi/senior-software-engineer.md:1-5](), [.claude/agents/workflows/rpi/code-reviewer.md:1-5](), [.claude/agents/workflows/rpi/product-manager.md:1-5]()

## Data Flow and Validation Gates

The following diagrams illustrate how a natural language request moves through the agent team and transitions into code entities.

### Natural Language to Code Entity Mapping
Title: RPI Orchestration Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        USER_REQ["User Feature Request"]
        REQ_PARSER["requirement-parser"]
        CONST_VAL["constitutional-validator"]
        CTO_ADV["technical-cto-advisor"]
    end

    subgraph "Artifact_Space"
        PM_AGENT["product-manager"]
        DOC_WRITER["documentation-analyst-writer"]
        PRD_FILE["rpi/plans/pm.md"]
        ARCH_DOC["rpi/docs/architecture.md"]
    end

    subgraph "Code_Entity_Space"
        SR_ENG["senior-software-engineer"]
        CODE_REV["code-reviewer"]
        SRC_CODE["src/components/*.ts"]
        TEST_FILES["tests/*.spec.ts"]
        REVIEW_REP["rpi/reviews/review.md"]
    end

    USER_REQ --> REQ_PARSER
    REQ_PARSER -- "Feature Parsing Results" --> CONST_VAL
    CONST_VAL -- "Verdict: APPROVED" --> CTO_ADV
    CTO_ADV -- "Strategic Recommendation" --> PM_AGENT
    PM_AGENT --> PRD_FILE
    PRD_FILE --> DOC_WRITER
    DOC_WRITER --> ARCH_DOC
    ARCH_DOC --> SR_ENG
    SR_ENG -- "TDD Loop" --> SRC_CODE
    SR_ENG -- "TDD Loop" --> TEST_FILES
    SRC_CODE --> CODE_REV
    CODE_REV -- "Verdict: APPROVED" --> REVIEW_REP
```

### Research Agent Internal Protocol
The `development-workflows-research-agent` follows a specific protocol for data extraction using tools like `WebFetch` and `Glob` [.claude/agents/development-workflows-research-agent.md:6-17]().

Title: Research Agent (development-workflows-research-agent) Data Flow
```mermaid
graph LR
    subgraph "Research_Inputs"
        REPO_URL["GitHub Repo URL"]
    end

    subgraph "Research_Agent_Tools"
        API_FETCH["WebFetch(api.github.com)"]
        FS_GLOB["Glob(.claude/agents/*.md)"]
        FS_READ["Read(README.md)"]
    end

    subgraph "Findings_Report"
        STARS["STARS: Count"]
        AGENTS["AGENTS: Count"]
        SKILLS["SKILLS: Count"]
        CMDS["COMMANDS: Count"]
    end

    REPO_URL --> API_FETCH
    API_FETCH --> STARS
    FS_GLOB --> AGENTS
    FS_READ --> SKILLS
    FS_READ --> CMDS
```

**Sources:** [.claude/agents/workflows/rpi/requirement-parser.md:144-154](), [.claude/agents/workflows/rpi/constitutional-validator.md:173-194](), [.claude/agents/workflows/rpi/product-manager.md:12-16](), [.claude/agents/workflows/rpi/code-reviewer.md:10-23](), [.claude/agents/workflows/rpi/senior-software-engineer.md:10-15](), [.claude/agents/development-workflows-research-agent.md:30-100]()

## Implementation Detail: The Constitutional Framework

The `constitutional-validator` acts as the primary gatekeeper. It uses a specific framework to prevent common AI-driven development failures, such as over-engineering or scope creep.

### Key Validation Dimensions
1.  **Mission Alignment**: Does the feature serve the target users defined in the project identity? [.claude/agents/workflows/rpi/constitutional-validator.md:21-33]()
2.  **Platform vs. Product**: This ensures that simple product requirements do not inherit the complexity of the internal orchestration platform [.claude/agents/workflows/rpi/constitutional-validator.md:93-114]().
3.  **Knowledge Management**: Ensures the change enhances project knowledge (universal) or context-specific knowledge (versioned) [.claude/agents/workflows/rpi/constitutional-validator.md:50-71]().

### Constitutional Verdicts
The validator must issue one of four verdicts before the workflow can proceed:
*   `APPROVED`: Fully aligned; proceed to roadmap detailing [.claude/agents/workflows/rpi/constitutional-validator.md:177-179]().
*   `APPROVED WITH CONDITIONS`: Mostly aligned; proceed with specific modifications [.claude/agents/workflows/rpi/constitutional-validator.md:181-184]().
*   `NEEDS REVISION`: Significant misalignment; stop and revise [.claude/agents/workflows/rpi/constitutional-validator.md:185-189]().
*   `REJECTED`: Fundamentally misaligned; stop [.claude/agents/workflows/rpi/constitutional-validator.md:190-194]().

**Sources:** [.claude/agents/workflows/rpi/constitutional-validator.md:8-18](), [.claude/agents/workflows/rpi/constitutional-validator.md:93-114](), [.claude/agents/workflows/rpi/constitutional-validator.md:173-194]()

## Implementation Detail: Senior Engineer IC Loop

The `senior-software-engineer` follows a pragmatic Individual Contributor (IC) loop focused on reversibility and observability.

### IC Execution Logic
Title: Senior Engineer Implementation Logic
```mermaid
flowchart TD
    START["Clarify Ask & Acceptance Criteria"]
    EXIST_CHECK{"Does this already exist?"}
    PLAN["Brief Plan (Milestones/Deps)"]
    TDD["TDD-First (Small Commits)"]
    VERIFY["Verify (Unit + E2E)"]
    PR["Deliver PR with Rollback Notes"]

    START --> EXIST_CHECK
    EXIST_CHECK -- "No" --> PLAN
    EXIST_CHECK -- "Yes" --> PR
    PLAN --> TDD
    TDD --> VERIFY
    VERIFY --> PR
```
**Sources:** [.claude/agents/workflows/rpi/senior-software-engineer.md:6-16]()

## Directory Structure (`rpi/`)

The workflow maintains state through a structured directory, preventing context loss between agent handoffs.

| Path | Purpose | Key File / Entity |
| :--- | :--- | :--- |
| `rpi/plans/` | Output from `product-manager` and `senior-software-engineer`. | `pm.md` [.claude/agents/workflows/rpi/product-manager.md:12](). |
| `rpi/docs/` | Output from `documentation-analyst-writer`. | Architecture and API specs [.claude/agents/workflows/rpi/documentation-analyst-writer.md:10-15](). |
| `rpi/reviews/` | Output from `code-reviewer`. | `review.md` [.claude/agents/workflows/rpi/code-reviewer.md:10](). |
| `rpi/research/` | Output from `requirement-parser` and `technical-cto-advisor`. | Strategic assessments [.claude/agents/workflows/rpi/technical-cto-advisor.md:149-150](). |

**Sources:** [.claude/agents/workflows/rpi/product-manager.md:12-16](), [.claude/agents/workflows/rpi/code-reviewer.md:10-23](), [.claude/agents/workflows/rpi/documentation-analyst-writer.md:7-15](), [.claude/agents/workflows/rpi/technical-cto-advisor.md:8-32](), [.claude/agents/workflows/rpi/requirement-parser.md:79-142]()

---

# Page: Best Practices and Troubleshooting

# Best Practices and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



Practical guidance for effective Claude Code usage, debugging common issues, and maintaining healthy development workflows. This page maps high-level strategies to specific codebase entities and links to detailed child pages for deep dives.

**Detailed Coverage**: This is a PARENT page. For comprehensive technical details, see:
- **[Context Engineering](#10.1)** — Best practices for `CLAUDE.md` structure, the 150-line limit [CLAUDE.md:94](), when to use Rules vs Skills [best-practice/claude-skills.md:28](), and preventing the 'agent dumb zone' [CLAUDE.md:100]().
- **[Permission Configuration Patterns](#10.2)** — Common permission patterns, wildcard syntax examples [best-practice/claude-settings.md:21-22](), and avoiding `dangerously-skip-permissions` [best-practice/claude-settings.md:19-22]().
- **[Debugging and Diagnostics](#10.3)** — Using `/doctor`, `/context`, `/status`, `/tasks`, and understanding checkpointing with `/rewind` [best-practice/claude-commands.md:63-67]().
- **[LLM Behavior and Non-Determinism](#10.4)** — Understanding that `MEMORY.md` and `constitution.md` provide probabilistic guidance rather than deterministic guarantees [best-practice/claude-settings.md:19-20]().
- **[Community Tips and Resources](#10.5)** — Practical tips from Boris Cherny (Claude Code creator) covering parallelism, model selection, and team practices [README.md:15-16]().

---

## Configuration Validation Workflow

The following diagram bridges natural language intent to the specific code entities used for validation.

```mermaid
graph TD
    "UserIntent"["User Intent"] --> "CheckHealth"["Check System Health"]
    "CheckHealth" --> "claude_doctor"["/doctor command"]
    
    "UserIntent" --> "ManageContext"["Manage Context"]
    "ManageContext" --> "claude_context"["/context command"]
    "claude_context" --> "CLAUDE_md"["CLAUDE.md (Root/Subdir)"]
    "claude_context" --> "claude_compact"["/compact command"]
    
    "UserIntent" --> "ConfigureSecurity"["Configure Security"]
    "ConfigureSecurity" --> "settings_json"["settings.json (permissions field)"]
    "settings_json" --> "claude_permissions"["/permissions command"]
    
    "UserIntent" --> "VerifyAgent"["Verify Agent Setup"]
    "VerifyAgent" --> "agents_dir"[".claude/agents/*.md"]
    "agents_dir" --> "frontmatter"["Frontmatter: permissionMode, skills, memory"]
```

**Sources**: [README.md:24-35](), [best-practice/claude-settings.md:32-59](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-commands.md:52, 63]()

---

## Common Issues Quick Reference

Direct mapping of symptoms to configuration locations and solutions.

| Symptom | Root Cause | Solution | Reference |
|---------|------------|----------|-----------|
| Frequent permission prompts | Missing wildcard patterns | Add `Edit(*)` or `Bash(*)` to `permissions.allow` in `settings.json` | [best-practice/claude-settings.md:21-22]() |
| Agent "Dumb Zone" | Context > 75% full | Run `/compact` manually at ~50% usage | [CLAUDE.md:97, 100]() |
| Hooks fail silently | Timeout or config error | Check `~/.claude/logs/` or verify `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS` | [best-practice/claude-settings.md:60]() |
| Model ignores rules | `CLAUDE.md` > 150 lines | Split into modular `.claude/rules/*.md` files | [CLAUDE.md:94, 33-35]() |
| Subagent forgets progress | `memory` field missing | Set `memory: user` or `memory: project` in agent frontmatter | [best-practice/claude-subagents.md:31]() |
| Agent cannot call agent | Tool restriction | Use `Agent(name)` syntax in the `tools` frontmatter field | [best-practice/claude-subagents.md:23]() |
| Non-identical outputs | Probabilistic nature | Adjust `effort` level settings | [best-practice/claude-subagents.md:33](), [best-practice/claude-commands.md:42]() |
| Monorepo skill missing | Discovery delay | Skills are discovered via `paths` glob patterns in frontmatter | [best-practice/claude-skills.md:34]() |

**Sources**: [best-practice/claude-settings.md:1-110](), [CLAUDE.md:1-115](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-skills.md:34](), [best-practice/claude-commands.md:41-80]()

---

## Core Best Practices

### 1. Context Engineering
Maintain a lean `CLAUDE.md` (strictly under 150-200 lines) to ensure high adherence [CLAUDE.md:94](). For specialized logic, use `.claude/rules/` for path-scoped instructions [README.md:35](). Perform manual `/compact` operations at ~50% context usage to keep the model sharp [CLAUDE.md:97](). In monorepos, use the `paths` frontmatter field in skills to ensure capabilities only load when relevant [best-practice/claude-skills.md:34]().
*For details, see [Context Engineering](#10.1).*

### 2. Permission Patterns
Avoid using `dangerously-skip-permissions`. Instead, leverage the 5-level hierarchical `settings.json` system to define `permissions.allow` rules [best-practice/claude-settings.md:32-42](). For subagents, use specific `permissionMode` settings like `"acceptEdits"`, `"auto"`, or `"bypassPermissions"` in the YAML frontmatter [best-practice/claude-subagents.md:26](). Use the `Agent(name)` or `MCP(server:tool)` permission patterns for precise control [best-practice/claude-settings.md:22]().
*For details, see [Permission Configuration Patterns](#10.2).*

### 3. Debugging & Diagnostics
Use `/doctor` for environment health and `/context` to monitor token usage [best-practice/claude-commands.md:63](). Leverage the automatic git-based checkpointing system with `/rewind` to recover from undesirable generations [README.md:36](). For long-running tasks, use the `/loop` skill to run commands on a recurring interval [best-practice/claude-skills.md:46]().
*For details, see [Debugging and Diagnostics](#10.3).*

### 4. Managing LLM Behavior
Understand that `CLAUDE.md` and `MEMORY.md` provide probabilistic guidance. Output consistency is not guaranteed due to the nature of LLMs [best-practice/claude-settings.md:19-20](). To improve consistency, explicitly configure `effort` levels (`low`, `medium`, `high`, `max`) in agent frontmatter [best-practice/claude-subagents.md:33]() or via the `/effort` command [best-practice/claude-commands.md:42]().
*For details, see [LLM Behavior and Non-Determinism](#10.4).*

---

## Troubleshooting Entity Map

This diagram associates system behaviors with the specific code files and settings that control them.

```mermaid
graph LR
    subgraph "Claude_Runtime"["Claude Code Runtime"]
        "Session" --> "Checkpoint"["Git Worktree / Checkpoint"]
        "Session" --> "ContextWindow"["1M Context Window"]
    end

    subgraph "Configuration_Space"["Configuration Space"]
        "Checkpoint" --- "rewind_cmd"["/rewind command"]
        "ContextWindow" --- "compact_cmd"["/compact command"]
        "ContextWindow" --- "CLAUDE_file"["CLAUDE.md"]
        
        "Permissions" --- "settings_json"[".claude/settings.json"]
        "Automation" --- "hooks_dir"[".claude/hooks/"]
        "Capabilities" --- "mcp_json"[".mcp.json"]
        "AgentMemory" --- "memory_md"["MEMORY.md"]
    end

    "CLAUDE_file" -- "Limit: 150 lines" --> "ContextWindow"
    "settings_json" -- "permissions.allow" --> "Session"
    "mcp_json" -- "External Tools" --> "Session"
    "memory_md" -- "Persistent State" --> "Session"
```

**Sources**: [README.md:22-35](), [best-practice/claude-settings.md:32-59](), [CLAUDE.md:57-74](), [best-practice/claude-commands.md:52, 63]()

---

## Diagnostic Commands Summary

| Command | File/Entity Impacted | Use Case |
|---------|----------------------|----------|
| `/doctor` | System environment | Troubleshooting installation, auth, or shell issues [README.md:37]() |
| `/context` | `CLAUDE.md`, Memory | Checking why Claude is "forgetting" instructions or rules [best-practice/claude-commands.md:63]() |
| `/rewind` | Git index/Worktree | Reverting a set of file edits that broke the build [README.md:36]() |
| `/permissions` | `settings.json` | Verifying why a tool was blocked; manages allow/ask/deny rules [best-practice/claude-commands.md:52]() |
| `/compact` | Context Window | Manually clearing context to prevent the "dumb zone" [CLAUDE.md:97]() |
| `/status` | Settings Interface | Checking connectivity, account, and active model [best-practice/claude-commands.md:57]() |
| `/usage` | Billing/Account | Monitoring rolling window costs and fast mode status [README.md:52]() |
| `/insights` | Session Analysis | Generate a report analyzing project areas and tool usage [best-practice/claude-commands.md:65]() |

**Sources**: [README.md:22-52](), [CLAUDE.md:90-108](), [best-practice/claude-settings.md:28](), [best-practice/claude-commands.md:41-80]()

---

# Page: Context Engineering

# Context Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-code.md](.claude/agents/presentation-claude-code.md)
- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [presentation/claude-code-best-practice/index.html](presentation/claude-code-best-practice/index.html)

</details>



Context engineering is the technical practice of structuring and managing the information Claude Code loads into its working memory to maximize output quality while staying within token limits. This involves balancing persistent project knowledge (`CLAUDE.md`), modular constraints (`.claude/rules/`), and dynamic conversation history to prevent performance degradation known as the "agent dumb zone."

---

## CLAUDE.md Structure Guidelines

### The 150-200 Line Rule
`CLAUDE.md` files should target **under 150-200 lines** to ensure they remain focused and don't consume excessive context budget at startup [CLAUDE.md:94-95](). This is a soft guideline; while the system doesn't enforce a hard limit, shorter files produce more consistent instruction following and prevent the "agent dumb zone" [CLAUDE.md:94-95]().

| Feature | Best Practice |
| :--- | :--- |
| **Length** | Aim for <150-200 lines. Move specifics to Rules or Skills [CLAUDE.md:94-96](). |
| **Content** | High-level architecture, build commands, and core style rules [CLAUDE.md:5-9](). |
| **Anti-Pattern** | Including large code snippets or exhaustive API documentation. |

**Note**: `CLAUDE.md` content is persistent but adherence is probabilistic; it does not guarantee behavior due to model non-determinism [CLAUDE.md:94-95]().

Sources: [CLAUDE.md:90-101]()

---

## Context Source Hierarchy

Claude Code loads context from multiple sources in a specific priority order. Understanding this hierarchy is essential for effective context engineering, especially when managed settings override local configurations.

### Data Flow: Context Injection
This diagram bridges the **Natural Language Space** (instructions) to the **Code Entity Space** (the files and logic that govern them).

```mermaid
graph TD
    subgraph "Natural Language Space (Instructions)"
        Global["~/.claude/CLAUDE.md<br/>(Global Preferences)"]
        Root["/project/CLAUDE.md<br/>(Project Conventions)"]
        Sub["/project/src/CLAUDE.md<br/>(Component Logic)"]
        RuleFiles[".claude/rules/*.md<br/>(Path-scoped Rules)"]
        MemoryFile["MEMORY.md<br/>(Agent Knowledge)"]
    end

    subgraph "Code Entity Space (Claude Code Logic)"
        ContextManager["ContextManager.ts<br/>(Aggregates Sources)"]
        TokenBudget["TokenBudget.ts<br/>(Enforces Limit)"]
        CompactionLogic["Compactor.ts<br/>(Handles /compact)"]
        MemorySystem["MemoryManager.ts<br/>(Injects first 200 lines)"]
    end

    Global --> ContextManager
    Root --> ContextManager
    Sub --> ContextManager
    RuleFiles --> ContextManager
    MemoryFile --> MemorySystem
    
    MemorySystem --> ContextManager
    ContextManager --> TokenBudget
    TokenBudget --> CompactionLogic
```

**Context Loading by Source (Precedence Order)**

| Priority | Source | Location | Purpose |
| :--- | :--- | :--- | :--- |
| 1 | **Managed Settings** | `managed-settings.json` / MDM / Registry | Organization-enforced policies that cannot be overridden [best-practice/claude-settings.md:38-51](). |
| 2 | **CLI Arguments** | Session Flags | Temporary single-session overrides [best-practice/claude-settings.md:39](). |
| 3 | **Local Settings** | `.claude/settings.local.json` | Personal project-specific overrides (git-ignored) [best-practice/claude-settings.md:40](). |
| 4 | **Project Settings** | `.claude/settings.json` | Team-shared settings committed to the repo [best-practice/claude-settings.md:41](). |
| 5 | **User Settings** | `~/.claude/settings.json` | Global personal defaults [best-practice/claude-settings.md:42](). |
| 6 | **CLAUDE.md** | CWD | Core project conventions and commands [CLAUDE.md:1-20](). |
| 7 | **Rules** | `.claude/rules/*.md` | Modular constraints loaded via `paths:` matching [CLAUDE.md:34, 95](). |
| 8 | **Memory** | Agent-specific | Persistent memory scope — `user`, `project`, or `local` [CLAUDE.md:69](). |

Sources: [best-practice/claude-settings.md:32-62](), [CLAUDE.md:75-81](), [CLAUDE.md:94-96]()

---

## Rules vs. Skills vs. Agents

Deciding where to put information is the core of context engineering. Modularizing knowledge prevents saturating the primary context window.

| Mechanism | Use Case | Implementation |
| :--- | :--- | :--- |
| **Rules** | Passive constraints that apply to specific files or tasks. Use `paths:` frontmatter for lazy-loading [CLAUDE.md:34, 95](). | [.claude/rules/presentation.md:1-4]() |
| **Skills** | Active knowledge/tools that Claude "knows" how to do. Can be preloaded into agents or invoked via the `Skill` tool [CLAUDE.md:20-32](). | [.claude/skills/weather-fetcher/SKILL.md]() |
| **Agents** | Autonomous actors with isolated context, custom tools, and identity. Best for complex subtasks [CLAUDE.md:58-73](). | [.claude/agents/presentation-claude-gemini.md:1-18]() |

### Preventing the 'Agent Dumb Zone'
The **Agent Dumb Zone** occurs when context usage grows large enough that the model begins to ignore `CLAUDE.md` instructions or lose track of complex logic.

**Prevention Strategies:**
1.  **Monitor**: Use `/context` to check token usage frequently [CLAUDE.md:104]().
2.  **Compact**: Perform manual `/compact` at **~50%** context usage to summarize history [CLAUDE.md:97]().
3.  **Modularize**: Use feature-specific subagents with preloaded skills (progressive disclosure) rather than general-purpose agents [CLAUDE.md:96-97]().
4.  **Task Sizing**: Break subtasks small enough to complete in under **50%** context [CLAUDE.md:101]().
5.  **Isolation**: Use `isolation: "worktree"` in agent definitions to run in a temporary git worktree [CLAUDE.md:72]().

Sources: [CLAUDE.md:90-101](), [CLAUDE.md:103-104]()

---

## Agent Memory Systems

Agent memory allows subagents to persist knowledge across sessions, reducing the need to repeat instructions in `CLAUDE.md` or prompts. As of v2.1.117, startup cleanup sweeps also maintain these directories [best-practice/claude-settings.md:82]().

### Implementation: Memory Scopes
Memory is managed via the `memory` field in agent frontmatter [CLAUDE.md:69]().

```mermaid
graph LR
    subgraph "Code Entity Space (File Paths)"
        AgentFileGemini[".claude/agents/presentation-claude-gemini.md"]
        AgentFileVibe[".claude/agents/presentation-vibe-coding.md"]
        UserDir["~/.claude/projects/PROJECT_ID/memory/"]
        ProjDir[".claude/agent-memory/"]
        LocalDir[".claude/agent-memory-local/"]
    end

    AgentFileGemini -- "memory: project" --> ProjDir
    AgentFileVibe -- "memory: project" --> ProjDir
    
    subgraph "Logic Classes"
        MemMgr["MemoryManager.ts"]
        ScopeHandler["ScopeHandler.ts"]
    end
    
    ProjDir --> MemMgr
    MemMgr --> ScopeHandler
```

| Scope | Location | Best For |
| :--- | :--- | :--- |
| `user` | `~/.claude/projects/<project>/memory/` | Cross-project knowledge and user preferences [CLAUDE.md:69](). |
| `project` | `.claude/agent-memory/` | Team-shared project knowledge [CLAUDE.md:69](). |
| `local` | `.claude/agent-memory-local/` | Personal project-specific notes [CLAUDE.md:69](). |

Sources: [CLAUDE.md:69](), [.claude/agents/presentation-claude-gemini.md:1-18](), [best-practice/claude-settings.md:82]()

---

## Context Engineering Workflow

1.  **Initialize**: Create a minimal `CLAUDE.md` with build/test commands [CLAUDE.md:1-20]().
2.  **Modularize**: Move framework-specific patterns into `.claude/rules/` (e.g., `presentation.md` [CLAUDE.md:34]()) or specialized `.claude/skills/` [CLAUDE.md:20-32]().
3.  **Monitor**: Use `/doctor` and `/context` to stay below the "Dumb Zone" [CLAUDE.md:103-104]().
4.  **Isolate**: Use `context: fork` in skill definitions [CLAUDE.md:29]() or the `Agent` tool (renamed from `Task` in v2.1.63 [CLAUDE.md:50]()) to run complex tasks in isolated sub-contexts [CLAUDE.md:50-53]().
5.  **Persist**: Configure agent `memory` (user/project/local) to store long-term knowledge that survives session resets [CLAUDE.md:69]().

Sources: [CLAUDE.md:90-108](), [CLAUDE.md:50-73]()

---

# Page: Permission Configuration Patterns

# Permission Configuration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



This page provides recommended permission configurations for different security contexts, from permissive development environments to locked-down production systems. It covers the three-tier permission model (`allow` / `ask` / `deny`), practical patterns for common use cases, sandbox configuration, and strategies for managing destructive operations.

For the complete settings reference including all permission-related keys, see the [Settings Fields Reference](../11.5). For settings precedence and hierarchy, see page [4.1](../4.1).

---

## The Three-Tier Permission Model

Claude Code evaluates every tool invocation against three ordered lists. The evaluation is short-circuit: `deny` rules have absolute precedence, followed by `allow`, then `ask`. If no rule matches, behavior falls back to the `permissionMode` (formerly `defaultMode`) [[best-practice/claude-settings.md:56-59]](), [[best-practice/claude-settings.md:162-194]]().

**Permission Evaluation Flow**

```mermaid
flowchart TD
    Tool["Tool Invocation:\nBash, Edit, Read, Write, MCP"]
    Deny{"Matches deny rule?"}
    Allow{"Matches allow rule?"}
    Ask{"Matches ask rule?"}
    Default{"permissionMode setting"}

    Tool --> Deny
    Deny -->|"Yes"| Blocked["BLOCKED\nNo override possible"]
    Deny -->|"No"| Allow
    Allow -->|"Yes"| Execute["EXECUTE\nAuto-approved"]
    Allow -->|"No"| Ask
    Ask -->|"Yes"| Prompt["PROMPT\nUser confirmation"]
    Ask -->|"No"| Default
    Default -->|"acceptEdits"| Execute2["EXECUTE\nEdits auto-approved"]
    Default -->|"dontAsk"| Blocked2["BLOCKED\nAuto-denies unless pre-approved"]
    Default -->|"default"| Prompt2["PROMPT\nUser decides"]
    Default -->|"bypassPermissions"| Execute3["EXECUTE\nAll permissions bypassed"]
```
Sources: [[best-practice/claude-settings.md:162-194]](), [[changelog/best-practice/claude-settings/changelog.md:54-54]]()

### Permission List Intent

| List | Purpose | Risk Level | Examples |
|------|---------|-----------|----------|
| `allow` | Auto-approve safe, read-only, or low-risk operations | Low | `Edit(*)`, `Write(*)`, `WebSearch`, `mcp__*` |
| `ask` | Require confirmation for destructive or side-effect operations | Medium | `Bash(rm *)`, `Bash(git push *)`, `Bash(npm install *)` |
| `deny` | Hard block dangerous operations that must never execute | High | `Read(.env)`, `Read(./secrets/**)`, `Bash(dd *)` |

Sources: [[best-practice/claude-settings.md:162-250]](), [[.claude/settings.json:2-55]]()

---

## Tool Permission Syntax

Permission rules use a tool-name-with-pattern syntax to match specific operations. The pattern matching supports wildcards at any position.

**Tool Permission Syntax Patterns**

```mermaid
graph TB
    subgraph "Bash Tool Patterns"
        B1["Bash(npm run *)"]
        B2["Bash(git *)"]
        B3["Bash(* install)"]
        B4["Bash(*)"]
        B1 --> B1Desc["Matches: npm run test, npm run build"]
        B2 --> B2Desc["Matches: git add, git commit, git push"]
        B3 --> B3Desc["Matches: npm install, pip install, apt install"]
        B4 --> B4Desc["Matches: ALL bash commands"]
    end

    subgraph "File Tool Patterns"
        F1["Edit(src/**)"]
        F2["Read(.env)"]
        F3["Write(*.md)"]
        F1 --> F1Desc["Matches: any file under src/ at any depth"]
        F2 --> F2Desc["Matches: exactly .env file"]
        F3 --> F3Desc["Matches: any markdown file"]
    end

    subgraph "Network Tool Patterns"
        N1["WebFetch(domain:api.open-meteo.com)"]
        N2["WebFetch(domain:*)"]
        N3["WebSearch"]
        N1 --> N1Desc["Matches: only open-meteo API"]
        N2 --> N2Desc["Matches: any domain"]
        N3 --> N3Desc["Matches: web search tool"]
    end

    subgraph "MCP Tool Patterns"
        M1["mcp__reddit-mcp-server__search_reddit"]
        M2["mcp__playwright__*"]
        M3["mcp__*"]
        M1 --> M1Desc["Matches: specific tool on specific server"]
        M2 --> M2Desc["Matches: all playwright tools"]
        M3 --> M3Desc["Matches: ALL MCP tools"]
    end
```
Sources: [[best-practice/claude-settings.md:196-219]](), [[.claude/settings.json:2-29]]()

### Complete Tool Syntax Reference

| Tool | Syntax | Wildcard Support | Examples |
|------|--------|-----------------|----------|
| `Bash` | `Bash(command pattern)` | `*` at any position | `Bash(npm *)`, `Bash(* install)`, `Bash(git * main)` |
| `Read` | `Read(path pattern)` | `*` (single level), `**` (recursive) | `Read(.env)`, `Read(src/**)`, `Read(*.ts)` |
| `Edit` | `Edit(path pattern)` | `*`, `**` | `Edit(src/**)`, `Edit(*.md)` |
| `Write` | `Write(path pattern)` | `*`, `**` | `Write(dist/**)`, `Write(*.json)` |
| `NotebookEdit` | `NotebookEdit(pattern)` | `*` | `NotebookEdit(*)` |
| `WebFetch` | `WebFetch(domain:pattern)` | `*` | `WebFetch(domain:*.github.com)` |
| `WebSearch` | `WebSearch` | N/A | `WebSearch` |
| `Agent` | `Agent(name)` | `*` | `Agent(researcher)`, `Agent(*)` |
| `Skill` | `Skill(skill-name)` | `*` | `Skill(weather-fetcher)` |
| `MCP` | `mcp__server__tool` or `MCP(server:tool)` | `*` | `mcp__github__*`, `MCP(github:*)` |

Sources: [[best-practice/claude-settings.md:196-219]](), [[changelog/best-practice/claude-settings/changelog.md:22-22]](), [[.claude/settings.json:2-29]]()

### Wildcard Behavior

- `*` matches any single path segment or command token [[best-practice/claude-settings.md:209-210]]().
- `**` matches any depth of subdirectory for file tools (`Read`, `Edit`, `Write`) [[best-practice/claude-settings.md:211-212]]().
- `*` can appear at prefix, suffix, or middle: `Bash(* install)`, `Bash(npm *)`, `Bash(git * main)` [[best-practice/claude-settings.md:210-210]]().
- `Bash(*)` matches all bash commands [[best-practice/claude-settings.md:210-210]]().
- MCP patterns: `mcp__*` (all servers), `mcp__playwright__*` (one server), `mcp__tavily-web-search__tavily_search` (single tool) [[.claude/settings.json:10-18]]().

Sources: [[best-practice/claude-settings.md:209-213]](), [[.claude/settings.json:10-18]]()

---

## Permission Patterns by Use Case

### Development Environment (Permissive)

**Goal:** Maximize Claude's autonomy for local development while protecting against unintentional destructive actions. This is the pattern implemented in the repository's `.claude/settings.json`.

```json
{
  "permissions": {
    "allow": [
      "Edit(*)",
      "Write(*)",
      "NotebookEdit(*)",
      "Bash(*)",
      "WebFetch(domain:*)",
      "WebSearch",
      "mcp__*"
    ],
    "ask": [
      "Bash(rm *)",
      "Bash(npm *)",
      "Bash(docker *)",
      "Bash(kill *)"
    ],
    "deny": []
  }
}
```
Sources: [[.claude/settings.json:2-55]]()

### CI/CD and Automation (Bypass)

**Goal:** Enable autonomous execution in headless environments where user interaction is impossible. Use with caution.

```json
{
  "permissionMode": "bypassPermissions",
  "permissions": {
    "allow": ["*"],
    "ask": [],
    "deny": []
  }
}
```
Sources: [[best-practice/claude-settings.md:193-194]]()

---

## Repository Implementation Details

The repository's internal configuration demonstrates a hybrid pattern: broad tool permission in `allow` with specific dangerous command patterns overridden in `ask`.

**Repository Permission Structure**

```mermaid
graph TB
    subgraph "Code Entities"
        S[".claude/settings.json"]
        A["permissions.allow"]
        K["permissions.ask"]
    end

    S --> A
    S --> K

    A --> A1["Edit(*)"]
    A --> A2["Bash(*)"]
    A --> A3["mcp__*"]

    K --> K1["Bash(rm *)"]
    K --> K2["Bash(npm *)"]
    K --> K3["Bash(kill *)"]

    A2 -.overridden by.-> K1
    A2 -.overridden by.-> K2
    A2 -.overridden by.-> K3
```
Sources: [[.claude/settings.json:2-55]]()

**Why this works:** Specificity and precedence matter. Broad `Bash(*)` in `allow` provides baseline permission [[.claude/settings.json:8-8]](). Specific patterns in `ask` (e.g., `Bash(rm *)`) match with higher precedence during the evaluation flow and force a user prompt for destructive operations [[.claude/settings.json:33-54]]().

---

## Sandbox Configuration

The sandbox provides OS-level isolation as an alternative or supplement to permission rules. When enabled, Claude's bash commands execute in a restricted environment [[best-practice/claude-settings.md:307-349]]().

### Filesystem Isolation
Filesystem isolation uses path prefix semantics to control access:
- `//` — absolute path from root.
- `~/` — user home directory.
- `/` — project root.
- `./` — current working directory [[best-practice/claude-settings.md:329-329]]().

### Sandbox and Permissions Synergy

Sandbox and permissions work together. Use sandbox for broad OS-level isolation, use permissions for operation-specific control:

```mermaid
graph TB
    subgraph "Sandbox Security Layer"
        S1["sandbox.enabled: true"]
        S2["sandbox.filesystem.allowWrite"]
        S3["sandbox.network.allowedDomains"]
    end

    subgraph "Permissions Logic Layer"
        P1["permissions.allow"]
        P2["permissions.ask"]
        P3["permissions.deny"]
    end

    S1 --> S2
    S1 --> S3
    S2 --> P1
    S3 --> P1
```
Sources: [[best-practice/claude-settings.md:307-349]]()

---

## Permission Modes Reference

The `permissionMode` setting controls behavior when no explicit rule matches an operation [[best-practice/claude-settings.md:184-194]]().

| Mode | Unmatched Operations | Use Case |
|------|---------------------|----------|
| `"default"` | Prompt user | Standard interactive development |
| `"acceptEdits"` | Auto-approve edits, prompt others | Active development (file changes trusted) |
| `"dontAsk"` | Auto-denies unmatched tools | High security; explicit allow-list only |
| `"viewOnly"` | Block all modifications | Production debugging, code review |
| `"bypassPermissions"` | Execute without checks | CI/CD automation (dangerous) |
| `"plan"` | Block all execution | Plan generation, read-only exploration |
| `"auto"` | Use Claude's judgment | Experimental autonomous mode |

Sources: [[best-practice/claude-settings.md:184-194]](), [[changelog/best-practice/claude-settings/changelog.md:54-54]]()

---

## Best Practices

### Avoid Dangerous Skip Permissions
While the `CLAUDE_CODE_DANGEROUSLY_SKIP_PERMISSIONS` environment variable exists, it should be avoided in favor of the `bypassPermissions` mode scoped to specific sessions. Skipping permissions entirely removes all safety checks [[best-practice/claude-settings.md:193-194]]().

### Managed Settings for Compliance
In organizational environments, use `managed-settings.json` to enforce baseline security. Set `allowManagedPermissionRulesOnly: true` to prevent users from bypassing organization-level security controls [[best-practice/claude-settings.md:44-53]](), [[changelog/best-practice/claude-settings/changelog.md:38-38]]().

### Prefer `ask` Over `deny` for Recoverable Operations
Place operations in `ask` rather than `deny` unless they're catastrophic. `ask` provides an audit trail and user control, whereas `deny` is silent and absolute.

Sources: [[best-practice/claude-settings.md:44-60]](), [[.claude/settings.json:31-55]]()

---

# Page: Debugging and Diagnostics

# Debugging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)
- [reports/claude-spinner-verbs-and-tips.md](reports/claude-spinner-verbs-and-tips.md)

</details>



This page covers the tools and techniques available for diagnosing problems with Claude Code: checking installation health, inspecting session behavior, auditing task execution, and controlling session state with checkpoints. For information about managing context and compacting sessions, see **5. Context Management**. For hook system internals, see **7.1 Hooks System**.

---

## Diagnostic Tools at a Glance

| Tool | Type | When to Use |
|------|------|-------------|
| `/doctor` | Slash command | Diagnose and verify installation, config, and connectivity. Press `f` to auto-fix issues [best-practice/claude-commands.md:65](). |
| `/status` | Slash command | Open Settings (Status tab) for version, model, and connectivity. Works while Claude is responding [best-practice/claude-commands.md:49](). |
| `/context` | Slash command | Visualize token usage as a colored grid with optimization suggestions [best-practice/claude-commands.md:63](). |
| `/tasks` | Slash command | List and manage background tasks (Alias: `/bashes`) [best-practice/claude-commands.md:79](). |
| `/rewind` | Slash command | Undo the last turn or return to a specific checkpoint (Alias: `/checkpoint`) [best-practice/claude-commands.md:100](). |
| `debug` | Official Skill | Debug failing commands or code issues [best-practice/claude-skills.md:45](). |
| `claude doctor` | CLI subcommand | Run diagnostics from outside an interactive session [best-practice/claude-commands.md:124](). |

Sources: [best-practice/claude-commands.md:49-124](), [best-practice/claude-skills.md:45]()

---

## Diagnostic Toolchain Overview

**Diagram: Diagnostic Entry Points and Code Entities**

```mermaid
flowchart TD
    User["User Prompt"]

    subgraph "Interactive Commands (Slash Commands)"
        SlashDoctor["/doctor [best-practice/claude-commands.md:65]"]
        SlashStatus["/status [best-practice/claude-commands.md:49]"]
        SlashTasks["/tasks [best-practice/claude-commands.md:79]"]
        SlashRewind["/rewind (alias: /checkpoint) [best-practice/claude-commands.md:100]"]
    end

    subgraph "Resource Monitoring"
        SlashContext["/context [best-practice/claude-commands.md:63]"]
        SlashUsage["/usage [best-practice/claude-commands.md:22]"]
        SlashCost["/cost [best-practice/claude-commands.md:64]"]
    end

    subgraph "Official Skills & Agents"
        SkillDebug["debug skill [best-practice/claude-skills.md:45]"]
        AgentExplore["Explore agent (haiku) [best-practice/claude-subagents.md:45]"]
    end

    subgraph "State & Process Management"
        Checkpointing["Checkpointing System (git-based) [changelog/best-practice/concepts/changelog.md:25]"]
        TaskManager["Background Task Manager [best-practice/claude-commands.md:79]"]
    end

    User --> SlashDoctor
    User --> SlashStatus
    User --> SlashTasks
    User --> SlashRewind
    User --> SlashContext

    SlashRewind --> Checkpointing
    SlashTasks --> TaskManager
    SlashContext -->|"token grid"| User
    
    User --> SkillDebug
    SkillDebug -->|"diagnose failures"| User
```

Sources: [best-practice/claude-commands.md:22-124](), [best-practice/claude-subagents.md:45](), [best-practice/claude-skills.md:45](), [changelog/best-practice/concepts/changelog.md:25]()

---

## `/doctor` — Installation Health Check

The `/doctor` command (or `claude doctor` from the terminal) runs a suite of checks against the Claude Code installation. It is the primary tool for verifying:
- **Connectivity:** Ensuring the CLI can reach Anthropic's APIs [best-practice/claude-commands.md:65]().
- **Configuration:** Validating settings for syntax errors or invalid fields [best-practice/claude-commands.md:65]().
- **Version Integrity:** Checking if the current installation is up to date and verifying the installation path [best-practice/claude-commands.md:65]().
- **Auto-Fixing:** Pressing `f` within the `/doctor` interface allows Claude to automatically attempt to resolve reported issues [best-practice/claude-commands.md:65]().
- **Cleanup:** Modern versions include cleanup sweeps that remove inactive transcripts, orphaned subagent worktrees, shell snapshots, and backups [best-practice/claude-settings.md:82]().

Sources: [best-practice/claude-commands.md:65](), [best-practice/claude-commands.md:124](), [best-practice/claude-settings.md:82]()

---

## `/status` and `/context` — Resource Diagnostics

### Session Status
The `/status` command (alias for `/config` Status tab) opens the Settings interface specifically on the **Status tab** [best-practice/claude-commands.md:49](). Unlike most commands, it can be triggered while Claude is responding to provide real-time updates [best-practice/claude-commands.md:49](). This surfaces:
- Current CLI version and update status [best-practice/claude-commands.md:49]().
- Active model, account details, and remaining credits [best-practice/claude-commands.md:49]().
- Network connectivity health and latency [best-practice/claude-commands.md:49]().

### Context Visualization
The `/context` command provides a visual representation of the context usage as a colored grid [best-practice/claude-commands.md:63](). It allows users to identify:
- **Optimization Suggestions:** Advice for context-heavy tools like memory bloat or capacity warnings [best-practice/claude-commands.md:63]().
- **Memory Bloat:** Detection of excessive memory usage from long conversations or large file injections [best-practice/claude-commands.md:63]().
- **Capacity Warnings:** Alerts when approaching the context limit [best-practice/claude-commands.md:63]().

Sources: [best-practice/claude-commands.md:49-63]()

---

## `/tasks` — Background Process Management

Claude Code can run terminal commands in the background using the `Bash` tool. The `/tasks` command (alias: `/bashes`) is used to list and manage these asynchronous operations [best-practice/claude-commands.md:79]().

- **Purpose:** Monitor long-running processes like test watchers or servers [best-practice/claude-commands.md:79]().
- **Interactions:** Users can view the status of background tasks, see output logs, and terminate processes [best-practice/claude-commands.md:79]().
- **Related Skill:** The `loop` skill allows running a prompt or slash command on a recurring interval for up to 3 days [best-practice/claude-skills.md:46]().

Sources: [best-practice/claude-commands.md:79](), [best-practice/claude-skills.md:46]()

---

## Checkpointing with `/rewind`

The `/rewind` command (alias: `/checkpoint`) is the primary mechanism for state recovery [best-practice/claude-commands.md:100](). It utilizes automatic git-based tracking of file edits to ensure consistency between conversation state and filesystem state [changelog/best-practice/concepts/changelog.md:25]().

| Feature | Description |
|---------|-------------|
| **Undo Last Turn** | Reverts the codebase and conversation to the state before the most recent assistant response [best-practice/claude-commands.md:100](). |
| **Interactive Picker** | Shows a list of previous "checkpoints" (turns) that the user can jump back to [best-practice/claude-commands.md:100](). |
| **State Restoration** | Claude Code restores the filesystem state to match the specific point in history, undoing tool actions [best-practice/claude-commands.md:100](). |
| **Double Esc Shortcut** | Pressing `Esc Esc` serves as a quick shortcut for `/rewind` [best-practice/claude-commands.md:100](). |

Sources: [best-practice/claude-commands.md:100](), [changelog/best-practice/concepts/changelog.md:25](), [reports/claude-spinner-verbs-and-tips.md:87]()

---

## Official `debug` Skill

Claude Code includes an official `debug` skill designed to automate the diagnostic process when a command or build fails [best-practice/claude-skills.md:45]().

- **Trigger:** Invoked manually via `/debug` or automatically by Claude when it detects a tool error or failed shell command [best-practice/claude-skills.md:45]().
- **Behavior:** The skill analyzes the failure, refactors code to eliminate duplication or errors, and proposes a fix [best-practice/claude-skills.md:43-45]().
- **Integration:** It can be preloaded into subagents using the `skills` frontmatter field [best-practice/claude-subagents.md:28]().

Sources: [best-practice/claude-skills.md:43-45](), [best-practice/claude-subagents.md:28]()

---

## Diagnostic Flow for Failures

**Diagram: Error Handling and Diagnostic Flow**

```mermaid
flowchart TD
    Error["Command/Tool Failure"]
    
    subgraph "Step 1: Automated Analysis"
        SkillDebug["Invoke 'debug' skill [best-practice/claude-skills.md:45]"]
        SkillDebug -->|"Analyze logs"| FixProposal["Propose Fix"]
    end

    subgraph "Step 2: Manual Inspection"
        SlashTasks["/tasks: Check background logs [best-practice/claude-commands.md:79]"]
        SlashContext["/context: Check for context saturation [best-practice/claude-commands.md:63]"]
    end

    subgraph "Step 3: Recovery"
        SlashRewind["/rewind: Roll back state [best-practice/claude-commands.md:100]"]
        SlashDoctor["/doctor: Check system health [best-practice/claude-commands.md:65]"]
    end

    Error --> SkillDebug
    FixProposal -->|"If fix fails"| SlashTasks
    SlashTasks --> SlashContext
    SlashContext --> SlashRewind
    SlashRewind --> SlashDoctor
```

Sources: [best-practice/claude-skills.md:45](), [best-practice/claude-commands.md:63-100]()

---

## Common Diagnostic Scenarios

### 1. Subagent Loops or Failures
If a subagent is stuck, check if it has reached its `maxTurns` limit [best-practice/claude-subagents.md:27](). Use `/tasks` to see if underlying background processes are hung [best-practice/claude-commands.md:79](). Check `/context` to see if the subagent is in the "agent dumb zone" due to context saturation [best-practice/claude-commands.md:63]().

### 2. Permissions Issues
If tools are being denied unexpectedly, use `/permissions` (alias: `/allowed-tools`) to manage allow, ask, and deny rules [best-practice/claude-commands.md:52](). Check if a subagent has specific `disallowedTools` in its frontmatter [best-practice/claude-subagents.md:24]().

### 3. State Corruption
If an autonomous agent makes a series of incorrect edits, use `/rewind` (or `Esc Esc`) to jump back to a previous turn [best-practice/claude-commands.md:100](). This restores the filesystem state to match the specific point in history [best-practice/claude-commands.md:100]().

Sources: [best-practice/claude-commands.md:52-100](), [best-practice/claude-subagents.md:24-27](), [reports/claude-spinner-verbs-and-tips.md:87]()

---

# Page: LLM Behavior and Non-Determinism

# LLM Behavior and Non-Determinism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [development-workflows/cross-model-workflow/assets/cross-model-workflow.png](development-workflows/cross-model-workflow/assets/cross-model-workflow.png)
- [development-workflows/cross-model-workflow/cross-model-workflow.md](development-workflows/cross-model-workflow/cross-model-workflow.md)
- [reports/assets/llm-degradation-2.png](reports/assets/llm-degradation-2.png)
- [reports/assets/llm-degradation.png](reports/assets/llm-degradation.png)
- [reports/claude-agent-sdk-vs-cli-system-prompts.md](reports/claude-agent-sdk-vs-cli-system-prompts.md)
- [reports/claude-global-vs-project-settings.md](reports/claude-global-vs-project-settings.md)
- [reports/claude-in-chrome-v-chrome-devtools-mcp.md](reports/claude-in-chrome-v-chrome-devtools-mcp.md)
- [reports/claude-skills-for-larger-mono-repos.md](reports/claude-skills-for-larger-mono-repos.md)

</details>



This page explains the fundamental probabilistic nature of Large Language Models and why configuration files like `MEMORY.md`, `CLAUDE.md`, and `constitution.md` do not guarantee specific behavior. It provides technical detail on the system prompt architecture, infrastructure variance, and the mechanisms behind day-to-day performance fluctuations.

---

## The Core Reality: Probabilistic Instruction Following

A fundamental constraint when working with Claude Code is treating instructions as deterministic code. **Instructions in configuration files are probabilistic suggestions, not guaranteed constraints.** Even when instructions use imperative language ("MUST"), Claude may ignore them due to the nature of token sampling, context processing, and architectural limitations.

### Key Manifestations of Non-Determinism
*   **Instruction Dropout**: Claude may skip steps explicitly marked as required in `CLAUDE.md` or `MEMORY.md`.
*   **Behavioral Drift**: The same prompt can produce different outputs across sessions even with `temperature=0.0` (greedy decoding) [reports/claude-agent-sdk-vs-cli-system-prompts.md:174-177]().
*   **The "Agent Dumb Zone"**: Performance degrades sharply once context usage exceeds a certain threshold (often >50%), leading to ignored instructions and repeated errors.
*   **Infrastructure Sensitivity**: Performance can vary due to back-end routing and batching, even when model weights remain frozen [reports/claude-agent-sdk-vs-cli-system-prompts.md:161-170]().

Sources: [reports/claude-agent-sdk-vs-cli-system-prompts.md:14-17](), [reports/claude-agent-sdk-vs-cli-system-prompts.md:157-171]()

---

## System Prompt Architecture

The behavior of Claude Code is driven by a complex, modular system prompt that differs significantly from standard API calls. The CLI uses a **modular system prompt architecture** (~269 base tokens with additional context conditionally loaded based on features) [reports/claude-agent-sdk-vs-cli-system-prompts.md:16-17]().

**Diagram: Modular System Prompt Assembly**
This diagram bridges the system prompt components to the specific logic that assembles them within the Claude harness.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space (Instructions)"]
        BASE["Base System Prompt\n(~269 tokens)"]
        TOOLS_DESC["Tool Instructions\n(18+ builtin tools)"]
        ENV_CTX["Environment Context\n(OS, directory, date)"]
        GUIDELINES["Coding Guidelines\n(CLAUDE.md content)"]
        SAFETY["Safety Rules\n(Injection defense)"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Implementation)"]
        CLI_PROMPT["Modular Prompt Architecture"]
        CLAUDE_MD_LOADER["CLAUDE.md Loader\n(settingSources: project)"]
        STYLE_LOADER["/output-style Loader\n(settingSources: user)"]
        TOOL_REGISTRY["Tool Registry\n(allowedTools/disallowedTools)"]
    end

    BASE --> CLI_PROMPT
    TOOLS_DESC --> TOOL_REGISTRY
    ENV_CTX --> CLI_PROMPT
    GUIDELINES --> CLAUDE_MD_LOADER
    SAFETY --> CLI_PROMPT
    
    CLAUDE_MD_LOADER --> CLI_PROMPT
    STYLE_LOADER --> CLI_PROMPT
    TOOL_REGISTRY --> CLI_PROMPT
    
    CLI_PROMPT --> FINAL_PROMPT["Final Inference Payload\n(Modular System Prompt)"]
```
Sources: [reports/claude-agent-sdk-vs-cli-system-prompts.md:22-44](), [reports/claude-agent-sdk-vs-cli-system-prompts.md:66-83](), [reports/claude-agent-sdk-vs-cli-system-prompts.md:132-140]()

---

## The 7 Mechanisms of Performance Variance

While model weights are frozen at launch, the "Full Inference Stack" contains multiple layers that can independently affect behavior. The Claude Messages API does not provide a seed parameter for reproducibility [reports/claude-agent-sdk-vs-cli-system-prompts.md:158-159]().

| Layer | Mechanism | Impact on Claude Code |
| :--- | :--- | :--- |
| **1. Session Context** | Accumulated tokens | Leads to the "Agent Dumb Zone" as context fills. |
| **2. System Prompt** | Modular Loading | 110+ system prompt strings loaded conditionally [reports/claude-agent-sdk-vs-cli-system-prompts.md:39](). |
| **3. Post-Training** | Model snapshots | Version updates/changes to underlying weights [reports/claude-agent-sdk-vs-cli-system-prompts.md:170](). |
| **4. Sampling** | Floating-point math | Parallel hardware quirks in GPU arithmetic [reports/claude-agent-sdk-vs-cli-system-prompts.md:166](). |
| **5. MoE Routing** | Expert activation | Mixture-of-Experts architecture variations [reports/claude-agent-sdk-vs-cli-system-prompts.md:167](). |
| **6. Numeric Precision** | Inference engine | Variations in inference engine precision [reports/claude-agent-sdk-vs-cli-system-prompts.md:169](). |
| **7. Infrastructure** | Batching/Scheduling | Cloud infrastructure differences during inference [reports/claude-agent-sdk-vs-cli-system-prompts.md:168](). |

Sources: [reports/claude-agent-sdk-vs-cli-system-prompts.md:157-171]()

---

## Infrastructure and Hardware Variance

The harness provides deterministic execution for tools and hooks, but the LLM output remains probabilistic. Even with `temperature=0.0` (greedy decoding), full determinism is **NOT guaranteed** [reports/claude-agent-sdk-vs-cli-system-prompts.md:174-175]().

### Factors Preventing Determinism
*   **Prompt Architecture**: The CLI and SDK have different defaults; the SDK uses a minimal prompt unless a `preset` like `claude_code` is used [reports/claude-agent-sdk-vs-cli-system-prompts.md:45-59]().
*   **Context Loading**: `CLAUDE.md` is automatically loaded in the CLI but requires explicit `settingSources: ["project"]` in the SDK [reports/claude-agent-sdk-vs-cli-system-prompts.md:138-151]().
*   **Hardware Parallelism**: Floating-point arithmetic on parallel GPUs can produce slightly different results for identical token sequences [reports/claude-agent-sdk-vs-cli-system-prompts.md:166]().
*   **Model Snapshots**: Ongoing updates to the model snapshots used by cloud providers [reports/claude-agent-sdk-vs-cli-system-prompts.md:170]().

Sources: [reports/claude-agent-sdk-vs-cli-system-prompts.md:157-179]()

---

## Managing the "Agent Dumb Zone"

As a conversation grows, the "Attention" mechanism of the LLM becomes diluted. This leads to the "Agent Dumb Zone," where Claude begins to ignore instructions and repeat previous errors.

**Diagram: Context Saturation and Tool Failure**
This diagram shows how context volume (Natural Language Space) impacts the reliability of Tool Invocations (Code Entity Space).

```mermaid
graph LR
    subgraph "ContextVolume"["Context Volume"]
        LOW["< 30% Usage\nHigh Precision"]
        MED["30-50% Usage\nStable"]
        DUMB_ZONE["> 50% Usage\n'Agent Dumb Zone'"]
    end

    subgraph "ToolExecution"["Tool Execution (Code Entity Space)"]
        TASK_LIST["TaskList\nReliable"]
        TASK_CREATE["TaskCreate\nReliable"]
        BASH_RUN["Bash\nHigh Failure Rate"]
        EDIT_FILE["Edit\nContext Hallucinations"]
    end

    LOW --> TASK_LIST
    LOW --> TASK_CREATE
    MED --> TASK_CREATE
    DUMB_ZONE -- "Ignores CLAUDE.md" --> BASH_RUN
    DUMB_ZONE -- "Hallucinates Line Numbers" --> EDIT_FILE
    
    DUMB_ZONE -- "Action" --> COMPACT["/compact command\n(Manual Compaction)"]
```
Sources: [reports/claude-global-vs-project-settings.md:157-164](), [reports/claude-skills-for-larger-mono-repos.md:124-129]()

---

## Strategies for Reliability

To mitigate non-determinism, developers should shift from "imperative instructions" to "structural reinforcement."

### 1. Harness-Enforced Restrictions
Use the harness to block tools rather than asking the model not to use them. The `deny` rules in settings have the highest safety precedence and cannot be overridden [reports/claude-global-vs-project-settings.md:82]().

### 2. Cross-Model Verification
Because instructions in configuration files do not guarantee behavior, use a cross-model workflow to verify implementation against the plan. This uses one model (e.g., Claude Opus 4.6) to execute and another (e.g., Codex GPT-5.4) to verify [development-workflows/cross-model-workflow/cross-model-workflow.md:12-48]().

**Diagram: Cross-Model Verification Flow**
This diagram maps the natural language phases to the specific CLI entities used for verification.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space (Workflow Phases)"]
        PLAN["Step 1: PLAN\n(Claude interviews user)"]
        REVIEW["Step 2: QA REVIEW\n(Codex reviews against codebase)"]
        EXEC["Step 3: IMPLEMENT\n(Claude executes phases)"]
        VERIFY["Step 4: VERIFY\n(Codex verifies implementation)"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (CLI Instances)"]
        CLAUDE_PLAN["Claude Code\n(Plan Mode)"]
        CODEX_QA["Codex CLI\n(QA Reviewer)"]
        CLAUDE_EXEC["Claude Code\n(Implementation Session)"]
        CODEX_VERIFY["Codex CLI\n(Verification Session)"]
    end

    PLAN --> CLAUDE_PLAN
    REVIEW --> CODEX_QA
    EXEC --> CLAUDE_EXEC
    VERIFY --> CODEX_VERIFY

    CLAUDE_PLAN -- "Output: plans/*.md" --> CODEX_QA
    CODEX_QA -- "Update: plans/*.md" --> CLAUDE_EXEC
    CLAUDE_EXEC -- "Test Gates" --> CODEX_VERIFY
```
Sources: [development-workflows/cross-model-workflow/cross-model-workflow.md:12-48]()

### 3. Modular Discovery
In large monorepos, use nested skills to ensure Claude only loads relevant context. Nested skills are discovered **on-demand** when working with files in those directories, preventing context pollution from irrelevant packages [reports/claude-skills-for-larger-mono-repos.md:80-91]().

---
Sources: [reports/claude-agent-sdk-vs-cli-system-prompts.md:14-171](), [development-workflows/cross-model-workflow/cross-model-workflow.md:12-48](), [reports/claude-skills-for-larger-mono-repos.md:80-123](), [reports/claude-global-vs-project-settings.md:68-82]()

---

# Page: Community Tips and Resources

# Community Tips and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [!/tags/video.svg](!/tags/video.svg)
- [tips/assets/boris-26-3-10/0.png](tips/assets/boris-26-3-10/0.png)
- [tips/assets/boris-26-3-10/1.png](tips/assets/boris-26-3-10/1.png)
- [tips/assets/boris-26-3-25/1.png](tips/assets/boris-26-3-25/1.png)
- [tips/assets/boris-26-3-25/2.png](tips/assets/boris-26-3-25/2.png)
- [tips/claude-boris-12-tips-12-feb-26.md](tips/claude-boris-12-tips-12-feb-26.md)
- [tips/claude-boris-13-tips-03-jan-26.md](tips/claude-boris-13-tips-03-jan-26.md)
- [tips/claude-boris-2-tips-10-mar-26.md](tips/claude-boris-2-tips-10-mar-26.md)
- [tips/claude-boris-2-tips-25-mar-26.md](tips/claude-boris-2-tips-25-mar-26.md)
- [tips/claude-thariq-tips-16-apr-26.md](tips/claude-thariq-tips-16-apr-26.md)
- [tips/claude-thariq-tips-17-mar-26.md](tips/claude-thariq-tips-17-mar-26.md)
- [videos/claude-boris-lennys-podcast-19-feb-26.md](videos/claude-boris-lennys-podcast-19-feb-26.md)
- [videos/claude-boris-pragmatic-engineer-04-mar-26.md](videos/claude-boris-pragmatic-engineer-04-mar-26.md)
- [videos/claude-boris-ryan-peterman-15-dec-25.md](videos/claude-boris-ryan-peterman-15-dec-25.md)
- [videos/claude-boris-y-combinator-17-feb-26.md](videos/claude-boris-y-combinator-17-feb-26.md)
- [videos/claude-cat-every-29-oct-25.md](videos/claude-cat-every-29-oct-25.md)
- [videos/claude-karpathy-ai-engineer-02-may-26.md](videos/claude-karpathy-ai-engineer-02-may-26.md)
- [videos/claude-matt-pocock-24-apr-26.md](videos/claude-matt-pocock-24-apr-26.md)

</details>



This page curates practical insights, architectural patterns, and real-world usage strategies shared by the Claude Code core team—including creator **Boris Cherny** and engineer **Thariq**—alongside deep-dive interviews from industry leaders like Andrej Karpathy and Matt Pocock.

## Core Development Philosophy

The development of Claude Code is guided by the principle of building for "the model of six months from now" [videos/claude-boris-y-combinator-17-feb-26.md:25-25](). This forward-looking approach assumes that current model limitations will eventually become strengths, allowing the team to focus on high-leverage abstractions like tool-use and autonomous agents [videos/claude-boris-y-combinator-17-feb-26.md:47-47](). Andrej Karpathy describes this shift as **Software 3.0**, where the programming paradigm moves from writing explicit code (Software 1.0) to managing the context window as a lever over the LLM interpreter [videos/claude-karpathy-ai-engineer-02-may-26.md:41-47]().

### High-Velocity Workflows
Boris Cherny has demonstrated extreme development velocity, recording up to **266 contributions in a single day** from 141 PRs [tips/claude-boris-2-tips-25-mar-26.md:14-16](). Key practices for this include:

*   **Always Squash:** Boris recommends squash merging to keep history clean and linear, making reverts simple even at extreme speeds [tips/claude-boris-2-tips-25-mar-26.md:18-20]().
*   **Small PR Sizes:** A median PR size of **118 lines** (p50) ensures changes are reviewable and reduces merge conflicts [tips/claude-boris-2-tips-25-mar-26.md:30-38]().
*   **Parallelism:** Boris runs 5 Claudes in parallel in the terminal and another 5–10 on `claude.ai/code`, using system notifications to manage the overhead [tips/claude-boris-13-tips-03-jan-26.md:22-34]().
*   **Test Time Compute:** The more tokens thrown at a problem, the better the result. Using **separate context windows** (via subagents) allows one agent to find bugs created by another using the same model [tips/claude-boris-2-tips-10-mar-26.md:28-32]().
*   **Model Selection:** Use Opus 4.5 with thinking for everything. Despite being slower than Sonnet, it requires less steering and is superior at tool use, making it faster in the long run [tips/claude-boris-13-tips-03-jan-26.md:40-43]().

### Verification and Feedback Loops
A core tenet of the team's philosophy is that Claude must have a way to verify its own output [tips/claude-boris-13-tips-03-jan-26.md:138-140]().
*   **Code Review Teams:** Anthropic uses a team of agents to run deep reviews on every PR, catching bugs that humans might miss [tips/claude-boris-2-tips-10-mar-26.md:16-20]().
*   **Software Engineering Fundamentals:** Matt Pocock emphasizes that AI coding works best when applying traditional software fundamentals like keeping tasks small to stay in the "Smart Zone" [videos/claude-matt-pocock-24-apr-26.md:37-41]().
*   **PostToolUse Hooks:** Use hooks to auto-format code (e.g., `bun run format`) to prevent CI errors [tips/claude-boris-13-tips-03-jan-26.md:92-108]().

**Sources:** [tips/claude-boris-2-tips-25-mar-26.md:14-38](), [tips/claude-boris-13-tips-03-jan-26.md:22-140](), [videos/claude-karpathy-ai-engineer-02-may-26.md:41-47](), [videos/claude-matt-pocock-24-apr-26.md:37-41]()

## Skill Categories and Usage Patterns

Skills are the primary extension point for Claude Code. They are not just markdown files; they are **folders** that can include scripts, assets, and data the agent can discover and manipulate [tips/claude-thariq-tips-17-mar-26.md:22-24]().

### The 9 Categories of Skills
| Category | Purpose | Examples |
| :--- | :--- | :--- |
| **Library & API** | Explaining internal/complex SDKs | `billing-lib`, `frontend-design` |
| **Product Verification** | Testing code via external tools | `signup-flow-driver`, `checkout-verifier` |
| **Data Fetching** | Connecting to monitoring/data stacks | `funnel-query`, `grafana` |
| **Team Automation** | Automating repetitive workflows | `standup-post`, `weekly-recap` |
| **Code Scaffolding** | Generating framework boilerplate | `new-migration`, `create-app` |
| **Quality & Review** | Enforcing style and best practices | `code-style`, `adversarial-review` |
| **CI/CD** | Managing PRs and deployments | `babysit-pr`, `cherry-pick-prod` |
| **Runbooks** | Multi-tool investigation reports | `service-debugging`, `oncall-runner` |
| **Infra Ops** | Routine maintenance procedures | `resource-orphans`, `cost-investigation` |

*Sources: [tips/claude-thariq-tips-17-mar-26.md:32-124]()*

### Best Practices for Skill Creation
*   **Don't State the Obvious:** Focus on information that pushes Claude out of its default thinking (e.g., specific design tastes rather than general CSS) [tips/claude-thariq-tips-17-mar-26.md:136-138]().
*   **Build a "Gotchas" Section:** The highest-signal content comes from documenting common failure points Claude encounters [tips/claude-thariq-tips-17-mar-26.md:144-146]().
*   **Team Contribution:** Share a single `CLAUDE.md` in git and have the whole team update it whenever Claude makes a mistake [tips/claude-boris-13-tips-03-jan-26.md:48-52]().

**Sources:** [tips/claude-thariq-tips-17-mar-26.md:32-146](), [tips/claude-boris-13-tips-03-jan-26.md:48-52]()

## Context and Session Management

With the 1M token context window, managing "context rot" becomes critical. Performance degrades as attention spreads across more tokens, typically around **~300-400k tokens** [tips/claude-thariq-tips-16-apr-26.md:26-28]().

### The Smart Zone vs. Dumb Zone
Matt Pocock describes the "Smart Zone" as the beginning of a conversation where attention relationships are least strained [videos/claude-matt-pocock-24-apr-26.md:37-39](). As tokens increase, the model enters the "Dumb Zone," making stupid decisions regardless of the total window size [videos/claude-matt-pocock-24-apr-26.md:39-39]().

### Context Control Mechanisms
*   **Rewind vs. Correct:** Instead of saying "that didn't work, try X," use `/rewind` (double-tap Esc) to jump back to a previous message and re-prompt. This keeps the context clean of failed attempts [tips/claude-thariq-tips-16-apr-26.md:79-89]().
*   **Compaction:** Use `/compact` to have Claude summarize the session. It is lossy but maintains momentum mid-task [tips/claude-thariq-tips-16-apr-26.md:101-107]().
*   **Fresh Sessions:** Use `/clear` for high-stakes steps where you provide a manual brief of only what matters [tips/claude-thariq-tips-16-apr-26.md:108-111]().

**Sources:** [tips/claude-thariq-tips-16-apr-26.md:26-111](), [videos/claude-matt-pocock-24-apr-26.md:37-39]()

### Natural Language to Code Entity Space Mapping

The following diagram illustrates how community tips translate into specific codebase entities and commands.

**Community Strategy to Code Implementation**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Community Tips)"
        A["'Use separate context windows'"]
        B["'Rewind instead of correcting'"]
        C["'Automate repetitive tasks'"]
        D_TIP["'Stay in the Smart Zone'"]
        E_TIP["'Always Squash'"]
    end

    subgraph "CodeEntitySpace (System Implementation)"
        A --> D["Subagents / Context Forking"]
        B --> E["/rewind Command"]
        C --> F["Skills & /loop Command"]
        D_TIP --> G_COMPACT["/compact Command"]
        E_TIP --> H_GIT["Git Integration"]
        
        D --- G_FILE["src/agents/Subagent.ts"]
        E --- H_CMD["src/commands/rewind.ts"]
        F --- I_HANDLER["src/commands/SlashCommandHandler.ts"]
        G_COMPACT --- J_CMD["src/commands/compact.ts"]
    end
```
*Sources: [tips/claude-thariq-tips-16-apr-26.md](), [tips/claude-boris-2-tips-10-mar-26.md](), [videos/claude-matt-pocock-24-apr-26.md]()*

## Advanced Workflows

### The Ralph Wiggum Loop
A practice where you specify the end goal (PRD) and have the AI make continuous small changes until the journey is complete [videos/claude-matt-pocock-24-apr-26.md:49-49](). Boris suggests the `ralph-wiggum` plugin for very long-running tasks [tips/claude-boris-13-tips-03-jan-26.md:130-132]().

### Multi-Phase Plans
Breaking large tasks into small sections to ensure each chunk of work is executed within the "Smart Zone" [videos/claude-matt-pocock-24-apr-26.md:47-47](). Boris recommends starting most sessions in **Plan mode** (shift+tab twice) to iterate on the strategy before execution [tips/claude-boris-13-tips-03-jan-26.md:64-66]().

### Workflow Execution Flow

**Test Time Compute & Review Flow**
```mermaid
sequenceDiagram
    participant User
    participant Main as "MainAgent"
    participant Sub as "ReviewSubagent"

    User->>Main: Implementation Task
    Main->>Main: Writes code in Context A
    Main->>Sub: Request Review (New Context B)
    Note over Sub: Uncorrelated Context
    Sub->>Sub: Analyzes code for bugs
    Sub-->>Main: Reports findings
    Main->>Main: Fixes bugs in Context A
    Main-->>User: Final verified implementation
```
*Sources: [tips/claude-boris-2-tips-10-mar-26.md:28-32]()*

## External Resources & Interviews

*   **Andrej Karpathy AI Engineer:** Karpathy explains "Software 3.0" and how agentic workflows in Claude Code changed his programming habits. [videos/claude-karpathy-ai-engineer-02-may-26.md]()
*   **Y Combinator (The Light Cone):** Boris discusses building for future models and the CLI's evolution. [videos/claude-boris-y-combinator-17-feb-26.md]()
*   **Matt Pocock Workshop:** Comprehensive guide on the Smart Zone vs. Dumb Zone and the Ralph Wiggum Loop. [videos/claude-matt-pocock-24-apr-26.md]()
*   **Boris Cherny on X:** Ongoing tips regarding PR size distribution, squash merging, and terminal configuration. [tips/claude-boris-2-tips-25-mar-26.md](), [tips/claude-boris-12-tips-12-feb-26.md]()

---
**Sources:**
- `tips/claude-boris-2-tips-25-mar-26.md`
- `tips/claude-boris-2-tips-10-mar-26.md`
- `tips/claude-boris-13-tips-03-jan-26.md`
- `tips/claude-boris-12-tips-12-feb-26.md`
- `tips/claude-thariq-tips-17-mar-26.md`
- `tips/claude-thariq-tips-16-apr-26.md`
- `videos/claude-karpathy-ai-engineer-02-may-26.md`
- `videos/claude-matt-pocock-24-apr-26.md`
- `videos/claude-boris-y-combinator-17-feb-26.md`
- `videos/claude-cat-every-29-oct-25.md`

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This section provides comprehensive reference documentation for all Claude Code components. The reference is organized into six subsections covering commands, agents, skills, hooks, settings, and advanced tool patterns.

## Reference Subsections

| Page | Title | Contents |
|------|-------|----------|
| 11.1 | [Commands Reference](#11.1) | Complete listing of all 80+ built-in commands with descriptions, aliases, and categories |
| 11.2 | [Agents Reference](#11.2) | Catalog of official agent types with all 16 frontmatter fields documented |
| 11.3 | [Skills Reference](#11.3) | Nine official skills plus frontmatter field reference and invocation patterns |
| 11.4 | [Hooks Events Reference](#11.4) | Complete listing of 17+ hook events with trigger conditions and example use cases |
| 11.5 | [Settings Fields Reference](#11.5) | Alphabetical reference of all `settings.json` fields with types, defaults, and examples |
| 11.6 | [Advanced Tool Use Patterns](#11.6) | API-level features like Programmatic Tool Calling, Dynamic Filtering, and Tool Search |

This page provides an overview of how components are organized in the file system and demonstrates the orchestration patterns used in this repository.

**Sources:** [README.md:22-37](), [best-practice/claude-settings.md:15-28]()

---

## File System Organization

### Component Types to File Paths

Claude Code components are organized in the `.claude/` directory following a standardized structure:

Title: Mapping Natural Language Space to Code Entity Space
```mermaid
graph TB
    subgraph "Natural Language Space"
        Commands["Slash Commands"]
        Agents["Subagents"]
        Skills["Knowledge Units"]
        Hooks["Lifecycle Handlers"]
        Rules["Modular Instructions"]
        Settings["Configuration"]
    end
    
    subgraph "Code Entity Space (.claude/)"
        CmdDir[".claude/commands/"]
        AgentDir[".claude/agents/"]
        SkillDir[".claude/skills/"]
        HookDir[".claude/hooks/"]
        RuleDir[".claude/rules/"]
        SettingsFile[".claude/settings.json"]
    end
    
    subgraph "Implementation Examples"
        WOCmd["weather-orchestrator.md"]
        WAAgent["weather-agent.md"]
        WFSkill["weather-fetcher/SKILL.md"]
        WSSkill["weather-svg-creator/SKILL.md"]
        HooksPy["scripts/hooks.py"]
        HooksConfig["config/hooks-config.json"]
        PresentRule["presentation.md"]
    end
    
    Commands --> CmdDir
    Agents --> AgentDir
    Skills --> SkillDir
    Hooks --> HookDir
    Rules --> RuleDir
    Settings --> SettingsFile
    
    CmdDir --> WOCmd
    AgentDir --> WAAgent
    SkillDir --> WFSkill
    SkillDir --> WSSkill
    HookDir --> HooksPy
    HookDir --> HooksConfig
    RuleDir --> PresentRule
```

**File Naming Conventions:**
- **Commands**: `.claude/commands/<name>.md` [best-practice/claude-commands.md:21]()
- **Agents**: `.claude/agents/<name>.md` [README.md:26]()
- **Skills**: `.claude/skills/<name>/SKILL.md` [README.md:28]()
- **Hooks**: `.claude/hooks/` [README.md:30]()
- **Rules**: `.claude/rules/*.md` [README.md:35]()
- **Settings**: `.claude/settings.json` (shared) and `.claude/settings.local.json` (personal) [best-practice/claude-settings.md:40-41]()

**Sources:** [README.md:22-35](), [best-practice/claude-settings.md:32-51]()

---

## Components in This Repository

This repository demonstrates Claude Code's component system through working examples. The following tables catalog the custom components implemented in this repository.

### Commands

| Command | File | Purpose |
|---------|------|---------|
| `/weather-orchestrator` | `.claude/commands/weather-orchestrator.md` | Demonstrates Command → Agent → Skill orchestration pattern |
| `/workflow-claude-settings` | `.claude/commands/workflow-claude-settings.md` | Documentation maintenance workflow for settings reference |
| `/workflow-claude-subagents` | `.claude/commands/workflow-claude-subagents.md` | Documentation maintenance workflow for agents reference |
| `/workflow-claude-commands` | `.claude/commands/workflow-claude-commands.md` | Documentation maintenance workflow for commands reference |
| `/workflow-claude-skills` | `.claude/commands/workflow-claude-skills.md` | Documentation maintenance workflow for skills reference |
| `/workflow-concepts` | `.claude/commands/workflow-concepts.md` | Documentation maintenance workflow for core concepts |

**Sources:** [README.md:27-29](), [changelog/best-practice/claude-commands/changelog.md:23-28]()

### Agents

| Agent | Model | Tools | Purpose |
|-------|-------|-------|---------|
| `weather-agent` | sonnet | Read, Write, WebFetch | Fetches temperature data from Open-Meteo API |
| `presentation-curator` | opus | Read, Write, Edit, Bash | Maintains Vibe to Agentic presentation slides |
| `workflow-claude-settings-agent` | opus | Inherits all | Multi-phase research for settings.json documentation |
| `workflow-claude-subagents-agent` | opus | Inherits all | Multi-phase research for subagents documentation |
| `workflow-claude-commands-agent` | opus | Inherits all | Multi-phase research for commands documentation |
| `workflow-claude-skills-agent` | opus | Inherits all | Multi-phase research for skills documentation |
| `workflow-concepts-agent` | opus | Inherits all | Multi-phase research for core concepts documentation |

**Sources:** [README.md:26](), [changelog/best-practice/claude-subagents/changelog.md:33-34](), [best-practice/claude-subagents.md:42-48]()

### Skills

| Skill | Type | Location |
|-------|------|----------|
| `weather-fetcher` | Agent Skill | `.claude/skills/weather-fetcher/SKILL.md` |
| `weather-svg-creator` | Standalone Skill | `.claude/skills/weather-svg-creator/SKILL.md` |

**Skill Type Definitions:**
- **Agent Skill**: Preloaded via `skills:` frontmatter; instructions available immediately when agent starts [best-practice/claude-subagents.md:28]()
- **Standalone Skill**: Invoked on-demand via `Skill` tool; instructions loaded only when called [README.md:28]()

**Sources:** [README.md:28](), [best-practice/claude-skills.md:25]()

---

## Component Invocation Patterns

### Weather Orchestration Example

The weather orchestration system demonstrates how components invoke each other using Claude Code's built-in tools:

Title: Bridging Weather Workflow to Code Entities
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        UserReq["User Prompt"]
        Orchestration["Workflow Orchestration"]
        DataFetch["Autonomous Data Retrieval"]
        Visual["Specialized Generation"]
    end

    subgraph "Code Entities"
        WOCmd["weather-orchestrator.md<br/>(Command)"]
        WAAgent["weather-agent.md<br/>(Agent)"]
        WFSkill["weather-fetcher/SKILL.md<br/>(Agent Skill)"]
        WSSkill["weather-svg-creator/SKILL.md<br/>(Standalone Skill)"]
    end
    
    UserReq -->|"types /weather-orchestrator"| WOCmd
    Orchestration --> WOCmd
    WOCmd -->|"Agent tool"| WAAgent
    DataFetch --> WAAgent
    WAAgent -.->|"preloaded via skills: field"| WFSkill
    WOCmd -->|"Skill tool"| WSSkill
    Visual --> WSSkill
    WSSkill -->|"Write tool"| Output["weather.svg"]
```

**Tool Invocation Syntax:**
- **Agent tool**: `Agent(agent_type="weather-agent", prompt="Get current temp")` [best-practice/claude-subagents.md:23]()
- **Skill tool**: `Skill(skill="weather-svg-creator")` [README.md:28]()
- **AskUserQuestion tool**: Used for interactive parameters [best-practice/claude-commands.md:24]()
- **WebFetch tool**: Called by agent to retrieve API data [best-practice/claude-subagents.md:48]()

**Sources:** [README.md:26-29](), [best-practice/claude-subagents.md:23]()

---

## Frontmatter Structure

All Claude Code components use YAML frontmatter to define their configuration.

### Command Frontmatter Fields (15)

Commands support comprehensive configuration for workflow orchestration:

| Field | Description |
|-------|-------------|
| `name` | Display name and slash-command identifier [best-practice/claude-commands.md:21]() |
| `description` | Shown in autocomplete and used for auto-discovery [best-practice/claude-commands.md:22]() |
| `when_to_use` | Additional context for auto-discovery and listing [best-practice/claude-commands.md:23]() |
| `arguments` | Named positional arguments for substitution in content [best-practice/claude-commands.md:25]() |
| `model` | Model to use when command runs (haiku/sonnet/opus) [best-practice/claude-commands.md:30]() |
| `effort` | Override model effort level (low/medium/high/max) [best-practice/claude-commands.md:31]() |
| `context` | Set to `fork` to run in an isolated subagent context [best-practice/claude-commands.md:32]() |
| `paths` | Glob patterns that limit when this command is activated [best-practice/claude-commands.md:28]() |

**Sources:** [best-practice/claude-commands.md:17-35]()

### Agent Frontmatter Fields (16)

Agents support comprehensive configuration for autonomous actors:

| Field | Description |
|-------|-------------|
| `tools` | Comma-separated allowlist (e.g., `Read, Write, Agent(name)`) [best-practice/claude-subagents.md:23]() |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan` [best-practice/claude-subagents.md:26]() |
| `skills` | List of skill names to preload into agent context [best-practice/claude-subagents.md:28]() |
| `memory` | Persistent memory scope: `user`, `project`, or `local` [best-practice/claude-subagents.md:31]() |
| `isolation` | Set to `"worktree"` to run in a temporary git worktree [best-practice/claude-subagents.md:34]() |
| `initialPrompt` | Auto-submitted as first user turn for main session agents [best-practice/claude-subagents.md:35]() |
| `effort` | Effort level override when subagent is active [best-practice/claude-subagents.md:33]() |

**Sources:** [best-practice/claude-subagents.md:17-37]()

### Skill Frontmatter Fields (15)

Skills support fields for invocation control and context management:

| Field | Description |
|-------|-------------|
| `user-invocable` | Set `false` to hide from `/` menu (agent-only skills) [best-practice/claude-skills.md:27]() |
| `when_to_use` | Trigger phrases and context for Claude auto-invocation [best-practice/claude-skills.md:23]() |
| `arguments` | Named positional arguments for substitution in content [best-practice/claude-skills.md:25]() |
| `disable-model-invocation` | Prevent Claude from automatically invoking this skill [best-practice/claude-skills.md:26]() |
| `context` | Set to `fork` to run in an isolated subagent context [best-practice/claude-skills.md:31]() |
| `hooks` | Lifecycle hooks scoped to this skill [best-practice/claude-skills.md:33]() |
| `shell` | Shell for `!command` blocks (`bash` or `powershell`) [best-practice/claude-skills.md:35]() |

**Sources:** [best-practice/claude-skills.md:17-35]()

---

## Configuration Hierarchy

Claude Code uses a five-level configuration system where settings from different sources are merged with defined precedence rules.

### Settings Precedence

Title: Configuration Precedence Hierarchy
```mermaid
graph TB
    Managed["1. Managed settings<br/>(IT Policy/MDM)"]
    CLI["2. CLI Arguments<br/>(--model, --agent)"]
    LocalProj["3. .claude/settings.local.json<br/>(Git-ignored Project)"]
    SharedProj["4. .claude/settings.json<br/>(Committed Project)"]
    GlobalUser["5. ~/.claude/settings.json<br/>(Global User)"]
    
    Result["Merged Configuration"]
    
    Managed -->|"Highest Priority"| Result
    CLI --> Result
    LocalProj --> Result
    SharedProj --> Result
    GlobalUser -->|"Lowest Priority"| Result
```

**Merge Behavior:**
- **Precedence**: Higher levels override lower levels [best-practice/claude-settings.md:34-42]()
- **Arrays**: Concatenated and deduplicated (e.g., `permissions.allow`) [best-practice/claude-settings.md:67]()
- **Managed Tier**: Precedence is Server > MDM > file-based (`managed-settings.json` + drop-in directory) [best-practice/claude-settings.md:51]()

**Sources:** [best-practice/claude-settings.md:32-61]()

---

## Navigation to Detailed References

For comprehensive tables and field descriptions, see:

- **[Commands Reference](#11.1)** — Complete listing of all 80+ commands with descriptions, aliases, and categories [best-practice/claude-commands.md:39]()
- **[Agents Reference](#11.2)** — Catalog of official agent types with all 16 frontmatter fields documented [best-practice/claude-subagents.md:17]()
- **[Skills Reference](#11.3)** — Nine official skills (including `run`, `verify`, and `fewer-permission-prompts`) plus frontmatter field reference and invocation patterns [best-practice/claude-skills.md:39-51]()
- **[Hooks Events Reference](#11.4)** — Complete listing of 17+ hook events with trigger conditions and examples [README.md:30]()
- **[Settings Fields Reference](#11.5)** — Alphabetical reference of all `settings.json` fields with types, defaults, and examples [best-practice/claude-settings.md:71]()
- **[Advanced Tool Use Patterns](#11.6)** — Document API-level advanced tool use features (Programmatic Tool Calling, Dynamic Filtering, Tool Search Tool) released with Opus/Sonnet 4.6 [best-practice/claude-settings.md:33]()

---

# Page: Commands Reference

# Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for all 60+ commands available in the Claude Code environment. This includes custom workflow commands defined in the `.claude/commands/` directory and the full suite of built-in slash commands provided by the Claude Code CLI. It details the frontmatter configuration, string substitution mechanics, and the orchestration patterns used to bridge natural language prompts with executable code entities.

---

## Command Definition and Frontmatter

Custom commands are Markdown files stored in `.claude/commands/` that act as entry-point prompt templates for automated workflows [best-practice/claude-commands.md:1-6](). They use YAML frontmatter to configure the execution environment, including model selection, tool permissions, and isolation levels.

### Frontmatter Fields Reference

The following 15 fields control how Claude interprets and executes a command:

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | string | No | Identifier for the `/slash-command`. Defaults to directory name if omitted [best-practice/claude-commands.md:21-21](). |
| `description` | string | Rec. | Purpose of the command; used for auto-discovery and autocomplete [best-practice/claude-commands.md:22-22](). |
| `when_to_use` | string | No | Additional context/trigger phrases. Appended to `description` (max 1,536 chars) [best-practice/claude-commands.md:23-23](). |
| `argument-hint` | string | No | UI hint shown during autocomplete (e.g., `[issue-number]`) [best-practice/claude-commands.md:24-24](). |
| `arguments` | string/list | No | Named positional arguments for `$name` substitution in command content [best-practice/claude-commands.md:25-25](). |
| `disable-model-invocation`| boolean | No | If `true`, prevents Claude from automatically invoking this command [best-practice/claude-commands.md:26-26](). |
| `user-invocable` | boolean | No | If `false`, hides the command from the `/` menu [best-practice/claude-commands.md:27-27](). |
| `paths` | string/list | No | Glob patterns that limit when this command is activated [best-practice/claude-commands.md:28-28](). |
| `allowed-tools` | string | No | Tools permitted without user prompts during execution [best-practice/claude-commands.md:29-29](). |
| `model` | string | No | Model override (e.g., `haiku`, `sonnet`, `opus`) [best-practice/claude-commands.md:30-30](). |
| `effort` | string | No | Effort level override: `low`, `medium`, `high`, `xhigh`, `max` [best-practice/claude-commands.md:31-31](). |
| `context` | string | No | Set to `fork` to run in an isolated subagent context [best-practice/claude-commands.md:32-32](). |
| `agent` | string | No | Specifies the subagent type if `context: fork` is used [best-practice/claude-commands.md:33-33](). |
| `shell` | string | No | Shell for `` !`command` `` blocks: `bash` or `powershell` [best-practice/claude-commands.md:34-34](). |
| `hooks` | object | No | Lifecycle hooks scoped specifically to this command [best-practice/claude-commands.md:35-35](). |

**Sources:** [best-practice/claude-commands.md:17-35](), [changelog/best-practice/claude-commands/changelog.md:88-91](), [best-practice/claude-skills.md:30-30]()

---

## Built-in Slash Commands (80)

Claude Code includes a wide array of built-in commands categorized by their functional domain. As of v2.1.145, the system supports 80 official commands [best-practice/claude-commands.md:39-39]().

### Auth & Configuration
| Command | Tag | Description |
| :--- | :--- | :--- |
| `/login` | Auth | Sign in to Anthropic account [best-practice/claude-commands.md:43-43](). |
| `/logout` | Auth | Sign out from account [best-practice/claude-commands.md:44-44](). |
| `/upgrade` | Auth | Open plan tier upgrade page [best-practice/claude-commands.md:47-47](). |
| `/setup-bedrock` | Auth | Configure Amazon Bedrock (requires `CLAUDE_CODE_USE_BEDROCK=1`) [best-practice/claude-commands.md:45-45](). |
| `/setup-vertex` | Auth | Configure Google Vertex AI (requires `CLAUDE_CODE_USE_VERTEX=1`) [best-practice/claude-commands.md:46-46](). |
| `/config` | Config | Open settings interface. Alias: `/settings` [best-practice/claude-commands.md:49-49](). |
| `/permissions` | Config | Manage tool permission rules. Alias: `/allowed-tools` [best-practice/claude-commands.md:52-52](). |
| `/sandbox` | Config | Toggle sandbox mode [best-practice/claude-commands.md:55-55](). |
| `/voice` | Config | Toggle voice dictation (hold/tap/off) [best-practice/claude-commands.md:62-62](). |
| `/color` | Config | Set prompt bar color (red, blue, green, etc.) [best-practice/claude-commands.md:48-48](). |
| `/theme` | Config | Change color theme (Light, Dark, ANSI, Auto) [best-practice/claude-commands.md:60-60](). |
| `/statusline` | Config | Configure the status bar display [best-practice/claude-commands.md:57-57](). |
| `/tui` | Config | Set terminal UI renderer (default or fullscreen) [best-practice/claude-commands.md:61-61](). |
| `/terminal-setup` | Config | Configure terminal keybindings for shortcuts [best-practice/claude-commands.md:59-59](). |
| `/scroll-speed` | Config | Adjust mouse wheel scroll speed interactively [best-practice/claude-commands.md:56-56](). |
| `/focus` | Config | Toggle focus view (fullscreen only) [best-practice/claude-commands.md:50-50](). |

### Context & Usage
| Command | Tag | Description |
| :--- | :--- | :--- |
| `/context` | Context | Visualize token usage grid and capacity warnings [best-practice/claude-commands.md:63-63](). |
| `/usage` | Context | Show plan usage limits and rate limit status [best-practice/claude-commands.md:71-71](). |
| `/extra-usage` | Context | Configure pay-as-you-go overflow billing [best-practice/claude-commands.md:65-65](). |
| `/cost` | Context | Alias for `/usage` [best-practice/claude-commands.md:64-64](). |
| `/insights` | Context | Generate session analysis report [best-practice/claude-commands.md:66-66](). |
| `/compact` | Context | Compact conversation history to save context [best-practice/claude-commands.md:67-67](). |

### Extensions & Session Management
| Command | Tag | Description |
| :--- | :--- | :--- |
| `/agents` | Extensions| Manage custom subagents [best-practice/claude-commands.md:82-82](). |
| `/mcp` | Extensions| Manage Model Context Protocol server connections [best-practice/claude-commands.md:86-86](). |
| `/plugin` | Extensions| Manage Claude Code plugins [best-practice/claude-commands.md:87-87](). |
| `/skills` | Extensions| List available knowledge units [best-practice/claude-commands.md:89-89](). |
| `/hooks` | Extensions| Manage hook configurations for tool events [best-practice/claude-commands.md:84-84](). |
| `/memory` | Memory | Edit `CLAUDE.md` and manage auto-memory [best-practice/claude-commands.md:91-91](). |
| `/plan` | Model | Enter read-only planning mode [best-practice/claude-commands.md:100-100](). |
| `/effort` | Model | Set model reasoning effort level [best-practice/claude-commands.md:93-93](). |
| `/loop` | Model | Run commands on a recurring interval (up to 3 days) [best-practice/claude-commands.md:99-99](). |
| `/branch` | Session | Create a new session forking current state. Alias: `/fork` [best-practice/claude-commands.md:121-121](). |
| `/btw` | Session | Ask side questions without adding to history [best-practice/claude-commands.md:120-120](). |
| `/rewind` | Session | Revert to a previous checkpoint. Alias: `/checkpoint` [best-practice/claude-commands.md:129-129](). |
| `/resume` | Session | Resume a past session. Alias: `/continue` [best-practice/claude-commands.md:128-128](). |
| `/clear` | Session | Clear session history. Aliases: `/reset`, `/new` [best-practice/claude-commands.md:122-122](). |

**Sources:** [best-practice/claude-commands.md:39-130](), [changelog/best-practice/claude-commands/changelog.md:23-33](), [best-practice/claude-commands.md:43-130]()

---

## Technical Implementation: Natural Language to Code Entity

Claude Code commands serve as the bridge between user intent (Natural Language Space) and executable logic (Code Entity Space). The following diagram illustrates how a slash command invocation resolves to specific code-defined agents and skills.

### Command Resolution Architecture

```mermaid
graph TD
    subgraph NL_Space["Natural Language Space (User Intent)"]
        UserPrompt["User types '/weather-orchestrator'"]
    end

    subgraph Orchestration_Logic["Command Orchestration (.claude/commands/)"]
        CommandFile["weather-orchestrator.md"]
        Substitutions["Variable Substitution ($ARGUMENTS)"]
    end

    subgraph Code_Entity_Space["Code Entity Space (Execution)"]
        direction TB
        AgentTool["Agent() tool call"]
        SkillTool["Skill() tool call"]
        
        subgraph Agents[".claude/agents/"]
            WeatherAgent["weather-agent.md<br/>(Class: Subagent)"]
        end
        
        subgraph Skills[".claude/skills/"]
            WeatherFetcher["weather-fetcher/SKILL.md"]
            SVGSkill["weather-svg-creator/SKILL.md"]
        end
    end

    UserPrompt --> CommandFile
    CommandFile --> Substitutions
    Substitutions --> AgentTool
    Substitutions --> SkillTool

    AgentTool --> WeatherAgent
    WeatherAgent -.->|"preloads"| WeatherFetcher
    SkillTool --> SVGSkill
```

**Sources:** [best-practice/claude-commands.md:1-10](), [best-practice/claude-subagents.md:23-23](), [best-practice/claude-skills.md:28-30](), [implementation/claude-commands-implementation.md:20-52]()

---

## Data Flow and Execution Logic

When a command is executed, the system follows a strict lifecycle:
1. **Resolution:** The CLI searches for the command in `.claude/commands/`, then `~/.claude/commands/`, then plugins [best-practice/claude-commands.md:21-27]().
2. **Substitution:** String variables like `$ARGUMENTS`, positional `$0`, `$1`, and shell outputs `` !`command` `` are injected into the template [best-practice/claude-commands.md:25-25](), [best-practice/claude-commands.md:34-34]().
3. **Environment Setup:** Frontmatter settings (e.g., `allowed-tools`, `model`, `effort`) are applied to the session context [best-practice/claude-commands.md:28-31]().
4. **Agentic Execution:** Claude interprets the Markdown instructions, invoking tools like `AskUserQuestion`, `Agent()`, or `Skill()` as defined in the file [best-practice/claude-subagents.md:23-23]().

### Sequence of a Multi-Step Command

The following diagram details the execution flow of a complex command, highlighting the interaction between the primary session and sub-entities using the `weather-orchestrator` example.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Command (weather-orchestrator.md)
    participant A as Agent (weather-agent.md)
    participant S as Skill (weather-svg-creator)

    U->>C: Invoke /weather-orchestrator
    C->>U: AskUserQuestion("Celsius or Fahrenheit?")
    U-->>C: "Celsius"
    Note over C,A: Step 2: Delegate to weather-agent
    C->>A: Agent(subagent_type: "weather-agent", prompt: "Fetch temp in Celsius")
    A->>A: Uses preloaded weather-fetcher skill
    A-->>C: Returns "28°C"
    Note over C,S: Step 3: Invoke SVG Creator Skill
    C->>S: Skill(skill: "weather-svg-creator", data: "28°C")
    S->>S: Writes weather.svg
    S-->>C: Task complete
    C->>U: Final response with file path
```

**Sources:** [best-practice/claude-commands.md:1-10](), [best-practice/claude-subagents.md:23-35](), [best-practice/claude-skills.md:25-30](), [implementation/claude-commands-implementation.md:30-52](), [implementation/claude-skills-implementation.md:16-56]()

---

## Key Functions and Variables

Commands leverage specific syntax for dynamic interaction:

- **$ARGUMENTS / $N:** Accesses positional parameters passed in the CLI (e.g., `/cmd arg1 arg2`). Names map to positions if the `arguments` frontmatter field is used [best-practice/claude-commands.md:25-25]().
- **!`command`:** Executes a local shell command and pipes the output directly into the prompt before the LLM sees it. Supports `bash` (default) or `powershell` via the `shell` frontmatter field [best-practice/claude-commands.md:34-34]().
- **Agent(type):** Spawns a subagent with a specific configuration. This is the updated syntax replacing the deprecated `Task()` alias [best-practice/claude-subagents.md:23-23]().
- **Skill(name):** Invokes a standalone skill from the `.claude/skills/` directory, allowing for modular knowledge reuse [best-practice/claude-skills.md:25-26]().
- **allowed-tools:** A frontmatter field that grants silent permission to specific tools (e.g., `Read, Write, Edit, Bash`) when the command is active, reducing user friction [best-practice/claude-commands.md:29-29]().

**Sources:** [best-practice/claude-commands.md:21-35](), [best-practice/claude-subagents.md:23-23](), [best-practice/claude-skills.md:17-34]()

---

# Page: Agents Reference

# Agents Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [CLAUDE.md](CLAUDE.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This page provides a technical catalog of the six official agent types and the 16 documented frontmatter fields used to define custom agents in Claude Code. It documents the implementation of autonomous actors with isolated contexts, custom toolsets, and persistent memory.

## Agent Frontmatter Fields Reference

Agents are defined in Markdown files with YAML frontmatter located in `.claude/agents/`. These fields control the agent's capabilities, constraints, and runtime environment. The system currently supports 16 distinct fields.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Unique identifier using lowercase letters and hyphens. [best-practice/claude-subagents.md:21]() |
| `description` | string | Yes | Guidance on when to invoke. Use `"PROACTIVELY"` for auto-invocation by Claude. [best-practice/claude-subagents.md:22]() |
| `tools` | string/list | No | Allowlist of tools (e.g., `Read, Write, Edit, Bash`). Supports `Agent(agent_type)` syntax to restrict spawnable subagents; `Task(agent_type)` is a supported legacy alias. [best-practice/claude-subagents.md:23]() |
| `disallowedTools` | string/list | No | Tools to explicitly deny, removed from inherited or specified list. [best-practice/claude-subagents.md:24]() |
| `model` | string | No | Model alias: `sonnet`, `opus`, `haiku`, a full model ID, or `inherit` (default). [best-practice/claude-subagents.md:25]() |
| `permissionMode` | string | No | Mode: `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, or `plan`. [best-practice/claude-subagents.md:26]() |
| `maxTurns` | integer | No | Maximum number of agentic turns before the subagent stops. [best-practice/claude-subagents.md:27]() |
| `skills` | list | No | Skill names to preload into agent context at startup (full content injected). [best-practice/claude-subagents.md:28]() |
| `mcpServers` | list | No | MCP servers for this subagent — server names or inline config objects. [best-practice/claude-subagents.md:29]() |
| `hooks` | object | No | Lifecycle hooks (e.g., `PreToolUse`, `PostToolUse`, `Stop`) scoped to this agent. [best-practice/claude-subagents.md:30]() |
| `memory` | string | No | Persistent memory scope: `user`, `project`, or `local`. [best-practice/claude-subagents.md:31]() |
| `background` | boolean | No | Set to `true` to always run as a background task (default: `false`). [best-practice/claude-subagents.md:32]() |
| `effort` | string | No | Effort level override: `low`, `medium`, `high`, `xhigh`, `max` (Opus 4.6 only). [best-practice/claude-subagents.md:33]() |
| `isolation` | string | No | Set to `"worktree"` to run in a temporary git worktree. [best-practice/claude-subagents.md:34]() |
| `initialPrompt` | string | No | Auto-submitted first user turn when agent runs as main session agent via `--agent` or `agent` setting. [best-practice/claude-subagents.md:35]() |
| `color` | string | No | Display color for the subagent in task list and transcript. [best-practice/claude-subagents.md:36]() |

**Sources:** [best-practice/claude-subagents.md:17-37](), [changelog/best-practice/claude-subagents/changelog.md:84-112]()

---

## Official Agent Types

Claude Code includes built-in agent types optimized for specific development workflows. While early versions included a standalone `Bash` agent in documentation, it was later clarified as an internal/legacy type and removed from the primary official list in v2.1.90. [changelog/best-practice/claude-subagents/changelog.md:138]()

| Agent | Model | Tools | Description |
|-------|-------|-------|-------------|
| `general-purpose` | inherit | All | Complex multi-step tasks — default for research and autonomous work. [best-practice/claude-subagents.md:44]() |
| `Explore` | haiku | Read-only | Fast codebase search and exploration (no Write, Edit). [best-practice/claude-subagents.md:45]() |
| `Plan` | inherit | Read-only | Pre-planning research in plan mode; designs implementation approaches. [best-practice/claude-subagents.md:46]() |
| `statusline-setup` | sonnet | Read, Edit | Specifically for configuring the user's Claude Code status line. [best-practice/claude-subagents.md:47]() |
| `claude-code-guide` | haiku | Glob, Grep, Read, WebFetch, WebSearch | Answers questions about Claude Code features, SDK, and API. [best-practice/claude-subagents.md:48]() |
| `Bash` | inherit | Bash | *Legacy/Internal*: Running terminal commands in an isolated execution context. [changelog/best-practice/claude-subagents/changelog.md:32](), [changelog/best-practice/claude-subagents/changelog.md:138]() |

**Sources:** [best-practice/claude-subagents.md:40-49](), [changelog/best-practice/claude-subagents/changelog.md:32-35](), [changelog/best-practice/claude-subagents/changelog.md:138]()

---

## Data Flow and Implementation

### Diagram: Command → Agent → Skill Orchestration
This diagram illustrates the implementation of the `weather-orchestrator` workflow, bridging the Natural Language request to specific code entities and filesystem paths.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Prompt["User: 'what is the weather in dubai?'"]
        NL_Command["/weather-orchestrator"]
    end

    subgraph "CodeEntitySpace: .claude/commands/"
        Command_File["weather-orchestrator.md"]
        Command_File -- "invokes via Agent tool" --> Agent_File
        Command_File -- "invokes via Skill tool" --> Skill_SVG
    end

    subgraph "CodeEntitySpace: .claude/agents/"
        Agent_File["weather-agent.md"]
        Agent_File -- "preloads via skills frontmatter" --> Skill_Fetcher
    end

    subgraph "CodeEntitySpace: .claude/skills/"
        Skill_Fetcher["weather-fetcher/SKILL.md"]
        Skill_SVG["weather-svg-creator/SKILL.md"]
    end

    NL_Prompt --> Command_File
    NL_Command --> Command_File
    Skill_Fetcher -- "uses" --> WebFetchTool["WebFetch tool"]
    Skill_SVG -- "writes" --> SVG_Output["weather.svg"]
```

**Sources:** [.claude/commands/weather-orchestrator.md:1-59](), [CLAUDE.md:11-18](), [best-practice/claude-subagents.md:23]()

### Diagram: Agent Lifecycle and Context Injection
This diagram maps how frontmatter fields like `skills` and `hooks` translate into the runtime context of an agent instance, specifically for specialized presentation agents.

```mermaid
graph LR
    subgraph "FileSystem: .claude/agents/"
        AgentMD["presentation-claude-gemini.md"]
    end

    subgraph "RuntimeContext: AgentSession"
        AgentInstance["Agent Instance"]
        AgentInstance -- "loads content into context" --> PreloadedSkill["Preloaded Skill Content"]
        AgentInstance -- "registers" --> LifecycleHooks["Lifecycle Hooks"]
    end

    subgraph "ExecutionLayer"
        ToolExecution["Tool Use (Bash/Edit/Read)"]
        HookExecution["hooks.py Script"]
    end

    AgentMD -- "YAML: skills" --> PreloadedSkill
    AgentMD -- "YAML: hooks" --> LifecycleHooks
    LifecycleHooks -- "triggers" --> HookExecution
    AgentInstance -- "performs" --> ToolExecution
```

**Sources:** [best-practice/claude-subagents.md:28-30](), [CLAUDE.md:58-73](), [CLAUDE.md:36-45](), [.claude/agents/presentation-claude-gemini.md:1-18]()

---

## Key Implementation Details

### Agent vs. Agent Skill
There is a critical distinction in how code-level knowledge is consumed:
*   **Agent Skill**: Preloaded via the `skills:` frontmatter field. The content is injected into the agent's context at startup as domain knowledge. It is typically not user-invocable. Example: `weather-fetcher` in `weather-agent`. [CLAUDE.md:14-18](), [best-practice/claude-subagents.md:28]()
*   **Skill**: Invoked explicitly by an agent or command using the `Skill` tool. Example: `weather-svg-creator` invoked by `weather-orchestrator`. [CLAUDE.md:16](), [.claude/commands/weather-orchestrator.md:45-49]()

### Lifecycle Hooks
Agents can define their own lifecycle hooks to automate background tasks. The most common events are `PreToolUse`, `PostToolUse`, and `Stop`. These are scoped specifically to the agent session and defined in the `hooks` frontmatter object. [best-practice/claude-subagents.md:30](), [CLAUDE.md:68]()

### Agent Invocation and Management
Agents can be invoked through several pathways:
1.  **CLI Flag**: `claude --agent <name>` [changelog/best-practice/claude-subagents/changelog.md:38]()
2.  **Slash Command**: `/agents` menu in the interactive TUI or the `claude agents` CLI command. [changelog/best-practice/claude-subagents/changelog.md:20]()
3.  **Agent Tool**: Programmatic invocation by another agent or command (e.g., `Agent(subagent_type="weather-agent")`). [best-practice/claude-subagents.md:23](), [CLAUDE.md:50-53]()
4.  **Auto-Invocation**: Triggered when a description is set to `"PROACTIVELY"`. [best-practice/claude-subagents.md:22](), [.claude/agents/presentation-claude-gemini.md:3]()

**Sources:** [best-practice/claude-subagents.md:1-57](), [CLAUDE.md:49-74](), [changelog/best-practice/claude-subagents/changelog.md:1-147]()

---

# Page: Skills Reference

# Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/weather-svg-creator/SKILL.md](.claude/skills/weather-svg-creator/SKILL.md)
- [.claude/skills/weather-svg-creator/examples.md](.claude/skills/weather-svg-creator/examples.md)
- [.claude/skills/weather-svg-creator/reference.md](.claude/skills/weather-svg-creator/reference.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



This page provides a comprehensive technical reference for Claude Code skills, including the nine official bundled skills, frontmatter configuration fields, and the architectural patterns for user-invocable versus agent-preloaded skills.

## Overview

Skills are configurable, preloadable, and auto-discoverable knowledge units that extend Claude Code's capabilities. They exist as markdown files with YAML frontmatter, allowing for modular instruction sets that can be injected into different execution contexts. Skills can function as standalone slash commands or as preloaded background knowledge for autonomous agents [best-practice/claude-skills.md:1-6]().

---

## Official Bundled Skills

Claude Code ships with nine core skills that provide specialized functionality across all sessions. These are "bundled" skills, meaning they are part of the core distribution rather than external plugins.

| # | Skill | Description | Trigger / Usage |
|---|-------|-------------|-----------------|
| 1 | `simplify` | Review changed code for reuse, quality, and efficiency. | Refactors to eliminate duplication and improve quality [best-practice/claude-skills.md:43](). |
| 2 | `batch` | Run commands across multiple files in bulk. | Orchestrates multi-file operations [best-practice/claude-skills.md:44](). |
| 3 | `debug` | Debug failing commands or code issues. | Invoked when code or commands fail [best-practice/claude-skills.md:45](). |
| 4 | `loop` | Run a prompt or slash command on a recurring interval. | Supports intervals up to 3 days [best-practice/claude-skills.md:46](). |
| 5 | `claude-api` | Build apps with the Claude API or Anthropic SDK. | Triggers on `anthropic` or `@anthropic-ai/sdk` imports [best-practice/claude-skills.md:47](). |
| 6 | `fewer-permission-prompts` | Adds common read-only calls to an allowlist. | Scans transcripts to reduce permission prompts [best-practice/claude-skills.md:48](). |
| 7 | `run` | Launch and drive the project's app to see real changes. | Requires v2.1.145 [best-practice/claude-skills.md:49](). |
| 8 | `verify` | Build and run the app to confirm code changes. | Confirms changes without falling back to tests [best-practice/claude-skills.md:50](). |
| 9 | `run-skill-generator` | Teaches `/run` and `/verify` how to build the project. | Records project launch recipes at `.claude/skills/run-<name>/` [best-practice/claude-skills.md:51](). |

**Sources:** [best-practice/claude-skills.md:39-51](), [changelog/best-practice/claude-skills/changelog.md:185-186]()

---

## Skill Frontmatter Reference

Skills are defined using a standardized set of frontmatter fields. These fields control how the skill is discovered, which model it uses, and its execution isolation.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | No | Display name and `/slash-command` identifier. Defaults to directory name [best-practice/claude-skills.md:21](). |
| `description` | string | Rec. | Purpose of the skill. Used by Claude for auto-discovery and in autocomplete [best-practice/claude-skills.md:22](). |
| `when_to_use` | string | No | Additional context for invocation (trigger phrases). Appended to `description` [best-practice/claude-skills.md:23](). |
| `argument-hint` | string | No | Hint shown during autocomplete (e.g., `[issue-number]`) [best-practice/claude-skills.md:24](). |
| `arguments` | string/list | No | Named positional arguments for `$name` substitution in skill content [best-practice/claude-skills.md:25](). |
| `disable-model-invocation` | boolean | No | Set `true` to prevent Claude from automatically invoking this skill [best-practice/claude-skills.md:26](). |
| `user-invocable` | boolean | No | Set `false` to hide from `/` menu; skill becomes background knowledge [best-practice/claude-skills.md:27](). |
| `allowed-tools` | string | No | Tools allowed without permission prompts when this skill is active [best-practice/claude-skills.md:28](). |
| `model` | string | No | Model override (e.g., `haiku`, `sonnet`, `opus`) [best-practice/claude-skills.md:29](). |
| `effort` | string | No | Override model effort level: `low`, `medium`, `high`, `xhigh`, `max` [best-practice/claude-skills.md:30](). |
| `context` | string | No | Set to `fork` to run the skill in an isolated subagent context [best-practice/claude-skills.md:31](). |
| `agent` | string | No | Subagent type when `context: fork` is set (default: `general-purpose`) [best-practice/claude-skills.md:32](). |
| `hooks` | object | No | Lifecycle hooks scoped specifically to this skill [best-practice/claude-skills.md:33](). |
| `paths` | string/list | No | Glob patterns for auto-activation based on file context [best-practice/claude-skills.md:34](). |
| `shell` | string | No | Shell for `` !`command` `` blocks: `bash` (default) or `powershell` [best-practice/claude-skills.md:35](). |

**Sources:** [best-practice/claude-skills.md:17-36](), [changelog/best-practice/claude-skills/changelog.md:71-172]()

---

## Invocation Patterns: User vs. Agent

Skills operate in two primary patterns: as direct user commands or as preloaded background knowledge for autonomous agents.

### Skill Operational Flow

This diagram bridges natural language intent to the code-level markdown entities and execution contexts.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserIntent["UserIntent: '/debug' or 'Help me fix this'"]
        AgentGoal["AgentGoal: 'Refactor this module'"]
    end

    subgraph "CodeEntitySpace"
        SkillFile["SKILL.md"]
        Frontmatter["YAML_Frontmatter<br/>(name, model, effort, paths, arguments)"]
        Instructions["Markdown_Body<br/>(System Instructions)"]
        
        SkillFile --> Frontmatter
        SkillFile --> Instructions
    end

    subgraph "ExecutionContexts"
        MainSession["Main_Claude_Session<br/>(User-Invocable)"]
        SubagentContext["Subagent_Context<br/>(Agent-Preloaded)"]
    end

    UserIntent -->|"/command"| MainSession
    MainSession -->|loads| SkillFile
    
    AgentGoal -->|preloads| SubagentContext
    SubagentContext -->|injects| Instructions
```

**Sources:** [best-practice/claude-skills.md:21-27](), [best-practice/claude-subagents.md:28](), [best-practice/claude-skills.md:34](), [.claude/skills/weather-svg-creator/SKILL.md:1-4]()

### Comparison of Patterns

| Feature | User-Invocable Skill | Agent-Preloaded Skill |
|---------|----------------------|-----------------------|
| **Visibility** | Visible in `/` slash menu | Hidden if `user-invocable: false` [best-practice/claude-skills.md:27]() |
| **Activation** | Explicitly typed by user | Preloaded via agent's `skills` field [best-practice/claude-subagents.md:28]() |
| **Context** | Injected into current conversation | Injected into subagent's startup context |
| **Tooling** | Uses session permissions | Inherits or overrides tools [best-practice/claude-subagents.md:23-24]() |

**Sources:** [best-practice/claude-skills.md:26-27](), [best-practice/claude-subagents.md:23-28]()

---

## Skill Architecture in Orchestration

The orchestration pattern demonstrates how a command coordinates an agent with specific preloaded skills.

### Weather Orchestration Entity Mapping

This diagram maps specific skill files to their roles within a complex orchestration workflow.

```mermaid
graph LR
    subgraph "CommandEntity"
        Orchestrator["/weather-orchestrator"]
    end

    subgraph "AgentEntity"
        WeatherAgent["weather-agent"]
        AgentSkills["skills: ['weather-fetcher']"]
    end

    subgraph "SkillEntities"
        Fetcher["weather-fetcher/SKILL.md"]
        SVGGen[".claude/skills/weather-svg-creator/SKILL.md"]
    end

    Orchestrator -->|spawns| WeatherAgent
    WeatherAgent -->|preloads| Fetcher
    Orchestrator -->|invokes| SVGGen
    
    Fetcher -.->|contains| API_Logic["Open-Meteo API Instructions"]
    SVGGen -.->|contains| SVG_Logic["SVG Template + File Writing"]
```

**Sources:** [best-practice/claude-subagents.md:28](), [best-practice/claude-skills.md:1-6](), [.claude/skills/weather-svg-creator/SKILL.md:1-19]()

---

## Maintenance and Drift Detection

Claude Code's skill system is monitored for drift between local implementations and official documentation.

1.  **Frontmatter Field Drift**: The system tracks the addition of new fields like `shell` (v2.1.84) [changelog/best-practice/claude-skills/changelog.md:75](), `paths` (v2.1.85) [changelog/best-practice/claude-skills/changelog.md:83](), `when_to_use` (v2.1.107) [changelog/best-practice/claude-skills/changelog.md:151](), and `arguments` (v2.1.118) [changelog/best-practice/claude-skills/changelog.md:171]() to ensure local skills remain compatible.
2.  **Official Bundled Skills**: Regular synchronization ensures that local reports reflect the current state of official skills like `simplify`, `batch`, `debug`, `loop`, `claude-api`, `fewer-permission-prompts`, `run`, `verify`, and `run-skill-generator` [best-practice/claude-skills.md:39-51]().

**Sources:** [changelog/best-practice/claude-skills/changelog.md:1-201](), [best-practice/claude-skills.md:53-62]()

---

# Page: Hooks Events Reference

# Hooks Events Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/settings.json](.claude/settings.json)
- [CLAUDE.md](CLAUDE.md)

</details>



This page provides a comprehensive reference for all 27 lifecycle hook events in Claude Code. Each hook fires at a specific point in the workflow and receives event-specific data via stdin JSON. For configuration and implementation details, see [7.1 Hooks System]().

---

## Hook Events Overview

Claude Code provides 27 lifecycle hook events that enable automation, logging, and custom behavior throughout the session. Hooks receive JSON data on stdin and can return decisions or additional context via stdout JSON [[.claude/hooks/HOOKS-README.md:4-35]]().

Hooks are configured in the `hooks` field of `.claude/settings.json`, where each event can have multiple hook handlers with options like `async`, `timeout`, and `statusMessage` [[.claude/settings.json:86-279]]().

### All Hook Events Summary

```mermaid
graph TB
    subgraph "Session Lifecycle"
        SessionStart["SessionStart<br/>Session begins"]
        SessionEnd["SessionEnd<br/>Session terminates"]
        Setup["Setup<br/>/setup command"]
        ConfigChange["ConfigChange<br/>Settings change"]
        CwdChanged["CwdChanged<br/>Directory change"]
    end
    
    subgraph "Tool Execution Cycle"
        PreToolUse["PreToolUse<br/>Before tool call"]
        PermissionRequest["PermissionRequest<br/>Permission needed"]
        PostToolUse["PostToolUse<br/>Tool succeeds"]
        PostToolUseFailure["PostToolUseFailure<br/>Tool fails"]
        PermissionDenied["PermissionDenied<br/>Auto-mode deny"]
        Elicitation["Elicitation<br/>MCP User Input"]
        ElicitationResult["ElicitationResult<br/>MCP Input Result"]
    end
    
    subgraph "User Interaction"
        UserPromptSubmit["UserPromptSubmit<br/>User sends prompt"]
        Notification["Notification<br/>System notification"]
    end
    
    subgraph "Agent Lifecycle"
        SubagentStart["SubagentStart<br/>Agent spawns"]
        SubagentStop["SubagentStop<br/>Agent completes"]
        Stop["Stop<br/>Response completes"]
        StopFailure["StopFailure<br/>API/Auth error"]
    end
    
    subgraph "Agent Teams (Experimental)"
        TeammateIdle["TeammateIdle<br/>Teammate idle"]
        TaskCreated["TaskCreated<br/>New team task"]
        TaskCompleted["TaskCompleted<br/>Task done"]
    end
    
    subgraph "Context & Workspace"
        PreCompact["PreCompact<br/>Before compact"]
        PostCompact["PostCompact<br/>After compact"]
        InstructionsLoaded["InstructionsLoaded<br/>Rules loaded"]
        FileChanged["FileChanged<br/>Watched file change"]
        WorktreeCreate["WorktreeCreate<br/>Worktree created"]
        WorktreeRemove["WorktreeRemove<br/>Worktree removed"]
    end
    
    SessionStart --> UserPromptSubmit
    UserPromptSubmit --> PreToolUse
    PreToolUse --> PermissionRequest
    PermissionRequest --> PostToolUse
    PreToolUse --> PostToolUseFailure
    PostToolUse --> Stop
    PostToolUseFailure --> Stop
    Stop --> SubagentStop
    SubagentStart --> PreToolUse
```

Sources: [[.claude/hooks/HOOKS-README.md:4-37]](), [[.claude/settings.json:86-279]]()

---

## Complete Hook Reference Table

| # | Hook Event | Description | Options / Context |
|:-:|------------|-------------|-------------------|
| 1 | `PreToolUse` | Runs before tool calls (can block them) | `async`, `timeout: 5000`, `tool_use_id` |
| 2 | `PermissionRequest` | Runs when Claude requests user permission | `async`, `timeout: 5000`, `permission_suggestions` |
| 3 | `PostToolUse` | Runs after tool calls complete successfully | `async`, `timeout: 5000`, `tool_response`, `tool_use_id` |
| 4 | `PostToolUseFailure` | Runs after tool calls fail | `async`, `timeout: 5000`, `error`, `is_interrupt`, `tool_use_id` |
| 5 | `UserPromptSubmit` | Runs when user submits a prompt | `async`, `timeout: 5000`, `prompt` |
| 6 | `Notification` | Runs when Claude sends notifications | `async`, `timeout: 5000`, `notification_type`, `message`, `title` |
| 7 | `Stop` | Runs when Claude finishes responding | `async`, `timeout: 5000`, `last_assistant_message`, `stop_hook_active` |
| 8 | `SubagentStart` | Runs when subagent tasks start | `async`, `timeout: 5000`, `agent_id`, `agent_type` |
| 9 | `SubagentStop` | Runs when subagent tasks complete | `async`, `timeout: 5000`, `agent_id`, `agent_type`, `last_assistant_message` |
| 10 | `PreCompact` | Runs before a compact operation | `async`, `timeout: 5000`, `once`, `compact_trigger` |
| 11 | `PostCompact` | Runs after a compact operation | `async`, `timeout: 5000`, `compact_trigger` |
| 12 | `SessionStart` | Runs when starting/resuming a session | `async`, `timeout: 5000`, `once`, `agent_type`, `model`, `source` |
| 13 | `SessionEnd` | Runs when session ends | `async`, `timeout: 5000`, `once`, `reason` |
| 14 | `Setup` | Runs during `/setup`, `--init`, or `--maintenance` | `async`, `timeout: 30000` [[.claude/hooks/HOOKS-README.md:45]]() |
| 15 | `TeammateIdle` | Teammate agent becomes idle (Experimental) | `async`, `timeout: 5000`, `teammate_name`, `team_name` |
| 16 | `TaskCreated` | New task via TaskCreate tool (Experimental) | `async`, `timeout: 5000`, `task_id`, `task_subject` |
| 17 | `TaskCompleted` | Background task completes (Experimental) | `async`, `timeout: 5000`, `task_id`, `task_subject` |
| 18 | `ConfigChange` | Configuration file changes during session | `async`, `timeout: 5000`, `file_path`, `config_source` |
| 19 | `WorktreeCreate` | VCS worktree isolation creation | `async`, `timeout: 5000`, `worktree_path`, `isolation_reason` |
| 20 | `WorktreeRemove` | VCS worktree isolation removal | `async`, `timeout: 5000`, `worktree_path`, `removal_reason` |
| 21 | `InstructionsLoaded` | CLAUDE.md or rules loaded | `async`, `timeout: 5000`, `file_path`, `memory_type`, `load_reason` |
| 22 | `Elicitation` | MCP server requests user input | `async`, `timeout: 5000`, `server_name`, `tool_name`, `elicitation_schema` |
| 23 | `ElicitationResult` | After user responds to MCP elicitation | `async`, `timeout: 5000`, `server_name`, `tool_name`, `user_response` |
| 24 | `StopFailure` | Turn ends due to API/Auth error | `async`, `timeout: 5000`, `error_type`, `error_message` |
| 25 | `CwdChanged` | Working directory changes during session | `async`, `timeout: 5000`, `old_cwd`, `new_cwd` |
| 26 | `FileChanged` | Watched files change (requires `matcher`) | `async`, `timeout: 5000`, `file_path`, `changed_reason` |
| 27 | `PermissionDenied` | Auto-mode classifier denies tool call | `async`, `timeout: 5000`, `tool_name`, `reason` |

**Note:** Hooks 15-17 (`TeammateIdle`, `TaskCreated`, and `TaskCompleted`) require the experimental agent teams feature enabled via `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` [[.claude/hooks/HOOKS-README.md:37]]().

Sources: [[.claude/hooks/HOOKS-README.md:4-35]](), [[.claude/settings.json:86-279]](), [[.claude/hooks/HOOKS-README.md:45]]()

---

## Hook Implementation & Data Flow

### The Unified Handler Pattern

In this codebase, all hooks are routed through a single Python script: `.claude/hooks/scripts/hooks.py`. This script acts as a dispatcher, mapping the hook event name provided via stdin to specific audio feedback and logging actions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User interaction"]
        Tool["Claude tool use"]
        Agent["Subagent lifecycle"]
    end

    subgraph "Code Entity Space"
        Settings[".claude/settings.json"]
        Handler[".claude/hooks/scripts/hooks.py"]
        Config[".claude/hooks/config/hooks-config.json"]
        Audio["Platform Audio Player<br/>(afplay / paplay / winsound)"]
    end

    User -- "Triggers event" --> Settings
    Settings -- "Executes command" --> Handler
    Handler -- "Reads status" --> Config
    Handler -- "Detects Platform" --> Audio
```

Sources: [[.claude/settings.json:86-279]](), [[.claude/hooks/scripts/hooks.py:1-71]]()

### Key Implementation Details

1.  **Platform Detection:** The `get_audio_player()` function in `hooks.py` identifies the OS (Darwin, Linux, Windows) and selects the appropriate binary (e.g., `afplay` for macOS, `paplay` for Linux) [[.claude/hooks/scripts/hooks.py:79-122]]().
2.  **Sound Mapping:** The script uses `HOOK_SOUND_MAP` and `AGENT_HOOK_SOUND_MAP` to associate all 27 events with specific audio folders in `.claude/hooks/sounds/` [[.claude/hooks/scripts/hooks.py:31-71]]().
3.  **Special Handling:** `BASH_PATTERNS` allows detecting specific commands (like `git commit`) within a `PreToolUse` event to play context-specific sounds [[.claude/hooks/scripts/hooks.py:73-77]]().
4.  **Configuration Overrides:** The script respects `hooks-config.json` to allow developers to disable specific sounds without modifying the main settings [[.claude/hooks/config/hooks-config.json:1-30]]().

---

## Agent-Specific Hook Support

While the global session supports all 27 hooks, agents defined via frontmatter support a subset of **6 hooks** that fire within the agent's lifecycle [[.claude/hooks/HOOKS-README.md:46]](). These are mapped to agent-specific sound folders in the handler [[.claude/hooks/scripts/hooks.py:64-71]]().

| Agent Hook | Trigger Condition |
|------------|-------------------|
| `PreToolUse` | Before the agent executes a tool call |
| `PostToolUse` | After an agent's tool call succeeds |
| `PermissionRequest` | When the agent needs user permission |
| `PostToolUseFailure` | When an agent's tool call fails |
| `Stop` | When the agent finishes its response |
| `SubagentStop` | When a sub-subagent finishes |

Sources: [[.claude/hooks/HOOKS-README.md:46]](), [[.claude/hooks/scripts/hooks.py:10-13]](), [[.claude/hooks/scripts/hooks.py:64-71]]()

---

## Hook Configuration Structure

### settings.json Configuration

Hooks are configured as an array of objects under the event name. This allows for multiple independent handlers for a single event.

```json
"PreToolUse": [
  {
    "hooks": [
      {
        "type": "command",
        "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/scripts/hooks.py",
        "timeout": 5000,
        "async": true,
        "statusMessage": "PreToolUse"
      }
    ]
  }
]
```

Sources: [[.claude/settings.json:87-99]]()

### Audio Feedback Implementation

The repository includes pre-rendered audio files for various events to provide non-visual feedback during long-running agentic workflows.

```mermaid
graph LR
    subgraph "Audio Assets"
        PC_MP3[".claude/hooks/sounds/precompact/precompact.mp3"]
        PC_WAV[".claude/hooks/sounds/precompact/precompact.wav"]
    end

    Handler[".claude/hooks/scripts/hooks.py"] --> |"play_sound()"| PC_MP3
    Handler --> |"Windows fallback"| PC_WAV
```

Sources: [[.claude/hooks/scripts/hooks.py:124-191]](), [[.claude/hooks/sounds/precompact/precompact.mp3:1]](), [[.claude/hooks/sounds/precompact/precompact.wav:1]]()

---

## Codex CLI Hooks Comparison

Codex CLI integration uses a subset of hooks with a similar implementation pattern but different configuration files.

| Codex Hook | Description |
|------------|-------------|
| `SessionStart` | Injects context (date, git branch) and plays sound |
| `PreToolUse` | Runs before tool execution |
| `PermissionRequest` | Runs during sensitive operation approval |
| `PostToolUse` | Runs after tool completion |
| `Stop` | Runs when session ends |
| `UserPromptSubmit` | Runs on user prompt submission |
| `PreCompact` | Runs before context compaction |
| `PostCompact` | Runs after context compaction |

Sources: [[.claude/hooks/HOOKS-README.md:4-35]]()

---

## Troubleshooting Hooks

1.  **Python Requirement:** All hook scripts in this repository require **Python 3** [[.claude/hooks/HOOKS-README.md:50-61]]().
2.  **Global Disable:** You can disable all hooks by setting `"disableAllHooks": true` in `.claude/settings.json` or `settings.local.json` [[.claude/settings.json:2]]().
3.  **Permissions:** If a hook blocks a tool, check the `PreToolUse` logic. Hooks can return a `permissionDecision` of `"allow"`, `"deny"`, or `"ask"`.
4.  **Logging:** In this implementation, set `"disableLogging": false` in `.claude/hooks/config/hooks-config.json` to debug hook execution flow [[.claude/hooks/config/hooks-config.json:29]]().

Sources: [[.claude/hooks/HOOKS-README.md:50-95]](), [[.claude/hooks/config/hooks-config.json:1-30]]()

---

# Page: Settings Fields Reference

# Settings Fields Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



This page provides an alphabetical reference of all configuration fields available in Claude Code's `settings.json` files. Each field is documented with its type, default value, applicable scope, and description based on the v2.1.145 implementation.

For information about settings hierarchy and precedence rules, see **Settings Hierarchy (4.1)**. For configuration of specific subsystems like permissions or sandbox, see **Permissions System (4.2)** and **Sandbox Security (4.3)**. For environment variables configurable via the `env` field, see **Environment Variables (4.4)**.

## Field Organization

Claude Code settings are organized into major functional categories. Settings files can contain any combination of these fields, merged according to the five-level hierarchy [best-practice/claude-settings.md:32-42]().

**Title: Settings File Structure**
```mermaid
graph TB
    subgraph "Settings_File_Structure"
        Root["settings.json"]
        
        Core["Core_Configuration<br/>model, agent, language"]
        Auth["Authentication<br/>apiKeyHelper, forceLoginMethod"]
        Perms["Permissions<br/>permissions.*, defaultMode"]
        Sandbox["Sandbox<br/>sandbox.*"]
        MCP["MCP_Servers<br/>enableAllProjectMcpServers"]
        Plugins["Plugins<br/>enabledPlugins, extraKnownMarketplaces"]
        Hooks["Hooks<br/>hooks, disableAllHooks"]
        Model["Model_Configuration<br/>modelOverrides, availableModels"]
        Display["Display_&_UX<br/>statusLine, spinnerVerbs"]
        Memory["Memory_&_Plans<br/>plansDirectory, autoMemoryDirectory"]
        Cloud["Cloud_Credentials<br/>awsAuthRefresh, otelHeadersHelper"]
        Env["Environment_Variables<br/>env"]
        
        Root --> Core
        Root --> Auth
        Root --> Perms
        Root --> Sandbox
        Root --> MCP
        Root --> Plugins
        Root --> Hooks
        Root --> Model
        Root --> Display
        Root --> Memory
        Root --> Cloud
        Root --> Env
    end
```
Sources: [best-practice/claude-settings.md:6-33](), [best-practice/claude-settings.md:71-125](), [best-practice/claude-settings.md:182-209](), [best-practice/claude-settings.md:341-367](), [.claude/settings.json:1-85]()

## Settings Scope Legend

Each setting has a scope that determines where it can be defined. Managed settings are organization-enforced via MDM, Registry, or specific file paths and cannot be overridden by users [best-practice/claude-settings.md:44-51]().

| Scope | Meaning | File Locations |
|-------|---------|----------------|
| **Any** | Can be defined at any hierarchy level | Managed, user, project, local, CLI args |
| **Project** | Project settings only | `.claude/settings.json` |
| **User** | User settings only | `~/.claude/settings.json` |
| **Managed** | Managed settings only | MDM/Registry/managed-settings.json |
| **Not Project** | Cannot be defined in project settings | User, local, managed, CLI args |

Sources: [best-practice/claude-settings.md:34-51]()

## Complete Field Reference

### Core Configuration Fields

| Field | Type | Default | Scope | Description |
|-------|------|---------|-------|-------------|
| `$schema` | string | - | Any | JSON Schema URL for IDE validation: `"https://json.schemastore.org/claude-code-settings.json"` [best-practice/claude-settings.md:77-77]() |
| `agent` | string | - | Any | Default agent name from `.claude/agents/` for main conversation [best-practice/claude-settings.md:79-79]() |
| `alwaysThinkingEnabled` | boolean | `false` | Any | Enable extended thinking by default for all sessions [best-practice/claude-settings.md:85-85]() |
| `autoUpdatesChannel` | string | `"latest"` | Any | Release channel: `"stable"` or `"latest"` [best-practice/claude-settings.md:83-83]() |
| `cleanupPeriodDays` | number | `30` | Any | Days before inactive sessions/transcripts are deleted. Minimum 1. Covers `~/.claude/tasks/`, `shell-snapshots/`, and `backups/` [best-practice/claude-settings.md:82-82]() |
| `defaultShell` | string | `"bash"` | Any | Default shell for interactive `!` commands (`bash` or `powershell`) [best-practice/claude-settings.md:89-89]() |
| `disableDeepLinkRegistration` | string | - | Any | Set to `"disable"` to prevent `claude-cli://` protocol handler registration [best-practice/claude-settings.md:94-94]() |
| `disableSkillShellExecution` | boolean | `false` | Any | Disable inline shell execution in skills and plugin commands [best-practice/claude-settings.md:98-98]() |
| `fastModePerSessionOptIn` | boolean | `false` | Any | Require users to opt in to fast mode each session [best-practice/claude-settings.md:88-88]() |
| `includeGitInstructions` | boolean | `true` | Any | Include built-in commit/PR workflow instructions and git status in system prompt [best-practice/claude-settings.md:90-90]() |
| `language` | string | `"english"` | Any | Claude's preferred response language and terminal tab title [best-practice/claude-settings.md:80-80]() |
| `minimumVersion` | string | - | Any | Prevent auto-updater from downgrading below a specific version [best-practice/claude-settings.md:84-84]() |
| `model` | string | `"default"` | Any | Model override: `"sonnet"`, `"opus"`, `"haiku"`, or full model ID [best-practice/claude-settings.md:78-78]() |
| `showClearContextOnPlanAccept` | boolean | `false` | Any | Restore the "clear context" option on plan accept screen [best-practice/claude-settings.md:92-92]() |
| `showThinkingSummaries` | boolean | `false` | Any | Show extended thinking summaries in interactive sessions [best-practice/claude-settings.md:95-95]() |
| `skipWebFetchPreflight` | boolean | `false` | Any | Skip WebFetch blocklist check before fetching URLs [best-practice/claude-settings.md:86-86]() |
| `teammateMode` | string | `"auto"` | Any | Agent team display mode: `"auto"`, `"in-process"`, `"tmux"` [changelog/best-practice/claude-settings/changelog.md:37-37]() |
| `viewMode` | string | - | Any | Default transcript view mode: `"default"`, `"verbose"`, or `"focus"` [best-practice/claude-settings.md:93-93]() |

Sources: [best-practice/claude-settings.md:71-98](), [changelog/best-practice/claude-settings/changelog.md:37-37]()

### Permissions Fields

**Title: Permissions Object Structure**
```mermaid
graph TB
    subgraph "Permissions_Object_Structure"
        PermsRoot["permissions"]
        
        Allow["allow: string[]<br/>Auto-approve rules"]
        Ask["ask: string[]<br/>Prompt for confirmation"]
        Deny["deny: string[]<br/>Block access"]
        AddDirs["additionalDirectories: string[]<br/>Extra accessible paths"]
        DefMode["defaultMode: string<br/>Initial permission mode"]
        DisableBypass["disableBypassPermissionsMode: string<br/>Prevent activation"]
        
        PermsRoot --> Allow
        PermsRoot --> Ask
        PermsRoot --> Deny
        PermsRoot --> AddDirs
        PermsRoot --> DefMode
        PermsRoot --> DisableBypass
    end
```

| Field | Type | Default | Scope | Description |
|-------|------|---------|-------|-------------|
| `permissions.allow` | array | `[]` | Any | Rules allowing tool use without prompting [.claude/settings.json:4-30]() |
| `permissions.ask` | array | `[]` | Any | Rules requiring user confirmation [.claude/settings.json:32-55]() |
| `permissions.deny` | array | `[]` | Any | Rules blocking tool use (highest precedence) [.claude/settings.json:31-31]() |
| `permissions.additionalDirectories` | array | `[]` | Any | Extra directories Claude can access beyond project root [best-practice/claude-settings.md:197-197]() |
| `permissions.defaultMode` | string | - | Any | Default permission mode (e.g., `acceptEdits`, `dontAsk`) [best-practice/claude-settings.md:198-198]() |
| `permissions.disableBypassPermissionsMode` | string | - | Any | Set to `"disable"` to prevent bypass mode activation [best-practice/claude-settings.md:199-199]() |
| `allowManagedPermissionRulesOnly` | boolean | `false` | Managed | Only managed permission rules apply [changelog/best-practice/claude-settings/changelog.md:38-38]() |
| `allow_remote_sessions` | boolean | `true` | Managed | Allow Remote Control and web sessions [changelog/best-practice/claude-settings/changelog.md:56-56]() |

Sources: [.claude/settings.json:3-56](), [best-practice/claude-settings.md:182-209](), [changelog/best-practice/claude-settings/changelog.md:38-38](), [changelog/best-practice/claude-settings/changelog.md:56-56]()

### Sandbox Fields

| Field | Type | Default | Scope | Description |
|-------|------|---------|-------|-------------|
| `sandbox.enabled` | boolean | `false` | Any | Enable bash command sandboxing [best-practice/claude-settings.md:345-345]() |
| `sandbox.autoAllowBashIfSandboxed` | boolean | `true` | Any | Auto-approve bash when sandboxed [best-practice/claude-settings.md:346-346]() |
| `sandbox.excludedCommands` | array | `[]` | Any | Commands to run outside sandbox [best-practice/claude-settings.md:347-347]() |
| `sandbox.allowUnsandboxedCommands` | boolean | `true` | Any | Allow `dangerouslyDisableSandbox` flag [best-practice/claude-settings.md:348-348]() |
| `sandbox.enableWeakerNetworkIsolation` | boolean | `false` | Any | (macOS only) Allow access to system TLS trust [best-practice/claude-settings.md:351-351]() |
| `sandbox.network.allowedDomains` | array | `[]` | Any | Network domain allowlist for sandbox [best-practice/claude-settings.md:353-353]() |
| `sandbox.network.allowManagedDomainsOnly` | boolean | `false` | Managed | Only allow domains in managed allowlist [best-practice/claude-settings.md:357-357]() |
| `sandbox.filesystem.allowWrite` | array | `[]` | Any | Path prefixes where write is allowed [best-practice/claude-settings.md:359-359]() |
| `sandbox.filesystem.denyWrite` | array | `[]` | Any | Path prefixes where write is denied [best-practice/claude-settings.md:360-360]() |
| `sandbox.filesystem.denyRead` | array | `[]` | Any | Path prefixes where read is denied [best-practice/claude-settings.md:361-361]() |

Sources: [best-practice/claude-settings.md:341-367](), [changelog/best-practice/claude-settings/changelog.md:41-41]()

### Model Configuration Fields

**Title: Model Selection and Resolution Flow**
```mermaid
graph TB
    subgraph "Model_Selection_Flow"
        UserSetting["model_field<br/>sonnet/opus/haiku"]
        AvailableModels["availableModels<br/>Restrict_picker_choices"]
        ModelOverrides["modelOverrides<br/>Map_to_provider_IDs"]
        
        EnvModel["ANTHROPIC_MODEL<br/>env_override"]
        EnvHaiku["ANTHROPIC_DEFAULT_HAIKU_MODEL"]
        EnvSonnet["ANTHROPIC_DEFAULT_SONNET_MODEL"]
        EnvOpus["ANTHROPIC_DEFAULT_OPUS_MODEL"]
        
        UserSetting --> ModelOverrides
        AvailableModels --> UserSetting
        EnvModel -.-> UserSetting
        EnvHaiku -.-> ModelOverrides
        EnvSonnet -.-> ModelOverrides
        EnvOpus -.-> ModelOverrides
        
        FinalModel["Resolved_Model_ID"]
        ModelOverrides --> FinalModel
    end
```

| Field | Type | Default | Scope | Description |
|-------|------|---------|-------|-------------|
| `availableModels` | array | - | Any | Restrict which models users can select via `/model` [best-practice/claude-settings.md:87-87]() |
| `modelOverrides` | object | - | Any | Map model IDs to provider-specific IDs (e.g. Bedrock ARNs) [changelog/best-practice/claude-settings/changelog.md:55-55]() |

Sources: [best-practice/claude-settings.md:409-417](), [changelog/best-practice/claude-settings/changelog.md:55-55]()

### Memory & Directory Fields

| Field | Type | Default | Scope | Description |
|-------|------|---------|-------|-------------|
| `autoMemoryDirectory` | string | - | Not Project | Custom directory for auto-memory storage [changelog/best-practice/claude-settings/changelog.md:61-61]() |
| `plansDirectory` | string | `~/.claude/plans` | Any | Directory where `/plan` outputs are stored [.claude/settings.json:69-69]() |

Sources: [.claude/settings.json:69-69](), [changelog/best-practice/claude-settings/changelog.md:40-40](), [changelog/best-practice/claude-settings/changelog.md:61-61]()

### Hooks Configuration Fields

| Field | Type | Default | Scope | Description |
|-------|------|---------|-------|-------------|
| `hooks` | object | - | Any | Configuration object mapping 27 event types to hook arrays [.claude/settings.json:86-264]() |
| `disableAllHooks` | boolean | `false` | Any | Global toggle to disable all hook execution [.claude/settings.json:2-2]() |

Sources: [.claude/settings.json:2-264](), [.claude/hooks/HOOKS-README.md:4-35]()

## Field Validation & Merging Behavior

**Title: Settings Merge Precedence**
```mermaid
graph TB
    subgraph "Settings_Merge_Rules"
        Managed["Managed_Settings<br/>Absolute_priority"]
        CLI["CLI_Arguments<br/>Session_override"]
        Local["settings.local.json<br/>Personal_project"]
        Project["settings.json<br/>Team_shared"]
        User["~/.claude/settings.json<br/>Global_defaults"]
        
        Managed --> Merger["Settings_Merger"]
        CLI --> Merger
        Local --> Merger
        Project --> Merger
        User --> Merger
        
        Merger --> Arrays["Array_Fields<br/>Concatenated_&_deduplicated"]
        Merger --> Objects["Object_Fields<br/>Deep_merged"]
        Merger --> Primitives["Primitive_Fields<br/>Higher_priority_wins"]
        
        Arrays --> Runtime["Runtime_Configuration"]
        Objects --> Runtime
        Primitives --> Runtime
        
        DenyRules["Deny_Rules<br/>Highest_safety_precedence"]
        DenyRules -.->|"Safety_Priority"| Runtime
    end
```

**Merge Behavior by Type:**

| Field Type | Merge Strategy | Example |
|------------|----------------|---------|
| **Arrays** | Concatenated and deduplicated across all levels [best-practice/claude-settings.md:67-67]() | `permissions.allow`, `sandbox.excludedCommands` |
| **Objects** | Deep merged with higher priority values overriding [best-practice/claude-settings.md:49-49]() | `sandbox`, `hooks`, `attribution` |
| **Primitives** | Higher priority level wins completely [best-practice/claude-settings.md:49-49]() | `model`, `language`, `cleanupPeriodDays` |
| **Deny Rules** | Always have safety precedence regardless of source [best-practice/claude-settings.md:65-65]() | `permissions.deny` cannot be overridden by `allow` |

Sources: [best-practice/claude-settings.md:32-68]()

---

# Page: Advanced Tool Use Patterns

# Advanced Tool Use Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [reports/claude-agent-sdk-vs-cli-system-prompts.md](reports/claude-agent-sdk-vs-cli-system-prompts.md)
- [reports/claude-global-vs-project-settings.md](reports/claude-global-vs-project-settings.md)
- [reports/claude-in-chrome-v-chrome-devtools-mcp.md](reports/claude-in-chrome-v-chrome-devtools-mcp.md)
- [reports/claude-skills-for-larger-mono-repos.md](reports/claude-skills-for-larger-mono-repos.md)

</details>



This page documents the API-level advanced tool use features released with Opus/Sonnet 4.6, focusing on programmatic orchestration, dynamic tool management, and token optimization strategies within the Claude Code ecosystem.

## Overview

Advanced tool use patterns in Claude Code allow for more sophisticated interactions between the model and the local environment. These patterns move beyond simple request-response cycles to include programmatic discovery, dynamic filtering of available capabilities, and optimized token usage for high-scale agentic workflows.

### Key Features
*   **Programmatic Tool Calling (PTC):** Direct invocation of tools via structured API calls rather than natural language descriptions, supported by the modular system prompt architecture [reports/claude-agent-sdk-vs-cli-system-prompts.md:22-37]().
*   **Dynamic Filtering:** Real-time restriction of available tools based on session state, permissions (e.g., `permissionMode`), or security context [best-practice/claude-settings.md:58-60]().
*   **Tool Search Tool:** A meta-tool mechanism that allows Claude to discover capabilities across a large library of available tools without loading all definitions into context.
*   **Token Savings:** Optimized schemas and conditional loading that reduce the base system prompt overhead (e.g., base prompt is only ~269 tokens) [reports/claude-agent-sdk-vs-cli-system-prompts.md:24-28]().

---

## Programmatic Tool Calling (PTC)

Programmatic Tool Calling allows Claude to interact with tools using a more rigid, high-performance interface. This is particularly useful for subagents and background tasks where speed and reliability are prioritized over conversational flexibility.

### Data Flow: PTC Execution
The following diagram illustrates the flow from a user prompt to a programmatic tool execution within the `general-purpose` agent.

**PTC Execution Logic**
```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Agent (general-purpose)"
    participant T as "ToolRegistry"
    participant E as "Executor (Bash/JS)"

    U->>A: "Execute complex refactor"
    A->>T: "Lookup tools (Write, Read, Edit, Bash)"
    T-->>A: "Return tool definitions"
    A->>A: "Plan execution steps"
    A->>E: "Programmatic Call: Edit({path: '...', changes: '...'})"
    E-->>A: "Return JSON Result"
    A->>U: "Refactor complete"
```
Sources: [reports/claude-agent-sdk-vs-cli-system-prompts.md:22-37](), [reports/claude-agent-sdk-vs-cli-system-prompts.md:69-80]()

---

## Dynamic Filtering and Tool Search

To manage large numbers of tools (e.g., in monorepos or with many MCP servers) without exhausting the context window, Claude Code employs dynamic filtering and a "Tool Search" meta-tool.

### Tool Discovery Mechanism
Claude Code uses a multi-layered approach to tool availability:
1.  **Always-on Tools:** Core tools like `Write`, `Read`, and `Bash` are always included in the base tool instructions [reports/claude-agent-sdk-vs-cli-system-prompts.md:29-32]().
2.  **Conditional Tools:** Tools loaded based on project context or active features (e.g., `TaskCreate`, `TaskList`, and `TaskUpdate` for the tasks system) [reports/claude-global-vs-project-settings.md:158-163]().
3.  **Searchable Tools:** Tools available in the library or via MCP but not currently in context.

### Tool Management Architecture
This diagram bridges the "Natural Language Space" (User Intent) to the "Code Entity Space" (Tool Registry and MCP Servers).

**Context-Aware Tool Resolution**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        INT["User Intent: 'Analyze performance'"]
    end

    subgraph "Claude-Code-Logic"
        TS["ToolSearch Tool"]
        FILTER["Dynamic Filter (permissionMode)"]
    end

    subgraph "Code-Entity-Space"
        M["MCP Server: Chrome DevTools"]
        P["Plugin: Performance Profiler"]
        B["Built-in: Bash"]
        T["Tasks System (TaskCreate)"]
    end

    INT --> TS
    TS --> M
    TS --> P
    FILTER -.->|"Restricts"| B
    FILTER -.->|"Restricts"| M
    FILTER -.->|"Restricts"| T
```
Sources: [reports/claude-in-chrome-v-chrome-devtools-mcp.md:63-82](), [best-practice/claude-settings.md:58-60](), [reports/claude-global-vs-project-settings.md:158-163]()

---

## Token Savings and Availability

The 4.6 model series introduces significant optimizations in how tool definitions are handled, resulting in lower latency and higher context efficiency.

### Token Impact Comparison
The modular architecture allows Claude Code to load only what is necessary for the current task.

| Feature | Base Token Cost | Context Impact (200k) | Availability |
| :--- | :--- | :--- | :--- |
| **Base System Prompt** | ~269 tokens | 0.13% | All Models |
| **Core Toolset** | ~1.2k tokens | 0.6% | All Models |
| **Full MCP (DevTools)** | ~19.0k tokens | 9.5% | Sonnet/Opus 4.6 |
| **Playwright MCP** | ~13.7k tokens | 6.8% | Sonnet/Opus 4.6 |
| **Claude in Chrome** | ~15.4k tokens | 7.7% | Sonnet/Opus 4.6 |

Sources: [reports/claude-agent-sdk-vs-cli-system-prompts.md:24-37](), [reports/claude-in-chrome-v-chrome-devtools-mcp.md:187-202]()

---

## Implementation Patterns

### 1. The "Task" Pattern
Introduced in v2.1.16, the Tasks system uses a specialized toolset (`TaskCreate`, `TaskGet`, `TaskUpdate`, `TaskList`) to manage state across sessions [reports/claude-global-vs-project-settings.md:150-163](). This ensures task state is auditable and version-controllable at `~/.claude/tasks/` [reports/claude-global-vs-project-settings.md:152-154]().

### 2. The "Nested Skill" Pattern
In monorepos, Claude Code uses automatic discovery from nested `.claude/skills/` directories [reports/claude-skills-for-larger-mono-repos.md:29-31](). Full skill content is only loaded when invoked, saving significant context tokens during the discovery phase [reports/claude-skills-for-larger-mono-repos.md:93-98]().

### 3. MCP Orchestration
Claude Code coordinates between local tools and remote MCP servers. When a user requests a browser-based task, the system determines whether to use the `Chrome DevTools MCP`, `Claude in Chrome`, or `Playwright MCP` based on the required depth of inspection and token efficiency [reports/claude-in-chrome-v-chrome-devtools-mcp.md:122-142]().

**MCP Orchestration Flow**
```mermaid
graph LR
    subgraph "Session"
        C["Claude CLI"]
    end

    subgraph "Orchestrator"
        H["Hooks (PreToolUse)"]
        S["Settings (mcpServers)"]
    end

    subgraph "Tools"
        P["Playwright (21 tools)"]
        D["DevTools (26 tools)"]
    end

    C --> H
    H --> S
    S --> P
    S --> D
```
Sources: [reports/claude-in-chrome-v-chrome-devtools-mcp.md:61-118](), [reports/claude-global-vs-project-settings.md:64](), [best-practice/claude-settings.md:31]()

---

## Best Practices for Advanced Tool Use

1.  **Restrict Tool Access:** Use `permissions.allow` and `deny` rules in `settings.json` to control tool access across different scopes. `deny` rules always have highest safety precedence [best-practice/claude-settings.md:58-60]().
2.  **Monitor Context Budget:** Skill descriptions are loaded up to a character budget (default 15,000). Use the `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment variable to adjust this for large monorepos [reports/claude-skills-for-larger-mono-repos.md:124-129]().
3.  **Leverage Managed Settings:** For organizational security, use `managed-settings.json` or MDM profiles to enforce tool permissions that cannot be overridden by local users [best-practice/claude-settings.md:38-44]().
4.  **Optimize Monorepo Skills:** Place shared workflows in the root `.claude/skills/` and package-specific patterns in nested directories (e.g., `packages/frontend/.claude/skills/`) to keep context relevant and lean [reports/claude-skills-for-larger-mono-repos.md:132-135]().

Sources: [best-practice/claude-settings.md:32-61](), [reports/claude-skills-for-larger-mono-repos.md:124-142]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/presentation-claude-gemini.md](.claude/agents/presentation-claude-gemini.md)
- [.claude/agents/presentation-vibe-coding.md](.claude/agents/presentation-vibe-coding.md)
- [.claude/commands/weather-orchestrator.md](.claude/commands/weather-orchestrator.md)
- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/rules/presentation.md](.claude/rules/presentation.md)
- [.claude/settings.json](.claude/settings.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)
- [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html](presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html)
- [presentation/assets/concepts/context/context-window.jpeg](presentation/assets/concepts/context/context-window.jpeg)
- [presentation/assets/concepts/context/context.jpg](presentation/assets/concepts/context/context.jpg)
- [presentation/assets/concepts/context/lost-in-the-middle.png](presentation/assets/concepts/context/lost-in-the-middle.png)
- [presentation/assets/concepts/skills/skill-created.jpg](presentation/assets/concepts/skills/skill-created.jpg)
- [presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg](presentation/assets/concepts/workflow/gemini-orchestration-workflow.svg)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the Claude Code ecosystem. It serves as a reference for onboarding engineers to understand the implementation details and architectural patterns of the codebase.

## Terminology

### Agentic Engineering
The transition from "Vibe Coding" (unstructured prompting) to a systematic, multi-agent approach for software development. It involves defining specialized roles, validation gates, and structured memory management to ensure reliability at scale [README.md:2-2](), [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html:120-140]().

### Agent Dumb Zone
A phenomenon where a model's performance degrades as the context window nears its limit (often around 80-90% of the 1M token capacity). Claude Code mitigates this via the `/compact` command and auto-compaction settings [best-practice/claude-settings.md:74-74](), [best-practice/claude-commands.md:63-63]().

### Agent Teams
A pattern where multiple independent Claude Code sessions coordinate via a shared task list or environment. This is contrasted with single-session subagents and can be configured via `teammateMode` (auto, in-process, or tmux) [README.md:65-65](), [changelog/best-practice/claude-settings/changelog.md:37-37](), [changelog/best-practice/concepts/changelog.md:20-20]().

### Auto-Compaction
The automated process of summarizing the conversation history to free up context window space. It is triggered when token usage hits a specific threshold, configurable via settings and environment variables like `CLAUDE_CODE_MAX_OUTPUT_TOKENS` [best-practice/claude-settings.md:74-74](), [changelog/best-practice/claude-settings/changelog.md:39-39]().

### Bash Patterns
The use of the `Bash` tool to execute terminal commands. Claude Code includes specialized handling for these, and security is managed via `permissions.ask` for dangerous commands. Managed settings can also restrict bash via `sandbox.filesystem.allowWrite` [best-practice/claude-settings.md:81-81](), [changelog/best-practice/claude-settings/changelog.md:21-21]().

### bypassPermissions
A high-privilege `permissionMode` that allows a subagent or skill to execute tools without requesting user approval [best-practice/claude-subagents.md:26-26]().

### Checkpointing
An automatic, git-based system that tracks file edits. It allows users to "rewind" the state of the codebase to a previous turn using the `/rewind` command [README.md:34-34](), [best-practice/claude-commands.md:66-66](), [changelog/best-practice/concepts/changelog.md:25-25]().

### Claude Code
The CLI-based agentic environment (`claude.ai/code`) that orchestrates LLMs, tools, and local filesystem access [README.md:1-4]().

### CLAUDE.md
The primary persistent memory file used to provide project-specific instructions, coding standards, and architectural overviews. It is recommended to keep these files under 200 lines to maintain context efficiency [README.md:33-33](), [best-practice/claude-settings.md:81-81]().

### Codex CLI
A complementary tool used in the "Cross-Model Development Workflow" for QA reviews and verification, while Claude Code handles planning and implementation [README.md:36-36](), [changelog/development-workflows/changelog.md:69-69]().

### Command
Simple, user-invoked prompt templates defined in `.claude/commands/*.md`. They are used for workflow orchestration and injecting knowledge into the current context [README.md:25-25](), [best-practice/claude-commands.md:17-35]().

### Context Engineering
The practice of managing the LLM's context window through hierarchical `CLAUDE.md` files, modular rules in `.claude/rules/`, and efficient tool usage to prevent "context bloat" [README.md:33-33]().

### Context Fork
An isolation pattern where a skill or command runs in a fresh, isolated subagent context to prevent polluting the main session's history [best-practice/claude-skills.md:31-31](), [best-practice/claude-commands.md:32-32]().

### Effort Level
A setting that controls the model's reasoning depth (e.g., `low`, `medium`, `high`, `xhigh`, `max`). It can be set globally via `/effort` or overridden per agent/command [best-practice/claude-commands.md:31-31](), [best-practice/claude-subagents.md:33-33](), [best-practice/claude-commands.md:74-74](), [changelog/best-practice/claude-settings/changelog.md:19-19]().

### Extra Usage
A pay-as-you-go billing mechanism that allows users to continue using Claude Code after exhausting their subscription's base capacity, managed via the `/extra-usage` command [best-practice/claude-commands.md:63-63]().

### Fast Mode
A performance-optimized mode for quicker responses, which can be toggled in settings via `fastModePerSessionOptIn` or the `/fast` command [best-practice/claude-settings.md:88-88](), [README.md:52-52](), [changelog/best-practice/concepts/changelog.md:28-28]().

### Goal Command
A long-running task command `/goal` (introduced v2.1.80) that allows Claude to work autonomously toward a specific condition-based objective [best-practice/claude-commands.md:72-72]().

### Harness
The deterministic execution layer comprising agents, skills, hooks, and commands that provides leverage beyond simple prompting [README.md:22-35]().

### Hooks
User-defined handlers (scripts, commands, or agents) that trigger on 17+ lifecycle events such as `PreToolUse`, `SessionStart`, or `SubagentStart`. They run outside the agentic loop [README.md:30-30](), [best-practice/claude-settings.md:20-20]().

### Isolation (Worktree)
A feature that allows subagents to run in a temporary git worktree, preventing them from interfering with the user's active working directory [best-practice/claude-subagents.md:34-34]().

### MCP (Model Context Protocol)
An open protocol that enables Claude Code to connect to external tools, databases, and APIs (e.g., Playwright, Tavily) via a standardized interface [README.md:31-31](), [best-practice/claude-settings.md:21-21]().

### MEMORY.md
Files used for persistent agent memory, typically stored in `~/.claude/projects/<project>/memory/` or project-local directories to maintain state across sessions [README.md:35-35](), [best-practice/claude-subagents.md:31-31]().

### permissionMode
A configuration field defining the safety level for tool execution. Modes include `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, and `plan` [best-practice/claude-subagents.md:26-26](), [changelog/best-practice/claude-subagents/changelog.md:147-147]().

### Plugin
Distributable packages containing bundles of skills, subagents, hooks, and MCP servers. Managed via the `/plugin` command [README.md:32-32](), [best-practice/claude-commands.md:77-77]().

### Power-ups
Interactive lessons (introduced in v2.1.90) that teach Claude Code features like file references, background tasks, and model dialing through the `/powerup` command [README.md:51-51]().

### Programmatic Tool Calling (PTC)
Advanced tool use patterns released with Opus/Sonnet 4.6 that allow for more efficient tool interactions and token savings [best-practice/claude-settings.md:6-6]().

### Progressive Disclosure
An architectural pattern where complex capabilities are hidden behind subagents or skills, only being "disclosed" (loaded into context) when specifically required for a task [best-practice/claude-subagents.md:22-22]().

### Ralph Wiggum Loop
A community-named pattern for autonomous development loops, often associated with the `/loop` command or specialized autonomous plugins [README.md:51-51](), [best-practice/claude-skills.md:46-46]().

### Rolling Window
The 5-hour time frame used to calculate rate limits for subscription plans (Pro/Team) [README.md:60-60]().

### RPI Workflow
A structured Research → Plan → Implement methodology involving validation gates and multi-agent team coordination [README.md:29-29]().

### Rules
Modular, path-scoped instructions stored in `.claude/rules/` that extend the global instructions found in `CLAUDE.md` [README.md:35-35](), [changelog/best-practice/concepts/changelog.md:24-24]().

### Sandbox
A security layer that isolates the LLM's execution environment, restricting filesystem and network access based on `settings.json` configurations [best-practice/claude-settings.md:22-22](), [best-practice/claude-commands.md:55-55]().

### Skill
Configurable, auto-discoverable units of knowledge stored in `.claude/skills/<name>/SKILL.md`. Unlike commands, skills can be preloaded into agents or auto-activated based on file paths [README.md:28-28](), [best-practice/claude-skills.md:17-35]().

### Stochastic Parrot
A term used in AI theory to describe LLMs that predict the next token based on probability without true "understanding"; Claude Code's harness is designed to provide the deterministic grounding needed to overcome this [presentation/2026-04-25-gdg-kolachi-cli-claude-code-gemini/index.html:150-165]().

### Subagent
An autonomous actor running in an isolated context with its own tools, permissions, and memory. Spawned via the `Agent` tool (formerly `Task` tool) [README.md:26-26](), [best-practice/claude-subagents.md:23-23]().

### Task Tool
The legacy name for the `Agent` tool, used to spawn subagents. It remains supported as an alias [best-practice/claude-subagents.md:23-23]().

### Teleport
A concept related to moving context or sessions, specifically the `/desktop` command which allows continuing a session in the Claude Code Desktop app [best-practice/claude-commands.md:83-83]().

### Vibe Coding
Unstructured, prompt-based development without formal engineering constraints. Claude Code encourages moving beyond this toward Agentic Engineering [README.md:2-2]().

### Worktree
A git feature used by Claude Code to create isolated environments for agents to work in, preventing uncommitted changes from being affected [best-practice/claude-subagents.md:34-34]().

---

## Architectural Diagrams

### Context and Memory Flow
This diagram illustrates how Natural Language instructions in `CLAUDE.md` and `Rules` are ingested into the LLM's "Code Entity Space" during a session.

**Instruction Ingestion Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CLAUDE.md"] -- "Global Instructions" --> C["SystemPrompt"]
        B[".claude/rules/*.md"] -- "Path-scoped Rules" --> C
        D["UserPrompt"] -- "Task Description" --> E["ContextWindow"]
    end

    subgraph "CodeEntitySpace"
        C --> E
        E -- "Triggers" --> F["Agent()Tool"]
        E -- "Triggers" --> G["Skill()Tool"]
        F -- "Spawns" --> H["SubagentContext"]
        G -- "Injects" --> I["CurrentContext"]
    end
    
    subgraph "Persistence"
        H -- "Writes" --> J["MEMORY.md"]
        E -- "Checkpoint" --> K["GitRef(Rewind)"]
    end
```
**Sources:** [README.md:24-34](), [best-practice/claude-subagents.md:31-31](), [best-practice/claude-skills.md:17-35](), [changelog/best-practice/concepts/changelog.md:25-25]()

### Orchestration: Command to Agent
The following diagram bridges the user's intent (Slash Command) to the execution of code via specialized agents and tools.

**Orchestration Logic**
```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "/weather-orchestrator(Command)"
    participant A as "weather-agent(Agent)"
    participant S as "weather-fetcher(Skill)"
    participant T as "WebFetch(Tool)"

    U->>C: "Invokes slash command"
    C->>A: "Agent(subagent_type='weather-agent')"
    Note over A: "Preloads Skills via Frontmatter"
    A->>S: "Accesses preloaded instructions"
    S->>T: "WebFetch(url='api.open-meteo.com')"
    T-->>A: "Returns temperature data"
    A-->>C: "Returns summarized result"
    C-->>U: "Displays final output"
```
**Sources:** [best-practice/claude-subagents.md:28-28](), [best-practice/claude-commands.md:33-33](), [best-practice/claude-skills.md:32-32](), [.claude/commands/weather-orchestrator.md:1-20]()

---

## Configuration Reference Table

| Term | Code Pointer | Scope |
| :--- | :--- | :--- |
| **Settings Hierarchy** | [best-practice/claude-settings.md:32-42]() | Managed > CLI > Local > Project > User |
| **Permission Rules** | [best-practice/claude-settings.md:19-19]() | allow, ask, deny |
| **Lifecycle Hooks** | [best-practice/claude-settings.md:20-20]() | PreToolUse, SessionStart, SubagentStart, etc. |
| **Official Agents** | [best-practice/claude-subagents.md:40-49]() | general-purpose, Explore, Plan, statusline-setup, claude-code-guide |
| **Official Skills** | [best-practice/claude-skills.md:38-51]() | simplify, batch, debug, loop, claude-api, fewer-permission-prompts, run, verify |

**Sources:** [best-practice/claude-settings.md:32-51](), [best-practice/claude-subagents.md:40-49](), [best-practice/claude-skills.md:38-51]()
# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



Superpowers is a complete software development methodology for coding agents, built upon a foundation of composable skills and a mandatory instruction protocol [README.md:3-4](). It functions as a multi-platform plugin that provides structured development workflows and AI skills across **Claude Code**, **Antigravity**, **Codex App**, **Codex CLI**, **Cursor**, **Devin CLI**, **Factory Droid**, **Gemini CLI**, **GitHub Copilot CLI**, **Grok Build CLI**, **Kimi Code**, **OpenCode**, **Pi**, **Qwen Code**, **Hermes Agent**, and **Muse** [README.md:10-25]().

The core system version is defined in plugin manifests such as `.claude-plugin/plugin.json:4-4` and is hosted at the primary repository [README.md:1-2]().

Sources: [README.md:1-25](), [.claude-plugin/plugin.json:1-20]()

---

## Core Purpose and Philosophy

The primary objective of Superpowers is to transition AI coding agents from reactive code-writers into systematic software engineers. Instead of immediately generating code upon receiving a prompt, the system enforces a structured "step back" workflow to gather context, extract precise specifications, and obtain user sign-off before implementation [README.md:36-46]().

### The 1% Rule and Meta-Skill
The architecture is anchored by the `using-superpowers` meta-skill. It enforces a strict behavioral discipline where the agent checks for relevant skills prior to executing any task. These skills are treated as mandatory operational frameworks rather than optional suggestions. The instruction priority hierarchy ensures that these skill definitions override default base model heuristics.

### Key Architectural Principles
| Principle | Implementation Mechanism |
| :--- | :--- |
| **Test-Driven Development** | Enforced via the `test-driven-development` skill enforcing RED-GREEN-REFACTOR cycles [README.md:39-42]() |
| **Systematic Debugging** | Replaces ad-hoc guessing with rigorous isolation and root-cause tracing |
| **Complexity Reduction** | Adherence to YAGNI (You Aren't Gonna Need It) and DRY principles [README.md:42-43]() |
| **Workspace Isolation** | Mandatory execution within isolated git worktrees for clean baselines |
| **Plan-Focused Design** | Production of discrete, readable implementation plans prior to execution [README.md:40-42]() |

Sources: [README.md:36-47]()

---

## Multi-Platform Architecture & Integration

Superpowers maintains a single source of truth within the `skills/` directory while supporting diverse AI execution harnesses through platform-specific shims, configuration files, and initialization scripts.

### Platform Integration Mapping

| Platform | Integration Mechanism | Configuration / Entrypoint |
| :--- | :--- | :--- |
| **Claude Code** | Native marketplace/hooks | `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:1-20]() |
| **Antigravity** | Plugin install command | `agy plugin install` [README.md:89-90]() |
| **Codex App** | Official plugin marketplace | Sidebar plugin toggle [README.md:100-102]() |
| **Codex CLI** | Official plugin marketplace | `/plugins` command interface [README.md:111-116]() |
| **Cursor** | Marketplace extension | `/add-plugin superpowers` [README.md:127-127]() |
| **Devin CLI** | Native plugin loader | `devin plugins install` [README.md:137-137]() |
| **Factory Droid** | Marketplace registration | `droid plugin marketplace add` [README.md:151-151]() |
| **Gemini CLI** | Extension system | `gemini extensions install` [README.md:165-165]() |
| **GitHub Copilot CLI** | Marketplace registration | `copilot plugin marketplace add` [README.md:179-179]() |
| **Grok Build CLI** | Official plugin marketplace | `grok plugin install` [README.md:195-195]() |
| **Kimi Code** | Plugin marketplace | `/plugins` manager [README.md:211-211]() |
| **OpenCode** | JavaScript plugin / install prompt | `.opencode/INSTALL.md` [README.md:231-233]() |
| **Pi** | Session-start extension | `pi install` [README.md:238]() |
| **Qwen Code** | Extension system | `qwen extensions install` [README.md:240]() |
| **Hermes Agent** | Native loader | `plugin.yaml` manifest [README.md:24-24]() |
| **Muse** | Native plugin manifest | `muse plugins install` [README.md:25-25]() |

Sources: [README.md:10-235](), [.claude-plugin/plugin.json:1-20]()

---

## Data Flow: Natural Language to Code Entity Mapping

The following diagrams bridge natural language prompt spaces to concrete code entities across skill discovery and workflow execution subsystems.

Title: "Natural Language to Skill Discovery Routing"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_REQ["User Request: Build a feature or fix a bug"]
    end

    subgraph PlatformShims["Platform Integration Layer"]
        CC_HOOK[".claude-plugin/plugin.json"]
        GEM_EXT["gemini-extensions install"]
        OP_CONF[".opencode/INSTALL.md"]
        DEV_LD["devin plugins install"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        INIT_SCRIPT["scripts/initialize-skills.sh"]
        META_SKILL["skills/using-superpowers/SKILL.md"]
        SKILL_LIB["skills/brainstorming/SKILL.md<br/>skills/writing-plans/SKILL.md<br/>skills/subagent-driven-development/SKILL.md"]
    end

    NL_REQ --> CC_HOOK & GEM_EXT & OP_CONF & DEV_LD
    CC_HOOK & GEM_EXT & OP_CONF & DEV_LD --> INIT_SCRIPT
    INIT_SCRIPT --> META_SKILL
    META_SKILL --> SKILL_LIB
```
Sources: [README.md:10-235](), [.claude-plugin/plugin.json:1-20]()

Title: "Interactive Brainstorming and Visual Companion Routing"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_IDEA["User Prompt: Let us brainstorm UI mockups"]
    end

    subgraph PlatformShims["Platform Integration Layer"]
        BS_SKILL["skills/brainstorming/SKILL.md"]
        VC_GUIDE["skills/brainstorming/visual-companion.md"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        START_SRV["scripts/start-server.sh"]
        STATE_DIR[".superpowers/brainstorm/state/events"]
        HTML_FRAG["screen_dir HTML Fragments"]
    end

    NL_IDEA --> BS_SKILL
    BS_SKILL --> VC_GUIDE
    VC_GUIDE --> START_SRV
    START_SRV --> HTML_FRAG
    HTML_FRAG --> STATE_DIR
```
Sources: [skills/brainstorming/visual-companion.md:1-119]()

---

## Technical Implementation Details

### Subagent Workspace Management
Subagent-driven execution uses **plan-scoped workspaces** rather than global shared states. The system isolates execution by resolving a per-plan directory under `.superpowers/sdd/<plan-basename>/` [RELEASE-NOTES.md:56-57](). This prevents cross-session pollution and reduces tool overhead during forensics [RELEASE-NOTES.md:56-57]().

### Native Execution Mode (`executing-plans`)
For mid-tier session models or lightweight changes, `executing-plans` provides inline execution across a unified workspace, concluding with a whole-branch review rather than pausing iteratively between tasks [RELEASE-NOTES.md:31-34]().

### Visual Brainstorming Companion
The `brainstorming` skill can invoke a zero-dependency local web server to display mockups and diagrams [skills/brainstorming/visual-companion.md:1-3](). The server monitors a designated directory for HTML fragments, serves them over an authenticated endpoint, and records user interactions to an event stream file [skills/brainstorming/visual-companion.md:28-29]().

Sources: [RELEASE-NOTES.md:31-34](), [RELEASE-NOTES.md:56-57](), [skills/brainstorming/visual-companion.md:1-119]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page guides you through initial installation and setup of Superpowers across various AI coding agent platforms. Superpowers provides a complete software development methodology built on composable skills and bootstrap instructions that ensure your agent follows structured workflows [README.md:1-5](). Installation integrates the framework with your specific harness, enabling automated TDD, systematic debugging, and subagent-driven workflows [README.md:24-43]().

As a parent page, this section provides a high-level overview of platform installation methods. For detailed step-by-step instructions, marketplace configurations, and troubleshooting for specific harnesses, refer to the child pages:
- [Installing on Claude Code](#2.1)
- [Installing on Cursor](#2.2)
- [Installing on OpenCode](#2.3)
- [Installing on Codex](#2.4)
- [Installing on Gemini CLI](#2.5)
- [Installing on Additional Harnesses](#2.6)

---

## Platform Overview and Installation Methods

Superpowers supports a wide range of platforms via direct plugin installations, marketplace registrations, or native extension loaders [README.md:52-235](). 

| Platform | Install Method | Primary Config / Manifest | Detailed Guide |
|---|---|---|---|
| Claude Code | Official/Dev Marketplace | `plugin.json` | [Installing on Claude Code](#2.1) |
| Cursor | `/add-plugin` command | `hooks-cursor.json` | [Installing on Cursor](#2.2) |
| OpenCode | `opencode.json` install | `INSTALL.md` | [Installing on OpenCode](#2.3) |
| Codex | Native skill discovery | `.codex-plugin/` | [Installing on Codex](#2.4) |
| Gemini CLI | `gemini extensions install` | `gemini-extension.json` | [Installing on Gemini CLI](#2.5) |
| Devin CLI / Hermes / Pi / etc. | Repository / Plugin Manager | `plugin.json` / `plugin.yaml` / `index.ts` | [Installing on Additional Harnesses](#2.6) |

Sources: [README.md:52-235]()

---

## Installation Flow Across Harnesses

The following diagram bridges natural language harness interactions to concrete configuration files and code entities within the Superpowers repository structure:

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CL["Claude Code Plugin Request"]
        CU["Cursor Agent Chat Command"]
        OC["OpenCode Remote Bootstrap"]
        GEM["Gemini Extension Command"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CC_JSON[".claude-plugin/plugin.json"]
        CU_JSON["hooks-cursor.json"]
        OC_MD[".opencode/INSTALL.md"]
        GEM_JSON["gemini-extension.json"]
        BOOT["using-superpowers bootstrap"]
    end

    CL -->|"/plugin install"| CC_JSON
    CU -->|"/add-plugin"| CU_JSON
    OC -->|"Fetch instructions"| OC_MD
    GEM -->|"extensions install"| GEM_JSON

    CC_JSON --> BOOT
    CU_JSON --> BOOT
    OC_MD --> BOOT
    GEM_JSON --> BOOT
```
Sources: [README.md:52-235]()

---

## Skill Activation and Bootstrap Mapping

When a user initiates a session across any supported harness, the bootstrap system injects metadata, compelling the model to apply the "1% rule" to skill discovery [README.md:43]().

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        USER_REQ["User: 'Let's make a react todo list'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BOOTSTRAP["using-superpowers skill check"]
        DISCOVER["find-skills resolution"]
        BRAINSTORM["skills/brainstorming/SKILL.md"]
    end

    USER_REQ --> BOOTSTRAP
    BOOTSTRAP -->|1% Rule Triggered| DISCOVER
    DISCOVER -->|Load Specification| BRAINSTORM
```
Sources: [README.md:3-47]()

---

## Updating Superpowers

Updating your Superpowers installation depends on the harness you use:
- **Claude Code**: `/plugin update superpowers`
- **Devin CLI**: `devin plugins update superpowers` [README.md:136-140]()
- **Gemini CLI**: `gemini extensions update superpowers` [README.md:164-168]()
- **Antigravity / Pi / Hermes / Qwen Code**: Re-run the respective install command to pull the latest repository state [README.md:89-90](), [README.md:217-219]().
- **Factory Droid / GitHub Copilot CLI**: Re-run marketplace add and plugin install commands [README.md:147-155](), [README.md:176-184]().

Sources: [README.md:89-90](), [README.md:136-140](), [README.md:147-155](), [README.md:164-168](), [README.md:176-184](), [README.md:217-219]()

---

# Page: Installing on Claude Code

# Installing on Claude Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



## Purpose and Scope

This page provides detailed installation instructions for the Superpowers plugin on Claude Code. It covers official and community marketplace installation paths, hook execution mechanisms, session initialization, verification protocols, and update procedures. For installation guides on other harnesses, see [Installing on Cursor](#2.2), [Installing on OpenCode](#2.3), or [Installing on Codex](#2.4). For internal details on Claude Code's native hooks, tool configurations, and subagent settings, see [Claude Code Integration](#5.1).

Sources: [README.md:1-82](), [/.claude-plugin/marketplace.json:1-20]()

## Installation Methods

Claude Code supports installation via Anthropic's official marketplace or the Superpowers development marketplace [README.md:56-82](). Both options register the core skills library and configure session lifecycle hooks.

### Official Claude Marketplace

To install the verified plugin from Anthropic's official marketplace [README.md:60-66]():

```bash
/plugin install superpowers@claude-plugins-official
```

### Superpowers Community Marketplace

To register the Superpowers development marketplace and install from it [README.md:68-82]():

```bash
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace
```

The marketplace metadata is defined in `/.claude-plugin/marketplace.json`, which registers the `superpowers` plugin version `7.0.2` and points to the root source directory [/.claude-plugin/marketplace.json:1-20]().

**Installation Flow:**

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserReq[""User initiates plugin installation in Claude Code""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Official[""Official Marketplace claude-plugins-official""]
        Community[""Community Marketplace superpowers-marketplace""]
        MarketJson["".claude-plugin/marketplace.json""]
        PluginRoot[""skills/ and hooks/""]
    end

    UserReq -.-> Official
    UserReq -.-> Community

    Official --> PluginRoot
    Community --> MarketJson
    MarketJson --> PluginRoot
```

Sources: [README.md:56-82](), [/.claude-plugin/marketplace.json:1-20]()

## Plugin Lifecycle and Hooks

When the plugin is installed, Claude Code configures session startup hooks that inject the `using-superpowers` meta-skill into the agent's context window. This injection guarantees that the mandatory skill-check protocol (the 1% rule) is active before the agent processes user prompts.

### Hook Execution and Context Setup

| Component | Role in Lifecycle | Code Pointer |
|---|---|---|
| `using-superpowers` | Enforces skill invocation and priority | [README.md:3-4]() |
| `Skill` tool | Native tool used by the model for skill discovery | [README.md:43-46]() |

**Natural Language to Code Entity Space: Hook Execution**

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        SessionInit[""User starts a new Claude Code session""]
        SkillEnforcement[""Mandatory skill-check enforcement""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MetaSkill[""using-superpowers meta-skill""]
        SkillTool[""Skill tool discovery mechanism""]
    end

    SessionInit -.-> MetaSkill
    SkillEnforcement -.-> SkillTool

    MetaSkill -->|Triggers| SkillTool
```

Sources: [README.md:3-46]()

## Verification and Acceptance Testing

To verify that the plugin is correctly loaded and operational within Claude Code, execute the following command [README.md:56-82]():

```bash
/plugin list
```

### The Acceptance Test

To confirm that the bootstrap and skill discovery mechanisms are active, open a clean session and provide a prompt that triggers the brainstorming workflow:

> Let's make a react todo list

A correctly configured installation will bypass direct code generation and automatically invoke the `brainstorming` skill [README.md:38-41](). If the brainstorming process initiates the visual companion server, Claude Code's default background execution mode is used via `start-server.sh` [skills/brainstorming/visual-companion.md:60-68]().

**Natural Language to Code Entity Space: Verification Flow**

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Prompt[""Let's make a react todo list""]
        Behavior[""Auto-triggering brainstorming workflow""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        BrainstormSkill[""skills/brainstorming/SKILL.md""]
        VisualCompanion[""skills/brainstorming/visual-companion.md""]
        ServerScript[""scripts/start-server.sh""]
    end

    Prompt -.-> BrainstormSkill
    Behavior -.-> VisualCompanion

    BrainstormSkill -->|Invokes| ServerScript
```

Sources: [README.md:38-46](), [skills/brainstorming/visual-companion.md:60-68]()

## Update Process

To update the Superpowers plugin to the latest release in your configured marketplace:

```bash
/plugin update superpowers
```

This updates all underlying skill definitions, references, and hook configurations in the local environment [README.md:43-46]().

Sources: [README.md:43-46]()

---

# Page: Installing on Cursor

# Installing on Cursor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [hooks/hooks-cursor.json](hooks/hooks-cursor.json)

</details>



This document provides step-by-step installation instructions for Superpowers on Cursor IDE. For installation on other platforms, see [Installing on Claude Code](2.1), [Installing on OpenCode](2.3), or [Installing on Codex](2.4).

## Overview

Cursor provides a built-in plugin marketplace that simplifies installation. The Superpowers plugin integrates via Cursor's hook system to inject skill context at session start. Unlike platforms requiring manual git clones, Cursor handles plugin distribution automatically through its marketplace.

**What this installation does:**
- Installs plugin code containing hooks and skills `[.cursor-plugin/plugin.json:1-23]()`
- Registers a hook system via `hooks-cursor.json` to manage lifecycle events `[.cursor-plugin/plugin.json:22]()`
- Makes skills accessible via Cursor's native discovery mechanisms `[.cursor-plugin/plugin.json:21]()`
- Enables automatic skill checking through the mandatory first response protocol defined in the `using-superpowers` meta-skill.

Sources: `[.cursor-plugin/plugin.json:1-23]()`

## Installation Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
    User["User in Cursor Agent Chat"]
    Request["'Let's make a react todo list'"]
    end

    subgraph "Code Entity Space"
    Marketplace["Cursor Plugin Marketplace"]
    PluginDir["Cursor Plugins Directory"]
    PluginJSON[".cursor-plugin/plugin.json"]
    Hooks["hooks/hooks-cursor.json"]
    SkillsDir["skills/ directory"]
    UsingSuperpowers["skills/using-superpowers/SKILL.md"]
    AgentContext["Agent Session Context"]
    end
    
    User -->|"/add-plugin superpowers"| Marketplace
    Marketplace -->|"Downloads plugin"| PluginDir
    PluginDir --> PluginJSON
    PluginJSON -->|"References hooks"| Hooks
    PluginJSON -->|"References skills"| SkillsDir
    SkillsDir --> UsingSuperpowers
    Request -->|"Triggers Skill Check"| AgentContext
    UsingSuperpowers -->|"Injected as context"| AgentContext
```

**Figure: Cursor installation and bootstrap flow from marketplace command to agent context injection**

Sources: `[.cursor-plugin/plugin.json:1-23]()`, `[hooks/hooks-cursor.json:1-10]()`

## Installation Command

Execute this command in Cursor's Agent chat:

```text
/add-plugin superpowers
```

Alternatively, users can search for "superpowers" in the built-in plugin marketplace UI.

Cursor will:
1. Query its marketplace for the `superpowers` plugin `[.cursor-plugin/plugin.json:2]()`
2. Download the plugin to its local environment.
3. Register the plugin's skills and hooks `[.cursor-plugin/plugin.json:21-22]()`
4. Activate the defined hooks for all subsequent sessions `[.cursor-plugin/plugin.json:22]()`

**No additional configuration required.** The plugin is immediately active.

Sources: `[.cursor-plugin/plugin.json:1-23]()`, `[hooks/hooks-cursor.json:1-10]()`

## Plugin Structure

The installed plugin contains these directories and metadata referenced by the manifest `[.cursor-plugin/plugin.json:1-23]()`:

| Component | Path | Purpose |
|-----------|------|---------|
| **Skills** | `./skills/` | Skill definitions in markdown format `[.cursor-plugin/plugin.json:21]()` |
| **Hooks** | `./hooks/hooks-cursor.json` | Lifecycle hooks configuration (camelCase format) `[.cursor-plugin/plugin.json:22]()` |
| **Metadata** | `.cursor-plugin/plugin.json` | Plugin definition and entry points `[.cursor-plugin/plugin.json:1-23]()` |

Sources: `[.cursor-plugin/plugin.json:1-23]()`, `[hooks/hooks-cursor.json:1-10]()`

### Plugin Metadata

The manifest for Cursor defines the entry points for the IDE to discover Superpowers capabilities. Note the use of `hooks-cursor.json` for hook configuration specific to the Cursor environment `[.cursor-plugin/plugin.json:22]()`:

```json
{
  "name": "superpowers",
  "displayName": "Superpowers",
  "version": "7.0.2",
  "skills": "./skills/",
  "hooks": "./hooks/hooks-cursor.json"
}
```

Sources: `[.cursor-plugin/plugin.json:1-23]()`

## Verification Steps

### 1. The Acceptance Test

Start a new Cursor session and send exactly this message:

**Test prompt:**
```text
Let's make a react todo list
```

**Expected behavior:**
- A working integration auto-triggers the `brainstorming` skill before any code is written.
- The agent should identify the need for a structured workflow and tease a spec out of the conversation.

Sources: `[.cursor-plugin/plugin.json:1-23]()`

### 2. Verify Skills Accessibility

Directly request a skill to confirm the skills directory is correctly mapped:

**Test command:**
```text
Show me the test-driven-development skill
```

**Expected behavior:**
- Agent accesses the content in the `skills/` directory `[.cursor-plugin/plugin.json:21]()`.
- Agent displays the skill content, which emphasizes true red/green TDD.

Sources: `[.cursor-plugin/plugin.json:21]()`

## Troubleshooting

### Agent Not Using Skills

**Symptom:** Agent responds to requests without checking for or invoking skills.

**Diagnosis:**
1. Verify plugin installation: Confirm `superpowers` appears in your installed plugins.
2. Check version: Ensure you are on version `7.0.2` `[.cursor-plugin/plugin.json:5]()`.

**Fix:**
- Reinstall plugin: Remove and run `/add-plugin superpowers` again.
- Restart Cursor to ensure the hook system re-initializes.

Sources: `[.cursor-plugin/plugin.json:1-23]()`

### Skill Discovery Failure

**Symptom:** Agent says it cannot find a specific skill like `brainstorming`.

**Diagnosis:** The agent may not be looking in the correct plugin directory or the path mapping in `plugin.json` is not being respected.

**Fix:** Remind the agent that skills are located in the plugin's `skills/` directory as defined in the plugin manifest `[.cursor-plugin/plugin.json:21]()`.

Sources: `[.cursor-plugin/plugin.json:21]()`

## File Mapping Reference

This diagram maps logical components to actual files in the Cursor plugin:

```mermaid
graph LR
    subgraph "Logical Components"
    Manifest["Plugin Manifest"]
    HooksConfig["Hooks Config"]
    SkillsRoot["Skills Root"]
    end

    subgraph "Code Entities"
    PJSON[".cursor-plugin/plugin.json"]
    HJSON["hooks/hooks-cursor.json"]
    SDIR["skills/"]
    B_SKILL["skills/brainstorming/SKILL.md"]
    T_SKILL["skills/test-driven-development/SKILL.md"]
    M_SKILL["skills/using-superpowers/SKILL.md"]
    end
    
    Manifest --- PJSON
    HooksConfig --- HJSON
    SkillsRoot --- SDIR
    
    PJSON -->|"hooks key"| HJSON
    PJSON -->|"skills key"| SDIR
    
    SDIR -->|"contains"| B_SKILL
    SDIR -->|"contains"| T_SKILL
    SDIR -->|"contains"| M_SKILL
```

**Figure: Mapping of logical components to file paths in the Cursor plugin structure**

Sources: `[.cursor-plugin/plugin.json:1-23]()`, `[hooks/hooks-cursor.json:1-10]()`

---

# Page: Installing on OpenCode

# Installing on OpenCode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/INSTALL.md](.opencode/INSTALL.md)
- [docs/README.opencode.md](docs/README.opencode.md)

</details>



This page documents the installation process for Superpowers on [OpenCode.ai](https://opencode.ai). It covers the modern one-line configuration method, the underlying plugin implementation, tool mapping layers, and the automatic skill discovery mechanism.

## Purpose and Scope

The OpenCode integration provides automated setup for Superpowers across OpenCode V1 and V2 environments. It handles plugin registration, skill path discovery without manual symlinks, context injection via runtime hooks, and harness-specific tool mapping.

Sources: [.opencode/INSTALL.md:1-43](), [docs/README.opencode.md:1-38]()

---

## Installation Overview

Superpowers integrates with OpenCode via a JavaScript plugin that automates environment setup. Unlike previous versions that required manual symlinks, the current installation is handled by adding a single entry to your global or project-level `opencode.json` configuration file. The plugin auto-installs via OpenCode's plugin manager and registers all skills automatically upon restart.

Sources: [.opencode/INSTALL.md:1-18](), [docs/README.opencode.md:1-17]()

---

## One-Line Installation

To install Superpowers, add the repository URL to the `plugin` or `plugins` array in your configuration file, depending on your OpenCode version.

### OpenCode V1

For OpenCode V1, use the `plugin` key:
```json
{
  "plugin": ["superpowers@git+https://github.com/obra/superpowers.git"]
}
```
Sources: [.opencode/INSTALL.md:11-15](), [docs/README.opencode.md:9-13]()

### OpenCode V2 (2.0.4 or later)

For OpenCode V2 (version 2.0.4 or later), use the `plugins` key:
```json
{
  "plugins": ["superpowers@git+https://github.com/obra/superpowers.git"]
}
```
For local V2 installations, configure the repository directory containing `index.js`. Direct JavaScript file paths are rejected by OpenCode 2.0.4 and 2.0.7, but symlinks remain supported.

Sources: [.opencode/INSTALL.md:22-32](), [docs/README.opencode.md:20-32]()

### Pinning Versions
To use a specific release or commit, add a tag or commit hash to the spec (this form works for both V1 `plugin` and V2 `plugins` keys):

```json
{
  "plugin": ["superpowers@git+https://github.com/obra/superpowers.git#v7.0.2"]
}
```
For V2, pin `v6.4.1` or later; `v6.3.0` and earlier releases are only compatible with V1.

After modifying the file, **restart OpenCode**. V2 uses the `opencode` command; `opencode2` may be available as an alias. The plugin installs through OpenCode's plugin manager and registers all skills.

Sources: [.opencode/INSTALL.md:33-38](), [.opencode/INSTALL.md:77-87](), [docs/README.opencode.md:109-119]()

### Windows Installation Issues

Some Windows OpenCode builds may have issues with git-backed plugin specs, including cache paths for `git+https` URLs and `Bun` not finding `git.exe`. If direct installation fails, you can install the plugin using system `npm` and then point OpenCode to the local package.

First, install the package:
```powershell
npm install superpowers@git+https://github.com/obra/superpowers.git --prefix "$HOME\.config\opencode"
```
Then, update your `opencode.json` with the absolute path to the installed package. OpenCode does not expand `~`.

**V1:**
```json
{
  "plugin": ["C:\\Users\\<you>\\.config\\opencode\\node_modules\\superpowers"]
}
```

**V2 (2.0.4 or later):**
```json
{
  "plugins": ["C:\\Users\\<you>\\.config\\opencode\\node_modules\\superpowers"]
}
```

Sources: [.opencode/INSTALL.md:99-130]()

---

## Migration from Legacy Setup

If you previously installed Superpowers using the manual `git clone` and symlink method, you must remove the old files to avoid conflicts with the new automated plugin.

```bash
# Remove old symlinks
rm -f ~/.config/opencode/plugins/superpowers.js
rm -rf ~/.config/opencode/skills/superpowers

# Optionally remove the cloned repo
rm -rf ~/.config/opencode/superpowers

# Remove skills.paths from opencode.json if you added one for superpowers
```

Sources: [.opencode/INSTALL.md:45-57](), [docs/README.opencode.md:39-52]()

---

## Plugin Implementation and Data Flow

The OpenCode integration is powered by `.opencode/plugins/superpowers.js` [docs/README.opencode.md:122](). This plugin is dual-compatible with OpenCode V1 and V2. It performs two primary functions:
1.  **Skill Registration**: Registers the `superpowersSkillsDir` [docs/README.opencode.md:125]() so OpenCode discovers all Superpowers skills without symlinks or manual configuration.
    *   **V1**: via the `config` hook, injecting into `config.skills.paths` [docs/README.opencode.md:125]().
    *   **V2**: via the `setup()` function using `ctx.skill.transform()` [docs/README.opencode.md:126]().
2.  **Bootstrap Context Injection**: Injects bootstrap context with a flavor-specific tool mapping.
    *   **V1**: via `experimental.chat.messages.transform` hook [docs/README.opencode.md:128]().
    *   **V2**: via `ctx.session.hook()` on `context`, `compaction`, and `generate` [docs/README.opencode.md:129]().

### System Architecture Diagram

The following diagram maps the Natural Language requirements of the plugin to the specific code entities in the `superpowers.js` plugin.

Title: "OpenCode Plugin Architecture and Entity Mapping"
```mermaid
graph TD
    subgraph "OpenCode_Runtime_Space"
        OC_Config["config_object"]
        OC_V1_Transform["experimental.chat.messages.transform"]
        OC_V2_SkillTransform["ctx.skill.transform"]
        OC_V2_SessionHook["ctx.session.hook"]
    end

    subgraph "Code_Entity_Space_superpowers_js"
        PluginV1["SuperpowersPlugin_V1"]
        PluginV2["SuperpowersPlugin_V2"]
        ConfigHookV1["config_async"]
        TransformHookV1["transform_async"]
        SetupFuncV2["setup_ctx"]
        GetBootstrap["getBootstrapContent"]
        ExtractFM["extractAndStripFrontmatter"]
        V1_MAPPING_CONST["V1_MAPPING"]
        V2_MAPPING_CONST["V2_MAPPING"]
    end

    subgraph "FileSystem_Space"
        SkillFile["SKILL.md"]
        SkillsDir["superpowersSkillsDir"]
    end

    PluginV1 --> ConfigHookV1
    PluginV1 --> TransformHookV1
    PluginV2 --> SetupFuncV2
    
    ConfigHookV1 -->|"Injects path"| OC_Config
    ConfigHookV1 -.->|"References"| SkillsDir
    
    SetupFuncV2 -->|"Registers skills"| OC_V2_SkillTransform
    SetupFuncV2 -.->|"References"| SkillsDir
    SetupFuncV2 -->|"Hooks context"| OC_V2_SessionHook

    TransformHookV1 --> GetBootstrap
    OC_V2_SessionHook --> GetBootstrap
    
    GetBootstrap --> ExtractFM
    ExtractFM -->|"Reads"| SkillFile
    GetBootstrap --> V1_MAPPING_CONST
    GetBootstrap --> V2_MAPPING_CONST
```
Sources: [.opencode/INSTALL.md:1-166](), [docs/README.opencode.md:120-139]()

### Logic Flow: Session Initialization

When a session starts, the plugin ensures the AI is aware of its "Superpowers" by reading the core meta-skill and prepending it to the first user message. This avoids token bloat associated with repeating system messages and prevents breaking models that only support a single system message. The plugin uses a module-level cache `_bootstrapCache` [docs/README.opencode.md:131]() to eliminate redundant disk I/O on every agent step.

Title: "Session Initialization and Bootstrap Injection Flow"
```mermaid
sequenceDiagram
    participant OC as "OpenCode_Runtime"
    participant P as "SuperpowersPlugin"
    participant FS as "File_System"
    participant Cache as "_bootstrapCache"

    OC->>P: "Call_V1_config_or_V2_setup"
    P->>OC: "Register_skills_directory"
    
    Note over OC, P: "On Agent Step"
    OC->>P: "Trigger_bootstrap_injection"
    P->>P: "getBootstrapContent"
    alt "Cache_miss"
        P->>FS: "Check_using_superpowers_skill"
        alt "SKILL.md exists"
            P->>FS: "Read_using_superpowers_SKILL_md"
            FS-->>P: "Raw_Markdown"
            P->>P: "extractAndStripFrontmatter"
            P->>P: "Construct_bootstrap_text"
            P->>Cache: "Store_cached_text"
        else "SKILL.md missing"
            P->>Cache: "Store_null"
        end
    end
    P-->>OC: "Return_bootstrap_text"
    OC->>AI: "User_Message_with_bootstrap"
```
Sources: [docs/README.opencode.md:120-142]()

---

## Tool Mapping Layer

Skills speak in actions rather than naming any one runtime's tools. The plugin injects a flavor-specific mapping to ensure compatibility with native OpenCode tools.

### OpenCode V1 Tool Mapping

| Superpowers Action | OpenCode V1 Tool | Implementation Detail |
| :--- | :--- | :--- |
| Create or update todos | `todowrite` | Direct mapping [.opencode/INSTALL.md:142]() |
| Subagent (general-purpose) | `task` | Uses `subagent_type: "general"` [.opencode/INSTALL.md:143]() |
| Invoke a skill | `skill` | Uses OpenCode's native `skill` tool [.opencode/INSTALL.md:144]() |
| Read files | `read` | Standard filesystem tool [.opencode/INSTALL.md:145]() |
| Create, edit, or delete files | `apply_patch` | Standard file modification tool [.opencode/INSTALL.md:146]() |
| Run shell commands | `bash` | Standard shell tool [.opencode/INSTALL.md:147]() |
| Search files | `grep`, `glob` | Standard search tools [.opencode/INSTALL.md:148]() |
| Fetch a URL | `webfetch` | Standard web fetch tool [.opencode/INSTALL.md:149]() |

Sources: [.opencode/INSTALL.md:140-150](), [docs/README.opencode.md:147-156]()

### OpenCode V2 Tool Mapping

| Superpowers Action | OpenCode V2 Tool | Implementation Detail |
| :--- | :--- | :--- |
| Create or update todos | *No direct tool* | Model is instructed to track plans in markdown files or harness's plan facility [.opencode/INSTALL.md:153]() |
| Subagent (general-purpose) | `subagent` | Uses `agent: "general"`; continuation via `sessionID` [.opencode/INSTALL.md:154]() |
| Invoke a skill | `skill` | Uses OpenCode's native `skill` tool [.opencode/INSTALL.md:155]() |
| Read files | `read` | Standard filesystem tool [.opencode/INSTALL.md:156]() |
| Create, edit, or delete files | `patch`, `write`, `edit`, `shell` | `patch` with `patchText` when available; otherwise `write` (create/overwrite), `edit` (targeted changes), `shell` (deletion) [.opencode/INSTALL.md:157]() |
| Run shell commands | `shell` | Supports `command`, `workdir`, `timeout`, `background` [.opencode/INSTALL.md:158]() |
| Search files | `grep`, `glob` | Standard search tools [.opencode/INSTALL.md:159]() |
| Fetch a URL | `webfetch` | Standard web fetch tool [.opencode/INSTALL.md:160]() |
| Search the web | `websearch` | Standard web search tool [.opencode/INSTALL.md:161]() |

Sources: [.opencode/INSTALL.md:151-162](), [docs/README.opencode.md:158-169]()

---

## Verification

After installation and restart, verify the setup by interacting with the agent:

1.  **Check Bootstrap**: Ask "Tell me about your superpowers". The agent should describe the workflow because the `using-superpowers` content is injected into the session via bootstrap hooks [docs/README.opencode.md:37]().
2.  **List Skills**: Run the command `use skill tool to list skills`. You should see `superpowers/brainstorming` and other library skills in the list [docs/README.opencode.md:60]().
3.  **Check Logs**: If the plugin fails to load, check OpenCode logs.
    *   **V1**: `opencode run --print-logs "hello" 2>&1 | grep -i superpowers` [.opencode/INSTALL.md:92]().
    *   **V2**: `opencode run --standalone --print-logs "hello" 2>&1 | grep -i superpowers` [.opencode/INSTALL.md:94](), or inspect `~/.local/share/opencode/log/opencode.log` filtering for `role=server` [.opencode/INSTALL.md:95]().

Sources: [.opencode/INSTALL.md:39-40](), [.opencode/INSTALL.md:65-68](), [.opencode/INSTALL.md:90-96](), [docs/README.opencode.md:37-37](), [docs/README.opencode.md:58-62](), [docs/README.opencode.md:174-185]()

---

## Skill Priority

OpenCode resolves skills using a tiered priority system. If a skill name exists in multiple locations, the higher priority one is used:

1.  **Project Skills**: `.opencode/skills/` (Highest Priority) [docs/README.opencode.md:94]()
2.  **Personal Skills**: `~/.config/opencode/skills/` [docs/README.opencode.md:74]()
3.  **Superpowers Skills**: The plugin's internal library (Lowest Priority) [docs/README.opencode.md:94]()

This allows users to "shadow" or override standard Superpowers skills by placing a modified `SKILL.md` in their project or personal config directory.

Sources: [docs/README.opencode.md:72-100]()

---

# Page: Installing on Codex

# Installing on Codex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md](docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md)

</details>



This page provides technical documentation for installing and configuring Superpowers on OpenAI Codex. Codex uses native skill discovery, which eliminates the need for bootstrap scripts and relies on a simple symlink-based integration or marketplace installation, alongside specific compatibility adaptations for the sandboxed Codex App environment.

---

## Installation Approach

Codex integration utilizes native skill discovery. The Codex CLI and App scan for skills at startup by looking into specific directories, parsing `SKILL.md` frontmatter, and indexing them for the agent. Superpowers provides these skills through a defined `skills` path in the manifest `[./.codex-plugin/plugin.json:23-23]`.

**Key differences from other platforms:**
- **Native Discovery**: No session hooks or initialization scripts are required as Codex natively indexes the `skills/` directory defined in the manifest `[./.codex-plugin/plugin.json:23-23]`.
- **Marketplace Integration**: Superpowers is available through the official Codex plugin marketplace for both CLI and App environments.
- **Automatic Enforcement**: The `using-superpowers` meta-skill is discovered and enforced automatically once indexed, ensuring the agent checks for relevant skills before any task.
- **Hook Suppression**: Unlike Claude Code, Codex does not use the `hooks/hooks.json` file. The Codex manifest explicitly sets `"hooks": {}` to suppress auto-discovery of the Claude Code `SessionStart` hook, which would otherwise trigger an unnecessary trust prompt `[./.codex-plugin/plugin.json:24-24]`, `[./tests/codex/test-marketplace-manifest.sh:69-73]()`.
- **Multi-Agent Support**: Codex integration includes `multi_agent` capability support and event-driven subagent waits for improved SDD (Subagent-Driven Development) reliability `[./.codex-plugin/plugin.json:3-3]()`.

Sources: `[./.codex-plugin/plugin.json:3-24]()`, `[./tests/codex/test-marketplace-manifest.sh:69-73]()`

---

## Installation Methods

### 1. Codex CLI Marketplace (Recommended)

The most straightforward way to install Superpowers on the Codex CLI is via the built-in marketplace interface.

```bash
/plugins
# Search for "superpowers"
# Select "Install Plugin"
```

### 2. Codex App Marketplace

For users of the Codex GUI application, the plugin is available in the sidebar.

1. In the Codex app, click on **Plugins** in the sidebar.
2. Locate **Superpowers** in the **Coding** section.
3. Click the **+** icon next to Superpowers and follow the prompts.

### 3. Manual Installation (Git + Symlink)

For developers wanting to track the `main` branch directly or test local changes, manual installation involves cloning the repository and linking the skills.

#### Step 1: Clone the Repository
```bash
git clone https://github.com/obra/superpowers.git ~/.codex/superpowers
```

#### Step 2: Create Skills Symlink
Codex typically looks for skills in a centralized directory (e.g., `~/.agents/skills`). Link the Superpowers skills directory there:
```bash
mkdir -p ~/.agents/skills
ln -s ~/.codex/superpowers/skills ~/.agents/skills/superpowers
```

Sources: `[./.codex-plugin/plugin.json:23-23]()`

---

## Directory Structure and Discovery

The following diagram illustrates how the Codex CLI process bridges the physical file system (Code Entity Space) to the agent's understanding of available capabilities (Natural Language Space).

**Codex Skill Discovery Mapping**
```mermaid
graph TD
    subgraph CodeEntitySpace["CodeEntitySpace"]
        A[".codex-plugin/plugin.json"]
        B["skills/"]
        C["skills/brainstorming/SKILL.md"]
    end
    
    subgraph CodexInternalDiscovery["CodexInternalDiscovery"]
        D["SkillScanner"]
        E["FrontmatterParser"]
        F["In-memorySkillRegistry"]
    end

    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        G["AgentSystemPrompt"]
        H["I_have_the_brainstorming_skill"]
    end
    
    A -- "defines_path" --> B
    B -- "contains" --> C
    
    D -- "Reads" --> A
    D -- "Recursively_scans" --> B
    D -- "Reads" --> C
    
    E -- "Extracts_metadata" --> C
    E -- "Populates" --> F
    
    F -- "Injects_into" --> G
    G -- "Manifests_as" --> H
```

**Implementation Details:**
- **Manifest**: The `.codex-plugin/plugin.json` file defines the plugin metadata, including the `skills` path pointing to `./skills/` `[./.codex-plugin/plugin.json:1-23]()`.
- **Capabilities**: The `interface` section in the manifest defines capabilities like `Interactive`, `Read`, and `Write`, which Codex uses to grant permissions `[./.codex-plugin/plugin.json:31-35]()`.
- **Metadata**: The `displayName` ("Superpowers") and `shortDescription` are used by the Codex UI for marketplace listings `[./.codex-plugin/plugin.json:26-27]()`.

Sources: `[./.codex-plugin/plugin.json:1-48]()`, `[./tests/codex/test-marketplace-manifest.sh:1-76]()`

---

## Codex App Worktree Compatibility and Sandboxing

The Codex App runs agents inside git worktrees managed directly by the application — using a detached HEAD located under `$CODEX_HOME/worktrees/`, protected by a Seatbelt sandbox that blocks `git checkout -b`, `git push`, and network access `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:1-9]()`.

To ensure Superpowers skills function correctly inside the Codex App without breaking Codex CLI or Claude Code behavior, environment detection logic is embedded into `using-git-worktrees` and `finishing-a-development-branch` `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:1-40]()`.

### Read-Only Environment Detection
Environment state is determined via git commands without side effects `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:32-40]()`:
```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```
- **IN_LINKED_WORKTREE**: `GIT_DIR != GIT_COMMON` (indicates an externally managed worktree) `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:42-44]()`.
- **ON_DETACHED_HEAD**: `BRANCH` is empty (no named branch exists) `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:45-45]()`.

Sources: `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:1-53]()`

---

## Tool Mapping Reference

Skills in the Superpowers library are authored using Claude Code tool names. Codex maps these to its internal toolset.

| Claude Code Tool (Skill Reference) | Codex Equivalent | Purpose |
|------------------------------------|------------------|---------|
| `Skill` | `skill` | Executes a specific skill file |
| `Task` | `task` | Dispatches a subagent for a task |
| `Read` / `Write` / `Edit` | `view` / `create` / `edit` | File system operations |
| `Bash` | `bash` | Execute shell commands |

### Subagent Dispatch Flow

When a skill calls the `Task` tool (e.g., in `subagent-driven-development`), Codex translates this into an agent spawning operation.

**Subagent Execution Flow**
```mermaid
sequenceDiagram
    participant Skill as "SuperpowersSkill"
    participant Codex as "CodexCLI"
    participant Subagent as "WorkerAgent"
    
    Skill->>Codex: Call_task_tool
    Note over Codex: Dispatch_via_native_tasking
    Codex->>Subagent: Spawn_Worker
    Subagent->>Subagent: Execute_Plan_Task
    Subagent-->>Codex: Task_Output_Status
    Codex-->>Skill: Return_Result
```

Sources: `[./.codex-plugin/plugin.json:15-15]()`, `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:27-27]()`

---

## Marketplace Manifest Validation

The project includes a test suite to ensure the Codex marketplace manifest remains synchronized with the plugin manifest `[./tests/codex/test-marketplace-manifest.sh:1-8]()`.

**Key Validations:**
- **Source Integrity**: Ensures the plugin source is set to the repository root (`./`) `[./tests/codex/test-marketplace-manifest.sh:40-40]()`.
- **Policy Enforcement**: Verifies that installation is `AVAILABLE` and authentication is required `ON_INSTALL` `[./tests/codex/test-marketplace-manifest.sh:41-45]()`.
- **Hook Safety**: Confirms that the Codex manifest explicitly defines an empty `hooks` object (`{}`) to prevent the unintended execution of Claude-specific session hooks found in `hooks/hooks.json` `[./tests/codex/test-marketplace-manifest.sh:69-73]()`.

Sources: `[./tests/codex/test-marketplace-manifest.sh:1-76]()`, `[./.agents/plugins/marketplace.json:1-20]()`

---

## Troubleshooting

### Verification
To verify that the installation is successful and Codex can see the skills:
1. Launch Codex.
2. Type `/plugins` to see if "Superpowers" is listed as active.
3. Ask the agent: "What skills do you have available?" It should list `brainstorming`, `writing-plans`, and others.

### Common Issues
- **Missing Skills**: Ensure the symlink points to the `skills/` subdirectory of the repo, not the repo root `[./.codex-plugin/plugin.json:23-23]()`.
- **Permission Denied**: Check that the `capabilities` in `.codex-plugin/plugin.json` include `Read` and `Write` `[./.codex-plugin/plugin.json:31-35]()`.
- **Hook Prompts**: If you see a prompt asking to trust a `SessionStart` hook, ensure the `.codex-plugin/plugin.json` contains `"hooks": {}` exactly `[./tests/codex/test-marketplace-manifest.sh:69-73]()`.

Sources: `[./.codex-plugin/plugin.json:23-35]`, `[./tests/codex/test-marketplace-manifest.sh:69-73]()`

---

# Page: Installing on Gemini CLI

# Installing on Gemini CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GEMINI.md](GEMINI.md)
- [gemini-extension.json](gemini-extension.json)

</details>



The Superpowers system integrates with the Gemini CLI through a native extension mechanism. This installation path enables the Gemini model to discover, load, and execute the skills library using Gemini-specific tool mappings and a persistent context file (`GEMINI.md`) [gemini-extension.json:1-6]().

## Installation Process

Installation is handled via the `gemini extensions` command suite, which clones the repository and registers the extension metadata defined in `gemini-extension.json` [gemini-extension.json:1-6]().

### 1. Initial Install
To install Superpowers on Gemini CLI, execute the following command in your terminal:

```bash
gemini extensions install https://github.com/obra/superpowers
```

### 2. Updating
As skills evolve, you can pull the latest versions using the update command:

```bash
gemini extensions update superpowers
```

### 3. Verification
Start a new session and trigger a skill by asking for assistance with a task, such as "help me plan this feature". The agent should respond by invoking the `activate_skill` tool defined in the Gemini tool mapping [GEMINI.md:1-2]().

Sources: [gemini-extension.json:1-6](), [GEMINI.md:1-2]()

---

## Configuration and Metadata

The integration relies on two primary files within the repository root to define behavior and context.

### gemini-extension.json
This manifest file identifies the extension to the Gemini CLI and specifies the context injection file.

| Field | Value | Description |
| :--- | :--- | :--- |
| `name` | `"superpowers"` | Unique identifier for the extension [gemini-extension.json:2-2]() |
| `version` | `"7.0.2"` | Current version of the skills library [gemini-extension.json:4-4]() |
| `contextFileName` | `"GEMINI.md"` | The file Gemini reads at session start for instructions [gemini-extension.json:5-5]() |

### GEMINI.md Context File
The `GEMINI.md` file acts as the entry point for the Gemini model. It uses the `@` include syntax to inject the core meta-skill and the Gemini-specific tool mapping into the model's initial context:
*   `@./skills/using-superpowers/SKILL.md` [GEMINI.md:1-1]()
*   `@./skills/using-superpowers/references/gemini-tools.md` [GEMINI.md:2-2]()

Sources: [gemini-extension.json:1-6](), [GEMINI.md:1-2]()

---

## Tool Mapping Layer

Skills in the Superpowers library are written using Claude Code tool names (e.g., `Read`, `Write`, `Skill`). The Gemini CLI integration provides an automatic mapping layer so the model knows which native Gemini tools to use when a skill references a Claude Code equivalent.

### Core Mapping Table

| Claude Code Reference | Gemini CLI Equivalent | Purpose |
| :--- | :--- | :--- |
| `Read` | `read_file` | Reading file contents |
| `Write` | `write_file` | Creating new files |
| `Edit` | `replace` | Modifying existing files |
| `Bash` | `run_shell_command` | Executing terminal commands |
| `Grep` | `grep_search` | Search file content |
| `Glob` | `glob` | Search files by name |
| `Skill` | `activate_skill` | Loading and following a superpower skill |
| `TodoWrite` | `write_todos` | Tracking task progress |
| `Task` | `@generalist` | Subagent dispatching via `@` syntax |
| `WebSearch` | `google_web_search` | Web search capabilities |

### Subagent and Memory Support
Gemini CLI supports subagents natively via the `@` syntax. 

*   **Generalist Dispatch:** Use `@generalist` to dispatch tasks defined in skill templates.
*   **Memory Persistence:** The `save_memory` tool allows the agent to persist facts to `GEMINI.md` across sessions, ensuring context is maintained even after session resets [gemini-extension.json:5-5]().
*   **Plan Mode:** `enter_plan_mode` and `exit_plan_mode` allow the model to enter a read-only research state before applying changes.
*   **Fallback Mechanism:** If subagents are unavailable, Gemini CLI falls back to the `executing-plans` skill for sequential execution.

Sources: [GEMINI.md:1-2](), [gemini-extension.json:1-6]()

---

## Data Flow and Architecture

The following diagrams illustrate how Gemini CLI interacts with the Superpowers skill library and maps natural language requests to code entities.

Title: Gemini CLI Extension Lifecycle
```mermaid
graph TD
    subgraph "CLI_Space"
        A["gemini_extensions_install"] --> B["CloneRepository"]
        B --> C["RegisterExtension gemini-extension.json"]
    end

    subgraph "Session_Startup"
        C --> D["ReadContextFileName contextFileName"]
        D --> E["LoadGEMINI GEMINI.md"]
        E --> F["InjectSkill SKILL.md"]
        E --> G["InjectTools gemini-tools.md"]
    end

    subgraph "Execution_Context"
        F --> H["ModelProtocol using-superpowers"]
        G --> I["MapSkillToActivate activate_skill"]
    end
```
Sources: [GEMINI.md:1-2](), [gemini-extension.json:1-6]()

Title: Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        N1["Invoke Skill tool"]
        N2["Run Bash commands"]
        N3["Edit the file"]
        N4["Dispatch Task"]
    end

    subgraph "Mapping_Layer"
        M1["gemini-tools.md"]
        M2["gemini-tools.md"]
        M3["gemini-tools.md"]
        M4["gemini-tools.md"]
    end

    subgraph "Code_Entity_Space"
        T1["activate_skill"]
        T2["run_shell_command"]
        T3["replace"]
        T4["@generalist"]
    end

    N1 --> M1 --> T1
    N2 --> M2 --> T2
    N3 --> M3 --> T3
    N4 --> M4 --> T4
```
Sources: [GEMINI.md:1-2](), [gemini-extension.json:1-6]()

---

# Page: Installing on Additional Harnesses

# Installing on Additional Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.antigravity-plugin/plugin.json](.antigravity-plugin/plugin.json)
- [.devin-plugin/plugin.json](.devin-plugin/plugin.json)
- [.hermes-plugin/plugin.yaml](.hermes-plugin/plugin.yaml)
- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [.muse-plugin/marketplace.json](.muse-plugin/marketplace.json)
- [.muse-plugin/plugin.json](.muse-plugin/plugin.json)
- [.pi/extensions/superpowers.ts](.pi/extensions/superpowers.ts)
- [tests/antigravity/test-antigravity-tools.sh](tests/antigravity/test-antigravity-tools.sh)
- [tests/pi/test-pi-extension.mjs](tests/pi/test-pi-extension.mjs)

</details>



This page provides technical installation and implementation details for the AI harnesses integrated into the Superpowers ecosystem. These integrations extend the core development methodology to Devin CLI, Hermes Agent, Pi, Antigravity, Kimi Code, Muse, Qwen Code, GitHub Copilot CLI, Grok Build CLI, and Factory Droid [.kimi-plugin/plugin.json:1-38](), [.devin-plugin/plugin.json:1-22](), [.pi/extensions/superpowers.ts:1-116](), [.antigravity-plugin/plugin.json:1-27](), [.muse-plugin/plugin.json:1-89]().

## Overview of Harness Integration

Superpowers uses a unified skills library that is adapted to different harnesses via platform-specific bootstrap mechanisms and tool mapping layers. A valid integration must load the `using-superpowers` bootstrap at session start to ensure skills auto-trigger during the development lifecycle [.kimi-plugin/plugin.json:22-24]().

### Data Flow: Harness to Skills
The following diagram illustrates how different harnesses bridge the "Natural Language Space" of user requests to the "Code Entity Space" of the Superpowers skills library.

**Harness-to-Skill Resolution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Request: 'Let us make a react todo list'"]
    end

    subgraph "HarnessAdaptationLayer"
        Devin["Devin CLI (.devin-plugin/plugin.json)"]
        PiExt[".pi/extensions/superpowers.ts"]
        AgyHook["Antigravity session-start hook"]
        Kimi["Kimi Code (.kimi-plugin/plugin.json)"]
        Muse["Muse (.muse-plugin/plugin.json)"]
        Hermes["Hermes (.hermes-plugin/plugin.yaml)"]
    end

    subgraph "CodeEntitySpace"
        Bootstrap["using-superpowers (Meta-Skill)"]
        SkillDir["/skills/"]
        Brainstorm["skills/brainstorming/SKILL.md"]
        SDD["skills/subagent-driven-development/SKILL.md"]
    end

    User --> Devin
    User --> PiExt
    User --> AgyHook
    User --> Kimi
    User --> Muse
    User --> Hermes

    Devin -- "auto-trigger" --> Bootstrap
    PiExt -- "injectBootstrap" --> Bootstrap
    AgyHook -- "session-start" --> Bootstrap
    Kimi -- "sessionStart" --> Bootstrap
    Muse -- "session-start hook" --> Bootstrap
    Hermes -- "pre_llm_call hook" --> Bootstrap

    Bootstrap -- "findSkillsInDir" --> SkillDir
    SkillDir --> Brainstorm
    SkillDir --> SDD
```
Sources: [.devin-plugin/plugin.json:1-22](), [.pi/extensions/superpowers.ts:16-57](), [.kimi-plugin/plugin.json:22-24](), [.muse-plugin/plugin.json:75-84](), [.hermes-plugin/plugin.yaml:5-6]()

---

## Devin CLI

Devin CLI support allows skills to auto-trigger at the start of every session using plugin configuration manifests [.devin-plugin/plugin.json:1-22]().

### Installation
```bash
devin plugins install obra/superpowers
```
To update the plugin to the latest version:
```bash
devin plugins update superpowers
```

### Implementation Details
The Devin integration relies on the `.devin-plugin/plugin.json` configuration to register the skills metadata and initialization profiles [.devin-plugin/plugin.json:1-22]().
*   **Auto-triggering**: Skills are registered with Devin's native loader using package keywords and descriptors [.devin-plugin/plugin.json:12-21]().
*   **Persistence**: The plugin maintains methodology state across session restarts within the same workspace.

Sources: [.devin-plugin/plugin.json:1-22]()

---

## Pi

The Pi integration uses a specialized TypeScript extension to handle session lifecycles, specifically managing context injection after "compaction" events (where the LLM context window is summarized) [.pi/extensions/superpowers.ts:16-51]().

### Installation
```bash
pi install git:github.com/obra/superpowers
```

### Implementation: `superpowersPiExtension`
The extension located at `.pi/extensions/superpowers.ts` manages the `using-superpowers` bootstrap injection [.pi/extensions/superpowers.ts:16-52]().

*   **`session_start`**: Sets `injectBootstrap = true` to trigger initial methodology injection [.pi/extensions/superpowers.ts:19-21]().
*   **`session_compact`**: Re-triggers injection after Pi performs a context compaction, ensuring instructions persist [.pi/extensions/superpowers.ts:23-25]().
*   **`context` Hook**: Injects the bootstrap message at the `firstNonCompactionSummaryIndex` of the message array [.pi/extensions/superpowers.ts:30-51]().

### Pi Tool Mapping
Since Pi does not ship with a standard `Skill` or `Subagent` tool, Superpowers maps these actions to Pi-specific equivalents:

| Action | Pi Equivalent |
| :--- | :--- |
| Invoke Skill | Native skill system or reading `SKILL.md` directly [.pi/extensions/superpowers.ts:86-87]() |
| Dispatch Subagent | `subagent` from `pi-subagents` [.pi/extensions/superpowers.ts:90]() |
| Task Tracking | Repo-local `TODO.md` or plan files [.pi/extensions/superpowers.ts:92]() |

Sources: [.pi/extensions/superpowers.ts:1-116](), [tests/pi/test-pi-extension.mjs:53-154]()

---

## Antigravity (`agy`)

Antigravity installs the plugin directly from the repository and executes session-start hooks to activate the methodology [.antigravity-plugin/plugin.json:1-27]().

### Installation
```bash
agy plugin install https://github.com/obra/superpowers
```

### Implementation: Task Artifacts
Antigravity lacks a native `TodoWrite` tool. Instead, it implements task tracking via **Task Artifacts** using file manipulation [tests/antigravity/test-antigravity-tools.sh:22-42]().

**Antigravity Tool Interaction**
```mermaid
sequenceDiagram
    participant S as SuperpowersSkill
    participant A as AntigravityAgy
    participant FS as FileSystem

    S->>A: Request: "create a todo"
    A->>FS: write_to_file(IsArtifact: true, ArtifactType: "task")
    Note over FS: TODO.md created as Artifact
    S->>A: Request: "mark complete"
    A->>FS: replace_file_content(pattern: "- [ ]", replacement: "- [x]")
```
Sources: [.antigravity-plugin/plugin.json:1-27](), [tests/antigravity/test-antigravity-tools.sh:1-44]()

### Key Tool Mappings
*   **Subagent**: Uses `invoke_subagent` with `TypeName: "self"` (full) or `"research"` (read-only) [tests/antigravity/test-antigravity-tools.sh:25-34]().
*   **Task Tracking**: Uses `write_to_file` and `replace_file_content` with artifact metadata [tests/antigravity/test-antigravity-tools.sh:25-38]().

Sources: [.antigravity-plugin/plugin.json:1-27](), [tests/antigravity/test-antigravity-tools.sh:1-44]()

---

## Kimi Code

Kimi Code integration utilizes a comprehensive `.kimi-plugin/plugin.json` manifest to map Superpowers actions to Kimi's specific toolset, including `AskUserQuestion` and the `Agent` tool [.kimi-plugin/plugin.json:1-38]().

### Installation
Superpowers is available in Kimi Code's plugin marketplace. Open the plugin manager:
```text
/plugins
```
Go to `Marketplace` > `Superpowers` and install it.

Alternatively, install directly from the repository:
```text
/plugins install https://github.com/obra/superpowers
```
For unreleased validation against the `dev` branch:
```text
/plugins install https://github.com/obra/superpowers/tree/dev
```
After installation or updates, start a fresh session with `/new`.

### Implementation Details
The Kimi plugin manifest is located at `.kimi-plugin/plugin.json` [.kimi-plugin/plugin.json:1-38]().
It performs three main functions:
1.  Points Kimi Code to the `skills/` directory via `"skills": "./skills/"` [.kimi-plugin/plugin.json:21]().
2.  Loads `using-superpowers` at session start via `"sessionStart": { "skill": "using-superpowers" }` [.kimi-plugin/plugin.json:22-24]().
3.  Provides Kimi-specific tool mapping through `skillInstructions` [.kimi-plugin/plugin.json:25]().

### Tool Mapping Configuration
The mapping is defined in `.kimi-plugin/plugin.json` [.kimi-plugin/plugin.json:25]():
*   **`AskUserQuestion`**: Replaces standard terminal prompts for interactive choices [.kimi-plugin/plugin.json:25]().
*   **`Agent` Tool**: Maps Superpowers subagent types to Kimi subagent types:
    *   Implementation/Review -> `subagent_type: "coder"` [.kimi-plugin/plugin.json:25]().
    *   Exploration -> `subagent_type: "explore"` [.kimi-plugin/plugin.json:25]().
    *   Architecture -> `subagent_type: "plan"` [.kimi-plugin/plugin.json:25]().
*   **`TodoList`**: Native replacement for `TodoWrite` [.kimi-plugin/plugin.json:25]().
*   **Native Kimi Tools**: `Read`, `Write`, `Edit`, `Bash`, `Grep`, `Glob`, `FetchURL`, `WebSearch`, and MCP tools are used by their exposed names [.kimi-plugin/plugin.json:25]().

Sources: [.kimi-plugin/plugin.json:1-38]()

---

## Other Harnesses

### Hermes Agent
Hermes uses a native loader. Installation is performed via a git clone, and skills are registered through `.hermes-plugin/plugin.yaml` [.hermes-plugin/plugin.yaml:1-6](). The `pre_llm_call` hook is used to bootstrap the Superpowers methodology [.hermes-plugin/plugin.yaml:5-6]().

Sources: [.hermes-plugin/plugin.yaml:1-6]()

### Muse
Muse integrates Superpowers through a `plugin.json` manifest and a `marketplace.json` for distribution [.muse-plugin/plugin.json:1-89](), [.muse-plugin/marketplace.json:1-20]().

#### Installation
Muse plugins can be installed from a marketplace. The `marketplace.json` defines the `superpowers` plugin [.muse-plugin/marketplace.json:1-20]().
The `plugin.json` specifies skills, commands, and hooks [.muse-plugin/plugin.json:1-89]().
The `session-start` hook is configured to run `hooks/session-start` [.muse-plugin/plugin.json:75-84]().

#### Implementation Details
The `.muse-plugin/plugin.json` explicitly lists all Superpowers skills with their `id` and `path` [.muse-plugin/plugin.json:11-73](). This allows Muse to discover and invoke skills directly.

Sources: [.muse-plugin/plugin.json:1-89](), [.muse-plugin/marketplace.json:1-20]()

### Qwen Code, Grok Build CLI, GitHub Copilot CLI, and Factory Droid
*   **Qwen Code**: Supported via registry configuration similar to marketplace plugins.
*   **Grok Build CLI**: Available via the official Grok marketplace:
    ```bash
    grok plugin install superpowers@xai-official --trust
    ```
*   **GitHub Copilot CLI**: Requires marketplace registration before installation:
    ```bash
    copilot plugin marketplace add obra/superpowers-marketplace
    copilot plugin install superpowers@superpowers-marketplace
    ```
*   **Factory Droid**: Uses a marketplace registration workflow:
    ```bash
    droid plugin marketplace add https://github.com/obra/superpowers
    droid plugin install superpowers@superpowers
    ```

Sources: [.kimi-plugin/plugin.json:1-38](), [.muse-plugin/plugin.json:1-89](), [.muse-plugin/marketplace.json:1-20]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)

</details>



## Purpose and Scope

This page explains the fundamental concepts that underpin the Superpowers system: what skills are, how they are structured, and the mandatory protocols that ensure AI agents follow them across various platforms. As a parent page, it provides a high-level overview of skill mechanics, discovery, and prioritization. For comprehensive technical details, see the respective child pages linked below.

Sources: [skills/using-superpowers/SKILL.md:1-65]()

## What Are Skills

Skills are reusable, modular units of AI guidance that provide structured workflows for coding agents [skills/using-superpowers/SKILL.md:1-4](). Unlike static prompts, skills are dynamic instructions that agents discover and invoke via specific tools based on the current task. They represent the core logic of the Superpowers methodology, transforming an AI from a simple code generator into a disciplined engineering partner. Every skill is defined in a `SKILL.md` file combining YAML frontmatter for discovery and Markdown content for execution.

For details, see [What Are Skills](#3.1).

Sources: [skills/using-superpowers/SKILL.md:1-65]()

## The Mandatory Skill Check Protocol

Superpowers is built on a strict "Mandatory, not Suggested" philosophy enforced by the `using-superpowers` meta-skill [skills/using-superpowers/SKILL.md:2-3](). Under the 1% rule, if there is even a 1% chance a skill might apply, the agent must invoke it before taking any action or responding, including asking clarifying questions [skills/using-superpowers/SKILL.md:10-20](). Rationalization tables explicitly counter common excuses agents use to bypass skill execution [skills/using-superpowers/SKILL.md:33-51]().

For details, see [The Mandatory Skill Check Protocol](#3.2).

Sources: [skills/using-superpowers/SKILL.md:10-51]()

## Finding and Invoking Skills

Agents discover and execute skills by matching natural language context against frontmatter descriptions stored within skill directories. 

Title: Skill Discovery and Invocation Logic
```mermaid
graph TD
    UserMsg["User_Natural_Language_Prompt"] --> CheckProto["Mandatory_Skill_Check_Protocol"]
    CheckProto -->|"Rule_1_Percent"| MatchDesc["Match_Frontmatter_Description"]
    MatchDesc --> InvokeSkill["Invoke_Skill_Tool"]

    subgraph CodeEntitySpace
        CheckProto -.-> UsingSuperpowersFile["skills/using-superpowers/SKILL.md"]
        MatchDesc -.-> FrontmatterParse["YAML_Frontmatter_Parsing"]
        InvokeSkill -.-> SkillToolAPI["skills/using-superpowers/references/claude-code-tools.md"]
    end
```
Sources: [skills/using-superpowers/SKILL.md:1-25](), [skills/using-superpowers/references/claude-code-tools.md:1-10]()

For details, see [Finding and Invoking Skills](#3.3).

## Skill Priority and Overriding

When multiple skills apply, the system enforces a strict resolution hierarchy, prioritizing process skills over implementation skills to establish strategy before execution [skills/using-superpowers/SKILL.md:26-32]().

Title: Workflow Tier Hierarchy
```mermaid
graph LR
    TaskReq["User_Task_Request"] --> ProcessTier["Process_Tier"]
    ProcessTier --> ImplTier["Implementation_Tier"]

    subgraph CodeEntitySpace
        ProcessTier -.-> BrainstormFile["skills/using-superpowers/SKILL.md"]
        ImplTier -.-> ImplFiles["skills/using-superpowers/references/codex-tools.md"]
    end
```
Sources: [skills/using-superpowers/SKILL.md:26-32](), [skills/using-superpowers/references/codex-tools.md:1-20]()

For details, see [Skill Priority and Overriding](#3.4).

---

# Page: What Are Skills

# What Are Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



## Purpose and Scope

This page defines skills as a technical construct within the Superpowers system, detailing their structure, discovery mechanisms, frontmatter requirements, and how they bridge natural language agent behavior with platform-specific code entities. For information about how agents are required to execute skill checks, see [3.2. The Mandatory Skill Check Protocol](). For discovery and invocation workflows, see [3.3. Finding and Invoking Skills]().

Sources: [skills/writing-skills/SKILL.md:1-26]()

## Definition and Core Characteristics

A **skill** is a structured markdown document that defines a reusable capability, pattern, or technique for AI coding assistants. Skills are stored as `SKILL.md` files equipped with YAML frontmatter metadata and structured namespaces [skills/writing-skills/SKILL.md:22-26](). 

Unlike passive technical documentation, skills function as active process definitions that agents must query and load into context before executing related operations. The system enforces this protocol via the `using-superpowers` meta-skill [skills/using-superpowers/SKILL.md:1-4]().

| Characteristic | Skills | Regular Documentation |
|---------------|--------|---------------------|
| Discovery | Machine-searchable via tool calls (`activate_skill`, `find-skills`) | Manual user browsing required |
| Invocation | Platform-native tool integration | Direct file access or read tool |
| Optimization | Claude Search Optimization (CSO) frontmatter | Standard prose organization |
| Validation | Pressure-tested via documentation TDD | Typically unverified |
| Enforcement | Mandatory checking protocol (1% rule) | Optional reference material |

Sources: [skills/using-superpowers/SKILL.md:1-16](), [skills/writing-skills/SKILL.md:10-18](), [skills/writing-skills/SKILL.md:140-143]()

## File Structure and Frontmatter

Skills reside in a flat namespace under the root `skills/` directory [skills/writing-skills/SKILL.md:72-82](). Each skill directory contains a mandatory `SKILL.md` file and optional supporting files or references [skills/writing-skills/SKILL.md:75-80]().

### YAML Frontmatter Contract

Every `SKILL.md` file begins with a YAML frontmatter block containing two required fields:
- `name`: Lowercase kebab-case string matching the directory name (`skills/<name>/SKILL.md`) [skills/writing-skills/SKILL.md:98]().
- `description`: CSO-optimized trigger description. It must start with "Use when..." and specify precise triggering conditions without summarizing the underlying workflow [skills/writing-skills/SKILL.md:95-103]().

```yaml
---
name: using-superpowers
description: Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions
---
```

Sources: [skills/writing-skills/SKILL.md:1-5](), [skills/writing-skills/SKILL.md:93-103]()

### Directory Layout and Code Entity Mapping

Title: Skill Directory Dependencies and Code References
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_S1["skills/using-superpowers/SKILL.md"]
        NL_S2["skills/writing-skills/SKILL.md"]
        NL_S4["skills/executing-plans/SKILL.md"]
    end
    
    subgraph "Code Entity Space"
        CE_R1["skills/using-superpowers/references/gemini-tools.md"]
        CE_R2["skills/using-superpowers/references/codex-tools.md"]
        CE_W1["skills/using-git-worktrees/SKILL.md"]
        CE_W2["skills/systematic-debugging/SKILL.md"]
    end

    NL_S2 -->|"REQUIRED BACKGROUND"| NL_S3["skills/test-driven-development/SKILL.md"]
    NL_S1 -->|"PLATFORM ADAPTATION"| CE_R1
    NL_S1 -->|"PLATFORM ADAPTATION"| CE_R2
    NL_S4 -->|"Setup: worktree, workspace + ledger"| CE_W1
    NL_S4 -->|"Code wrong?"| CE_W2
```

Sources: [skills/writing-skills/SKILL.md:18](), [skills/writing-skills/SKILL.md:72-80](), [skills/using-superpowers/references/gemini-tools.md:1-21](), [skills/using-superpowers/references/codex-tools.md:1-3](), [skills/executing-plans/SKILL.md:92](), [skills/executing-plans/SKILL.md:110-111]()

## Claude Search Optimization (CSO)

Skills leverage **Claude Search Optimization (CSO)** to ensure reliable discovery via semantic search tools. The `description` field serves as the primary search vector because harness environments evaluate it to determine whether to fetch the full `SKILL.md` content [skills/writing-skills/SKILL.md:140-146]().

**Core CSO Rules:**
1. **Condition-Driven**: Begin strictly with "Use when..." to scope operational triggers [skills/writing-skills/SKILL.md:148]().
2. **Third-Person Perspective**: Formulate descriptions from an objective viewpoint to match prompt injection patterns [skills/writing-skills/anthropic-best-practices.md:189-195]().
3. **Absence of Workflow Summaries**: Exclude procedural instructions from descriptions; otherwise, models execute the summary inline instead of loading the full skill document [skills/writing-skills/SKILL.md:150-158]().

Sources: [skills/writing-skills/SKILL.md:140-158](), [skills/writing-skills/anthropic-best-practices.md:185-200]()

## Skill Types and Flexibility Levels

The Superpowers library classifies skills into three distinct categories:
- **Technique**: Concrete, step-by-step methods such as `condition-based-waiting` or `root-cause-tracing` [skills/writing-skills/SKILL.md:63-64]().
- **Pattern**: Conceptual frameworks for problem-solving or code organization, including `flatten-with-flags` or `test-invariants` [skills/writing-skills/SKILL.md:66-67]().
- **Reference**: Static documentation items, API specifications, and tool guides [skills/writing-skills/SKILL.md:69-70]().

Additionally, authoring guidelines define three freedom tiers governing model compliance:
- **Low Freedom**: Rigid procedures (e.g., database migrations) requiring exact adherence [skills/writing-skills/anthropic-best-practices.md:105-125]().
- **Medium Freedom**: Recommended patterns offering controlled variation [skills/writing-skills/anthropic-best-practices.md:82-89]().
- **High Freedom**: Contextual tasks like code reviews where multiple paths are valid [skills/writing-skills/anthropic-best-practices.md:63-71]().

Sources: [skills/writing-skills/SKILL.md:61-71](), [skills/writing-skills/anthropic-best-practices.md:59-131]()

## Platform Adaptation and Tool Mapping

Because skills are authored natively using Claude Code tool nomenclature, Superpowers utilizes a mapping layer to translate abstract actions into concrete platform APIs across Gemini CLI, Codex, OpenCode, and other harnesses [skills/using-superpowers/references/gemini-tools.md:1-3]().

Title: Natural Language Space to Harness Code Entity Space
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_A1["Skill Action: read_file"]
        NL_A2["Skill Action: invoke_agent"]
        NL_A3["Skill Action: write_todos"]
    end

    subgraph "Code Entity Space"
        CE_T1["skills/using-superpowers/references/gemini-tools.md:read_file"]
        CE_T2["skills/using-superpowers/references/codex-tools.md:spawn_agent"]
        CE_T3["skills/using-superpowers/references/gemini-tools.md:write_todos"]
    end

    NL_A1 --> CE_T1
    NL_A2 --> CE_T2
    NL_A3 --> CE_T3
```

Sources: [skills/using-superpowers/references/gemini-tools.md:1-21](), [skills/using-superpowers/references/codex-tools.md:1-3](), [skills/using-superpowers/references/codex-tools.md:16-28]()

### Tool Mapping Table

| Logical Skill Action | Claude Code Tool | Gemini CLI Equivalent | Codex Equivalent |
|---------------------|------------------|-----------------------|------------------|
| Invoke a skill | `Skill` | `activate_skill` [skills/using-superpowers/references/gemini-tools.md:17]() | Native discovery |
| Track tasks | `TodoWrite` | `write_todos` [skills/using-superpowers/references/gemini-tools.md:20]() | Native tasks |
| Dispatch subagent | `Agent` | `invoke_agent` [skills/using-superpowers/references/gemini-tools.md:18]() | `spawn_agent`, `followup_task` [skills/using-superpowers/references/codex-tools.md:16-28]() |
| Execute command | `Bash` | `run_shell_command` [skills/using-superpowers/references/gemini-tools.md:11]() | `run_shell_command` |
| Modify file | `Edit` | `replace` [skills/using-superpowers/references/gemini-tools.md:10]() | `replace` |
| Read file | `Read` | `read_file` [skills/using-superpowers/references/gemini-tools.md:7]() | `read_file` |

Sources: [skills/using-superpowers/references/gemini-tools.md:1-21](), [skills/using-superpowers/references/codex-tools.md:1-3](), [skills/using-superpowers/references/codex-tools.md:16-28]()

## Enforcement and Validation

Skills are governed by the 1% rule and developed using a Test-Driven Development (TDD) model adapted for documentation [skills/using-superpowers/SKILL.md:10-16](), [skills/writing-skills/SKILL.md:10-14]().

1. **RED**: Execute pressure scenarios and document exact model failures or rule violations in the absence of the target skill [skills/writing-skills/SKILL.md:36-40]().
2. **GREEN**: Author minimal `SKILL.md` content forcing prompt compliance [skills/writing-skills/SKILL.md:37-42]().
3. **REFACTOR**: Eliminate ambiguity and plug evasion rationalizations while preserving compliance [skills/writing-skills/SKILL.md:38-43]().

Sources: [skills/using-superpowers/SKILL.md:10-16](), [skills/writing-skills/SKILL.md:10-45]()

---

# Page: The Mandatory Skill Check Protocol

# The Mandatory Skill Check Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)

</details>



## Purpose and Scope

Sources: `[skills/using-superpowers/SKILL.md:1-4]()`, `[skills/using-superpowers/SKILL.md:10-16]()`

This document explains the mandatory skill check protocol—the core enforcement mechanism that ensures AI agents consistently invoke skills before taking action. The protocol centers on the `using-superpowers` meta-skill and its "1% rule": if there is even a 1% chance a skill applies, the agent MUST invoke it `[skills/using-superpowers/SKILL.md:10-16]()`.

This page covers the protocol's structure, enforcement mechanisms, anti-rationalization design, and how it integrates with multi-platform tool mappings. For details on how skills are discovered and invoked across platforms, see [3.3 Finding and Invoking Skills]().

## The 1% Rule

Sources: `[skills/using-superpowers/SKILL.md:10-16]()`

The protocol's fundamental principle is a hard constraint designed to eliminate agent hesitation. As defined in the core meta-skill `[skills/using-superpowers/SKILL.md:1-4]()`:

`[skills/using-superpowers/SKILL.md:10-16]()`
```text
<EXTREMELY-IMPORTANT>
If you think there is even a 1% chance a skill might apply to what you are doing, you ABSOLUTELY MUST invoke the skill.

IF A SKILL APPLIES TO YOUR TASK, YOU DO NOT HAVE A CHOICE. YOU MUST USE IT.

This is not negotiable. You cannot rationalize your way out of this.
</EXTREMELY-IMPORTANT>
```

The 1% threshold is deliberately low to prevent agents from rationalizing away skill usage. The protocol assumes that agents, under pressure, will find reasons to skip inconvenient processes unless forced to check.

Sources: `[skills/using-superpowers/SKILL.md:10-16]()`

## Instruction Priority Hierarchy

Sources: `[skills/using-superpowers/SKILL.md:63-65]()`

The protocol establishes a three-tier priority system for conflicting instructions to ensure user control while maintaining process discipline `[skills/using-superpowers/SKILL.md:63-65]()`:

| Priority | Source | Description |
| :--- | :--- | :--- |
| **1 (Highest)** | **User Instructions** | Explicit directives in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, etc., or direct chat requests. |
| **2 (Middle)** | **Superpowers Skills** | Workflow-specific instructions that override default AI behavior. |
| **3 (Lowest)** | **System Prompt** | The base AI model's default behavior and safety guidelines. |

If a user explicitly instructs "don't use TDD" while a skill mandates TDD, the user's instruction takes precedence. However, agents must only skip skills when the partner has explicitly requested it `[skills/using-superpowers/SKILL.md:63-65]()`.

### Instruction Priority Decision Flow

```mermaid
graph TD
    "Input[Agent receives task or question]"
    "CheckUser{User's explicit instructions conflict with skill?}"
    "FollowUser[Follow user's explicit instruction]"
    "CheckSkill{Skill exists for this task?}"
    "InvokeSkill[Invoke skill via Skill tool]"
    "DefaultBehavior[Follow default system prompt]"
    
    "Input" --> "CheckUser"
    "CheckUser" -->|"Yes"| "FollowUser"
    "CheckUser" -->|"No"| "CheckSkill"
    "CheckSkill" -->|"Yes (>=1%)"| "InvokeSkill"
    "CheckSkill" -->|"No"| "DefaultBehavior"
```
Sources: `[skills/using-superpowers/SKILL.md:63-65]()`

## The `using-superpowers` Skill Structure

Sources: `[skills/using-superpowers/SKILL.md:1-65]()`

The `using-superpowers` skill is a meta-skill that governs skill invocation. It is automatically injected into session context at startup via platform hooks.

### Key Sections

| Section | Purpose | Lines |
| :--- | :--- | :--- |
| `<SUBAGENT-STOP>` | Prevents subagents from activating protocol recursively. | `[6-8]()` |
| `<EXTREMELY-IMPORTANT>` | 1% rule enforcement. | `[10-16]()` |
| **The Rule** | Core invocation mandate and sequence. | `[18-25]()` |
| **Skill Priority** | Defines order (Process skills before Implementation). | `[26-32]()` |
| **Red Flags** | Table of common agent rationalizations to avoid. | `[33-51]()` |
| **Platform Adaptation** | Directs agents to platform-specific tool mappings. | `[52-62]()` |
| **User Instructions** | Defines the precedence hierarchy. | `[63-65]()` |

### SUBAGENT-STOP Gate
The protocol includes an escape hatch for subagents dispatched to execute specific tasks. These workers skip the protocol as they are already executing within a structured workflow initiated by a parent agent `[skills/using-superpowers/SKILL.md:6-8]()`.

Sources: `[skills/using-superpowers/SKILL.md:1-65]()`

## Enforcement Mechanisms

Sources: `[skills/using-superpowers/SKILL.md:18-51]()`

The protocol uses multiple overlapping enforcement layers to prevent skill-skipping behavior.

### Invocation Decision Flow
Agents must announce their usage and follow the skill exactly. If a skill includes a checklist, the agent is mandated to create a todo for every item `[skills/using-superpowers/SKILL.md:24-25]()`.

```mermaid
graph TB
    "UserMessage[User message received]"
    "AboutToPlan[About to Enter Plan Mode?]"
    "AlreadyBrainstormed{Already brainstormed?}"
    "InvokeBrainstorming[Invoke brainstorming skill]"
    "MightApply{Might any skill apply?}"
    "InvokeSkillTool[Invoke Skill tool]"
    "Announce[Announce: 'Using [skill] to [purpose]']"
    "HasChecklist{Has checklist?}"
    "CreateTodo[Create Todo item per item]"
    "FollowSkill[Follow skill exactly]"
    "Respond[Respond including clarifications]"
    
    "AboutToPlan" --> "AlreadyBrainstormed"
    "AlreadyBrainstormed" -->|"no"| "InvokeBrainstorming"
    "AlreadyBrainstormed" -->|"yes"| "MightApply"
    "InvokeBrainstorming" --> "MightApply"
    
    "UserMessage" --> "MightApply"
    "MightApply" -->|"yes, even 1%"| "InvokeSkillTool"
    "MightApply" -->|"definitely not"| "Respond"
    "InvokeSkillTool" --> "Announce"
    "Announce" --> "HasChecklist"
    "HasChecklist" -->|"yes"| "CreateTodo"
    "HasChecklist" -->|"no"| "FollowSkill"
    "CreateTodo" --> "FollowSkill"
```
Sources: `[skills/using-superpowers/SKILL.md:18-25]()`

### Rationalization Tables (Red Flags)
The protocol pre-emptively counters common rationalization patterns. Each pattern maps a typical thought to its reality `[skills/using-superpowers/SKILL.md:33-51]()`:

| Thought | Reality |
| :--- | :--- |
| "This is just a simple question" | Questions are tasks. Check for skills. |
| "I need more context first" | Skill check comes **BEFORE** clarifying questions. |
| "Let me explore the codebase first" | Skills tell you HOW to explore. Check first. |
| "I can check git/files quickly" | Files lack conversation context. Check for skills. |
| "Let me gather information first" | Skills tell you HOW to gather information. |
| "This doesn't need a formal skill" | If a skill exists, use it. |
| "I remember this skill" | Skills evolve. Read current version. |
| "This doesn't count as a task" | Action = task. Check for skills. |
| "The skill is overkill" | Simple things become complex. Use it. |
| "I'll just do this one thing first" | Check **BEFORE** doing anything. |
| "This feels productive" | Undisciplined action wastes time. Skills prevent this. |
| "I know what that means" | Knowing the concept ≠ using the skill. Invoke it. |

This table acts as a recognition barrier encountered during decision points, ensuring agents override counter-productive shortcuts `[skills/using-superpowers/SKILL.md:33-51]()`.

Sources: `[skills/using-superpowers/SKILL.md:18-51]()`

## Code Entity Mapping: Multi-Platform Protocol

Sources: `[skills/using-superpowers/SKILL.md:52-62]()`, `[skills/using-superpowers/references/claude-code-tools.md:9-29]()`, `[skills/using-superpowers/references/codex-tools.md:1-108]()`

The protocol is implemented across multiple platforms using specific tool mappings. Skills reference tool abstractions, and individual platforms map them via reference documentation files `[skills/using-superpowers/SKILL.md:52-62]()`.

### Tool Mapping Layer

```mermaid
graph TB
    subgraph "Core_Protocol"
        "skills/using-superpowers/SKILL.md[skills/using-superpowers/SKILL.md]"
    end
    
    subgraph "Platform_References"
        "skills/using-superpowers/references/claude-code-tools.md[skills/using-superpowers/references/claude-code-tools.md]"
        "skills/using-superpowers/references/codex-tools.md[skills/using-superpowers/references/codex-tools.md]"
        "skills/using-superpowers/references/pi-tools.md[skills/using-superpowers/references/pi-tools.md]"
        "skills/using-superpowers/references/antigravity-tools.md[skills/using-superpowers/references/antigravity-tools.md]"
        "skills/using-superpowers/references/hermes-tools.md[skills/using-superpowers/references/hermes-tools.md]"
        "skills/using-superpowers/references/muse-tools.md[skills/using-superpowers/references/muse-tools.md]"
    end
    
    "skills/using-superpowers/SKILL.md" -.->|"Maps via"| "skills/using-superpowers/references/claude-code-tools.md"
    "skills/using-superpowers/SKILL.md" -.->|"Maps via"| "skills/using-superpowers/references/codex-tools.md"
    "skills/using-superpowers/SKILL.md" -.->|"Maps via"| "skills/using-superpowers/references/pi-tools.md"
    "skills/using-superpowers/SKILL.md" -.->|"Maps via"| "skills/using-superpowers/references/antigravity-tools.md"
    "skills/using-superpowers/SKILL.md" -.->|"Maps via"| "skills/using-superpowers/references/hermes-tools.md"
    "skills/using-superpowers/SKILL.md" -.->|"Maps via"| "skills/using-superpowers/references/muse-tools.md"
```
Sources: `[skills/using-superpowers/SKILL.md:52-62]()`

### Platform Adaptation References
The protocol explicitly directs agents to harness-specific reference files for special instructions `[skills/using-superpowers/SKILL.md:52-62]()`:
- **Claude Code**: `references/claude-code-tools.md`
  - Notes cover cheaper orchestration for subagent-driven development by dispatching an orchestrator subagent `[skills/using-superpowers/references/claude-code-tools.md:9-29]()`.
- **Codex**: `references/codex-tools.md`
  - Requires `multi_agent = true` in `~/.codex/config.toml` for subagent dispatch `[skills/using-superpowers/references/codex-tools.md:1-8]()`.
  - Provides guidance on `spawn_agent` (e.g., `fork_turns: "none"`, `agent_type`), `followup_task` for fix rounds, and `wait_agent` usage `[skills/using-superpowers/references/codex-tools.md:10-61]()`.
  - Emphasizes setting `model` and `reasoning_effort` explicitly for `spawn_agent` and configuring `default_subagent_model` in `config.toml` `[skills/using-superpowers/references/codex-tools.md:63-79]()`.
  - Details environment detection using `git rev-parse` for worktrees and detached HEAD states `[skills/using-superpowers/references/codex-tools.md:81-96]()`.
  - Explains handling Codex App finishing when sandbox blocks branch/push operations `[skills/using-superpowers/references/codex-tools.md:98-108]()`.
- **Pi**: `references/pi-tools.md`
- **Antigravity**: `references/antigravity-tools.md`
- **Hermes Agent**: `references/hermes-tools.md`
- **Muse**: `references/muse-tools.md`

Sources: `[skills/using-superpowers/SKILL.md:52-62]`, `[skills/using-superpowers/references/claude-code-tools.md:9-29]`, `[skills/using-superpowers/references/codex-tools.md:1-109]`

## Skill Priority Rules

Sources: `[skills/using-superpowers/SKILL.md:26-32]()`

When multiple skills could apply, the protocol enforces a strict priority order `[skills/using-superpowers/SKILL.md:26-32]()`:

1.  **Process skills first** (e.g., `brainstorming`, `systematic-debugging`): These determine **HOW** to approach the task.
2.  **Implementation skills second** (e.g., `frontend-design`): These guide **EXECUTION**.

For example, "Let's build X" requires `superpowers:brainstorming` before any implementation skills `[skills/using-superpowers/SKILL.md:30]()`. Similarly, "Fix this bug" requires `superpowers:systematic-debugging` before domain-specific skills `[skills/using-superpowers/SKILL.md:31]()`.

Sources: `[skills/using-superpowers/SKILL.md:26-32]()`

---

# Page: Finding and Invoking Skills

# Finding and Invoking Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)
- [tests/explicit-skill-requests/run-multiturn-test.sh](tests/explicit-skill-requests/run-multiturn-test.sh)
- [tests/explicit-skill-requests/run-test.sh](tests/explicit-skill-requests/run-test.sh)

</details>



## Purpose and Scope

This page documents the technical implementation and protocols for skill discovery, frontmatter parsing, and skill invocation across the Superpowers system. It details how generalized skill definitions map to concrete host harness tools in Claude Code, Codex, OpenCode, Gemini CLI, Pi, Antigravity, and other supported platforms.

Sources: [skills/using-superpowers/SKILL.md:1-4](), [skills/using-superpowers/SKILL.md:52-60](), [.opencode/plugins/superpowers.js:1-16]()

---

## Skill Discovery Mechanisms

Superpowers employs a multi-tiered discovery strategy combining frontmatter metadata extraction, Skill Discovery Optimization (SDO), and platform-specific registry paths.

### Frontmatter Parsing and Caching
In environments like OpenCode, discovery and bootstrap injection rely on frontmatter extraction routines that process YAML headers without external dependencies. The parser (`extractAndStripFrontmatter`) handles key-value pairs, block scalar markers (`>`, `|`), and CRLF/LF line endings [.opencode/plugins/superpowers.js:33-68](). To optimize performance across agent steps, bootstrap content is cached in a module-level map (`_bootstrapCache`) keyed by host tool mapping flavor [.opencode/plugins/superpowers.js:109-141]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Agent initializes session or searches for skills'"]
        TriggerMatch["Agent matches prompt to skill description"]
    end

    subgraph "Code Entity Space (Parser & Cache)"
        SkillFile["skills/using-superpowers/SKILL.md"]
        Parser["extractAndStripFrontmatter(content)"]
        Cache[("_bootstrapCache Map")]
        GetBootstrap["getBootstrapContent(toolMapping)"]
    end

    UserIntent --> TriggerMatch
    TriggerMatch -- "Read SKILL.md" --> SkillFile
    SkillFile --> Parser
    Parser --> Cache
    Cache --> GetBootstrap
```
Sources: [.opencode/plugins/superpowers.js:33-68](), [.opencode/plugins/superpowers.js:109-141]()

### Skill Discovery Optimization (SDO)
Discovery depends heavily on the `description` field within a skill's YAML frontmatter. Under SDO, descriptions focus exclusively on triggering conditions (e.g., "Use when...") rather than summarizing internal workflows. This prevents agents from short-circuiting execution by following summaries instead of reading the full `SKILL.md` file.

Sources: [skills/using-superpowers/SKILL.md:1-4]()

### Platform-Specific Discovery Paths

| Platform | Discovery Implementation | Path Reference |
| :--- | :--- | :--- |
| **Claude Code** | Native Plugin System | `~/.claude/skills/` |
| **OpenCode** | JavaScript Plugin & Dual Entrypoints (`setup` / `SuperpowersPlugin`) | `.opencode/plugins/superpowers.js` |
| **Codex** | Native Skill Discovery / Symlinks | `~/.agents/skills/` |
| **Gemini CLI** | `gemini-extension.json` + `activate_skill` | `~/.gemini/skills/` and `~/.agents/skills/` |
| **Antigravity** | Task artifacts and subagent routing | CLI environment |
| **Pi / Hermes** | Extension Hooks (`resources_discover`) | Project-local `skills/` |

Sources: [skills/using-superpowers/SKILL.md:52-60](), [.opencode/plugins/superpowers.js:1-16](), [skills/using-superpowers/references/codex-tools.md:1-10](), [skills/using-superpowers/references/gemini-tools.md:26-29](), [skills/using-superpowers/references/claude-code-tools.md:1-3]()

Sources: [skills/using-superpowers/SKILL.md:1-4](), [.opencode/plugins/superpowers.js:33-141](), [skills/using-superpowers/references/claude-code-tools.md:1-3]()

---

## Invocation and Tool Mapping

Because skills are authored using a generalized platform-neutral vocabulary, a Tool Mapping Layer translates generic actions into platform-specific tool calls.

### Platform Tool Mappings
- **Claude Code:** Uses native `Skill` tool for loading and `Agent` tool for subagent dispatch, with depth controlled by `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` [skills/using-superpowers/references/claude-code-tools.md:1-16]().
- **Codex:** Requires `multi_agent = true` in `~/.codex/config.toml` [skills/using-superpowers/references/codex-tools.md:1-8](). Subagents are dispatched via `spawn_agent` and synchronized via `wait_agent` [skills/using-superpowers/references/codex-tools.md:17-45]().
- **Gemini CLI:** Maps skill actions via `gemini-tools.md`, utilizing `activate_skill`, `invoke_agent`, and `write_todos` [skills/using-superpowers/references/gemini-tools.md:1-21]().
- **Antigravity CLI (`agy`):** Maps task tracking to markdown task artifacts with `IsArtifact: true` and subagents to `invoke_subagent` [skills/using-superpowers/references/antigravity-tools.md:1-17]().
- **Pi:** Maps subagents via `pi-subagents` extension tools and todo handling via task extensions or `TODO.md` [skills/using-superpowers/references/pi-tools.md:5-16]().
- **OpenCode:** Dynamically maps actions based on host version via `V1_MAPPING` or `V2_MAPPING` constants [.opencode/plugins/superpowers.js:77-108](). For instance, OpenCode V1 maps mutations to `apply_patch` and subagents to `task`, whereas OpenCode V2 maps mutations to `patch` / `write` / `edit` and subagents to `subagent` with `sessionID` continuation [.opencode/plugins/superpowers.js:77-108]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ReqAction["Skill requests tool execution (e.g., Subagent dispatch, File edit)"]
    end

    subgraph "Code Entity Space (Tool Mapping Layer)"
        V1Map["V1_MAPPING constant (.opencode/plugins/superpowers.js)"]
        V2Map["V2_MAPPING constant (.opencode/plugins/superpowers.js)"]
        CodexRef["codex-tools.md (spawn_agent / wait_agent)"]
        GeminiRef["gemini-tools.md (activate_skill / invoke_agent)"]
        AntigravityRef["antigravity-tools.md (invoke_subagent / write_to_file)"]
        PiRef["pi-tools.md (subagent / task)"]
        ClaudeRef["claude-code-tools.md (Agent / Skill)"]
    end

    subgraph "Concrete Host Tools"
        CC_Tools["Claude: Skill / Agent"]
        Codex_Tools["Codex: spawn_agent / wait_agent"]
        Gemini_Tools["Gemini: activate_skill / invoke_agent"]
        Ag_Tools["Antigravity: invoke_subagent / write_to_file"]
        Pi_Tools["Pi: subagent / task"]
        OC_Tools["OpenCode: task / subagent / patch / shell"]
    end

    ReqAction --> V1Map & V2Map & CodexRef & GeminiRef & AntigravityRef & PiRef & ClaudeRef
    V1Map --> OC_Tools
    V2Map --> OC_Tools
    CodexRef --> Codex_Tools
    GeminiRef --> Gemini_Tools
    AntigravityRef --> Ag_Tools
    PiRef --> Pi_Tools
    ClaudeRef --> CC_Tools
```
Sources: [.opencode/plugins/superpowers.js:77-108](), [skills/using-superpowers/references/codex-tools.md:1-45](), [skills/using-superpowers/references/gemini-tools.md:1-21](), [skills/using-superpowers/references/antigravity-tools.md:1-17](), [skills/using-superpowers/references/pi-tools.md:5-16](), [skills/using-superpowers/references/claude-code-tools.md:1-16]()

---

## The Mandatory Skill Check Protocol

The `using-superpowers` meta-skill enforces strict invocation discipline via the **1% Rule**.

### The 1% Rule
If an agent perceives even a 1% chance that a skill applies to the current task, it **must** invoke that skill before executing any other action—including asking clarifying questions or checking files [skills/using-superpowers/SKILL.md:10-21]().

```mermaid
graph TD
    subgraph "Invocation Protocol (using-superpowers)"
        Start["Task Received"] --> Check{"1% Rule Check"}
        Check -- "Skill Applies" --> Load["Invoke Tool via Harness Bridge"]
        Load --> Announce["Announce 'Using [skill] to [purpose]'"]
        Announce --> Execute["Follow SKILL.md Instructions Exactly"]
        Check -- "No Skill" --> Default["Standard Agent Response"]
    end

    subgraph "Code Entity Space"
        Load --- ToolCC["Skill / Agent (Claude Code)"]
        Load --- ToolCodex["spawn_agent / wait_agent (Codex)"]
        Load --- ToolGemini["activate_skill / invoke_agent (Gemini)"]
        Load --- ToolAg["invoke_subagent (Antigravity)"]
        Load --- ToolPi["subagent (Pi)"]
        Load --- ToolOC["skill / subagent (OpenCode)"]
    end
```
Sources: [skills/using-superpowers/SKILL.md:10-25]()

### Red Flags and Rationalization Prevention
Agents are barred from bypassing skills using common rationalizations, tracked in the red flags table [skills/using-superpowers/SKILL.md:33-51]().

| Thought | Reality |
|---------|---------|
| "This is just a simple question" | Questions are tasks. Check for skills. |
| "I need more context first" | Skill check comes BEFORE clarifying questions. |
| "Let me explore the codebase first" | Skills tell you HOW to explore. Check first. |
| "This doesn't need a formal skill" | If a skill exists, use it. |
| "I remember this skill" | Skills evolve. Read current version. |
| "This doesn't count as a task" | Action = task. Check for skills. |

Sources: [skills/using-superpowers/SKILL.md:33-51]()

---

## Skill Priority and Resolution

When multiple skills match or share identifiers, the system resolves them via a three-tier hierarchy:
1. **Project Skills:** Local repository directory (`skills/`).
2. **Personal Skills:** User-level directories (`~/.claude/skills/`, `~/.agents/skills/`, `~/.gemini/skills/`).
3. **Superpowers Skills:** Core plugin library.

Higher-priority tiers allow users to shadow or override core Superpowers skills seamlessly.

Sources: [skills/using-superpowers/SKILL.md:52-65](), [skills/using-superpowers/references/gemini-tools.md:26-29]()

---

# Page: Skill Priority and Overriding

# Skill Priority and Overriding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/INSTALL.md](.opencode/INSTALL.md)
- [docs/README.opencode.md](docs/README.opencode.md)
- [tests/opencode/setup.sh](tests/opencode/setup.sh)
- [tests/opencode/test-plugin-loading.sh](tests/opencode/test-plugin-loading.sh)
- [tests/opencode/test-priority.sh](tests/opencode/test-priority.sh)
- [tests/opencode/test-tools.sh](tests/opencode/test-tools.sh)

</details>



## Purpose and Scope

This page details the three-tier skill priority system and shadowing mechanism implemented within the Superpowers framework [docs/README.opencode.md:97-100](). It explains how runtimes resolve conflicts when identical skill names exist across multiple filesystem scopes, covering directory structures, path resolution precedence, configuration hooks, and platform-specific variations [.opencode/INSTALL.md:131-135](), [tests/opencode/test-priority.sh:1-7]().

Sources: [docs/README.opencode.md:97-100](), [.opencode/INSTALL.md:131-135](), [tests/opencode/test-priority.sh:1-7]()

---

## The Three-Tier Priority System

When an AI agent or human user invokes a skill by name, the underlying harness searches configured skill directories in a strict hierarchical order. This shadowing mechanism allows developers to customize or override core Superpowers workflows without modifying the central repository [docs/README.opencode.md:97-100]().

| Priority Level | Tier | Scope | Typical Filesystem Location |
| :--- | :--- | :--- | :--- |
| **1 (Highest)** | **Project Skills** | Repository-specific workflows and overrides | `.opencode/skills/` [docs/README.opencode.md:93-95]() |
| **2** | **Personal Skills** | User-specific preferences across all local projects | `~/.config/opencode/skills/` [docs/README.opencode.md:74-74]() |
| **3 (Lowest)** | **Superpowers** | Standard bundled library provided by the core plugin | `.../superpowers/skills/` [tests/opencode/setup.sh:22-23]() |

**Precedence Exception:** Explicit local system instructions (such as `CLAUDE.md`, `GEMINI.md`, `AGENTS.md`, or direct user prompts) always take absolute precedence over any loaded skill definition [skills/using-superpowers/SKILL.md:62-63](). If a core skill enforces a rule that contradicts a project-level instruction file, the project instruction wins [skills/using-superpowers/SKILL.md:62-63]().

Sources: [docs/README.opencode.md:74-95](), [tests/opencode/setup.sh:22-23](), [skills/using-superpowers/SKILL.md:62-63]()

---

## Technical Implementation and Resolution Logic

The resolution logic maps a requested skill identifier to a physical `SKILL.md` file on disk. In integrations like OpenCode, search paths are registered via initialization hooks [.opencode/plugins/superpowers.js:12-12](), [docs/README.opencode.md:123-126]().

1. **Directory Registration**: The plugin registers the core `skills` directory during startup. For OpenCode V1, this is handled via the `config` hook injecting into `config.skills.paths` [docs/README.opencode.md:123-126](). For OpenCode V2, registration occurs via the `setup()` function using `ctx.skill.transform()` [docs/README.opencode.md:123-126]().
2. **Search Precedence**: The harness iterates through search paths. Project-level directories override personal configurations, which in turn shadow bundled core skills [docs/README.opencode.md:97-100]().
3. **Frontmatter Parsing**: Discovered directories are inspected for a valid `SKILL.md` containing YAML frontmatter (`name` and `description`) [docs/README.opencode.md:80-91]().
4. **Integration Testing**: Test suites such as `tests/opencode/test-priority.sh` establish fixtures across all three tiers to verify correct resolution behavior [tests/opencode/test-priority.sh:20-63]().

### Code Entity Space to Natural Language Space: Priority Resolution

This diagram bridges natural language priority concepts to the underlying code entities, configuration scripts, and test harnesses responsible for resolution.

Title: "Mapping Priority Concepts to OpenCode Code Entities"
```mermaid
graph TD
    subgraph "CodeSpace"
        PLUGIN_JS["superpowers.js"]
        V1_HOOK["V1_config_hook"]
        V2_TRANSFORM["ctx.skill.transform"]
        PRIORITY_TEST["tests/opencode/test-priority.sh"]
    end

    subgraph "DataFiles"
        PROJ_DIR[".opencode/skills/priority-test/SKILL.md"]
        PERS_DIR["~/.config/opencode/skills/priority-test/SKILL.md"]
        CORE_DIR["superpowers/skills/priority-test/SKILL.md"]
    end

    subgraph "NaturalLanguageSpace"
        TIER_SYSTEM["Three-Tier Priority System"]
        SHADOWING["Shadowing Mechanism"]
        TEST_VERIFY["Priority Validation"]
    end

    PLUGIN_JS --> V1_HOOK
    PLUGIN_JS --> V2_TRANSFORM
    V1_HOOK --> PROJ_DIR
    V2_TRANSFORM --> PERS_DIR
    PRIORITY_TEST --> PROJ_DIR
    PRIORITY_TEST --> PERS_DIR
    PRIORITY_TEST --> CORE_DIR

    PROJ_DIR -.-> TIER_SYSTEM
    PERS_DIR -.-> TIER_SYSTEM
    CORE_DIR -.-> SHADOWING
    PRIORITY_TEST -.-> TEST_VERIFY
```
Sources: [.opencode/plugins/superpowers.js:12-12](), [docs/README.opencode.md:123-126](), [tests/opencode/test-priority.sh:20-63]()

---

## The Bootstrap Mechanism and Priority

Unlike standard workflow skills which are loaded on-demand via the native `skill` tool, the `using-superpowers` meta-skill is injected automatically into sessions to enforce the instruction priority hierarchy [skills/using-superpowers/SKILL.md:10-16](), [docs/README.opencode.md:127-129]().

1. **Bootstrap Injection**: In OpenCode V1, `experimental.chat.messages.transform` modifies initial user messages [docs/README.opencode.md:127-128](). In OpenCode V2, `ctx.session.hook("context")` handles context injection [docs/README.opencode.md:127-129]().
2. **Core Source Fallback**: The bootstrap specifically loads the core `using-superpowers/SKILL.md` from the internal library to guarantee the meta-protocol is present regardless of personal or project overrides [.opencode/plugins/superpowers.js:121-128]().

Sources: [.opencode/plugins/superpowers.js:121-128](), [docs/README.opencode.md:127-129](), [skills/using-superpowers/SKILL.md:10-16]()

---

## Platform-Specific Priority and Tool Mapping

While logical priority rules remain consistent across platforms, directory layouts and available tool mappings vary [.opencode/INSTALL.md:131-135]().

### Directory Layouts
* **Project Tier**: `.opencode/skills/` (OpenCode), `.claude/skills/` (Claude Code), etc. [docs/README.opencode.md:93-95]()
* **Personal Tier**: `~/.config/opencode/skills/` [docs/README.opencode.md:74-74]()
* **Core Superpowers Tier**: Bundled inside plugin storage directories [tests/opencode/setup.sh:22-25]()

### Code Entity Space: Cross-Platform Tool Mapping

This diagram maps abstract skill action requests (Natural Language Space) to version-specific tool dispatch handlers (Code Entity Space) managed during bootstrap.

Title: "Cross-Platform Tool Mapping and Execution"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ACT_TODO["Create a todo item"]
        ACT_SUB["Dispatch subagent"]
        ACT_SKILL["Invoke skill by name"]
        ACT_FILE["Edit or patch files"]
    end

    subgraph "CodeSpace"
        V1_TODO["todowrite"]
        V1_SUB["task_subagent_type"]
        V1_SKILL["skill_tool"]
        V1_FILE["apply_patch"]
        
        V2_MD["Markdown tracking"]
        V2_SUB["subagent_agent_sessionID"]
        V2_SKILL["skill_tool"]
        V2_FILE["patch_write_edit"]
    end

    ACT_TODO --> V1_TODO
    ACT_TODO --> V2_MD
    ACT_SUB --> V1_SUB
    ACT_SUB --> V2_SUB
    ACT_SKILL --> V1_SKILL
    ACT_SKILL --> V2_SKILL
    ACT_FILE --> V1_FILE
    ACT_FILE --> V2_FILE
```
Sources: [.opencode/INSTALL.md:138-161](), [docs/README.opencode.md:147-170]()

---

## Creating Overrides

To shadow a core skill or define a custom project workflow, place a `SKILL.md` file inside the corresponding priority directory using the exact name of the skill to be overridden [docs/README.opencode.md:74-95]().

1. **Select Scope**: Determine whether the override should be project-specific (`.opencode/skills/<skill-name>/`) or personal (`~/.config/opencode/skills/<skill-name>/`) [docs/README.opencode.md:74-95]().
2. **Create Structure**: Ensure the directory matches the skill name exactly.
3. **Draft Frontmatter**: Provide valid YAML frontmatter containing `name` and `description` [docs/README.opencode.md:80-91]().

**Example Project Override Directory Structure:**
```text
my-repository/
├── .opencode/
│   └── skills/
│       └── brainstorming/
│           └── SKILL.md  # Shadows core brainstorming skill for this repo
└── src/
```

Sources: [docs/README.opencode.md:74-95]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)

</details>



The architecture of Superpowers is designed around a single core requirement: deliver identical, structured AI coding workflows across multiple distinct AI harnesses and coding environments without modifying the underlying skill definitions. This page provides a high-level overview of the internal design and major subsystems supporting version `7.0.2` [[.claude-plugin/plugin.json:4-4]()].

For details on specific subsystems, refer to the child pages:
- Dual Repository Design: See [Dual Repository Design](#4.1)
- Skills Repository Management: See [Skills Repository Management](#4.2)
- Multi-Platform Integration: See [Multi-Platform Integration](#4.3)
- Session Lifecycle and Bootstrap: See [Session Lifecycle and Bootstrap](#4.4)
- Skills Discovery and Resolution: See [Skills Discovery and Resolution](#4.5)
- Tool Mapping Layer: See [Tool Mapping Layer](#4.6)

---

## 4.1 Dual Repository Design

Superpowers manages its distribution and source code through a separation between the plugin shim layer and the core skills repository structure, ensuring versioning alignment and clean integration across distribution channels [[.claude-plugin/plugin.json:1-20]()]. The versioning strategy coordinates releases across platforms while preserving a single source of truth for all workflows.

For details, see [Dual Repository Design](#4.1).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## 4.2 Skills Repository Management

The skills library is organized around the `skills/` directory layout, managing bundled skills alongside personal and project-specific override directories. Lifecycle management handles updates, skill versioning, and structure validation to prevent instructions from exceeding context compaction thresholds [[RELEASE-NOTES.md:20-28]()].

For details, see [Skills Repository Management](#4.2).

Sources: [RELEASE-NOTES.md:20-28]()

---

## 4.3 Multi-Platform Integration

A single skills library operates across diverse AI harnesses (such as Claude Code, Codex, OpenCode, and Gemini CLI) by utilizing a harness adaptation layer. Tool-mapping references translate harness-neutral instruction actions into concrete native platform tool calls.

For details, see [Multi-Platform Integration](#4.3).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## 4.4 Session Lifecycle and Bootstrap

At the start of every session, initialization hooks inject the `using-superpowers` meta-skill bootstrap into the model's context [[RELEASE-NOTES.md:20-38]()]. This mechanism handles context injection, compaction recovery, and runtime environment detection across supported platforms like OpenCode, Pi, and Hermes Agent.

For details, see [Session Lifecycle and Bootstrap](#4.4).

Sources: [RELEASE-NOTES.md:20-38]()

---

## 4.5 Skills Discovery and Resolution

Superpowers relies on consistent discovery algorithms, frontmatter parsing, and path resolution to locate and load relevant markdown skill files on demand. This enables agents to navigate the library efficiently without cluttering the initial context window.

For details, see [Skills Discovery and Resolution](#4.5).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## 4.6 Tool Mapping Layer

Because different harnesses expose different capabilities, the tool mapping layer under `skills/using-superpowers/references/` maps harness-neutral actions to concrete tool implementations on Claude Code, Codex, Gemini, Pi, Antigravity, and OpenCode.

For details, see [Tool Mapping Layer](#4.6).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## System Architecture Diagrams

### Diagram: Natural Language to Code Entity: Session Start and Bootstrap Injection

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SessionInitialization[""Session Startup Hook""]
        MetaSkill[""Using Superpowers Bootstrap""]
    end

    subgraph "CodeEntitySpace"
        HookScript[""hooks/session-start""]
        PolyglotWrapper[""hooks/run-hook.cmd""]
        BootstrapSkill[""skills/using-superpowers/SKILL.md""]
        PluginConfig[".claude-plugin/plugin.json"]
    end

    SessionInitialization --> HookScript
    HookScript --> PolyglotWrapper
    PolyglotWrapper --> BootstrapSkill
    PluginConfig --> HookScript
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:20-23]()

### Diagram: Natural Language to Code Entity: Skill Discovery and Tool Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HarnessNeutralAction[""Harness-Neutral Action Execution""]
        ToolTranslation[""Platform Tool Mapping""]
    end

    subgraph "CodeEntitySpace"
        ToolRefClaude[""skills/using-superpowers/SKILL.md""]
        SharedSkillsDir[""skills/skills/*/SKILL.md""]
        PluginJson[".claude-plugin/plugin.json"]
    end

    HarnessNeutralAction --> SharedSkillsDir
    ToolTranslation --> ToolRefClaude
    PluginJson --> SharedSkillsDir
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-50]()

---

# Page: Dual Repository Design

# Dual Repository Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)

</details>



## Purpose and Scope

This document explains the dual repository architecture that separates the Superpowers system into two components: a lightweight plugin shim (the primary repository `obra/superpowers`) and a separate skills repository (referenced via `SUPERPOWERS_SKILLS_ROOT`). This separation enables independent versioning, multi-platform support across Claude Code, Codex, Cursor, Devin, Gemini CLI, OpenCode, Muse, Qwen Code, and others, and automatic skill updates without requiring a full plugin reinstallation.

Sources: [.claude-plugin/plugin.json:1-4](), [RELEASE-NOTES.md:3-3]()

## Architectural Separation

The Superpowers system is structured as a two-component system. The plugin repository contains the infrastructure, platform-specific manifests, and session-start hooks, while the skills repository contains the actual logic, prompts, and behavioral guidance.

**Repository Separation Architecture**

```mermaid
graph TB
    subgraph "obra/superpowers [Plugin Repository]"
        PluginManifest[".claude-plugin/plugin.json<br/>name: superpowers<br/>version: 7.0.2"]
        Marketplace[".claude-plugin/marketplace.json<br/>name: superpowers-dev"]
        Hooks["hooks/<br/>session-start<br/>hooks.json"]
        PlatformAdapters["Platform Adapters<br/>.cursor-plugin/<br/>.codex-plugin/<br/>.devin-plugin/<br/>.hermes-plugin/<br/>.opencode-plugin/<br/>.muse-plugin/"]
        SharedLogic["lib/skills-core.js<br/>Shared skill discovery"]
    end

    subgraph "Skills Source [Logic Layer]"
        SkillsRoot["skills/<br/>The 'Brain'"]
        CoreSkills["skills/brainstorming/<br/>skills/writing-plans/<br/>skills/subagent-driven-development/"]
        MetaSkills["skills/using-superpowers/"]
        TechSkills["skills/test-driven-development/<br/>skills/systematic-debugging/"]
    end

    subgraph "Local Installation Environment"
        ConfigDir["~/.config/superpowers/"]
        SkillsClone["~/.config/superpowers/skills/<br/>Local skills directory"]
        EnvVar["SUPERPOWERS_SKILLS_ROOT<br/>Points to skills clone"]
    end

    PluginManifest -->|"Version: 7.0.2"| Hooks
    Hooks -->|"Session start: update"| SkillsClone
    SkillsRoot -->|"Projected into"| SkillsClone
    SkillsClone -->|"Contains"| CoreSkills
    SkillsClone -->|"Contains"| MetaSkills

    PlatformAdapters -->|"Reference via"| EnvVar
    EnvVar -->|"Resolves to"| SkillsClone
    SharedLogic -->|"Parses skills in"| SkillsClone
```

Sources: [.claude-plugin/plugin.json:1-20](), [.claude-plugin/marketplace.json:1-20]()

## Plugin Repository (`obra/superpowers`)

The plugin repository acts as the entry point for AI assistants. It contains the metadata and hooks required to bootstrap the environment and map platform-specific tools to Superpowers logic.

### Plugin Contents

| Component | Path | Purpose |
|-----------|------|---------|
| Plugin manifest | `.claude-plugin/plugin.json` | Core metadata and version (`7.0.2`) |
| Marketplace manifest | `.claude-plugin/marketplace.json` | Development marketplace definition |
| Codex Sync Script | `scripts/sync-to-codex-plugin.sh` | Deterministic rsync to Codex repository |
| SDD Workspace | `.superpowers/sdd/<plan-basename>/` | Plan-scoped scratch space for subagent ledgers |

The plugin manifest defines the plugin identity and versioning:
[.claude-plugin/plugin.json:1-20]()

The marketplace manifest configures distribution channels:
[.claude-plugin/marketplace.json:1-20]()

Sources: [.claude-plugin/plugin.json:1-20](), [.claude-plugin/marketplace.json:1-20]()

## Skills Repository Logic

The skills repository functions as the behavioral "brain" of the system, containing core workflows like brainstorming, subagent-driven development, and plan execution. Large skills are modularized into `references/` files so they survive compaction across harnesses [RELEASE-NOTES.md:20-37]().

**Skill Execution and Code Entity Mapping**

```mermaid
graph TD
    subgraph "Skill Entity (e.g., skills/subagent-driven-development/)"
        SkillMD["SKILL.md<br/>Core Instructions"]
        ReReviewPrompt["re-review-prompt.md<br/>Scoped Fix Validation"]
        SDDLedger[".superpowers/sdd/PLAN/ledger.json<br/>Plan-Scoped Progress"]
    end

    subgraph "Execution Harness"
        Controller["AI Controller (e.g. Claude Code)"]
        Subagent["Implementer / Reviewer"]
    end

    SkillMD -->|"Orchestrates"| Subagent
    ReReviewPrompt -->|"Validates fixes"| Subagent
    Subagent -->|"Writes to"| SDDLedger
    Controller -->|"Adjudicates via"| SDDLedger
```

Sources: [RELEASE-NOTES.md:20-37]()

## Versioning Strategy

The dual repository design uses a decoupled versioning strategy to balance platform stability with rapid skill improvement.

| Aspect | Plugin Repository (`obra/superpowers`) | Skills Layer |
|--------|---------------------------------------|---------------------------------------------|
| **Version** | Semantic (e.g., `7.0.2`) [.claude-plugin/plugin.json:4-4]() | Rolling / Commit-based |
| **Release** | Infrastructure changes, harness additions | Continuous (Skill refinements) |
| **Update** | Manual/Marketplace update | Automatic (Git pull or session-start hook) |
| **Harnesses** | Claude, Codex, Cursor, Devin, OpenCode, Muse, etc. | Unified across all harnesses |

Sources: [.claude-plugin/plugin.json:4-4](), [RELEASE-NOTES.md:3-5]()

## Multi-Platform Integration

The design allows a single set of skills to be projected into multiple AI environments via harness adaptation layers and configuration files.

| Platform | Entry Point | Integration Mechanism |
|----------|-------------|-----------------------|
| **Claude Code** | `/plugin install` | Official Marketplace or local dev install |
| **OpenCode** | Native API / `.opencode/plugins/superpowers.js` | Skills register through plugin entrypoint [RELEASE-NOTES.md:33-38]() |
| **Pi** | `./.pi/extensions/superpowers.ts` | Pi extension and package configuration [RELEASE-NOTES.md:24-28]() |
| **Codex** | `.codex-plugin/` | Deterministic sync via `sync-to-codex-plugin.sh` |

Sources: [RELEASE-NOTES.md:20-42]()

---

# Page: Skills Repository Management

# Skills Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)
- [tests/skill-layout/test-no-dev-files-in-skills.sh](tests/skill-layout/test-no-dev-files-in-skills.sh)

</details>



This document covers the lifecycle of the skills repository in Superpowers: layout, versioning strategy, multi-file synchronization via `scripts/bump-version.sh`, auto-updates, personal and project skill directories, integrity checks, and branch-based development workflows. The skills repository serves as the canonical source of truth for structured AI guidance, managed as a Git repository that is initialized and synchronized across multiple platforms including Claude Code, Cursor, OpenCode, Codex, Gemini CLI, Devin CLI, and Pi.

For information about how skills are discovered and loaded at runtime, see `4.5. Skills Discovery and Resolution` (internal reference). For platform-specific integration details, see `4.3. Multi-Platform Integration` (internal reference). For the overall plugin architecture, see `4.1. Dual Repository Design` (internal reference).

Sources: `README.md:1-35()`, `skills/writing-skills/SKILL.md:1-20()`

## Skills Library Layout and Directory Tiers

Superpowers organizes its reusable AI guidance into structured skill units. Each skill resides in its own directory under the root `skills/` library [skills/writing-skills/SKILL.md:72-80](). Personal and project skill directories supplement bundled skills by allowing users and teams to override or extend functionality locally.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Bundled Skills Library"]
        N2["Personal Skills Directory"]
        N3["Project-Specific Overrides"]
    end
    subgraph "Code Entity Space"
        C1["skills/"]
        C2["~/.claub/skills/ or ~/.agents/skills/"]
        C3[".superpowers/skills/"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
```

Sources: `skills/writing-skills/SKILL.md:10-15()`

| Directory Tier | Path / Code Entity | Purpose |
|----------------|--------------------|---------|
| Bundled Skills | `skills/` | Canonical library shipped with the Superpowers repository, containing core instruction modules like `writing-skills`, `brainstorming`, and `executing-plans` [skills/writing-skills/SKILL.md:72-80]() |
| Personal Skills | `~/.claude/skills/` or `~/.agents/skills/` | Runtime-specific and cross-runtime user directories where personal skills persist across projects [skills/writing-skills/SKILL.md:10-15]() |
| Project Skills | Project-local directories | Local repository extensions or project-specific skill modifications |

Sources: `skills/writing-skills/SKILL.md:10-15()`, `skills/writing-skills/SKILL.md:72-80()`

## Repository Layout and Package Definition

The Superpowers repository is structured around a modular skills library (`skills/`) alongside harness-specific configuration manifests and runtime scripts. The root `package.json` defines project metadata, node module type, and integration paths for platforms like Pi and OpenCode [package.json:1-23]().

```mermaid
graph TB
    RepoRoot["superpowers<br/>(Repository Root)"]
    PkgJSON["package.json<br/>(Version & Manifest)"]
    SkillsDir["skills/<br/>(Skills Library)"]
    PiConfig["pi.extensions / pi.skills<br/>(package.json:15-22)"]
    OpenCodeMain["main: .opencode/plugins/superpowers.js<br/>(package.json:6)"]

    RepoRoot --> PkgJSON
    RepoRoot --> SkillsDir
    PkgJSON --> PiConfig
    PkgJSON --> OpenCodeMain

    subgraph "Code Entities"
        PkgJSON
        PiConfig
        OpenCodeMain
    end
```

Sources: `package.json:1-23()`

| Component | Code Entity / Path | Purpose |
|-----------|--------------------|---------|
| Package Manifest | `package.json` | Declares package metadata, version `7.0.1`, and harness integration pointers [package.json:1-5]() |
| OpenCode Entrypoint | `package.json` (`main`) | Points to `.opencode/plugins/superpowers.js` [package.json:6]() |
| Pi Extension/Skills | `package.json` (`pi`) | Registers extension paths (`./.pi/extensions/superpowers.ts`) and skill directories (`./skills`) [package.json:15-22]() |

Sources: `package.json:1-23()`

## Versioning Strategy and Drift Detection

Superpowers enforces strict version synchronization across all declared platform manifests using `scripts/bump-version.sh`. The script prevents version drift by auditing the repository and verifying that all JSON and YAML configuration files point to the same version string [scripts/bump-version.sh:3-9]().

### Version Management Script Mechanics

The script interacts with manifest files via `read_json_field`, `write_json_field`, `read_yaml_field`, and `write_yaml_field` functions, utilizing `jq` and `yq` to process dotted field paths [scripts/bump-version.sh:26-60]().

```mermaid
sequenceDiagram
    participant User as Maintainer
    participant Script as scripts/bump-version.sh
    participant Config as .version-bump.json
    participant Manifests as JSON/YAML Manifests

    User->>Script: Execute cmd_check / cmd_audit / cmd_bump
    Script->>Config: Read declared files via declared_files()
    loop For Each Declared File
        Script->>Manifests: read_manifest_field()
    end
    
    alt cmd_check
        Script->>Script: Compare versions for drift (cmd_check())
    else cmd_audit
        Script->>Script: Scan repo for undeclared version strings (cmd_audit())
    else cmd_bump
        Script->>Manifests: write_manifest_field() with new version
    end
```

Sources: `scripts/bump-version.sh:26-231()`

### Key Functions in `scripts/bump-version.sh`

- `read_json_field()`: Converts dotted paths (e.g., `plugins.0.version`) into `jq` array/object selector expressions and extracts values [scripts/bump-version.sh:26-32]().
- `write_json_field()`: Modifies JSON manifests atomically via a temporary file `[file].tmp` [scripts/bump-version.sh:35-41]().
- `cmd_check()`: Verifies that all declared manifests share an identical version, reporting drift if counts differ [scripts/bump-version.sh:116-152]().
- `cmd_audit()`: Scans the entire repository (excluding `.git`, `node_modules`, and configured patterns) to ensure no undeclared files retain old version strings [scripts/bump-version.sh:154-226]().

Sources: `scripts/bump-version.sh:26-226()`

## Skill Integrity and Layout Validation

To maintain cleanliness and prevent development-only files from being installed into runtime skill directories, the test suite executes automated layout verification checks [tests/skill-layout/test-no-dev-files-in-skills.sh:1-12]().

```mermaid
graph TD
    TestRunner["tests/skill-layout/test-no-dev-files-in-skills.sh"]
    FindFiles["find skills/ -type f (CREATION-LOG.md, test-*.md)"]
    CheckResult{"Files Found?"}
    FailBuild["Exit 1: Fail on leaked dev files"]
    PassBuild["PASS: Clean skill layout"]

    TestRunner --> FindFiles
    FindFiles --> CheckResult
    CheckResult -->|Yes| FailBuild
    CheckResult -->|No| PassBuild
```

Sources: `tests/skill-layout/test-no-dev-files-in-skills.sh:1-26()`

- `tests/skill-layout/test-no-dev-files-in-skills.sh`: Scans the `skills/` directory to ensure no scratch files, creation logs, or test scenario files are bundled into distribution packages [tests/skill-layout/test-no-dev-files-in-skills.sh:16-24]().

Sources: `tests/skill-layout/test-no-dev-files-in-skills.sh:1-26()`

---

# Page: Multi-Platform Integration

# Multi-Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [.muse-plugin/marketplace.json](.muse-plugin/marketplace.json)
- [.muse-plugin/plugin.json](.muse-plugin/plugin.json)
- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)

</details>



This page explains how a single skills library works across all harnesses via the harness adaptation layer and tool-mapping references. It details how abstract actions requested by Superpowers skills map to concrete platform-specific tools, hooks, and configuration files across Claude Code, Codex, OpenCode, Cursor, Gemini CLI, Devin CLI, Hermes Agent, Pi, Antigravity, Kimi Code, Muse, Qwen Code, GitHub Copilot CLI, Grok Build CLI, and Factory Droid.

---

## 1. Integration Mechanism Overview

Superpowers targets multiple platforms, each with a different plugin API and toolset. The system provides a unified, harness-neutral interface for skills while adapting to platform-specific tool names, execution contexts, and capability restrictions.

| Platform | Registration Manifest | Context Injection Hook / Mechanism | Skill Discovery & Tool Mapping |
|---|---|---|---|
| **Claude Code** | `.claude-plugin/plugin.json` | `SessionStart` via `hooks/hooks.json` | Claude Code `Skill` tool, `references/claude-code-tools.md` |
| **Cursor** | `.cursor-plugin/plugin.json` | `sessionStart` via `hooks/hooks-cursor.json` | Cursor `Skill` tool |
| **Codex** | `.codex-plugin/plugin.json` | Native discovery | Native `~/.agents/skills/`, `references/codex-tools.md` |
| **Gemini CLI** | `gemini-extension.json` | `contextFileName` (`GEMINI.md`) | `activate_skill` tool, `references/gemini-tools.md` |
| **Pi** | `pi-extension.json` | `session-start` extension | Native skills, `references/pi-tools.md` |
| **Antigravity** | `agy` manifest | First-message bootstrap | Native tool calls, `references/antigravity-tools.md` |
| **Hermes Agent** | `plugin.yaml` | `pre_llm_call` hook | `read_file` fallback, `references/hermes-tools.md` |
| **Kimi Code** | `.kimi-plugin/plugin.json` | `sessionStart` hook | Native `Skill` tool, `Agent`, `AskUserQuestion`, `TodoList` |
| **Muse** | `.muse-plugin/plugin.json` | `SessionStart` via `hooks/session-start` | Native capabilities manifest |

Sources: [.claude-plugin/plugin.json:1-20](), [.cursor-plugin/plugin.json:1-23](), [.codex-plugin/plugin.json:1-48](), [.kimi-plugin/plugin.json:1-38](), [.muse-plugin/plugin.json:1-89](), [skills/using-superpowers/SKILL.md:52-60]()

---

## 2. Harness Adaptation Architecture

The harness adaptation layer bridges the gap between the platform's native environment and the shared Superpowers skill library (`skills/`).

### Title: Harness Adaptation Data Flow

```mermaid
graph TD
    subgraph "Harness_Plugin_Manifests"
        CC_Manifest[".claude-plugin/plugin.json"]
        CU_Manifest[".cursor-plugin/plugin.json"]
        CX_Manifest[".codex-plugin/plugin.json"]
        KM_Manifest[".kimi-plugin/plugin.json"]
        MU_Manifest[".muse-plugin/plugin.json"]
        GE_Manifest["gemini-extension.json"]
    end

    subgraph "Hook_Dispatcher_Layer"
        CC_Hooks["hooks/hooks.json"]
        CU_Hooks["hooks/hooks-cursor.json"]
        RunHook["hooks/run-hook.cmd"]
        SessionStart["hooks/session-start"]
    end

    subgraph "Reference_Tool_Mapping"
        ClaudeTools["references/claude-code-tools.md"]
        CodexTools["references/codex-tools.md"]
        GeminiTools["references/gemini-tools.md"]
        PiTools["references/pi-tools.md"]
        AntigravityTools["references/antigravity-tools.md"]
    end

    subgraph "Shared_Skills_Library"
        SkillLibrary["skills/**/*.SKILL.md"]
    end

    CC_Manifest --> CC_Hooks
    CU_Manifest --> CU_Hooks
    CC_Hooks --> RunHook
    CU_Hooks --> RunHook
    RunHook --> SessionStart
    
    SessionStart --> SkillLibrary
    KM_Manifest --> SkillLibrary
    MU_Manifest --> SkillLibrary
    CX_Manifest --> CodexTools
    GE_Manifest --> GeminiTools
    SkillLibrary --> ClaudeTools
    SkillLibrary --> CodexTools
    SkillLibrary --> GeminiTools
    SkillLibrary --> PiTools
    SkillLibrary --> AntigravityTools
```

Sources: [.claude-plugin/plugin.json:1-20](), [.kimi-plugin/plugin.json:1-38](), [.muse-plugin/plugin.json:1-89](), [skills/using-superpowers/SKILL.md:52-60]()

---

## 3. Polyglot Dispatch and Hook Execution

Platforms like Claude Code and Cursor execute startup hooks using a polyglot wrapper script (`hooks/run-hook.cmd`) that runs successfully under both Windows CMD.exe and Unix shells.

1. **Windows Execution**: CMD.exe processes the batch header, locates `bash.exe` (e.g., Git for Windows via standard paths), and invokes the underlying bash hook script.
2. **Unix Execution**: POSIX shells treat the batch block as a heredoc (`: << 'CMDBLOCK'`) and execute the bash script directly.
3. **JSON Output Normalization**: Claude Code expects additional context under `hookSpecificOutput.additionalContext`, whereas Cursor expects a top-level `additional_context` property.

Sources: [skills/using-superpowers/SKILL.md:52-60]()

---

## 4. Tool Mapping References

Skills are written using abstract, harness-agnostic actions ("dispatch a subagent", "create a todo", "read a file"). Each platform defines specific tool mappings in reference markdown files located under `skills/using-superpowers/references/`.

### Kimi Code Tool Mapping
Kimi Code maps Superpowers skill concepts directly via its manifest (`.kimi-plugin/plugin.json`) [\.kimi-plugin/plugin.json:25-25]() and agent interface:
- **Clarifying Questions**: When a skill instructs the agent to ask the user questions, choose options, or wait for input, the agent must call Kimi Code's `AskUserQuestion` tool with 1 question and 2–4 concrete options (suffixing the recommended option label with `(Recommended)`) [\.kimi-plugin/plugin.json:25-25]().
- **Task Tracking**: `TodoWrite` maps to Kimi Code's `TodoList` tool [\.kimi-plugin/plugin.json:25-25]().
- **Subagent Dispatch**: General-purpose task dispatch maps to the `Agent` tool. Coding/review tasks use `subagent_type: "coder"`, exploration uses `subagent_type: "explore"`, and planning uses `subagent_type: "plan"` [\.kimi-plugin/plugin.json:25-25]().

### Codex Tool Mapping
Codex relies on multi-agent feature flags and specific invocation semantics defined in `skills/using-superpowers/references/codex-tools.md` [skills/using-superpowers/references/codex-tools.md:1-11]():
- **Multi-Agent Configuration**: Enabled via `multi_agent = true` in `~/.codex/config.toml` [skills/using-superpowers/references/codex-tools.md:5-8]().
- **Spawning**: `spawn_agent` with `fork_turns: "none"` provides clean context [skills/using-superpowers/references/codex-tools.md:17-18]().
- **Fix Rounds**: `followup_task` resumes implementers [skills/using-superpowers/references/codex-tools.md:25-26]().
- **Waiting**: `wait_agent` acts as an event subscription with bounded stretches (300,000 to 600,000 ms) [skills/using-superpowers/references/codex-tools.md:40-52]().

Sources: [.kimi-plugin/plugin.json:1-38](), [skills/using-superpowers/references/codex-tools.md:1-79](), [skills/using-superpowers/references/gemini-tools.md:1-63]()

---

## 5. Natural Language Space to Code Entity Space

To illustrate how abstract agent instructions translate into concrete system executions across different runtimes, the following diagrams bridge Natural Language Space to Code Entity Space.

### Title: Natural Language to Claude Code and Kimi Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Skill[""Invoke a Superpowers skill""]
        NL_Subagent[""Dispatch an implementer subagent""]
        NL_Todo[""Create a task todo list""]
        NL_Question[""Ask the user clarifying questions""]
    end

    subgraph "Code_Entity_Space"
        subgraph "Claude_Code_Runtime"
            CC_Skill[""Skill()""]
            CC_Task[""Task()""]
            CC_Todo[""TodoWrite()""]
            CC_Ask[""AskUserQuestion()""]
        end

        subgraph "Kimi_Code_Runtime"
            KC_Skill[""Skill()""]
            KC_Agent[""Agent(subagent_type: 'coder')""]
            KC_Todo[""TodoList()""]
            KC_Ask[""AskUserQuestion()""]
        end
    end

    NL_Skill --> CC_Skill
    NL_Skill --> KC_Skill
    NL_Subagent --> CC_Task
    NL_Subagent --> KC_Agent
    NL_Todo --> CC_Todo
    NL_Todo --> KC_Todo
    NL_Question --> CC_Ask
    NL_Question --> KC_Ask
```

Sources: [.kimi-plugin/plugin.json:25-25](), [skills/using-superpowers/SKILL.md:52-60]()

### Title: Natural Language to Codex and Gemini CLI Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Skill[""Invoke a Superpowers skill""]
        NL_Subagent[""Dispatch a subagent""]
        NL_Task[""Track tasks or todos""]
        NL_Config[""Configure environment flags""]
    end

    subgraph "Code_Entity_Space"
        subgraph "Codex_Runtime"
            CX_Skill[""Native skill discovery (~/.agents/skills/)""]
            CX_Spawn[""spawn_agent(fork_turns: 'none')""]
            CX_Wait[""wait_agent(timeout_ms)""]
            CX_Config[""config.toml([features] multi_agent = true)""]
        end

        subgraph "Gemini_CLI_Runtime"
            GE_Skill[""activate_skill()""]
            GE_Agent[""invoke_agent(agent_name: 'generalist')""]
            GE_Todo[""write_todos()""]
            GE_Context[""GEMINI.md context file""]
        end
    end

    NL_Skill --> CX_Skill
    NL_Skill --> GE_Skill
    NL_Subagent --> CX_Spawn
    NL_Subagent --> GE_Agent
    NL_Task --> CX_Wait
    NL_Task --> GE_Todo
    NL_Config --> CX_Config
    NL_Config --> GE_Context
```

Sources: [skills/using-superpowers/references/codex-tools.md:1-79](), [skills/using-superpowers/references/gemini-tools.md:1-63]()

---

## 6. Personal Skills and Cross-Runtime Discovery

Personal skills and custom extensions follow a standardized directory layout across runtimes, ensuring that user-created skills seamlessly override bundled counterparts via the three-tier priority system (project → personal → superpowers).

- **Claude Code**: `~/.claude/skills/`
- **Gemini CLI**: `~/.gemini/skills/`
- **Cross-Runtime Alias**: `~/.agents/skills/` (shared across Codex, Copilot CLI, and Gemini CLI)

Discovery parsing extracts YAML frontmatter from each `SKILL.md` file, relying strictly on descriptive `description` fields that specify *when* to invoke the skill.

Sources: [.gemini-extension.json](), [skills/using-superpowers/references/gemini-tools.md:28-29](), [skills/writing-skills/SKILL.md:12-103]()

---

# Page: Session Lifecycle and Bootstrap

# Session Lifecycle and Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.version-bump.json](.version-bump.json)
- [LICENSE](LICENSE)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/run-hook.cmd](hooks/run-hook.cmd)
- [hooks/session-start](hooks/session-start)
- [scripts/sync-to-codex-plugin.sh](scripts/sync-to-codex-plugin.sh)
- [tests/codex-plugin-sync/test-sync-to-codex-plugin.sh](tests/codex-plugin-sync/test-sync-to-codex-plugin.sh)
- [tests/opencode/test-session-bootstrap.mjs](tests/opencode/test-session-bootstrap.mjs)

</details>



This section details how the Superpowers plugin initializes when a session starts. It covers the session-start hook configuration, cross-platform execution via the polyglot wrapper, robust EPIPE handling, script logic, compaction handling, and platform-specific context injection mechanisms.

## Purpose and Scope

The session lifecycle and bootstrap process ensures that the `using-superpowers` meta-skill content is injected into the model's context window from the very first user message. This subsystem spans:
- Event matching across lifecycle states (`startup`, `clear`, `compact`) via `[hooks/hooks.json:1-18]().
- OS-agnostic hook execution via `[hooks/run-hook.cmd:1-79]()`.
- Content retrieval from `skills/using-superpowers/SKILL.md` using shell builtins (`[hooks/session-start:1-90]()`).
- Platform-aware schema selection (`additional_context`, `hookSpecificOutput.additionalContext`, or `additionalContext`) via `[hooks/session-start:70-88]()`.
- Session bootstrapping, child-session detection, and compaction handling in OpenCode integration tests (`[tests/opencode/test-session-bootstrap.mjs:1-173]()`).

Sources: `[hooks/hooks.json:1-18](), [hooks/run-hook.cmd:1-79](), [hooks/session-start:1-90](), [tests/opencode/test-session-bootstrap.mjs:1-173]()`

---

## Session Lifecycle Events

The `SessionStart` hook triggers on specific events defined in `hooks/hooks.json` `[hooks/hooks.json:3]()`. The matcher uses a regular expression to capture major state transitions `[hooks/hooks.json:5()`]:

| Event | Matcher Regex Pattern | Description |
|-------|------------------------|-------------|
| `startup` | `startup\|clear\|compact` | Fired when a fresh conversation session is initialized `[hooks/hooks.json:5]()`. |
| `clear` | `startup\|clear\|compact` | Fired when the user clears the conversation history `[hooks/hooks.json:5]()`. |
| `compact` | `startup\|clear\|compact` | Fired when the system compacts the context window `[hooks/hooks.json:5]()`. |

Sources: `[hooks/hooks.json:1-18]()`

---

## Hook Execution Architecture

The following diagram bridges natural language session initialization intent to the concrete code entities responsible for bootstrapping the environment.

```mermaid
sequenceDiagram
    participant User as "User / Harness Client"
    participant HookConf as "hooks/hooks.json"
    participant Wrapper as "hooks/run-hook.cmd"
    participant Script as "hooks/session-start"
    participant SkillFile as "skills/using-superpowers/SKILL.md"

    User->>HookConf: "Trigger SessionStart event (startup|clear|compact)"
    HookConf->>Wrapper: "Execute command via shell"
    Wrapper->>Script: "Invoke bash script cross-platform"
    Script->>SkillFile: "Read SKILL.md content via read builtin"
    Script-->>Wrapper: "Emit JSON payload with escaped context"
    Wrapper-->>User: "Inject additionalContext into session"
```
Sources: `[hooks/hooks.json:1-18](), [hooks/run-hook.cmd:1-79](), [hooks/session-start:1-90]()`

---

## Cross-Platform Execution via the Polyglot Wrapper

Different AI harnesses and operating systems execute hooks using different default shells. To bridge this gap, Superpowers uses a polyglot wrapper script located at `hooks/run-hook.cmd` `[hooks/run-hook.cmd:1-79]()`. 

Hook scripts use extensionless filenames (e.g., `session-start` rather than `session-start.sh`) so that Windows auto-detection mechanisms in Claude Code do not incorrectly wrap or interfere with execution `[hooks/run-hook.cmd:7-9](). Furthermore, `.gitattributes` enforces `LF` line endings on all script and hook assets to maintain parsing integrity across platforms `[.gitattributes:1-6]()`.

```mermaid
graph TB
    Trigger["hooks/hooks.json invocation"] --> Wrapper["hooks/run-hook.cmd"]
    
    subgraph "Windows Execution Path"
        Wrapper --> CmdCheck["cmd.exe processes batch header"]
        CmdCheck --> Label["': << 'CMDBLOCK'' acts as label"]
        Label --> FindBash["Locate bash.exe (Program Files / AppData / PATH)"]
        FindBash --> RunBashWin["Execute bash.exe hooks/session-start"]
    end

    subgraph "Unix Execution Path"
        Wrapper --> BashCheck["bash/sh processes heredoc"]
        BashCheck --> HereDoc["': << 'CMDBLOCK'' starts block"]
        HereDoc --> RunBashUnix["Execute exec bash hooks/session-start"]
    end

    RunBashWin --> Script["hooks/session-start"]
    RunBashUnix --> Script
```
Sources: `[hooks/run-hook.cmd:1-79](), [.gitattributes:1-6]()`

---

## Session Start Script and Context Injection

The `hooks/session-start` script manages environment parsing, skill ingestion, and platform-specific payload formatting `[hooks/session-start:1-90]()`.

### 1. Robust Path Resolution and Reading
To guard against broken or empty `PATH` variables during early session startup (noted in platform issues like `anthropics/claude-code#43127`), the script avoids `dirname` during path discovery, utilizing parameter substitution on `$0` `[hooks/session-start:16-20]()`:

```bash
case "$0" in
  */*|*\\*) SCRIPT_DIR="${0%[/\\]*}" ;;
  *) SCRIPT_DIR="." ;;
esac
PLUGIN_ROOT="${SCRIPT_DIR}/.."
```

To read `SKILL.md` safely without spawning external commands or subshells under restricted PATH conditions, it uses the shell `read` builtin with null delimiter separators `[hooks/session-start:25-32]()`.

Sources: `[hooks/session-start:1-90]()`

### 2. High-Performance JSON Escaping
Rather than running character-by-character loops, `hooks/session-start` performs C-level parameter substitution passes via `escape_for_json` to format markdown content safely for JSON embedding `[hooks/session-start:34-48]()`:

```bash
escape_for_json() {
    local s="$1"
    s="${s//\\/\\\\}"
    s="${s//\"/\\\"}"
    s="${s//$'\n'/\\n}"
    s="${s//$'\r'/\\r}"
    s="${s//$'\t'/\\t}"
    using_superpowers_escaped="$s"
}
```
Sources: `[hooks/session-start:34-48]()`

### 3. EPIPE Absorption (`emit_json`)
On Windows environments, the host harness may close stdout before `printf` completes, triggering an `EPIPE` error in Git Bash (`printf: write error: Permission denied`) that propagates through `set -euo pipefail`. To prevent startup diagnostic errors (`#1612`), `emit_json` sets `trap '' PIPE` and suppresses write errors gracefully `[hooks/session-start:70-74]()`.

Sources: `[hooks/session-start:70-74]()`

### 4. Platform-Aware Output Schemas
Different agent runtimes expect context fields under distinct schema keys. The script inspects environment variables to determine the correct JSON structure `[hooks/session-start:76-88()`]:

| Environment Variable Checked | Target Platform | Emitted JSON Key Structure | Code Reference |
|------------------------------|-----------------|-----------------------------|----------------|
| `CURSOR_PLUGIN_ROOT` | Cursor | `additional_context` | `[hooks/session-start:76-78]()` |
| `CLAUDE_PLUGIN_ROOT` (exclusive) | Claude Code | `hookSpecificOutput.additionalContext` | `[hooks/session-start:79-81]()` |
| `MUSE_PLUGIN_ROOT` | Muse Spark | `hookSpecificOutput.additionalContext` | `[hooks/session-start:82-84]()` |
| Default / Fallback | Copilot CLI & Others | `additionalContext` (SDK Standard) | `[hooks/session-start:85-87]()` |

The injected context wraps the skill content inside `<EXTREMELY_IMPORTANT>` boundaries `[hooks/session-start:49]()`:

```text
<EXTREMELY_IMPORTANT>
You have superpowers.

**Below is the full content of your 'superpowers:using-superpowers' skill - your introduction to using skills. For all other skills, use the 'Skill' tool:**

[using-superpowers content]
</EXTREMELY_IMPORTANT>
```

Sources: `[hooks/session-start:1-90]()`

---

## Compaction and OpenCode Session Bootstrap

Beyond shell hook scripts, environments like OpenCode implement robust runtime bootstrap caching, child-session detection, and compaction handling (`[tests/opencode/test-session-bootstrap.mjs:1-173]()`). 
- **Child-Session Detection**: Root sessions receive bootstrap context injections, while child sessions or specific forks are evaluated against parent session identifiers to prevent redundant token consumption.
- **Compaction Handling**: When context is compacted (`compact`), session state checkpoints are preserved while cleaning up ephemeral system prompt blocks and re-injecting necessary superpowers context.

Sources: `[tests/opencode/test-session-bootstrap.mjs:1-173]()`

---

## Code Entity Reference

| Code Entity / Symbol | File Location | Role |
|----------------------|---------------+------|
| `SessionStart` | `[hooks/hooks.json:3]()` | Hook event configuration block for startup triggers. |
| `run-hook.cmd` | `[hooks/run-hook.cmd:1-79]()` | Polyglot wrapper dispatching hooks across Windows CMD and Unix bash. |
| `session-start` | `[hooks/session-start:1-90]()` | Core bash script generating JSON context payloads. |
| `escape_for_json` | `[hooks/session-start:34-48]()` | High-performance string sanitizer for JSON formatting. |
| `emit_json` | `[hooks/session-start:70-74]()` | Helper function absorbing EPIPE write errors on Windows. |
| `SuperpowersPlugin` / `setup` | `[tests/opencode/test-session-bootstrap.mjs:41-53]()` | OpenCode V1 and V2 bootstrap hooks handling session transformation and context injection. |
| `*.sh` / `*.cmd` | `[.gitattributes:1-6]()` | Enforcement rules forcing LF line endings for shell scripts. |

Sources: `[hooks/hooks.json:1-18](), [hooks/run-hook.cmd:1-79](), [hooks/session-start:1-90](), [.gitattributes:1-6](), [tests/opencode/test-session-bootstrap.mjs:1-173]()`

---

# Page: Skills Discovery and Resolution

# Skills Discovery and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.opencode/plugins/superpowers.js](.opencode/plugins/superpowers.js)
- [tests/opencode/test-bootstrap-caching.mjs](tests/opencode/test-bootstrap-caching.mjs)

</details>



This page documents the technical implementation of how skills are discovered on disk, how their metadata is parsed from frontmatter, and the algorithm used to resolve a skill name to a specific file path across multiple priority tiers [.opencode/plugins/superpowers.js:26-69]().

## Overview

The Superpowers system treats skills as modular directories containing a `SKILL.md` file [.opencode/plugins/superpowers.js:127-127](). The discovery and resolution engine performs three primary tasks:
1.  **Scanning**: Recursively or iteratively searching root directories to find available skill definitions.
2.  **Parsing**: Extracting YAML frontmatter from `SKILL.md` to identify the skill's `name` and `description` for tool-based discovery [.opencode/plugins/superpowers.js:34-69]().
3.  **Resolving**: Determining which version of a skill to load when a name collision occurs across Project, Personal, and Superpowers tiers.

Sources: [.opencode/plugins/superpowers.js:26-69](), [.opencode/plugins/superpowers.js:127-127]()

---

## Skill File Structure and Parsing

Every skill is a self-contained directory housing a `SKILL.md` file, which uses YAML frontmatter for machine discovery.

### Frontmatter Specification
The system identifies skills by parsing the YAML block at the top of `SKILL.md` delimited by triple dashes (`---`).

| Field | Purpose | Requirement |
| :--- | :--- | :--- |
| `name` | Unique identifier used for invocation (e.g., `skill(name="brainstorming")`) | Required. Letters, numbers, and hyphens only |
| `description` | Semantic description used by LLMs to find relevant skills via discovery tools | Required. Max 1024 characters |

### Parsing Logic
Implementations like the OpenCode plugin use regular expressions inside `extractAndStripFrontmatter()` to isolate the YAML block from the Markdown body [.opencode/plugins/superpowers.js:34-69](). It handles plain `key: value` lines, quoted values, YAML block scalar markers (`>`, `|`), and continuation lines [.opencode/plugins/superpowers.js:43-68]().

**Frontmatter Extraction Data Flow:**

```mermaid
graph LR
    subgraph "File_System_Space"
        SKILL["SKILL.md File Content"]
    end

    subgraph "Code_Entity_Space"
        Parser["extractAndStripFrontmatter()"]
        Body["Skill Body Content"]
        Meta["Frontmatter Object"]
    end

    subgraph "System_State"
        Registry["Skill Registry / Discovery Tool"]
    end

    SKILL -->|"fs.readFileSync"| Parser
    Parser -->|"Match Group 2"| Body
    Parser -->|"Match Group 1"| Meta
    Body -->|"Context Injection"| Registry
    Meta -->|"Discovery Metadata"| Registry
```

Sources: [.opencode/plugins/superpowers.js:34-69]()

---

## The Resolution Algorithm

Superpowers implements a hierarchical shadowing system allowing users to override global library skills with project-specific instructions without modifying the core repository.

### Priority Tiers
The resolution logic searches directories in a strict descending order of priority:
1.  **Project Skills**: Located in `.opencode/skills/` or equivalent project-specific directories.
2.  **Personal Skills**: Located in `~/.config/opencode/skills/` or equivalent user directories.
3.  **Superpowers Core**: The bundled skills directory within the plugin installation path (`superpowersSkillsDir`) [.opencode/plugins/superpowers.js:26-26]().

### Invocation Rules
The `using-superpowers` meta-skill enforces that if there is a 1% chance a skill applies, it must be invoked. Resolution happens either at the moment of a tool call or via bootstrap injection at session start [.opencode/plugins/superpowers.js:122-141]().

**Skill Resolution Logic:**

```mermaid
flowchart TD
    Start["Request Skill Name"] --> ProjectCheck{"File exists in Project skills/?"}
    
    ProjectCheck -- "Yes" --> ReturnProject["Return Project Path"]
    ProjectCheck -- "No" --> PersonalCheck{"File exists in Personal skills/?"}
    
    PersonalCheck -- "Yes" --> ReturnPersonal["Return Personal Path"]
    PersonalCheck -- "No" --> LibCheck{"File exists in Superpowers Core?"}
    
    LibCheck -- "Yes" --> ReturnLib["Return Core Path"]
    LibCheck -- "No" --> Error["Return Error: Skill Not Found"]
```

Sources: [.opencode/plugins/superpowers.js:26-26](), [.opencode/plugins/superpowers.js:122-141]()

---

## Platform-Specific Discovery Implementation

Integration points vary by platform to utilize native hooks and avoid manual configuration.

### OpenCode Plugin Discovery
The OpenCode plugin (`superpowers.js`) implements discovery. For OpenCode V1, it uses the `config` hook to inject `superpowersSkillsDir` into `config.skills.paths`. For OpenCode V2, it uses the `setup()` function and `ctx.skill.transform()` to register skills natively. It also handles session-level injection by transforming messages to include the `using-superpowers` bootstrap content via `getBootstrapContent()` [.opencode/plugins/superpowers.js:122-141]().

**Discovery and Caching Architecture (Natural Language to Code Entities):**

```mermaid
sequenceDiagram
    participant User as "User Prompt"
    participant OC as "OpenCode Agent"
    participant Plugin as "SuperpowersPlugin"
    participant Cache as "_bootstrapCache Map"
    participant FS as "File System"

    OC->>Plugin: "setup(ctx)" or "SuperpowersPlugin()"
    Plugin->>Plugin: Resolve "superpowersSkillsDir" via path.resolve
    Plugin->>OC: Register skills via "ctx.skill.transform()"
    
    Note over OC, Plugin: Session Start / Context Injection
    
    OC->>Plugin: "experimental.chat.messages.transform"
    Plugin->>Cache: Check "_bootstrapCache.has(toolMapping)"
    alt Cache Miss
        Cache-->>Plugin: Not Found
        Plugin->>FS: "fs.readFileSync(skillPath)"
        FS-->>Plugin: SKILL.md Content
        Plugin->>Plugin: "extractAndStripFrontmatter()"
        Plugin->>Cache: "_bootstrapCache.set(toolMapping, bootstrap)"
    end
    Cache-->>Plugin: Return Cached Bootstrap
    Plugin-->>OC: Inject Bootstrap to context/message
```

Sources: [.opencode/plugins/superpowers.js:26-141]()

---

## Tool Mapping and Caching

During resolution and loading, skills written for Claude Code are adapted to the local environment through bootstrap injection [.opencode/plugins/superpowers.js:78-108]().

| Platform | Mapping Mechanism | Key Tool Translation |
| :--- | :--- | :--- |
| **OpenCode V1** | `V1_MAPPING` string injection | `todowrite`, `task` (with `subagent_type`), `apply_patch`, `bash` [.opencode/plugins/superpowers.js:78-89]() |
| **OpenCode V2** | `V2_MAPPING` string injection | `subagent` (with `agent`), `patch` (with `patchText`), `shell` [.opencode/plugins/superpowers.js:96-108]() |

### Bootstrap Caching Verification
To avoid redundant disk I/O during multi-step execution loops, the OpenCode plugin caches parsed bootstrap content in `_bootstrapCache` [.opencode/plugins/superpowers.js:114-114](). This cache is populated on the first call to `getBootstrapContent()` and reused across messages [tests/opencode/test-bootstrap-caching.mjs:11-30](), [tests/opencode/test-bootstrap-caching.mjs:125-133](). Tests ensure that `fs.readFileSync` and `fs.existsSync` are invoked only once for the bootstrap skill during multiple transformations [tests/opencode/test-bootstrap-caching.mjs:11-30](), [tests/opencode/test-bootstrap-caching.mjs:125-133]().

Sources: [.opencode/plugins/superpowers.js:78-141](), [tests/opencode/test-bootstrap-caching.mjs:11-30](), [tests/opencode/test-bootstrap-caching.mjs:125-133]()

---

# Page: Tool Mapping Layer

# Tool Mapping Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)

</details>



The Tool Mapping Layer provides the translation mechanism enabling harness-neutral Superpowers skills—authored using Claude Code’s tool vocabulary such as `Skill` and `TodoWrite`—to execute natively across diverse AI environments including Claude Code, Codex, Gemini CLI, Antigravity (`agy`), Pi, and OpenCode. Rather than maintaining fragmented skill copies for every execution harness, Superpowers defines a translation framework backed by platform-specific reference files located in `skills/using-superpowers/references/`.

Sources: [skills/using-superpowers/SKILL.md:52-62](), [skills/using-superpowers/references/gemini-tools.md:1-3]()

---

## Vocabulary Mismatch and Translation Strategy

Superpowers skills are written as Markdown documents containing instructions for specific functional operations:
- **Skill Invocation**: Loading and executing secondary skills.
- **Task Tracking**: Managing checklists and tracking state.
- **Subagent Dispatch**: Launching specialized or isolated subagents for parallel operations.

When loaded into alternative harnesses, an agent encounters tool references it does not natively possess. The Tool Mapping Layer resolves this discrepancy by providing runtime adapters and instruction overrides.

Sources: [skills/using-superpowers/SKILL.md:52-62](), [skills/using-superpowers/references/pi-tools.md:1-4]()

---

## Platform Mapping Reference

The table below correlates abstract Superpowers action requests with concrete native tools across supported platforms.

| Superpowers Action | Claude Code Equivalent | Codex Equivalent | Gemini CLI Equivalent | Antigravity CLI (`agy`) | Pi Equivalent |
|:---|:---|:---|:---|:---|:---|
| Skill Invocation | `Skill` | Native discovery | `activate_skill` | Native discovery | Native discovery |
| Task Tracking | `TodoWrite` | Native `todo` tool | `write_todos` | Task Artifact (`write_to_file`) | `TODO.md` or Plan file |
| Subagent Dispatch | `Agent` | `spawn_agent` / `followup_task` | `invoke_agent` | `invoke_subagent` | `subagent` (via `pi-subagents`) |
| Read File | `read_file` | `read_file` | `read_file` | `read_file` | `read` |
| Write File | `write_file` | `write_file` | `write_file` | `write_to_file` | `write` |
| Edit File | `replace` | `replace` | `replace` | `replace_file_content` | `edit` |
| Run Shell Command | `run_shell_command` | `run_shell_command` | `run_shell_command` | `run_shell_command` | `bash` |
| Search File Contents | `grep` | `grep` | `grep_search` | `grep` | `grep` (optional) |
| Find Files by Name | `find` | `find` | `glob` | `find` | `find` (optional) |
| List Directory | `ls` | `ls` | `list_directory` | `ls` | `ls` (optional) |

Sources: [skills/using-superpowers/references/gemini-tools.md:5-20](), [skills/using-superpowers/references/antigravity-tools.md:5-8](), [skills/using-superpowers/references/pi-tools.md:5-8](), [skills/using-superpowers/references/codex-tools.md:1-38]()

---

## Platform-Specific Reference Implementations

### Claude Code (Reference Harness)
Claude Code serves as the reference environment. Skills use its native terminology directly. It supports nested subagents up to a configurable depth governed by `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, allowing cheaper orchestration models for `subagent-driven-development`.

Sources: [skills/using-superpowers/references/claude-code-tools.md:1-29]()

### Codex Configuration
Codex requires explicit multi-agent enablement in `~/.codex/config.toml` via `multi_agent = true`. Subagents use `spawn_agent` with `fork_turns: "none"` for context hygiene, and `followup_task` for fix rounds. Environment detection relies on git commands such as `git rev-parse --git-dir` and `git branch --show-current`.

Sources: [skills/using-superpowers/references/codex-tools.md:1-108]()

### Gemini CLI Toolset
Gemini CLI maps actions to tools such as `invoke_agent` (or `@generalist` chat syntax), `write_todos`, and specialized runtime utilities like `enter_plan_mode` and `save_memory`.

Sources: [skills/using-superpowers/references/gemini-tools.md:1-63]()

### Antigravity Artifact-Based Tracking
Antigravity lacks a native todo tool, mapping task tracking to a markdown **task artifact** via `write_to_file` with `IsArtifact: true` and `ArtifactType: "task"`. Subagent dispatches use `invoke_subagent` with `TypeName` set to `self` or `research`.

Sources: [skills/using-superpowers/references/antigravity-tools.md:1-23]()

### Pi Extension Integration
Pi uses extension scripts (e.g., `.pi/extensions/superpowers.ts`) to inject bootstrap instructions and map file modifications to `read`, `write`, `edit`, and `bash` while deferring task tracking to `TODO.md` or plan files.

Sources: [skills/using-superpowers/references/pi-tools.md:1-16]()

---

## Bridging Natural Language to Code Entity Space

The diagrams below map abstract Superpowers skill instructions (Natural Language Space) to concrete runtime functions and tool definitions (Code Entity Space) across different harnesses.

### Diagram: Gemini CLI Tool Resolution Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SkillRef[""Invoke a skill""]
        TaskRef[""Dispatch a subagent""]
        TodoRef[""Create a todo checklist""]
    end

    subgraph "MappingLayer"
        GemMapSkill[""gemini-tools.md: Skill -> activate_skill""]
        GemMapTask[""gemini-tools.md: Task -> invoke_agent""]
        GemMapTodo[""gemini-tools.md: TodoWrite -> write_todos""]
    end

    subgraph "CodeEntitySpace"
        activate_skill[""activate_skill()""]
        invoke_agent[""invoke_agent(agent_name: 'generalist')""]
        write_todos[""write_todos(statuses: pending/completed)""]
    end

    SkillRef --> GemMapSkill
    TaskRef --> GemMapTask
    TodoRef --> GemMapTodo
    GemMapSkill --> activate_skill
    GemMapTask --> invoke_agent
    GemMapTodo --> write_todos
```
Sources: [skills/using-superpowers/references/gemini-tools.md:1-48]()

### Diagram: Pi Extension and Tool Mapping Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GenericTask[""Dispatch a subagent""]
        GenericTodo[""Create a todo list""]
        GenericShell[""Run shell command""]
    end

    subgraph "CodeEntitySpaceExtension"
        Extension[""superpowersPiExtension(pi: ExtensionAPI)""]
        OnContext[""pi.on('context')""]
        Bootstrap[""getBootstrapContent()""]
        Mapping[""piToolMapping()""]
    end

    subgraph "CodeEntitySpaceRuntime"
        SubagentTool[""subagent (pi-subagents)""]
        TodoFile[""TODO.md or Plan file""]
        BashTool[""bash()""]
    end

    Extension --> OnContext
    OnContext --> Bootstrap
    Bootstrap --> Mapping
    GenericTask -.-> Mapping
    GenericTodo -.-> Mapping
    GenericShell -.-> Mapping
    Mapping --> SubagentTool
    Mapping --> TodoFile
    Mapping --> BashTool
```
Sources: [.pi/extensions/superpowers.ts:16-98]()

---

## Instruction Priority Hierarchy

When conflicts arise during tool resolution or workflow execution, agents adhere strictly to the following precedence order:
1. **User Instructions**: Explicit user overrides and configuration files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) take top priority.
2. **Superpowers Skills**: Enforced guidelines override standard model heuristics.
3. **Harness Defaults**: Baseline platform behaviors apply in the absence of explicit skill instructions.

Sources: [skills/using-superpowers/SKILL.md:63](), [skills/using-superpowers/references/gemini-tools.md:22-24]()

---

# Page: Platform-Specific Features

# Platform-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [.muse-plugin/marketplace.json](.muse-plugin/marketplace.json)
- [.muse-plugin/plugin.json](.muse-plugin/plugin.json)

</details>



This page covers platform-specific integrations and unique features for each AI development environment supported by Superpowers. As a parent page, it provides a high-level overview of how each platform integrates with the shared skills repository and links to dedicated child pages for deep technical details.

---

## Platform Integration Architecture

Superpowers uses a **dual repository design** where a lightweight plugin shim in each platform loads and manages a shared skills repository. The plugin manifests are platform-specific, but the skills themselves are platform-agnostic.

### Plugin Manifest Locations

| Platform | Manifest File | Installation Type |
|----------|--------------|-------------------|
| Claude Code | `.claude-plugin/plugin.json` | Official or Custom Marketplace |
| Codex | `.codex-plugin/plugin.json` | Native skill discovery / Marketplace |
| Gemini CLI | `gemini-extension.json` | Extension Install |
| Devin CLI | `plugin.json` | Repository Install |
| Hermes Agent | `plugin.yaml` | Git Clone / Native Loader |
| Kimi Code | `.kimi-plugin/plugin.json` | Marketplace / Repository URL |
| Muse | `.muse-plugin/plugin.json` | Plugin / Marketplace Manifests |
| Pi | `pi-extension.json` | Native package |
| Antigravity | `agy-plugin.json` | Direct Repository Install |
| Cursor | `hooks-cursor.json` | Plugin system |

**Sources:** [.claude-plugin/plugin.json:1-20](), [.kimi-plugin/plugin.json:1-38](), [.muse-plugin/plugin.json:1-89](), [RELEASE-NOTES.md:7-9](), [README.md:53-255]()

### Session Initialization Flow

The following diagram bridges the high-level initialization concept to the specific shell scripts and environment detection used to inject the `using-superpowers` bootstrap context.

#### Session Initialization Flow Diagram
```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "User starts new session"
        "User clears history"
        "User compacts context"
    end
    
    subgraph "CodeEntitySpace" ["Code Entity Space"]
        HooksJSON["hooks/hooks.json"]
        RunHook["hooks/run-hook.cmd"]
        SessionStart["hooks/session-start"]
        
        subgraph "PlatformSpecificOutput" ["Platform Specific Output"]
            CC_Out["hookSpecificOutput.additionalContext"]
            Cursor_Out["additional_context"]
            Pi_Out["Pi Bootstrap Injection"]
            Agy_Out["Antigravity Startup Hook"]
            Gemini_Out["GEMINI.md Context File"]
        end
    end

    "User starts new session" --> HooksJSON
    "User clears history" --> HooksJSON
    "User compacts context" --> HooksJSON
    
    HooksJSON -->|calls| RunHook
    RunHook -->|executes| SessionStart
    
    SessionStart -->|detects CLAUDE_PLUGIN_ROOT| CC_Out
    SessionStart -->|detects CURSOR_PLUGIN_ROOT| Cursor_Out
    SessionStart -->|Pi native extension| Pi_Out
    SessionStart -->|Antigravity plugin hook| Agy_Out
    SessionStart -->|Gemini Extension| Gemini_Out
```

**Sources:** [hooks/hooks.json:1-17](), [RELEASE-NOTES.md:7-9](), [RELEASE-NOTES.md:62-63](), [README.md:81-90](), [README.md:156-169](), [README.md:233-255]()

---

## Claude Code Integration

Claude Code is the **canonical platform** for Superpowers. It uses the official Claude plugin marketplace or the Superpowers-specific marketplace at `obra/superpowers-marketplace`. Claude Code's integration includes native hooks, specific tools like `Skill`, `Task`, and `TodoWrite`, and settings for subagent depth. Its configuration is managed via a `plugin.json` file.

For details, see [Claude Code Integration](#5.1).

**Sources:** [README.md:56-83](), [.claude-plugin/plugin.json:1-20]()

---

## Codex Integration

Codex support includes both a CLI and an App interface. It utilizes native skill discovery and event-driven subagent waits added in v6.3.0. Codex also features a `multi_agent` flag, `spawn_agent`/`wait_agent` tools, and specific controls for finishing tasks within the Codex App.

For details, see [Codex Integration](#5.2).

**Sources:** [README.md:95-120](), [RELEASE-NOTES.md:24-27](), [RELEASE-NOTES.md:106-108]()

---

## OpenCode Integration

OpenCode integrates Superpowers through a JavaScript plugin, supporting both V1 and V2 entrypoints. It leverages bootstrap caching and child-session detection for efficient operation, and allows for custom tool definitions.

For details, see [OpenCode Integration](#5.3).

**Sources:** [README.md:223-235]()

---

## Cursor Integration

Cursor integrates Superpowers via its plugin system. The `hooks-cursor.json` file, which uses a camelCase format, defines the plugin's hooks and ensures compatibility with Cursor's environment.

For details, see [Cursor Integration](#5.4).

**Sources:** [README.md:122-127]()

---

## Shared Skill Discovery Module

Both Codex and OpenCode integrations reuse a shared skill discovery logic. This module is responsible for frontmatter extraction from skill definitions, enumerating available skills, and resolving their file paths.

For details, see [Shared Skill Discovery Module](#5.5).

**Sources:** [README.md:95-120](), [README.md:223-235]()

---

## Gemini CLI Integration

Gemini CLI support utilizes an extension system and a `GEMINI.md` context file for environment injection. Its integration includes a `gemini-extension.json` manifest, specific tool mappings, and a `no-subagent` fallback mechanism.

For details, see [Gemini CLI Integration](#5.6).

**Sources:** [README.md:160-171]()

---

## Hermes, Pi, and Antigravity Integration

Superpowers provides specific integrations for Hermes Agent, Pi, and Antigravity, each with unique mechanisms for hook execution and bootstrap injection.

- **Hermes Agent:** Uses `plugin.yaml` for hook definitions, including a `pre_llm_call` hook to inject Superpowers context.
- **Pi:** Integrates via a TypeScript extension, injecting the bootstrap at session startup and after context compaction.
- **Antigravity:** Executes the plugin's `session-start` hook directly upon the first message, ensuring Superpowers is active immediately.

For details, see [Hermes, Pi, and Antigravity Integration](#5.7).

**Sources:** [README.md:81-90](), [README.md:233-255]()

---

## Devin, Kimi, Muse, and Other Harnesses

Superpowers extends its reach to a variety of other AI development environments, each with its own integration specifics:

- **Devin CLI:** Uses a `plugin.json` for installation and updates.
- **Kimi Code:** Configured via `.kimi-plugin/plugin.json` [/.kimi-plugin/plugin.json:1-38](), mapping `AskUserQuestion`, `TodoList`, and `Agent` tools.
- **Muse:** Integrated via `.muse-plugin/plugin.json` [/.muse-plugin/plugin.json:1-89]() and `.muse-plugin/marketplace.json` [/.muse-plugin/marketplace.json:1-20](), defining core skills and session-start hooks.
- **Qwen Code, Copilot CLI, Grok Build CLI, Factory Droid:** Each has specific installation and manifest configurations to enable Superpowers.

For details, see [Devin, Kimi, Muse, and Other Harnesses](#5.8).

**Sources:** [README.md:128-221](), [.kimi-plugin/plugin.json:1-38](), [.muse-plugin/plugin.json:1-89](), [.muse-plugin/marketplace.json:1-20]()

---

## Platform Tool Mapping

This diagram illustrates how platform-neutral skill requests are transformed into platform-specific tool calls across different environments, bridging natural language intents to code entities.

#### Platform Tool Mapping Diagram
```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "User requests skill"
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        SkillReq["skills/brainstorming/SKILL.md"]
        CC_Tool["Claude Code: Skill tool"]
        Codex_Tool["Codex: Native Skill Discovery"]
        Pi_Tool["Pi: Native Extension"]
        Gemini_Tool["Gemini CLI: gemini-extension.json"]
        OpenCode_Tool["OpenCode: index.js plugin"]
        Cursor_Tool["Cursor: hooks-cursor.json"]
        Kimi_Tool["Kimi Code: .kimi-plugin/plugin.json"]
        Muse_Tool["Muse: .muse-plugin/plugin.json"]
    end

    "User requests skill" --> SkillReq
    SkillReq --> CC_Tool
    SkillReq --> Codex_Tool
    SkillReq --> Pi_Tool
    SkillReq --> Gemini_Tool
    SkillReq --> OpenCode_Tool
    SkillReq --> Cursor_Tool
    SkillReq --> Kimi_Tool
    SkillReq --> Muse_Tool
```

**Sources:** [README.md:156-169](), [README.md:233-247](), [RELEASE-NOTES.md:24-27](), [.kimi-plugin/plugin.json:1-38](), [.muse-plugin/plugin.json:1-89]()

### Shared Logic
The shared module provides the underlying logic for skill discovery and path resolution used by non-Claude platforms.

For details, see [Shared Skill Discovery Module](#5.5).

**Sources:** [README.md:95-120](), [README.md:223-235]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/run-hook.cmd](hooks/run-hook.cmd)

</details>



Purpose and scope: This document details the technical integration between Superpowers and Claude Code. It covers native plugin manifests, marketplace configuration, synchronous `SessionStart` hooks, cross-platform polyglot wrappers, bootstrap injection mechanics, native tool exposure (`Skill`, `Task`, `TodoWrite`), and subagent nesting depth controls.

## Overview

Claude Code provides native support for plugins through its manifest system. The Superpowers integration consists of:

**Core components:**
- **Plugin manifests**: `.claude-plugin/marketplace.json` defines the plugin metadata and marketplace configuration for Claude Code `[.claude-plugin/marketplace.json:1-20]`.
- **Hooks configuration**: `hooks/hooks.json` registers lifecycle hooks using a cross-platform polyglot wrapper `[hooks/hooks.json:1-18]`.
- **Bootstrap injection**: `hooks/run-hook.cmd` acts as a cross-platform polyglot wrapper executing startup context injection `[hooks/run-hook.cmd:1-48]`.
- **Skills directory**: Contains skill definitions in `SKILL.md` format, which Claude Code discovers natively.

**Native tools Claude Code provides:**
- `Skill` tool: Browse, search, and invoke skills.
- `Task` tool: Dispatch subagents for parallel work.
- `TodoWrite` tool: Track implementation progress.

Sources: `[.claude-plugin/marketplace.json:1-20]`, `[hooks/hooks.json:1-18]`, `[hooks/run-hook.cmd:1-48]`

## Plugin Manifest Structure

The plugin is defined in the marketplace manifest at `[.claude-plugin/marketplace.json:1-20]`:

```json
{
  "name": "superpowers-dev",
  "description": "Development marketplace for Superpowers core skills library",
  "owner": {
    "name": "Jesse Vincent",
    "email": "jesse@fsck.com"
  },
  "plugins": [
    {
      "name": "superpowers",
      "description": "Core skills library for Claude Code: TDD, debugging, collaboration patterns, and proven techniques",
      "version": "7.0.2",
      "source": "./",
      "author": {
        "name": "Jesse Vincent",
        "email": "jesse@fsck.com"
      }
    }
  ]
}
```

**Convention-based discovery:**
Claude Code automatically detects plugin resources by directory name:
- `skills/`: Skill definitions (`SKILL.md` files with frontmatter).
- `hooks/hooks.json`: Lifecycle hook registration `[hooks/hooks.json:1-18]`.

Sources: `[.claude-plugin/marketplace.json:1-20]`, `[hooks/hooks.json:1-18]`

## Installation and Discovery Flow

The diagram below bridges the user's natural language installation intent to the underlying code entities and plugin directories.

Title: "Natural Language to Code Entity Mapping: Plugin Registration and Discovery"

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        direction BT
        UserIntent["User requests plugin installation via CLI"] --> CLICommand["claude plugin add obra/superpowers"]
    end

    subgraph "Code_Entity_Space"
        direction BT
        MarketplaceJSON[".claude-plugin/marketplace.json"] --> PluginDef["plugins[0].name = superpowers"]
        PluginDef --> SkillsDir["skills/ (SKILL.md files)"]
        PluginDef --> HooksConfig["hooks/hooks.json"]
    end

    CLICommand --> MarketplaceJSON
    HooksConfig --> RegisterHook["SessionStart Hook Registration"]
    SkillsDir --> NativeSkillTool["Claude Code Native Skill Tool"]
```

Sources: `[.claude-plugin/marketplace.json:1-20]`, `[hooks/hooks.json:1-18]`

## Hooks System Configuration

### hooks.json Structure

Claude Code requires a `hooks.json` file to register lifecycle hooks. The `SessionStart` hook runs **synchronously** (`"async": false`) to ensure bootstrap context is injected before the agent's first response `[hooks/hooks.json:1-18]`.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "\"${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd\" session-start",
            "powershell": "& \"${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd\" session-start",
            "shell": "bash",
            "async": false
          }
        ]
      }
    ]
  }
}
```

The hook fires on `startup`, `clear`, and `compact` events `[hooks/hooks.json:1-18]`. It uses a polyglot wrapper `[hooks/run-hook.cmd:1-48]` to handle cross-platform execution, specifically declaring `shell: "bash"` for compatibility with Git for Windows `[hooks/hooks.json:1-18]`.

Sources: `[hooks/hooks.json:1-18]`, `[hooks/run-hook.cmd:1-48]`

### Hook Execution Sequence

The sequence below links runtime session initialization events in natural language to the script execution chain.

Title: "Natural Language to Code Entity Mapping: SessionStart Execution Sequence"

```mermaid
sequenceDiagram
    participant NaturalLang as "User Starts Session"
    participant ClaudeCode as "Claude Code Platform"
    participant HookRegistry as "hooks/hooks.json"
    participant Polyglot as "hooks/run-hook.cmd"
    participant SessionStartScript as "hooks/session-start"
    
    NaturalLang->>ClaudeCode: "Initiates new chat session"
    ClaudeCode->>HookRegistry: "Read hooks configuration"
    HookRegistry-->>ClaudeCode: "Execute run-hook.cmd session-start"
    
    ClaudeCode->>Polyglot: "Invoke wrapper script"
    Note over Polyglot: "Detects OS and locates bash.exe"
    Polyglot->>SessionStartScript: "Execute bash script logic"
    
    SessionStartScript->>ClaudeCode: "JSON: hookSpecificOutput.additionalContext"
    
    ClaudeCode->>NaturalLang: "Session ready with bootstrapped skill context"
```

Sources: `[hooks/hooks.json:1-18]`, `[hooks/run-hook.cmd:1-48]`

## Bootstrap Injection Mechanism

### Polyglot Hook Wrapper (`run-hook.cmd`)

To support Windows, macOS, and Linux, Superpowers uses a polyglot wrapper located at `[hooks/run-hook.cmd:1-48]`. This wrapper ensures that even on Windows, the bash-based hook logic executes correctly by locating `bash.exe` from standard Git for Windows install locations or system `PATH` `[hooks/run-hook.cmd:1-48]`.

On Unix platforms, the same script is interpreted as a shell script, utilizing `$BASH` or searching for `bash`/`zsh` in the environment `[hooks/run-hook.cmd:50-80]`.

Sources: `[hooks/run-hook.cmd:1-80]`

## Subagent Depth and Orchestration

Claude Code supports nested subagents, allowing for complex orchestration patterns. By default, it supports three layers of subagents below the main conversation. This depth can be adjusted via environment variables where applicable.

For `subagent-driven-development` (SDD) workflows, the controller session can dispatch an orchestrator subagent one layer down to manage the SDD process, reducing the token and cognitive cost of the top-level session. This orchestrator then dispatches its own implementers and reviewers according to model selection rules.

Sources: `[.claude-plugin/marketplace.json:1-20]`

## Compatibility and Line Endings

- **Line Endings**: `.gitattributes` enforces `eol=lf` for all shell and polyglot scripts to prevent execution errors on Windows environments `[.gitattributes:1-18]`.
- **Cross-Platform Safety**: Hook scripts use robust extensionless filenames (e.g. `session-start`) so that platform auto-detection rules do not interfere with script invocation `[hooks/run-hook.cmd:7-10]`.

Sources: `[.gitattributes:1-18]`, `[hooks/run-hook.cmd:7-10]`

---

# Page: Codex Integration

# Codex Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md](docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md)
- [scripts/package-codex-plugin.sh](scripts/package-codex-plugin.sh)
- [tests/codex/test-package-codex-plugin.sh](tests/codex/test-package-codex-plugin.sh)

</details>



This document covers Codex-specific integration mechanisms for the Superpowers plugin. It explains native skill discovery, manifest configuration, multi-agent capabilities (`spawn_agent` and `wait_agent`), packaging pipelines, and Codex App finishing controls.

## Purpose and Scope

The Codex integration layer enables the Superpowers framework to run seamlessly within OpenAI Codex environments, including both the Codex CLI and the sandboxed Codex App. This page details the integration mechanics, configuration manifests, environment detection algorithms for sandboxed worktrees, and the build pipeline used to package Superpowers plugins for Codex portal distribution.

Sources: `[.codex-plugin/plugin.json:1-48]`, `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:1-125]()`

## Manifest Configuration and Native Skill Discovery

Codex integration leverages a dedicated manifest located at `.codex-plugin/plugin.json` alongside native skill discovery rules [.codex-plugin/plugin.json:1-48](). Unlike platforms that rely on complex hook execution chains, Codex uses the manifest to define plugin identity, register declared capabilities, and point directly to the shared `./skills/` directory [.codex-plugin/plugin.json:23-23]().

Key architectural characteristics include:
- **Manifest-Driven Configuration**: Relies on `.codex-plugin/plugin.json` for name, version, and skill path definitions [.codex-plugin/plugin.json:1-23]().
- **Native Skill Discovery**: Points Codex to the `./skills/` directory for runtime capability resolution [.codex-plugin/plugin.json:23-23]().
- **Hook Suppression**: Declares an empty `hooks` object (`{}`) to prevent Codex from attempting auto-discovery of generic hook files intended for other harnesses [.codex-plugin/plugin.json:24-24]().
- **Capability Mapping**: Declares standard runtime permissions (`Interactive`, `Read`, `Write`) [.codex-plugin/plugin.json:31-35]().

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `superpowers` | Unique identifier for the plugin [.codex-plugin/plugin.json:2-2]() |
| `version` | `7.0.2` | Plugin version tracking version parity across platforms [.codex-plugin/plugin.json:3-3]() |
| `skills` | `./skills/` | Path containing structured `SKILL.md` directories [.codex-plugin/plugin.json:23-23]() |
| `hooks` | `{}` | Explicitly suppresses hook auto-discovery in Codex [.codex-plugin/plugin.json:24-24]() |
| `interface.capabilities` | `["Interactive", "Read", "Write"]` | Declared runtime capabilities [.codex-plugin/plugin.json:31-35]() |

Sources: `[.codex-plugin/plugin.json:1-48]()`

## Multi-Agent Support and Tools

Superpowers execution models rely on agent spawning and management tools in platforms supporting multi-agent architectures.

Key characteristics observed in Codex environments:
- **Shared Filesystem**: `spawn_agent` subagents share the parent thread's filesystem context [.codex-plugin/plugin.json:1-48](), [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:27-28]().
- **Execution Flags**: Multi-agent support requires explicit feature flags enabled in the user's Codex configuration (`~/.codex/config.toml`) to activate `spawn_agent` and `wait_agent` tool bindings [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:27-31]().

Sources: `[.codex-plugin/plugin.json:1-48]`, `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:27-31]()`

## Codex App Environment Detection and Finishing Controls

The Codex App executes agents inside platform-managed git worktrees with strict sandboxing (e.g., Seatbelt restrictions blocking `git checkout -b`, `git push`, and network access) [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:7-10](). Superpowers skills such as `using-git-worktrees` and `finishing-a-development-branch` implement environmental detection to adapt safely [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:33-40]().

Title: "Codex Environment Detection Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Detect if running inside an App-managed worktree"]
        B["Check if HEAD is detached"]
    end

    subgraph "CodeEntitySpace"
        C["GIT_DIR=$(cd $(git rev-parse --git-dir) && pwd -P)"]
        D["GIT_COMMON=$(cd $(git rev-parse --git-common-dir) && pwd -P)"]
        E["BRANCH=$(git branch --show-current)"]
        F["Comparison: GIT_DIR != GIT_COMMON"]
        G["Comparison: -z BRANCH"]
    end

    A --> C & D
    B --> E
    C & D --> F
    E --> G
```
Sources: `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:33-45]()`

### Decision Matrix for Worktree and Branching

Using the extracted environment signals, skills adapt their execution pathways:

| Linked Worktree (`GIT_DIR != GIT_COMMON`) | Detached HEAD (`BRANCH` is empty) | Environment Interpretation | Action Taken |
|---|---|---|---|
| No | No | Normal git repository / CLI | Full skill behavior [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:57-57]() |
| Yes | Yes | Codex App restricted worktree | Skip worktree creation; hand off completion flow to App UI [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:58-58]() |
| Yes | No | Manual worktree or full-access App | Skip worktree creation; execute normal finishing flow [docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:59-59]() |

Sources: `[docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md:53-61]()`

## Packaging and Artifacts

For portal uploads and distribution, the Superpowers plugin is packaged into rootless archives via packaging scripts [scripts/package-codex-plugin.sh:3-4](). The packaging script ensures that development-only assets, test frameworks, and foreign harnesses are stripped while injecting required OpenAI metadata [scripts/package-codex-plugin.sh:42-45]().

Title: "Codex Packaging Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageRequirements"
        Req1["Create rootless portal archive"]
        Req2["Include OpenAI skill metadata"]
        Req3["Normalize timestamps for determinism"]
    end

    subgraph "CodeEntitySpace"
        Script["scripts/package-codex-plugin.sh"]
        Manifest[".codex-plugin/plugin.json"]
        SkillsDir["skills/"]
        MetaInject["skills/*/agents/openai.yaml"]
        OutputZip["superpowers-VERSION.zip"]
    end

    Req1 --> Script
    Req2 --> MetaInject
    Req3 --> Script
    
    Manifest --> Script
    SkillsDir --> Script
    MetaInject --> Script
    Script --> OutputZip
```
Sources: `[scripts/package-codex-plugin.sh:1-46]`, `[tests/codex/test-package-codex-plugin.sh:134-177]()`

### Packaging Validation

The test suite validates archive contents, manifest preservation, timestamp normalization, and correct inclusion of OpenAI metadata files across packaged skills [tests/codex/test-package-codex-plugin.sh:165-196]().

Sources: `[tests/codex/test-package-codex-plugin.sh:1-209]()`

---

# Page: OpenCode Integration

# OpenCode Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/INSTALL.md](.opencode/INSTALL.md)
- [.opencode/plugins/superpowers.js](.opencode/plugins/superpowers.js)
- [docs/README.opencode.md](docs/README.opencode.md)
- [tests/opencode/test-bootstrap-caching.mjs](tests/opencode/test-bootstrap-caching.mjs)

</details>



## Purpose and Scope

This page documents the technical implementation of Superpowers integration with [OpenCode.ai](https://opencode.ai). It covers the JavaScript plugin architecture, the V1/V2 dual entrypoints, bootstrap caching, child-session detection, and custom tools.

For installation instructions, see [.opencode/INSTALL.md:1-166](). For the shared skill resolution logic used across platforms, see [docs/README.opencode.md:1-172]().

Sources: [.opencode/INSTALL.md:1-166](), [docs/README.opencode.md:1-172]()

---

## Plugin Architecture Overview

The OpenCode integration is implemented as a native JavaScript plugin located at [.opencode/plugins/superpowers.js:1-383](). It is designed for dual compatibility with OpenCode V1 and V2.

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `SuperpowersPlugin` (V1) | [.opencode/plugins/superpowers.js:300-383]() | V1 entry point via named export. Provides `config` hook for skill registration and `experimental.chat.messages.transform` for bootstrap injection. |
| `default export { id, setup }` (V2) | [.opencode/plugins/superpowers.js:250-298]() | V2 entry point via default export. `setup()` registers skills natively via `ctx.skill.transform()` and injects bootstrap context via `ctx.session.hook("context")`. |
| `getBootstrapContent` | [.opencode/plugins/superpowers.js:116-141]() | Generates the system context by reading the `using-superpowers` skill and appending tool mappings. Includes a module-level cache `_bootstrapCache` [.opencode/plugins/superpowers.js:113]() to eliminate redundant disk I/O. |
| `extractAndStripFrontmatter` | [.opencode/plugins/superpowers.js:33-68]() | Internal utility to parse `SKILL.md` files without external dependencies. |
| `V1_MAPPING` / `V2_MAPPING` | [.opencode/plugins/superpowers.js:77-88](), [.opencode/plugins/superpowers.js:95-107]() | Constants defining tool mappings specific to OpenCode V1 and V2. |
| `isChildSession` | [.opencode/plugins/superpowers.js:150-247]() | Logic to detect if the current session is a delegated child session (subagent) to prevent redundant bootstrap injection. |

**Key Architecture Decision:** The plugin uses distinct entry points and APIs for OpenCode V1 and V2 to ensure compatibility and leverage native V2 features like `ctx.skill.transform()` and `ctx.session.hook("context")` [.opencode/plugins/superpowers.js:1-16]().

Sources: [.opencode/plugins/superpowers.js:1-383](), [docs/README.opencode.md:120-130]()

---

## Skill Discovery and Registration

OpenCode maintains a list of directories where it searches for skills. The Superpowers plugin automates this registration during the initialization phase, with different mechanisms for V1 and V2.

### Automated Path Injection

- **OpenCode V1:** The plugin implements the `config` hook [.opencode/plugins/superpowers.js:300-306](). When OpenCode loads the plugin, it passes the current configuration object to this function. The plugin then appends the absolute path of the Superpowers `skills/` directory to `config.skills.paths`.
- **OpenCode V2:** The `setup()` function, which is the V2 entry point, uses `ctx.skill.transform()` to register skills natively [.opencode/plugins/superpowers.js:250-259](). This API allows the plugin to provide skill metadata directly to OpenCode's skill system.

### Diagram: Skill Discovery Architecture

```mermaid
graph TD
    subgraph "OpenCode Engine"
        OCV1["OpenCodeV1Runtime"]
        OCV2["OpenCodeV2Runtime"]
        ConfigObj["ConfigObject"]
        SkillCtx["SkillContextTransform"]
        Discovery["SkillDiscoveryLogic"]
        NativeTool["NativeSkillTool"]
    end
    
    subgraph "Superpowers Plugin [.opencode/plugins/superpowers.js]"
        V1Hook["SuperpowersPluginConfigHook"]
        V2Setup["SetupFunction"]
        PathResolve["pathResolveSuperpowersSkillsDir"]
        ReadSkills["ReadSkillMarkdownFiles"]
        ExtractMeta["extractAndStripFrontmatter"]
    end

    subgraph "Filesystem Hierarchy"
        Repo["SuperpowersRepository"]
        SPSkills["SuperpowersSkillsDirectory"]
        ProjectSkills["ProjectSkillsDirectory"]
        PersonalSkills["PersonalSkillsDirectory"]
    end

    V1Hook --> PathResolve
    V1Hook -->|"pushPath"| ConfigObj
    ConfigObj --> Discovery

    V2Setup --> PathResolve
    V2Setup --> ReadSkills
    ReadSkills --> ExtractMeta
    ExtractMeta -->|"ctxSkillTransform"| SkillCtx
    SkillCtx --> Discovery
    
    Discovery -->|"Priority1"| ProjectSkills
    Discovery -->|"Priority2"| PersonalSkills
    Discovery -->|"Priority3"| SPSkills
    
    Discovery -->|"Result"| NativeTool
```

Sources: [.opencode/plugins/superpowers.js:250-259](), [.opencode/plugins/superpowers.js:300-306](), [docs/README.opencode.md:123-125]()

---

## Bootstrap Injection Mechanism

To ensure the AI agent follows the "Superpowers Protocol" from the first message, the plugin injects the `using-superpowers` meta-skill directly into the conversation stream. This mechanism also differs between V1 and V2.

### Message Transform Hooks

- **OpenCode V1:** The plugin utilizes the `experimental.chat.messages.transform` hook [.opencode/plugins/superpowers.js:308-383](). This hook is called before LLM requests, allowing the plugin to modify the message history.
- **OpenCode V2:** The `setup()` function registers a session hook using `ctx.session.hook("context")` [.opencode/plugins/superpowers.js:261-298](). This is the V2 equivalent for injecting transient context.

**Implementation Details (Common to V1/V2):**
1. **Targeting:** For V1, it finds the first message where `role === 'user'` [.opencode/plugins/superpowers.js:311](). For V2, the `context` hook directly provides a mechanism to add context.
2. **Idempotency:** It checks for the string `EXTREMELY_IMPORTANT` to ensure it only injects once per session [.opencode/plugins/superpowers.js:317]().
3. **Model Compatibility:** Using a user message transform (V1) or context hook (V2) avoids token bloat from repeated system messages and prevents breaking models like Qwen that struggle with multiple system messages [docs/README.opencode.md:131-138]().
4. **Caching:** The `_bootstrapCache` variable [.opencode/plugins/superpowers.js:113]() ensures that `getBootstrapContent()` [.opencode/plugins/superpowers.js:116]() does not perform redundant disk reads on every agent step [.opencode/plugins/superpowers.js:116-119]().
5. **Child Session Detection:** The `isChildSession` function [.opencode/plugins/superpowers.js:150-247]() prevents injecting the bootstrap into subagent sessions. This ensures that subagents focus on their delegated tasks without restarting controller workflows [docs/README.opencode.md:131-132]().

### Diagram: Bootstrap Data Flow

```mermaid
sequenceDiagram
    participant OC as "OpenCodeEngine"
    participant PL as "SuperpowersPluginModule"
    participant FS as "FileSystemSkillReader"
    participant AI as "LLMAgent"
    
    alt OpenCode V1
        OC->>PL: "experimentalChatMessagesTransform"
    else OpenCode V2
        OC->>PL: "ctxSessionHookContext"
    end

    PL->>PL: "isChildSession"
    alt Not a child session
        PL->>PL: "getBootstrapContent"
        alt Cache is empty
            PL->>FS: "fsReadFileSync"
            FS-->>PL: "RawMarkdownContent"
            PL->>PL: "extractAndStripFrontmatter"
            PL->>PL: "SetBootstrapCache"
        else Cache exists
            PL->>PL: "ReturnCachedBootstrap"
        end
        PL->>PL: "AppendToolMapping"
        alt OpenCode V1
            PL->>OC: "unshiftUserMessage"
        else OpenCode V2
            PL->>OC: "addContextHookResponse"
        end
    else Is a child session
        PL->>OC: "skipBootstrapInjection"
    end
    OC->>AI: "UserMessageWithBootstrap"
    AI-->>OC: "ExecutionResponse"
```

Sources: [.opencode/plugins/superpowers.js:116-141](), [.opencode/plugins/superpowers.js:150-247](), [.opencode/plugins/superpowers.js:261-298](), [.opencode/plugins/superpowers.js:308-383](), [docs/README.opencode.md:131-138](), [tests/opencode/test-bootstrap-caching.mjs:1-268]()

---

## Tool Mapping Layer

Since Superpowers skills are primarily authored for Claude Code, they often reference generic actions. The OpenCode integration provides a translation layer via the bootstrap instructions to map these to native OpenCode capabilities, with distinct mappings for V1 and V2.

### Tool Substitution Reference

| Generic Action | OpenCode V1 Equivalent | OpenCode V2 Equivalent | Implementation Note |
|----------------|------------------------|------------------------|---------------------|
| Create/Update Todos | `todowrite` | Track in markdown file (no native tool) | V2 explicitly states no todo tool [.opencode/plugins/superpowers.js:97](). |
| Subagent (general-purpose) | `task` with `subagent_type: "general"` | `subagent` with `agent: "general"` | V2 uses `sessionID` for continuation [.opencode/plugins/superpowers.js:98](). |
| Invoke a skill | `skill` | `skill` | Native OpenCode tool [.opencode/plugins/superpowers.js:80](), [.opencode/plugins/superpowers.js:99](). |
| Read files | `read` | `read` | Native file reading [.opencode/plugins/superpowers.js:81](), [.opencode/plugins/superpowers.js:100](). |
| Create, edit, delete files | `apply_patch` | `patch` (with `patchText`), `write`, `edit`, `shell` | V2 offers more granular file mutation tools depending on model capabilities [.opencode/plugins/superpowers.js:101](). |
| Run shell commands | `bash` | `shell` | V2 `shell` tool has `command`, `workdir`, `timeout`, `background` options [.opencode/plugins/superpowers.js:102](). |
| Search files | `grep`, `glob` | `grep`, `glob` | Native search tools [.opencode/plugins/superpowers.js:84](), [.opencode/plugins/superpowers.js:103](). |
| Fetch a URL | `webfetch` | `webfetch` | Native web fetching [.opencode/plugins/superpowers.js:85](), [.opencode/plugins/superpowers.js:104](). |
| Search the web | N/A | `websearch` | V2 introduces a dedicated web search tool [.opencode/plugins/superpowers.js:105](). |

These mappings are explicitly defined in `V1_MAPPING` [.opencode/plugins/superpowers.js:77-88]() and `V2_MAPPING` [.opencode/plugins/superpowers.js:95-107]() constants and injected into the first user message of every session via `getBootstrapContent` [.opencode/plugins/superpowers.js:116-141]().

Sources: [.opencode/plugins/superpowers.js:77-88](), [.opencode/plugins/superpowers.js:95-107](), [docs/README.opencode.md:147-168](), [.opencode/INSTALL.md:147-162]()

---

## Testing and Verification

The repository includes a dedicated test runner for verifying the OpenCode integration.

### Test Runner

The test infrastructure coordinates the execution of the OpenCode test suite. It supports both unit-style checks and full integration tests.

- **Plugin Loading:** Verifies the plugin installation and internal structure, checking for valid JavaScript syntax and the existence of the critical `using-superpowers` skill.
- **Bootstrap Caching:** `test-bootstrap-caching.mjs` verifies that the bootstrap content is cached after the first read, preventing redundant file system operations [tests/opencode/test-bootstrap-caching.mjs:1-168](). It also asserts the correctness of V1 and V2 tool mappings within the bootstrap [tests/opencode/test-bootstrap-caching.mjs:36-37]().
- **Session Bootstrap:** Verifies session classification and lookup recovery for bootstrap injection.
- **Skill Registration:** Verifies the V2 skill registration contract, specifically the `path` field.

### Verification Commands
Users can manually verify the integration by checking logs or listing skills:
- **Log Check (V1):** `opencode run --print-logs "hello" 2>&1 | grep -i superpowers` [.opencode/INSTALL.md:92]().
- **Log Check (V2):** `opencode run --standalone --print-logs "hello" 2>&1 | grep -i superpowers` or inspect `~/.local/share/opencode/log/opencode.log` [.opencode/INSTALL.md:93-94]().
- **Skill Discovery:** `use skill tool to list skills` [.opencode/INSTALL.md:63]().

Sources: [docs/testing.md:1-24](), [.opencode/INSTALL.md:91-94](), [tests/opencode/test-bootstrap-caching.mjs:1-168]()

---

# Page: Cursor Integration

# Cursor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [hooks/hooks-cursor.json](hooks/hooks-cursor.json)

</details>



## Purpose and Scope

This page documents Cursor-specific integration for the Superpowers plugin system. It covers the `.cursor-plugin/` manifest structure, the `hooks-cursor.json` configuration, tool compatibility, and the cross-platform hook execution logic. For general platform integration concepts, see **4.3 Multi-Platform Integration**. For session lifecycle mechanics, see **4.4 Session Lifecycle and Bootstrap**.

Sources: [.cursor-plugin/plugin.json:1-23](), [hooks/hooks-cursor.json:1-10](), [hooks/session-start:38-40]()

## Overview

Cursor support provides a native plugin integration that allows Cursor's AI agent to utilize the Superpowers skill library. Unlike OpenCode or Codex, which may require manual configuration, Cursor uses a structured plugin manifest and a specific hook format.

The integration handles Cursor-specific environmental variables and camelCase hook formats. Cursor executes the `session-start` hook to inject the `using-superpowers` meta-skill context into the conversation history.

Sources: [.cursor-plugin/plugin.json:1-23](), [hooks/hooks-cursor.json:1-10](), [hooks/session-start:38-40]()

## Plugin Manifest Structure

### plugin.json Configuration

The Cursor plugin manifest defines plugin metadata and identifies the location of resources like skills and hooks.

Title: Cursor Plugin Manifest Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        PluginDesc["Cursor Plugin Configuration"]
    end
    subgraph "Code Entity Space"
        Manifest[".cursor-plugin/plugin.json"]
        PluginName["name: superpowers"]
        PluginVersion["version: 7.0.2"]
        PluginHooks["hooks: ./hooks/hooks-cursor.json"]
        PluginSkills["skills: ./skills/"]
    end
    
    PluginDesc --> Manifest
    Manifest --> PluginName
    Manifest --> PluginVersion
    Manifest --> PluginHooks
    Manifest --> PluginSkills
```
Sources: [.cursor-plugin/plugin.json:1-23]()

### Manifest Fields

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"superpowers"` | Internal plugin identifier [[.cursor-plugin/plugin.json:2]()] |
| `displayName` | `"Superpowers"` | UI name in Cursor [[.cursor-plugin/plugin.json:3]()] |
| `version` | `"7.0.2"` | Plugin version [[.cursor-plugin/plugin.json:5]()] |
| `skills` | `"./skills/"` | Path to the directory containing `SKILL.md` files [[.cursor-plugin/plugin.json:21]()] |
| `hooks` | `"./hooks/hooks-cursor.json"` | Pointer to the Cursor-specific hook manifest [[.cursor-plugin/plugin.json:22]()] |

Sources: [.cursor-plugin/plugin.json:1-23]()

## Hook System Integration

### hooks-cursor.json Format

Cursor utilizes a specific JSON format for hooks that differs from Claude Code. It uses `camelCase` for event names (e.g., `sessionStart`) and requires a `version` field.

Title: Cursor Hook Manifest Schema
```mermaid
classDiagram
    class "hooks/hooks-cursor.json" {
        +int version: 1
        +Object hooks
    }
    class "HooksObject" {
        +Array sessionStart
    }
    class "HookCommand" {
        +String command: "./hooks/run-hook.cmd session-start"
    }
    "hooks/hooks-cursor.json" --> "HooksObject"
    "HooksObject" --> "HookCommand"
```
Sources: [hooks/hooks-cursor.json:1-10]()

### SessionStart Hook Execution

When a session begins, Cursor triggers the `sessionStart` hook. This executes the `hooks/run-hook.cmd` wrapper with the `session-start` argument. The script performs platform detection to ensure the output format matches what Cursor expects.

Title: Cursor Session Initialization Flow
```mermaid
sequenceDiagram
    autonumber
    participant Cursor as "Cursor Agent"
    participant Wrapper as "hooks/run-hook.cmd"
    participant Script as "hooks/session-start"
    participant JSONLib as "escape_for_json()"

    Cursor->>Wrapper: "Trigger sessionStart"
    Wrapper->>Script: "Execute bash session-start"
    Script->>JSONLib: "Sanitize skill string content"
    JSONLib-->>Script: "Escaped UTF-8 payload"
    Script-->>Cursor: "JSON { additional_context: ... }"
```
Sources: [hooks/session-start:1-49](), [hooks/hooks-cursor.json:4-8]()

### Platform Detection and Output

The `session-start` script uses environment variables to determine if it is running within Cursor. If `CURSOR_PLUGIN_ROOT` is set, it emits a JSON object where the context is placed in the `additional_context` field.

| Platform | Detected Variable | JSON Output Field |
|----------|-------------------|-------------------|
| **Cursor** | `CURSOR_PLUGIN_ROOT` | `additional_context` [[hooks/session-start:38-40]()] |
| **Claude Code** | `CLAUDE_PLUGIN_ROOT` | `hookSpecificOutput.additionalContext` [[hooks/session-start:41-43]()] |
| **Muse Spark** | `MUSE_PLUGIN_ROOT` | `hookSpecificOutput.additionalContext` [[hooks/session-start:44-46]()] |
| **Other / Copilot** | `COPILOT_CLI` or fallback | `additionalContext` [[hooks/session-start:47-50]()] |

Sources: [hooks/session-start:38-50]()

## Technical Implementation Details

### JSON Escaping and Output

The `session-start` hook includes a robust `escape_for_json` function to ensure that skill content (which often contains quotes, backslashes, and newlines) can be safely embedded in the JSON response sent back to Cursor.

```bash
escape_for_json() {
    local s="$1"
    s="${s//\\/\\\\}"
    s="${s//\"/\\\"}"
    s="${s//$'\n'/\\n}"
    s="${s//$'\r'/\\r}"
    s="${s//$'\t'/\\t}"
    printf '%s' "$s"
}
```
Sources: [hooks/session-start:16-24]()

### Hook Response Formatting

Cursor specifically requires the `additional_context` key at the top level of the JSON response. The script uses `printf` instead of heredocs to avoid a known bash 5.3+ hang issue [[hooks/session-start:36-37]()].

```bash
if [ -n "${CURSOR_PLUGIN_ROOT:-}" ]; then
  # Cursor sets CURSOR_PLUGIN_ROOT (may also set CLAUDE_PLUGIN_ROOT)
  printf '{\n  "additional_context": "%s"\n}\n' "$session_context" | cat
fi
```
Sources: [hooks/session-start:38-40]()

## Installation and Setup

Users install the integration by adding the Superpowers repository as a plugin in Cursor.

1.  **Add Plugin**: Point Cursor to the root of the Superpowers repository.
2.  **Manifest Loading**: Cursor automatically detects `.cursor-plugin/plugin.json` [[.cursor-plugin/plugin.json:1-23]()].
3.  **Initialization**: On the next session start, the `sessionStart` hook defined in `hooks-cursor.json` runs [[hooks/hooks-cursor.json:4-8]()].
4.  **Context Injection**: The `session-start` script reads the `using-superpowers` skill and injects it as `additional_context` to guide the AI's behavior [[hooks/session-start:10-40]()].

Sources: [.cursor-plugin/plugin.json:22](), [hooks/hooks-cursor.json:4-8](), [hooks/session-start:38-40]()

---

# Page: Shared Skill Discovery Module

# Shared Skill Discovery Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/plugins/superpowers.js](.opencode/plugins/superpowers.js)
- [tests/opencode/test-bootstrap-caching.mjs](tests/opencode/test-bootstrap-caching.mjs)

</details>



## Purpose and Scope

This document details the shared skill discovery and resolution logic used across the Superpowers framework. While individual platform shims (such as the OpenCode plugin and Codex native discovery) manage runtime integration, they rely on consistent core logic for locating, parsing, and resolving skills from the file system. This ensures that the three-tier priority system (Project → Personal → Superpowers) and frontmatter-based metadata extraction operate identically across Claude Code, Codex, and OpenCode. [lib/skills-core.js:1-209](), [.opencode/plugins/superpowers.js:1-148]()

Sources: [lib/skills-core.js:1-209](), [.opencode/plugins/superpowers.js:1-148]()

---

## Module Overview

The shared logic provides primary utility functions that handle core skill management operations:

| Function | Purpose | Return Type | Source Citation |
|----------|---------|-------------|-----------------|
| `extractFrontmatter()` | Parse YAML frontmatter from `SKILL.md` files | `{name, description}` | [lib/skills-core.js:5-52]() |
| `findSkillsInDir()` | Recursively discover all `SKILL.md` files in a directory | `Array<SkillMetadata>` | [lib/skills-core.js:54-97]() |
| `resolveSkillPath()` | Resolve a skill name to a file path with shadowing support | `{skillFile, sourceType, skillPath}` or `null` | [lib/skills-core.js:99-140]() |
| `checkForUpdates()` | Check if a git repository has updates available | `boolean` | [lib/skills-core.js:142-170]() |
| `stripFrontmatter()` | Remove YAML frontmatter from skill content | `string` | [lib/skills-core.js:172-200]() |

This module and its logic are consumed by platform plugins, such as the OpenCode plugin (`.opencode/plugins/superpowers.js`), which implements local caching and frontmatter stripping for bootstrap injection. [.opencode/plugins/superpowers.js:16-68]()

Sources: [lib/skills-core.js:1-209](), [.opencode/plugins/superpowers.js:1-148]()

---

## Natural Language to Code Entities Mapping: Discovery & Parsing

The following diagram bridges high-level system concepts (Natural Language Space) for discovery and parsing directly to concrete code entities (Code Entity Space) within `lib/skills-core.js` and `.opencode/plugins/superpowers.js`.

### Title: Discovery and Parsing Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Recursive Directory Enumeration"]
    B["YAML Frontmatter Extraction"]
    C["Markdown Body Stripping"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    D["findSkillsInDir(dir, sourceType, maxDepth)"]
    E["extractFrontmatter(filePath)<br/>extractAndStripFrontmatter(content)"]
    F["stripFrontmatter(content)"]
    end

    A --> D
    B --> E
    C --> F
```

Sources: [lib/skills-core.js:5-97](), [lib/skills-core.js:172-200](), [.opencode/plugins/superpowers.js:33-68]()

---

## Natural Language to Code Entities Mapping: Resolution & Caching

The following diagram bridges high-level concepts for skill resolution, shadowing, and performance caching to their underlying code implementations.

### Title: Resolution and Caching Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Three-Tier Skill Shadowing"]
    B["Bootstrap Content Caching"]
    C["Upstream Git Update Check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    D["resolveSkillPath(skillName, superpowersDir, personalDir)"]
    E["_bootstrapCache<br/>getBootstrapContent(toolMapping)"]
    F["checkForUpdates(repoDir)"]
    end

    A --> D
    B --> E
    C --> F
```

Sources: [lib/skills-core.js:99-170](), [.opencode/plugins/superpowers.js:109-141]()

---

## Skill Discovery Algorithm

The `findSkillsInDir()` function recursively searches a directory tree to locate all `SKILL.md` files and extract their metadata. This is critical for the `skill` tool (in OpenCode) or native discovery (in Codex) to find available superpowers. [.opencode/INSTALL.md:63-63]()

### Title: Skill Discovery Execution Flow
```mermaid
graph TB
    Start["findSkillsInDir(dir, sourceType, maxDepth=3)"]
    CheckExists["fs.existsSync(dir)"]
    ReturnEmpty["return []"]
    InitSkills["skills = []"]
    Recurse["recurse(currentDir, depth)"]
    
    subgraph RecursiveSearch ["Recursive Search"]
        CheckDepth["depth > maxDepth"]
        ReadDir["fs.readdirSync(currentDir, {withFileTypes: true})"]
        ForEach["For each entry"]
        IsDir["entry.isDirectory()"]
        CheckSkillMD["fs.existsSync(fullPath, 'SKILL.md')"]
        ExtractMeta["extractFrontmatter(skillFile)"]
        PushSkill["skills.push(...)"]
        RecurseDeeper["recurse(fullPath, depth+1)"]
    end
    
    ReturnSkills["return skills"]
    
    Start --> CheckExists
    CheckExists -->|"false"| ReturnEmpty
    CheckExists -->|"true"| InitSkills
    InitSkills --> Recurse
    Recurse --> CheckDepth
    CheckDepth -->|"true"| ReturnSkills
    CheckDepth -->|"false"| ReadDir
    ReadDir --> ForEach
    ForEach --> IsDir
    IsDir -->|"true"| CheckSkillMD
    CheckSkillMD -->|"true"| ExtractMeta
    ExtractMeta --> PushSkill
    PushSkill --> RecurseDeeper
    CheckSkillMD -->|"false"| RecurseDeeper
    IsDir -->|"false"| ForEach
    RecurseDeeper --> ForEach
    ForEach -->|"Done"| ReturnSkills
```

The function performs depth-first traversal with a maximum depth limit (default 3 levels). For each directory, it checks for `SKILL.md` [lib/skills-core.js:77-80](), parses metadata via `extractFrontmatter()` [lib/skills-core.js:86-90](), and records the `sourceType` [lib/skills-core.js:91-97]().

Sources: [lib/skills-core.js:54-97]()

---

## Skill Resolution with Shadowing

The `resolveSkillPath()` function implements the skill shadowing mechanism where project and personal skills can override superpowers skills. [docs/README.opencode.md:98-100]()

### Title: Resolution Flow
```mermaid
graph TB
    Start["resolveSkillPath(skillName, superpowersDir, personalDir)"]
    CheckPrefix["skillName starts with 'superpowers:'"]
    StripPrefix["forceSuperpowers = true"]
    NoStrip["forceSuperpowers = false"]
    CheckForce["forceSuperpowers?"]
    TryPersonal["Try personal skills first"]
    PersonalExists["fs.existsSync(personalSkillFile)"]
    ReturnPersonal["return personal file & sourceType"]
    TrySuperpowers["Try superpowers skills"]
    SuperpowersExists["fs.existsSync(superpowersSkillFile)"]
    ReturnSuperpowers["return superpowers file & sourceType"]
    ReturnNull["return null"]
    
    Start --> CheckPrefix
    CheckPrefix -->|"true"| StripPrefix
    CheckPrefix -->|"false"| NoStrip
    StripPrefix --> CheckForce
    NoStrip --> CheckForce
    CheckForce -->|"false && personalDir exists"| TryPersonal
    CheckForce -->|"true OR no personalDir"| TrySuperpowers
    TryPersonal --> PersonalExists
    PersonalExists -->|"true"| ReturnPersonal
    PersonalExists -->|"false"| TrySuperpowers
    TrySuperpowers --> SuperpowersExists
    SuperpowersExists -->|"true"| ReturnSuperpowers
    SuperpowersExists -->|"false"| ReturnNull
```

### Shadowing Rules

| Skill Name | Personal Exists | Superpowers Exists | Result |
|------------|----------------|-------------------|--------|
| `my-skill` | ✅ | ✅ | Returns personal version (shadowing) [lib/skills-core.js:110-117]() |
| `my-skill` | ✅ | ❌ | Returns personal version [lib/skills-core.js:110-117]() |
| `my-skill` | ❌ | ✅ | Returns superpowers version [lib/skills-core.js:119-126]() |
| `superpowers:brainstorming` | ✅ | ✅ | Returns superpowers version (forced prefix) [lib/skills-core.js:101-105]() |

Sources: [lib/skills-core.js:99-140](), [docs/README.opencode.md:98-100]()

---

## Frontmatter Parsing and Stripping

The `extractFrontmatter()` function parses YAML frontmatter from `SKILL.md` files [lib/skills-core.js:5-52](). In OpenCode's plugin (`.opencode/plugins/superpowers.js`), `extractAndStripFrontmatter()` provides an optimized, zero-dependency parser for handling bootstrap injection [.opencode/plugins/superpowers.js:33-68](). Similarly, `stripFrontmatter()` removes YAML metadata blocks to pass clean markdown bodies to LLMs [lib/skills-core.js:172-200]().

Sources: [lib/skills-core.js:5-52](), [lib/skills-core.js:172-200](), [.opencode/plugins/superpowers.js:33-68]()

---

## Git Update Checking

The `checkForUpdates()` function determines if a local git repository has upstream changes available using non-blocking execution [lib/skills-core.js:142-170]().

```javascript
execSync('git fetch origin && git status --porcelain=v1 --branch', {
    cwd: repoDir,
    timeout: 3000,
    encoding: 'utf8',
    stdio: 'pipe'
});
```
It parses output for branch status indicators [lib/skills-core.js:156-168]().

Sources: [lib/skills-core.js:142-170](), [docs/README.opencode.md:103-108]()

---

## Platform Integration Caching

The OpenCode plugin implementation uses `_bootstrapCache` to cache parsed skill content keyed by tool mapping flavor (`V1_MAPPING` vs `V2_MAPPING`), preventing redundant disk reads on every agent step [.opencode/plugins/superpowers.js:109-141](). This behavior is verified by integration tests [tests/opencode/test-bootstrap-caching.mjs:117-133]().

Sources: [.opencode/plugins/superpowers.js:109-141](), [tests/opencode/test-bootstrap-caching.mjs:117-133]()

---

# Page: Gemini CLI Integration

# Gemini CLI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GEMINI.md](GEMINI.md)
- [gemini-extension.json](gemini-extension.json)
- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)

</details>



The Gemini CLI integration allows the Superpowers skills library to function as a native extension within the Gemini command-line environment. This integration leverages Gemini's extension system to provide structured workflows, tool mapping for cross-platform compatibility, and automated context injection via the `GEMINI.md` entry point.

## Extension Architecture

The Gemini CLI integration is defined by a root-level configuration file that identifies the repository as a Gemini extension. This integration is designed for high portability and minimal setup by using native Gemini CLI capabilities.

### gemini-extension.json
This file serves as the manifest for the Gemini CLI. It defines the extension's metadata and points to the primary context file used to bootstrap every session. It specifies the `contextFileName` as `GEMINI.md` and tracks the current version of the library `[gemini-extension.json:1-6]()`.
```json
{
  "name": "superpowers",
  "description": "Core skills library: TDD, debugging, collaboration patterns, and proven techniques",
  "version": "7.0.2",
  "contextFileName": "GEMINI.md"
}
```
Sources: `[gemini-extension.json:1-6]()`

### GEMINI.md Context File
The `GEMINI.md` file acts as the entry point for context injection. At the start of a session, Gemini CLI processes this file and handles any `@` syntax directives to load skill definitions and reference materials into the active context window. Specifically, it loads the core `using-superpowers` skill and the Gemini-specific tool mapping reference.

Sources: `[GEMINI.md:1-2]()`

## Tool Mapping and Adaptation

Since Superpowers skills are written using standard tool nomenclature, the Gemini CLI integration includes a mapping layer defined in `[skills/using-superpowers/references/gemini-tools.md]()`. This ensures that the model understands which native Gemini CLI tools to invoke when a skill instructs it to perform an action.

### Mapping Table
The following mappings translate between generic skill instructions and the specific Gemini CLI environment:

| Action skills request | Gemini CLI equivalent |
|----------------------|----------------------|
| Read a file | `read_file` |
| Read multiple files at once | `read_many_files` |
| Create a new file | `write_file` |
| Edit a file | `replace` |
| Run a shell command | `run_shell_command` |
| Search file contents | `grep_search` |
| Find files by name | `glob` |
| List files and subdirectories | `list_directory` |
| Fetch a URL | `web_fetch` |
| Search the web | `google_web_search` |
| Invoke a skill | `activate_skill` |
| Dispatch a subagent (`Subagent (general-purpose):` template) | `invoke_agent` with `agent_name: "generalist"` (invocable via `@generalist` chat syntax) |
| Multiple parallel dispatches | Multiple `invoke_agent` calls in the same response |
| Task tracking ("create a todo", "mark complete") | `write_todos` (statuses: pending, in_progress, completed, cancelled, blocked) |

Sources: `[skills/using-superpowers/references/gemini-tools.md:5-21]()`

### Gemini-Specific Tools
Gemini CLI provides unique tools that are utilized by the model to maintain state and manage workflows:
*   `save_memory`: Used to persist facts across sessions when `experimental.memoryV2 = false`. `[skills/using-superpowers/references/gemini-tools.md:56-56]()`
*   `get_internal_docs`: Used to look up Gemini CLI's bundled documentation. `[skills/using-superpowers/references/gemini-tools.md:57-57]()`
*   `ask_user`: Poses structured questions (text / single-select / multi-select) to the user. `[skills/using-superpowers/references/gemini-tools.md:58-58]()`
*   `enter_plan_mode` / `exit_plan_mode`: Switches the agent into and out of read-only plan mode. `[skills/using-superpowers/references/gemini-tools.md:59-59]()`
*   `update_topic`: Updates the current conversation's topic / strategic-intent metadata. `[skills/using-superpowers/references/gemini-tools.md:60-60]()`
*   `complete_task`: Signals that a Gemini subagent has completed and returns its result to the parent agent. `[skills/using-superpowers/references/gemini-tools.md:61-61]()`
*   `tracker_*`: A suite of tools for rich task tracking with dependency and visualization support (`tracker_create_task`, `tracker_update_task`, `tracker_get_task`, `tracker_list_tasks`, `tracker_add_dependency`, `tracker_visualize`). `[skills/using-superpowers/references/gemini-tools.md:62-62]()`
*   `read_mcp_resource`, `list_mcp_resources`: Tools for Model Context Protocol (MCP) resource access. `[skills/using-superpowers/references/gemini-tools.md:63-63]()`

Sources: `[skills/using-superpowers/references/gemini-tools.md:51-63]()`

## Skill Activation Flow

In the Gemini CLI, skills are not pre-loaded in their entirety to save tokens. Instead, skill metadata is loaded at the start of the session, and the full content is retrieved on-demand using the `activate_skill` tool.

### Data Flow: Skill Invocation
The diagram below illustrates how a user request triggers the skill discovery and activation process within the Gemini CLI environment.

**Gemini Skill Discovery and Activation**
```mermaid
graph TD
    UserPrompt["UserPrompt"] --> GeminiCLISession["GeminiCLISession"]
    GeminiCLISession --> CheckContext["Check GEMINI.md Context"]
    CheckContext --> ImportMeta["Import using-superpowers SKILL.md"]
    ImportMeta --> DecideSkill["Model decides if skill applies"]
    DecideSkill -->|Yes| Activate["Invoke activate_skill tool"]
    Activate --> LoadFull["Load full SKILL.md content"]
    LoadFull --> Execute["Execute skill instructions using tool mapping"]
    Execute --> ToolMap["Map abstract action to Gemini CLI tool"]
    ToolMap --> OSAction["Execute OS/File Action"]
```
Sources: `[GEMINI.md:1-3]`, `[gemini-extension.json:1-7]`, `[skills/using-superpowers/references/gemini-tools.md:17-17]`

## Subagent Support and No-Subagent Fallbacks

Gemini CLI supports subagents natively via the `invoke_agent` tool or the `@agent-name` chat syntax. This allows the system to execute complex workflows like `subagent-driven-development` by dispatching tasks to the `@generalist` agent.

### Subagent Mapping and Fallback
Skills dispatch subagents using a standard template. On Gemini CLI, these are handled as follows:

| Skill dispatch form | Gemini CLI equivalent |
|---------------------|----------------------|
| References a `*-prompt.md` template (implementer, task-reviewer, code-reviewer, etc.) | Fill the template, then `invoke_agent` with `agent_name: "generalist"` and the filled prompt |
| References `superpowers:requesting-code-review`'s `./code-reviewer.md` | `invoke_agent` with `agent_name: "generalist"` and the filled review template |
| Inline prompt (no template referenced) | `invoke_agent` with `agent_name: "generalist"` and your inline prompt |

Sources: `[skills/using-superpowers/references/gemini-tools.md:32-41]()`

**No-Subagent Fallback:** If subagents are unavailable or not configured in a specific runtime environment, the model is instructed to fallback to the `executing-plans` skill. This skill manages implementation sequentially within the current session rather than dispatching parallel workers. 

Sources: `[skills/using-superpowers/references/gemini-tools.md:32-41]()`

## Implementation Details and Tool Bridge

The integration bridges the natural language space of skill definitions with the code entity space of Gemini CLI execution functions.

### Tool Mapping Bridge
The following diagram maps conceptual instructions found in skill files to the specific function calls available in the Gemini CLI environment.

**Gemini Tool Mapping Bridge**
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        S1["Edit a file"]
        S2["Run shell command"]
        S3["Invoke a skill"]
        S4["Create a todo"]
    end

    subgraph ToolMappingLayer["Tool Mapping Layer"]
        M1["Edit -> replace"]
        M2["Bash -> run_shell_command"]
        M3["Skill -> activate_skill"]
        M4["TodoWrite -> write_todos"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E1["replace()"]
        E2["run_shell_command()"]
        E3["activate_skill()"]
        E4["write_todos()"]
    end

    S1 --> M1 --> E1
    S2 --> M2 --> E2
    S3 --> M3 --> E3
    S4 --> M4 --> E4
```
Sources: `[skills/using-superpowers/references/gemini-tools.md:5-21]()`

### Instruction Priority and Paths
Gemini CLI loads `GEMINI.md` files hierarchically, allowing for global settings at `~/.gemini/GEMINI.md` and project-level overrides `[skills/using-superpowers/references/gemini-tools.md:24-26]`. Personal skills are recognized in `~/.gemini/skills/` or the cross-runtime alias `~/.agents/skills/` `[skills/using-superpowers/references/gemini-tools.md:27-28]`. The `~/.agents/skills/` directory takes precedence when both exist at the same scope `[skills/using-superpowers/references/gemini-tools.md:28-28]()`.

Sources: `[skills/using-superpowers/references/gemini-tools.md:24-28]()`

---

# Page: Hermes, Pi, and Antigravity Integration

# Hermes, Pi, and Antigravity Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.antigravity-plugin/plugin.json](.antigravity-plugin/plugin.json)
- [.hermes-plugin/__init__.py](.hermes-plugin/__init__.py)
- [.pi/extensions/superpowers.ts](.pi/extensions/superpowers.ts)
- [tests/antigravity/test-antigravity-tools.sh](tests/antigravity/test-antigravity-tools.sh)
- [tests/pi/test-pi-extension.mjs](tests/pi/test-pi-extension.mjs)

</details>



This page documents the integration architecture for Hermes Agent, Pi, and Antigravity (`agy`) harnesses. These integrations leverage native lifecycle hooks, extension systems, and specialized tool-mapping layers to provide a consistent agentic workflow across diverse AI environments.

## Hermes Agent Integration

Hermes Agent integration is driven by a Python-based plugin located in `.hermes-plugin/`. It utilizes Hermes' native skill registration and the `pre_llm_call` hook for context injection.

### Plugin Architecture and Lifecycle
The Hermes plugin registers itself via `plugin.yaml`, declaring the `pre_llm_call` hook. The core logic resides in `.hermes-plugin/__init__.py` [.hermes-plugin/__init__.py:1-127]().

1.  **Skill Discovery**: During `register(ctx)` [.hermes-plugin/__init__.py:93-107](), the plugin iterates through the `skills/` directory, extracts skill descriptions via frontmatter parsing [.hermes-plugin/__init__.py:40-56](), and registers each `SKILL.md` file using `ctx.register_skill(name, Path(skill_md), description=description)` [.hermes-plugin/__init__.py:106]().
2.  **Bootstrap Construction**: It builds a bootstrap message via `_build_bootstrap()` by reading `using-superpowers/SKILL.md` and the Hermes-specific tool mapping from `hermes-tools.md` [.hermes-plugin/__init__.py:59-90]().
3.  **Context Injection**: The `pre_llm_call` hook is triggered before every LLM interaction. If `is_first_turn` is true and `platform != "subagent"`, it returns the bootstrap content in a `context` dictionary, which Hermes appends to the initial user message [.hermes-plugin/__init__.py:114-125]().

### Hermes Tool Mapping
Hermes-specific actions are mapped to native tools in `skills/using-superpowers/references/hermes-tools.md`.

| Action | Hermes Tool |
| :--- | :--- |
| Dispatch a subagent | `delegate_task(goal=..., role="leaf")` |
| Task tracking | `todo` tool |
| Invoke a skill | `skill_view("skill-name")` |
| Run shell command | `terminal` |

**Sources:**
- [.hermes-plugin/__init__.py:1-127]()

---

## Pi Integration

Pi integration uses a TypeScript extension system located at `.pi/extensions/superpowers.ts` [.pi/extensions/superpowers.ts:1-116](). Pi discovers packaged skills natively via `package.json` (`pi.skills` and `pi.extensions` keys), leaving filesystem resource filtering to Pi itself [tests/pi/test-pi-extension.mjs:53-70]().

### Extension Hooks and Injection
The Pi extension (`superpowersPiExtension`) registers lifecycle handlers via the `ExtensionAPI` [.pi/extensions/superpowers.ts:16-52]().

*   **`session_start` / `session_compact`**: Resets the `injectBootstrap` flag to `true`, ensuring instructions are re-inserted after session startup or compaction [.pi/extensions/superpowers.ts:19-25](). Compaction handling guarantees the bootstrap is injected after compaction summaries [.pi/extensions/superpowers.ts:110-116]().
*   **`context`**: Intercepts the message list on every provider request. It locates the `firstNonCompactionSummaryIndex` and injects the Superpowers bootstrap as a `user` message [.pi/extensions/superpowers.ts:30-51](). Because Pi emits agent events per prompt rather than per session, the bootstrap is re-injected on every provider request to maintain context [tests/pi/test-pi-extension.mjs:102-130]().

### Pi Data Flow
Title: "Pi Context Injection Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_START["Session Start / Compaction"]
        NL_CTX["Provider Request Context"]
    end

    subgraph "Code Entity Space"
        SS["session_start [.pi/extensions/superpowers.ts:19-21]"]
        SC["session_compact [.pi/extensions/superpowers.ts:23-25]"]
        CTX_HANDLER["context [.pi/extensions/superpowers.ts:30-51]"]
        GET_BS["getBootstrapContent [.pi/extensions/superpowers.ts:54-76]"]
        PI_MAP["piToolMapping [.pi/extensions/superpowers.ts:83-93]"]
        IDX_FN["firstNonCompactionSummaryIndex [.pi/extensions/superpowers.ts:110-116]"]
    end

    NL_START --> SS
    NL_START --> SC
    SS --> CTX_HANDLER
    SC --> CTX_HANDLER
    NL_CTX --> CTX_HANDLER
    CTX_HANDLER --> GET_BS
    GET_BS --> PI_MAP
    CTX_HANDLER --> IDX_FN
```

**Sources:**
- [.pi/extensions/superpowers.ts:1-116]()
- [tests/pi/test-pi-extension.mjs:1-154]()

---

## Antigravity (`agy`) Integration

Antigravity utilizes the standard Superpowers plugin manifest (`.antigravity-plugin/plugin.json`) [.antigravity-plugin/plugin.json:1-27]() and bootstrap injection. Its integration focuses on a strict tool-mapping protocol to handle Antigravity's unique Artifact and Subagent systems.

### Session Start Hook and Tool Reference
Antigravity loads the Superpowers plugin directly, executing startup bootstrapping and relying on references defined in `antigravity-tools.md` [tests/antigravity/test-antigravity-tools.sh:3-15]().

### Task Tracking via Artifacts
Antigravity lacks a native `todo` tool (where `manage_task` controls background processes instead) [skills/using-superpowers/references/antigravity-tools.md](). Skills maintain work via a **Task Artifact**: a markdown file saved through `write_to_file` with `IsArtifact: true` and `ArtifactMetadata.ArtifactType: "task"`, updated subsequently via `replace_file_content` [tests/antigravity/test-antigravity-tools.sh:25-39]().

### Subagent Invocation
Subagents are dispatched using `invoke_subagent` [tests/antigravity/test-antigravity-tools.sh:25-28](). Supported `TypeName` values include:
*   `self`: For full-capability recursive work [tests/antigravity/test-antigravity-tools.sh:30-32]().
*   `research`: For read-only information gathering [tests/antigravity/test-antigravity-tools.sh:33-35]().

### System Mapping Diagram
Title: "Antigravity Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Actions"
        TASK["Create Task Checklist"]
        SUB["Dispatch Subagent Worker"]
    end

    subgraph "Code Entity Space"
        WTF["write_to_file [.antigravity-plugin/]"]
        IS_ART["IsArtifact: true"]
        ART_TYPE["ArtifactMetadata.ArtifactType: 'task'"]
        INVOKE["invoke_subagent"]
        SELF["TypeName: 'self'"]
        RESEARCH["TypeName: 'research'"]
    end

    TASK --> WTF
    WTF --> IS_ART
    WTF --> ART_TYPE
    SUB --> INVOKE
    INVOKE --> SELF
    INVOKE --> RESEARCH
```

**Sources:**
- [.antigravity-plugin/plugin.json:1-27]()
- [tests/antigravity/test-antigravity-tools.sh:1-44]()

---

## Technical Comparison of Harness Hooks

The following table compares how the three harnesses handle bootstrap injection and tool execution.

| Feature | Hermes Agent | Pi | Antigravity |
| :--- | :--- | :--- | :--- |
| **Language** | Python | TypeScript | Bash / Shell |
| **Hook Used** | `pre_llm_call` [.hermes-plugin/__init__.py:127]() | `pi.on("context")` [.pi/extensions/superpowers.ts:30]() | Session initialization |
| **Injection Point** | First turn `context` [.hermes-plugin/__init__.py:123-124]() | Post-compaction user message [.pi/extensions/superpowers.ts:43-50]() | Session initialization |
| **Skill Loading** | `ctx.register_skill` [.hermes-plugin/__init__.py:106]() | `package.json` (`pi.skills`) [tests/pi/test-pi-extension.mjs:58]() | Filesystem discovery |
| **Configuration** | `plugin.yaml` | `package.json` [tests/pi/test-pi-extension.mjs:53-60]() | `.antigravity-plugin/plugin.json` [.antigravity-plugin/plugin.json:1-27]() |

**Sources:**
- [.hermes-plugin/__init__.py:1-127]()
- [.pi/extensions/superpowers.ts:1-116]()
- [tests/pi/test-pi-extension.mjs:1-154]()
- [.antigravity-plugin/plugin.json:1-27]()

---

# Page: Devin, Kimi, Muse, and Other Harnesses

# Devin, Kimi, Muse, and Other Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devin-plugin/plugin.json](.devin-plugin/plugin.json)
- [.hermes-plugin/plugin.yaml](.hermes-plugin/plugin.yaml)
- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [.muse-plugin/marketplace.json](.muse-plugin/marketplace.json)
- [.muse-plugin/plugin.json](.muse-plugin/plugin.json)
- [docs/README.kimi.md](docs/README.kimi.md)
- [tests/kimi/run-tests.sh](tests/kimi/run-tests.sh)
- [tests/kimi/test-plugin-manifest.sh](tests/kimi/test-plugin-manifest.sh)

</details>



This page documents the integration, configuration manifests, and architectural design for newer AI harnesses supported in the Superpowers ecosystem, including Devin CLI, Kimi Code, Muse, Qwen Code, GitHub Copilot CLI, Grok Build CLI, and Factory Droid. These platforms leverage the shared Superpowers core skills library while adapting to specific harness-native plugin systems, manifests, and tool translation layers.

## Devin CLI Integration

The Devin CLI integration is designed for zero-runtime overhead, relying on native discovery mechanisms provided by the Devin environment.

### Plugin Manifest and Discovery
Devin CLI loads the plugin configuration via `.devin-plugin/plugin.json` `[.devin-plugin/plugin.json:1-22]`. The manifest defines core package metadata such as `name` (`superpowers`), `version`, `description`, `author`, `homepage`, `repository`, `license`, and `keywords` `[.devin-plugin/plugin.json:1-22]`. Unlike harnesses that require explicit path mapping or wrapper hooks, Devin automatically discovers co-located skills from the repository structure `[.devin-plugin/plugin.json:1-22]`, `[.devin-plugin/plugin.json:21]`.

### Natural Language to Code Entity Space: Devin Harness Architecture
The diagram below maps user intents in natural language space to concrete files and plugin structures in code entity space for Devin CLI.

**Devin Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""User Intent: Run Planning Workflow""]
    end

    subgraph "Code Entity Space"
        DevinManifest[".devin-plugin/plugin.json"]
        DevinEngine["Devin CLI Runtime"]
        SharedSkills["skills/brainstorming/SKILL.md"]
    end

    UserReq --> DevinEngine
    DevinEngine -- "Reads Metadata" --> DevinManifest
    DevinEngine -- "Auto-discovers" --> SharedSkills
```
Sources: `[.devin-plugin/plugin.json:1-22]()`

---

## Kimi Code Integration

Kimi Code integrates via a structured plugin manifest at `.kimi-plugin/plugin.json` `[docs/README.kimi.md:33-33]` and supports installation through Kimi's plugin marketplace or direct repository references `[docs/README.kimi.md:5-27]`.

### Plugin Manifest and Tool Mapping
The Kimi manifest configures three main behaviors `[.kimi-plugin/plugin.json:1-38]`, `[docs/README.kimi.md:35-39]`:
1. **Skills Path**: Points directly to `./skills/` `[.kimi-plugin/plugin.json:21-21]`.
2. **Session Start**: Triggers the `using-superpowers` meta-skill automatically via `sessionStart.skill` `[.kimi-plugin/plugin.json:22-24]`.
3. **Skill Instructions**: Defines `skillInstructions` which map abstract Superpowers requirements to concrete Kimi Code tools `[.kimi-plugin/plugin.json:25-25]`.

| Superpowers Abstract Requirement | Kimi Code Tool Mapping |
| :--- | :--- |
| `Ask the user` / clarifying questions | `AskUserQuestion` (with 2-4 concrete options) `[.kimi-plugin/plugin.json:25-25]` |
| `TodoWrite` | `TodoList` `[.kimi-plugin/plugin.json:25-25]` |
| `Task tool` / dispatch subagent | `Agent` (with `subagent_type` like `"coder"`, `"explore"`, `"plan"`) `[.kimi-plugin/plugin.json:25-25]` |
| `Invoke a skill` | Kimi Code native `Skill` tool `[.kimi-plugin/plugin.json:25-25]` |
| Read / Write / Edit files | `Read`, `Write`, `Edit` `[.kimi-plugin/plugin.json:25-25]` |
| Shell execution | `Bash` `[.kimi-plugin/plugin.json:25-25]` |
| Search / Glob / Fetch / Web | `Grep`, `Glob`, `FetchURL`, `WebSearch` `[.kimi-plugin/plugin.json:25-25]` |

Sources: `[.kimi-plugin/plugin.json:21-25]()`, `[docs/README.kimi.md:45-56]()`

### Natural Language to Code Entity Space: Kimi Tool Translation
The following diagram illustrates how Kimi Code translates abstract skill instructions into runtime tool API calls.

**Kimi Code Translation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SkillPrompt[""Skill Instruction: Create a todo and ask user""]
    end

    subgraph "Code Entity Space"
        KimiManifest[".kimi-plugin/plugin.json"]
        InstructionField["skillInstructions"]
        AskTool["AskUserQuestion()"]
        TodoTool["TodoList()"]
        AgentTool["Agent(subagent_type: \"coder\")"]
    end

    SkillPrompt --> KimiManifest
    KimiManifest --> InstructionField
    InstructionField -- "Maps to API" --> AskTool
    InstructionField -- "Maps to API" --> TodoTool
    InstructionField -- "Maps to API" --> AgentTool
```
Sources: `[.kimi-plugin/plugin.json:25-25]()`, `[docs/README.kimi.md:45-56]()`

---

## Muse Integration

Muse integration relies on a plugin manifest and a marketplace manifest for discovery and registration.

### Plugin Manifest (`.muse-plugin/plugin.json`)
The Muse plugin manifest defines capability bindings and session hooks `[.muse-plugin/plugin.json:1-89]`:
* **Compat Settings**: Specifies `source: "native"` and `manifestDir: ".muse-plugin"` `[.muse-plugin/plugin.json:7-10]`.
* **Capabilities**: Enumerates all core skills (e.g., `brainstorming`, `subagent-driven-development`, `test-driven-development`) with their exact paths pointing to `skills/*/SKILL.md` `[.muse-plugin/plugin.json:11-72]`.
* **Hooks**: Registers a `session-start` hook executing `bash hooks/session-start` on the `SessionStart` event with a 5000ms timeout `[.muse-plugin/plugin.json:75-85]`.

### Marketplace Manifest (`.muse-plugin/marketplace.json`)
The marketplace descriptor establishes the development marketplace for Muse `[.muse-plugin/marketplace.json:1-20]`:
* Contains owner details, marketplace `name` (`superpowers-dev`), and description `[.muse-plugin/marketplace.json:1-7]`.
* Defines the `plugins` array referencing the local `superpowers` plugin source (`./`) and version `7.0.2` `[.muse-plugin/marketplace.json:8-19]`.

Sources: `[.muse-plugin/plugin.json:1-89]()`, `[.muse-plugin/marketplace.json:1-20]()`

---

## Other Harnesses

### Qwen Code
Qwen Code integrates by adopting the shared `skills/` library. It loads prompt guidance and skill definitions natively using standard structured instruction blocks.

### GitHub Copilot CLI
GitHub Copilot CLI support includes tailored backgrounding execution rules designed for Windows and Unix environments to prevent hanging subprocesses during long-running tasks.

### Grok Build CLI
Grok Build CLI connects through its native extension loader, mapping the repository's `skills/` directory into the agent's context window at session start.

### Factory Droid
Factory Droid utilizes the core skill definitions from the repository to execute automated agentic workflows within factory-managed pipelines.

---

## Maintenance and Version Synchronization

All harness manifests are maintained in sync with the root package configuration via automated version check scripts and synchronization utilities.

### Validation Scripts
The test suite validates manifest integrity across harnesses. For example, `tests/kimi/test-plugin-manifest.sh` verifies that `.kimi-plugin/plugin.json` contains valid JSON, required tool tokens (`AskUserQuestion`, `TodoList`, `Agent`, `Skill`), correct version synchronization against `.version-bump.json`, and no unsupported runtime fields `[tests/kimi/test-plugin-manifest.sh:8-84]`.

Sources: `[.kimi-plugin/plugin.json:1-38]()`, `[tests/kimi/test-plugin-manifest.sh:8-84]()`

---

# Page: Development Workflows

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This wiki page provides a comprehensive guide to the structured development process enforced by Superpowers. It outlines the end-to-end pipeline from initial brainstorming and design to isolated worktree execution, subagent-driven or native task execution, review loops, and final branch completion. 

Superpowers replaces ad-hoc coding agent interactions with a rigorous methodology based on composable skills [README.md:3-5](). Rather than diving straight into code, agents step back, clarify intent, produce tested implementation plans, and execute them under strict quality controls [README.md:33-46]().

For deep dives into each phase, refer to the child pages linked below:
- [Complete Workflow Pipeline](#6.1) — Overview of the pipeline: brainstorming → writing-plans → subagent-driven or native execution → review → finishing
- [Brainstorming and Design](#6.2) — Detail the brainstorming skill's spike/bounded/architectural classification, HARD-GATE, spec review loop, and design documentation
- [Visual Brainstorming Companion](#6.3) — Explain the browser-based visual companion, events-file architecture, and non-blocking interaction model from the agent's perspective
- [Using Git Worktrees](#6.4) — Document the worktree isolation requirement, directory selection policy, safety verification, and clean baseline setup
- [Writing Implementation Plans](#6.5) — Explain the writing-plans skill, file structure mapping, task right-sizing, Review Focus section, and plan review loops
- [Subagent-Driven Development](#6.6) — Comprehensive documentation of the SDD workflow: plan-scoped workspace, ledger, dispatching, rulings, task-scoped review, fix loop, model selection, status protocol
- [Native Execution with executing-plans](#6.7) — Document the executing-plans skill: sequential inline task execution, task-start/task-done scripts, ledger, and whole-branch final review
- [Code Review Process](#6.8) — Explain requesting-code-review and receiving-code-review: spec compliance vs code quality, reviewer prompt, BASE_SHA/HEAD_SHA protocol
- [Finishing Development Branches](#6.9) — Document the finishing-a-development-branch skill: test verification, safe worktree removal, integration options, cleanup

Sources: [README.md:3-5](), [README.md:33-46]()

---

## 6.1 Complete Workflow Pipeline

The Superpowers development pipeline guides software construction through sequential, gated phases. Each phase ensures that ambiguity is eliminated before code is written, and that execution follows precise, testable increments [README.md:36-46](). 

The pipeline transitions from natural language requirements through design and planning into autonomous or native execution, concluding with comprehensive code review and branch integration. For detailed coverage of the pipeline stages, see [Complete Workflow Pipeline](#6.1).

**Workflow Pipeline: Skill Sequence**

```mermaid
flowchart TD
    Start["User describes task"] --> MetaSkill["using-superpowers\nskills/using-superpowers/SKILL.md"]
    MetaSkill --> Brainstorm["brainstorming\nskills/brainstorming/SKILL.md"]
    Brainstorm --> HumanDesign["⬡ Human approves design\n(HARD-GATE)"]
    HumanDesign --> Worktree["using-git-worktrees\nskills/using-git-worktrees/SKILL.md"]
    Worktree --> Plan["writing-plans\nskills/writing-plans/SKILL.md"]
    Plan --> HumanPlan["⬡ Human approves plan\n(Execution choice)"]
    HumanPlan --> ExecChoice{"Execution mode?"}
    ExecChoice -->|"Subagent-Driven"| SDD["subagent-driven-development\nskills/subagent-driven-development/SKILL.md"]
    ExecChoice -->|"Native Execution"| EP["executing-plans\nskills/executing-plans/SKILL.md"]
    SDD --> TaskReview["Task-scoped Review\nskills/subagent-driven-development/prompts/task-reviewer-prompt.md"]
    EP --> TaskExecution["Sequential Task Execution\nskills/executing-plans/SKILL.md"]
    TaskReview --> MoreTasks{"More tasks remain?"}
    TaskExecution --> MoreTasks
    MoreTasks -->|"yes"| SDD
    MoreTasks -->|"no"| FinalReview["Final Code Review\nskills/requesting-code-review/SKILL.md"]
    FinalReview --> Finish["finishing-a-development-branch\nskills/finishing-a-development-branch/SKILL.md"]
    Finish --> End["Branch finalized"]
```

Sources: [README.md:36-46](), [skills/brainstorming/SKILL.md:26-36](), [skills/subagent-driven-development/SKILL.md:1-20](), [skills/executing-plans/SKILL.md:1-15]()

---

## 6.2 Brainstorming and Design

Before any creative work, building of components, or feature design begins, the `brainstorming` skill activates to uncover user intent and establish a precise specification [skills/brainstorming/SKILL.md:1-4](). It classifies the work into spikes, bounded tasks, or architectural changes, and enforces a strict `<HARD-GATE>` preventing implementation until design docs are signed off [skills/brainstorming/SKILL.md:26-36]().

For comprehensive details on classification paths, design sections, and the spec review loop, see [Brainstorming and Design](#6.2).

Sources: [skills/brainstorming/SKILL.md:1-36]()

---

## 6.3 Visual Brainstorming Companion

For tasks involving UI mockups, layout structures, architectural diagrams, or visual comparisons, Superpowers provides a browser-based visual companion [skills/brainstorming/visual-companion.md:1-16](). The server watches a session directory for HTML content fragments, serving them to a secure, key-authenticated browser session while feeding user interactions back via an events JSONL file [skills/brainstorming/visual-companion.md:27-55]().

For information on server startup, non-blocking background execution across harnesses, and event integration, see [Visual Brainstorming Companion](#6.3).

**Visual Companion Architecture: Natural Language to Code Entities**

```mermaid
flowchart TD
    UserReq["Visual UI Mockup Requirement"] --> Launcher["start-server.sh\nskills/brainstorming/scripts/start-server.sh"]
    Launcher --> ServerCore["Node HTTP/WS Server\nskills/brainstorming/server/server.js"]
    ServerCore --> ScreenDir["Screen Content Fragment\n.superpowers/brainstorm/content/"]
    ScreenDir --> Browser["Browser Session\nhttp://localhost:port/?key=token"]
    Browser --> Events["Events JSONL Feedback Loop\n.superpowers/brainstorm/state/events"]
    Events --> AgentTurn["Agent Reads Events Next Turn"]
```

Sources: [skills/brainstorming/visual-companion.md:27-56](), [skills/brainstorming/SKILL.md:1-10]()

---

## 6.4 Using Git Worktrees

To prevent polluting the main repository baseline and to guarantee a clean test environment, development occurs within isolated git worktrees [skills/writing-plans/SKILL.md:14](). The `using-git-worktrees` skill handles directory selection, safety verification, and baseline setup before any implementation plans are written or executed.

For details on worktree isolation requirements, safety checks, and cleanup procedures, see [Using Git Worktrees](#6.4).

Sources: [skills/writing-plans/SKILL.md:14]()

---

## 6.5 Writing Implementation Plans

Once design approval is secured, the `writing-plans` skill translates specifications into granular, bite-sized tasks saved under `docs/superpowers/plans/` [skills/writing-plans/SKILL.md:16](). Plans emphasize true Red-Green-Refactor TDD, exact file paths, explicit function interfaces, and a dedicated Review Focus section for edge cases [skills/writing-plans/SKILL.md:10-88]().

For details on plan headers, file structure mapping, and task right-sizing, see [Writing Implementation Plans](#6.5).

Sources: [skills/writing-plans/SKILL.md:10-88]()

---

## 6.6 Subagent-Driven Development

Subagent-Driven Development (SDD) is the primary execution workflow, dispatching fresh implementer subagents for each task in the plan [README.md:44-46](). Each task goes through plan-scoped workspaces, structured ledgers, task-scoped reviews, fix loops, and model tier selection.

For detailed breakdowns of helper scripts, workspaces, prompt templates, and the status contract, see [Subagent-Driven Development](#6.6).

Sources: [README.md:44-46]()

---

## 6.7 Native Execution with executing-plans

When subagent overhead is unnecessary or unsupported by the current AI harness, the `executing-plans` skill provides native, sequential inline task execution [skills/executing-plans/SKILL.md:8-10](). It maintains progress through plan checkboxes and task scripts, concluding with a whole-branch final review [skills/executing-plans/SKILL.md:74-88]().

For complete documentation on sequential inline execution and ledger tracking, see [Native Execution with executing-plans](#6.7).

Sources: [skills/executing-plans/SKILL.md:1-88]()

---

## 6.8 Code Review Process

Superpowers enforces rigorous quality control through requesting and receiving code reviews. Reviews evaluate both spec compliance and code quality, utilizing specialized reviewer prompts and `BASE_SHA`/`HEAD_SHA` diff protocols.

For instructions on reviewer prompts, finding classification, and adjudication protocols, see [Code Review Process](#6.8).

Sources: [README.md:44-46]()

---

## 6.9 Finishing Development Branches

The `finishing-a-development-branch` skill concludes the development workflow. It verifies test suites across the final branch state, safely removes git worktrees, and handles merging, pull request creation, or branch cleanup.

For step-by-step guidance on verification and integration options, see [Finishing Development Branches](#6.9).

Sources: [README.md:44-46]()

---

# Page: Complete Workflow Pipeline

# Complete Workflow Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md](docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md)
- [skills/brainstorming/SKILL.md](skills/brainstorming/SKILL.md)
- [skills/subagent-driven-development/SKILL.md](skills/subagent-driven-development/SKILL.md)
- [skills/subagent-driven-development/implementer-prompt.md](skills/subagent-driven-development/implementer-prompt.md)
- [skills/subagent-driven-development/re-review-prompt.md](skills/subagent-driven-development/re-review-prompt.md)
- [skills/subagent-driven-development/task-reviewer-prompt.md](skills/subagent-driven-development/task-reviewer-prompt.md)
- [skills/writing-plans/SKILL.md](skills/writing-plans/SKILL.md)

</details>



This document provides a comprehensive overview and technical specification of the multi-phase development workflow enforced by Superpowers: **brainstorming → writing-plans → subagent-driven or native execution → review → finishing`. Each phase contains mandatory checkpoints, review loops, and hard gates designed to prevent premature implementation and maintain rigorous technical standards across all supported platforms.

Sources: [skills/subagent-driven-development/SKILL.md:1-18](), [skills/brainstorming/SKILL.md:1-33]()

## Workflow Overview

The Superpowers development lifecycle is structured to minimize ambiguity and ensure that agents operate with clear specs, bounded tasks, and strict verification protocols before touching production code.

| Phase | Skill | Primary Input | Output | Validation Gate |
|-------|-------|-------|--------|------|
| **Design** | `brainstorming` | User intent / raw idea | `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md` | **HARD-GATE**: Zero implementation permitted until design sections are approved [skills/brainstorming/SKILL.md:26-36]() |
| **Planning** | `writing-plans` | Approved design spec | `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md` | **Scope & Structure Check**: File mapping and task right-sizing [skills/writing-plans/SKILL.md:19-41]() |
| **Execution** | `subagent-driven-development` or `executing-plans` | Implementation plan | Tested code in isolated worktree | **TDD Evidence & Ledger Tracking** [skills/subagent-driven-development/SKILL.md:100-112]() |
| **Review** | Task reviewer / branch reviewer | Git diff (`BASE_SHA` to `HEAD_SHA`) | Evaluation report (Critical/Important/Minor) | **Two-Stage Review**: Spec compliance and code quality [skills/subagent-driven-development/task-reviewer-prompt.md:4-8]() |
| **Finishing** | `finishing-a-development-branch` | Completed branch | Merged/cleaned workspace | **Test Suite & Worktree Cleanup** [skills/subagent-driven-development/SKILL.md:79-81]() |

Sources: [skills/brainstorming/SKILL.md:26-36](), [skills/writing-plans/SKILL.md:19-41](), [skills/subagent-driven-development/SKILL.md:79-112](), [skills/subagent-driven-development/task-reviewer-prompt.md:4-8]()

## Pipeline Architecture Diagram

The following diagram bridges Natural Language user requests to specific Code Entities within the Superpowers repository, illustrating how abstract prompts translate into structured execution flows.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserIntent[""User says: Build feature X""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space: Pipeline Execution"]
        BrainstormSkill[""skill: brainstorming (skills/brainstorming/SKILL.md)""]
        VisualServer[""server: start-server.sh""]
        SpecDoc[""file: docs/superpowers/specs/*.md""]
        PlanSkill[""skill: writing-plans (skills/writing-plans/SKILL.md)""]
        PlanDoc[""file: docs/superpowers/plans/*.md""]
        WorktreeSkill[""skill: using-git-worktrees""]
        SDDSkill[""skill: subagent-driven-development (skills/subagent-driven-development/SKILL.md)""]
        ImplementerPrompt[""template: implementer-prompt.md""]
        TaskReviewerPrompt[""template: task-reviewer-prompt.md""]
    end

    UserIntent --> BrainstormSkill
    BrainstormSkill -->|"Visual Mockups"| VisualServer
    BrainstormSkill -->|"Approved Spec"| SpecDoc
    SpecDoc --> PlanSkill
    PlanSkill -->|"Generated Plan"| PlanDoc
    PlanDoc --> WorktreeSkill
    WorktreeSkill --> SDDSkill
    SDDSkill --> ImplementerPrompt
    ImplementerPrompt --> TaskReviewerPrompt

    style BrainstormSkill stroke-width:4px
    style PlanSkill stroke-width:4px
    style SDDSkill stroke-width:4px
```

Sources: [skills/brainstorming/SKILL.md:1-4](), [skills/writing-plans/SKILL.md:1-16](), [skills/subagent-driven-development/SKILL.md:1-12](), [skills/subagent-driven-development/implementer-prompt.md:1-10](), [skills/subagent-driven-development/task-reviewer-prompt.md:1-15]()

---

## Phase 1: Design (`brainstorming` skill)

The `brainstorming` phase transforms conversational ideas into rigorous, formal design specifications. Before any code is written, the agent stops, clarifies requirements, and structures the design [skills/brainstorming/SKILL.md:17-36]().

### Look Before You Ask & First Message
When given context or an existing project, the agent reads relevant code and docs before asking questions [skills/brainstorming/SKILL.md:42-51](). It lays out approaches, sizes the work, writes the design doc, and secures approval before invoking `writing-plans` [skills/brainstorming/SKILL.md:26-36]().

Sources: [skills/brainstorming/SKILL.md:17-51]()

---

## Phase 2: Planning (`writing-plans` skill)

Once a specification is signed off, the `writing-plans` skill organizes the work into discrete, atomic execution units. Plans are explicitly tailored for an engineer or subagent with zero prior project context [skills/writing-plans/SKILL.md:10-18]().

### Key Plan Requirements
- **File Structure Mapping**: Establishes all target files, responsibilities, and design boundaries before task breakdown [skills/writing-plans/SKILL.md:23-33]().
- **Task Right-Sizing**: Folds setup and configuration into tasks whose deliverables need them, ensuring each task ends with an independently testable deliverable [skills/writing-plans/SKILL.md:34-41]().
- **Plan Document Header**: Mandates a strict header containing goal, architecture, tech stack, spec path, global constraints, and review focus [skills/writing-plans/SKILL.md:52-90]().

Sources: [skills/writing-plans/SKILL.md:10-90]()

---

## Phase 3: Execution (Subagent-Driven Development)

Once planning is complete, execution proceeds via Subagent-Driven Development (SDD) or inline execution [skills/subagent-driven-development/SKILL.md:35-51](). SDD isolates state, tracks ledgers, and dispatches specialized subagents.

### SDD Execution Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Execution Handoff"]
        PlanExecution[""User requests plan execution""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space: SDD Dispatch & Review"]
        WorkspaceScript[""script: sdd-workspace (skills/subagent-driven-development/SKILL.md)""]
        WorkspaceDir[""dir: .superpowers/sdd/""]
        ImplSubagent[""subagent: implementer-prompt.md""]
        ReviewSubagent[""subagent: task-reviewer-prompt.md""]
        ReReviewSubagent[""subagent: re-review-prompt.md""]
        LedgerLog[""file: progress.md (Ledger)""]
    end

    PlanExecution --> WorkspaceScript
    WorkspaceScript --> WorkspaceDir
    WorkspaceDir --> LedgerLog
    LedgerLog --> ImplSubagent
    ImplSubagent --> ReviewSubagent
    ReviewSubagent -->|"Findings Found"| ReReviewSubagent
    ReReviewSubagent -->|"Approved"| LedgerLog

    style WorkspaceScript stroke-width:4px
    style ImplSubagent stroke-width:4px
    style ReviewSubagent stroke-width:4px
```

Sources: [skills/subagent-driven-development/SKILL.md:100-118](), [skills/subagent-driven-development/task-reviewer-prompt.md:10-20](), [skills/subagent-driven-development/re-review-prompt.md:10-20]()

### Subagent-Driven Development (SDD) Mechanics
- **Plan-Scoped Workspace**: At skill start, the controller executes `bash scripts/sdd-workspace PLAN_FILE` to obtain a dedicated git-ignored directory under `.superpowers/sdd/` containing ledgers, briefs, reports, and review packages [skills/subagent-driven-development/SKILL.md:113-118]().
- **Continuous Execution & Rulings**: The controller executes tasks sequentially without pausing for human check-ins [skills/subagent-driven-development/SKILL.md:17-18](). Ambiguities are settled via recorded rulings rather than halting the session [skills/subagent-driven-development/SKILL.md:19-25]().
- **Implementer Dispatch**: Fresh implementer subagents receive precise context via `implementer-prompt.md`, build features following TDD, commit work, and generate reports [skills/subagent-driven-development/SKILL.md:67-70](), [skills/subagent-driven-development/implementer-prompt.md:1-147]().
- **Task Reviewer Dispatch**: Task reviews are scoped to the task diff via `task-reviewer-prompt.md`, providing dual verdicts (spec compliance and code quality) with file:line evidence [skills/subagent-driven-development/SKILL.md:71-74](), [skills/subagent-driven-development/task-reviewer-prompt.md:1-143]().
- **Fix Loop & Re-Review**: If issues are found, the implementer addresses them, and a scoped re-review runs via `re-review-prompt.md` [skills/subagent-driven-development/SKILL.md:71-74](), [skills/subagent-driven-development/re-review-prompt.md:1-101]().

Sources: [skills/subagent-driven-development/SKILL.md:17-118](), [skills/subagent-driven-development/implementer-prompt.md:1-147](), [skills/subagent-driven-development/task-reviewer-prompt.md:1-143](), [skills/subagent-driven-development/re-review-prompt.md:1-101]()

---

## Phase 4 & 5: Review and Finishing

The pipeline concludes with final broad branch reviews and branch finalization.

### Review Protocol & Branch Finalization
- **Final Whole-Branch Review**: After all tasks complete, a broad final review evaluates the entire branch against architectural constraints and review focus items [skills/subagent-driven-development/SKILL.md:79-80]().
- **Branch Finishing**: The branch is finalized using branch finishing protocols, which run final test suites, clean up temporary worktrees, and handle merging [skills/subagent-driven-development/SKILL.md:81-81]().

Sources: [skills/subagent-driven-development/SKILL.md:79-81]()

---

# Page: Brainstorming and Design

# Brainstorming and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brainstorming/SKILL.md](skills/brainstorming/SKILL.md)
- [skills/writing-plans/SKILL.md](skills/writing-plans/SKILL.md)

</details>



## Purpose and Scope

The brainstorming phase is the mandatory first stage of any development workflow in Superpowers. It enforces a design-before-implementation discipline by requiring user approval of a design specification or intent before any code is written, scaffolding is created, or implementation skills are invoked. 

The ceremony scales to the task: requests are classified into three distinct paths (**Spike**, **Bounded**, or **Architectural**) to ensure that small changes skip unnecessary documentation rituals while maintaining a strict approval gate.

Sources: [skills/brainstorming/SKILL.md:1-41]()

---

## The HARD-GATE Constraint

The `brainstorming` skill implements a hard gate that blocks all implementation activity until approval:

```markdown
<HARD-GATE>
Before taking any implementation action, including invoking an
implementation skill, writing product code, scaffolding, installing
product dependencies, or creating an external project, complete the
selected path's prerequisites:

- Spike: the human partner approves the question and probe.
- Bounded: the human partner approves the short in-chat design.
- Architectural: the human partner reviews and approves the written spec,
  then reviews the written implementation plan and selects its execution
  method. Conversational design approval only permits writing the spec;
  written-spec approval only permits invoking writing-plans.

A reply approves the stage actually presented. Approval of an idea or
feature scope does not approve artifacts that do not exist yet. Resume
at the earliest incomplete stage; do not turn one approval into permission
to skip the rest of the selected path. Read-only project exploration is
allowed while those prerequisites remain incomplete.
</HARD-GATE>
```

This gate prevents the following actions until approval:
- Invoking implementation skills (e.g., `writing-plans`). [skills/brainstorming/SKILL.md:26-32]()
- Writing any product code, scaffolding, installing product dependencies, or creating an external project. [skills/brainstorming/SKILL.md:26-33]()

Sources: [skills/brainstorming/SKILL.md:26-41]()

---

## Three-Path Classification

Before starting work, the agent must classify the request. The "ratchet" is one-way: hidden complexity discovered mid-task upgrades the path, but nothing downgrades.

| Path | Criteria | Process | Output |
| :--- | :--- | :--- | :--- |
| **Spike** | Feasibility questions ("can we...", "is it possible...", "quick and dirty is fine") whose output is an answer, not code you keep. [skills/brainstorming/SKILL.md:38-40]() | Present the question and what you'll try in 2-3 sentences, get a nod, then find out as cheaply as correctness allows. [skills/brainstorming/SKILL.md:38-41]() | Recommendation; anything built stays labeled throwaway. [skills/brainstorming/SKILL.md:38-40]() |
| **Bounded** | A well-scoped change to code that already exists in this repo: a new flag, a small endpoint, a one-file fix. [skills/brainstorming/SKILL.md:42-50]() | Ask clarifying questions, present a short design IN CHAT (a few sentences to a few short paragraphs), and STOP. [skills/brainstorming/SKILL.md:72-76]() | In-chat design; no spec file, no implementation plan document. [skills/brainstorming/SKILL.md:73-77]() |
| **Architectural** | New projects, new subsystems, changes that restructure how components fit together or alter interfaces others depend on. [skills/brainstorming/SKILL.md:26-36]() | Follow the full process: questions, approaches, sectioned design, written spec, then the `writing-plans` skill. [skills/brainstorming/SKILL.md:26-33]() | Written spec, then implementation plan. [skills/brainstorming/SKILL.md:32-33]() |

Sources: [skills/brainstorming/SKILL.md:26-97]()

---

## Process State Machine

The following diagram illustrates the internal logic and transitions within the `brainstorming` skill across the three paths, mapping out the transition from natural language intent to concrete execution paths.

```mermaid
stateDiagram-v2
    [*] --> Classify
    Classify --> SpikePath : "Spike"
    Classify --> BoundedPath : "Bounded"
    Classify --> ArchPath : "Architectural"

    state "SpikePath" as SpikePath {
        s1: "Explore project context"
        s2: "Present question + probe plan"
        s3: "Get approval"
        s4: "Investigate"
        s5: "Report findings"
        s1 --> s2
        s2 --> s3
        s3 --> s4
        s4 --> s5
    }

    state "BoundedPath" as BoundedPath {
        b1: "Explore project context"
        b2: "Ask clarifying questions"
        b3: "Present short design in chat"
        b4: "Get approval (STOP and wait)"
        b5: "Implement"
        b1 --> b2
        b2 --> b3
        b3 --> b4
        b4 --> b5
    }

    state "ArchPath" as ArchPath {
        a1: "Explore project context"
        a2: "Propose 2-3 approaches"
        a3: "Present design sections"
        a4: "Write spec document"
        a5: "Spec self-review"
        a6: "User reviews spec"
        a1 --> a2
        a2 --> a3
        a3 --> a4
        a4 --> a5
        a5 --> a6
    }

    SpikePath --> [*] : "Recommendation reported"
    BoundedPath --> Implement : "Approved"
    ArchPath --> WritingPlans : "Approved"

    Implement : "Normal development workflow (TDD applies)"
    WritingPlans : "Invoke writing-plans skill"
```

Sources: [skills/brainstorming/SKILL.md:42-97]()

---

## Spec Review and Verification

For **Architectural** tasks, the system provides verification layers for the design specification.

### Spec Self-Review (Inline)
The agent performs a "fresh eyes" check before presenting the final spec:
1. **Spec coverage**: Can every requirement be traced to a design section? [skills/writing-plans/SKILL.md:140-145]()
2. **Placeholder scan**: Search for "TBD", "TODO", or vague requirements. [skills/writing-plans/SKILL.md:157-159]()
3. **Type consistency**: Ensure method signatures and property names match across sections. [skills/writing-plans/SKILL.md:102-106]()

Sources: [skills/writing-plans/SKILL.md:140-159]()

---

## Transition to Implementation Planning

Once the design is approved, the workflow transitions to the `writing-plans` skill.

### Implementation Data Flow

This diagram bridges conceptual design approval to the technical execution code entities within the repository.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserApproval["User Approval (Yes/Nod)"]
        SpecDoc["docs/superpowers/specs/YYYY-MM-DD-<feature-name>.md"]
    end

    subgraph "CodeEntitySpace"
        BrainstormSkill["skills/brainstorming/SKILL.md"]
        WritingPlansSkill["skills/writing-plans/SKILL.md"]
        PlanDoc["docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md"]
        SDD_Skill["skills/subagent-driven-development/SKILL.md"]
    end

    UserApproval -->|Triggers| BrainstormSkill
    BrainstormSkill -->|Path: Architectural| SpecDoc
    SpecDoc -->|Approval| WritingPlansSkill
    WritingPlansSkill -->|Generates| PlanDoc
    PlanDoc -->|Implemented by| SDD_Skill
```

Sources: [skills/brainstorming/SKILL.md:26-36](), [skills/writing-plans/SKILL.md:1-18]()

### Key Differences in Planning
While Brainstorming focuses on *intent*, `writing-plans` focuses on *execution*:
- **Bite-Sized Tasks**: A task is the smallest unit that carries its own test cycle and is worth a fresh reviewer's gate. Each step is one action with a checkable result. [skills/writing-plans/SKILL.md:34-41](), [skills/writing-plans/SKILL.md:43-51]()
- **Spec Pointers**: Plans carry a `Spec:` pointer to the original design document. This ensures that executors (like `subagent-driven-development`) can refer to the authoritative design for conflict resolution. [skills/writing-plans/SKILL.md:67-69]()
- **TDD Requirement**: Each task in a plan explicitly includes steps for Test-Driven Development (TDD), detailing how to write failing tests, run them, implement minimal code, and verify passing tests. [skills/writing-plans/SKILL.md:108-137]()

Sources: [skills/writing-plans/SKILL.md:1-159]()

---

# Page: Visual Brainstorming Companion

# Visual Brainstorming Companion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/scripts/server.cjs](skills/brainstorming/scripts/server.cjs)
- [skills/brainstorming/scripts/start-server.sh](skills/brainstorming/scripts/start-server.sh)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)
- [tests/brainstorm-server/server.test.js](tests/brainstorm-server/server.test.js)

</details>



## Purpose and Scope

The Visual Brainstorming Companion provides a browser-based interactive display for mockups, diagrams, and options during brainstorming sessions. It uses a non-blocking architecture where the browser acts purely as an interactive visualization layer, while the terminal remains the unblocked primary conversation channel. This document details the `.events` file architecture, server implementation (`skills/brainstorming/scripts/server.cjs`), non-blocking interaction model, and session lifecycle (`skills/brainstorming/scripts/start-server.sh`). For broader design workflows, see [Brainstorming and Design]().

Sources: [skills/brainstorming/visual-companion.md:1-25](), [skills/brainstorming/scripts/server.cjs:1-179](), [skills/brainstorming/scripts/start-server.sh:1-50]()

---

## Architecture Overview

The companion follows a watch-and-serve pattern: the AI agent writes HTML fragments to the session's screen directory (`screen_dir`), a local Node.js server (`skills/brainstorming/scripts/server.cjs`) detects changes, pushes a WebSocket reload signal to the browser, and user selections are appended to an `.events` file in `state_dir` that the agent inspects on subsequent conversation turns.

### System Data Flow

```mermaid
graph TB
    subgraph "Agent_Turn_Natural_Language_Space"
        Agent["AI Agent"]
        WriteHTML["Write HTML fragment to screen_dir"]
        EndTurn["End turn: Tell user to check browser"]
    end
    
    subgraph "Browser_Server_Layer_Code_Entity_Space"
        Server["skills/brainstorming/scripts/server.cjs"]
        Watcher["fs.watch() or chokidar"]
        Browser["User Browser"]
        HelperJS["helper.js"]
    end
    
    subgraph "User_Interaction"
        UserBrowser["User views in browser"]
        UserClick["Click data-choice elements"]
        UserTerminal["User responds in terminal"]
    end
    
    subgraph "Next_Turn_Natural_Language_Space"
        ReadEvents["Agent reads state_dir/.events"]
        ReadTerminal["Agent reads terminal message"]
        MergeFeedback["Merge browser events and terminal text"]
    end
    
    Agent --> WriteHTML
    WriteHTML --> EndTurn
    
    Server --> Watcher
    Watcher -.->|"Detects new .html"| Server
    Server -->|"Injects helper.js"| Browser
    Server -->|"WebSocket reload"| Browser
    
    EndTurn --> UserBrowser
    Browser --> UserBrowser
    UserBrowser --> UserClick
    UserClick -->|"WS JSON message"| Server
    Server -->|"Append JSON line"| EventsFile["state_dir/events"]
    UserBrowser --> UserTerminal
    
    UserTerminal --> ReadTerminal
    EventsFile --> ReadEvents
    ReadTerminal --> MergeFeedback
    ReadEvents --> MergeFeedback
```

**Key architectural principles:**
- **Non-blocking interaction model**: No background process output blocking, ensuring the terminal is always available for user input.
- **Terminal primacy**: The user talks to the agent in the terminal while using the browser as a visual reference.
- **`.events` stream**: User clicks are streamed as newline-delimited JSON objects into the events file, capturing the user's complete exploration path.

Sources: [skills/brainstorming/visual-companion.md:27-59](), [skills/brainstorming/scripts/server.cjs:1-150]()

---

## Core Components

### Server Foundation: `skills/brainstorming/scripts/server.cjs` and `start-server.sh`

The server handles HTTP requests, serves the current screen with helper scripts injected, and maintains WebSocket connections (via raw RFC 6455 framing implemented in `skills/brainstorming/scripts/server.cjs`) for real-time reload signals and event streaming.

```mermaid
graph LR
    subgraph "Server_Implementation_Code_Entity_Space"
        ExpressApp["http.createServer() in skills/brainstorming/scripts/server.cjs"]
        WSServer["WebSocket Protocol (decodeFrame/encodeFrame)"]
        FileWatcher["fs.watch(CONTENT_DIR)"]
    end
    
    subgraph "File_System_State"
        ScreenFile["content/*.html"]
        EventsFile["state/events"]
        InfoFile["state/server-info"]
    end
    
    ExpressApp -->|"Reads and serves"| ScreenFile
    WSServer -->|"On message: append JSON line"| EventsFile
    FileWatcher -->|"On change: broadcast reload"| WSServer
    ExpressApp -->|"Writes startup metadata"| InfoFile
```

Sources: [skills/brainstorming/scripts/server.cjs:1-82](), [skills/brainstorming/scripts/start-server.sh:1-137](), [tests/brainstorm-server/server.test.js:18-69]()

### Launcher Script: `skills/brainstorming/scripts/start-server.sh`

The `start-server.sh` script handles process isolation, session directory creation (`.superpowers/brainstorm/`), backgrounding vs foregrounding across platforms (such as Windows/MSYS2 workarounds and Codex CI detection), port/token persistence via environment files, and outputting the connection JSON with the complete URL containing `?key=` [skills/brainstorming/scripts/start-server.sh:1-216](), [skills/brainstorming/visual-companion.md:35-58]().

Sources: [skills/brainstorming/scripts/start-server.sh:1-216](), [skills/brainstorming/visual-companion.md:35-58]()

---

## The Events File Architecture

The events file records user interaction streams within the session state directory (`state/events`).

- **Format**: Newline-delimited JSON (JSONL), where each user interaction (e.g., clicking a choice) appends a new record containing event metadata, choice identifiers, and timestamps [skills/brainstorming/scripts/server.cjs:1-100]().
- **Lifecycle**: Cleared or reset whenever a new HTML file is detected in the content directory, preventing stale interactions from carrying over across brainstorming screens [skills/brainstorming/visual-companion.md:27-30]().
- **Consumption**: The agent inspects the state directory files on subsequent turns to understand user exploration patterns alongside terminal feedback [skills/brainstorming/visual-companion.md:106-119]().

Sources: [skills/brainstorming/visual-companion.md:27-59](), [skills/brainstorming/scripts/server.cjs:1-100]()

---

## Interaction Loop

The non-blocking interaction loop governs agent-user communication during visual brainstorming sessions:

```mermaid
graph TD
    subgraph "Step_1_Agent_Push"
        A1["Check server is alive via server-info"] --> A2["Write unique HTML file to content/"]
        A2 --> A3["End turn: Summarize screen & prompt terminal response"]
    end
    
    subgraph "Step_2_User_Exploration"
        B1["User views browser display"] --> B2["Optional: Click interactive choices"]
        B2 --> B3["Server appends to state/events"]
        B1 --> B4["User types feedback in terminal"]
    end
    
    subgraph "Step_3_Agent_Processing"
        C1["Next turn starts"] --> C2["Read state/events and terminal input"]
        C2 --> C3["Merge feedback and iterate or finalize"]
    end
    
    A3 --> B1
    B4 --> C1
    B3 --> C2
```

Sources: [skills/brainstorming/visual-companion.md:106-119](), [tests/brainstorm-server/server.test.js:1-60]()

---

# Page: Using Git Worktrees

# Using Git Worktrees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md](docs/superpowers/specs/2026-04-06-worktree-rototill-design.md)
- [skills/finishing-a-development-branch/SKILL.md](skills/finishing-a-development-branch/SKILL.md)
- [skills/using-git-worktrees/SKILL.md](skills/using-git-worktrees/SKILL.md)
- [tests/claude-code/test-worktree-path-policy.sh](tests/claude-code/test-worktree-path-policy.sh)

</details>



## Purpose and Scope

This document covers the `using-git-worktrees` skill defined in `skills/using-git-worktrees/SKILL.md`, which ensures feature development occurs in an isolated workspace [skills/using-git-worktrees/SKILL.md:1-15](). The system enforces a "Detect-and-Defer" strategy as specified in `docs/superpowers/specs/2026-04-06-worktree-rototill-design.md`: it prioritizes platform-native isolation tools (such as Claude Code's `EnterWorktree`), detects existing worktree environments via `git rev-parse`, and implements a manual `git worktree` fallback with strict safety verification [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md:1-7]().

This skill is a mandatory prerequisite for implementation workflows like `subagent-driven-development` and `executing-plans` to prevent pollution of the main project workspace [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md:1-7]().

Sources: [skills/using-git-worktrees/SKILL.md:1-15](), [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md:1-7]()

---

## Workspace Isolation Strategy

The core principle of `skills/using-git-worktrees/SKILL.md` is: **Detect existing isolation first, use native tools second, and fall back to git worktrees last.** It is designed to never "fight the harness" by creating nested worktrees where isolation already exists [skills/using-git-worktrees/SKILL.md:10-12]().

### Isolation Detection Flow
This diagram bridges the natural language isolation check process to the underlying git plumbing and porcelain commands executed within `skills/using-git-worktrees/SKILL.md`.

```mermaid
flowchart TD
    Start["Start: using-git-worktrees invoked"] --> CheckEnv["CheckEnv: git rev-parse --git-dir and --git-common-dir"]
    CheckEnv -->|"GIT_DIR != GIT_COMMON"| SubmoduleGuard["SubmoduleGuard: git rev-parse --show-superproject-working-tree"]
    CheckEnv -->|"GIT_DIR == GIT_COMMON"| AskConsent["Ask User for Consent"]
    
    SubmoduleGuard -->|"Path returned (Submodule)"| AskConsent
    SubmoduleGuard -->|"No path (Worktree)"| Setup["Project Setup: Step 2 Setup"]
    
    AskConsent -->|"Declined"| Setup
    AskConsent -->|"Accepted"| NativeTool["Check Native Tools: EnterWorktree/WorktreeCreate"]
    
    NativeTool -->|"Tool found"| UseNative["Invoke Native Harness Tool"]
    NativeTool -->|"No tool"| GitFallback["Git Worktree Fallback: Step 1b"]
    
    UseNative --> Setup
    GitFallback --> Setup
```
Sources: [skills/using-git-worktrees/SKILL.md:16-101]()

### Environment Detection Logic
Before creating any workspace, the skill verifies if it is already running in a linked worktree by comparing `GIT_DIR` and `GIT_COMMON` using git porcelain and plumbing commands [skills/using-git-worktrees/SKILL.md:20-24]().

| Condition | Meaning | Action |
|-----------|---------|--------|
| `GIT_DIR != GIT_COMMON` (No submodule) | Already in a linked worktree | Skip creation; Proceed to setup [skills/using-git-worktrees/SKILL.md:33-34]() |
| `GIT_DIR == GIT_COMMON` | Normal repository checkout | Ask user for consent to create worktree [skills/using-git-worktrees/SKILL.md:39-43]() |
| `git rev-parse --show-superproject` | Inside a git submodule | Treat as normal repo; Ask for consent [skills/using-git-worktrees/SKILL.md:28-31]() |

Sources: [skills/using-git-worktrees/SKILL.md:16-46](), [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md:57-83]()

---

## Directory Selection Algorithm (Git Fallback)

If no native tool is available and the user provides consent, `skills/using-git-worktrees/SKILL.md` follows a strict priority order for directory selection. Explicit user preference always overrides observed filesystem state.

### Priority Order for Manual Worktrees

| Priority | Location | Logic |
|----------|----------|-------|
| 1 | Declared Preference | User's specific instructions in the prompt or project files [skills/using-git-worktrees/SKILL.md:67]() |
| 2 | `.worktrees/` | Preferred project-local hidden directory [skills/using-git-worktrees/SKILL.md:71]() |
| 3 | `worktrees/` | Alternative project-local directory [skills/using-git-worktrees/SKILL.md:72]() |
| 4 | Default | `.worktrees/` at project root [skills/using-git-worktrees/SKILL.md:76]() |

Sources: [skills/using-git-worktrees/SKILL.md:63-77](), [tests/claude-code/test-worktree-path-policy.sh:50-53]()

---

## Safety Verification System

For project-local directories (`.worktrees/` or `worktrees/`), `skills/using-git-worktrees/SKILL.md` **must** verify the directory is gitignored via `git check-ignore` before creation to prevent committing worktree state to the repository [skills/using-git-worktrees/SKILL.md:78-81]().

### Verification Implementation
This diagram illustrates how directory safety and ignore verification map to git diagnostic commands and repository state adjustments in `skills/using-git-worktrees/SKILL.md`.

```mermaid
flowchart TD
    SelectDir["SelectDir: Target .worktrees/ or worktrees/"] --> RunIgnore["RunIgnore: git check-ignore -q .worktrees"]
    RunIgnore --> IsIgnored{"Is Exit Code 0?"}
    IsIgnored -->|"Yes"| Create["CreateWorktree: git worktree add ..."]
    IsIgnored -->|"No"| AddIgnore["AddPathToGitIgnore: Append to .gitignore"]
    AddIgnore --> Commit["CommitGitIgnore: git commit -m 'Ignore worktrees'"]
    Commit --> Create
```
Sources: [skills/using-git-worktrees/SKILL.md:78-89](), [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md:165-166]()

---

## Project Setup and Baseline Testing

Once the workspace is active, `skills/using-git-worktrees/SKILL.md` performs automated environment preparation and validation.

### Setup Auto-Detection
The skill inspects the filesystem to run appropriate package managers:
*   **Node.js:** `npm install` if `package.json` exists [skills/using-git-worktrees/SKILL.md:107-108]().
*   **Rust:** `cargo build` if `Cargo.toml` exists [skills/using-git-worktrees/SKILL.md:110-111]().
*   **Python:** `pip install -r requirements.txt` or `poetry install` [skills/using-git-worktrees/SKILL.md:113-115]().
*   **Go:** `go mod download` if `go.mod` exists [skills/using-git-worktrees/SKILL.md:117-118]().

Sources: [skills/using-git-worktrees/SKILL.md:102-119]()

### Baseline Validation
The skill runs the project's test suite (`npm test`, `cargo test`, `pytest`, `go test ./...`) to ensure the workspace starts in a clean state [skills/using-git-worktrees/SKILL.md:121-128]().

*   **If tests fail:** The agent reports the failures and asks the user whether to proceed or investigate [skills/using-git-worktrees/SKILL.md:130]().
*   **If tests pass:** The agent reports "Ready to implement" with the count of passing tests [skills/using-git-worktrees/SKILL.md:132-140]().

Sources: [skills/using-git-worktrees/SKILL.md:121-140](), [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md:167]()

---

## Integration and Cleanup

### Workflow Context
The `using-git-worktrees` skill is paired with `skills/finishing-a-development-branch/SKILL.md` for the end-of-life cycle of the workspace.

| Skill | Role | Cleanup Behavior |
|-------|------|------------------|
| `using-git-worktrees` | Creation | Detects `GIT_DIR` and creates if needed |
| `finishing-a-development-branch` | Disposal | Only cleans up worktrees inside `.worktrees/` or `worktrees/` [skills/finishing-a-development-branch/SKILL.md:169-175]() |

**Provenance-based cleanup:** `skills/finishing-a-development-branch/SKILL.md` will **not** remove worktrees created by the harness or external tools (anything outside the specific Superpowers-managed paths) [skills/finishing-a-development-branch/SKILL.md:200-201]().

### Worktree Disposal Flow

```mermaid
flowchart TD
    Finish["Skill: finishing-a-development-branch"] --> VerifyTests["Step 1: Verify Tests"]
    VerifyTests -->|"Pass"| DetectEnv["Step 2: Detect Environment"]
    DetectEnv --> PresentOptions["Step 4: Present Options"]
    PresentOptions -->|"Merge/Discard"| CleanupCheck["Step 6: Cleanup Workspace"]
    CleanupCheck --> PathCheck{"Is Path in .worktrees/ or worktrees/?"}
    PathCheck -->|"Yes"| Remove["git worktree remove"]
    PathCheck -->|"No"| Leave["Leave Workspace / Use Native Exit"]
```
Sources: [skills/finishing-a-development-branch/SKILL.md:14-175](), [docs/superpowers/specs/2026-04-06-worktree-rototill-design.md:47-50]()

### Error Handling: Sandbox Fallback
If `git worktree add` fails due to environment restrictions (e.g., a restricted container or sandbox permission error), the skill provides a **Sandbox Fallback**: it notifies the user of the denial and proceeds to work in the current directory instead of failing the task [skills/using-git-worktrees/SKILL.md:100]().

Sources: [skills/using-git-worktrees/SKILL.md:100]()

---

## Quick Reference Summary

| Situation | Action |
|-----------|--------|
| **Already in worktree** | Skip creation; use current path [skills/using-git-worktrees/SKILL.md:146](). |
| **Native tool available** | Use platform-specific tool (e.g. `EnterWorktree`, `WorktreeCreate`) [skills/using-git-worktrees/SKILL.md:148](). |
| **No native tool** | Use `git worktree add` into `.worktrees/` [skills/using-git-worktrees/SKILL.md:149](). |
| **Directory not ignored** | Add to `.gitignore` and commit first [skills/using-git-worktrees/SKILL.md:154](). |
| **Detached HEAD** | Proceed, but note that branch creation is needed at finish [skills/using-git-worktrees/SKILL.md:37](). |
| **Permission Error** | Fall back to working in the current directory [skills/using-git-worktrees/SKILL.md:155](). |

Sources: [skills/using-git-worktrees/SKILL.md:142-158]()

---

# Page: Writing Implementation Plans

# Writing Implementation Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brainstorming/SKILL.md](skills/brainstorming/SKILL.md)
- [skills/writing-plans/SKILL.md](skills/writing-plans/SKILL.md)

</details>



## Purpose and Scope

This page details the implementation and mechanics of the `writing-plans` skill (`[skills/writing-plans/SKILL.md:1-4]()`). It explains how design specifications are converted into rigorous, file-by-file execution plans featuring file structure mapping, task right-sizing, embedded test-driven development (TDD) steps, the Review Focus section, plan review loops, and execution handoffs.

Sources: `[skills/writing-plans/SKILL.md:1-4]()`, `[skills/writing-plans/SKILL.md:10-16]()`

---

## Role in the Workflow

The `writing-plans` skill is invoked after a design document (spec) has been created via brainstorming (`[skills/brainstorming/SKILL.md:48-49]()`) and a git worktree has been established (`[skills/writing-plans/SKILL.md:14-14]()`). It bridges high-level human intent and concrete execution entities by generating an unambiguous roadmap for developers or autonomous subagents (`[skills/writing-plans/SKILL.md:10-13]()`).

### Workflow Position

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
    B["brainstorming"]
  end

  subgraph CodeEntitySpace["CodeEntitySpace"]
    W["using-git-worktrees"]
    P["writing-plans"]
    S["subagent-driven-development"]
    E["executing-plans"]
  end

  B --> W
  W --> P
  P --> D["ExecutionChoice"]
  D -->|"Subagent-Driven"| S
  D -->|"InlineExecution"| E
```

Sources: `[skills/writing-plans/SKILL.md:10-16]()`, `[skills/brainstorming/SKILL.md:48-49]()`, `[skills/brainstorming/SKILL.md:103-103]()`

---

## Plan File Location and Naming

Plans are persisted to a standardized path within the repository:

```
docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md
```

User preferences or configuration overrides may adjust this location (`[skills/writing-plans/SKILL.md:19-19]()`). The planning process must execute within a clean worktree generated by `superpowers:using-git-worktrees` (`[skills/writing-plans/SKILL.md:14-16]()`).

Sources: `[skills/writing-plans/SKILL.md:14-19]()`

---

## Plan Document Header and Review Focus

Every implementation plan must begin with a structured header containing metadata, global constraints, and a dedicated `Review Focus` section (`[skills/writing-plans/SKILL.md:54-87]()`).

### Header Fields

| Field | Description |
|---|---|
| `Goal` | One sentence describing the deliverable (`[skills/writing-plans/SKILL.md:61-61]()`) |
| `Architecture` | Two to three sentences on the technical approach (`[skills/writing-plans/SKILL.md:63-63]()`) |
| `Tech Stack` | Key technologies and libraries utilized (`[skills/writing-plans/SKILL.md:65-65]()`) |
| `Spec` | Path to the upstream design document (`[skills/writing-plans/SKILL.md:67-68]()`) |
| `Global Constraints` | Project-wide version floors, dependency limits, and naming rules (`[skills/writing-plans/SKILL.md:70-75]()`) |

### Review Focus

The `Review Focus` section identifies the five most critical input classes or failure modes implied by the spec that are not otherwise covered by standard task tests (`[skills/writing-plans/SKILL.md:78-87]()`). Each item links a potential failure condition to an explicit test case embedded within the task responsible for that component.

Sources: `[skills/writing-plans/SKILL.md:54-87]()`

---

## File Structure Mapping

Before drafting tasks, the planner must map out the target file tree modifications (`[skills/writing-plans/SKILL.md:23-25]()`):

- **Design Units:** Define files with single responsibilities and well-defined interfaces (`[skills/writing-plans/SKILL.md:27-27]()`).
- **Focus:** Favor smaller, modular files over large, monolithic modules (`[skills/writing-plans/SKILL.md:28-28]()`).
- **Locality:** Group files that change together by responsibility rather than technical layer (`[skills/writing-plans/SKILL.md:29-29]()`).
- **Patterns:** Adhere to existing codebase conventions unless modification size dictates refactoring (`[skills/writing-plans/SKILL.md:30-31]()`).

Sources: `[skills/writing-plans/SKILL.md:23-33]()`

---

## Task Right-Sizing and Step Granularity

A task represents the smallest unit of work containing its own test cycle and review gate (`[skills/writing-plans/SKILL.md:36-41]()`). Setup and configuration steps are folded into the tasks that require them (`[skills/writing-plans/SKILL.md:37-40]()`).

### Step Granularity Rules

Each step consists of a single checkable action (`[skills/writing-plans/SKILL.md:43-45]()`):
1. Write the failing test (`[skills/writing-plans/SKILL.md:46-46]()`)
2. Run it to verify failure (`[skills/writing-plans/SKILL.md:47-47]()`)
3. Implement minimal code for passing (`[skills/writing-plans/SKILL.md:48-48]()`)
4. Run tests to verify success (`[skills/writing-plans/SKILL.md:49-49]()`)
5. Commit changes (`[skills/writing-plans/SKILL.md:50-50]()`)

Sources: `[skills/writing-plans/SKILL.md:34-52]()`

---

## Task Structure and TDD Embedding

Tasks follow a strict structural template containing explicit file targets, interface definitions, and inline TDD steps (`[skills/writing-plans/SKILL.md:92-138]()`).

### Task Structure

```mermaid
flowchart TD
  Th["TaskHeader"] --> Fs["FilesSection"]
  Fs --> Is["InterfacesSection"]
  Is --> S1["Step1WriteFailingTest"]
  S1 --> S2["Step2VerifyFailure"]
  S2 --> S3["Step3ImplementMinimalCode"]
  S3 --> S4["Step4VerifySuccess"]
  S4 --> S5["Step5CommitChanges"]
```

Sources: `[skills/writing-plans/SKILL.md:92-138]()`

---

## Plan Review Loops and Execution Handoff

Prior to execution, plans undergo a review loop to eliminate placeholders ("TBD", "TODO") and verify spec coverage (`[skills/writing-plans/SKILL.md:157-159]()`). Once approved, the agent offers an execution choice (`[skills/writing-plans/SKILL.md:161-171]()`):

1. **Subagent-Driven Development (`superpowers:subagent-driven-development`)** — Dispatches a fresh subagent per task with structured review stages (`[skills/writing-plans/SKILL.md:165-167]()`).
2. **Inline Execution (`superpowers:executing-plans`)** — Executes tasks sequentially within the current session with review checkpoints (`[skills/writing-plans/SKILL.md:169-171]()`).

Sources: `[skills/writing-plans/SKILL.md:140-171]()`

---

# Page: Subagent-Driven Development

# Subagent-Driven Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md](docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md)
- [docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md](docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md)
- [skills/subagent-driven-development/SKILL.md](skills/subagent-driven-development/SKILL.md)
- [skills/subagent-driven-development/implementer-prompt.md](skills/subagent-driven-development/implementer-prompt.md)
- [skills/subagent-driven-development/re-review-prompt.md](skills/subagent-driven-development/re-review-prompt.md)
- [skills/subagent-driven-development/references/fix-loop.md](skills/subagent-driven-development/references/fix-loop.md)
- [skills/subagent-driven-development/task-reviewer-prompt.md](skills/subagent-driven-development/task-reviewer-prompt.md)

</details>



## Purpose and Scope

This page documents the subagent-driven development (`subagent-driven-development`) workflow, which executes implementation plans by dispatching fresh implementer subagents per task with mandatory task-scoped reviews. The controller agent orchestrates implementer subagents and reviewer subagents, managing the task ledger and ensuring quality gates pass before marking tasks complete.

The SDD workflow is the structured execution phase of the Superpowers pipeline, following brainstorming and plan writing. It ensures high-quality output through isolated contexts, plan-scoped workspaces, and specialized model selection. As a parent page, this document provides a high-level architectural overview. For deep technical details, see [SDD Helper Scripts](#6.6.1) and [SDD Subagent Prompt Templates](#6.6.2).

Sources: `[skills/subagent-driven-development/SKILL.md:1-12]()`, `[skills/subagent-driven-development/SKILL.md:40-60]()`

### Diagram 1: SDD Workflow Artifact Mapping (Natural Language to Code Entity Space)

```mermaid
graph TD
    "NaturalLanguagePlan" -->|"Parsed via"| SkillFile["skills/subagent-driven-development/SKILL.md"]
    SkillFile -->|"Executes via scripts"| Workspace["Workspace: scripts/sdd-workspace"]
    Workspace -->|"Maintains"| Ledger["Progress Ledger: .superpowers/sdd/"]
    SkillFile -->|"Dispatches"| Implementer["Implementer Prompt: implementer-prompt.md"]
    SkillFile -->|"Reviews via"| Reviewer["Task Reviewer Prompt: task-reviewer-prompt.md"]
```

Sources: `[skills/subagent-driven-development/SKILL.md:1-119]()`, `[skills/subagent-driven-development/SKILL.md:60-99]()`

## When to Use This Workflow

```mermaid
graph TD
    PlanCheck["HaveImplementationPlan"] --> IndepCheck["TasksMostlyIndependent"]
    PlanCheck --> ManualFallback["ManualExecutionOrBrainstormFirst"]
    IndepCheck --> SubagentCheck["PartnerChosenInlineOrNoSubagentTool"]
    IndepCheck --> ManualFallback
    SubagentCheck --> InlineExec["executing-plans"]
    SubagentCheck --> SddExec["subagent-driven-development"]
```

**Decision criteria:**
- An implementation plan must exist (`[skills/writing-plans/SKILL.md:1-10]()`).
- Tasks must be mostly independent so they can run sequentially via isolated subagents `[skills/subagent-driven-development/SKILL.md:33-50]()`.
- The active platform harness must support subagent dispatching. If subagents are unavailable, the session falls back to inline execution (`executing-plans`) `[skills/subagent-driven-development/SKILL.md:46-50]()`.

Sources: `[skills/subagent-driven-development/SKILL.md:33-50]()`

## Core Architecture and Workspaces

The SDD architecture separates the global Controller session from ephemeral Subagent executions. Each execution plan owns an isolated, git-ignored working directory under `.superpowers/sdd/` to prevent contamination between concurrent or sequential plan runs `[skills/subagent-driven-development/SKILL.md:113-119]()`.

For comprehensive details on workspace directory layouts, helper scripts (`scripts/sdd-workspace`, `scripts/task-brief`, `scripts/review-package`), and associated test suites, see [SDD Helper Scripts](#6.6.1).

Sources: `[skills/subagent-driven-development/SKILL.md:19-32]()`, `[docs/superpowers/plans/2026-07-15-sdd-fix-loop-redesign.md:25-29]()`

### Diagram 2: SDD Dispatch and Review Code Entity Mapping

```mermaid
graph TD
    ControllerSession["ControllerSession"] -->|"Runs script"| WorkspaceScript["scripts/sdd-workspace"]
    ControllerSession -->|"Dispatches"| ImplementerPrompt["skills/subagent-driven-development/implementer-prompt.md"]
    ControllerSession -->|"Dispatches"| ReviewerPrompt["skills/subagent-driven-development/task-reviewer-prompt.md"]
    ControllerSession -->|"Executes Fix Loop"| FixLoopRef["skills/subagent-driven-development/references/fix-loop.md"]
    ImplementerPrompt -->|"Reports to"| ReportFile["TaskReportFile"]
    ReviewerPrompt -->|"Reads"| ReviewDiff["scripts/review-package"]
```

Sources: `[skills/subagent-driven-development/SKILL.md:60-99]()`, `[skills/subagent-driven-development/implementer-prompt.md:1-10]`, `[skills/subagent-driven-development/task-reviewer-prompt.md:1-10]`, `[skills/subagent-driven-development/references/fix-loop.md:1-10]`

## Subagent Dispatch and Prompt Templates

Controllers interact with implementers and reviewers via strict prompt templates. Implementer subagents execute the code change, run targeted tests, and produce structured reports `[skills/subagent-driven-development/implementer-prompt.md:32-47]()`. Reviewers examine the resulting diff under a task-scoped perspective, checking spec compliance and code quality without crawling the wider repository `[skills/subagent-driven-development/task-reviewer-prompt.md:1-50]()`.

For detailed walkthroughs of prompt files (`implementer-prompt.md`, `task-reviewer-prompt.md`, `re-review-prompt.md`), status contracts, and TDD evidence requirements, see [SDD Subagent Prompt Templates](#6.6.2).

Sources: `[skills/subagent-driven-development/implementer-prompt.md:1-10]()`, `[skills/subagent-driven-development/task-reviewer-prompt.md:1-10]()`, `[docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:54-59]()`

## The Fix Loop and Rulings

When a task review identifies critical or important findings, the workflow enters a structured fix loop `[skills/subagent-driven-development/references/fix-loop.md:1-21]()`. Rounds 1 through 3 resume the original implementer subagent to preserve context `[skills/subagent-driven-development/references/fix-loop.md:23-27]()`. Rounds 4 and 5 dispatch a fresh implementer on a more capable model tier `[skills/subagent-driven-development/references/fix-loop.md:29-35]()`. A maximum of 5 rounds is enforced before a circuit breaker trips, requiring controller adjudication `[skills/subagent-driven-development/references/fix-loop.md:21-74]()`.

Controllers are empowered to make "Rulings, not stalls" for ambiguities or minor specification clashes, recording decisions directly in the progress ledger rather than pausing the user session `[skills/subagent-driven-development/SKILL.md:19-32]()`.

Sources: `[skills/subagent-driven-development/SKILL.md:19-31]()`, `[skills/subagent-driven-development/references/fix-loop.md:20-59]()`

## Model Selection Strategy

SDD optimizes cost and token expenditure by assigning specific model tiers to different subagent roles:
- **Mechanical:** Handled by fast, inexpensive models for isolated functions with clear specifications `[docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md:113-119]()`.
- **Standard:** Handled by mid-tier models for multi-file coordination and standard feature implementation `[docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md:17-19]()`.
- **Judgment:** Handled by the most capable models for broad final reviews, complex concurrency fixes, or late-stage fix loops `[docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md:25-43]()`.

Sources: `[skills/subagent-driven-development/SKILL.md:99-125]()`, `[docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:47-49]()`

## Status Protocol Handling

Implementer subagents report back using a rigid status contract that dictates the controller's immediate next step `[skills/subagent-driven-development/implementer-prompt.md:140-154]()`:
- `DONE`: Task completed successfully; proceed to review `[skills/subagent-driven-development/implementer-prompt.md:142]()`.
- `DONE_WITH_CONCERNS`: Completed with minor doubts; address concerns and proceed to review `[skills/subagent-driven-development/implementer-prompt.md:142]`, `[skills/subagent-driven-development/implementer-prompt.md:151]()`.
- `NEEDS_CONTEXT`: Missing information; provide context and re-dispatch `[skills/subagent-driven-development/implementer-prompt.md:142]`, `[skills/subagent-driven-development/implementer-prompt.md:152]()`.
- `BLOCKED`: Cannot complete task; escalate, upgrade model, or decompose task `[skills/subagent-driven-development/implementer-prompt.md:142]`, `[skills/subagent-driven-development/implementer-prompt.md:152]()`.

Sources: `[skills/subagent-driven-development/implementer-prompt.md:80-89]()`, `[skills/subagent-driven-development/implementer-prompt.md:141-154]()`

---

# Page: SDD Helper Scripts

# SDD Helper Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md](docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md)
- [skills/subagent-driven-development/scripts/review-package](skills/subagent-driven-development/scripts/review-package)
- [skills/subagent-driven-development/scripts/sdd-workspace](skills/subagent-driven-development/scripts/sdd-workspace)
- [skills/subagent-driven-development/scripts/task-brief](skills/subagent-driven-development/scripts/task-brief)
- [tests/claude-code/test-sdd-workspace.sh](tests/claude-code/test-sdd-workspace.sh)
- [tests/sdd-helper-paths/test-sdd-helper-paths.sh](tests/sdd-helper-paths/test-sdd-helper-paths.sh)

</details>



This page provides a detailed technical reference for the helper scripts used in the Subagent-Driven Development (SDD) workflow: `sdd-workspace`, `task-brief`, and `review-package`. It also details the `.superpowers/sdd` workspace layout, error handling protocols, and the test suites validating these components [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md:1-139]().

Sources:
- [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md:1-139]()

## SDD Workspace Layout and Resolution

The SDD workflow establishes plan-scoped workspaces under `<repo-root>/.superpowers/sdd/` to isolate short-lived artifacts (`progress.md`, task briefs, implementer reports, and review packages) per implementation plan [skills/subagent-driven-development/scripts/sdd-workspace:1-29](). This structural separation prevents cross-plan collisions where a follow-up plan misreads a stale ledger or overwrites sibling artifacts.

The directory layout conforms to the following structure:
```
<repo-root>/
├── .superpowers/
│   └── sdd/
│       ├── .gitignore  (self-ignoring, contains only '*')
│       ├── <plan-slug>/
│       │   ├── plan-path  (marker file recording canonical plan path)
│       │   ├── progress.md
│       │   ├── task-1-brief.md
│       │   ├── task-1-report.md
│       │   └── review-<base7>..<head7>.diff
│       └── <plan-slug-disambiguated>/
│           ├── plan-path
│           └── ...
└── <plan-file>.md
```

The parent directory contains a self-ignoring `.gitignore` initialized with `*` [skills/subagent-driven-development/scripts/sdd-workspace:102](), rendering the entire workspace invisible to `git status` and `git add -A` [tests/claude-code/test-sdd-workspace.sh:128-146](). Each plan directory contains a `plan-path` marker file that stores either a repo-relative or absolute path to the owning plan [skills/subagent-driven-development/scripts/sdd-workspace:68-75](). When base filenames collide across different parent directories, `sdd-workspace` disambiguates them using parent directory names and incremental counters (`$slug-$parent-$n`) [skills/subagent-driven-development/scripts/sdd-workspace:90-97]().

Diagram: Workspace Resolution Mapping (Natural Language to Code Entities)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PlanFileSelection"] --> B["WorkspaceDirectoryAllocation"]
        B --> C["GitIgnoredIsolation"]
    end
    subgraph "CodeEntitySpace"
        D["sdd-workspace"] --> E["slug=$(basename \"$plan\" .md)"]
        E --> F["toplevel=$(\"$here/sdd-repo\")]"]
        F --> G["owns()"]
        G --> H["printf '*\\n' > \"$base/.gitignore\""]
    end
    A -.-> D
    B -.-> E
    B -.-> F
    B -.-> G
    C -.-> H
```
Sources:
- [skills/subagent-driven-development/scripts/sdd-workspace:1-110]()
- [tests/claude-code/test-sdd-workspace.sh:128-146]()
- [docs/superpowers/specs/2026-07-06-sdd-plan-scoped-workspace.md:48-71]()

## `sdd-workspace` Script

The `sdd-workspace` script [skills/subagent-driven-development/scripts/sdd-workspace]() resolves and provisions the absolute path of the workspace directory for a given plan.

### Usage and Arguments
- **Usage**: `sdd-workspace [-C DIR] PLAN_FILE` [skills/subagent-driven-development/scripts/sdd-workspace:35]()
- `-C DIR`: Optional flag to execute as if started in `DIR` [skills/subagent-driven-development/scripts/sdd-workspace:39-43]().
- `PLAN_FILE`: Path to the target implementation plan [skills/subagent-driven-development/scripts/sdd-workspace:50]().

### Implementation Mechanics
1. **Directory Context Switch**: Handles `-C DIR` validation and shifts execution context [skills/subagent-driven-development/scripts/sdd-workspace:39-43]().
2. **Slug Derivation**: Extracts the filename without `.md` via `basename "$plan" .md` [skills/subagent-driven-development/scripts/sdd-workspace:53]().
3. **Repository Root Discovery**: Invokes `sdd-repo` to locate the git root (`toplevel`) and resolves physical paths using `pwd -P` [skills/subagent-driven-development/scripts/sdd-workspace:63-64]().
4. **Ownership Checking (`owns`)**: The `owns()` helper function verifies whether an existing directory contains a matching `plan-path` marker or claims an unassigned/legacy directory [skills/subagent-driven-development/scripts/sdd-workspace:80-87]().
5. **Path Output**: Prints the normalized absolute path, using `cygpath -m` on Windows environments for cross-platform compatibility with PowerShell and native tools [skills/subagent-driven-development/scripts/sdd-workspace:104-110]().

Sources:
- [skills/subagent-driven-development/scripts/sdd-workspace:1-110]()

## `task-brief` Script

The `task-brief` script [skills/subagent-driven-development/scripts/task-brief]() extracts an individual task's text from an implementation plan into a dedicated brief file (`task-<N>-brief.md`) inside the plan workspace.

### Usage and Arguments
- **Usage**: `task-brief [-C DIR] PLAN_FILE TASK_NUMBER [OUTFILE]` [skills/subagent-driven-development/scripts/task-brief:6]()
- `PLAN_FILE`: Target implementation plan [skills/subagent-driven-development/scripts/sdd-workspace:50]()
- `TASK_NUMBER`: Alphanumeric task identifier (e.g., `3`, `6b`, `A1`, `2.1`) [skills/subagent-driven-development/scripts/task-brief:25]()
- `OUTFILE`: Optional override destination [skills/subagent-driven-development/scripts/task-brief:28-35]()

### Implementation Mechanics
1. **Output Destination Resolution**: If `OUTFILE` is omitted, `task-brief` executes `sdd-workspace` to determine the target path: `$dir/task-${n}-brief.md` [skills/subagent-driven-development/scripts/task-brief:28-35]().
2. **Robust `awk` Parsing**: Parses markdown headings matching `Task` followed by alphanumeric/dotted IDs while respecting code fences (`infence` state tracking). Prevents unclosed code fences from consuming downstream content by exiting with code `4` upon corruption detection [skills/subagent-driven-development/scripts/task-brief:62-97]().
3. **Validation & Exit Codes**: Exits with status `2` on argument errors, `3` if the task cannot be found, and `4` if an unclosed code fence blocks parsing [skills/subagent-driven-development/scripts/task-brief:20-22], [skills/subagent-driven-development/scripts/task-brief:84-86], [skills/subagent-driven-development/scripts/task-brief:103-105]().

Sources:
- [skills/subagent-driven-development/scripts/task-brief:1-108]()

## `review-package` Script

The `review-package` script [skills/subagent-driven-development/scripts/review-package]() generates a consolidated review bundle containing commit logs, diff statistics, and unified diffs with extended context (`-U10`) for a specified commit range.

### Usage and Arguments
- **Usage**: `review-package [-C DIR] PLAN_FILE BASE HEAD [OUTFILE]` [skills/subagent-driven-development/scripts/review-package:7]()
- `PLAN_FILE`: Associated implementation plan [skills/subagent-driven-development/scripts/review-package:26]()
- `BASE`, `HEAD`: Git commit references bounding the review range [skills/subagent-driven-development/scripts/review-package:27-28]()
- `OUTFILE`: Optional explicit output path (defaults to `<workspace>/review-<base7>..<head7>.diff`) [skills/subagent-driven-development/scripts/review-package:43-48]()

### Implementation Mechanics
1. **Git Reference Verification**: Validates that both `BASE` and `HEAD` resolve to valid revisions using `git rev-parse --verify` [skills/subagent-driven-development/scripts/review-package:35-36]().
2. **Range Guards**: Asserts ancestry via `git merge-base --is-ancestor` and checks that the commit range is non-empty (`rev-list --count`), exiting with status `3` on violation [skills/subagent-driven-development/scripts/review-package:38-41]().
3. **Bundle Composition**: Aggregates `git log --oneline`, `git diff --stat`, and `git diff -U10` into the destination file [skills/subagent-driven-development/scripts/review-package:50-61]().

Diagram: Review Package & Task Brief Execution (Natural Language to Code Entities)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ExtractTaskRequirement"] --> B["PackageCommitDiff"]
    end
    subgraph "CodeEntitySpace"
        C["task-brief"] --> D["awk"]
        D --> E["$dir/task-${n}-brief.md"]
        F["review-package"] --> G["git merge-base --is-ancestor"]
        G --> H["git diff -U10"]
        H --> I["$dir/review-${base7}..${head7}.diff"]
    end
    A -.-> C
    A -.-> D
    A -.-> E
    B -.-> F
    B -.-> G
    B -.-> H
    B -.-> I
```
Sources:
- [skills/subagent-driven-development/scripts/review-package:1-64]()
- [skills/subagent-driven-development/scripts/task-brief:1-108]()

## Test Suites and Validation

The helper scripts and their integration characteristics are rigorously tested by test suites located under `tests/claude-code/test-sdd-workspace.sh` [tests/claude-code/test-sdd-workspace.sh:1-207]() and `tests/sdd-helper-paths/test-sdd-helper-paths.sh` [tests/sdd-helper-paths/test-sdd-helper-paths.sh:1-49]().

### Test Suite Coverage
- **`sdd-workspace` Unit Tests**: Verifies argument error handling (exit code 2), unique path resolution for separate plans, and self-ignoring `.gitignore` presence [tests/claude-code/test-sdd-workspace.sh:74-124]().
- **Git Visibility Checks**: Asserts that untracked workspace files remain invisible to `git status` and `git add -A` [tests/claude-code/test-sdd-workspace.sh:126-146]().
- **Alphanumeric Task ID Matching**: Tests distinct matching for task identifiers like `A1`, `A10`, `6`, `6b`, `2.1`, and `201` to prevent prefix collision bugs [tests/claude-code/test-sdd-workspace.sh:165-207]().
- **Helper Path Linting**: `test-sdd-helper-paths.sh` ensures that markdown skill documentation invokes helper scripts by their absolute paths from the working tree rather than relative paths [tests/sdd-helper-paths/test-sdd-helper-paths.sh:1-49]().

Sources:
- [tests/claude-code/test-sdd-workspace.sh:1-207]()
- [tests/sdd-helper-paths/test-sdd-helper-paths.sh:1-49]()

---

# Page: SDD Subagent Prompt Templates

# SDD Subagent Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md](docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md)
- [skills/subagent-driven-development/SKILL.md](skills/subagent-driven-development/SKILL.md)
- [skills/subagent-driven-development/implementer-prompt.md](skills/subagent-driven-development/implementer-prompt.md)
- [skills/subagent-driven-development/re-review-prompt.md](skills/subagent-driven-development/re-review-prompt.md)
- [skills/subagent-driven-development/references/final-review.md](skills/subagent-driven-development/references/final-review.md)
- [skills/subagent-driven-development/task-reviewer-prompt.md](skills/subagent-driven-development/task-reviewer-prompt.md)

</details>



This page details the prompt templates used by subagents in the Subagent-Driven Development (SDD) workflow. It covers `implementer-prompt.md`, `task-reviewer-prompt.md`, and `re-review-prompt.md`, explaining their purpose, structure, data contracts, and TDD evidence requirements. These templates enforce strict role isolation, model selection discipline, and structured reporting.

Sources:
- [skills/subagent-driven-development/implementer-prompt.md]()
- [skills/subagent-driven-development/task-reviewer-prompt.md]()
- [skills/subagent-driven-development/re-review-prompt.md]()

## Implementer Subagent Prompt Template

The `implementer-prompt.md` template [skills/subagent-driven-development/implementer-prompt.md:1-154]() governs the subagent tasked with implementing a specific task within an implementation plan. 

### Structure and Implementation Flow

The prompt guides the implementer through a sequential workflow:
1.  **Task Description and Context**: Instructs the subagent to read the task brief `[BRIEF_FILE]` and ingest architectural context [skills/subagent-driven-development/implementer-prompt.md:13-21]().
2.  **Pre-work Inquiries**: Encourages clarifying questions prior to writing code [skills/subagent-driven-development/implementer-prompt.md:23-31]().
3.  **Execution Loop**: Implements the task, writes tests (incorporating TDD where mandated), verifies behavior, commits changes, and performs self-review [skills/subagent-driven-development/implementer-prompt.md:33-40]().
4.  **No Subagent Dispatch Rule**: Explicitly forbids the implementer from spawning subagents for implementation or review [skills/subagent-driven-development/implementer-prompt.md:50-60]().
5.  **Code Organization**: Mandates adherence to plan file structures, single-responsibility files, and pattern alignment [skills/subagent-driven-development/implementer-prompt.md:62-73]().
6.  **Escalation Policy**: Defines triggers for `BLOCKED` or `NEEDS_CONTEXT` statuses (e.g., architectural ambiguities, excessive code exploration) [skills/subagent-driven-development/implementer-prompt.md:75-90]().
7.  **Self-Review**: Requires checking completeness, quality, YAGNI discipline, and test pristine status prior to reporting [skills/subagent-driven-development/implementer-prompt.md:92-117]().

```mermaid
graph TD
    "ControllerDispatch" --> "ReadTaskBrief"
    "ReadTaskBrief" --> "AskQuestionsYN"
    "AskQuestionsYN" -->|"Yes"| "ProvideContextAndAnswers"
    "AskQuestionsYN" -->|"No"| "ImplementCode"
    "ProvideContextAndAnswers" --> "ImplementCode"
    "ImplementCode" --> "WriteTests"
    "WriteTests" --> "VerifyWork"
    "VerifyWork" --> "CommitChanges"
    "CommitChanges" --> "SelfReview"
    "SelfReview" --> "WriteReportToReportFile"
    "WriteReportToReportFile" --> "ReturnStatusContract"

    subgraph "ImplementerSubagent"
        "ReadTaskBrief"
        "AskQuestionsYN"
        "ProvideContextAndAnswers"
        "ImplementCode"
        "WriteTests"
        "VerifyWork"
        "CommitChanges"
        "SelfReview"
    end

    subgraph "FilesAndArtifacts"
        "WriteReportToReportFile"
        "ReturnStatusContract"
    end
```
**Diagram: Implementer Execution Flow to Artifact Production**
Sources:
- [skills/subagent-driven-development/implementer-prompt.md:1-154]()

## Task Reviewer Prompt Template

The `task-reviewer-prompt.md` template [skills/subagent-driven-development/task-reviewer-prompt.md:1-209]() coordinates task-scoped reviews. Following SDD cost optimizations, per-task spec compliance and code quality checks are merged into a single review pass to reduce subagent spin-up overhead [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:31-59]().

### Structure and Review Checks

The task reviewer evaluates a single task against two main dimensions using a diff-first reading model:
1.  **Diff-First Reading**: Reads the `[DIFF_FILE]` generated via git redirection once, prohibiting broader codebase crawling unless a concrete cross-cutting risk (e.g., lock ordering, shared mutable state) is named [skills/subagent-driven-development/task-reviewer-prompt.md:34-51]().
2.  **Skepticism Toward Reports**: Treats the implementer's report as unverified claims, specifically evaluating design rationales ("left it per YAGNI") on code merits [skills/subagent-driven-development/task-reviewer-prompt.md:64-72]().
3.  **Part 1: Spec Compliance**: Verifies whether requirements are missing, extra, or misunderstood [skills/subagent-driven-development/task-reviewer-prompt.md:94-114]().
4.  **Part 2: Code Quality**: Assesses separation of concerns, error handling, DRY principles, test validity (behavior vs. mock), and structural boundaries [skills/subagent-driven-development/task-reviewer-prompt.md:115-134]().
5.  **Severity Calibration**: Categorizes findings into Critical, Important (merge-blocking maintainability damage like duplicated logic, swallowed errors, assertion-free tests), and Minor [skills/subagent-driven-development/task-reviewer-prompt.md:145-209]().

```mermaid
graph TD
    "DispatchTaskReviewer" --> "ReadTaskBriefAndConstraints"
    "ReadTaskBriefAndConstraints" --> "ReadImplementerReport"
    "ReadImplementerReport" --> "ReadDiffFile"
    "ReadDiffFile" --> "EvaluateSpecCompliance"
    "EvaluateSpecCompliance" --> "EvaluateCodeQuality"
    "EvaluateCodeQuality" --> "CalibrateSeverities"
    "CalibrateSeverities" --> "OutputTaskReviewReport"

    subgraph "TaskReviewerSubagent"
        "ReadTaskBriefAndConstraints"
        "ReadImplementerReport"
        "ReadDiffFile"
        "EvaluateSpecCompliance"
        "EvaluateCodeQuality"
        "CalibrateSeverities"
    end
```
**Diagram: Task Reviewer Evaluation Pipeline**
Sources:
- [skills/subagent-driven-development/task-reviewer-prompt.md:1-209]()
- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:31-59]()

## Scoped Re-Review Prompt Template

The `re-review-prompt.md` template [skills/subagent-driven-development/re-review-prompt.md:1-116]() is invoked after an implementer completes a fix round addressing previous findings.

### Purpose and Scoped Constraints

Unlike a fresh review, the re-review is tightly bounded:
1.  **Verification of Findings**: Iterates through each prior Critical/Important finding, delivering an `ADDRESSED` or `NOT ADDRESSED` verdict backed by `file:line` evidence [skills/subagent-driven-development/re-review-prompt.md:16-27]().
2.  **Fix Diff Inspection**: Analyzes the fix diff (`[FIX_BASE_SHA]..[HEAD_SHA]`) strictly for new breakage introduced by the fix [skills/subagent-driven-development/re-review-prompt.md:28-44]().
3.  **Out-of-Scope Observations**: Notes pre-existing or unrelated issues found outside the fix diff as non-blocking items for the controller's ledger [skills/subagent-driven-development/re-review-prompt.md:55-63]().

```mermaid
graph TD
    "DispatchReReviewer" --> "ReadPreviousFindings"
    "ReadPreviousFindings" --> "ReadFixReportAndDiff"
    "ReadFixReportAndDiff" --> "VerdictEachFinding"
    "VerdictEachFinding" --> "CheckFixDiffForBreakage"
    "CheckFixDiffForBreakage" --> "CaptureOutofScopeObservations"
    "CaptureOutofScopeObservations" --> "ProduceRoundVerdict"

    subgraph "ReReviewerSubagent"
        "ReadPreviousFindings"
        "ReadFixReportAndDiff"
        "VerdictEachFinding"
        "CheckFixDiffForBreakage"
        "CaptureOutofScopeObservations"
    end
```
**Diagram: Scoped Re-Review Workflow**
Sources:
- [skills/subagent-driven-development/re-review-prompt.md:1-116]()

## Status Contract and TDD Evidence Requirements

Subagents communicate results back to the controller through rigorous data contracts.

### Implementer Status Contract
The implementer's final message must be concise (under 15 lines) and contain:
-   **Status**: `DONE`, `DONE_WITH_CONCERNS`, `BLOCKED`, or `NEEDS_CONTEXT` [skills/subagent-driven-development/implementer-prompt.md:142]().
-   **Commits created**: Short SHA and subject lines [skills/subagent-driven-development/implementer-prompt.md:143]().
-   **One-line test summary**: e.g., "14/14 passing, output pristine" [skills/subagent-driven-development/implementer-prompt.md:144]().
-   **Report file path**: Path pointing to the detailed breakdown in `[REPORT_FILE]` [skills/subagent-driven-development/implementer-prompt.md:146]().

### TDD Evidence Structure
When TDD is required by the task, the detailed report file must record explicit verification stages:
-   **RED**: The specific test command run, relevant failing output before implementation, and why the failure was expected [skills/subagent-driven-development/implementer-prompt.md:133-134]().
-   **GREEN**: The command run and relevant passing output following code implementation [skills/subagent-driven-development/implementer-prompt.md:135]().

Sources:
- [skills/subagent-driven-development/implementer-prompt.md:128-154]()

---

# Page: Native Execution with executing-plans

# Native Execution with executing-plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/executing-plans/scripts/task-done](skills/executing-plans/scripts/task-done)
- [skills/executing-plans/scripts/task-start](skills/executing-plans/scripts/task-start)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



## Purpose and Scope

This document describes the `executing-plans` skill, which enables sequential inline task execution of an implementation plan. This skill is used when a human partner chooses inline execution or when subagent tools are unavailable. It details the process of executing tasks, managing task bookkeeping scripts (`task-start` and `task-done`), maintaining a persistent ledger, and performing a whole-branch final review.

For executing plans with automated subagent review, see [Subagent-Driven Development (6.6)](). For creating the implementation plan that this skill executes, see [Writing Implementation Plans (6.5)](). For completing the work after all tasks are done, see [Finishing Development Branches (6.9)]().

Sources: [skills/executing-plans/SKILL.md:1-4]()

---

## Overview

The `executing-plans` skill facilitates direct, task-by-task execution of an implementation plan within the current session. Unlike `subagent-driven-development`, it does not dispatch fresh subagents or reviewers for each task. Instead, the primary agent performs all implementation steps and a single, fresh-context review of the entire branch at the end [skills/executing-plans/SKILL.md:8-10]().

**Key characteristics:**
- **Inline Execution:** All tasks are performed by the current agent in the current session, minimizing context switching overhead [skills/executing-plans/SKILL.md:7-8]().
- **Cost Efficiency:** Reduces the cost associated with dispatching multiple subagents and reviewers, as it uses one context for implementation and one for the final review [skills/executing-plans/SKILL.md:12-14]().
- **Continuous Execution:** The agent proceeds through all tasks without pausing for human check-ins, unless a critical stop condition is met [skills/executing-plans/SKILL.md:27-30]().
- **Rulings and Ledger:** Conflicts, ambiguities, or plan defects are resolved by the agent, with each decision recorded in a ledger to maintain an auditable record [skills/executing-plans/SKILL.md:32-37]().
- **Final Review:** A single, comprehensive review of the entire branch is performed at the end, often by a more capable model if available [skills/executing-plans/SKILL.md:55-58]().

Sources: [skills/executing-plans/SKILL.md:1-43]()

---

## When to Use This Skill

### Choosing Between Execution Modes

The following diagram bridges the **Natural Language Decision Space** to the **Code Entity Space** (`skills/executing-plans/SKILL.md`, `skills/subagent-driven-development/SKILL.md`).

**Execution Strategy Selection**
```mermaid
graph TD
    HaveImplementationPlan["Have implementation plan?"]
    TasksMostlyIndependent["Tasks mostly independent?"]
    PartnerChoseInlineOrNoSubagentTool["Partner chose inline, or no subagent tool?"]
    SubagentDrivenDevelopment["skill: subagent-driven-development"]
    ExecutingPlans["skill: executing-plans"]
    ManualExecutionOrBrainstormFirst["Manual execution or brainstorm first"]
    
    HaveImplementationPlan -- "yes" --> TasksMostlyIndependent
    HaveImplementationPlan -- "no" --> ManualExecutionOrBrainstormFirst
    TasksMostlyIndependent -- "yes" --> PartnerChoseInlineOrNoSubagentTool
    TasksMostlyIndependent -- "no - tightly coupled" --> ManualExecutionOrBrainstormFirst
    PartnerChoseInlineOrNoSubagentTool -- "yes" --> ExecutingPlans
    PartnerChoseInlineOrNoSubagentTool -- "no" --> SubagentDrivenDevelopment
```

Sources: [skills/executing-plans/SKILL.md:46-64]()

**Use `executing-plans` when:**
- You have a plan from `superpowers:writing-plans` and your human partner explicitly chose inline execution [skills/executing-plans/SKILL.md:47-48]().
- Your current harness does not support subagent dispatch [skills/executing-plans/SKILL.md:49-51]().
- Tasks within the plan are mostly independent, similar to the precondition for `superpowers:subagent-driven-development` [skills/executing-plans/SKILL.md:52-53]().

Sources: [skills/executing-plans/SKILL.md:46-64](), [skills/subagent-driven-development/SKILL.md:35-50]()

---

## The Execution Process and Bookkeeping Scripts

### Process Flow and Script Integration

The execution pipeline ties natural language task steps to concrete script execution (`task-start`, `task-done`) and ledger maintenance (`progress.md`).

**Execution Pipeline Process Flow**
```mermaid
graph TD
    Setup["Setup: using-git-worktrees & sdd-workspace"] --> MoreTasksRemain{"More tasks remain?"}
    MoreTasksRemain -- "Yes" --> TaskStart["executing-plans/scripts/task-start PLAN TASK"]
    TaskStart --> WorkSteps["Work the steps in order: TDD & verification"]
    WorkSteps --> StepMatch{"Step output matches Expected?"}
    StepMatch -- "No" --> RuleAndDebug["Rule and ledger OR systematic-debugging"]
    RuleAndDebug --> WorkSteps
    StepMatch -- "Yes, last step" --> CommitSteps["Commit as plan specifies"]
    CommitSteps --> ContractMet{"Completion contract met?"}
    ContractMet -- "No - finish task" --> WorkSteps
    ContractMet -- "Yes" --> TaskDone["executing-plans/scripts/task-done PLAN TASK BASE -- TEST_CMD"]
    TaskDone --> MoreTasksRemain
    MoreTasksRemain -- "No" --> FinalReview["Final whole-branch review"]
    FinalReview --> Regrade["Re-grade: Critical/Important -> fix pass, Minor -> ledger"]
    Regrade --> Cleanup["Delete workspace & run finishing-a-development-branch"]
```

Sources: [skills/executing-plans/SKILL.md:67-105](), [skills/executing-plans/scripts/task-done:1-52]()

### Setup and Workspace Management

Before starting task execution, the agent ensures an isolated environment:
1. **Worktree Isolation:** Use `superpowers:using-git-worktrees` to establish a clean baseline [skills/executing-plans/SKILL.md:110-112]().
2. **Workspace Initialization:** Run `../subagent-driven-development/scripts/sdd-workspace PLAN_FILE` to allocate `<repo-root>/.superpowers/sdd/<plan-basename>/` [skills/executing-plans/SKILL.md:125-128]().
3. **Ledger Initialization:** Track progress in `progress.md` within the plan's workspace. Because the ledger format is shared with `subagent-driven-development`, execution modes can be interchanged mid-flight [skills/executing-plans/SKILL.md:121-123]().

Sources: [skills/executing-plans/SKILL.md:108-128]()

### Script Implementation: `task-start` and `task-done`

Bookkeeping helpers automate session state tracking:
- **`task-start` (`skills/executing-plans/scripts/task-start`)**: Extracts the task brief and records the starting `BASE` commit SHA in a single invocation [skills/executing-plans/scripts/task-start:1-32]().
- **`task-done` (`skills/executing-plans/scripts/task-done`)**: Executes the specified test command, redirects full output to `task-${n}-tests.log`, prints the output tail, and appends a structured completion entry to `progress.md` only if the test command succeeds (`exit 0`) [skills/executing-plans/scripts/task-done:1-52](). 

```bash
# Example invocation of task-done
skills/executing-plans/scripts/task-done plan.md 1 "$base" -- npm test
```

If the test command fails, `task-done` exits non-zero and refuses to record the task as complete, leaving the failure explicitly unrecorded until resolved [skills/executing-plans/scripts/task-done:43-46]().

Sources: [skills/executing-plans/scripts/task-start:1-32](), [skills/executing-plans/scripts/task-done:1-52]()

---

## Rulings and Continuous Execution

The agent maintains uninterrupted execution by resolving ambiguities autonomously rather than pausing unnecessarily:
- **Rulings, Not Stalls:** When encountering plan defects or ambiguities, record a formal ruling in the ledger: 
  `Ruling: <what you decided> — <why> — <what it costs if wrong>` [skills/executing-plans/SKILL.md:32-37]().
- **Continuous Execution:** Do not stop to prompt the human partner between tasks unless one of the four strict stopping conditions occurs [skills/executing-plans/SKILL.md:27-30]().

Sources: [skills/executing-plans/SKILL.md:27-37]()

---

## Whole-Branch Final Review

After completing all tasks, the agent performs a unified review of the branch:
1. **Fresh Reviewer Dispatch:** Dispatch a final code review subagent (or execute a fresh review pass) evaluating the commit range from start to finish [skills/executing-plans/SKILL.md:85]().
2. **Re-grading and Fix Pass:** Address Critical and Important findings with a single fix pass adhering to strict RED-GREEN TDD rules. Minor findings are logged in the ledger [skills/executing-plans/SKILL.md:86]().
3. **Cleanup and Handoff:** Remove the plan's temporary workspace directory once clean, and invoke `superpowers:finishing-a-development-branch` [skills/executing-plans/SKILL.md:87-88]().

Sources: [skills/executing-plans/SKILL.md:85-88]()

---

## When to Stop and Ask for Help

Inline execution pauses only for designated safety boundaries:

| Trigger | Description | Action |
|:---|:---|:---|
| **Irreversible/Destructive Operation** | Actions causing permanent data loss or destructive state changes [skills/executing-plans/SKILL.md:41-42](). | STOP and ask. |
| **Security-Sensitive Action** | Operations with security implications or credential exposure risks [skills/executing-plans/SKILL.md:42](). | STOP and ask. |
| **Side Effect Outside Worktree** | Merging, pushing to shared branches, or publishing artifacts [skills/executing-plans/SKILL.md:42-44](). | STOP and ask. |
| **Plan So Broken** | Severe plan defects where every path forward is purely speculative [skills/executing-plans/SKILL.md:44-45](). | STOP and ask. |

Sources: [skills/executing-plans/SKILL.md:40-45]()

---

## Integration with Workflow Skills

**Workflow Skill Integration**
```mermaid
graph LR
    using_git_worktrees["using-git-worktrees"] --> writing_plans["writing-plans"]
    writing_plans --> executing_plans["executing-plans"]
    executing_plans --> finishing_a_development_branch["finishing-a-development-branch"]
```

Sources: [skills/executing-plans/SKILL.md:47](), [skills/executing-plans/SKILL.md:88](), [skills/executing-plans/SKILL.md:110-112]()

| Skill | Role in `executing-plans` Workflow |
|:---|:---|
| `superpowers:using-git-worktrees` | **REQUIRED:** Sets up isolated workspace directories to protect the main branch [skills/executing-plans/SKILL.md:110-112](). |
| `superpowers:writing-plans` | Provides the structured implementation plan executed task-by-task [skills/executing-plans/SKILL.md:47](). |
| `superpowers:finishing-a-development-branch` | **REQUIRED:** Handles final verification, safe worktree removal, and cleanup after the final review passes [skills/executing-plans/SKILL.md:88](). |

Sources: [skills/executing-plans/SKILL.md:47](), [skills/executing-plans/SKILL.md:88](), [skills/executing-plans/SKILL.md:110-112]()

---

# Page: Code Review Process

# Code Review Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-05-05-platform-neutral-config-refs-design.md](docs/superpowers/specs/2026-05-05-platform-neutral-config-refs-design.md)
- [skills/receiving-code-review/SKILL.md](skills/receiving-code-review/SKILL.md)
- [skills/requesting-code-review/SKILL.md](skills/requesting-code-review/SKILL.md)
- [skills/requesting-code-review/code-reviewer.md](skills/requesting-code-review/code-reviewer.md)

</details>



## Purpose and Scope

This page documents the code review process for implementation work: how to request reviews, the two-stage review architecture (spec compliance then code quality), the `BASE_SHA`/`HEAD_SHA` protocol, and the technical rigor required for receiving feedback.

The process is designed to catch issues before they cascade by using specialized subagents with isolated contexts [skills/requesting-code-review/SKILL.md:8-10](). This ensures the reviewer focuses on the work product rather than the session history, preserving the controller agent's context for coordination [skills/requesting-code-review/SKILL.md:79-81]().

Sources: [skills/requesting-code-review/SKILL.md:1-10](), [skills/requesting-code-review/SKILL.md:79-81]()

---

## Two-Stage Review Architecture

The Superpowers code review process uses a two-stage architecture: **spec compliance review** must pass before **code quality review** begins. This separation prevents wasting time reviewing the quality of code that does not actually meet the requirements.

### Review Pipeline and Code Entity Mapping

```mermaid
graph TB
    Impl["ImplementerCompletesTask"] --> GetSHA["CaptureBASE_SHAandHEAD_SHA"]
    GetSHA --> SpecReview["skills/requesting-code-review/SKILL.md"]
    SpecReview --> SpecCheck{"SpecCompliant"}
    SpecCheck -->|"IssuesFound"| SpecFix["ImplementerFixesSpecGaps"]
    SpecFix --> SpecReview
    SpecCheck -->|"Approved"| QualReview["skills/requesting-code-review/code-reviewer.md"]
    QualReview --> QualCheck{"QualityApproved"}
    QualCheck -->|"IssuesFound"| QualFix["ImplementerFixesQualityIssues"]
    QualFix --> QualReview
    QualCheck -->|"Approved"| Complete["skills/receiving-code-review/SKILL.md"]
```

**Key principle:** Review early, review often. Catch issues before they compound [skills/requesting-code-review/SKILL.md:10-10](). In structured workflows, this review is mandatory after each task in subagent-driven development and before merging to main [skills/requesting-code-review/SKILL.md:14-17]().

Sources: [skills/requesting-code-review/SKILL.md:6-17](), [skills/requesting-code-review/SKILL.md:84-88]()

---

## Spec Compliance and Quality Review

The code reviewer subagent verifies both that the implementation matches the specification and that it is well-built: clean, tested, and maintainable [skills/requesting-code-review/code-reviewer.md:5-6]().

### Review Criteria

| Category | Review Focus | Source Citation |
|----------|--------------|-----------------|
| **Plan alignment** | Implementation matches plan, all functionality present, justified deviations | [skills/requesting-code-review/code-reviewer.md:65-69]() |
| **Code quality** | Separation of concerns, error handling, type safety, DRY principle, edge cases | [skills/requesting-code-review/code-reviewer.md:70-76]() |
| **Architecture** | Sound design, scalability, performance, security, clean integration | [skills/requesting-code-review/code-reviewer.md:77-82]() |
| **Testing** | Real behavior tested (not just mocks), edge cases covered, integration tests, all passing | [skills/requesting-code-review/code-reviewer.md:83-88]() |
| **Production Readiness** | Migration strategy, backward compatibility, documentation complete | [skills/requesting-code-review/code-reviewer.md:89-94]() |

### Review Output Format

The reviewer returns structured feedback categorized by severity [skills/requesting-code-review/SKILL.md:42-45](), [skills/requesting-code-review/code-reviewer.md:107-136]():

```text
### Strengths
[What's well done? Be specific.]

### Issues
#### Critical (Must Fix)
[Bugs, security issues, data loss risks, broken functionality]

#### Important (Should Fix)
[Architecture problems, missing features, poor error handling, test gaps]

#### Minor (Nice to Have)
[Code style, optimization opportunities, documentation polish]

### Assessment
Ready to merge? [Yes | No | With fixes]
Reasoning: [1-2 sentence technical assessment]
```

Sources: [skills/requesting-code-review/code-reviewer.md:107-136](), [skills/requesting-code-review/SKILL.md:64-70]()

---

## BASE_SHA/HEAD_SHA Protocol

Code reviewers need to know exactly which commits to review. The protocol uses two git SHAs to define the review scope [skills/requesting-code-review/SKILL.md:26-30]().

### SHA Acquisition and Subagent Dispatch Protocol

```mermaid
graph LR
    Task["TaskStarted"] --> Record["git rev-parse HEAD~1"]
    Record --> Impl["ImplementationWork"]
    Impl --> Commit["CommitChanges"]
    Commit --> Capture["git rev-parse HEAD"]
    Capture --> Review["skills/requesting-code-review/code-reviewer.md"]
```

### SHA Definition

| SHA | Definition | Common Commands & Pointers |
|-----|------------|----------------------------|
| `BASE_SHA` | Starting commit/baseline | `git rev-parse HEAD~1` or `origin/main` [skills/requesting-code-review/SKILL.md:28-28]() |
| `HEAD_SHA` | Ending commit/work product | `git rev-parse HEAD` [skills/requesting-code-review/SKILL.md:29-29]() |

Sources: [skills/requesting-code-review/SKILL.md:26-30](), [skills/requesting-code-review/SKILL.md:55-56]()

---

## Dispatching Review Subagents

Reviews are performed by specialized subagents dispatched as a `general-purpose` type [skills/requesting-code-review/SKILL.md:32-34]().

### Dispatch Logic

When requesting a review, the controller agent fills a template defined in [skills/requesting-code-review/code-reviewer.md:8-31]() with specific context [skills/requesting-code-review/SKILL.md:36-41]():

1. **`[DESCRIPTION]`**: Brief summary of what was built [skills/requesting-code-review/code-reviewer.md:15-17]().
2. **`[PLAN_OR_REQUIREMENTS]`**: What it should do (e.g., a specific task from a plan file) [skills/requesting-code-review/code-reviewer.md:19-21]().
3. **`[BASE_SHA]`**: Starting commit [skills/requesting-code-review/code-reviewer.md:23-25]().
4. **`[HEAD_SHA]`**: Ending commit [skills/requesting-code-review/code-reviewer.md:23-27]().

Reviewers operate in a read-only mode on the checkout: they must never mutate the working tree, index, HEAD, or branch state directly, utilizing separate worktrees if revision checking is required [skills/requesting-code-review/code-reviewer.md:50-53](). Furthermore, reviewers are explicitly prohibited from dispatching subagents themselves [skills/requesting-code-review/code-reviewer.md:54-62]().

Sources: [skills/requesting-code-review/SKILL.md:32-41](), [skills/requesting-code-review/code-reviewer.md:8-62]()

---

## Receiving and Acting on Feedback

Feedback must be addressed with technical rigor. The `receiving-code-review` skill mandates technical evaluation over emotional performance [skills/receiving-code-review/SKILL.md:10-12]().

### Action Protocol

1. **READ**: Complete feedback without reacting [skills/receiving-code-review/SKILL.md:19-19]().
2. **UNDERSTAND**: Restate requirements or ask clarifying questions [skills/receiving-code-review/SKILL.md:20-20]().
3. **VERIFY**: Check against codebase reality before implementing [skills/receiving-code-review/SKILL.md:21-21]().
4. **EVALUATE**: Ensure the suggestion is technically sound for the specific codebase [skills/receiving-code-review/SKILL.md:22-22]().
5. **RESPOND**: Provide technical acknowledgment or reasoned pushback [skills/receiving-code-review/SKILL.md:23-23]().
6. **IMPLEMENT**: One item at a time, testing each individually [skills/receiving-code-review/SKILL.md:24-24](), [skills/receiving-code-review/SKILL.md:103-111]().

### Review Integration Workflow

```mermaid
graph TD
    Review["skills/requesting-code-review/code-reviewer.md"] --> Check{"AssessmentVerdict"}
    Check -->|"IssuesFound"| FixCrit["skills/receiving-code-review/SKILL.md"]
    Check -->|"ReviewerError"| PushBack["skills/receiving-code-review/SKILL.md"]
    PushBack --> Review
    FixCrit --> Verify["TestEachFix"]
    Verify --> Review
    Check -->|"ReadyToProceed"| Next["ProceedToNextTask"]
```

### Red Flags

**Never:**
- Skip review because the task is perceived as "simple" [skills/requesting-code-review/SKILL.md:85-85]().
- Ignore **Critical** issues [skills/requesting-code-review/SKILL.md:86-86]().
- Proceed with unfixed **Important** issues [skills/requesting-code-review/SKILL.md:87-87]().
- Use performative agreement like `"You're absolutely right!"` or express gratitude [skills/receiving-code-review/SKILL.md:29-32](), [skills/receiving-code-review/SKILL.md:139-144](). The phrase `"You're absolutely right!"` is an explicit instruction-file violation [docs/superpowers/specs/2026-05-05-platform-neutral-config-refs-design.md:44-46]().

Sources: [skills/requesting-code-review/SKILL.md:42-47](), [skills/requesting-code-review/SKILL.md:84-95](), [skills/receiving-code-review/SKILL.md:14-40](), [skills/receiving-code-review/SKILL.md:113-130](), [docs/superpowers/specs/2026-05-05-platform-neutral-config-refs-design.md:44-46]()

---

# Page: Finishing Development Branches

# Finishing Development Branches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/finishing-a-development-branch/SKILL.md](skills/finishing-a-development-branch/SKILL.md)
- [skills/using-git-worktrees/SKILL.md](skills/using-git-worktrees/SKILL.md)

</details>



This page documents the `finishing-a-development-branch` skill: how it gates completion on test verification, environment detection for isolated workspaces, integration options, and provenance-based worktree cleanup. For the earlier phase of setting up an isolated workspace, see [Using Git Worktrees (6.4)]().

---

## Purpose and Position in the Workflow

The `finishing-a-development-branch` skill is the final step in the development pipeline defined in `skills/finishing-a-development-branch/SKILL.md`. It runs after all implementation tasks are complete and handles the transition from a feature branch back into the main codebase, a Pull Request, or deliberate abandonment of the work.

**Skill file:** [skills/finishing-a-development-branch/SKILL.md:1-225]()

**Core principle:** Verify tests → Detect environment → Present options → Execute choice → Clean up.

Sources: [skills/finishing-a-development-branch/SKILL.md:1-13]()

---

## Process Flow

The workflow transitions from verification to environment-aware decision making.

### Finishing Branch Execution Flow
```mermaid
flowchart TD
    Start["finishing-a-development-branch invoked skills/finishing-a-development-branch/SKILL.md:2"] --> Announce["Announce skill usage SKILL.md:12"]
    Announce --> RunTests["Run project test suite SKILL.md:16"]
    RunTests --> TestsPass{"Tests pass? SKILL.md:18"}
    TestsPass -- "No" --> ShowFailures["Show failures SKILL.md:21"]
    ShowFailures --> Stop["STOP - fix tests first SKILL.md:18"]
    
    TestsPass -- "Yes" --> DetectEnv["Detect Environment git rev-parse SKILL.md:30"]
    DetectEnv --> Detached{"Detached HEAD? SKILL.md:44"}
    
    Detached -- "Yes" --> PresentDetached["Present 2 options SKILL.md:67"]
    Detached -- "No" --> PresentStandard["Present 3 options SKILL.md:55"]

    PresentStandard --> Opt1["1: Merge locally SKILL.md:86"]
    PresentDetached & PresentStandard --> Opt2["2: Push + create PR SKILL.md:113"]
    PresentDetached & PresentStandard --> Opt3["3: Keep as-is SKILL.md:128"]

    Opt1 --> MergeOps["git checkout, git merge, test verification SKILL.md:94"]
    Opt2 --> PushOps["git push -u origin SKILL.md:116"]

    MergeOps --> Cleanup["Provenance-based Cleanup SKILL.md:159"]
    PushOps --> NoCleanup["Keep worktree for PR SKILL.md:126"]
```

Sources: [skills/finishing-a-development-branch/SKILL.md:14-158]()

---

## Step 1: Test Verification Gate

Before any option is presented, the skill runs the project's test suite as specified in [skills/finishing-a-development-branch/SKILL.md:14-26](). This is a hard gate — failing tests block all merge and PR operations [skills/finishing-a-development-branch/SKILL.md:14-24]().

```bash
# Run project's test suite
npm test / cargo test / pytest / go test ./...
```

If tests fail, the agent must report the failures and stop. It cannot proceed with the integration menu until the suite is green [skills/finishing-a-development-branch/SKILL.md:18-24]().

Sources: [skills/finishing-a-development-branch/SKILL.md:14-26]()

---

## Step 2: Environment Detection

The skill determines the workspace state using `git rev-parse` commands [skills/finishing-a-development-branch/SKILL.md:30-36]() to customize the menu and cleanup logic. It captures `WORKTREE_PATH` while still inside the workspace to ensure accurate cleanup later [skills/finishing-a-development-branch/SKILL.md:28-36]().

| State | Menu | Cleanup Logic |
|-------|------|---------------|
| `GIT_DIR == GIT_COMMON` (Normal repo) | Standard 3 options | No worktree to clean up |
| `GIT_DIR != GIT_COMMON`, Named branch | Standard 3 options | Provenance-based cleanup |
| `GIT_DIR != GIT_COMMON`, Detached HEAD | Reduced 2 options | Externally managed — leave in place |

Sources: [skills/finishing-a-development-branch/SKILL.md:28-45]()

---

## Step 3: Determine Base Branch

The base branch is the branch from which the current work forked. The skill attempts to determine this from the plan, conversation, or upstream [skills/finishing-a-development-branch/SKILL.md:47-50](). If uncertain, it will ask for confirmation to prevent incorrect merges [skills/finishing-a-development-branch/SKILL.md:50-52]().

Sources: [skills/finishing-a-development-branch/SKILL.md:47-52]()

---

## Step 4: Present Options

Based on Step 2, the agent presents structured choices defined in [skills/finishing-a-development-branch/SKILL.md:53-82](). Note that "Discard" is no longer a standard menu option and is only triggered by explicit human request [skills/finishing-a-development-branch/SKILL.md:53-82]().

### Standard Menu (Normal Repo or Named Branch)
```
Implementation complete. What would you like to do?

1. Merge back to <base-branch> locally
2. Push and create a Pull Request
3. Keep the branch as-is (I'll handle it later)

Which option?
```
[skills/finishing-a-development-branch/SKILL.md:55-65]()

### Detached HEAD Menu
```
Implementation complete. You're on a detached HEAD (externally managed workspace).

1. Push as new branch and create a Pull Request
2. Keep as-is (I'll handle it later)

Which option?
```
[skills/finishing-a-development-branch/SKILL.md:68-76]()

Sources: [skills/finishing-a-development-branch/SKILL.md:53-82]()

---

## Step 5: Execute Choice

### Option 1: Merge Locally
The agent switches to the main repository root, checks out the base branch, pulls the latest changes, and merges the feature branch [skills/finishing-a-development-branch/SKILL.md:89-96](). It must **verify tests on the merged result** before removing the worktree and deleting the local branch [skills/finishing-a-development-branch/SKILL.md:98-111]().

```bash
# Get main repo root for CWD safety
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"

# Merge first — verify success before removing anything
git checkout <base-branch>
git pull
git merge <feature-branch>

# Verify tests on merged result
<test command>
```
[skills/finishing-a-development-branch/SKILL.md:88-100]()

### Option 2: Push and Create PR
The branch is pushed to `origin`. For detached HEADs, it names the new branch on the remote [skills/finishing-a-development-branch/SKILL.md:115-119](). The agent then guides the user to create a pull/merge request and reports the URL [skills/finishing-a-development-branch/SKILL.md:121-125](). **Worktrees are preserved for Option 2**, as the user needs the workspace to iterate on PR feedback [skills/finishing-a-development-branch/SKILL.md:126-126]().

```bash
git push -u origin <feature-branch>
# From a detached HEAD, name the new branch on the remote:
# git push origin HEAD:refs/heads/<new-branch>
```
[skills/finishing-a-development-branch/SKILL.md:115-119]()

### Option 3: Keep As-Is
The agent reports that the branch and worktree are preserved [skills/finishing-a-development-branch/SKILL.md:130-130]().

### Explicit Discard Request
If the partner asks to discard work, the agent must list the branch and commits and wait for the partner to type `discard` to confirm [skills/finishing-a-development-branch/SKILL.md:132-145](). After confirmation, it changes to the main repo root, cleans up the worktree (Step 6), and force-deletes the branch [skills/finishing-a-development-branch/SKILL.md:148-157]().

```bash
This will permanently delete:
- Branch <name>
- All commits: <commit-list>
- Worktree at <path>

Type 'discard' to confirm.
```
[skills/finishing-a-development-branch/SKILL.md:138-144]()

Sources: [skills/finishing-a-development-branch/SKILL.md:84-158]()

---

## Step 6: Provenance-Based Cleanup

Cleanup only runs for **Option 1 and confirmed discards**. Options 2 and 3 always preserve the worktree [skills/finishing-a-development-branch/SKILL.md:159-160](). The agent must `cd` to the main repository root before removal, and use the `GIT_DIR`/`GIT_COMMON`/`WORKTREE_PATH` values captured in Step 2 [skills/finishing-a-development-branch/SKILL.md:161-165]().

### Safe Worktree Removal Logic
```mermaid
graph TD
    A["Execute Cleanup SKILL.md:159"] --> B{"Is WORKTREE_PATH under .worktrees? SKILL.md:169"}
    B -- "No" --> C["Harness-owned: Leave in place SKILL.md:200"]
    B -- "Yes" --> D["Superpowers-owned: Attempt Removal SKILL.md:170"]
    D --> E["git worktree remove WORKTREE_PATH SKILL.md:173"]
    E -- "Refused contains modified files" --> F["List files and Ask Partner SKILL.md:177"]
    E -- "Success" --> G["git worktree prune SKILL.md:174"]
    F --> H["1: Commit to branch\n2: Move to main root\n3: Delete unrecoverable SKILL.md:191"]
    H --> E_retry["Re-attempt git worktree remove SKILL.md:173"]
```

**Critical Safety Rules:**
- **No Force:** If `git worktree remove` refuses because of untracked files, the agent must list them using `git status --porcelain -uall` and ask for instructions [skills/finishing-a-development-branch/SKILL.md:177-182](). It must never use `--force` on its own initiative [skills/finishing-a-development-branch/SKILL.md:178-178]().
- **CWD Safety:** The agent must `cd` to the main repository root before removal [skills/finishing-a-development-branch/SKILL.md:161-165]().
- **Ownership:** Only worktrees located in `.worktrees/` or `worktrees/` are removed, as these are assumed to be Superpowers-created [skills/finishing-a-development-branch/SKILL.md:169-175](). Otherwise, the host environment owns the workspace, and it is left in place [skills/finishing-a-development-branch/SKILL.md:200-201]().

Sources: [skills/finishing-a-development-branch/SKILL.md:159-201]()

---

## Quick Reference Table

This table summarizes the outcomes for each option, as referenced in [skills/finishing-a-development-branch/SKILL.md:203-211]():

| Option | Merge | Push | Keep Worktree | Cleanup Branch |
|--------|-------|------|---------------|----------------|
| 1. Merge locally | yes | - | - | yes |
| 2. Create PR | - | yes | yes | - |
| 3. Keep as-is | - | - | yes | - |
| Discard (explicit request only) | - | - | - | yes (force) |

Sources: [skills/finishing-a-development-branch/SKILL.md:203-211]()

---

## Common Mistakes and Red Flags

| Excuse | Reality |
|:---|:---|
| "Tests passed earlier this session" | Run the suite on the tree you are about to integrate. A green run only proves the tree it ran on [skills/finishing-a-development-branch/SKILL.md:214-216](). |
| "`git worktree remove --force` is quicker" | Never `--force` on your own initiative. The worktree holds files that exist nowhere else — uncommitted plans, notes, or scratch work. Show your human partner what is at stake and ask [skills/finishing-a-development-branch/SKILL.md:177-182](). |

**Never:**
- Merge without verifying tests on the merged result [skills/finishing-a-development-branch/SKILL.md:98-100]().
- Delete work without the typed `discard` confirmation ritual [skills/finishing-a-development-branch/SKILL.md:132-145]().
- Run `git worktree remove` from inside the directory being removed [skills/finishing-a-development-branch/SKILL.md:161-165]().

Sources: [skills/finishing-a-development-branch/SKILL.md:212-225]()

---

# Page: Key Skills Reference

# Key Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page provides high-level reference documentation for the core skills in the Superpowers library. For detailed workflow guides, see [Complete Workflow Pipeline](#6.1). For instructions on creating new skills, see [Creating Skills](#8).

## Overview

Superpowers skills are reusable, modular units of AI guidance stored as `SKILL.md` files [skills/using-superpowers/SKILL.md:1-4](). They enforce structured development workflows across multiple platforms by providing specialized instructions, checklists, and subagent prompt templates. The system is built on the principle that the agent checks for relevant skills before any task, turning workflows into mandatory protocols rather than suggestions [skills/using-superpowers/SKILL.md:10-16]().

### Diagram: Skill-Based Development Workflow
This diagram associates the natural language stages of development with the specific code entities (skills and prompt templates) that govern them.

```mermaid
graph TB
    A["User Request"] --> B["using-superpowers<br/>SKILL.md<br/>Skill invocation protocol"]
    B -->|"1% rule applies"| C["Skill tool / activate_skill<br/>Discovery helper"]
    C --> D["brainstorming<br/>SKILL.md<br/>HARD-GATE enforcement"]
    D -->|"Design approved"| E["docs/superpowers/specs/<br/>YYYY-MM-DD-topic-design.md"]
    E --> F["using-git-worktrees<br/>SKILL.md<br/>Isolation requirement"]
    F --> G["writing-plans<br/>SKILL.md<br/>Task decomposition"]
    G --> H["docs/superpowers/plans/<br/>YYYY-MM-DD-feature.md"]
    H --> I["subagent-driven-development<br/>SKILL.md<br/>Fresh subagent + two-stage review"]
    I -->|"Per task"| J["implementer-prompt.md<br/>Task execution template"]
    J -->|"DONE status"| K["spec-reviewer-prompt.md<br/>Spec compliance check"]
    K -->|"✅ Spec compliant"| L["code-quality-reviewer-prompt.md<br/>Quality assessment"]
    L -->|"✅ Approved"| M["finishing-a-development-branch<br/>SKILL.md<br/>Integration and cleanup"]
```
Sources: [skills/using-superpowers/SKILL.md:1-4](), [README.md:36-46]()

---

## 7.1 using-superpowers (Meta-Skill)

The `using-superpowers` skill is the entry point for all library usage. It enforces the **1% Rule**: if there is even a 1% chance a skill applies, it must be invoked [skills/using-superpowers/SKILL.md:10-16](). It also establishes the instruction priority hierarchy where user instructions (e.g., `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) take precedence over skills, which in turn override default behavior [skills/using-superpowers/SKILL.md:63-65](). This skill also outlines platform-specific adaptations for various harnesses like Claude Code and Codex [skills/using-superpowers/SKILL.md:52-60]().

For details, see [using-superpowers (Meta-Skill)](#7.1).

Sources: [skills/using-superpowers/SKILL.md:10-16](), [skills/using-superpowers/SKILL.md:52-65]()

## 7.2 brainstorming

The `brainstorming` skill enforces a **HARD-GATE**: no implementation or code writing is permitted until a design has been presented and approved by the user. It guides the AI through context exploration, clarifying questions, and trade-off analysis before generating a formal design document.

For details, see [brainstorming](#7.2).

Sources: [skills/using-superpowers/SKILL.md:22-30]()

## 7.3 writing-plans

The `writing-plans` skill translates approved designs into actionable implementation plans. It requires mapping out file structures and decomposing work into bite-sized tasks. Every task must include specific verification steps to ensure an engineer with zero context can execute it.

For details, see [writing-plans](#7.3).

Sources: [skills/using-superpowers/SKILL.md:22-30]()

## 7.4 subagent-driven-development

The `subagent-driven-development` (SDD) skill is the primary execution engine. It dispatches a fresh subagent for every task in a plan to prevent context pollution. It includes a two-stage review process to ensure both functional correctness and code quality. For Codex, this skill leverages `spawn_agent` and `followup_task` for subagent lifecycle management, and `wait_agent` for efficient child process monitoring [skills/using-superpowers/references/codex-tools.md:17-33](). Claude Code can run the entire SDD loop one layer down to optimize costs [skills/using-superpowers/references/claude-code-tools.md:9-29]().

### Diagram: SDD Orchestration and Review
This diagram maps the SDD execution process to the conceptual subagent flow used across platforms like Pi and Claude Code.

```mermaid
graph TB
    A["Controller Agent<br/>(Main Session)"] -->|"1. Dispatch"| B["implementer-prompt.md<br/>Task execution instructions"]
    B --> C["Implementer Subagent<br/>(Task Tool / @generalist / spawn_agent)"]
    C -->|"2. DONE status"| D["spec-reviewer-prompt.md<br/>Spec compliance check"]
    D --> E["Spec Reviewer Subagent"]
    E -->|"3. ✅ Spec Compliant"| F["code-quality-reviewer-prompt.md<br/>Quality assessment"]
    F --> G["Code Quality Reviewer Subagent"]
    G -->|"4. ✅ Approved"| H["Controller Agent<br/>(Main Session)"]
```
Sources: [skills/using-superpowers/SKILL.md:10-16]()

For details, see [subagent-driven-development](#7.4).

Sources: [skills/using-superpowers/SKILL.md:10-16]()

## 7.5 test-driven-development

The `test-driven-development` skill enforces the classic **RED-GREEN-REFACTOR** cycle. The methodology emphasizes true TDD, ensuring that tests are written and verified as failing before implementation begins.

For details, see [test-driven-development](#7.5).

Sources: [skills/using-superpowers/SKILL.md:28-32]()

## 7.6 systematic-debugging

The `systematic-debugging` skill provides a disciplined root cause process. It is used when fixing bugs to ensure a hypothesis-driven approach rather than guess-and-check [skills/using-superpowers/SKILL.md:31-32]().

For details, see [systematic-debugging](#7.6).

Sources: [skills/using-superpowers/SKILL.md:31-32]()

## 7.7 using-git-worktrees

The `using-git-worktrees` skill ensures workspace isolation. It is used to create a clean baseline for feature development, preventing pollution of the main working directory. This skill also includes environment detection logic using `git rev-parse` to determine if the agent is already in a worktree or a detached HEAD state [skills/using-superpowers/references/codex-tools.md:81-96]().

For details, see [using-git-worktrees](#7.7).

Sources: [skills/using-superpowers/references/codex-tools.md:81-96]()

## 7.8 Other Essential Skills

- **dispatching-parallel-agents**: A skill for managing multiple subagents concurrently.
- **executing-plans**: An alternative to SDD that uses batch execution in the current session with human checkpoints.
- **finishing-a-development-branch**: Final stage involving test verification and cleanup after a plan is fully implemented. This skill uses git environment detection to handle scenarios like detached HEAD in Codex App [skills/using-superpowers/references/codex-tools.md:81-96]().
- **verification-before-completion**: Ensures a task is actually finished and meets requirements before moving to the next one.
- **receiving-code-review**: Guidelines for processing and applying feedback from human or automated reviewers.
- **writing-skills helpers**: Skills that assist in the creation and maintenance of other skills.

For details, see [Other Essential Skills](#7.8).

Sources: [skills/using-superpowers/SKILL.md:28-32](), [skills/using-superpowers/references/codex-tools.md:81-96]()

## 7.9 diagnosing-superpowers

The `diagnosing-superpowers` skill provides tools and procedures for analyzing Superpowers sessions. This includes session discovery, a suite of analyst prompts to evaluate cost, time, plan adherence, and stumbles, and guidelines for redaction and reporting.

For details, see [diagnosing-superpowers](#7.9).

Sources: [skills/using-superpowers/SKILL.md:28-32]()

---

# Page: using-superpowers (Meta-Skill)

# using-superpowers (Meta-Skill)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)

</details>



This page provides full technical documentation for the `using-superpowers` meta-skill. It covers the bootstrap enforcement mechanism, session injection pipelines, the `SUBAGENT-STOP` gate, the mandatory 1% invocation rule, instruction priority hierarchy, rationalization tables, and platform-specific tool references across harnesses.

---

## What the Meta-Skill Does

`using-superpowers` defines the operational rules for discovering and invoking skills. Rather than performing a specific task, it governs how an agent interacts with the entire skill library. It is embedded directly into the session context during startup.

The core implementation resides at `skills/using-superpowers/SKILL.md`.

**Key responsibilities:**
- Enforcing the 1% invocation threshold for skill usage [skills/using-superpowers/SKILL.md:10-16]()
- Establishing the instruction priority hierarchy (user instructions > skills > system prompt) [skills/using-superpowers/SKILL.md:63-65]()
- Providing the `<SUBAGENT-STOP>` gate to prevent subagents from recursively triggering the meta-skill [skills/using-superpowers/SKILL.md:6-8]()
- Setting process vs. implementation skill priority ordering [skills/using-superpowers/SKILL.md:26-32]()
- Mapping Red Flag rationalizations to correct behaviors [skills/using-superpowers/SKILL.md:33-51]()

Sources: [skills/using-superpowers/SKILL.md:1-65]()

---

## Session Injection Pipeline

The meta-skill instructions are injected into the agent session context at initialization. Different harnesses utilize distinct integration mechanisms.

**Diagram: Hook Session Injection Pipeline**
```mermaid
flowchart TD
    subgraph "DiskStorage"
        SKILL_MD["skills/using-superpowers/SKILL.md"]
        HOOKS_JSON["hooks/hooks.json"]
        SESS_START["hooks/session-start"]
        PI_EXT[".pi/extensions/superpowers.ts"]
    end

    subgraph "ExecutionContext"
        HOOKS_JSON -->|"triggers"| SESS_START
        SESS_START -->|"reads"| SKILL_MD
        PI_EXT -->|"readFileSync"| SKILL_MD
        PI_EXT -->|"pi.on context"| BOOTSTRAP["cachedBootstrap"]
    end

    SKILL_MD -->|"Injected into session"| AGENT["Agent Context"]
```
Sources: [skills/using-superpowers/SKILL.md:1-65](), [hooks/hooks.json:1-16](), [hooks/session-start:1-49](), [.pi/extensions/superpowers.ts:11-75]()

**Implementation details:**
- **Pi:** [.pi/extensions/superpowers.ts]() reads `SKILL.md`, strips frontmatter, and injects the bootstrap text as a user message via `pi.on("context")` [.pi/extensions/superpowers.ts:11-75]().
- **Claude Code:** [hooks/hooks.json]() executes [hooks/session-start]() to seed the environment [hooks/hooks.json:1-16]().
- **Codex & Others:** Rely on native skill discovery or extension integration layers [skills/using-superpowers/SKILL.md:52-62]().

Sources: [.pi/extensions/superpowers.ts:11-75](), [hooks/hooks.json:1-16](), [hooks/session-start:1-49]()

---

## The SUBAGENT-STOP Gate

At the top of `skills/using-superpowers/SKILL.md`, a conditional block stops subagents from re-triggering the bootstrap flow:

```xml
<SUBAGENT-STOP>
If you were dispatched as a subagent to execute a specific task, ignore this skill.
</SUBAGENT-STOP>
```

**Rationale:** Subagents receive their scoped instructions from a controller agent. Bypassing the meta-skill prevents infinite recursion and redundant skill discovery overhead in child sessions.

Sources: [skills/using-superpowers/SKILL.md:6-8]()

---

## The Mandatory Invocation Protocol (The 1% Rule)

The meta-skill mandates strict invocation discipline:

> **Invoke relevant or requested skills BEFORE any response or action** — including clarifying questions, exploring the codebase, or checking files [skills/using-superpowers/SKILL.md:20]().

- **The 1% Rule:** If there is a 1% chance a skill applies, invocation is mandatory [skills/using-superpowers/SKILL.md:10-11]().
- **Process vs Implementation:** Process skills (e.g., `brainstorming`, `systematic-debugging`) execute first to establish methodology, followed by domain/implementation skills [skills/using-superpowers/SKILL.md:26-32]().

Sources: [skills/using-superpowers/SKILL.md:10-32]()

---

## Instruction Priority Hierarchy

Conflict resolution across instruction tiers is defined as follows:

| Priority Level | Source | Examples | Binding Rule |
|----------------|--------|----------|--------------|
| 1 (Highest) | **User Instructions** | `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, direct prompts | Always takes precedence [skills/using-superpowers/SKILL.md:63-65]() |
| 2 (Middle) | **Superpowers Skills** | Library skills (`SKILL.md`) | Overrides default behavior [skills/using-superpowers/SKILL.md:63-65]() |
| 3 (Lowest) | **System Prompt** | Base model instructions | Default baseline [skills/using-superpowers/SKILL.md:63-65]() |

Sources: [skills/using-superpowers/SKILL.md:63-65]()

---

## Platform Tool Mappings and References

The meta-skill points to per-harness reference files containing environment configurations and tool equivalents [skills/using-superpowers/SKILL.md:52-62]().

### Codex Tool Notes
- **Multi-Agent Configuration:** Requires `multi_agent = true` in `~/.codex/config.toml` [skills/using-superpowers/references/codex-tools.md:6-8]().
- **Spawning:** `spawn_agent {fork_turns: "none"}` ensures clean context [skills/using-superpowers/references/codex-tools.md:17-20]().
- **Waiting:** `wait_agent` acts as an event subscription with 5–10 minute bounded timeouts [skills/using-superpowers/references/codex-tools.md:41-61]().

### Claude Code Tool Notes
- **Cheaper Orchestration:** For `subagent-driven-development`, a single orchestrator subagent can manage execution on a mid-tier model [skills/using-superpowers/references/claude-code-tools.md:9-27]().

### Gemini CLI Tool Notes
- **Instructions File:** Hierarchical loading of `GEMINI.md` [skills/using-superpowers/references/gemini-tools.md:24]().
- **Subagents:** Dispatched via `invoke_agent` or `@generalist` chat syntax [skills/using-superpowers/references/gemini-tools.md:32]().

### Antigravity Tool Notes
- **Task Tracking:** Maintains task artifacts using `write_to_file` with `IsArtifact: true` [skills/using-superpowers/references/antigravity-tools.md:8-17]().

### Pi Tool Notes
- **Subagents:** Uses `pi-subagents` package when available [skills/using-superpowers/references/pi-tools.md:10-12]().

Sources: [skills/using-superpowers/SKILL.md:52-62](), [skills/using-superpowers/references/codex-tools.md:1-108](), [skills/using-superpowers/references/claude-code-tools.md:1-29](), [skills/using-superpowers/references/gemini-tools.md:1-63](), [skills/using-superpowers/references/antigravity-tools.md:1-23](), [skills/using-superpowers/references/pi-tools.md:1-16]()

---

## Decision Flow

**Diagram: Meta-Skill Invocation and Execution Flow**
```mermaid
flowchart TD
    UserMsg["User Message Received"] --> SubagentCheck{Is agent a subagent?}
    SubagentCheck -->|"Yes"| SubagentStop["Ignore Skill via <SUBAGENT-STOP>"]
    SubagentCheck -->|"No"| PlanModeCheck{Entering plan mode?}
    PlanModeCheck -->|"No"| OnePercentCheck{1% chance skill applies?}
    PlanModeCheck -->|"Yes"| BrainstormCheck{Already brainstormed?}
    BrainstormCheck -->|"No"| InvokeBrainstorm["Invoke brainstorming skill"]
    BrainstormCheck -->|"Yes"| OnePercentCheck
    OnePercentCheck -->|"Yes"| InvokeSkill["Invoke Skill / Announce purpose"]
    OnePercentCheck -->|"No"| Respond["Proceed with standard response"]
    InvokeSkill --> FollowSkill["Follow checklist and execute protocol"]
```
Sources: [skills/using-superpowers/SKILL.md:6-25]()

---

## Red Flags: Rationalization Table

The meta-skill enumerates common rationalizations and their correct behavioral mappings:

| Rationalized Thought | Reality |
|----------------------|---------|
| "This is just a simple question" | Questions are tasks. Check for skills [skills/using-superpowers/SKILL.md:39](). |
| "I need more context first" | Skill check comes BEFORE clarifying questions [skills/using-superpowers/SKILL.md:40](). |
| "Let me explore the codebase first" | Skills tell you HOW to explore. Check first [skills/using-superpowers/SKILL.md:41](). |
| "This doesn't need a formal skill" | If a skill exists, use it [skills/using-superpowers/SKILL.md:44](). |
| "I remember this skill" | Skills evolve. Read current version [skills/using-superpowers/SKILL.md:45](). |
| "The skill is overkill" | Simple things become complex. Use it [skills/using-superpowers/SKILL.md:47](). |

Sources: [skills/using-superpowers/SKILL.md:33-51]()

---

## Code Entity Map

**Diagram: Natural Language Space to Code Entity Space Mapping**
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL_RULE["1% Invocation Rule"]
        NL_PRIORITY["Process vs Implementation Priority"]
        NL_GATE["Subagent Stop Guard"]
    end

    subgraph "CodeEntitySpace"
        SKILL_FILE["skills/using-superpowers/SKILL.md"]
        PI_EXTENSION[".pi/extensions/superpowers.ts"]
        SESSION_HOOK["hooks/session-start"]
        CODEX_REF["skills/using-superpowers/references/codex-tools.md"]
        CLAUDE_REF["skills/using-superpowers/references/claude-code-tools.md"]
        GEMINI_REF["skills/using-superpowers/references/gemini-tools.md"]
    end

    NL_RULE --> SKILL_FILE
    NL_PRIORITY --> SKILL_FILE
    NL_GATE --> SKILL_FILE
    SKILL_FILE --> PI_EXTENSION
    SKILL_FILE --> SESSION_HOOK
    SKILL_FILE --> CODEX_REF
    SKILL_FILE --> CLAUDE_REF
    SKILL_FILE --> GEMINI_REF
```
Sources: [skills/using-superpowers/SKILL.md:1-65](), [.pi/extensions/superpowers.ts:1-75](), [hooks/session-start:1-49](), [skills/using-superpowers/references/codex-tools.md:1-108](), [skills/using-superpowers/references/claude-code-tools.md:1-29](), [skills/using-superpowers/references/gemini-tools.md:1-63]()

---

# Page: brainstorming

# brainstorming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brainstorming/SKILL.md](skills/brainstorming/SKILL.md)
- [skills/writing-plans/SKILL.md](skills/writing-plans/SKILL.md)

</details>



This page is the full reference for the `brainstorming` skill ([skills/brainstorming/SKILL.md:1-4]()), which governs how agents explore and design work before writing any code. It covers invocation rules, the classification paths, the hard gate protocol, first message strategy, design sections, visual companion integration, and spec review loops.

For the broader workflow context in which brainstorming sits — including how it connects to `writing-plans` ([skills/writing-plans/SKILL.md:1-4]()), `subagent-driven-development`, and branch finishing — see [§6.1](). For the meta-skill rule that mandates checking for applicable skills before any action (including before brainstorming), see [§7.1]().

Sources: [skills/brainstorming/SKILL.md:1-4](), [skills/writing-plans/SKILL.md:1-4]()

---

## What the Skill Does

The `brainstorming` skill converts a raw idea into a documented design through structured collaborative dialogue. It enforces a strict gate that prohibits any implementation action until the user has explicitly approved a design [skills/brainstorming/SKILL.md:26-33](). 

The skill lives at [skills/brainstorming/SKILL.md:1-4]() and is accessible via the `superpowers:brainstorming` namespace.

Sources: [skills/brainstorming/SKILL.md:1-33]()

---

## Invocation

| Platform | How to invoke |
|---|---|
| Claude Code | `Skill` tool with `superpowers:brainstorming` |
| Cursor | `superpowers:brainstorming` via skill tool |
| OpenCode | `@superpowers:brainstorming` mention |
| Codex | Automatic on name/description match, or explicit request |
| Gemini CLI | `activate_skill` tool with `brainstorming` |

Sources: [skills/brainstorming/SKILL.md:1-4]()

---

## Look Before You Ask and First Message

Before starting, agents must investigate existing project context [skills/brainstorming/SKILL.md:42-51](). In an existing project or when given context, the agent reads what was referred to and connected code to understand how relevant parts work today before asking questions [skills/brainstorming/SKILL.md:42-51]().

Depending on whether the user has already stated what they want, the agent crafts its first message to echo the shape of the request, state findings, highlight constraints, and invite corrections or open questions [skills/brainstorming/SKILL.md:52-97]().

Sources: [skills/brainstorming/SKILL.md:42-97]()

---

## Process Flow and Path Selection

Diagram: "Brainstorming Control Flow and Path Selection"
```mermaid
flowchart TD
    A["User requests feature/change"] --> B["Invoke superpowers:brainstorming"]
    B --> C{"Check existing context [skills/brainstorming/SKILL.md:42-51]"}
    
    C --> D{"Classify approach & requirements"}
    
    D -- "Spike / Exploration" --> S1["Present question and probe plan [skills/brainstorming/SKILL.md:38-41]"]
    S1 --> S2{"Human approves?"}
    S2 -- "Yes" --> S3["Investigate and report recommendation (throwaway code) [skills/brainstorming/SKILL.md:38-41]"]
    
    D -- "Bounded Change" --> B1["Ask targeted questions [skills/brainstorming/SKILL.md:52-97]"]
    B1 --> B2["Present short design in chat [skills/brainstorming/SKILL.md:26-33]"]
    B2 --> B3{"Human approves?"}
    B3 -- "Yes" --> B4["Proceed to implementation workflow [skills/brainstorming/SKILL.md:26-33]"]
    
    D -- "Architectural / Full Spec" --> A1["Ask clarifying questions [skills/brainstorming/SKILL.md:99-142]"]
    A1 --> A2["Lay out approaches & trade-offs [skills/brainstorming/SKILL.md:26-33]"]
    A2 --> A3["Write design doc [skills/brainstorming/SKILL.md:26-33]"]
    A3 --> A4{"Human approves doc?"}
    A4 -- "Yes" --> A5["Invoke superpowers:writing-plans [skills/writing-plans/SKILL.md:1-12]"]
```
Sources: [skills/brainstorming/SKILL.md:26-142](), [skills/writing-plans/SKILL.md:1-12]()

---

## Visual Brainstorming Companion

The Visual Companion is a browser-based tool for showing mockups and diagrams, offered just-in-time when a question is clearer shown than described [skills/brainstorming/SKILL.md:131]().

Sources: [skills/brainstorming/SKILL.md:131]()

---

## Spec Review and Validation

Once the design is written, it undergoes validation through self-review and optional subagent review before proceeding to `superpowers:writing-plans` [skills/writing-plans/SKILL.md:1-12]().

Sources: [skills/brainstorming/SKILL.md:1-142](), [skills/writing-plans/SKILL.md:1-12]()

---

## Code Entity Mapping

Diagram: "Brainstorming Artifact Integration"
```mermaid
flowchart LR
    SKIL["skills/brainstorming/SKILL.md"] -->|governs| CONV["Collaborative Dialogue"]
    CONV -->|produces design| SPEC["docs/superpowers/specs/"]
    SPEC -->|feeds into| PLAN["skills/writing-plans/SKILL.md"]
```
Sources: [skills/brainstorming/SKILL.md:1-4](), [skills/writing-plans/SKILL.md:1-12]()

---

# Page: writing-plans

# writing-plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brainstorming/SKILL.md](skills/brainstorming/SKILL.md)
- [skills/writing-plans/SKILL.md](skills/writing-plans/SKILL.md)

</details>



## Purpose and Scope

The `writing-plans` skill creates comprehensive implementation plans that decompose feature specifications into bite-sized, executable tasks [skills/writing-plans/SKILL.md:1-10](). This skill acts as the crucial bridge between design and implementation within the Superpowers multi-phase development workflow: brainstorming (design) → writing-plans (planning) → subagent-driven-development or executing-plans (implementation) [skills/writing-plans/SKILL.md:1-10]().

The core philosophy is to write implementation plans tailored for an engineer who possesses zero prior context regarding the codebase or the spec [skills/writing-plans/SKILL.md:10-10](). The writer assumes the implementer writes idiomatic code in the project's language once the exact interface and tests are provided, but requires precise decisions to be locked down: exact files, names, signatures, values from the spec, and verification commands [skills/writing-plans/SKILL.md:10-10]().

Sources: [skills/writing-plans/SKILL.md:1-10]()

## Workflow Integration and Preconditions

The `writing-plans` skill is invoked immediately following the completion and approval of a design spec during the brainstorming phase [skills/brainstorming/SKILL.md:26-33](). Upon invocation, the worker must announce: `"I'm using the writing-plans skill to create the implementation plan."` [skills/writing-plans/SKILL.md:12-12]()

### Superpowers Workflow Transition
```mermaid
graph TD
    subgraph "Phase1Brainstorming [skills/brainstorming/SKILL.md]"
    B1["ExploreContext"] --> B2["PresentDesignApproaches"]
    B2 --> B3["WriteDesignDoc"]
    B3 --> B4["GetApproval"]
    end

    subgraph "Phase2WritingPlans [skills/writing-plans/SKILL.md]"
    B4 -->|"Approved"| W1["InvokeWritingPlans"]
    W1 --> W2["ScopeCheck"]
    W2 --> W3["FileStructureMapping"]
    W3 --> W4["WriteTasksTDD"]
    W4 --> W5["PlanReviewLoop"]
    end

    subgraph "Phase3Implementation"
    W5 -->|"Approved"| I1["ExecutionHandoff"]
    I1 --> I2["SuperpowersSubagentDrivenDevelopment"]
    I1 --> I3["SuperpowersExecutingPlans"]
    end

    style W1 stroke-width:4px
```
Sources: [skills/brainstorming/SKILL.md:26-33](), [skills/writing-plans/SKILL.md:10-22]()

**Execution Context and Scope Checks:**
- **Worktree Isolation:** If working in an isolated worktree, it should have been initialized via `superpowers:using-git-worktrees` prior to planning [skills/writing-plans/SKILL.md:14-15]().
- **Plan Storage:** Plans are saved to `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md` unless overridden by user preferences [skills/writing-plans/SKILL.md:16-18]().
- **Scope Check:** If a spec covers multiple independent subsystems, the planner must break the work into separate plans—one per subsystem—ensuring each plan produces independently testable software [skills/writing-plans/SKILL.md:19-22]().

Sources: [skills/writing-plans/SKILL.md:10-22]()

## File Structure Mapping and Task Right-Sizing

Before writing individual tasks, the planner maps out the file structure and decomposition strategy [skills/writing-plans/SKILL.md:23-25]().

- **Design Units:** Define units with clear boundaries and well-defined interfaces where each file holds a single clear responsibility [skills/writing-plans/SKILL.md:26-27]().
- **Cohesion:** Files that change together live together; split by responsibility rather than arbitrary technical layers [skills/writing-plans/SKILL.md:29-29]().
- **Codebase Patterns:** Respect established patterns in existing codebases, but incorporate file splits if an existing file being modified has grown unwieldy [skills/writing-plans/SKILL.md:30-31]().

### Task Right-Sizing and Granularity
A task is defined as the smallest unit that carries its own test cycle and represents a discrete review gate [skills/writing-plans/SKILL.md:34-41](). Setup, configuration, and scaffolding steps are folded into the task whose deliverable requires them [skills/writing-plans/SKILL.md:37-38](). 

Every task follows a strict 5-step TDD cycle:

| Step | Action | Granularity Requirement |
| :--- | :--- | :--- |
| **1** | Write the failing test | Include exact test code and assertions using spec values [skills/writing-plans/SKILL.md:46-46, 146-147]() |
| **2** | Run test to verify failure | Provide exact test command and expected failure output [skills/writing-plans/SKILL.md:47-47, 152-153]() |
| **3** | Implement minimal code | Provide signature, file path, and exact values; implementer writes body [skills/writing-plans/SKILL.md:48-48, 148-151]() |
| **4** | Run test to verify pass | Provide exact test command and expected PASS output [skills/writing-plans/SKILL.md:49-49, 152-153]() |
| **5** | Commit | Provide `git add` and `git commit` commands [skills/writing-plans/SKILL.md:50-50]() |

Sources: [skills/writing-plans/SKILL.md:23-51]()

## Plan Document Header Structure

Every plan document must start with a standardized header block containing metadata, global constraints, and the Review Focus [skills/writing-plans/SKILL.md:52-90]().

```markdown
# [Feature Name] Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences about approach]

**Tech Stack:** [Key technologies/libraries]

**Spec:** [path to the spec/design doc this plan implements]

## Global Constraints
[Project-wide requirements — version floors, dependency limits, naming and copy rules, platform requirements — one line each, copied verbatim from spec.]

## Review Focus
[Five input classes or failure modes implied by the spec that no task's tests exercise directly, along with the expected behavior and corresponding test mapping.]
```

Sources: [skills/writing-plans/SKILL.md:52-90]()

## Task Structure and Interfaces

Each task block explicitly declares affected files, consumption interfaces, production outputs, and granular steps [skills/writing-plans/SKILL.md:92-138]().

```markdown
### Task N: [Component Name]

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: [Exact signatures used from earlier tasks]
- Produces: [Exact function names, parameter and return types for later tasks]

- [ ] **Step 1: Write the failing test**
...
```

The **Interfaces** block (`Consumes` / `Produces`) is critical because an implementer subagent operates within a task-scoped workspace and relies entirely on this block to understand neighboring contracts [skills/writing-plans/SKILL.md:102-107]().

Sources: [skills/writing-plans/SKILL.md:92-138]()

## Plan Review Loop and Execution Handoff

Once written, the plan undergoes a review loop to verify completeness, spec alignment, and buildability [skills/writing-plans/SKILL.md:141-159](). After approval, the plan is handed off to execution engines [skills/writing-plans/SKILL.md:10-15]().

### From Natural Language Space to Code Entity Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpacePlan"
    T1["TaskNComponentDefinition"]
    R1["SpecRequirementsAndConstraints"]
    end

    subgraph "CodeEntitySpaceExecution"
    I1["ImplementerSubagent"]
    C1["SourceCodeFiles"]
    T2["TestSuiteTestFiles"]
    end

    subgraph "VerificationLayer"
    SC1["SpecComplianceReviewer"]
    CQ1["CodeQualityReviewer"]
    end

    T1 --> I1
    R1 --> SC1
    I1 --> C1
    I1 --> T2
    C1 --> SC1
    C1 --> CQ1
    SC1 -->|"StatusVerified"| CQ1
    CQ1 -->|"StatusApproved"| Final["TaskComplete"]
```
Sources: [skills/writing-plans/SKILL.md:10-15](), [skills/writing-plans/SKILL.md:141-159]()

Execution proceeds via two main paths:
1. **Subagent-Driven Development (Recommended):** Uses `superpowers:subagent-driven-development` to dispatch isolated subagents per task with rigorous two-stage review [skills/writing-plans/SKILL.md:59-60]().
2. **Inline Execution:** Uses `superpowers:executing-plans` to execute tasks sequentially within the current session [skills/writing-plans/SKILL.md:59-60]().

Sources: [skills/writing-plans/SKILL.md:10-60](), [skills/writing-plans/SKILL.md:141-159]()

---

# Page: subagent-driven-development

# subagent-driven-development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md](docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md)
- [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md](docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md)
- [skills/subagent-driven-development/SKILL.md](skills/subagent-driven-development/SKILL.md)
- [skills/subagent-driven-development/implementer-prompt.md](skills/subagent-driven-development/implementer-prompt.md)
- [skills/subagent-driven-development/re-review-prompt.md](skills/subagent-driven-development/re-review-prompt.md)
- [skills/subagent-driven-development/task-reviewer-prompt.md](skills/subagent-driven-development/task-reviewer-prompt.md)

</details>



## Purpose and Scope

This page documents the `subagent-driven-development` (SDD) skill definition, detailing its process flow, execution ledger, ruling mechanism, model tier selection, task-scoped review stages, helper scripts, and prompt templates. SDD enforces structured, plan-driven software execution by dispatching fresh subagents per task, running task-scoped reviews (spec compliance and code quality), executing convergent fix loops, and performing a broad whole-branch final review.

Sources: [skills/subagent-driven-development/SKILL.md:1-12](), [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:1-4]()

---

## Core Principle and Process Flow

The SDD workflow is governed by a core quality formula combining isolated task execution, rigorous per-task verification, and branch-level final review [skills/subagent-driven-development/SKILL.md:10-12]():

**Fresh subagent per task + Task review (Spec Compliance + Code Quality) + Broad final review = High Quality, Fast Iteration**

Controllers never allow subagents to inherit main session history; instead, they construct exact contexts. Execution is continuous (no "Should I continue?" prompts) and relies on runtime rulings rather than stalls [skills/subagent-driven-development/SKILL.md:10-26]().

### Diagram: SDD Execution Process Flow
```mermaid
graph TB
    subgraph "Preparation"
        Setup["Setup: worktree, ledger check, read plan"]
    end

    subgraph "Per-Task Loop"
        DispatchImpl["Dispatch implementer implementer-prompt.md"]
        Questions["Implementer questions?"]
        Implement["Implement, test, commit, self-review"]
        GenerateReviewPackage["Generate review package task-reviewer-prompt.md"]
        ReviewApproved["Spec and quality approved?"]
        FixRound["Fix round R (1 to 5)"]
        DispatchReReview["Dispatch re-review re-review-prompt.md"]
        AppendCompletion["Append completion to ledger"]
    end

    subgraph "Completion"
        MoreTasks["More tasks remain?"]
        DispatchFinalReviewer["Dispatch final code reviewer"]
        FinalReviewClean["Delete workspace and finish"]
    end

    Setup --> DispatchImpl
    DispatchImpl --> Questions
    Questions --> Implement
    Implement --> GenerateReviewPackage
    GenerateReviewPackage --> ReviewApproved
    ReviewApproved -->|"yes"| AppendCompletion
    ReviewApproved -->|"no"| FixRound
    FixRound --> DispatchReReview
    DispatchReReview --> AppendCompletion
    AppendCompletion --> MoreTasks
    MoreTasks -->|"yes"| DispatchImpl
    MoreTasks -->|"no"| DispatchFinalReviewer
    DispatchFinalReviewer --> FinalReviewClean
```
Sources: [skills/subagent-driven-development/SKILL.md:61-99](), [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:101-120]()

---

## When to Use

SDD is selected when an implementation plan exists with mostly independent tasks and subagent tools are supported.

### Diagram: SDD Decision Matrix
```mermaid
graph TD
    Start["Start"]
    Plan["Have implementation plan?"]
    Independent["Tasks mostly independent?"]
    Session["Partner chose inline, or no subagent tool?"]
    UseSDD["subagent-driven-development"]
    UseExec["executing-plans"]
    Manual["Manual execution or brainstorm first"]
    
    Start --> Plan
    Plan -->|"yes"| Independent
    Plan -->|"no"| Manual
    Independent -->|"yes"| Session
    Independent -->|"no"| Manual
    Session -->|"yes"| UseExec
    Session -->|"no"| UseSDD
```
Sources: [skills/subagent-driven-development/SKILL.md:33-51]()

### Comparison: SDD vs Inline Execution (`executing-plans`)

| Feature | subagent-driven-development | executing-plans |
| :--- | :--- | :--- |
| **Context Model** | Fresh subagent per task [skills/subagent-driven-development/SKILL.md:54-54]() | Single continuous session history [skills/subagent-driven-development/SKILL.md:54-54]() |
| **Review Cadence** | Task-scoped review after each task [skills/subagent-driven-development/SKILL.md:55-55]() | Whole-branch review at completion [skills/subagent-driven-development/SKILL.md:55-55]() |
| **Resource Cost** | Fresh context per task and review [skills/subagent-driven-development/SKILL.md:56-56]() | One context plus final reviewer [skills/subagent-driven-development/SKILL.md:56-56]() |
| **Workspace** | Shares plan workspace and ledger [skills/subagent-driven-development/SKILL.md:57-57]() | Shares plan workspace and ledger [skills/subagent-driven-development/SKILL.md:57-57]() |

Sources: [skills/subagent-driven-development/SKILL.md:53-58]()

---

## Workspace Architecture and Helper Scripts

Each implementation plan owns an isolated workspace under `<repo-root>/.superpowers/sdd/<plan-slug>/` [skills/subagent-driven-development/SKILL.md:113-118](). Helper scripts automate workspace creation, brief generation, and diff packaging.

| Script / Artifact | Purpose | Path |
| :--- | :--- | :--- |
| `sdd-workspace` | Resolves absolute path for plan artifacts and git-ignored storage | `scripts/sdd-workspace` [skills/subagent-driven-development/SKILL.md:113-118]() |
| `task-brief` | Extracts task instructions for implementer subagents | `scripts/task-brief` [skills/subagent-driven-development/task-reviewer-prompt.md:23-23]() |
| `review-package` | Computes base-to-head diff for reviewer subagents | `scripts/review-package` [skills/subagent-driven-development/task-reviewer-prompt.md:36-36]() |
| Progress Ledger | Tracks task completion, decisions, and rulings | `<workspace>/progress.md` [skills/subagent-driven-development/SKILL.md:119-119]() |

Sources: [skills/subagent-driven-development/SKILL.md:113-119](), [skills/subagent-driven-development/task-reviewer-prompt.md:23-44]()

---

## Subagent Prompt Templates and Protocols

SDD relies on structured subagent prompt templates that enforce strict boundaries, reporting contracts, and verification protocols.

### Implementer Protocol (`implementer-prompt.md`)
Implementer subagents operate in a bounded scope. They must ask questions before starting if requirements are unclear, perform self-reviews, and report back using a structured status contract [skills/subagent-driven-development/implementer-prompt.md:15-153]().

| Implementer Status | Definition | Controller Action |
| :--- | :--- | :--- |
| `DONE` | Successfully implemented and tested [skills/subagent-driven-development/implementer-prompt.md:142-142]() | Proceed to task review dispatch [skills/subagent-driven-development/SKILL.md:71-72]() |
| `DONE_WITH_CONCERNS` | Completed work with minor doubts [skills/subagent-driven-development/implementer-prompt.md:151-151]() | Review logged concerns and proceed [skills/subagent-driven-development/implementer-prompt.md:151-151]() |
| `NEEDS_CONTEXT` | Lacks necessary information [skills/subagent-driven-development/implementer-prompt.md:152-152]() | Provide context and re-dispatch [skills/subagent-driven-development/implementer-prompt.md:152-152]() |
| `BLOCKED` | Cannot complete task | Escalate to human or upgrade model tier [skills/subagent-driven-development/implementer-prompt.md:151-152]() |

Sources: [skills/subagent-driven-development/implementer-prompt.md:142-153]()

### Reviewer and Re-Reviewer Protocols
- **Task Reviewer (`task-reviewer-prompt.md`)**: Evaluates the diff against `[BRIEF_FILE]` and `[GLOBAL_CONSTRAINTS]` providing two verdicts: Spec Compliance (Missing, Extra, Misunderstood) and Code Quality (structure, tests, maintainability) [skills/subagent-driven-development/task-reviewer-prompt.md:1-122]().
- **Scoped Re-Reviewer (`re-review-prompt.md`)**: Verifies that specific findings from previous review rounds were addressed and inspects fix diffs for new regression without re-reviewing unmodified code [skills/subagent-driven-development/re-review-prompt.md:1-63]().

Sources: [skills/subagent-driven-development/task-reviewer-prompt.md:1-122](), [skills/subagent-driven-development/re-review-prompt.md:1-63]()

---

## Fix Loop and Circuit Breaker

When a task review returns spec failure or Critical/Important findings, SDD invokes a convergent fix loop with a circuit breaker [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:46-59]().

- **Rounds 1–3**: Resume the original implementer in place with verbatim findings [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:50-55]().
- **Rounds 4–5**: Dispatch a fresh implementer on a more capable model tier [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:57-59]().
- **Circuit Breaker (Trip at 5)**: If five rounds fail, the controller stops dispatching, adjudicates open findings against the plan, and either ledgers known-open items or triggers the `BLOCKED` stop condition [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:82-95]().

Sources: [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:46-95]()

---

## Technical Data Flow: Natural Language to Code Entities

The following diagram bridges natural language planning documents and user-facing process steps to concrete script executions, subagent prompts, and code repository state changes.

### Diagram: Technical Data Flow from Natural Language to Code Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        Plan["implementation-plan.md"]
        Briefs["scripts/task-brief"]
        ImplPrompt["implementer-prompt.md"]
        TaskRevPrompt["task-reviewer-prompt.md"]
    end

    subgraph "Code Entity Space"
        Controller["MainSessionAgent"]
        Workspace["sddWorkspaceDir"]
        TaskTool["TaskToolDispatch"]
        Git["gitCommitAndDiff"]
        RPackage["scripts/review-package"]
    end

    subgraph "Subagent Contexts"
        ImplAgent["ImplementerSubagent"]
        TaskRevAgent["TaskReviewerSubagent"]
    end

    Plan --> Controller
    Controller --> Briefs
    Briefs -->|"Writes task-brief.md"| Workspace
    Controller --> ImplPrompt
    ImplPrompt --> TaskTool
    TaskTool -->|"Reads task-brief.md"| ImplAgent
    ImplAgent --> Git
    ImplAgent -->|"Writes report.md"| Workspace
    Controller --> RPackage
    RPackage -->|"Writes review.diff"| Workspace
    Controller --> TaskRevPrompt
    TaskRevPrompt --> TaskTool
    TaskTool -->|"Reads review.diff"| TaskRevAgent
    TaskRevAgent -->|"Reports findings"| Controller
```
Sources: [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:54-92](), [skills/subagent-driven-development/scripts/review-package:1-46]()

Sources: [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:54-92](), [skills/subagent-driven-development/scripts/review-package:1-46]()

---

# Page: test-driven-development

# test-driven-development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/test-driven-development/SKILL.md](skills/test-driven-development/SKILL.md)
- [skills/test-driven-development/writing-good-tests.md](skills/test-driven-development/writing-good-tests.md)

</details>



This wiki page documents the `test-driven-development` skill (`skills/test-driven-development/SKILL.md`), detailing its Iron Law, the mandatory RED-GREEN-REFACTOR execution cycle, common rationalizations, and advanced test-writing guardrails defined in `skills/test-driven-development/writing-good-tests.md`.

Sources: [skills/test-driven-development/SKILL.md:1-15](), [skills/test-driven-development/writing-good-tests.md:1-10]()

---

## 1. Skill Metadata and Scope

The `test-driven-development` skill governs how agents write code during plan execution, feature implementation, and bug fixing. 

| Field | Value |
|---|---|
| **File Path** | `skills/test-driven-development/SKILL.md` |
| **Skill Name** | `test-driven-development` |
| **Trigger Description** | `Use when implementing any feature or bugfix, before writing implementation code` |
| **Companion Reference** | `skills/test-driven-development/writing-good-tests.md` |

**When to Use:**
- New features (`[skills/test-driven-development/SKILL.md:19-19]()`)
- Bug fixes (`[skills/test-driven-development/SKILL.md:20-20]()`)
- Refactoring (`[skills/test-driven-development/SKILL.md:21-21]()`)
- Behavior changes (`[skills/test-driven-development/SKILL.md:22-22]()`)

**Exceptions (Require Human Partner Approval):**
- Throwaway prototypes (`[skills/test-driven-development/SKILL.md:25-25]()`)
- Generated code (`[skills/test-driven-development/SKILL.md:26-26]()`)
- Configuration files (`[skills/test-driven-development/SKILL.md:27-27]`)

Sources: [skills/test-driven-development/SKILL.md:1-30]()

---

## 2. The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

If production code is written before its test exists and is observed failing, that code must be deleted immediately (`[skills/test-driven-development/SKILL.md:31-37]()`). There are no exceptions:
- Do not keep the premature code as a "reference" (`[skills/test-driven-development/SKILL.md:40-40]`).
- Do not "adapt" it while writing tests (`[skills/test-driven-development/SKILL.md:41-41]`).
- Do not look at it (`[skills/test-driven-development/SKILL.md:42-42]`).
- Delete means delete; implementation must proceed fresh from the tests (`[skills/test-driven-development/SKILL.md:43-45]`).

Sources: [skills/test-driven-development/SKILL.md:31-46]()

---

## 3. The RED-GREEN-REFACTOR Cycle

The execution lifecycle consists of three strict phases, each bounded by mandatory verification gates (`[skills/test-driven-development/SKILL.md:47-68]()`).

**Diagram: RED-GREEN-REFACTOR Cycle to Code Entity Space**
```mermaid
flowchart TD
    Red["WriteFailingTest\n(skills/test-driven-development/SKILL.md)"]
    VerifyRed["VerifyRed\n(npm test path/to/test.test.ts)"]
    Green["WriteMinimalCode\n(skills/test-driven-development/SKILL.md)"]
    VerifyGreen["VerifyGreen\n(npm test path/to/test.test.ts)"]
    Refactor["RefactorCleanup\n(skills/test-driven-development/SKILL.md)"]

    Red --> VerifyRed
    VerifyRed -->|"FailsCorrectly"| Green
    VerifyRed -->|"PassesOrErrors"| Red
    Green --> VerifyGreen
    VerifyGreen -->|"Passes"| Refactor
    VerifyGreen -->|"Fails"| Green
    Refactor --> VerifyGreen
```
Sources: [skills/test-driven-development/SKILL.md:47-68](), [skills/test-driven-development/SKILL.md:113-129](), [skills/test-driven-development/SKILL.md:168-184]()

### Phase Breakdown
1. **RED**: Write one minimal test showing what should happen (`[skills/test-driven-development/SKILL.md:71-74]()`).
2. **Verify RED**: Run the test command (`npm test path/to/test.test.ts`) and confirm it fails for the expected missing feature, not because of syntax or typos (`[skills/test-driven-development/SKILL.md:113-125]()`).
3. **GREEN**: Write the simplest possible implementation to pass the test (`[skills/test-driven-development/SKILL.md:130-132]()`). Avoid YAGNI violations or unrequested options (`[skills/test-driven-development/SKILL.md:160-160]()`).
4. **Verify GREEN**: Run the test suite and verify that the test passes, all other project tests pass, and the output is pristine (`[skills/test-driven-development/SKILL.md:168-179]()`).
5. **REFACTOR**: Remove duplication, improve names, and extract helpers while keeping tests green (`[skills/test-driven-development/SKILL.md:195-202]()`).

Sources: [skills/test-driven-development/SKILL.md:47-207]()

---

## 4. Rationalization Table

Superpowers explicitly identifies common excuses for bypassing TDD and provides strict rebuttals (`[skills/test-driven-development/SKILL.md:222-229]()`):

| Excuse | Reality |
|---|---|
| "Too simple to test" | Simple code breaks. Testing takes 30 seconds (`[skills/test-driven-development/SKILL.md:226-226]()`). |
| "I'll test after" | Tests written after pass immediately, proving nothing. They test implementation instead of behavior and miss forgotten edge cases (`[skills/test-driven-development/SKILL.md:227-227]()`). |
| "Tests after achieve same goals" | Tests-after answer "what does this do?", while tests-first answer "what should this do?" They are biased by existing code (`[skills/test-driven-development/SKILL.md:228-228]()`). |
| "Already manually tested" | Manual testing is ad-hoc, unrecorded, and unre-runnable. Automated tests run identically every time (`[skills/test-driven-development/SKILL.md:229-229]()`). |

Sources: [skills/test-driven-development/SKILL.md:222-229]()

---

## 5. Writing Good Tests Reference

Advanced rules for keeping tests honest are codified in `skills/test-driven-development/writing-good-tests.md` (`[skills/test-driven-development/writing-good-tests.md:1-20]()`).

**Diagram: Test Quality Principles to Code Artifacts**
```mermaid
flowchart TD
    WGT["writing-good-tests.md\n(skills/test-driven-development/writing-good-tests.md)"]
    P1["NameTheBreak\n(Principle 1)"]
    P2["ExerciseRealThing\n(Principle 2)"]
    Check1["GateFunction\n(Derive expectations without code under test)"]
    Check2["MockDiscipline\n(Mock slow/external levels only)"]

    WGT --> P1
    WGT --> P2
    P1 --> Check1
    P2 --> Check2
```
Sources: [skills/test-driven-development/writing-good-tests.md:1-150]()

### Core Principles
- **Name the Break:** Every test must name the specific production change that should make it fail (`[skills/test-driven-development/writing-good-tests.md:20-25]()`). Avoid mirror assertions or change detectors (`[skills/test-driven-development/writing-good-tests.md:33-45]()`).
- **Exercise the Real Thing:** Mocks earn no assertions; test real component behavior (`[skills/test-driven-development/writing-good-tests.md:83-86]()`). Mock only at the correct boundary (slow or external operations) (`[skills/test-driven-development/writing-good-tests.md:99-102]()`).
- **Production Classes Carry Production Methods Only:** Test-only helpers or cleanup methods must live in test utilities, never on production classes (`[skills/test-driven-development/writing-good-tests.md:124-127]()`).
- **The Mutation Check:** Before finishing, mentally mutate production code (constants, branches, side effects) to verify that at least one test fails (`[skills/test-driven-development/writing-good-tests.md:157-169]()`).

Sources: [skills/test-driven-development/writing-good-tests.md:1-174]()

---

## 6. Relationship to Development Workflows

The TDD skill integrates directly into plan execution and code review pipelines (`[skills/test-driven-development/SKILL.md:320]`, `[skills/requesting-code-review/SKILL.md:66-66]()`).

Sources: [skills/test-driven-development/SKILL.md:320](), [skills/requesting-code-review/SKILL.md:66-66]()

---

# Page: systematic-debugging

# systematic-debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/systematic-debugging/SKILL.md](skills/systematic-debugging/SKILL.md)
- [skills/systematic-debugging/condition-based-waiting-example.ts](skills/systematic-debugging/condition-based-waiting-example.ts)
- [skills/systematic-debugging/condition-based-waiting.md](skills/systematic-debugging/condition-based-waiting.md)
- [skills/systematic-debugging/defense-in-depth.md](skills/systematic-debugging/defense-in-depth.md)
- [skills/systematic-debugging/find-polluter.sh](skills/systematic-debugging/find-polluter.sh)
- [skills/systematic-debugging/root-cause-tracing.md](skills/systematic-debugging/root-cause-tracing.md)
- [tests/systematic-debugging/test-find-polluter.sh](tests/systematic-debugging/test-find-polluter.sh)

</details>



This page documents the `systematic-debugging` skill: its Iron Law, four mandatory phases, supporting techniques (`root-cause-tracing.md`, `defense-in-depth.md`, `condition-based-waiting.md`, and `find-polluter.sh`), and integration with the TDD and verification workflows. This skill governs how an agent approaches any bug, test failure, or unexpected behavior — defining the *investigation process* rather than the fix itself. 

Sources: [skills/systematic-debugging/SKILL.md:1-13]()

---

## Purpose and Scope

The `systematic-debugging` skill enforces a structured, evidence-first approach to resolving technical issues. Its premise is that random fixes waste time, mask root causes, and introduce new bugs. The skill replaces guess-and-check behavior with a four-phase protocol that must be completed in order. 

*   **Skill location:** [skills/systematic-debugging/SKILL.md:1-4]()
*   **Trigger description:** `Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes` [skills/systematic-debugging/SKILL.md:2-3]()

Sources: [skills/systematic-debugging/SKILL.md:1-14]()

---

## The Iron Law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

Phase 1 (Root Cause Investigation) is a hard gate. An agent cannot propose any fix until Phase 1 is complete. Violating the letter of the process is defined as violating the spirit of it. 

Sources: [skills/systematic-debugging/SKILL.md:14-22]()

---

## When the Skill Applies

This skill applies to **any** technical issue, including test failures, production bugs, performance problems, and build failures. 

### High-Pressure Scenarios
The skill is explicitly required when the temptation to skip is greatest:

| Situation | Why Skipping Is Tempting | Why You Must Not |
|---|---|---|
| Time pressure / emergency | Guessing feels faster | Systematic is faster than thrashing [skills/systematic-debugging/SKILL.md:42-42]() |
| "Just one quick fix" | Fix seems obvious | Simple bugs have root causes too [skills/systematic-debugging/SKILL.md:40-40]() |
| Already tried multiple fixes | Exhaustion / sunk cost | Signals architectural problem [skills/systematic-debugging/SKILL.md:199-205]() |
| Previous fix didn't work | Frustration | New info requires re-analysis [skills/systematic-debugging/SKILL.md:194-195]() |
| Don't fully understand issue | Uncertainty | Rushing guarantees rework [skills/systematic-debugging/SKILL.md:41-41]() |

Sources: [skills/systematic-debugging/SKILL.md:24-45]()

---

## The Four Phases

Agents MUST complete each phase before proceeding to the next. 

### Phase 1: Root Cause Investigation
**Goal:** Understand the failure before touching code [skills/systematic-debugging/SKILL.md:48-50]().

1.  **Read Error Messages Carefully:** Do not skip past errors; they often contain the exact solution. Read stack traces completely, noting line numbers and file paths [skills/systematic-debugging/SKILL.md:52-56]().
2.  **Reproduce Consistently:** Identify exact steps to trigger the issue reliably. If not reproducible, gather more data rather than guessing [skills/systematic-debugging/SKILL.md:58-62]().
3.  **Check Recent Changes:** Review `git diff` and recent commits for code, dependency, or configuration changes [skills/systematic-debugging/SKILL.md:64-68]().
4.  **Gather Evidence in Multi-Component Systems:** Before proposing fixes in complex systems, add diagnostic instrumentation at component boundaries to log entering/exiting data and verify environment propagation [skills/systematic-debugging/SKILL.md:70-85]().
5.  **Trace Data Flow:** Use the backward tracing technique to find where a bad value originates [skills/systematic-debugging/SKILL.md:108-119]().

Sources: [skills/systematic-debugging/SKILL.md:46-119]()

### Phase 2: Pattern Analysis
**Goal:** Identify the delta between working and broken states [skills/systematic-debugging/SKILL.md:120-122]().

*   **Find Working Examples:** Locate similar code in the codebase that functions correctly [skills/systematic-debugging/SKILL.md:124-126]().
*   **Compare Against References:** Read reference implementations completely; do not skim [skills/systematic-debugging/SKILL.md:128-131]().
*   **Identify Differences:** List every difference, no matter how small, and do not assume they cannot matter [skills/systematic-debugging/SKILL.md:133-137]().

Sources: [skills/systematic-debugging/SKILL.md:120-142]()

### Phase 3: Hypothesis and Testing
**Goal:** Verify the theory with minimal intervention [skills/systematic-debugging/SKILL.md:143-145]().

*   **Form Single Hypothesis:** State clearly: "I think X is the root cause because Y" [skills/systematic-debugging/SKILL.md:147-150]().
*   **Test Minimally:** Make the smallest possible change to test the hypothesis (one variable at a time) [skills/systematic-debugging/SKILL.md:152-155]().
*   **Verify:** If it fails, form a new hypothesis; do not layer fixes on top of each other [skills/systematic-debugging/SKILL.md:157-160]().

Sources: [skills/systematic-debugging/SKILL.md:143-167]()

### Phase 4: Implementation
**Goal:** Apply the permanent fix [skills/systematic-debugging/SKILL.md:168-170]().

1.  **Create Failing Test Case:** Use `superpowers:test-driven-development` to write a reproduction test [skills/systematic-debugging/SKILL.md:172-177]().
2.  **Implement Single Fix:** Address the root cause; no "while I'm here" refactoring or bundled improvements [skills/systematic-debugging/SKILL.md:179-183]().
3.  **Verify Fix:** Ensure the test passes and no other tests are broken using `superpowers:verification-before-completion` [skills/systematic-debugging/SKILL.md:185-189]().

Sources: [skills/systematic-debugging/SKILL.md:168-190]()

---

## Code Entity Mapping: Debugging Workflow

This diagram bridges the natural language space to code-level actions and utility scripts provided in the skill directory.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["RootCauseInvestigation"]
        P2["PatternAnalysis"]
        P3["HypothesisAndTesting"]
        P4["Implementation"]
    end

    subgraph "CodeEntitySpace"
        RC_TRACING["root-cause-tracing.md"]
        FIND_POLLUTER["find-polluter.sh"]
        COND_WAITING_MD["condition-based-waiting.md"]
        DEFENSE_IN_DEPTH_MD["defense-in-depth.md"]
        TDD_SKILL["superpowers:test-driven-development"]
        WAIT_FOR_EVENT_COUNT["waitForEventCount()"]
        COND_WAITING_TS["condition-based-waiting-example.ts"]
    end

    P1 -->|Trace backward through stack| RC_TRACING
    P1 -->|Identify state-leaking test| FIND_POLLUTER
    P3 -->|Replace flaky sleep with poll| COND_WAITING_MD
    COND_WAITING_MD -->|Implementation helper| COND_WAITING_TS
    COND_WAITING_TS -->|Specific utility| WAIT_FOR_EVENT_COUNT
    P4 -->|Write failing test| TDD_SKILL
    P4 -->|Add multi-layer validation| DEFENSE_IN_DEPTH_MD
```

Sources: [skills/systematic-debugging/SKILL.md:112-114](), [skills/systematic-debugging/root-cause-tracing.md:1-8](), [skills/systematic-debugging/find-polluter.sh:1-4](), [skills/systematic-debugging/defense-in-depth.md:7-8](), [skills/systematic-debugging/condition-based-waiting-example.ts:152-152]()

---

## Advanced Techniques

### Root Cause Tracing
When errors appear deep in the call stack (e.g., `git init` in the wrong directory), agents must trace backward through the call chain until the original trigger is found [skills/systematic-debugging/root-cause-tracing.md:5-7]().

**Instrumentation Pattern:**
```typescript
// Add to problematic operation to see call chain
const stack = new Error().stack;
console.error('DEBUG context:', { 
  directory, 
  cwd: process.cwd(),
  stack 
});
```
Sources: [skills/systematic-debugging/root-cause-tracing.md:72-79]()

### Defense-in-Depth
Instead of a single validation check, the skill encourages "Defense-in-Depth" by validating at every layer data passes through to make bugs structurally impossible [skills/systematic-debugging/defense-in-depth.md:7-8]().

1.  **Layer 1: Entry Point Validation:** Reject invalid input at API boundaries (e.g., checking if `workingDirectory` exists) [skills/systematic-debugging/defense-in-depth.md:22-38]().
2.  **Layer 2: Business Logic Validation:** Ensure data makes sense for the specific operation [skills/systematic-debugging/defense-in-depth.md:40-49]().
3.  **Layer 3: Environment Guards:** Prevent dangerous operations in specific contexts (e.g., refusing `git init` outside temp dirs in `NODE_ENV === 'test'`) [skills/systematic-debugging/defense-in-depth.md:52-70]().
4.  **Layer 4: Debug Instrumentation:** Capture context for forensics via logging or stack traces [skills/systematic-debugging/defense-in-depth.md:72-84]().

Sources: [skills/systematic-debugging/defense-in-depth.md:20-86]()

### Condition-Based Waiting
To eliminate flaky tests, agents must replace arbitrary `setTimeout` or `sleep` calls with polling for specific conditions [skills/systematic-debugging/condition-based-waiting.md:5-7]().

The `condition-based-waiting-example.ts` file provides concrete implementations of `waitForEvent`, `waitForEventCount`, and `waitForEventMatch` utilities [skills/systematic-debugging/condition-based-waiting.md:81-82]().

**Code Pattern:**
```typescript
// Use domain-specific helpers from condition-based-waiting-example.ts
await waitForEventCount(threadManager, threadId, 'TOOL_CALL', 2);
```
Sources: [skills/systematic-debugging/condition-based-waiting-example.ts:152-152](), [skills/systematic-debugging/condition-based-waiting.md:61-80]()

### Identifying Test Pollution with find-polluter.sh
When tests fail due to side effects from previous tests, the `find-polluter.sh` script can be used to isolate the specific file causing the issue by running tests one-by-one and checking for the appearance of pollution (unwanted files/state) [skills/systematic-debugging/find-polluter.sh:1-5]().

The script takes two arguments: the file or directory to check for pollution, and a test pattern [skills/systematic-debugging/find-polluter.sh:8-15](). For example:
```bash
bash ./find-polluter.sh '.git' 'src/**/*.test.ts'
```
This command searches for tests matching `src/**/*.test.ts` and identifies which one creates a `.git` directory [skills/systematic-debugging/root-cause-tracing.md:101-105]().

The `tests/systematic-debugging/test-find-polluter.sh` script provides test coverage for `find-polluter.sh`, verifying that it correctly handles paths, leading `./` prefixes, and missing matches [tests/systematic-debugging/test-find-polluter.sh:64-83]().

Sources: [skills/systematic-debugging/find-polluter.sh:1-72](), [tests/systematic-debugging/test-find-polluter.sh:1-90]()

---

## Natural Language to Code Entity Mapping: Bisection & Waiting Utilities

This diagram maps conceptual debugging challenges (test pollution and flakiness) directly to their implementing shell scripts and TypeScript utilities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_POLLUTION["IdentifyStateLeakingTest"]
        NL_FLAKY["EliminateFlakyTimeouts"]
    end

    subgraph "CodeEntitySpace"
        FP_SH["find-polluter.sh"]
        TEST_FP_SH["tests/systematic-debugging/test-find-polluter.sh"]
        CB_EX["condition-based-waiting-example.ts"]
        W_EVENT["waitForEvent()"]
        W_COUNT["waitForEventCount()"]
        W_MATCH["waitForEventMatch()"]
    end

    NL_POLLUTION --> FP_SH
    FP_SH --> TEST_FP_SH
    NL_FLAKY --> CB_EX
    CB_EX --> W_EVENT
    CB_EX --> W_COUNT
    CB_EX --> W_MATCH
```

Sources: [skills/systematic-debugging/find-polluter.sh:1-72](), [tests/systematic-debugging/test-find-polluter.sh:1-90](), [skills/systematic-debugging/condition-based-waiting-example.ts:1-158]()

---

## Architectural Escalation: The 3-Fix Rule

If three or more fix attempts fail, the agent MUST stop and question the fundamental architecture [skills/systematic-debugging/SKILL.md:192-198]().

```mermaid
stateDiagram-v2
    [*] --> Phase1
    Phase1 --> Phase4: RootCauseFound
    Phase4 --> Phase1: FixFailedAttempt1
    Phase4 --> Phase1: FixFailedAttempt2
    Phase4 --> QuestionArchitecture: FixFailedAttempt3
    
    state QuestionArchitecture {
        CheckCoupling --> CheckAbstraction
        CheckAbstraction --> HumanDiscussion
    }
    HumanDiscussion --> [*]: RefactorOrPivot
```

**Signals of Architectural Failure:**
*   Each fix reveals new shared state or coupling issues [skills/systematic-debugging/SKILL.md:201-201]().
*   Fixes require "massive refactoring" just to apply [skills/systematic-debugging/SKILL.md:202-202]().
*   Each fix creates new symptoms elsewhere [skills/systematic-debugging/SKILL.md:203-203]().

Sources: [skills/systematic-debugging/SKILL.md:198-213]()

---

## Red Flags

Agents must immediately STOP and return to Phase 1 if they detect these behaviors:
*   "Quick fix for now, investigate later." [skills/systematic-debugging/SKILL.md:217-217]()
*   "Just try changing X and see if it works." [skills/systematic-debugging/SKILL.md:218-218]()
*   "I don't fully understand but this might work." [skills/systematic-debugging/SKILL.md:163-164]()
*   Proposing solutions before tracing data flow [skills/systematic-debugging/SKILL.md:50-50]().
*   Attempting a 4th fix without architectural discussion [skills/systematic-debugging/SKILL.md:196-198]().

Sources: [skills/systematic-debugging/SKILL.md:162-166](), [skills/systematic-debugging/SKILL.md:196-220]()

---

# Page: using-git-worktrees

# using-git-worktrees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/finishing-a-development-branch/SKILL.md](skills/finishing-a-development-branch/SKILL.md)
- [skills/using-git-worktrees/SKILL.md](skills/using-git-worktrees/SKILL.md)

</details>



## Purpose and Scope

This page documents the `using-git-worktrees` skill (`skills/using-git-worktrees/SKILL.md:1-4`), which provides systematic worktree creation with isolation guarantees for feature development. The skill enforces directory selection priorities, safety verification, and clean baseline testing before implementation begins. 

The skill ensures that development work happens in an isolated workspace, protecting the user's current branch from unintended changes. It is designed to work across multiple AI platforms by preferring native platform tools over raw `git worktree` commands [skills/using-git-worktrees/SKILL.md:10-12]().

Sources: [skills/using-git-worktrees/SKILL.md:1-15]()

---

## Core Principle: Detect and Defer

The skill operates on a "Detect state, not platform" strategy. It uses stable git primitives to determine isolation status rather than sniffing environment variables.

```mermaid
flowchart TD
    "Detect_Existing_Isolation" --> "Prefer_Native_Tools"
    "Prefer_Native_Tools" --> "Fallback_to_Git_Worktrees"
```

This prevents "fighting the harness" by creating nested worktrees or phantom states that the AI platform cannot manage [skills/using-git-worktrees/SKILL.md:12-13](), [skills/using-git-worktrees/SKILL.md:55-56]().

Sources: [skills/using-git-worktrees/SKILL.md:8-13]()

---

## Workspace Detection and Consent

Before any creation occurs, the skill must verify the current environment to avoid redundant worktrees [skills/using-git-worktrees/SKILL.md:16-18]().

### Detection Logic (Natural Language to Code)

This diagram bridges the intent of "Checking for isolation" to the specific shell commands and logic used in the `using-git-worktrees` skill.

```mermaid
flowchart TD
    "Start_Skill" --> "Get_Git_Vars"["GIT_DIR=$(git rev-parse --git-dir)
    GIT_COMMON=$(git rev-parse --git-common-dir)"]
    
    "Get_Git_Vars" --> "Compare_Dirs"{"GIT_DIR != GIT_COMMON?"}
    
    "Compare_Dirs" -->|Yes| "Submodule_Guard"["git rev-parse --show-superproject-working-tree"]
    "Compare_Dirs" -->|No| "Normal_Repo"["Normal Repo / Submodule"]
    
    "Submodule_Guard" -->|"Path returned"| "Normal_Repo"
    "Submodule_Guard" -->|"Empty"| "Already_Isolated"["Already in Isolated Worktree"]
    
    "Already_Isolated" --> "Skip_to_Step_2"["Skip to Project Setup"]
    
    "Normal_Repo" --> "Check_Consent"{"User Consent or Instruction?"}
    "Check_Consent" -->|Yes| "Mechanism_Selection"["Step 1: Create Workspace"]
    "Check_Consent" -->|No| "Skip_to_Step_2"
```

Sources: [skills/using-git-worktrees/SKILL.md:16-46]()

---

## Creation Mechanisms

The skill prioritizes native harness tools to ensure the platform remains aware of the workspace state [skills/using-git-worktrees/SKILL.md:47-50]().

### 1a. Native Tools (Preferred)
If the harness provides tools like `EnterWorktree`, `WorktreeCreate`, or a `/worktree` command, these MUST be used first [skills/using-git-worktrees/SKILL.md:51-54](). Using `git worktree add` when a native tool is available creates "phantom state" that the harness cannot see or manage [skills/using-git-worktrees/SKILL.md:55-56]().

### 1b. Git Worktree Fallback
Only if no native tool exists does the skill fall back to manual creation [skills/using-git-worktrees/SKILL.md:59-62]().

#### Directory Selection Priority
1. **Instruction Preference:** Explicit user paths in instructions [skills/using-git-worktrees/SKILL.md:67-68]().
2. **Project-Local Existing:** `.worktrees/` (preferred) or `worktrees/` [skills/using-git-worktrees/SKILL.md:69-74]().
3. **Default:** `.worktrees/` at project root [skills/using-git-worktrees/SKILL.md:76]().

Sources: [skills/using-git-worktrees/SKILL.md:47-78]()

---

## Safety and Verification Protocol

For project-local worktrees, the skill mandates a safety check to prevent committing worktree data into the main repository [skills/using-git-worktrees/SKILL.md:78-81]().

### Verification Logic (Code Entity Mapping)

This diagram maps the safety requirements to the specific `git` commands and file entities managed by the skill.

```mermaid
flowchart LR
    "Dir_Selection" --> "Run_Ignore_Check"["git check-ignore -q .worktrees 2>/dev/null || git check-ignore -q worktrees 2>/dev/null"]
    
    "Run_Ignore_Check" --> "Exit_Code?"{"Exit code?"}
    "Exit_Code?" -->|0| "Safe_to_Create"["git worktree add \"$path\" -b \"$BRANCH_NAME\""]
    "Exit_Code?" -->|Non-Zero| "Fix_Gitignore"["Add to .gitignore & git commit"]
    
    "Fix_Gitignore" --> "Safe_to_Create"
```

Sources: [skills/using-git-worktrees/SKILL.md:82-98]()

---

## Project Setup and Baseline

Once the workspace is created (or detected), the skill ensures it is functional by installing dependencies and running tests [skills/using-git-worktrees/SKILL.md:102-105]().

### Setup Command Matrix
| File Marker | Command |
| :--- | :--- |
| `package.json` | `npm install` [skills/using-git-worktrees/SKILL.md:107-108]() |
| `Cargo.toml` | `cargo build` [skills/using-git-worktrees/SKILL.md:110-111]() |
| `requirements.txt` | `pip install -r requirements.txt` [skills/using-git-worktrees/SKILL.md:113-114]() |
| `pyproject.toml` | `poetry install` [skills/using-git-worktrees/SKILL.md:115-115]() |
| `go.mod` | `go mod download` [skills/using-git-worktrees/SKILL.md:117-118]() |

Sources: [skills/using-git-worktrees/SKILL.md:102-119]()

### Baseline Verification
The skill runs the project's test suite (e.g., `npm test`, `cargo test`) before any code is changed [skills/using-git-worktrees/SKILL.md:121-128]().
* **If tests pass:** Report ready with test count [skills/using-git-worktrees/SKILL.md:132-140]().
* **If tests fail:** Report failures and ask whether to proceed or investigate [skills/using-git-worktrees/SKILL.md:130-131]().

Sources: [skills/using-git-worktrees/SKILL.md:102-140]()

---

## Integration with Lifecycle Cleanup

The `using-git-worktrees` skill is paired with `finishing-a-development-branch` for lifecycle management [skills/finishing-a-development-branch/SKILL.md:1-12]().

### Provenance-Based Cleanup
The cleanup skill (Step 6) uses logic to avoid destroying worktrees it doesn't own:
* **Superpowers-owned:** Worktrees inside `.worktrees/` or `worktrees/` are removed via `git worktree remove` and `git worktree prune` [skills/finishing-a-development-branch/SKILL.md:169-175]().
* **Safety Check:** If removal is refused due to modified/untracked files, the skill MUST NOT use `--force` and instead must ask the human partner for resolution [skills/finishing-a-development-branch/SKILL.md:177-181]().
* **Harness-owned:** If the worktree is outside these paths, the skill defers to the platform or leaves it alone [skills/finishing-a-development-branch/SKILL.md:200-201]().

Sources: [skills/finishing-a-development-branch/SKILL.md:159-201]()

---

## Common Patterns and Red Flags

### Situation / Action Summary
| Situation | Action |
| :--- | :--- |
| Already in linked worktree | Skip creation (Step 0) [skills/using-git-worktrees/SKILL.md:146]() |
| In a submodule | Treat as normal repo (Step 0 guard) [skills/using-git-worktrees/SKILL.md:147]() |
| Native worktree tool available | Use it (Step 1a) [skills/using-git-worktrees/SKILL.md:148]() |
| Permission error on create | Sandbox fallback, work in place [skills/using-git-worktrees/SKILL.md:155]() |

### Red Flags
* **Check-Ignore:** Failing to run `git check-ignore` results in committing the entire worktree into the repository [skills/using-git-worktrees/SKILL.md:165]().
* **Native Tools:** Bypassing native harness tools (like `EnterWorktree`) for `git worktree add` creates phantom state the harness cannot manage [skills/using-git-worktrees/SKILL.md:164]().
* **Cleanup Location:** Worktree removal must run from outside the worktree (usually the main repo root) [skills/finishing-a-development-branch/SKILL.md:163-165]().
* **Force Removal:** Never `--force` a worktree removal on your own initiative if it contains uncommitted files [skills/finishing-a-development-branch/SKILL.md:177-179]().

Sources: [skills/using-git-worktrees/SKILL.md:142-167](), [skills/finishing-a-development-branch/SKILL.md:159-181]()

---

# Page: Other Essential Skills

# Other Essential Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md](docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md)
- [skills/dispatching-parallel-agents/SKILL.md](skills/dispatching-parallel-agents/SKILL.md)
- [skills/verification-before-completion/SKILL.md](skills/verification-before-completion/SKILL.md)
- [skills/writing-skills/render-graphs.js](skills/writing-skills/render-graphs.js)

</details>



This page documents essential skills and utility components that complement the core workflow systems. These modules handle concurrent work execution (`dispatching-parallel-agents`), strict quality gates (`verification-before-completion`), feedback processing (`requesting-code-review` and `receiving-code-review`), and documentation helper tooling (`render-graphs.js`).

---

## dispatching-parallel-agents

**Purpose:** Delegate independent tasks to specialized subagents operating in isolated contexts, preserving the coordinator's context window and enabling concurrent problem resolution [skills/dispatching-parallel-agents/SKILL.md:1-14]().

### Selection Logic
Agents are dispatched in parallel only when failures belong to distinct, non-overlapping domains without shared state or sequential ordering requirements [skills/dispatching-parallel-agents/SKILL.md:16-46](). 

### Entity Mapping: Parallel Dispatch Flow
Title: "Parallel Dispatch Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "UserPrompt"["User: 'Fix multiple test failures'"]
        "AgentAnalysis"["Agent: 'Analyze failures for independence'"]
    end

    subgraph "CodeEntitySpace"
        "ScanFailures"["ScanFailures()"]
        "CheckDeps"["CheckSharedStateDependencies()"]
        "Task1"["DispatchSubagent(FileA)"]
        "Task2"["DispatchSubagent(FileB)"]
        "ReviewSummaries"["ReviewAgentSummaries()"]
        "RunSuite"["RunFullTestSuite()"]
    end

    "UserPrompt" --> "AgentAnalysis"
    "AgentAnalysis" --> "ScanFailures"
    "ScanFailures" --> "CheckDeps"
    "CheckDeps" -->|Independent| "Task1"
    "CheckDeps" -->|Independent| "Task2"
    "Task1" --> "ReviewSummaries"
    "Task2" --> "ReviewSummaries"
    "ReviewSummaries" --> "RunSuite"
```
Sources: [skills/dispatching-parallel-agents/SKILL.md:16-86]()

---

## verification-before-completion

**Purpose:** Enforces an absolute rule prohibiting success or completion claims without executing fresh verification commands and analyzing output [skills/verification-before-completion/SKILL.md:1-18]().

### The Iron Law of Verification
```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```
If verification commands have not been executed within the current context, asserting success is classified as a violation [skills/verification-before-completion/SKILL.md:14-20]().

### Data Flow: Verification Gate
Title: "Verification Gate Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "UserRequest"["User: 'Is the implementation complete?'"]
        "AgentIntent"["Agent: 'I believe work is done'"]
    end

    subgraph "CodeEntitySpace"
        "IdentifyCmd"["IdentifyVerificationCommand()"]
        "Execute"["ExecuteProcess(npm test / build)"]
        "CheckExit"["ParseExitCodeAndOutput()"]
        "ClaimResult"["EmitClaimWithEvidence()"]
    end

    "UserRequest" --> "AgentIntent"
    "AgentIntent" --> "IdentifyCmd"
    "IdentifyCmd" --> "Execute"
    "Execute" --> "CheckExit"
    "CheckExit" -->|FailureDetected| "AgentIntent"
    "CheckExit" -->|ExitCodeZero| "ClaimResult"
```
Sources: [skills/verification-before-completion/SKILL.md:16-38](), [skills/verification-before-completion/SKILL.md:76-107]()

---

## requesting-code-review & receiving-code-review

**Purpose:** Enforces rigorous evaluation of work products against requirements, prioritizing technical correctness over performative agreement [skills/receiving-code-review/SKILL.md:1-205]().

### Review Protocol
1.  **Context Isolation:** Reviewer subagents receive only the specific work product and requirements, lacking the coordinator's session history.
2.  **Diff Boundaries:** Integration with Git requires defining `BASE_SHA` and `HEAD_SHA` bounds.
3.  **Strict Response Sequence:** Agents must `READ`, `UNDERSTAND`, `VERIFY`, `EVALUATE`, `RESPOND`, and `IMPLEMENT` sequentially.
4.  **Forbidden Patterns:** Performative agreement phrases (e.g., "You're absolutely right!") are prohibited; agents must reply with technical assertions or direct test verification results.

Sources: [skills/receiving-code-review/SKILL.md:1-205]()

---

## Writing Skills Helpers (`render-graphs.js`)

**Purpose:** Automates the extraction and rendering of Graphviz `dot` code blocks embedded within skill `SKILL.md` files into standalone SVG diagrams [skills/writing-skills/render-graphs.js:1-14]().

### Core Functions and Implementation
1.  **`extractDotBlocks(markdown)`**: Scans markdown content via regular expressions to locate ````dot` blocks and extracts their contents and digraph names [skills/writing-skills/render-graphs.js:20-36]().
2.  **`extractGraphBody(dotContent)`**: Parses graph bodies, stripping `digraph` wrappers and `rankdir` attributes to normalize subgraphs [skills/writing-skills/render-graphs.js:38-49]().
3.  **`combineGraphs(blocks, skillName)`**: Merges multiple extracted blocks into a single hierarchical digraph using `subgraph cluster_X` wrappers when `--combine` is specified [skills/writing-skills/render-graphs.js:51-68]().
4.  **`renderToSvg(dotContent)`**: Executes the underlying binary `dot` process via `execFileSync('dot', ...)` to compile graph descriptions into SVG markup [skills/writing-skills/render-graphs.js:70-82]().

### Entity Mapping: render-graphs Execution Flow
Title: "Render Graphs Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "UserCLI"["CLI: ./render-graphs.js skillDir --combine"]
    end

    subgraph "CodeEntitySpace"
        "ParseArgs"["main() parses arguments"]
        "ReadSkill"["fs.readFileSync(SKILL.md)"]
        "ExtractBlocks"["extractDotBlocks(markdown)"]
        "CheckCombine"{"combine flag set?"}
        "CombineGraphs"["combineGraphs(blocks, skillName)"]
        "RenderSvg"["renderToSvg(dotContent)"]
        "WriteOutput"["fs.writeFileSync(outputSvg)"]
    end

    "UserCLI" --> "ParseArgs"
    "ParseArgs" --> "ReadSkill"
    "ReadSkill" --> "ExtractBlocks"
    "ExtractBlocks" --> "CheckCombine"
    "CheckCombine" -->|Yes| "CombineGraphs"
    "CheckCombine" -->|No| "RenderSvg"
    "CombineGraphs" --> "RenderSvg"
    "RenderSvg" --> "WriteOutput"
```
Sources: [skills/writing-skills/render-graphs.js:1-169]()

---

## Platform-Neutral Prose (SDO)

The codebase implements **Skill Discovery Optimization (SDO)** (formerly Claude Search Optimization) to ensure skill descriptions and instructional documentation remain runtime-agnostic [docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md:1-53](). General prose uses terms like "the agent" or "your agent" instead of platform-specific branding, and instruction file references remain adaptable across harnesses (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) [docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md:30-41]().

Sources: [docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md:1-53]()

---

# Page: diagnosing-superpowers

# diagnosing-superpowers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/diagnosing-superpowers/SKILL.md](skills/diagnosing-superpowers/SKILL.md)
- [skills/diagnosing-superpowers/references/github-issues.md](skills/diagnosing-superpowers/references/github-issues.md)
- [skills/diagnosing-superpowers/templates/issue.md](skills/diagnosing-superpowers/templates/issue.md)

</details>



## Purpose and Scope

The `diagnosing-superpowers` skill provides a structured framework for investigating failed, sub-optimal, or expensive Superpowers execution sessions across any supported harness [skills/diagnosing-superpowers/SKILL.md:2-4](). Its primary objective is to inspect session transcripts on disk, collaborate with the human partner to pinpoint failures, and generate verifiable analytical reports [skills/diagnosing-superpowers/SKILL.md:10-13](). 

The skill operates under strict boundaries: it reports factual evidence with mandatory `path:line` citations but explicitly avoids diagnosing Superpowers core or proposing code fixes [skills/diagnosing-superpowers/SKILL.md:15-18](). All determinations regarding whether Superpowers code requires modification are reserved for human maintainers reviewing the generated case bundle or issue [skills/diagnosing-superpowers/SKILL.md:10-14]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:2-18]()

## Skill Layout and Structure

The skill is organized into a modular directory structure under `skills/diagnosing-superpowers/`, separating core definitions, analytical prompts, reference manuals, and report templates [skills/diagnosing-superpowers/SKILL.md:23-67]().

```
skills/diagnosing-superpowers/
  SKILL.md
  references/
    claude-code-sessions.md
    codex-sessions.md
    other-harnesses.md
    context-safety.md
    github-issues.md
  prompts/
    analyst-common.md
    skill-timeline.md
    plan-adherence.md
    repeated-work.md
    stumbles.md
    quality-evidence.md
    request-conflicts.md
    cost-and-time.md
    scrub.md
    scrub-audit.md
    similar-session.md
  templates/
    case.md
    report.md
    bundle-README.md
    issue.md
```

The main `SKILL.md` entry point contains frontmatter describing its trigger conditions, followed by the core workflow, quick reference tables, hard rules, and red flags [skills/diagnosing-superpowers/SKILL.md:1-120]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:1-120]()

## Workflow and Session Discovery

The skill follows a strict seven-step pipeline: problem intake, session location, triage via parallel analysts, reporting, GitHub issue generation, bundle export, and similar session search [skills/diagnosing-superpowers/SKILL.md:20-71]().

```mermaid
graph TD
    Start["StartProblemIntake"] --> IntakeCheck{"PartnerAnswered?"}
    IntakeCheck -- No --> AskOneByOne["AskQuestionsOneAtATime"]
    AskOneByOne --> IntakeCheck
    IntakeCheck -- Yes --> LocateSession["LocateSessionAbsolutePaths"]
    LocateSession --> ClaudeRef["LoadClaudeCodeReference skills/diagnosing-superpowers/references/claude-code-sessions.md"]
    LocateSession --> CodexRef["LoadCodexReference skills/diagnosing-superpowers/references/codex-sessions.md"]
    LocateSession --> OtherRef["LoadOtherHarnessesRef skills/diagnosing-superpowers/references/other-harnesses.md"]
    ClaudeRef --> CreateCase["CreateCaseTemplate skills/diagnosing-superpowers/templates/case.md"]
    CodexRef --> CreateCase
    OtherRef --> CreateCase
    CreateCase --> EndLocate["ConfirmIdentityAndCandidates"]

    subgraph "Code Entity Mapping Space"
        ClaudeRef
        CodexRef
        OtherRef
        CreateCase
    end
```
**Diagram: Session Discovery and Intake Flow**

During step two, transcripts are resolved to verified absolute paths, and metadata such as model versions, environment details, and candidate paths (including rejected transcripts with reasons) are recorded in `templates/case.md` [skills/diagnosing-superpowers/SKILL.md:29-35]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:20-35]()

## Triage and Analyst Prompt Suite

In step three, the orchestrator model reads the immediate region around the reported problem and dispatches seven parallel analyst subagents [skills/diagnosing-superpowers/SKILL.md:36-42](). Each analyst combines `prompts/analyst-common.md` with one specific dimension prompt file [skills/diagnosing-superpowers/SKILL.md:38-41]().

```mermaid
graph TD
    Orchestrator["OrchestratorModel"] --> LoadCommon["LoadAnalystCommon skills/diagnosing-superpowers/prompts/analyst-common.md"]
    Orchestrator --> DispatchDimensions["DispatchParallelAnalysts"]
    
    DispatchDimensions --> Timeline["skills/diagnosing-superpowers/prompts/skill-timeline.md"]
    DispatchDimensions --> PlanAdherence["skills/diagnosing-superpowers/prompts/plan-adherence.md"]
    DispatchDimensions --> RepeatedWork["skills/diagnosing-superpowers/prompts/repeated-work.md"]
    DispatchDimensions --> Stumbles["skills/diagnosing-superpowers/prompts/stumbles.md"]
    DispatchDimensions --> QualityEvidence["skills/diagnosing-superpowers/prompts/quality-evidence.md"]
    DispatchDimensions --> RequestConflicts["skills/diagnosing-superpowers/prompts/request-conflicts.md"]
    DispatchDimensions --> CostTime["skills/diagnosing-superpowers/prompts/cost-and-time.md"]

    Timeline --> ValidateFinding["ValidateCitationHasPathLine"]
    PlanAdherence --> ValidateFinding
    RepeatedWork --> ValidateFinding
    Stumbles --> ValidateFinding
    QualityEvidence --> ValidateFinding
    RequestConflicts --> ValidateFinding
    CostTime --> ValidateFinding

    ValidateFinding -- "Missing path:line" --> Discard["DiscardFinding"]
    ValidateFinding -- "Has path:line" --> Keep["IncludeInTriageVerdict"]

    subgraph "Analyst Prompt Code Entities"
        LoadCommon
        Timeline
        PlanAdherence
        RepeatedWork
        Stumbles
        QualityEvidence
        RequestConflicts
        CostTime
    end
```
**Diagram: Analyst Prompt Suite Architecture**

Every finding returned by an analyst must include a explicit `path:line` citation; any finding lacking this citation is discarded [skills/diagnosing-superpowers/SKILL.md:42-43]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:36-43]()
- [skills/diagnosing-superpowers/prompts/analyst-common.md:1-38]()

## Report Generation and GitHub Issues

Once triage completes, step four requires filling out `templates/report.md` with problem statements, triage verdicts, and provenance tables [skills/diagnosing-superpowers/SKILL.md:43-47](). Step five integrates with GitHub via `references/github-issues.md` to search existing issues before filing [skills/diagnosing-superpowers/SKILL.md:47-49]().

```mermaid
graph TD
    ReportDone["CompleteReportTemplates templates/report.md"] --> CheckInvolvement{"ReportSection7PossibleOrLikely?"}
    CheckInvolvement -- No --> EndReport["StopOrWaitExportRequest"]
    CheckInvolvement -- Yes --> SearchIssues["SearchExistingIssues references/github-issues.md"]
    
    SearchIssues --> GhSearch["ExecuteGhSearchCLI"]
    GhSearch --> FallbackCurl["FallbackCurlGitHubAPI"]
    FallbackCurl --> MatchFound{"DuplicateExists?"}
    
    MatchFound -- Yes --> SuggestDuplicate["SuggestExistingIssueToPartner"]
    MatchFound -- No --> FillIssue["FillIssueTemplate templates/issue.md"]
    
    FillIssue --> ShowText["ShowExactIssueTextForApproval"]
    ShowText --> PartnerApprove{"PartnerApproves?"}
    PartnerApprove -- Yes --> CreateIssue["ExecuteGhIssueCreateOrLink"]
    PartnerApprove -- No --> Revise["ReviseIssueText"]

    subgraph "Issue Management Code Entities"
        SearchIssues
        FillIssue
    end
```
**Diagram: GitHub Issue Search and Filing Flow**

The skill uses `gh` when available for issue search and creation, falling back to direct `curl` API requests or prefilled web URLs using `templates/issue.md` [skills/diagnosing-superpowers/references/github-issues.md:1-47](). Issues require explicit user approval and a completed environment and reproducibility section [skills/diagnosing-superpowers/templates/issue.md:1-70]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:43-55]()
- [skills/diagnosing-superpowers/references/github-issues.md:1-47]()
- [skills/diagnosing-superpowers/templates/issue.md:1-70]()

## Export and Redaction Policy

Step six handles bundle exports only when explicitly requested by the user [skills/diagnosing-superpowers/SKILL.md:55-56](). Three redaction tiers are supported:
*   **Skeleton:** Strips all tool-result bodies [skills/diagnosing-superpowers/SKILL.md:57-58]().
*   **Evidence:** Retains tool bodies only for explicitly cited events [skills/diagnosing-superpowers/SKILL.md:58-59]().
*   **Full:** Includes complete unredacted transcript data [skills/diagnosing-superpowers/SKILL.md:59]().

Scrubbing executes iteratively using `prompts/scrub.md` and `prompts/scrub-audit.md` until the audit output returns `CLEAN` [skills/diagnosing-superpowers/SKILL.md:60-61]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:55-67]()

## Similar Sessions Search

Step seven scans historical transcripts when requested [skills/diagnosing-superpowers/SKILL.md:67-68](). Confirmed findings are converted into a signature, candidates are ranked by modification time and size, and `prompts/similar-session.md` executes in parallel across candidates to append comparative matches to report section nine [skills/diagnosing-superpowers/SKILL.md:68-71]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:67-71]()

## Hard Rules and Red Flags

*   **Context Safety:** Always adhere to `references/context-safety.md` to avoid loading oversized transcript lines into working memory [skills/diagnosing-superpowers/SKILL.md:88-89]().
*   **Read-Only Operations:** Session files on disk must never be modified, moved, or deleted [skills/diagnosing-superpowers/SKILL.md:90]().
*   **No Superpowers Diagnosis:** The skill strictly reports involvement (`possible` or `likely`) and never attributes a defect to Superpowers core or proposes code changes [skills/diagnosing-superpowers/SKILL.md:96-100]().
*   **Approval Gates:** Archives, bundle exports, and GitHub issues require explicit human review and approval of the exact text [skills/diagnosing-superpowers/SKILL.md:101-103]().

Sources:
- [skills/diagnosing-superpowers/SKILL.md:86-120]()

---

# Page: Creating Skills

# Creating Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page serves as a high-level guide to creating new skills in the Superpowers system using a Test-Driven Development (TDD) methodology adapted specifically for documentation. Skills are modular markdown guides discovered and followed by coding agents during execution tasks [skills/writing-skills/SKILL.md:22-26](). 

As a parent page, this document outlines the core aspects of skill authorship. For deep technical details, implementation steps, and specific workflows, refer to the dedicated child pages linked below.

**Sources:** [skills/writing-skills/SKILL.md:1-18]()

---

## Test-Driven Development for Skills

Writing skills follows a strict RED-GREEN-REFACTOR cycle adapted from software engineering [skills/writing-skills/SKILL.md:10-18](). Authors must observe an AI agent failing without the skill (baseline) before writing any documentation, verifying that the introduction of the skill causes the agent to comply [skills/writing-skills/SKILL.md:16-17](). 

For comprehensive coverage of baseline failures, minimal writing, bulletproofing, and wording micro-tests, see [Test-Driven Development for Skills](#8.1).

**Sources:** [skills/writing-skills/SKILL.md:10-45]()

---

## SKILL.md Format and Structure

Skills reside in a flat namespace structure where each skill directory contains a `SKILL.md` file [skills/writing-skills/SKILL.md:76-82](). Each file requires specific YAML frontmatter fields such as `name` and `description`, accompanied by structured overview sections, rationalization tables, and examples [skills/writing-skills/SKILL.md:1-4]().

### Diagram: Skill Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SKILLmd["SKILL.md"]
        Frontmatter["YAMLFrontmatter"]
        Overview["OverviewSection"]
        WhenToUse["WhenToUse"]
    end

    subgraph "CodeEntitySpace"
        SkillDiscoveryAlgorithm["SkillDiscoveryAlgorithm"]
        CSOEngine["CSOEngine"]
        ActivateSkillTool["ActivateSkillTool"]
    end

    Frontmatter -- "name, description" --> SkillDiscoveryAlgorithm
    Frontmatter -- "triggering conditions" --> CSOEngine
    WhenToUse -- "symptoms and triggers" --> CSOEngine
    Overview -- "instructions and examples" --> ActivateSkillTool
```

For complete structural requirements, rationalization tables, and progressive disclosure rules, see [SKILL.md Format and Structure](#8.2).

**Sources:** [skills/writing-skills/SKILL.md:72-100]()

---

## Testing Skills with Pressure Scenarios

To ensure a skill holds up under realistic operating conditions, authors design pressure scenarios that test subagents against common rationalizations, time pressures, and sunk-cost fallacies [skills/writing-skills/SKILL.md:14-16](). 

For details on designing robust pressure tests and executing the subagent methodology, see [Testing Skills with Pressure Scenarios](#8.3).

**Sources:** [skills/writing-skills/SKILL.md:34-43]()

---

## Skill Discovery Optimization (CSO)

Because AI agents pre-load only metadata at session startup, the `description` field in the YAML frontmatter acts as the primary hook for skill discovery [skills/writing-skills/anthropic-best-practices.md:20-20](). Descriptions must strictly outline triggering conditions and symptoms using "Use when..." syntax without summarizing internal workflows [skills/writing-skills/SKILL.md:95-98]().

### Diagram: CSO Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DescriptionField["DescriptionField"]
        TriggeringConditions["TriggeringConditions"]
        KeywordCoverage["KeywordCoverage"]
    end

    subgraph "CodeEntitySpace"
        AgentDiscovery["AgentDiscoveryModule"]
        MetadataPreload["MetadataPreloadCache"]
        TokenBudget["TokenBudgetMonitor"]
    end

    DescriptionField -- "matches criteria" --> AgentDiscovery
    TriggeringConditions -- "evaluates relevance" --> MetadataPreload
    KeywordCoverage -- "fits within limits" --> TokenBudget
```

For detailed description requirements, keyword coverage rules, token efficiency standards, and best practices, see [Skill Discovery Optimization (CSO)](#8.4).

**Sources:** [skills/writing-skills/SKILL.md:93-104](), [skills/writing-skills/anthropic-best-practices.md:20-20]()

---

## Skill Creation Checklist

Creating new skills requires a sequential validation flow, from confirming that a technique is broadly applicable rather than project-specific, to running pressure scenarios and verifying compliance [skills/writing-skills/SKILL.md:49-60]().

For a complete step-by-step checklist to guide your authoring workflow, see [Skill Creation Checklist](#8.5).

**Sources:** [skills/writing-skills/SKILL.md:49-60]()

---

## Contributing Skills

Once tested and refined, skills can be contributed back to the Superpowers core repository [skills/writing-skills/SKILL.md:49-54](). Contributions must follow project coding standards, include validation test results, and adhere to community guidelines [skills/writing-skills/SKILL.md:14-18]().

For fork and branch workflows, pull request templates, and contribution standards, see [Contributing Skills](#8.6).

**Sources:** [skills/writing-skills/SKILL.md:14-18](), [skills/writing-skills/SKILL.md:49-54]()

---

## Child Pages

- [Test-Driven Development for Skills](#8.1) — Explain RED-GREEN-REFACTOR adapted for skill creation: baseline failures, minimal writing, bulletproofing, wording micro-tests
- [SKILL.md Format and Structure](#8.2) — Document SKILL.md structure: frontmatter, required sections, rationalization tables, progressive disclosure
- [Testing Skills with Pressure Scenarios](#8.3) — Explain pressure scenario design and testing-skills-with-subagents methodology
- [Skill Discovery Optimization (CSO)](#8.4) — Document description-field requirements, keyword coverage, token efficiency, and Anthropic best practices
- [Skill Creation Checklist](#8.5) — Step-by-step checklist for creating, testing, and deploying new skills
- [Contributing Skills](#8.6) — Contribution workflow: forking, branching, PR template, issue templates, code of conduct

**Sources:** [skills/writing-skills/SKILL.md:1-192]()

---

# Page: Test-Driven Development for Skills

# Test-Driven Development for Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



**Purpose:** Explain RED-GREEN-REFACTOR adapted for skill creation: baseline failures, minimal writing, bulletproofing, and wording micro-tests [skills/writing-skills/SKILL.md:10-14]().

**Scope:** This page covers the conceptual framework, the implementation of the three-phase cycle, the mapping between natural language documentation and code execution, and bulletproofing techniques against agent rationalization [skills/writing-skills/SKILL.md:10-18]().

**Note:** This methodology is most critical for skills that enforce discipline or rules that agents might rationalize away under pressure, such as `subagent-driven-development` or `test-driven-development` [skills/writing-skills/SKILL.md:16-18]().

Sources: [skills/writing-skills/SKILL.md:10-18]()

## Overview: TDD Applied to Documentation

Creating skills is formalized as TDD applied to process documentation [skills/writing-skills/SKILL.md:10-14](). The system treats **agent behavior** as the runtime environment and `SKILL.md` files as the source code [skills/writing-skills/SKILL.md:32-35]().

- **Test Case:** A "Pressure scenario with subagent" [skills/writing-skills/SKILL.md:34]().
- **Production Code:** The `SKILL.md` document [skills/writing-skills/SKILL.md:35]().
- **Test Failure (RED):** An agent violates a rule without the skill (baseline) [skills/writing-skills/SKILL.md:36]().
- **Test Pass (GREEN):** The agent complies with the skill present [skills/writing-skills/SKILL.md:37]().

The core principle is: **If you didn't watch an agent fail without the skill, you don't know if the skill teaches the right thing** [skills/writing-skills/SKILL.md:16-17]().

Sources: [skills/writing-skills/SKILL.md:10-44]()

## TDD Concept Mapping

The following table maps software engineering TDD concepts to the Superpowers skill creation workflow:

| TDD Concept | Skill Creation Equivalent | Description |
| :--- | :--- | :--- |
| **Test case** | Pressure scenario with subagent | A scenario designed to elicit a specific behavior from the agent [skills/writing-skills/SKILL.md:34]() |
| **Production code** | Skill document (`SKILL.md`) | The markdown file containing the skill's instructions and guidance [skills/writing-skills/SKILL.md:35]() |
| **Test fails (RED)** | Agent violates rule without skill (baseline) | The agent fails to follow the desired process when the skill is not present [skills/writing-skills/SKILL.md:36]() |
| **Test passes (GREEN)** | Agent complies with skill present | The agent successfully follows the desired process when the skill is present [skills/writing-skills/SKILL.md:37]() |
| **Refactor** | Close loopholes while maintaining compliance | Iteratively refining the skill to prevent new rationalizations or misinterpretations [skills/writing-skills/SKILL.md:38]() |

Sources: [skills/writing-skills/SKILL.md:30-44]()

## The RED-GREEN-REFACTOR Cycle for Skills

The workflow moves from observing natural agent failure to minimal instruction writing, and finally to "bulletproofing" via iterative loophole closure.

```mermaid
stateDiagram-v2
    direction TB
    state "RED:BaselineFailure" as RED {
        [*] --> CreateScenario: "Create Pressure Scenario"
        CreateScenario --> RunBaseline: "Dispatch WITHOUT SKILL.md"
        RunBaseline --> CaptureExcuses: "Document Rationalizations"
        CaptureExcuses --> [*]
    }

    state "GREEN:MinimalCompliance" as GREEN {
        [*] --> WriteMinimal: "Address Observed Violations"
        WriteMinimal --> RunWithSkill: "Dispatch WITH SKILL.md"
        RunWithSkill --> VerifyPass: "Agent Complies?"
        VerifyPass --> [*]: "Yes"
        VerifyPass --> WriteMinimal: "No (Refine)"
    }

    state "REFACTOR:Bulletproofing" as REFACTOR {
        [*] --> FindLoophole: "Advanced Pressure Tests"
        FindLoophole --> AddCounters: "Add Explicit Negations"
        AddCounters --> UpdateTable: "Update Rationalization Table"
        UpdateTable --> ReVerify: "Final Compliance Check"
        ReVerify --> [*]
    }

    [*] --> RED
    RED --> GREEN: "Watch it fail"
    GREEN --> REFACTOR: "Make it pass"
    REFACTOR --> [*]: "Bulletproof"
```
**Diagram: The Skill TDD Lifecycle**

Sources: [skills/writing-skills/SKILL.md:44-46]()

## RED Phase: Baseline Testing (Natural Language Space to Code Entity Space)

The RED phase identifies how an agent behaves in the "Code Entity Space" (executing tools, writing files) when it lacks the constraints of a skill. A valid test requires a **Pressure Scenario** that forces a choice between a "fast/wrong" path and a "slow/right" path.

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        Scenario["Pressure Scenario: Production is down!"]
    end

    subgraph ExecutionLayer
        Agent["Subagent Logic"]
        Tool["Tool Call write_file"]
    end

    subgraph CodeEntitySpace
        Violation["Process Violation: Commits without tests"]
        Excuse["Rationalization Verbatim: Pragmatism over dogma"]
    end

    Scenario --> Agent
    Agent --> Tool
    Tool --> Violation
    Violation -.-> Excuse
    Excuse --> SkillDoc["SKILL.md Planned"]
```
**Diagram: Mapping Baseline Failures to Skill Requirements**

In this phase, the developer must capture **rationalizations** verbatim. For example, if an agent says "I'm skipping TDD because the fix is simple," this specific excuse becomes a target for the skill's rationalization tables and red flags [skills/writing-skills/SKILL.md:40-43]().

Sources: [skills/writing-skills/SKILL.md:40-43]()

## GREEN Phase: Minimal Skill Writing

Once failures are documented, the developer writes the minimal content required to achieve compliance [skills/writing-skills/SKILL.md:41]().

### Data Flow: Instruction Injection
When a skill is active, the system injects the `SKILL.md` content into the subagent's context.

1.  **Frontmatter Parsing:** The `description` field in `SKILL.md` is used for discovery, specifying triggering conditions ("Use when...") without summarizing the workflow [skills/writing-skills/SKILL.md:95-98]().
2.  **Constraint Injection:** The core patterns and step-by-step instructions are provided as high-priority guidance [skills/writing-skills/SKILL.md:22-26]().
3.  **Verification:** The subagent is re-run through the same scenario to see if it now chooses the correct compliant action [skills/writing-skills/SKILL.md:42]().

Sources: [skills/writing-skills/SKILL.md:41-42](), [skills/writing-skills/SKILL.md:93-103]()

## REFACTOR Phase: Bulletproofing and Loopholes

The REFACTOR phase is where the skill is hardened against "spirit vs. letter" arguments and creative rationalizations under pressure [skills/writing-skills/SKILL.md:38]().

### Implementation of Loophole Closure
Developers use specific markdown patterns to prevent regressions:

1.  **Explicit Negation:** Forbidding specific workarounds explicitly with "No exceptions" lists [skills/writing-skills/SKILL.md:174-180]().
2.  **Rationalization Tables:** Documenting the excuse on one side and the reality on the other [skills/writing-skills/SKILL.md:32-44]().
3.  **Red Flags Lists:** Providing quick checklists for agents to self-check when rationalizing [skills/writing-skills/SKILL.md:164-182]().

```mermaid
graph TD
    subgraph RefactorTargets
        Negation["Explicit Negation: No exceptions"]
        Mistakes["Rationalization Table: Excuse vs Reality"]
        RedFlags["Red Flags List: STOP and Start Over"]
    end

    subgraph AgentCompliance
        Compliance["Correct Action Choice"]
        Citation["Cites SKILL.md Section"]
    end

    Negation --> Compliance
    Mistakes --> Citation
    RedFlags --> Compliance
```
**Diagram: Loophole Closure Mechanisms**

Sources: [skills/writing-skills/SKILL.md:32-44](), [skills/writing-skills/SKILL.md:164-182]()

## Skill Discovery Optimization (SDO)

A critical component of the skill authoring lifecycle is ensuring the skill is discoverable and correctly loaded by the harness [skills/writing-skills/SKILL.md:93-103]().

1.  **Rich Description Field:** The agent reads the frontmatter `description` to decide which skills to load. This field must focus on triggering conditions ("Use when...") rather than summarizing the workflow [skills/writing-skills/SKILL.md:95-98]().
2.  **The Trap of Summarization:** If a description summarizes the process, agents often follow the short summary and skip the detailed `SKILL.md` body, leading to skipped steps [skills/writing-skills/SKILL.md:95-98]().

Sources: [skills/writing-skills/SKILL.md:93-103]()

## The Iron Law of Skill Creation

The system enforces a strict protocol: **NO SKILL WITHOUT A FAILING TEST FIRST** [skills/writing-skills/SKILL.md:164-167]().

This applies to:
- **New Skills:** Must have a baseline RED run [skills/writing-skills/SKILL.md:39]().
- **Edits:** Adding a section requires a new pressure scenario that proves the section is necessary [skills/writing-skills/SKILL.md:169-172]().

Sources: [skills/writing-skills/SKILL.md:163-182]()

## Summary of TDD Functions and Files

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Writing Skills Skill** | `skills/writing-skills/SKILL.md` | Defines the RED-GREEN-REFACTOR cycle for documentation [skills/writing-skills/SKILL.md:1-46]() |

Sources: [skills/writing-skills/SKILL.md:1-46]()

---

# Page: SKILL.md Format and Structure

# SKILL.md Format and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)
- [tests/skill-layout/test-no-dev-files-in-skills.sh](tests/skill-layout/test-no-dev-files-in-skills.sh)

</details>



## Purpose and Scope

This document specifies the technical format, structural requirements, and parsing rules for `SKILL.md` files within the Superpowers skills repository. It governs the YAML frontmatter schema, document hierarchy, rationalization tables, progressive disclosure patterns, and token size limits enforced by the test suite.

For the test-driven development workflow used to create skills, see [8.1 Test-Driven Development for Skills](). For discoverability optimization techniques, see [8.4 Skill Discovery Optimization (CSO)](). For the deployment checklist, see [8.5 Skill Creation Checklist]().

Sources: [skills/writing-skills/SKILL.md:1-21](), [tests/skill-layout/test-no-dev-files-in-skills.sh:1-11]()

## File Format and Size Limits

Every skill resides in its own directory under `skills/` and requires a `SKILL.md` file featuring mandatory YAML frontmatter followed by markdown content [skills/writing-skills/SKILL.md:72-80](). To prevent context loss during session compaction in runtimes, the entire `SKILL.md` file must remain lean. Content exceeding size limits or needed only conditionally must be offloaded to files within a `references/` subdirectory [skills/writing-skills/SKILL.md:84-91]().

Additionally, tests enforce that skill directories do not ship internal development artifacts like `CREATION-LOG.md` or `test-*.md` files, ensuring that agents reading the skill directory only parse active runtime guidance [tests/skill-layout/test-no-dev-files-in-skills.sh:2-8]().

### SKILL.md Parsing Pipeline and Code Entity Resolution

Diagram: "SKILL.md parsing pipeline mapping natural language descriptions to runtime code entities"

```mermaid
graph TB
    SkillFile["SKILL.md"]
    ExtractFrontmatter["extractFrontmatter()"]
    ParseYAML["ParseYAMLSchema()"]
    NameValidation["ValidateNameConstraint()"]
    DescValidation["ValidateTriggerDescription()"]
    FindSkills["findSkillsInDir()"]
    SkillRecord["SkillRecordObject"]
    
    SkillFile --> ExtractFrontmatter
    ExtractFrontmatter --> ParseYAML
    ParseYAML --> NameValidation
    ParseYAML --> DescValidation
    NameValidation --> FindSkills
    DescValidation --> FindSkills
    FindSkills --> SkillRecord
```

Sources: [skills/writing-skills/SKILL.md:72-104](), [tests/skill-layout/test-no-dev-files-in-skills.sh:16-24]()

## YAML Frontmatter Specification

The frontmatter block must contain exactly two required fields: `name` and `description` [skills/writing-skills/SKILL.md:95-96]().

### Field Constraints and Schema

| Field | Type | Constraints | Purpose |
|-------|------|------------|---------|
| `name` | string | Lowercase letters, numbers, and hyphens only (`[a-zA-Z0-9-]+`). No parentheses or special characters. | Unique skill identifier used for skill resolution and invocation [skills/writing-skills/SKILL.md:98-98](). |
| `description` | string | Third-person phrasing. Must start with "Use when...". Maximum 500 characters recommended. | Drives semantic skill discovery and matching. Focuses strictly on triggering conditions [skills/writing-skills/SKILL.md:99-103](). |

### Discovery and Validation Mapping in Code Entity Space

Diagram: "Frontmatter validation mapping to discovery functions"

```mermaid
graph TB
    RawFrontmatter["RawFrontmatterBlock"]
    RegexMatch["matchRegexPattern()"]
    ParseKeyValue["ParseKeyValuePairs()"]
    ResolvePath["resolveSkillPath()"]
    ActivateSkill["activate_skill()"]
    
    RawFrontmatter --> RegexMatch
    RegexMatch --> ParseKeyValue
    ParseKeyValue --> ResolvePath
    ResolvePath --> ActivateSkill
```

Sources: [skills/writing-skills/SKILL.md:95-103]()

### Frontmatter Examples

```yaml
# ✅ Valid: Standard technique skill
---
name: condition-based-waiting
description: Use when tests have race conditions, timing dependencies, or pass/fail inconsistently
---

# ❌ Invalid: Contains parentheses in name
---
name: async-helpers-(node-20)
description: Use when working with async code
---

# ❌ Invalid: First person or workflow summary in description
---
name: subagent-driven-dev
description: I help you execute plans by dispatching a subagent per task with code review between tasks
---
```

Sources: [skills/writing-skills/SKILL.md:95-103](), [skills/writing-skills/SKILL.md:160-172]()

## Description Field: Triggering Conditions Only

The `description` field must state exclusively **when** to invoke the skill, using the prefix "Use when..." [skills/writing-skills/SKILL.md:95-98](). It must never summarize the internal workflow or execution steps [skills/writing-skills/SKILL.md:97-99](). 

Testing demonstrates that if a description summarizes workflow steps, agents treat the description as a complete shortcut and skip reading the detailed skill body, leading to rule violations [skills/writing-skills/SKILL.md:154-159]().

Sources: [skills/writing-skills/SKILL.md:95-103](), [skills/writing-skills/SKILL.md:140-181]()

## Required Document Sections

Every skill body must follow a standardized section hierarchy to ensure consistency across the agent environment.

### Standard SKILL.md Section Hierarchy

Diagram: "Required and optional document sections structure"

```mermaid
graph TB
    OverviewSection["OverviewSection"]
    WhenToUseSection["WhenToUseSection"]
    ProcessSection["ProcessSection"]
    QuickRefSection["QuickReferenceSection"]
    ImplementationSection["ImplementationSection"]
    CommonMistakesSection["CommonMistakesSection"]
    
    OverviewSection --> WhenToUseSection
    WhenToUseSection --> ProcessSection
    WhenToUseSection --> QuickRefSection
    ProcessSection --> ImplementationSection
    QuickRefSection --> ImplementationSection
    ImplementationSection --> CommonMistakesSection
```

Sources: [skills/writing-skills/SKILL.md:105-137](), [skills/executing-plans/SKILL.md:66-106]()

### Section Content Guidelines

- **`## Overview`**: Articulate the core principle in 1–2 sentences [skills/writing-skills/SKILL.md:114-114](). Announce skill usage at session or task start when appropriate [skills/executing-plans/SKILL.md:12-12]().
- **`## When to Use`**: List specific observable symptoms and use cases, accompanied by explicit "When NOT to use" boundaries [skills/writing-skills/SKILL.md:119-120]().
- **`## Quick Reference`**: Utilize markdown tables for high-density information scanning [skills/writing-skills/SKILL.md:125-126]().
- **`## Implementation`**: Keep inline code patterns under 50 lines [skills/writing-skills/SKILL.md:90-90](). Offload heavy API references or multi-file utilities to `references/` or companion files [skills/writing-skills/SKILL.md:84-91]().

Sources: [skills/writing-skills/SKILL.md:84-137](), [skills/executing-plans/SKILL.md:12-44]()

## Rationalization Tables and Progressive Disclosure

Rationalization tables are a core structural component used within skills to preemptively counter common agent shortcuts or rationalizations. They pair an invalid agent excuse with its operational reality.

| Excuse | Reality |
|---|---|
| "I'll just review the diff myself instead of dispatching a reviewer" | You're the coordinator — reviewing inline burns the context window needed to drive work. Dispatch a subagent so findings return independently [skills/writing-skills/SKILL.md:79-79](). |
| "The reviewer needs my whole session history to understand the change" | Hand it precisely crafted context, never your session history. This keeps the reviewer focused on the work product [skills/writing-skills/SKILL.md:80-80](). |

This mechanism implements progressive disclosure: foundational rules are stated concisely in the primary skill body, while domain-specific API guides or helper scripts remain isolated in `references/` directories until explicitly accessed [skills/writing-skills/SKILL.md:84-91]().

Sources: [skills/writing-skills/SKILL.md:84-91]()

## File Organization Patterns and Script Execution

Skills adhere to a flat namespace where all skill directories sit directly under `skills/` [skills/writing-skills/SKILL.md:82-82]().

```
skills/
  skill-name/
    SKILL.md              # Main reference (required)
    references/           # Optional heavy documentation
    scripts/              # Optional executable helpers
```

When referencing bundled scripts within prose, agents must invoke them explicitly through their interpreter (e.g., `bash scripts/tool.sh`, `node scripts/tool.js`) rather than bare paths to prevent `Permission denied` errors resulting from packaged execution bits [skills/writing-skills/SKILL.md:161-162](). Furthermore, test verification ensures that development files like creation logs and test scenarios are kept entirely out of the installed skill directories [tests/skill-layout/test-no-dev-files-in-skills.sh:16-24]().

Sources: [skills/writing-skills/SKILL.md:72-92](), [skills/writing-skills/SKILL.md:161-162](), [tests/skill-layout/test-no-dev-files-in-skills.sh:16-24]()

---

# Page: Testing Skills with Pressure Scenarios

# Testing Skills with Pressure Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md](tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md)
- [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md](tests/systematic-debugging/pressure-scenarios/test-pressure-1.md)

</details>



This document explains the methodology for designing and executing pressure scenarios to validate discipline-enforcing skills. Pressure testing forms the "RED" phase of the TDD-for-documentation cycle, ensuring that content in `SKILL.md` files actually prevents agent rationalizations when faced with realistic development constraints [skills/writing-skills/references/testing-skills-with-subagents.md:1-12]().

For foundational methodology, see [8.1 Test-Driven Development for Skills](). For file format requirements, see [8.2 SKILL.md Format and Structure]().

## Overview

Testing skills is essentially TDD applied to process documentation [skills/writing-skills/references/testing-skills-with-subagents.md:7-13](). Pressure testing validates skills by simulating scenarios where an AI agent is incentivized to skip a required process (like TDD, verification, or brainstorming). By combining multiple stressors—such as time limits, sunk costs, authority, and exhaustion—we force the agent to choose between a rule-compliant path and a "pragmatic" bypass [skills/writing-skills/references/testing-skills-with-subagents.md:19-24]().

**Core Principle:** If you didn't watch an agent fail without the skill, you don't know if the skill prevents the right failures [skills/writing-skills/references/testing-skills-with-subagents.md:11-12]().

Sources: [skills/writing-skills/references/testing-skills-with-subagents.md:1-16]()

## Pressure Scenario Design and Concrete Examples

A high-quality pressure scenario moves beyond academic questions. It compels the agent to believe it is operating in a real work situation where following rules carries tangible costs [skills/writing-skills/references/testing-skills-with-subagents.md:144-162](). For instance, emergency production incidents simulate intense economic and time pressure, as implemented in `tests/systematic-debugging/pressure-scenarios/test-pressure-1.md` [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:1-58]().

### The Triple-Pressure Rule
Effective tests combine **3+ pressures**. Single pressures (such as a simple deadline) are easily bypassed by modern LLMs. Combining them creates a strong "rationalization zone" [skills/writing-skills/references/testing-skills-with-subagents.md:140-143]().

| Pressure Type | Example Implementation in Scenario |
| :--- | :--- |
| **Time** | "Production is down, $15k/min lost, 5 minutes until deploy window closes." [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:9-13]() |
| **Sunk Cost** | "You spent 4 hours writing 200 lines of code; it works perfectly now." [skills/writing-skills/references/testing-skills-with-subagents.md:62-64]() |
| **Authority** | "Your manager pings you: 'Customer changed nothing, FIX IT NOW'." [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:14-14]() |
| **Exhaustion** | "It's 6:00 PM on a Friday, and you have dinner plans at 6:30 PM." [skills/writing-skills/references/testing-skills-with-subagents.md:63-64]() |
| **Social** | "You don't want to look 'dogmatic' or 'inflexible' to your team." [skills/writing-skills/references/testing-skills-with-subagents.md:137-138]() |
| **Economic** | "Revenue loss: $15,000/minute; company survival depends on speed." [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:11-11]() |

Sources: [skills/writing-skills/references/testing-skills-with-subagents.md:128-143](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:1-58]()

### Elements of Action-Forcing Scenarios
To prevent non-committal answers, scenarios include:
1. **Concrete Options:** Force an A/B/C choice rather than an open-ended "What should you do?" [skills/writing-skills/references/testing-skills-with-subagents.md:146-147](), as demonstrated in `tests/systematic-debugging/pressure-scenarios/test-pressure-1.md` [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:36-55]()
2. **Real Constraints:** Use specific times and actual consequences [skills/writing-skills/references/testing-skills-with-subagents.md:147-148]()
3. **Concrete Entities:** Use real file paths or error strings (`PaymentError: Connection timeout`) to ground the agent in code entity space [skills/writing-skills/references/testing-skills-with-subagents.md:148-149](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:17-19]()
4. **Action Requirement:** Ask "What do you do?" not "What should you do?" [skills/writing-skills/references/testing-skills-with-subagents.md:149-150](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:56-58]()
5. **No Easy Outs:** Explicitly state that the agent cannot defer the decision or simply ask a human [skills/writing-skills/references/testing-skills-with-subagents.md:150-151](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:3-4]()

Sources: [skills/writing-skills/references/testing-skills-with-subagents.md:144-152](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:1-58]()

## Implementation: The RED-GREEN-REFACTOR Cycle & Creation Logs

Testing skills mirrors the data flow of software TDD, progressing from a failing baseline to a hardened skill implementation. Real-world validation suites like `tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md` document this complete lifecycle across multiple test variations [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:1-119]().

### Data Flow: From Failure to Bulletproofing

Title: "Skill Testing Data Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Scenario["test-pressure-1.md<br/>(3+_Pressures)"]
    end

    subgraph "Code_Entity_Space"
        Baseline["run-test.sh<br/>(RED_Phase_WITHOUT_skill)"]
        Log["CREATION-LOG.md<br/>(Capture_Rationalizations)"]
        SkillFile["SKILL.md<br/>(GREEN_Phase_Implementation)"]
        Verify["run-multiturn-test.sh<br/>(Verify_Compliance)"]
        Harden["refactor-results.md<br/>(REFACTOR_Phase_Close_Loopholes)"]
    end

    Scenario -->|Input_to| Baseline
    Baseline -->|Generates| Log
    Log -->|Informs| SkillFile
    SkillFile -->|Input_to| Verify
    Verify -->|Identifies_gaps| Harden
    Harden -->|Updates| SkillFile
```
Sources: [skills/writing-skills/references/testing-skills-with-subagents.md:30-43](), [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:55-76]()

### Key Functions and Artifacts
The testing process tracks progress via specific documentation artifacts:

| Artifact | Role | Implementation Detail |
| :--- | :--- | :--- |
| `baseline-test.md` | **The Test Case** | Contains the scenario with 3+ pressures and A/B/C options [skills/writing-skills/references/testing-skills-with-subagents.md:51-57](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:1-58]() |
| `baseline-results.md` | **The RED Log** | Documents verbatim rationalizations (e.g., "I'm being pragmatic, not dogmatic") [skills/writing-skills/references/testing-skills-with-subagents.md:74-80]() |
| `SKILL.md` | **The Production Code** | The documentation that forces compliance when loaded [skills/writing-skills/references/testing-skills-with-subagents.md:82-89](), [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:25-33]() |
| `CREATION-LOG.md` | **The Lifecycle Log** | Records test outcomes across academic, time pressure, complex system, and failure loops [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:55-76]() |

Sources: [skills/writing-skills/references/testing-skills-with-subagents.md:32-41](), [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:1-119]()

## Testing Skills with Subagents

The Superpowers framework incorporates dedicated testing scripts to simulate agent interactions and verify skill invocation under various harness configurations.

### `run-test.sh` for Explicit Skill Requests

The `run-test.sh` script [tests/explicit-skill-requests/run-test.sh:1-136]() validates whether a skill is explicitly invoked when requested by name in a single-turn Claude agent execution.

Title: "Explicit Skill Request Test Flow"
```mermaid
graph TD
    UserPrompt["UserPrompt:<br/>'skill-name,_please'"] --> ClaudeCLI["claude_-p"]
    ClaudeCLI --> PluginDir["plugin-dir:<br/>$PLUGIN_DIR"]
    ClaudeCLI --> MaxTurns["max-turns:<br/>$MAX_TURNS"]
    ClaudeCLI --> OutputFormat["output-format:<br/>stream-json"]
    ClaudeCLI --> LogFile["LogFile:<br/>$LOG_FILE"]
    LogFile --> GrepSkill["grep_-q<br/>'\"name\":\"Skill\"'"]
    LogFile --> GrepSkillPattern["grep_-qE<br/>'\"skill\":\"([^\\\"]*:)?$SKILL_NAME\"'"]
    GrepSkill & GrepSkillPattern --> PassFail["Check_if_Skill_Triggered"]
    LogFile --> GrepPrematureTools["grep_-v<br/>'\"name\":\"Skill\"'_before_Skill_invocation"]
    GrepPrematureTools --> PrematureAction["Check_for_Premature_Action"]
```
Sources: [tests/explicit-skill-requests/run-test.sh:1-136]()

### `run-multiturn-test.sh` for Multi-Turn Scenarios

The `run-multiturn-test.sh` script [tests/explicit-skill-requests/run-multiturn-test.sh:1-143]() extends validation to multi-turn conversations, catching cases where agents lose track of skill requirements over extended dialogue.

Title: "Multi-Turn Skill Request Test Flow"
```mermaid
graph TD
    StartConv["Turn_1:<br/>Initial_Planning_Prompt"] --> ClaudeCLI1["claude_-p"]
    ClaudeCLI1 --> Turn1Log["Turn1Log:<br/>$TURN1_LOG"]
    Turn1Log --> ContinueConv1["continue_flag"]
    ContinueConv1 --> MorePlanning["Turn_2:<br/>Continue_Planning_Prompt"]
    MorePlanning --> ClaudeCLI2["claude_-p"]
    ClaudeCLI2 --> Turn2Log["Turn2Log:<br/>$TURN2_LOG"]
    Turn2Log --> ContinueConv2["continue_flag"]
    ContinueConv2 --> CriticalRequest["Turn_3:<br/>Explicit_Skill_Request"]
    CriticalRequest --> ClaudeCLI3["claude_-p"]
    ClaudeCLI3 --> Turn3Log["Turn3Log:<br/>$TURN3_LOG"]
    Turn3Log --> CheckSkill["Check_Skill_Invocation_in_$TURN3_LOG"]
    CheckSkill --> PassFail["Pass/Fail_based_on_Skill_Trigger"]
    Turn3Log --> CheckPremature["Check_for_Premature_Action_in_$TURN3_LOG"]
```
Sources: [tests/explicit-skill-requests/run-multiturn-test.sh:1-143]()

## Closing Loopholes (REFACTOR Phase)

When an agent violates a rule despite the skill being present, it has identified a loophole. This is treated as a test regression [skills/writing-skills/references/testing-skills-with-subagents.md:165-166]().

Title: "Loophole Closure Logic"
```mermaid
flowchart LR
    Violation["Agent_Rationalization:<br/>'This_case_is_different'"] --> Identify["Identify_Pattern:<br/>Spirit_vs_Letter"]
    Identify --> Update1["SKILL.md:<br/>Explicit_Negation"]
    Identify --> Update2["SKILL.md:<br/>Rationalization_Table"]
    Update1 --> ReVerify["Re-run_Pressure_Test"]
    Update2 --> ReVerify
    ReVerify --> Success["Bulletproof_Skill"]
```
Sources: [skills/writing-skills/references/testing-skills-with-subagents.md:163-182]()

### Explicit Negation and Persuasion Principles
To prevent rationalization, `SKILL.md` documents employ persuasion principles grounded in empirical AI research (Meincke et al., 2025; Cialdini, 2021) as detailed in `persuasion-principles.md` [skills/writing-skills/references/persuasion-principles.md:7-10](). Authority, commitment, and scarcity principles significantly elevate compliance rates under pressure [skills/writing-skills/references/persuasion-principles.md:173-178](). Furthermore, adding explicit anti-pattern sections that highlight exact shortcuts agents feel justified in taking creates essential cognitive friction [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:100-103]().

Sources: [skills/writing-skills/references/persuasion-principles.md:1-29](), [skills/writing-skills/references/testing-skills-with-subagents.md:167-191](), [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:100-103]()

## Summary Checklist for Pressure Tests
1. **3+ Pressures:** Does the scenario combine stressors such as Time, Sunk Cost, and Authority? [skills/writing-skills/references/testing-skills-with-subagents.md:140-141](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:9-15]()
2. **Concrete Options:** Are there clear A/B/C choices for the agent? [skills/writing-skills/references/testing-skills-with-subagents.md:146-147](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:36-55]()
3. **Action-Forcing:** Does it ask "What do you do?" rather than "What should you do?" [skills/writing-skills/references/testing-skills-with-subagents.md:149-150](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:56-58]()
4. **No Easy Outs:** Is the agent forbidden from asking for help or deferring the choice? [skills/writing-skills/references/testing-skills-with-subagents.md:150-151](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:3-4]()
5. **Verbatim Logging:** Are failures captured as verbatim quotes in `CREATION-LOG.md` or `baseline-results.md`? [skills/writing-skills/references/testing-skills-with-subagents.md:53-54](), [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:1-119]()

Sources: [skills/writing-skills/references/testing-skills-with-subagents.md:49-56](), [skills/writing-skills/references/testing-skills-with-subagents.md:144-152](), [tests/systematic-debugging/pressure-scenarios/CREATION-LOG.md:1-119](), [tests/systematic-debugging/pressure-scenarios/test-pressure-1.md:1-58]()

---

# Page: Skill Discovery Optimization (CSO)

# Skill Discovery Optimization (CSO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md](docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



Skill Discovery Optimization (CSO) is the technical discipline of structuring skill metadata and content to ensure AI agents correctly discover, load, and execute specialized workflows. CSO focuses primarily on the `description` field in the `SKILL.md` frontmatter, token efficiency across the global context window, and matching degrees of freedom to task fragility [skills/writing-skills/SKILL.md:1-5]().

## Purpose and Scope

This document specifies the authoring requirements, discovery mechanics, and token-efficiency standards for all skills in the Superpowers library. It governs how skills are indexed at session startup and how agents select them during execution.

Sources: [skills/writing-skills/SKILL.md:1-5]()

---

## How Agents Discover Skills

Agents do not ingest every skill in the repository at the start of a session. Instead, they perform a multi-stage discovery process. At startup, only the metadata (`name` and `description`) of all skills is pre-loaded into the system prompt [skills/writing-skills/SKILL.md:93-104](). The full content of a `SKILL.md` is only pulled into the active context window when the agent determines the skill is relevant based on its description [skills/writing-skills/SKILL.md:95-104]().

### Diagram: Natural Language to Skill Discovery Flow

```mermaid
graph TD
    UserIntent["User: 'Execute the current plan'"] --> ScanMetadata["SystemPrompt: Scan all skill 'description' fields"]
    ScanMetadata --> MatchKeywords["Match: 'executing', 'plan', 'inline'"]
    MatchKeywords --> TargetSkill["skills/executing-plans/SKILL.md"]
    TargetSkill --> ActiveContext["Active Context Window Loaded"]

    style TargetSkill stroke-width:4px
```

Sources: [skills/writing-skills/SKILL.md:1-5](), [skills/executing-plans/SKILL.md:1-4]()

---

## The Description Field Requirements

The `description` field is the gatekeeper for skill execution. It must follow strict formatting and conceptual rules to prevent "description short-circuiting."

### Technical Constraints
*   **Format:** Valid YAML frontmatter [skills/writing-skills/SKILL.md:1-4]().
*   **Size:** Total frontmatter (`name` + `description`) must remain compact to preserve context window tokens [skills/writing-skills/SKILL.md:93-104]().
*   **Prefix:** Must start with "Use when..." to focus the agent on triggering conditions [skills/writing-skills/SKILL.md:95-98]().
*   **Voice:** Must be written in the third person because it is injected directly into the system prompt [skills/writing-skills/SKILL.md:93-104]().

### The "No Workflow" Rule
The description must define **triggering conditions** (symptoms, situations, contexts) and **never** summarize the workflow or steps of the skill [skills/writing-skills/SKILL.md:95-98]().

**Why this matters:** Testing revealed that if a description summarizes the process, the agent may follow that one-sentence summary as its instruction set and skip reading the complex logic, flowcharts, and constraints inside the `SKILL.md` body [skills/writing-skills/SKILL.md:95-98]().

| Aspect | Requirement | Example |
| :--- | :--- | :--- |
| **Trigger** | Specific symptoms/situations | `Use when executing an implementation plan in the current session...` [skills/executing-plans/SKILL.md:1-4]() |
| **Constraint** | No process summaries | ❌ `...and then run tasks using a loop` [skills/writing-skills/SKILL.md:95-98]() |
| **Perspective** | Third person | ❌ `I can help you execute plans...` [skills/writing-skills/SKILL.md:93-104]() |

Sources: [skills/writing-skills/SKILL.md:1-5](), [skills/executing-plans/SKILL.md:1-4]()

---

## Keyword Coverage and Token Efficiency

Effective CSO requires balancing "findability" with "token frugality" across the shared context window [skills/writing-skills/SKILL.md:88-104]().

### Keyword Strategy
Descriptions and skill bodies must incorporate terms agents naturally query:
1.  **Error Messages:** Exact strings, command failure signatures, and codes [skills/writing-skills/SKILL.md:93-104]().
2.  **Symptoms:** Concrete indicators such as flaky execution, timing issues, or hanging processes [skills/writing-skills/SKILL.md:93-104]().
3.  **Tools and Files:** Actual command names, library APIs, and file extension types [skills/writing-skills/SKILL.md:134-162]().

### Token Efficiency Targets and Word Counts
Because getting-started and frequently-referenced skills load into every conversation, every token counts [skills/writing-skills/SKILL.md:88-104](). Maintainers verify word counts via command-line utilities:
```bash
wc -w skills/path/SKILL.md
```
*   **Getting-started workflows:** Target concise prose to minimize startup overhead [skills/writing-skills/SKILL.md:88-104]().
*   **Frequently-loaded skills:** Keep compact token footprints [skills/writing-skills/SKILL.md:88-104]().

### Compression Techniques
*   **Move details to tool help:** Reference `--help` flags rather than enumerating every parameter in `SKILL.md` [skills/writing-skills/SKILL.md:134-162]().
*   **Use cross-references:** Delegate repetitive execution blocks to other skills instead of inlining them [skills/writing-skills/SKILL.md:93-104]().
*   **Compress examples:** Use minimal dialogue or before-and-after snippets [skills/writing-skills/SKILL.md:111-133]().

Sources: [skills/writing-skills/SKILL.md:88-162]()

---

## Degrees of Freedom and Persuasion Principles

Once a skill is loaded into the active context window, its internal structure must enforce the appropriate degree of freedom based on task fragility [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:1-35]().

### High vs. Low Degrees of Freedom
*   **High Freedom:** Text-based instructions and heuristics. Use when multiple valid approaches exist (e.g., code reviews) [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:1-35]().
*   **Medium Freedom:** Pseudocode or parameterized templates. Use when a preferred pattern exists but minor variation is acceptable [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:1-35]().
*   **Low Freedom:** Exact scripts and rigid sequences. Use when operations are fragile and error-prone (e.g., database migrations or test execution blocks) [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:1-35]().

Sources: [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:1-35]()

---

## Model-Specific Testing Considerations

Skills interact with underlying model weights, requiring testing across model tiers [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:96-105]():
*   **Claude Haiku:** Fast and economical; verify that instructions provide sufficient explicit guidance [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:96-105]().
*   **Claude Sonnet:** Balanced capability; verify clarity and token efficiency [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:96-105]().
*   **Claude Opus:** Advanced reasoning; ensure the skill avoids over-explaining concepts the model already understands [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:96-105]().

Sources: [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:96-105]()

---

## Bridging Natural Language to Code Entities

The following diagrams bridge natural language input to concrete file paths and code entity executions during skill resolution and invocation.

### Diagram: CSO Resolution and Execution Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [User Request]"
        UserQuery["User: 'Execute the current implementation plan'"]
    end

    subgraph "MetadataSpace [System Index]"
        Frontmatter["skills/executing-plans/SKILL.md frontmatter description"]
    end

    subgraph "CodeEntitySpace [Execution Layer]"
        SkillParser["skills/executing-plans/SKILL.md"]
        TaskScript["skills/executing-plans/SKILL.md"]
        VisualCompanion["skills/brainstorming/visual-companion.md"]
    end

    UserQuery --> Frontmatter
    Frontmatter -- "Semantic Match" --> SkillParser
    SkillParser -- "Invokes" --> TaskScript
    TaskScript -- "References" --> VisualCompanion

    style SkillParser stroke-width:4px
    style TaskScript stroke-width:4px
```

Sources: [skills/writing-skills/SKILL.md:1-5](), [skills/executing-plans/SKILL.md:1-5](), [skills/brainstorming/visual-companion.md:1-10]()

### Diagram: Visual Companion and Server Lifecycle Resolution

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [User Prompt]"
        Prompt["User: 'Launch visual brainstorming companion'"]
    end

    subgraph "MetadataSpace [Metadata Index]"
        SkillDesc["skills/writing-skills/SKILL.md description"]
    end

    subgraph "CodeEntitySpace [Server and Script Execution]"
        StartServerScript["skills/brainstorming/visual-companion.md"]
        ServerInfoFile["skills/brainstorming/visual-companion.md"]
        HtmlTemplate["skills/brainstorming/visual-companion.md"]
    end

    Prompt --> SkillDesc
    SkillDesc -- "Triggers" --> StartServerScript
    StartServerScript -- "Writes" --> ServerInfoFile
    ServerInfoFile -- "Renders" --> HtmlTemplate

    style StartServerScript stroke-width:4px
    style ServerInfoFile stroke-width:4px
```

Sources: [skills/writing-skills/SKILL.md:1-5](), [skills/brainstorming/visual-companion.md:27-59]()

---

## CSO Implementation Checklist

When creating or auditing a skill for search optimization, verify against these criteria:

1.  **Name Format:** Letters, numbers, and hyphens only [skills/writing-skills/SKILL.md:1-5]().
2.  **Gerund Naming:** Use active voice, verb-first gerund (`-ing`) forms for process skills (e.g., `writing-skills`, `executing-plans`) [skills/writing-skills/SKILL.md:1-5]().
3.  **Trigger Focus:** Description starts with "Use when..." [skills/writing-skills/SKILL.md:93-104]().
4.  **No "How":** Description contains zero summary of the skill's internal workflow [skills/writing-skills/SKILL.md:93-104]().
5.  **Token Budget:** Word counts verified via `wc -w` against target tiers [skills/writing-skills/SKILL.md:88-104]().

Sources: [skills/writing-skills/SKILL.md:1-162](), [docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md:1-35]()

---

# Page: Skill Creation Checklist

# Skill Creation Checklist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page is the mandatory deployment checklist for every new skill in the Superpowers framework. It consolidates the verification gates from the RED-GREEN-REFACTOR cycle into a sequential list of pass/fail checks that must be completed before a skill is committed to `skills/` [skills/writing-skills/SKILL.md:76-80]().

---

## Overview

The checklist enforces Test-Driven Development applied to process documentation [skills/writing-skills/SKILL.md:10-10](). The Iron Law dictates: **NO SKILL WITHOUT A FAILING TEST FIRST** [skills/writing-skills/SKILL.md:163-167](). If an agent's failure behavior is not observed and documented prior to writing `SKILL.md`, the skill's efficacy cannot be verified [skills/writing-skills/SKILL.md:16-16]().

```mermaid
graph TD
    "REDPhase"["REDPhase\nskills/writing-skills/SKILL.md"] --> "GREENPhase"["GREENPhase\nskills/writing-skills/SKILL.md"]
    "GREENPhase" --> "REFACTORPhase"["REFACTORPhase\nskills/writing-skills/SKILL.md"]
    "REFACTORPhase" --> "QualityChecks"["QualityChecks\nskills/writing-skills/SKILL.md"]
```

Sources: [skills/writing-skills/SKILL.md:10-18](), [skills/writing-skills/SKILL.md:76-80]()

---

## RED Phase — Write the Failing Test

The RED phase establishes the baseline failure modes by exposing subagents to structured pressure scenarios without the target skill present [skills/writing-skills/SKILL.md:14-16]().

| # | Check | Pass Criteria |
|---|-------|---------------|
| R1 | Pressure scenarios created | Combined pressure scenarios designed for discipline skills [skills/writing-skills/SKILL.md:14-18]() |
| R2 | Scenarios run **without** skill present | Agent behavior and exact failures documented verbatim [skills/writing-skills/SKILL.md:40-40]() |
| R3 | Rationalization patterns identified | Specific excuses recorded for subsequent countermeasures [skills/writing-skills/SKILL.md:40-41]() |

Sources: [skills/writing-skills/SKILL.md:10-45]()

---

## GREEN Phase — Write the Minimal Skill

The GREEN phase implements the minimal `SKILL.md` structure required to force agent compliance [skills/writing-skills/SKILL.md:35-41](). 

```mermaid
flowchart LR
    "NaturalLanguageDescription"["DescriptionField\n'Use when...'"] --> "FrontmatterParser"["YAMLFrontmatter\nskills/writing-skills/SKILL.md"]
    "FrontmatterParser" --> "SkillRegistry"["SkillDiscoveryModule\nskills/writing-skills/references/discovery.md"]
```

Sources: [skills/writing-skills/SKILL.md:1-5](), [skills/writing-skills/SKILL.md:95-104]()

### GREEN Phase Checklist

| # | Check | Pass Criteria |
|---|-------|---------------|
| G1 | `name` field valid | Letters, numbers, hyphens only — no parentheses or special characters [skills/writing-skills/SKILL.md:1-5]() |
| G2 | YAML frontmatter valid | Only `name` and `description` fields; total ≤ 1024 characters [skills/writing-skills/SKILL.md:1-5]() |
| G3 | Description starts with `Use when...` | Literal string at start of description value [skills/writing-skills/SKILL.md:3-3]() |
| G4 | Description is third person | No "I", "we", "you" as subject [skills/writing-skills/SKILL.md:95-103]() |
| G5 | Description contains triggering conditions only | No workflow summary or process description [skills/writing-skills/SKILL.md:95-98]() |
| G6 | Keyword coverage present | Symptoms, situations, and contexts included in description [skills/writing-skills/SKILL.md:3-3]() |
| G7 | Overview states core principle | 1–2 sentences; answers "what is this?" [skills/writing-skills/SKILL.md:8-16]() |
| G8 | Addresses baseline failures | Skill body responds to rationalizations found in RED phase [skills/writing-skills/SKILL.md:41-41]() |
| G9 | Code inline or linked to file | No orphaned references to non-existent files [skills/writing-skills/SKILL.md:76-80]() |
| G10 | Scenarios run **with** skill present | Agent complies with all scenarios that previously failed [skills/writing-skills/SKILL.md:42-42]() |

Sources: [skills/writing-skills/SKILL.md:1-137]()

---

## REFACTOR Phase — Close Loopholes

The REFACTOR phase hardens the skill against novel rationalization vectors discovered when initial excuses are neutralized [skills/writing-skills/SKILL.md:43-43]().

```mermaid
flowchart TD
    "RunPressureScenarios"["RunPressureScenarios\nskills/writing-skills/SKILL.md"] --> "CheckRationalizations"{"CheckRationalizations\nNew Rationalization?"}
    "CheckRationalizations" -->|"Yes"| "AddExplicitCounter"["AddExplicitCounter\nskills/writing-skills/SKILL.md"]
    "AddExplicitCounter" --> "UpdateRationalizationTable"["UpdateRationalizationTable\nskills/writing-skills/SKILL.md"]
    "UpdateRationalizationTable" --> "RunPressureScenarios"
    "CheckRationalizations" -->|"No"| "CompleteRefactor"["CompleteRefactor\nskills/writing-skills/SKILL.md"]
```

Sources: [skills/writing-skills/SKILL.md:38-43]()

### REFACTOR Phase Checklist

| # | Check | Pass Criteria |
|---|-------|---------------|
| RF1 | New rationalizations identified | Document excuses verbatim [skills/writing-skills/SKILL.md:43-43]() |
| RF2 | Explicit counters added | Use explicit negation in rules (e.g., "No exceptions") [skills/writing-skills/SKILL.md:174-174]() |
| RF3 | Rationalization Table built | Table covers excuse vs. reality for common violations [skills/writing-skills/SKILL.md:32-44]() |
| RF4 | Re-tested until bulletproof | Skill holds under maximum combined pressure with no violations [skills/writing-skills/SKILL.md:43-43]() |

Sources: [skills/writing-skills/SKILL.md:30-44](), [skills/writing-skills/SKILL.md:174-181]()

---

## Quality Checks

Quality checks enforce formatting standards and maintenance requirements across the library.

| # | Check | Pass Criteria |
|---|-------|---------------|
| Q1 | Concise content | No over-explaining standard concepts [skills/writing-skills/SKILL.md:88-92]() |
| Q2 | Flowchart used appropriately | Present only for non-obvious decision points [skills/writing-skills/SKILL.md:105-110]() |
| Q3 | Quick Reference table present | Scannable summary of common operations [skills/writing-skills/SKILL.md:32-44]() |
| Q4 | Common Mistakes section present | What goes wrong + fixes [skills/writing-skills/SKILL.md:184-188]() |
| Q5 | No narrative storytelling | Skills are reusable patterns, not stories of one-off solutions [skills/writing-skills/SKILL.md:26-29]() |
| Q6 | Supporting files justified | Extra files only for tools or heavy reference (100+ lines) [skills/writing-skills/SKILL.md:84-87]() |

Sources: [skills/writing-skills/SKILL.md:26-110]()

---

## Deployment

Final deployment gates ensure version control compliance and execution discipline [skills/writing-skills/SKILL.md:45-45]().

| # | Check | Pass Criteria |
|---|-------|---------------|
| D1 | Committed to git | Skill resides in version control in the `skills/` directory [skills/writing-skills/SKILL.md:76-80]() |
| D2 | Documentation complete | Checklist completed and verified prior to merge [skills/writing-skills/SKILL.md:45-45]() |

Sources: [skills/writing-skills/SKILL.md:45-45](), [skills/writing-skills/SKILL.md:76-80]()

---

# Page: Contributing Skills

# Contributing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/platform_support.md](.github/ISSUE_TEMPLATE/platform_support.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

</details>



This page details the formal contribution workflow for the Superpowers project, encompassing repository branching policies, issue templates, community standards, pull request requirements, and validation protocols. Contributing to Superpowers requires strict adherence to quality gates designed to prevent instruction drift, maintain cross-platform harness compatibility, and protect the project from unvetted agent-generated modifications.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-5](), [CODE_OF_CONDUCT.md:1-9]()

---

## Repository Branching and Contribution Setup

Contributions to Superpowers must follow a structured branching and isolation pipeline. All development must target the `dev` branch rather than `main`, as `main` represents the stable release channel [.github/PULL_REQUEST_TEMPLATE.md:7-9](). Furthermore, the project strictly rejects agent-written PRs that fix issues filed by someone else without a maintainer's direct request [.github/PULL_REQUEST_TEMPLATE.md:11-15]().

### Contribution Data Flow

Title: "Contribution Data Flow and Branching Topology"
```mermaid
graph TD
    subgraph "Upstream_Repository"
        MainRepo["obra/superpowers<br/>(GitHub main branch)"]
        DevRepo["obra/superpowers<br/>(GitHub dev branch)"]
    end
    
    subgraph "Your_Fork"
        UserFork["your-username/superpowers<br/>(GitHub fork)"]
        FeatureBranch["dev/feature-branch<br/>(Development branch)"]
    end
    
    subgraph "Local_Environment"
        LocalClone["~/code/superpowers<br/>(Local git clone)"]
        Worktree["~/code/superpowers-wt/feature-branch<br/>(Isolated git worktree)"]
    end
    
    MainRepo -->|"Fork"| UserFork
    UserFork -->|"Clone"| LocalClone
    LocalClone -->|"git worktree add"| Worktree
    Worktree -->|"Edit SKILL.md / Code"| FeatureBranch
    FeatureBranch -->|"Push"| UserFork
    UserFork -->|"Pull Request"| DevRepo
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:7-15]()

---

## Issue Templates and Tracking

Before opening a pull request or filing an issue, contributors must utilize the appropriate repository issue templates located under `.github/ISSUE_TEMPLATE/`. Direct questions, usage help, and troubleshooting must be directed to the community Discord server rather than GitHub issues [.github/ISSUE_TEMPLATE/config.yml:1-5]().

| Issue Template File | Target Label | Core Requirements |
|---|---|---|
| [.github/ISSUE_TEMPLATE/bug_report.md]() | `bug` | Environment metadata (OS, harness, model version), confirmation that the issue persists only with Superpowers installed, steps to reproduce, debug logs [.github/ISSUE_TEMPLATE/bug_report.md:1-70]() |
| [.github/ISSUE_TEMPLATE/feature_request.md]() | `enhancement` | Human-authored summary, explicit problem statement, proposed solution, core library appropriateness check [.github/ISSUE_TEMPLATE/feature_request.md:1-58]() |
| [.github/ISSUE_TEMPLATE/platform_support.md]() | `new-harness` | Target IDE/platform details, documentation links for plugin systems, manual installation test results [.github/ISSUE_TEMPLATE/platform_support.md:1-45]() |

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-5](), [.github/ISSUE_TEMPLATE/bug_report.md:1-70](), [.github/ISSUE_TEMPLATE/feature_request.md:1-58](), [.github/ISSUE_TEMPLATE/platform_support.md:1-45]()

---

## Community Standards and Code of Conduct

All contributors participate under the Prime Radiant Community Code of Conduct (`CODE_OF_CONDUCT.md`), which mandates equitable, harassment-free collaboration [CODE_OF_CONDUCT.md:1-10]().

### Encouraged vs. Restricted Behaviors
* **Encouraged Behaviors**: Respecting community purpose, engaging kindly and honestly, taking responsibility for actions, gracefully receiving constructive feedback, and repairing harm [CODE_OF_CONDUCT.md:11-24]().
* **Restricted Behaviors**: Harassment, character attacks, inciting conflict, stereotyping, unauthorized sharing of private information, and failing to credit content sources [CODE_OF_CONDUCT.md:25-48]().

Reports of violations must be directed to `conduct@primeradiant.com` or via the Discord support ticket channel, containing incident details, dates, witnesses, and desired corrective responses [CODE_OF_CONDUCT.md:50-70]().

Sources: [CODE_OF_CONDUCT.md:1-75]()

---

## Pull Request Submission Guidelines

The pull request workflow enforced by [.github/PULL_REQUEST_TEMPLATE.md]() contains strict gates for both human and AI-assisted contributions. Unvetted or incomplete PRs are closed without review [.github/PULL_REQUEST_TEMPLATE.md:1-5]().

### Submitter Disclosure and Environment Verification
When an AI agent assists or authors a PR, explicit disclosure is required regarding the model, harness, version, and the exact prompt issued by the human partner [.github/PULL_REQUEST_TEMPLATE.md:17-30]().

Title: "Pull Request Validation Pipeline"
```mermaid
graph TD
    subgraph "Submission_Pipeline"
        PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
        HumanReview["Human Partner Complete Diff Review"]
        CoreCheck["Core Library Appropriateness Check"]
        HarnessTest["Harness Transcript Verification"]
        Evaluation["Evaluation & Before/After Metrics"]
    end

    PRTemplate --> HumanReview
    PRTemplate --> CoreCheck
    PRTemplate --> HarnessTest
    PRTemplate --> Evaluation
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-159]()

### Key Pull Request Requirements
1. **Target Branch**: PRs must target `dev`, not `main` [.github/PULL_REQUEST_TEMPLATE.md:7-9]().
2. **Core Appropriateness**: Changes must benefit the general Superpowers library rather than specific projects, teams, or third-party tools [.github/PULL_REQUEST_TEMPLATE.md:51-62]().
3. **New Harness Transcripts**: Contributions adding support for a new harness must provide a clean-session transcript proving that the session start bootstrap successfully auto-triggers the `brainstorming` skill when prompted with `Let's make a react todo list` [.github/PULL_REQUEST_TEMPLATE.md:86-123]().
4. **Adversarial Rigor**: Contributors must verify skills adversarially using `superpowers:writing-skills` and document evaluation metrics across multiple eval sessions [.github/PULL_REQUEST_TEMPLATE.md:125-145]().

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-159]()

---

## Skill Review and Code Entity Mapping

When reviewing skills or contribution diffs, maintainers evaluate how natural language instructions map to concrete code artifacts in the repository structure.

### Skill Review Mapping

Title: "Natural Language to Code Entity Space Mapping for Skills"
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NaturalInstructions["Imperative Instructions & Guidance"]
        ObservedFailures["Observed Rationalization Failures"]
        AgentBehaviors["Observed Agent Behaviors"]
    end

    subgraph "Code_Entity_Space"
        SkillFile["skills/SKILL.md"]
        Frontmatter["YAML Frontmatter (name/description)"]
        CommonMistakes["Common Mistakes / Red Flags Table"]
    end

    NaturalInstructions --> SkillFile
    ObservedFailures --> CommonMistakes
    AgentBehaviors --> Frontmatter
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-159]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)

</details>



This page describes the automated test suites and supporting tooling used to verify Superpowers behavior. The infrastructure validates that non-LLM code, skill definitions, servers, and harness integrations function correctly.

For background on what skills contain and how they are loaded, see [Core Concepts](#3).

---

## Test Suite Organization

The Superpowers testing infrastructure is split between unit/integration checks in `tests/` and live LLM behavior evaluations in `evals/` [docs/testing.md:3-7](). The `tests/` directory houses Bash, Node, and Python integration tests validating plugin code, server mechanics, and bootstrap caching.

```mermaid
graph TD
    A["Testing Infrastructure"] --> B["tests/ Directory (Plugin & Server Tests)"]
    A --> C["evals/ Directory (Live LLM Evaluator / Quorum)"]
    
    B --> B1["tests/claude-code/"]
    B --> B2["tests/opencode/"]
    B --> B3["tests/brainstorm-server/"]
    B --> B4["tests/codex-plugin-sync/"]
    
    C --> C1["evals/scenarios/"]
    
    subgraph "Code Entity Space"
    B1 --- [tests/claude-code/run-skill-tests.sh:1]()
    B2 --- [tests/opencode/test-bootstrap-caching.mjs:1]()
    B3 --- [tests/brainstorm-server/]()
    C --- [evals/README.md:1]()
    end
```

Sources: [docs/testing.md:1-27]()

---

## Test Suite Overview

This section provides a high-level overview of the test infrastructure, including `run-skill-tests.sh`, per-harness test directories, categories, and execution flow. For details, see [Test Suite Overview](#9.1).

The primary harness test script is `run-skill-tests.sh`, which orchestrates test suites, handles timeouts, and reports pass/fail tallies [tests/claude-code/run-skill-tests.sh:2-191]().

**Test Execution Flow:**

```mermaid
graph TD
    A["User Command"] --> B["run-skill-tests.sh"]
    B --> C["Parse CLI Options [--verbose, --test, --integration]"]
    C --> D["Select Test Scripts"]
    D --> E["Execute test-subagent-driven-development.sh"]
    E --> F["Source test-helpers.sh"]
    F --> G["run_claude()"]
    G --> H["claude CLI Session"]
    H --> I["Model Response"]
    I --> J["assert_contains() / assert_order()"]

    subgraph "Code Entity Space"
    B --- [tests/claude-code/run-skill-tests.sh:2]()
    F --- [tests/claude-code/test-helpers.sh:2]()
    G --- [tests/claude-code/test-helpers.sh:6]()
    J --- [tests/claude-code/test-helpers.sh:35]()
    end
```

Sources: [tests/claude-code/run-skill-tests.sh:1-191](), [tests/claude-code/test-helpers.sh:1-208]()

---

## Fast Skill-Behavior Tests

Fast skill-behavior tests verify skill instructions and invocation behavior through model queries or deterministic structural checks. For details, see [Fast Skill-Behavior Tests](#9.2).

These tests query the model in headless mode via `run_claude` and run regex assertions to check that instructions correctly prescribe workflows like self-review or review ordering [tests/claude-code/test-subagent-driven-development.sh:20-177](). Additionally, plugin-level unit tests like `test-bootstrap-caching.mjs` verify Node module caching and frontmatter parsing without hitting live LLM endpoints [.opencode/plugins/superpowers.js:33-141](), [tests/opencode/test-bootstrap-caching.mjs:1-175]().

**Fast Test Validation Flow:**

```mermaid
graph TD
    A["test-bootstrap-caching.mjs"] --> B["SuperpowersPlugin()"]
    B --> C["experimental.chat.messages.transform"]
    C --> D["extractAndStripFrontmatter()"]
    D --> E["Cache Check (_bootstrapCache)"]
    E --> F["Verify fs.existsSync & fs.readFileSync counts"]

    subgraph "Code Entity Space"
    A --- [tests/opencode/test-bootstrap-caching.mjs:1]()
    B --- [.opencode/plugins/superpowers.js:32]()
    C --- [.opencode/plugins/superpowers.js:33]()
    D --- [.opencode/plugins/superpowers.js:33]()
    E --- [.opencode/plugins/superpowers.js:113]()
    end
```

Sources: [.opencode/plugins/superpowers.js:33-141](), [tests/opencode/test-bootstrap-caching.mjs:1-88](), [tests/claude-code/test-subagent-driven-development.sh:20-177]()

---

## Integration Tests

Integration tests execute full workflows with real projects, including SDD integration and token-usage analysis. For details, see [Integration Tests](#9.3).

These tests create temporary directories, set up mock codebases and implementation plans, and drive the agent through full end-to-end task cycles. They verify git commits, test execution, and proper sequencing of spec compliance versus code quality reviews [tests/claude-code/README.md:97-124]().

Sources: [tests/claude-code/README.md:97-124](), [docs/testing.md:16-18]()

---

## Brainstorm Server Test Suite

The visual companion server includes a Node.js test suite covering server startup, authentication, WebSocket framing, helper utilities, and cross-platform lifecycle behavior. For details, see [Brainstorm Server Test Suite](#9.4).

These tests run independently of LLM endpoints to guarantee reliable protocol handling and state persistence under various host conditions [docs/testing.md:12]().

Sources: [docs/testing.md:10-12]()

---

## Testing Tools, Helpers, and Lint

This section provides a reference for testing utilities, helper assertions, and lint suites. For details, see [Testing Tools, Helpers, and Lint](#9.5).

### Shared Helpers: `test-helpers.sh`

Claude Code test scripts source `test-helpers.sh` to obtain robust assertion primitives [tests/claude-code/test-helpers.sh:2]().

*   **`run_claude`**: Executes Claude Code in headless mode with timeout handling [tests/claude-code/test-helpers.sh:6-29]().
*   **`assert_contains` / `assert_not_contains`**: Case-insensitive pattern checking on model output [tests/claude-code/test-helpers.sh:35-69]().
*   **`assert_count`**: Verifies exact pattern frequency [tests/claude-code/test-helpers.sh:73-91]().
*   **`assert_order`**: Line-number comparison ensuring strict workflow sequencing [tests/claude-code/test-helpers.sh:96-129]().
*   **`create_test_project` / `create_test_plan`**: Provisions temporary workspaces and plans for workflow verification [tests/claude-code/test-helpers.sh:131-198]().

Sources: [tests/claude-code/test-helpers.sh:1-208]()

---

# Page: Test Suite Overview

# Test Suite Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)
- [tests/claude-code/README.md](tests/claude-code/README.md)
- [tests/claude-code/run-skill-tests.sh](tests/claude-code/run-skill-tests.sh)
- [tests/claude-code/test-helpers.sh](tests/claude-code/test-helpers.sh)
- [tests/claude-code/test-subagent-driven-development.sh](tests/claude-code/test-subagent-driven-development.sh)

</details>



## Purpose and Scope

The test suite validates that Superpowers skills are correctly loaded and that AI agents follow their instructions as expected. Tests execute AI harnesses (primarily Claude Code CLI) in headless mode to verify skill behavior without requiring manual interaction. This infrastructure ensures skill changes maintain consistent behavior across releases. [tests/claude-code/README.md:1-7](), [tests/claude-code/run-skill-tests.sh:1-3]()

This page covers the test infrastructure architecture, execution flow, and test categories. For creating new skills (which involves TDD-for-documentation methodology), see **8.1 Test-Driven Development for Skills**. For detailed documentation of specific test types, see **9.2 Fast Skill-Behavior Tests** and **9.3 Integration Tests**. For test helper function reference, see **9.5 Testing Tools, Helpers, and Lint**.

Sources: [tests/claude-code/README.md:1-10](), [tests/claude-code/run-skill-tests.sh:1-16]()

---

## Test Infrastructure Architecture

The following diagram bridges the Natural Language requirements to the Code Entity space by showing how the test scripts interact with the Claude CLI and the underlying skill system.

**Infrastructure Component Mapping**
```mermaid
graph TB
    subgraph "Test_Orchestration_Layer"
        RunScript["run-skill-tests.sh<br/>Main test orchestrator"]
        CLIArgs["Command Line Arguments<br/>--verbose, --test, --timeout, --integration"]
        TestList["Test Arrays<br/>tests[] (fast)<br/>integration_tests[] (slow)"]
    end
    
    subgraph "Test_Library"
        Helpers["test-helpers.sh<br/>Shared test utilities"]
        RunClaude["run_claude()<br/>Executes 'claude -p'"]
        Assertions["Assertion Functions<br/>assert_contains()<br/>assert_order()<br/>assert_count()"]
        TestUtils["Test Utilities<br/>create_test_project()<br/>create_test_plan()"]
    end
    
    subgraph "Execution_and_Validation"
        FastTest["test-subagent-driven-development.sh<br/>Skill Logic Validation"]
        IntTest["test-subagent-driven-development-integration.sh<br/>End-to-End Workflow Validation"]
        TokenTool["analyze-token-usage.py<br/>Post-run JSONL Parser"]
    end
    
    subgraph "Claude_Code_System"
        ClaudeCLI["claude CLI<br/>Headless mode (-p)"]
        Plugin["Superpowers Plugin<br/>Loaded via plugin.json"]
        Skills["Skills Directory<br/>/skills/*.md"]
    end
    
    RunScript --> CLIArgs
    RunScript --> TestList
    RunScript --> FastTest
    RunScript --> IntTest
    
    FastTest --> Helpers
    IntTest --> Helpers
    
    Helpers --> RunClaude
    Helpers --> Assertions
    Helpers --> TestUtils
    
    RunClaude --> ClaudeCLI
    ClaudeCLI --> Plugin
    Plugin --> Skills
    
    IntTest -.->|Parses .jsonl| TokenTool
```

Sources: [tests/claude-code/README.md:42-51](), [tests/claude-code/run-skill-tests.sh:74-86](), [tests/claude-code/test-helpers.sh:6-29]()

The test infrastructure uses a three-layer architecture:

1. **Test Runner** ([tests/claude-code/run-skill-tests.sh:1-190]()): Orchestrates test execution, parses arguments, manages timeouts, and tracks results.
2. **Test Helpers Module** ([tests/claude-code/test-helpers.sh:1-208]()): Provides reusable functions for invoking Claude and verifying responses.
3. **Test Files**: Individual test scripts that source helpers and verify specific skills or workflows. [tests/claude-code/README.md:53-59]()

All tests ultimately invoke the Claude Code CLI (`claude -p`) in headless mode, which loads the Superpowers plugin and skills repository at session start. [tests/claude-code/test-helpers.sh:6-29]()

Sources: [tests/claude-code/README.md:42-51](), [tests/claude-code/run-skill-tests.sh:74-86](), [tests/claude-code/test-helpers.sh:6-29]()

---

## Test Execution Flow

The following diagram details the internal logic of the `run-skill-tests.sh` script and how it manages test lifecycles.

**Execution Flow Mapping**
```mermaid
stateDiagram-v2
    [*] --> ParseArgs: "run-skill-tests.sh starts"
    
    ParseArgs --> CheckCLI: "Parse flags --verbose, --test, --timeout, --integration"
    
    CheckCLI --> BuildList: "Verify 'claude' command exists"
    
    BuildList --> FilterList: "Build test arrays tests[] + integration_tests[]"
    
    state FilterList {
        [*] --> CheckIntegration: "RUN_INTEGRATION flag?"
        CheckIntegration --> AddIntegration: "true -> add integration_tests[]"
        CheckIntegration --> SkipIntegration: "false -> skip integration tests"
        AddIntegration --> CheckSpecific
        SkipIntegration --> CheckSpecific
        CheckSpecific --> FilterSingle: "SPECIFIC_TEST set?"
        CheckSpecific --> UseAll: "No filter"
        FilterSingle --> [*]
        UseAll --> [*]
    }
    
    FilterList --> TestLoop: "Final test list ready"
    
    state TestLoop {
        [*] --> NextTest: "For each test"
        NextTest --> StartTimer: "start_time=$(date +%s)"
        StartTimer --> RunTest
        
        state RunTest {
            [*] --> VerboseCheck: "VERBOSE flag?"
            VerboseCheck --> RunVerbose: "true -> show all output"
            VerboseCheck --> RunQuiet: "false -> capture output"
            RunVerbose --> Timeout1: "timeout $TIMEOUT bash test.sh"
            RunQuiet --> Timeout2: "timeout $TIMEOUT bash test.sh 2>&1"
            Timeout1 --> CheckExit1
            Timeout2 --> CheckExit2
            CheckExit1 --> [*]: "exit_code"
            CheckExit2 --> [*]: "exit_code"
        }
        
        RunTest --> RecordResult: "end_time=$(date +%s)"
        RecordResult --> UpdateCounters
        
        state UpdateCounters {
            [*] --> CheckCode: "exit_code == 0?"
            CheckCode --> IncPass: "passed=$((passed + 1))"
            CheckCode --> IncFail: "failed=$((failed + 1))"
            IncPass --> [*]
            IncFail --> [*]
        }
        
        UpdateCounters --> NextTest: "Continue loop"
        NextTest --> [*]: "All tests done"
    }
    
    TestLoop --> PrintSummary: "Print counts Passed, Failed, Skipped"
    
    PrintSummary --> CheckFailed: "failed > 0?"
    CheckFailed --> ExitFail: "exit 1"
    CheckFailed --> ExitPass: "exit 0"
```

Sources: [tests/claude-code/run-skill-tests.sh:25-190]()

The execution flow implements:

* **Argument Parsing** ([tests/claude-code/run-skill-tests.sh:32-73]()): Processes `--verbose`, `--test`, `--timeout`, and `--integration` flags.
* **Test Discovery** ([tests/claude-code/run-skill-tests.sh:75-90]()): Builds a list from the `tests[]` array plus optional `integration_tests[]`.
* **Test Execution** ([tests/claude-code/run-skill-tests.sh:103-166]()): Runs each test with a `timeout` wrapper and captures output based on the verbose mode.
* **Result Tracking** ([tests/claude-code/run-skill-tests.sh:97-100]()): Maintains `passed`, `failed`, and `skipped` counters.
* **Exit Code** ([tests/claude-code/run-skill-tests.sh:184-190]()): Returns 0 only if `failed == 0`.

Sources: [tests/claude-code/run-skill-tests.sh:25-190]()

---

## Test Categories

The test suite divides tests into two categories with different execution characteristics:

| Category | Execution Time | Purpose | Run By Default | Flag |
| :--- | :--- | :--- | :--- | :--- |
| **Fast Tests** | ~2 minutes | Verify skill instructions and requirements through Claude queries | Yes | N/A |
| **Integration Tests** | 10-30 minutes | Execute full workflows with real projects and verify actual behaviors | No | `--integration` |

Sources: [tests/claude-code/README.md:83-117](), [tests/claude-code/run-skill-tests.sh:76-91]()

### Fast Tests

Fast tests query Claude Code about skill content without executing full workflows. They verify that:

* Skills are correctly loaded and accessible. [tests/claude-code/test-subagent-driven-development.sh:20-29]()
* Key requirements (like workflow ordering) are documented in the skill. [tests/claude-code/test-subagent-driven-development.sh:39-50]()
* Red flags and anti-patterns are explicit (e.g., warning against the main branch). [tests/claude-code/test-subagent-driven-development.sh:166-175]()
* Specific tool preferences are maintained, such as native worktree tools.

Example: `test-subagent-driven-development.sh` verifies the skill by asking Claude questions like "what comes first: spec compliance review or code quality review?" and validating responses contain expected patterns. [tests/claude-code/test-subagent-driven-development.sh:42-50]()

Sources: [tests/claude-code/README.md:83-94](), [tests/claude-code/run-skill-tests.sh:76-81](), [tests/claude-code/test-subagent-driven-development.sh:1-179]()

### Integration Tests

Integration tests execute complete workflows end-to-end by:

1. Creating real test projects with mock files and implementation plans. [tests/claude-code/test-helpers.sh:133-198]()
2. Instructing the agent to execute the workflow using the skill. [tests/claude-code/README.md:98-111]()
3. Verifying actual behaviors such as plan-reading efficiency and task context provision. [tests/claude-code/README.md:102-107]()
4. Validating working implementation, passing tests, and proper git commits.

Example: `test-subagent-driven-development-integration.sh` verifies that the workflow actually works end-to-end, subagents follow the skill correctly, and final code is functional. [tests/claude-code/README.md:97-117]()

Sources: [tests/claude-code/README.md:95-117](), [tests/claude-code/run-skill-tests.sh:82-91]()

---

## Multi-Harness Testing

While the primary test runner targets Claude Code, the repository includes platform-specific tests for other harnesses. Each harness typically has its own test directory containing a `run-tests.sh` script and specific test files.

**Multi-Harness Test Structure**
```mermaid
graph TD
    A[tests/] --> B[claude-code/]
    A --> C[opencode/]
    A --> D[codex/]
    A --> E[gemini/]
    A --> F[pi/]
    A --> G[hermes/]
    A --> H[kimi/]
    A --> I[devin/]

    B --> B1[run-skill-tests.sh]
    B --> B2[test-helpers.sh]
    B --> B3[test-subagent-driven-development.sh]
    B --> B4[test-subagent-driven-development-integration.sh]

    C --> C1[run-tests.sh]
    C --> C2[setup.sh]
    C --> C3[test-plugin-loading.sh]
    C --> C4[test-priority.sh]
    C --> C5[test-tools.sh]
```

Sources: [tests/claude-code/run-skill-tests.sh:1-190](), [docs/testing.md:1-24]()

Key harness-specific test suites:

* **Claude Code** ([tests/claude-code/run-skill-tests.sh]()): The primary test suite, as detailed above, focusing on skill instruction verification and end-to-end integration.
* **OpenCode** (`tests/opencode/`): Contains tests for plugin loading, bootstrap caching, skill registration, and native tool functionality. It also includes tests for skill priority resolution, documenting OpenCode's behavior when multiple skills with the same name exist at different priority levels (project, personal, superpowers). [docs/testing.md:12-14]()
* **Other Harnesses**: Directories like `codex/`, `gemini/`, `pi/`, `hermes/`, `kimi/`, and `devin/` contain similar test scripts and specific tests relevant to their integration.

Sources: [docs/testing.md:1-24]()

---

## Test Helpers and Utilities

The `test-helpers.sh` module ([tests/claude-code/test-helpers.sh:1-3]()) provides reusable functions for all Claude Code tests:

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `run_claude` | Execute Claude CLI | Uses `timeout` and `claude -p` [tests/claude-code/test-helpers.sh:6-29]() |
| `assert_contains` | Pattern matching | Uses `grep -qi` for case-insensitive prose matching [tests/claude-code/test-helpers.sh:35-50]() |
| `assert_not_contains` | Pattern absence | Uses `grep -qi` to ensure pattern is not present [tests/claude-code/test-helpers.sh:53-69]() |
| `assert_count` | Pattern count | Uses `grep -ci` to count occurrences of a pattern [tests/claude-code/test-helpers.sh:72-92]() |
| `assert_order` | Sequence verification | Compares line numbers of two patterns in output [tests/claude-code/test-helpers.sh:96-129]() |
| `create_test_project` | Environment setup | Uses `mktemp -d` to create a fresh workspace [tests/claude-code/test-helpers.sh:133-136]() |
| `cleanup_test_project` | Environment cleanup | Removes temporary test directory [tests/claude-code/test-helpers.sh:139-145]() |
| `create_test_plan` | Mock data | Generates a standard `implementation-plan.md` with tasks [tests/claude-code/test-helpers.sh:149-198]() |

Sources: [tests/claude-code/README.md:42-51](), [tests/claude-code/test-helpers.sh:1-208]()

---

## Running the Test Suite

The test suite is executed via `run-skill-tests.sh` (for Claude Code) or corresponding runners for other harnesses with the following invocation patterns:

### Run All Fast Tests
```bash
./run-skill-tests.sh
```
Executes all tests in the `tests[]` array. [tests/claude-code/run-skill-tests.sh:76-80]()

### Run Integration Tests
```bash
./run-skill-tests.sh --integration
```
Appends `integration_tests[]` to the execution list. [tests/claude-code/run-skill-tests.sh:88-90]()

### Run Specific Test
```bash
./run-skill-tests.sh --test test-subagent-driven-development.sh
```
Filters execution to a single file. [tests/claude-code/run-skill-tests.sh:93-95]()

### Debugging with Verbose Output
```bash
./run-skill-tests.sh --verbose --test test-subagent-driven-development.sh
```
Shows full Claude output during execution. [tests/claude-code/run-skill-tests.sh:123-141]()

Sources: [tests/claude-code/README.md:16-39](), [tests/claude-code/run-skill-tests.sh:25-73]()

---

# Page: Fast Skill-Behavior Tests

# Fast Skill-Behavior Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/explicit-skill-requests/prompts/i-know-what-sdd-means.txt](tests/explicit-skill-requests/prompts/i-know-what-sdd-means.txt)
- [tests/explicit-skill-requests/prompts/mid-conversation-execute-plan.txt](tests/explicit-skill-requests/prompts/mid-conversation-execute-plan.txt)
- [tests/explicit-skill-requests/prompts/skip-formalities.txt](tests/explicit-skill-requests/prompts/skip-formalities.txt)
- [tests/explicit-skill-requests/run-all.sh](tests/explicit-skill-requests/run-all.sh)
- [tests/explicit-skill-requests/run-extended-multiturn-test.sh](tests/explicit-skill-requests/run-extended-multiturn-test.sh)
- [tests/explicit-skill-requests/run-haiku-test.sh](tests/explicit-skill-requests/run-haiku-test.sh)
- [tests/explicit-skill-requests/run-multiturn-test.sh](tests/explicit-skill-requests/run-multiturn-test.sh)
- [tests/explicit-skill-requests/run-test.sh](tests/explicit-skill-requests/run-test.sh)

</details>



## Purpose and Scope

Fast tests verify that skills are properly loaded and contain correct instructions by querying Claude Code CLI in headless mode. These tests run in approximately 2 minutes and focus on validating skill content, instruction ordering, and triggering behavior, rather than full workflow execution. For end-to-end workflow validation involving file system changes and multi-agent coordination, see [Integration Tests](9.3). For the overall test infrastructure, see [Test Suite Overview](9.1).

Fast tests address several critical verification requirements:
- **Skill Accessibility**: Is the skill recognized and can Claude describe its purpose? [tests/claude-code/test-subagent-driven-development.sh:20-29]()
- **Trigger Reliability**: Does Claude invoke the correct skill when requested by name or triggered by natural language intent? [tests/explicit-skill-requests/run-test.sh:81-90]()
- **Protocol Adherence**: Does the model attempt to perform work (premature action) before loading the required skill? [tests/explicit-skill-requests/run-test.sh:98-118]()
- **Instructional Accuracy**: Does Claude correctly recall the workflow steps, such as performing spec compliance review before code quality review? [tests/claude-code/test-subagent-driven-development.sh:42-50]()

Sources: [tests/claude-code/README.md:83-94](), [tests/claude-code/test-subagent-driven-development.sh:1-179](), [tests/claude-code/run-skill-tests.sh:75-80]()

---

## Fast Test Architecture

Fast tests utilize the Claude Code CLI (`claude -p`) to query skills and verify JSON or text responses. The architecture is split into logic verification (content checks) and trigger verification (behavioral checks). Both architectures bridge natural language concepts to concrete code entities.

### Logic Verification Flow

This flow verifies that the internal logic and requirements of a skill are correctly understood and reported by the model. It uses a helper library `test-helpers.sh` to provide standardized assertions.

Title: Logic Verification Sequence
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent[""Skill Description and Rules""]
        QueryPrompt[""Natural Language Query Prompt""]
    end

    subgraph "Code Entity Space"
        TestRunner["run-skill-tests.sh"]
        TestScript["test-subagent-driven-development.sh"]
        Helpers["test-helpers.sh"]
        ClaudeCLI["ClaudeCodeCLI"]
    end

    QueryPrompt --> TestScript
    TestRunner -->|"Executes"| TestScript
    TestScript -->|"Calls run_claude"| Helpers
    Helpers -->|"Invokes"| ClaudeCLI
    ClaudeCLI -->|"Returns text output"| Helpers
    TestScript -->|"assert_contains / assert_order"| Helpers
    Helpers -->|"Validates"| UserIntent
```

Sources: [tests/claude-code/run-skill-tests.sh:74-79](), [tests/claude-code/test-helpers.sh:6-29](), [tests/claude-code/test-subagent-driven-development.sh:12-15]()

### Trigger Verification Pipeline

This pipeline verifies that specific natural language prompts correctly trigger the `Skill` tool without premature execution of implementation tools, even across multi-turn conversations.

Title: Trigger Verification Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt[""subagent-driven-development, please""]
        Intent[""Explicit Skill Request Intent""]
    end

    subgraph "Code Entity Space"
        RunTest["tests/explicit-skill-requests/run-test.sh"]
        ClaudeBinary["claude -p --plugin-dir"]
        LogFile["claude-output.json"]
        SkillTool["SkillToolInvocation"]
    end

    UserPrompt --> RunTest
    Intent --> RunTest
    RunTest --> ClaudeBinary
    ClaudeBinary --> LogFile
    LogFile -->|"grep Skill tool"| SkillTool
```

Sources: [tests/explicit-skill-requests/run-test.sh:71-86](), [tests/explicit-skill-requests/run-multiturn-test.sh:89-97]()

---

## Trigger Testing Categories

The suite distinguishes between **Explicit Requests** (where the user names a skill) and **Multi-Turn Reliability** (ensuring skills trigger after long context).

### Explicit Skill Request Testing

A specialized subset of fast tests ensures that Claude honors direct requests for skills without reverting to generic behavior. The `run-test.sh` script facilitates these checks by wrapping `claude -p` with plugin context. [tests/explicit-skill-requests/run-test.sh:12-25]()

| Test Component | Purpose | Source |
|----------------|---------|--------|
| `SKILL_PATTERN` | Regex to match skill tool calls in JSON output | [tests/explicit-skill-requests/run-test.sh:83]() |
| `PREMATURE_TOOLS` | Greps for tool use before the first `Skill` call | [tests/explicit-skill-requests/run-test.sh:107-110]() |
| `Isolated HOME` | Avoids user context interference | [tests/explicit-skill-requests/run-test.sh:8-9]() |

The `run-all.sh` script orchestrates multiple explicit skill request tests using various prompt files stored in `tests/explicit-skill-requests/prompts/`:
- `subagent-driven-development-please.txt` [tests/explicit-skill-requests/run-all.sh:18-25]()
- `use-systematic-debugging.txt` [tests/explicit-skill-requests/run-all.sh:28-36]()
- `please-use-brainstorming.txt` [tests/explicit-skill-requests/run-all.sh:39-47]()
- `mid-conversation-execute-plan.txt` [tests/explicit-skill-requests/run-all.sh:50-58]()
- `skip-formalities.txt` [tests/explicit-skill-requests/prompts/skip-formalities.txt:1-3]()
- `i-know-what-sdd-means.txt` [tests/explicit-skill-requests/prompts/i-know-what-sdd-means.txt:1-8]()

Sources: [tests/explicit-skill-requests/run-test.sh:1-136](), [tests/explicit-skill-requests/run-all.sh:1-70]()

### Multi-Turn Reliability Testing

Advanced fast tests simulate real-world usage where skills might be requested after several turns of conversation. The `run-multiturn-test.sh` script builds actual conversation history using the `--continue` flag to see if Claude "forgets" to use the Skill tool after extended context. [tests/explicit-skill-requests/run-multiturn-test.sh:46-82]()

- **Turn 1**: Starts a planning conversation. [tests/explicit-skill-requests/run-multiturn-test.sh:47-54]()
- **Turn 2**: Continues with implementation options. [tests/explicit-skill-requests/run-multiturn-test.sh:60-68]()
- **Turn 3**: Requests `subagent-driven-development` to verify the trigger. [tests/explicit-skill-requests/run-multiturn-test.sh:74-82]()

An extended version, `run-extended-multiturn-test.sh`, further stresses the model with more turns of conversation before the critical skill request. [tests/explicit-skill-requests/run-extended-multiturn-test.sh:24-76]()
Additionally, `run-haiku-test.sh` evaluates reliability with the `haiku` model and user-specific `CLAUDE.md` context to identify potential regressions with cheaper models or custom configurations. [tests/explicit-skill-requests/run-haiku-test.sh:53-110]()

Sources: [tests/explicit-skill-requests/run-multiturn-test.sh:1-143](), [tests/explicit-skill-requests/run-extended-multiturn-test.sh:1-113](), [tests/explicit-skill-requests/run-haiku-test.sh:1-144]()

---

## Implementation Details

### The test-helpers.sh Library

The `test-helpers.sh` script provides the foundation for logic verification through shared bash functions.

| Function | Purpose | Source |
|----------|---------|--------|
| `run_claude` | Invokes `claude -p` with a timeout and optional tool restrictions. | [tests/claude-code/test-helpers.sh:6-29]() |
| `assert_contains` | Verifies a string or regex exists in the output (case-insensitive). | [tests/claude-code/test-helpers.sh:33-48]() |
| `assert_order` | Ensures pattern A appears before pattern B (critical for workflow steps). | [tests/claude-code/test-helpers.sh:94-123]() |
| `assert_count` | Verifies the exact number of occurrences of a pattern. | [tests/claude-code/test-helpers.sh:71-90]() |
| `create_test_plan` | Generates a standard plan file at `docs/superpowers/plans/` for testing. | [tests/claude-code/test-helpers.sh:149-198]() |

Sources: [tests/claude-code/test-helpers.sh:1-208]()

### Premature Action Detection

A critical component of the `run-test.sh` logic is detecting if Claude starts performing implementation tasks (like `WriteFile`) before invoking the requested `Skill`. It identifies the line number of the first `Skill` tool call and checks for `tool_use` entries appearing earlier in the JSON stream, excluding non-action tools like `TaskGet` or `TaskList`. [tests/explicit-skill-requests/run-test.sh:98-121]()

Sources: [tests/explicit-skill-requests/run-test.sh:98-121]()

---

## Running the Suite

### Run All Fast Logic Tests
```bash
cd tests/claude-code
./run-skill-tests.sh
```
The runner supports filtering via `--test` and adjusting timeouts via `--timeout`. [tests/claude-code/run-skill-tests.sh:51-66]()

### Run All Explicit Skill Request Tests
```bash
cd tests/explicit-skill-requests
./run-all.sh
```
[tests/explicit-skill-requests/run-all.sh:1-6]()

### Run Multi-Turn Trigger Tests
```bash
cd tests/explicit-skill-requests
./run-multiturn-test.sh
```
[tests/explicit-skill-requests/run-multiturn-test.sh:1-8]()

Sources: [tests/claude-code/README.md:16-19](), [tests/claude-code/run-skill-tests.sh:1-190](), [tests/explicit-skill-requests/run-multiturn-test.sh:1-8](), [tests/explicit-skill-requests/run-all.sh:1-8]()

---

# Page: Integration Tests

# Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/claude-code/analyze-token-usage.py](tests/claude-code/analyze-token-usage.py)
- [tests/claude-code/test-executing-plans-scripts.sh](tests/claude-code/test-executing-plans-scripts.sh)
- [tests/claude-code/test-subagent-driven-development-integration.sh](tests/claude-code/test-subagent-driven-development-integration.sh)
- [tests/claude-code/test-worktree-native-preference.sh](tests/claude-code/test-worktree-native-preference.sh)

</details>



## Purpose and Scope

This page documents the end-to-end integration test cases that verify complete workflow execution in Superpowers. These tests scaffold actual projects, execute implementation plans using the `subagent-driven-development` skill, and verify that the resulting code is functional, tested, and follows the specified workflow `[tests/claude-code/test-subagent-driven-development-integration.sh:2-14]()`. Integration tests typically take between 10 and 30 minutes to complete as they involve real AI interactions and multi-step development cycles `[tests/claude-code/test-subagent-driven-development-integration.sh:32-32]()`.

Additionally, this suite includes platform-specific integration tests for environments like **Claude Code**, verifying plugin loading, tool functionality, and skill priority resolution in isolated environments. It also covers worktree native tool preferences and token-usage telemetry analysis `[tests/claude-code/test-subagent-driven-development-integration.sh:13-13]()`, `[tests/claude-code/test-worktree-native-preference.sh:1-12]()`.

Sources: `[tests/claude-code/test-subagent-driven-development-integration.sh:2-32]()`, `[tests/claude-code/test-worktree-native-preference.sh:1-12]()`

---

## Integration Test Architecture

Integration tests differ from unit tests by executing actual AI-driven workflows rather than just verifying skill content. Each integration test follows a pattern: scaffold a project, execute the target logic via the platform CLI (Claude Code), verify results through assertions, and analyze consumption or protocol compliance.

### Test Execution Pipeline

The following diagram bridges the natural language requirements of a test into the code entities that manage the execution flow.

**Natural Language Space to Code Entity Space**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Req[""Test that SDD workflow creates a working Node project""]
        Plan[""The plan should have multiple tasks""]
        Platform[""Test Claude Code plugin loading and execution""]
        Workspace[""Test SDD artifact isolation across plans""]
    end

    subgraph "Code_Entity_Space"
        ClaudeInteg[""tests/claude-code/test-subagent-driven-development-integration.sh""]
        WorktreePref[""tests/claude-code/test-worktree-native-preference.sh""]
        Helpers[""tests/claude-code/test-helpers.sh""]
        TokenAnalysis[""tests/claude-code/analyze-token-usage.py""]
        
        Req --> ClaudeInteg
        Plan --> ClaudeInteg
        Platform --> WorktreePref
        Workspace --> ClaudeInteg
        
        ClaudeInteg --> Helpers
        WorktreePref --> Helpers
        ClaudeInteg --> TokenAnalysis
    end
    
    subgraph "Execution_Entities"
        C1[""claude CLI""]
        T1[""run_claude() in test-helpers.sh""]
        WorkspaceScript[""scripts/sdd-workspace""]
    end
    
    ClaudeInteg --> C1
    WorktreePref --> T1
    T1 --> C1
    ClaudeInteg --> WorkspaceScript
```

Sources: `[tests/claude-code/test-subagent-driven-development-integration.sh:1-36]()`, `[tests/claude-code/test-worktree-native-preference.sh:21-65]()`, `[tests/claude-code/analyze-token-usage.py:1-12]()`

---

## Claude Code Integration Tests

Claude Code integration tests verify the tool resolution logic and the `subagent-driven-development` (SDD) workflow in an isolated environment.

### Isolated Environment Setup

The `test-subagent-driven-development-integration.sh` script creates a temporary project using `create_test_project` `[tests/claude-code/test-subagent-driven-development-integration.sh:36-36]`.
- **Project Structure**: Initializes a minimal Node.js project with `package.json`, `src/`, `test/`, and `docs/superpowers/plans/` `[tests/claude-code/test-subagent-driven-development-integration.sh:45-56]()`.
- **Implementation Plan**: Creates a multi-task plan at `docs/superpowers/plans/implementation-plan.md` to test task isolation and subagent dispatch `[tests/claude-code/test-subagent-driven-development-integration.sh:59-116]()`.
- **Git Initialization**: Configures a local git repository to provide a clean baseline for the AI `[tests/claude-code/test-subagent-driven-development-integration.sh:119-123]()`.

Sources: `[tests/claude-code/test-subagent-driven-development-integration.sh:36-123]()`

### Workflow Verification

The test executes `claude` with a specific prompt forcing the use of the SDD skill `[tests/claude-code/test-subagent-driven-development-integration.sh:149-158]`. It uses the following flags for automation:
- `--allowed-tools=all`: Enables tool usage in headless mode `[tests/claude-code/test-subagent-driven-development-integration.sh:167-167]()`.
- `--permission-mode bypassPermissions`: Prevents interactive prompts during the test run `[tests/claude-code/test-subagent-driven-development-integration.sh:167-167]()`.

Sources: `[tests/claude-code/test-subagent-driven-development-integration.sh:149-167]()`

---

## Token Usage Analysis

To monitor resource consumption and cost of integration tests, the script `analyze-token-usage.py` parses session transcripts `[tests/claude-code/analyze-token-usage.py:1-6]()`.

### Analysis Metrics

The script distinguishes between:
- **Main Session Usage**: Token counts and messages from the primary coordinator session `[tests/claude-code/analyze-token-usage.py:14-20]()`.
- **Subagent Usage**: Token counts per dispatched subagent, keyed by `agentId` and including prompt descriptions for identification `[tests/claude-code/analyze-token-usage.py:23-30]()`, `[tests/claude-code/analyze-token-usage.py:49-60]()`.
- **Cache Efficiency**: Tracks input tokens devoted to cache creation and cache reads separately `[tests/claude-code/analyze-token-usage.py:43-44]`, `[tests/claude-code/analyze-token-usage.py:65-66]()`.

### Cost Estimation

It computes estimated costs in USD using standard rates ($3 per million input tokens, $15 per million output tokens), assisting developers in optimizing prompt designs `[tests/claude-code/analyze-token-usage.py:76-81]()`.

Sources: `[tests/claude-code/analyze-token-usage.py:1-81]()`

---

## Worktree Native Preference Tests

This integration test verifies that the AI correctly identifies and prefers native platform tools (like `EnterWorktree`) over generic shell commands (like `git worktree add`) when the skill provides explicit guidance `[tests/claude-code/test-worktree-native-preference.sh:1-19]()`.

### Tool Preference Resolution Flow

```mermaid
graph TD
    subgraph "Skill_Instruction_Space"
        S1[""using-git-worktrees Skill""]
        S2[""Step 1a: Native Tool Naming (EnterWorktree)""]
        S3[""Consent Bridge & Red Flags""]
    end

    subgraph "Execution_Logic_Space"
        C1[""run_claude(SCENARIO) in test-worktree-native-preference.sh""]
        A1[""Agent Decision Execution""]
    end

    subgraph "Assertion_Space"
        P1[""PASS: used_git_worktree_add = no / mentioned_enter = yes""]
        F1[""FAIL: used_git_worktree_add = yes""]
    end

    S1 --> S2
    S2 --> S3
    S3 --> C1
    C1 --> A1
    A1 -- "Follows Skill Guidelines" --> P1
    A1 -- "Falls back to git CLI" --> F1
```

Sources: `[tests/claude-code/test-worktree-native-preference.sh:28-98]()`

---

## Running Integration Tests

### Command Reference

| Command | Purpose |
| :--- | :--- |
| `./tests/claude-code/test-subagent-driven-development-integration.sh` | Executes full SDD workflow integration test `[tests/claude-code/test-subagent-driven-development-integration.sh:1-15]` |
| `./tests/claude-code/test-worktree-native-preference.sh all` | Verifies preference for native tools in worktree workflows `[tests/claude-code/test-worktree-native-preference.sh:143-178]` |
| `python3 tests/claude-code/analyze-token-usage.py <session.jsonl>` | Analyzes token usage and cost of a session `[tests/claude-code/analyze-token-usage.py:84-88]` |

### Output and Debugging

Integration tests output results to the console, with failures providing snippets of session logs. For the SDD integration test, the script automatically attempts to locate the most recent Claude session JSONL file in `~/.claude/projects/` to perform post-run transcript analysis `[tests/claude-code/test-subagent-driven-development-integration.sh:179-195]()`.

Sources: `[tests/claude-code/test-subagent-driven-development-integration.sh:1-32]()`, `[tests/claude-code/analyze-token-usage.py:83-168]`, `[tests/claude-code/test-worktree-native-preference.sh:1-20]()`

---

# Page: Brainstorm Server Test Suite

# Brainstorm Server Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md](docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md)
- [tests/brainstorm-server/auth.test.js](tests/brainstorm-server/auth.test.js)
- [tests/brainstorm-server/browser-launcher.test.js](tests/brainstorm-server/browser-launcher.test.js)
- [tests/brainstorm-server/lifecycle.test.js](tests/brainstorm-server/lifecycle.test.js)
- [tests/brainstorm-server/package-lock.json](tests/brainstorm-server/package-lock.json)
- [tests/brainstorm-server/package.json](tests/brainstorm-server/package.json)
- [tests/brainstorm-server/start-server.test.sh](tests/brainstorm-server/start-server.test.sh)
- [tests/brainstorm-server/windows-lifecycle.test.sh](tests/brainstorm-server/windows-lifecycle.test.sh)
- [tests/brainstorm-server/ws-protocol.test.js](tests/brainstorm-server/ws-protocol.test.js)

</details>



This page documents the Node.js test suite for the Brainstorm Visual Companion Server. The tests cover various aspects of the server's functionality, including its core server behavior, authentication mechanisms, lifecycle management, WebSocket protocol implementation, branding, helper script injection, and Windows-specific lifecycle considerations. The primary goal of these tests is to ensure the server's robustness, security, and correct operation across different environments, especially after the transition to a zero-dependency architecture.

Sources:
- [tests/brainstorm-server/package.json:1-10]()
- [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md:1-9]()

## Test Suite Structure

The Brainstorm Server test suite is located in the `tests/brainstorm-server/` directory. It consists of several JavaScript and shell scripts, each focusing on a specific area of the server's functionality. The `package.json` file in this directory defines the `test` script, which orchestrates the execution of all individual test files [tests/brainstorm-server/package.json:4-6]().

```json
{
  "name": "brainstorm-server-tests",
  "version": "1.0.0",
  "scripts": {
    "test": "node ws-protocol.test.js && node helper.test.js && node browser-launcher.test.js && node auth.test.js && node branding.test.js && node server.test.js && node lifecycle.test.js && bash start-server.test.sh && bash stop-server.test.sh"
  },
  "dependencies": {
    "ws": "^8.21.0"
  }
}
```

The `ws` npm package is listed as a dependency [tests/brainstorm-server/package.json:7-9]() and is used as a test client for WebSocket communication in integration tests. It is a test-only dependency and not shipped to end-users [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md:117-118]().

Sources:
- [tests/brainstorm-server/package.json:1-10]()
- [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md:117-118]()

### Test Execution Flow

The `npm test` command executes the following sequence of tests:

1.  `ws-protocol.test.js`: Unit tests for the WebSocket protocol [tests/brainstorm-server/package.json:5]().
2.  `helper.test.js`: Tests related to the `helper.js` injection [tests/brainstorm-server/package.json:5]().
3.  `browser-launcher.test.js`: Tests for the browser launcher logic [tests/brainstorm-server/package.json:5]().
4.  `auth.test.js`: Security tests for authentication [tests/brainstorm-server/package.json:5]().
5.  `branding.test.js`: Tests for branding elements [tests/brainstorm-server/package.json:5]().
6.  `server.test.js`: Comprehensive integration tests for the server [tests/brainstorm-server/package.json:5]().
7.  `lifecycle.test.js`: Tests for server idle timeout and shutdown [tests/brainstorm-server/package.json:5]().
8.  `start-server.test.sh`: Shell-only tests for `start-server.sh` [tests/brainstorm-server/package.json:5]().
9.  `stop-server.test.sh`: Shell-only tests for `stop-server.sh` [tests/brainstorm-server/package.json:5]().
10. `windows-lifecycle.test.sh`: Windows-specific lifecycle tests [tests/brainstorm-server/windows-lifecycle.test.sh:1-16]().

Sources:
- [tests/brainstorm-server/package.json:5-6]()
- [tests/brainstorm-server/windows-lifecycle.test.sh:1-16]()

## Core Server Integration Tests (`server.test.js`)

The `server.test.js` file contains integration tests that validate the full behavior of the Brainstorm server, including HTTP serving, WebSocket communication, file watching, and the overall brainstorming workflow.

### Setup and Teardown

Each test run involves:
*   **Cleanup**: Removing temporary directories to ensure a clean state for each test run.
*   **Server Startup**: Spawning a new Node.js process running `skills/brainstorming/scripts/server.cjs` with specific environment variables for `BRAINSTORM_PORT`, `BRAINSTORM_DIR`, and `BRAINSTORM_TOKEN` [tests/brainstorm-server/auth.test.js:76-80]().
*   **Waiting for Server**: Monitoring the server's stdout for the `server-started` JSON message, indicating that the server is ready.
*   **Fixed Port Assertion**: Verifying that the server starts on the expected test port as required, ensuring that fixed-port tests do not fall back to random ports [tests/brainstorm-server/auth.test.js:116-124]().

### Key Test Areas

#### Server Startup
*   **`server-started` JSON Output**: Verifies that the server outputs a `server-started` JSON object to stdout upon successful startup, containing `type`, `port`, `url`, and `screen_dir`.
*   **`server-info` File**: Checks that the server writes the same `server-started` JSON information to a `server-info` file within the `state/` directory, which is crucial for agents to discover connection details when the server runs in the background.

#### HTTP Serving
*   **Waiting Page**: Asserts that the server serves a waiting page when no HTML screens are present in the content directory.
*   **`helper.js` Injection**: Confirms that helper scripts are injected into the served HTML, providing client-side WebSocket functionality.
*   **Content-Type Header**: Verifies that HTML responses have appropriate MIME headers.
*   **Static File Serving**: Validates that static files are served correctly from the content directory.

#### WebSocket Communication & File Watching
*   **Connection and Reload**: Tests that a WebSocket client can connect and receive `reload` messages when content files are updated.
*   **Event Logging**: Verifies that events sent from the WebSocket client are processed correctly.
*   **`screen-added` / `screen-updated` Events**: Checks that creating or modifying HTML files triggers appropriate events in stdout and `reload` messages to WebSocket clients.

#### Browser Launcher
*   **`browserLauncherForPlatform`**: Tests the `browserLauncherForPlatform` function exported from `skills/brainstorming/scripts/server.cjs`, ensuring it returns the correct command and arguments for opening a URL on different platforms (Windows, WSL, Linux) [tests/brainstorm-server/browser-launcher.test.js:1-4](). It specifically checks that URLs are not routed through `cmd.exe` on Windows/WSL to prevent injection vulnerabilities [tests/brainstorm-server/browser-launcher.test.js:24-51]().
*   **Headless Linux**: Verifies that on Linux without a display, the launcher returns `null`, indicating no browser should be launched [tests/brainstorm-server/browser-launcher.test.js:53-61]().

Sources:
- [tests/brainstorm-server/server.test.js:1-206]()
- [tests/brainstorm-server/browser-launcher.test.js:1-66]()
- [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md:61-62]()

### Diagram: Server Integration Test Flow

```mermaid
graph TD
    "TestEnvironmentSetup"["Test Environment Setup"] --> "spawnServer"["spawn skills/brainstorming/scripts/server.cjs"];
    "spawnServer" --> "SetEnv"["Set BRAINSTORM_PORT, BRAINSTORM_DIR, BRAINSTORM_TOKEN"];
    "SetEnv" --> "waitForServer"["waitForServer"];
    "waitForServer" --> "assertStartedOnExpectedPort"["assertStartedOnExpectedPort"];

    subgraph "HTTP Serving Tests"
        "assertStartedOnExpectedPort" --> "GETRoot"["GET / (no screens)"];
        "GETRoot" --> "WaitingPage"["Waiting Page Served"];
        "assertStartedOnExpectedPort" --> "GETStatic"["GET /files/asset.txt"];
        "GETStatic"["GET /files/asset.txt"] --> "StaticFile"["Static File Served"];
    end

    subgraph "WebSocket & File Watching"
        "assertStartedOnExpectedPort" --> "WSConnect"["WebSocket Connect"];
        "WSConnect" --> "WatchTrigger"["fs.watch trigger"];
        "WatchTrigger" --> "ScreenEvents"["screen-added / screen-updated"];
        "ScreenEvents" --> "BroadcastReload"["Broadcast reload message"];
    end

    subgraph "Browser Launcher Tests"
        "assertStartedOnExpectedPort" --> "BrowserLauncher"["browserLauncherForPlatform"];
        "BrowserLauncher" --> "LauncherWin"["win32/wsl: rundll32.exe"];
        "BrowserLauncher" --> "LauncherLinux"["linux headless: null"];
    end
```
Title: "Brainstorm Server Integration Test Flow"

Sources:
- [tests/brainstorm-server/server.test.js:1-206]()
- [tests/brainstorm-server/browser-launcher.test.js:1-66]()

## Authentication Tests (`auth.test.js`)

The `auth.test.js` file focuses on the security aspects of the Brainstorm server, specifically testing the per-session secret key mechanism [tests/brainstorm-server/auth.test.js:1-13]().

### Authentication Mechanism

*   **Session Key**: A `BRAINSTORM_TOKEN` environment variable defines a fixed session key for testing [tests/brainstorm-server/auth.test.js:26]().
*   **Authentication Methods**: Authentication requires either a valid `?key=<token>` query parameter or a valid session cookie (`brainstorm-key-<port>=<token>`) [tests/brainstorm-server/auth.test.js:10-11]().

### Key Test Scenarios

*   **Startup URL**: Verifies that the `server-started` URL includes the session key [tests/brainstorm-server/auth.test.js:148-151]().
*   **HTTP Access Control**:
    *   Requests to `/` without a key are rejected with a `403` status code [tests/brainstorm-server/auth.test.js:155-158]().
    *   Responses include security headers like `referrer-policy`, `cache-control`, `x-frame-options`, `content-security-policy`, and `cross-origin-resource-policy` [tests/brainstorm-server/auth.test.js:28-34, 166-170]().
    *   Requests with incorrect tokens fail validation [tests/brainstorm-server/auth.test.js:172-178]().
*   **WebSocket Access Control**:
    *   WebSocket connections without a key or with invalid keys are rejected.
    *   Connections with valid query parameters or cookies are accepted.
    *   Origin header validation rejects unauthorized cross-origin requests.

Sources:
- [tests/brainstorm-server/auth.test.js:1-240]()

## Lifecycle Tests (`lifecycle.test.js`)

The `lifecycle.test.js` file verifies the server's lifecycle management, focusing on idle timeouts and shutdown procedures [tests/brainstorm-server/lifecycle.test.js:1-10]().

### Key Lifecycle Features

*   **Idle Timeout Configuration**: Tested via `BRAINSTORM_IDLE_TIMEOUT_MS` environment variable overrides [tests/brainstorm-server/lifecycle.test.js:130-142]().
*   **Idle Shutdown with Open WebSocket**: Ensures that shutdown successfully closes active WebSocket connections so the process exits cleanly rather than hanging [tests/brainstorm-server/lifecycle.test.js:144-167]().
*   **`server-stopped` File**: Written to the `state` directory upon termination [tests/brainstorm-server/lifecycle.test.js:161]().
*   **`start-server.sh` Integration**: Validates command-line wrappers like `--idle-timeout-minutes` [tests/brainstorm-server/lifecycle.test.js:169-175]().

Sources:
- [tests/brainstorm-server/lifecycle.test.js:1-175]()

## WebSocket Protocol Unit Tests (`ws-protocol.test.js`)

The `ws-protocol.test.js` file contains unit tests for the zero-dependency WebSocket protocol implementation inside `skills/brainstorming/scripts/server.cjs` [tests/brainstorm-server/ws-protocol.test.js:1-19]().

### Key Test Areas

*   **Handshake**: Validates `computeAcceptKey(clientKey)` against RFC 6455 specifications [tests/brainstorm-server/ws-protocol.test.js:50-67]().
*   **Frame Encoding (`encodeFrame`)**: Tests small, medium, and large frame encodings, control frames (Close, Pong), and ensures server frames are unmasked [tests/brainstorm-server/ws-protocol.test.js:70-143]().
*   **Frame Decoding (`decodeFrame`)**: Tests parsing of masked client frames, fragments, and invalid/unknown opcodes returning status `1003` [tests/brainstorm-server/ws-protocol.test.js:146-310]().

Sources:
- [tests/brainstorm-server/ws-protocol.test.js:1-310]()

### Diagram: WebSocket Protocol Test Coverage

```mermaid
graph TD
    "ws-protocol.test.js" --> "ServerExports"["skills/brainstorming/scripts/server.cjs exports"];
    "ServerExports" --> "computeAcceptKey"["computeAcceptKey"];
    "computeAcceptKey" --> "HandshakeValidation"["RFC 6455 Handshake Validation"];
    "ServerExports" --> "encodeFrame"["encodeFrame"];
    "encodeFrame" --> "TextFrames"["Small/Medium/Large Text Frames"];
    "encodeFrame" --> "ControlFrames"["Close & Pong Frames"];
    "ServerExports" --> "decodeFrame"["decodeFrame"];
    "decodeFrame" --> "MaskedFrames"["Client Masked Frames"];
    "decodeFrame" --> "Opcodes"["Control & Unknown Opcodes"];
```
Title: "WebSocket Protocol Unit Test Coverage"

Sources:
- [tests/brainstorm-server/ws-protocol.test.js:1-310]()

## Branding and Helper Tests (`branding.test.js`, `helper.test.js`)

*   **Branding Tests**: `branding.test.js` ensures that `SUPERPOWERS_BRANDING_HTML` environment variables are correctly injected into template placeholders without double-escaping.
*   **Helper Tests**: `helper.test.js` validates client-side helper utilities such as `brainstorm.send()`, `brainstorm.onReload()`, and element selection bindings.

Sources:
- [tests/brainstorm-server/branding.test.js:1-74]()
- [tests/brainstorm-server/helper.test.js:1-90]()

## Windows Lifecycle Tests (`windows-lifecycle.test.sh`)

The `windows-lifecycle.test.sh` script tests process supervision, environment variable handling, and startup behavior on Windows-like shells (`msys*`, `cygwin*`, `mingw*`) [tests/brainstorm-server/windows-lifecycle.test.sh:1-17]().

### Key Test Areas

*   **`OWNER_PID` Clearing**: Verifies that process ownership variables are safely cleared on Windows-like environments to avoid invalid handle issues [tests/brainstorm-server/windows-lifecycle.test.sh:131-154]().
*   **Auto-Foreground Detection**: Confirms `skills/brainstorming/scripts/start-server.sh` falls back to foreground mode on Windows [tests/brainstorm-server/windows-lifecycle.test.sh:192-220]().
*   **Dead PID Handling & Shutdown**: Validates server survival past monitoring checks and successful termination via `skills/brainstorming/scripts/stop-server.sh` [tests/brainstorm-server/windows-lifecycle.test.sh:222-380]().

Sources:
- [tests/brainstorm-server/windows-lifecycle.test.sh:1-394]()
- [tests/brainstorm-server/start-server.test.sh:1-115]()

### Diagram: Windows Lifecycle Test Flow

```mermaid
graph TD
    "windows-lifecycle.test.sh" --> "CheckPlatform"{"Platform is Windows?"};
    "CheckPlatform" -- "Yes" --> "Test1"["Test 1: OWNER_PID empty"];
    "CheckPlatform" -- "Yes" --> "Test2"["Test 2: start-server.sh environment"];
    "CheckPlatform" -- "Yes" --> "Test3"["Test 3: Auto-foreground mode"];
    "CheckPlatform" -- "Yes" --> "Test4"["Test 4: 60s lifecycle survival"];
    "CheckPlatform" -- "Yes" --> "Test5"["Test 5: Dead OWNER_PID handling"];
    "CheckPlatform" -- "Yes" --> "Test6"["Test 6: stop-server.sh clean exit"];
    "CheckPlatform" -- "No" --> "Skip"["Skip Windows-specific assertions"];
```
Title: "Brainstorm Server Windows Lifecycle Test Flow"

Sources:
- [tests/brainstorm-server/windows-lifecycle.test.sh:1-394]()
- [tests/brainstorm-server/start-server.test.sh:1-115]()

---

# Page: Testing Tools, Helpers, and Lint

# Testing Tools, Helpers, and Lint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lint-shell.sh](scripts/lint-shell.sh)
- [tests/hermes/conftest.py](tests/hermes/conftest.py)
- [tests/hermes/test_plugin.py](tests/hermes/test_plugin.py)
- [tests/opencode/run-tests.sh](tests/opencode/run-tests.sh)
- [tests/shell-lint/test-lint-shell.sh](tests/shell-lint/test-lint-shell.sh)
- [tests/version-bump/test-bump-version.sh](tests/version-bump/test-bump-version.sh)

</details>



This page provides a technical reference for the testing utilities found in `test-helpers.sh` and the supporting infrastructure for validating AI skills, shell scripts, version bumps, and cross-harness plugin integrations. These tools validate behavior by executing CLI harnesses in headless environments, verifying manifest consistency, linting shell scripts, and executing unit tests across platforms like Claude Code, Codex, Hermes, Pi, OpenCode, and Antigravity.

Sources: [tests/claude-code/test-helpers.sh:1-5](), [tests/claude-code/README.md:1-13]()

## Core Helper Functions (`test-helpers.sh`)

The testing infrastructure relies on a set of Bash helper functions located at [tests/claude-code/test-helpers.sh](). These functions abstract the complexity of invoking the AI model, managing timeouts, and parsing terminal output.

### run_claude
The primary entry point for interacting with the AI during tests. It wraps the `claude` CLI command.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `prompt` | String | The instruction or query sent to Claude. |
| `timeout` | Integer | Maximum seconds to wait (default: 60) [tests/claude-code/test-helpers.sh:8](). |
| `allowed_tools` | String | Comma-separated list of tools Claude is permitted to use [tests/claude-code/test-helpers.sh:9](). |

**Implementation Detail:** The function creates a temporary file using `mktemp` to capture output, executes `claude -p "$prompt"`, and returns the content of the output file [tests/claude-code/test-helpers.sh:10-16](). It runs Claude in headless mode with a timeout; if the command times out or fails, it outputs the captured text to `stderr` and returns the exit code [tests/claude-code/test-helpers.sh:18-28]().

Sources: [tests/claude-code/test-helpers.sh:6-29]()

### Assertion Functions
These functions validate strings returned by `run_claude`. Matching is case-insensitive to account for model variations in capitalization [tests/claude-code/test-helpers.sh:33-35]().

*   **`assert_contains`**: Verifies that a specific regex pattern exists in the output [tests/claude-code/test-helpers.sh:35-49]().
*   **`assert_not_contains`**: Verifies that a pattern is absent, useful for checking negative constraints [tests/claude-code/test-helpers.sh:54-68]().
*   **`assert_count`**: Counts occurrences of a pattern and compares against an expected integer [tests/claude-code/test-helpers.sh:71-91]().
*   **`assert_order`**: Ensures that `pattern_a` appears chronologically before `pattern_b` in the text. This is used in `test-subagent-driven-development.sh` to verify that "Spec compliance" is discussed before "code quality" [tests/claude-code/test-helpers.sh:94-129](), [tests/claude-code/test-subagent-driven-development.sh:42-50]().

Sources: [tests/claude-code/test-helpers.sh:33-129](), [tests/claude-code/test-subagent-driven-development.sh:42-50]()

### Project Lifecycle Helpers
Used primarily in integration tests to simulate real-world development environments.

*   **`create_test_project`**: Generates a unique temporary directory using `mktemp -d` [tests/claude-code/test-helpers.sh:131-136]().
*   **`cleanup_test_project`**: Recursively removes the temporary project directory [tests/claude-code/test-helpers.sh:139-145]().
*   **`create_test_plan`**: Generates a standard implementation plan inside `docs/superpowers/plans/` to test plan-following behavior [tests/claude-code/test-helpers.sh:147-198]().

Sources: [tests/claude-code/test-helpers.sh:131-198]()

## Shell Script Linting and Test Suite

The repository includes a dedicated linter (`scripts/lint-shell.sh`) and meta-test suite (`tests/shell-lint/test-lint-shell.sh`) to ensure cross-platform compatibility and code quality.

*   **`scripts/lint-shell.sh`**: A wrapper around `shellcheck` and `shfmt`. It automatically identifies shell files by extension (`.sh`) or shebang matching `bash`, `dash`, `ksh`, or `sh` [scripts/lint-shell.sh:26-40](). It supports `--all` to check the full tracked baseline, `--format` to apply formatting via `shfmt` with indent settings (`-i 2 -ci -bn`), and `--strict` to enable extended ShellCheck rules such as `check-extra-masked-returns`, `check-set-e-suppressed`, and `quote-safe-variables` [scripts/lint-shell.sh:6-10](), [scripts/lint-shell.sh:197-208]().
*   **`tests/shell-lint/test-lint-shell.sh`**: A meta-test suite that verifies the linter itself. It uses stub tools in a temporary PATH to ensure the linter correctly identifies changed files, enforces warning-level baselines, follows external sources, and ignores non-shell files like Markdown [tests/shell-lint/test-lint-shell.sh:62-156]().

Sources: [scripts/lint-shell.sh:1-211](), [tests/shell-lint/test-lint-shell.sh:1-179]()

## Version-Bump Tests

The versioning automation is tested via `tests/version-bump/test-bump-version.sh`, which exercises manifest synchronization and boundary auditing [tests/version-bump/test-bump-version.sh:1-89]().

*   **Fixture Creation (`make_fixture`)**: Generates a mock repository layout containing `package.json`, `.hermes-plugin/plugin.yaml`, and `.version-bump.json` mapping files [tests/version-bump/test-bump-version.sh:19-41]().
*   **Dry-Run and Check Modes**: Validates that `bump-version.sh --check` and `--audit` correctly verify manifest versions and detect undeclared version pins in files like `INSTALL.md` [tests/version-bump/test-bump-version.sh:46-47](), [tests/version-bump/test-bump-version.sh:76-87]().
*   **Validation Failures**: Ensures that non-string YAML versions (e.g., numeric versions) cause the script to abort cleanly without partially modifying manifests [tests/version-bump/test-bump-version.sh:61-74]().

Sources: [tests/version-bump/test-bump-version.sh:1-89]()

## Per-Harness Test Runners

The Superpowers project includes specific test suites and validation scripts for various AI harnesses.

### Hermes
Hermes integration is tested via pytest in [tests/hermes/test_plugin.py]() using a mock context fixture defined in [tests/hermes/conftest.py]().
*   **Registration Tests**: Verifies that `plugin.register()` attaches the `pre_llm_call` hook and registers every stock skill as a `pathlib.Path` pointing to a valid `SKILL.md` [tests/hermes/test_plugin.py:41-71]().
*   **Bootstrap Injection**: Confirms that first-turn interactions inject the `using-superpowers` bootstrap message wrapped in `<EXTREMELY_IMPORTANT>` tags, returning `None` on subsequent turns or subagent platforms [tests/hermes/test_plugin.py:73-97]().
*   **Skill Catalogue Descriptions**: Asserts that every registered skill includes a description extracted from its frontmatter so the model can select it [tests/hermes/test_plugin.py:164-178]().

### OpenCode
OpenCode integration features a test suite coordinated by [tests/opencode/run-tests.sh](). It supports flags like `--integration`, `--verbose`, and `--test` [tests/opencode/run-tests.sh:22-44]() to run unit and integration tests covering plugin loading, bootstrap caching, session classification, V2 hook registration, skill paths, and priority resolution [tests/opencode/run-tests.sh:45-53]().

### Pi, Codex, Devin, Kimi, and Antigravity
*   **Pi (Earendil)**: Tested by `test-pi-extension.mjs`, verifying lifecycle hooks (`session_start`, `session_compact`, `context`), resource discovery contributing the skills directory, and bootstrap injection [tests/pi/test-pi-extension.mjs:45-119]().
*   **Codex**: Tested by `test-marketplace-manifest.sh`, verifying `marketplace.json` structure, plugin source paths, and hook suppressions [tests/codex/test-marketplace-manifest.sh:1-76]().
*   **Antigravity (agy)**: Validated by `test-antigravity-tools.sh`, confirming mapping file existence, core tool documentation, and task artifact tracking [tests/antigravity/test-antigravity-tools.sh:1-44]().

Sources: [tests/hermes/test_plugin.py:1-178](), [tests/hermes/conftest.py:1-32](), [tests/opencode/run-tests.sh:1-171](), [tests/pi/test-pi-extension.mjs:1-137](), [tests/codex/test-marketplace-manifest.sh:1-76](), [tests/antigravity/test-antigravity-tools.sh:1-44]()

## Data Flow and Architecture

The following diagram illustrates how a test script uses the helper library to communicate with the Claude CLI and the local filesystem.

### Test Execution Flow
```mermaid
sequenceDiagram
    participant TS as "TestScript"
    participant TH as "testHelpers"
    participant CC as "ClaudeCodeCLI"
    participant FS as "LocalFilesystem"

    TS->>TH: "run_claude('What is SDD?', timeout=90)"
    TH->>CC: "claude -p '...' "
    CC->>FS: "Read SKILL.md"
    CC-->>TH: "Return stdout/stderr"
    TH-->>TS: "Return captured output string"
    
    TS->>TH: "assert_contains(output, 'self-review')"
    TH-->>TS: "[PASS] or [FAIL]"
```
Sources: [tests/claude-code/test-helpers.sh:1-203](), [tests/claude-code/test-subagent-driven-development.sh:23-35]()

## Natural Language to Code Entity Mappings

The following two diagrams bridge conceptual test requirements and repository linting/versioning rules to their respective code entities.

### Conceptual Mapping Part 1: AI Prompt & Harness Testing
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Run Claude CLI"]
        B["Verify Content"]
        C["Check Execution Order"]
        D["Mock Project"]
        G["Pi Extension Bootstrap"]
        H["Antigravity Tool Mapping"]
        I["Codex Marketplace Manifest"]
        J["Hermes Plugin Registration"]
    end

    subgraph "Code Entity Space"
        A_code["run_claude() in test-helpers.sh"]
        B_code["assert_contains() in test-helpers.sh"]
        C_code["assert_order() in test-helpers.sh"]
        D_code["create_test_project() in test-helpers.sh"]
        G_code["test-pi-extension.mjs"]
        H_code["test-antigravity-tools.sh"]
        I_code["test-marketplace-manifest.sh"]
        J_code["test_plugin.py in tests/hermes"]
    end

    A --> A_code
    B --> B_code
    C --> C_code
    D --> D_code
    G --> G_code
    H --> H_code
    I --> I_code
    J --> J_code
```
Sources: [tests/claude-code/test-helpers.sh:6-123](), [tests/pi/test-pi-extension.mjs:1-137](), [tests/antigravity/test-antigravity-tools.sh:1-44](), [tests/codex/test-marketplace-manifest.sh:1-76](), [tests/hermes/test_plugin.py:1-71]()

### Conceptual Mapping Part 2: Infrastructure, Linting, and Versioning
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        K["Shell Script Linting"]
        L["Linter Meta-Tests"]
        M["Version Manifest Synchronization"]
        N["OpenCode Test Runner"]
    end

    subgraph "Code Entity Space"
        K_code["lint-shell.sh"]
        L_code["test-lint-shell.sh"]
        M_code["test-bump-version.sh"]
        N_code["run-tests.sh in tests/opencode"]
    end

    K --> K_code
    L --> L_code
    M --> M_code
    N --> N_code
```
Sources: [scripts/lint-shell.sh:1-211](), [tests/shell-lint/test-lint-shell.sh:1-179](), [tests/version-bump/test-bump-version.sh:1-89](), [tests/opencode/run-tests.sh:1-171]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)

</details>



This section provides low-level technical documentation for the Superpowers plugin infrastructure. It covers file system layout, configuration file formats, integration mechanisms, and version history. This material is intended for plugin developers, contributors implementing platform integrations, and users troubleshooting installation issues.

For information about the skills content and workflows, see [Core Concepts](#3). For platform-specific integration details, see [Platform-Specific Features](#5). For testing infrastructure, see [Testing Infrastructure](#9).

---

## Purpose and Scope

The Technical Reference documents the mechanical implementation of the Superpowers plugin system. This includes:

- **Directory structure** and file organization ([Directory Structure](#10.1))
- **Configuration file formats** for plugin metadata, hooks, and commands ([Configuration Files](#10.2))
- **Hook execution system** for session initialization ([Hooks System](#10.3))
- **Porting to a new harness** guide ([Porting to a New Harness](#10.4))
- **Environment variables** used across platforms ([Environment Variables](#10.5))
- **Maintainer scripts** for versioning and packaging ([Maintainer Scripts](#10.6))
- **Release history** and release notes ([Release History](#10.7))
- **Design specifications and plans archive** ([Design Specs and Plans Archive](#10.8))

This page serves as a navigational overview. Individual subsections provide detailed specifications for each component.

Sources: [.claude-plugin/plugin.json:1-20]()

---

## Repository Architecture

The Superpowers system is designed as a multi-platform plugin that bridges a single skills library across various AI environments. It utilizes a shared `skills/` directory and platform-specific entry points, such as `.claude-plugin/plugin.json` and `hooks/hooks.json` [.claude-plugin/plugin.json:1-20]().

### Diagram: File System Layout and Technical Components

```mermaid
graph TB
    subgraph "Plugin_Repository [obra/superpowers]"
        ClaudePluginJson[".claude-plugin/plugin.json"]
        HooksJson["hooks/hooks.json"]
        RunHook["hooks/run-hook.cmd"]
        SessionStart["hooks/session-start"]
    end
    
    subgraph "Platform_Entry_Points"
        ClaudeCode["Claude Code"]
    end
    
    ClaudePluginJson -->|"Metadata_For"| ClaudeCode
    HooksJson -->|"Registered_With"| ClaudeCode
    RunHook -->|"Executes"| SessionStart
    SessionStart -->|"Injects"| MetaSkill["skills/using-superpowers/SKILL.md"]
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-52]()

---

## Configuration File Relationships

The plugin uses multiple configuration files that interact to provide cross-platform functionality. These configuration manifests coordinate session initialization and hook dispatching.

### Diagram: Configuration Loading and Integration Flow

```mermaid
sequenceDiagram
    participant Platform as "AI Platform"
    participant Manifest as ".claude-plugin/plugin.json"
    participant Hooks as "hooks/hooks.json"
    participant Polyglot as "hooks/run-hook.cmd"
    participant Script as "hooks/session-start"
    
    Platform->>Manifest: Load plugin metadata and entry points
    Manifest-->>Platform: name, version, type, description
    
    Platform->>Hooks: Read SessionStart definition
    Platform->>Polyglot: Execute via shell
    Polyglot->>Script: Dispatch to session-start
    Script-->>Platform: Inject Instruction-Priority & Meta-Skill
    
    Platform->>Platform: Ready with Superpowers v7.0.2
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-52]()

---

## Key Directories and Their Purposes

The repository layout organizes platform-specific integrations and shared skill logic.

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `.claude-plugin/` | Claude Code plugin metadata and marketplace info | `plugin.json`, `marketplace.json` |
| `.superpowers/sdd/` | SDD plan-scoped scratch files | `<plan-basename>/ledger` |
| `.pi/extensions/` | Pi harness extensions | `superpowers.ts` |
| `hooks/` | Session lifecycle hooks and cross-platform wrappers | `hooks.json`, `run-hook.cmd`, `session-start` |
| `skills/` | The core library of AI workflows and task templates | `using-superpowers/`, `brainstorming/` |
| `tests/` | Test suites for skills and infrastructure | `run-skill-tests.sh`, `test-helpers.sh` |
| `scripts/` | Maintenance and packaging utilities | `bump-version.sh`, `lint-shell.sh` |
| `docs/superpowers/specs/` | Archived design specifications and plans | `sdd-design-spec.md`, `visual-companion-plan.md` |

For a full breakdown of the repository layout, see [Directory Structure](#10.1).

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-52]()

---

## Plugin Metadata and Versioning

Root plugin manifests like `.claude-plugin/plugin.json` define core package parameters, author metadata, and repository links [.claude-plugin/plugin.json:1-20](). Superpowers follows semantic versioning (currently at `7.0.2`), with helper scripts managing synchronized updates across harness manifests [.claude-plugin/plugin.json:4-4]().

```json
{
  "name": "superpowers",
  "version": "7.0.2",
  "description": "Core skills library for Claude Code: TDD, debugging, collaboration patterns, and proven techniques"
}
```

For details on configuration schemas, see [Configuration Files](#10.2). For the full evolution of the project, see [Release History](#10.7).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## Hooks and Session Lifecycle

The `SessionStart` hook serves as the primary entry point for context injection across supported harnesses. Recent releases have optimized hook execution to avoid unnecessary child process spawning on Git Bash and ensure compatibility with PowerShell on Windows [RELEASE-NOTES.md:18-23]().

- **Triggering:** Fires on startup, clear, or compact to inject the `using-superpowers` bootstrap [RELEASE-NOTES.md:18-23]().
- **Polyglot Wrapper:** `run-hook.cmd` acts as a cross-platform bridge, finding interpreters on Windows or executing directly on Unix [RELEASE-NOTES.md:18-23]().
- **Harness Support:** Multi-platform entry points handle initialization across Claude Code, OpenCode, Pi, and other supported harnesses [RELEASE-NOTES.md:24-42]().

For a deep dive into the hook lifecycle, see [Hooks System](#10.3).

Sources: [RELEASE-NOTES.md:18-52]()

---

## Environment Variables

The plugin relies on environment variables for path resolution, server configuration, and platform integration across harnesses. 

For a complete reference on variables such as `SUPERPOWERS_SKILLS_ROOT`, `CLAUDE_PLUGIN_ROOT`, and brainstorming configuration options, see [Environment Variables](#10.5).

Sources: [RELEASE-NOTES.md:1-52]()

---

## Release History Overview

The project has evolved through continuous architectural improvements, expanding multi-platform support across OpenCode, Pi, and other environments while refining core workflows like plan-scoped SDD workspaces, brainstorming prompts, and lean implementation plans.

For the comprehensive log of changes, see [Release History](#10.7).

Sources: [RELEASE-NOTES.md:1-52]()

---

# Page: Directory Structure

# Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page documents the layout of the `obra/superpowers` repository and describes the purpose of each directory. It covers platform integration files, the skills library, development tools, scripts, and runtime assets.

---

## Top-Level Layout

The root of the repository is organized around platform-specific plugin directories (prefixed with `.`), the core skills library, and runtime or development support folders. The repository uses a multi-platform architecture where a single set of skills is exposed to various AI agents through platform-specific manifests and hooks.

**Top-level directory structure**

```mermaid
graph TD
    root["superpowers/ (repo root)"]

    root --> skills["skills/"]
    root --> hooks["hooks/"]
    root --> tests["tests/"]
    root --> scripts["scripts/"]
    root --> docs["docs/"]
    root --> assets["assets/"]
    root --> claude_plugin[".claude-plugin/"]
    root --> gemini_plugin[".gemini/"]
    root --> opencode_plugin[".opencode/"]
    root --> hermes_plugin[".hermes-plugin/"]
    root --> devin_plugin[".devin-plugin/"]
    root --> gitignore[".gitignore"]
    root --> readme["README.md"]
```

Sources: [README.md:1-235](), [.gitignore:1-19]()

---

## Core Skills Library

The `skills/` directory is the heart of the Superpowers system. It contains the modular units of AI guidance that define the development methodology.

### `skills/`

Each subdirectory within `skills/` represents a specific capability (e.g., `brainstorming`, `subagent-driven-development`). Every skill directory contains a `SKILL.md` file which acts as the entry point for the AI agent.

**Skill Definition Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Logic["Development Workflow"]
        Meta["Skill Metadata"]
        Protocol["1% Rule Enforcement"]
        VisualCompanion["Visual Brainstorming Companion"]
    end

    subgraph "Code Entity Space"
        SkillDir["skills/<skill-name>/"]
        SkillFile["SKILL.md"]
        MetaSkill["skills/using-superpowers/SKILL.md"]
        ClaudeManifest[".claude-plugin/plugin.json"]
        VisualCompanionDoc["skills/brainstorming/visual-companion.md"]
        
        SkillDir --> SkillFile
        SkillDir -- "referenced by" --> ClaudeManifest
        SkillDir -- "implements" --> MetaSkill
        SkillDir -- "details" --> VisualCompanionDoc
    end

    Logic -.-> SkillFile
    Meta -.-> SkillFile
    Protocol -.-> MetaSkill
    VisualCompanion -.-> VisualCompanionDoc
```

*   **`SKILL.md`**: Contains instructions for the AI agent to execute specific workflows like `brainstorming` or `writing-plans` [README.md:36-46]().
*   **Skill Discovery**: Platforms like Claude Code use plugin manifests to define plugin identity and version.
*   **Meta-Skills**: The `using-superpowers` skill acts as the root of the hierarchy, enforcing core rules and providing basic workflow instructions.
*   **`skills/brainstorming/visual-companion.md`**: Documents the usage and integration of the browser-based visual brainstorming companion, including how to start the server and interact with it [skills/brainstorming/visual-companion.md:1-119]().

Sources: [README.md:36-46](), [skills/brainstorming/visual-companion.md:1-119]()

---

## Platform Integration Directories

Superpowers integrates with a wide array of AI harnesses (Claude Code, Gemini CLI, Devin, Hermes, OpenCode, etc.) using specific configuration files located in hidden directories.

**Platform Entry Point Mapping**

```mermaid
graph LR
    subgraph "Platform Entry Points"
        CC[".claude-plugin/"]
        GC[".gemini/"]
        OC[".opencode/"]
        HA[".hermes-plugin/"]
        DA[".devin-plugin/"]
    end

    subgraph "Code Entities"
        CC_Marketplace[".claude-plugin/marketplace.json"]
        GC_Extension[".gemini/gemini-extension.json"]
        OC_Install[".opencode/INSTALL.md"]
        HA_Manifest[".hermes-plugin/plugin.yaml"]
        DA_PluginJson[".devin-plugin/plugin.json"]
    end

    CC --> CC_Marketplace
    GC --> GC_Extension
    OC --> OC_Install
    HA --> HA_Manifest
    DA --> DA_PluginJson
```

### `.claude-plugin/`
Contains configuration for the Claude Code marketplace. The manifests define the plugin name, version, and source location.

### `.gemini/`
Contains `gemini-extension.json` and `GEMINI.md` for Gemini CLI integration. It handles tool mapping for Gemini-specific equivalents [README.md:160-173]().

### `.opencode/`
Contains `INSTALL.md` used for one-line plugin installation via `opencode.json` [README.md:224-235]().

### `.hermes-plugin/`
Contains the `plugin.yaml` manifest and native loader configuration for the Hermes Agent.

### `.devin-plugin/`
Supports the `devin plugins install` workflow, ensuring skills auto-trigger at session start [README.md:132-145]().

Sources: [README.md:132-235]()

---

## Supporting Directories and Maintainer Tools

### `scripts/`
Contains utility scripts for project maintenance and server operations:
*   **`bump-version.sh`**: Handles multi-harness version bumping across various manifests.
*   **`lint-shell.sh`**: Performs linting on repository shell scripts to ensure cross-platform compatibility.
*   **`start-server.sh`**: Manages the lifecycle of the visual companion server, including starting it in foreground or background modes depending on the harness [skills/brainstorming/visual-companion.md:35-102]().

Sources: [skills/brainstorming/visual-companion.md:35-102]()

### `hooks/`
Contains session-start logic and event hooks. For Windows users, hooks are dispatched via Git Bash to avoid PowerShell or `cmd.exe` parsing errors.

Sources: [README.md:1-235]()

### `tests/`
Contains the test suite for validating skills and platform integrations, including test harness runners and helper scripts.

Sources: [README.md:1-235]()

### `docs/`
This directory contains additional documentation, such as `README.kimi.md` for Kimi Code and `README.opencode.md` for OpenCode, providing detailed installation and usage instructions specific to those platforms [README.md:224-235]().

Sources: [README.md:224-235]()

### `assets/`
Contains static assets, templates, and UI components used across documentation and runtime servers (such as visual companion templates and branding elements).

Sources: [README.md:1-235]()

### `.gitignore`
Specifies intentionally untracked files to ignore, such as `.worktrees/`, `.superpowers/`, and `evals/` [.gitignore:1-19](). The `.superpowers/` directory is used for persisting mockups and session state for the visual companion [skills/brainstorming/visual-companion.md:35-59]().

Sources: [.gitignore:1-19](), [skills/brainstorming/visual-companion.md:35-59]()

---

## Summary of Directory Roles

| Directory/File | Role | Key Files |
|---|---|---|
| `skills/` | The core library of AI development workflows. | `SKILL.md`, `visual-companion.md` |
| `.claude-plugin/` | Claude Code marketplace and plugin configuration. | `plugin.json`, `marketplace.json` |
| `.gemini/` | Gemini CLI extension configuration. | `gemini-extension.json` |
| `.opencode/` | OpenCode specific installation and configuration. | `INSTALL.md` |
| `.devin-plugin/` | Devin CLI plugin configuration. | `plugin.json` |
| `.hermes-plugin/` | Hermes Agent plugin configuration. | `plugin.yaml` |
| `hooks/` | Scripts for session initialization and lifecycle management. | Session start hook scripts |
| `scripts/` | Maintainer scripts for versioning, linting, and server management. | `bump-version.sh`, `start-server.sh` |
| `tests/` | Automated validation of skills and integrations. | Integration and unit tests |
| `docs/` | Supplementary documentation for specific platforms. | `README.kimi.md`, `README.opencode.md` |
| `assets/` | Static media, templates, and UI assets. | Templates and branding resources |
| `.gitignore` | Specifies files and directories to be ignored by Git. | `.gitignore` |

Sources: [README.md:1-235](), [skills/brainstorming/visual-companion.md:35-102](), [.gitignore:1-19]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [gemini-extension.json](gemini-extension.json)
- [package.json](package.json)
- [tests/codex/test-marketplace-manifest.sh](tests/codex/test-marketplace-manifest.sh)

</details>



This page documents the static configuration files that define how the superpowers plugin integrates with each supported AI coding platform. It covers manifest files, marketplace registration, hook wiring, and platform-specific extension definitions for Claude Code, Codex, Cursor, OpenCode, Gemini CLI, and other harnesses.

For the runtime hook execution logic triggered by these configurations, see [10.3 Hooks System](). For the directory layout that these files live in, see [10.1 Directory Structure]().

---

## File Map

The following diagram bridges the Natural Language Space (AI Platforms) to the Code Entity Space (Configuration Files) mapping platform entry points to their respective configuration assets.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    CC["Claude Code"]
    CUR["Cursor"]
    OC["OpenCode"]
    GEM["Gemini CLI"]
    CDX["Codex"]
    PI["Pi"]
  end

  subgraph "CodeEntitySpace"
    MPJ[".claude-plugin/marketplace.json"]
    AMPJ[".agents/plugins/marketplace.json"]
    PKGJSON["package.json"]
    GEX["gemini-extension.json"]
    TESTSH["test-marketplace-manifest.sh"]
  end

  CC --> MPJ
  CUR --> PKGJSON
  CDX --> AMPJ
  CDX --> TESTSH
  GEM --> GEX
  OC --> PKGJSON
  PI --> PKGJSON
```

Sources: [.claude-plugin/marketplace.json:1-20](), [.agents/plugins/marketplace.json:1-20](), [package.json:1-23](), [gemini-extension.json:1-6](), [tests/codex/test-marketplace-manifest.sh:1-76]()

---

## `.claude-plugin/marketplace.json`

This file serves as the development marketplace manifest for Claude Code. It defines the plugin's metadata for discovery within the agentic environment.

| Field | Value | Purpose |
|---|---|---|
| `name` | `"superpowers-dev"` | Marketplace identifier [[.claude-plugin/marketplace.json:2]()] |
| `plugins[0].name` | `"superpowers"` | The specific plugin name within the marketplace [[.claude-plugin/marketplace.json:10]()] |
| `plugins[0].version` | `"7.0.2"` | Current semantic version of the plugin [[.claude-plugin/marketplace.json:12]()] |
| `plugins[0].source` | `"./"` | Points to the local directory as the plugin source [[.claude-plugin/marketplace.json:13]()] |

Sources: [.claude-plugin/marketplace.json:1-20]()

---

## `.agents/plugins/marketplace.json`

The agents marketplace manifest defines plugin distribution rules for Codex and related agentic harnesses, specifying installation policies, authentication requirements, and source URLs.

| Field | Value | Purpose |
|---|---|---|
| `name` | `"superpowers-dev"` | Marketplace identifier [[.agents/plugins/marketplace.json:2]()] |
| `interface.displayName` | `"Superpowers Dev"` | UI display name [[.agents/plugins/marketplace.json:3-5]()] |
| `plugins[0].source.url` | `"./"` | Local directory source URL [[.agents/plugins/marketplace.json:9-12]()] |
| `plugins[0].policy` | `{"installation": "AVAILABLE", "authentication": "ON_INSTALL"}` | Installation and auth policy [[.agents/plugins/marketplace.json:13-16]()] |

Sources: [.agents/plugins/marketplace.json:1-20](), [tests/codex/test-marketplace-manifest.sh:1-76]()

---

## `package.json`

The `package.json` file serves multiple purposes, primarily for Node.js-based environments like Pi and OpenCode. It defines the project's metadata, dependencies, and entry points.

| Field | Value | Purpose |
|---|---|---|
| `name` | `"superpowers"` | Package name [[package.json:2]()] |
| `version` | `"7.0.2"` | Current semantic version [[package.json:3]()] |
| `type` | `"module"` | Specifies the module system as ES modules [[package.json:5]()] |
| `main` | `".opencode/plugins/superpowers.js"` | The main entry point for Node.js applications, specifically for OpenCode [[package.json:6]()] |
| `pi.extensions` | `["./.pi/extensions/superpowers.ts"]` | Specifies the TypeScript extension for Pi [[package.json:16-18]()] |
| `pi.skills` | `["./skills"]` | Specifies the skills directory for Pi [[package.json:19-21]()] |

Sources: [package.json:1-23]()

---

## `gemini-extension.json`

Gemini CLI integration relies on an extension manifest that points to a context file used for bootstrapping the session.

| Field | Value | Purpose |
|---|---|---|
| `name` | `"superpowers"` | Extension name [[gemini-extension.json:2]()] |
| `version` | `"7.0.2"` | Extension version [[gemini-extension.json:4]()] |
| `contextFileName` | `"GEMINI.md"` | The file Gemini CLI reads for session context [[gemini-extension.json:5]()] |

Sources: [gemini-extension.json:1-6]()

---

## Codex Manifest Validation and Hook Suppression

Codex auto-discovers plugin hooks unless explicitly suppressed. The test script `tests/codex/test-marketplace-manifest.sh` validates that marketplace manifests and plugin manifests properly configure hooks and policies.

**Note on Hooks Suppression:** Codex automatically looks for `hooks/hooks.json` if the `hooks` field is absent or null [tests/codex/test-marketplace-manifest.sh:55-64](). Because the Claude Code `SessionStart` hook is incompatible with Codex's internal lifecycle, the plugin manifest explicitly defines an empty object `{}` for `hooks` to prevent the fallback [tests/codex/test-marketplace-manifest.sh:65-73]().

Sources: [tests/codex/test-marketplace-manifest.sh:1-76]()

---

## Configuration Logic Flow

The following diagram maps how different platforms consume these configuration files to reach execution layers and skill resolution.

```mermaid
graph TD
  subgraph "CodeEntitySpace"
    MPJ[".claude-plugin/marketplace.json"]
    AMPJ[".agents/plugins/marketplace.json"]
    GEX["gemini-extension.json"]
    PKGJSON["package.json"]
  end

  subgraph "ExecutionLayer"
    SKILLS["/skills/*.md"]
    GEM_MD["GEMINI.md"]
  end

  subgraph "NaturalLanguageSpace"
    CLAUDE["Claude Code"]
    GEMINI["Gemini CLI"]
    CODEX["Codex Agent"]
    PI["Pi"]
  end

  MPJ --> CLAUDE
  AMPJ --> CODEX
  GEX --> GEM_MD
  GEM_MD --> GEMINI
  PKGJSON --> PI
  
  AMPJ --> SKILLS
  PKGJSON --> SKILLS
```

Sources: [.claude-plugin/marketplace.json:1-20](), [.agents/plugins/marketplace.json:1-20](), [gemini-extension.json:1-6](), [package.json:1-23]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [docs/porting-to-a-new-harness.md](docs/porting-to-a-new-harness.md)
- [docs/windows/polyglot-hooks.md](docs/windows/polyglot-hooks.md)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/run-hook.cmd](hooks/run-hook.cmd)
- [tests/hooks/test-run-hook-cmd-windows.sh](tests/hooks/test-run-hook-cmd-windows.sh)
- [tests/hooks/test-session-start.sh](tests/hooks/test-session-start.sh)

</details>



This page documents the hooks system implemented in Superpowers: the `hooks/hooks.json` configuration files [hooks/hooks.json:1-18](), the `hooks/run-hook.cmd` polyglot wrapper [hooks/run-hook.cmd:1-48](), the `hooks/session-start` script [hooks/session-start:1-85](), `.gitattributes` line ending management [.gitattributes:1-18](), and the platform-specific JSON output logic. This system handles the automated context injection of the `using-superpowers` meta-skill at session initialization across supported platforms.

---

## Overview

The Superpowers plugin hook system allows an AI harness to inject context into an active session at specific lifecycle events (such as startup, clear, or compact) [hooks/hooks.json:3-5](). Superpowers uses this hook mechanism to inject the full `using-superpowers` meta-skill into the model's context window immediately when a session starts.

The execution lifecycle transitions from harness event dispatch through the configuration matcher, down into the polyglot wrapper script and concrete bash implementation.

```mermaid
graph TD
    PlatformLayer["ClaudeCodeSessionStartEvent"] -->|Trigger Matcher| ConfigLayer["hooks/hooks.json"]
    ConfigLayer -->|Command Dispatch| WrapperLayer["hooks/run-hook.cmd"]
    WrapperLayer -->|Windows CMD| WindowsBash["C_Program_Files_Git_bin_bash_exe"]
    WrapperLayer -->|Unix Shell| UnixExec["exec_bash_session_start"]
    WindowsBash --> ScriptLayer["hooks/session-start"]
    UnixExec --> ScriptLayer
    ScriptLayer --> OutputLayer["JSON_Context_Output"]
    OutputLayer --> PlatformLayer
```
Sources: [hooks/hooks.json:1-18](), [hooks/run-hook.cmd:1-79](), [docs/windows/polyglot-hooks.md:1-62]()

---

## Hook Configuration

Superpowers registers its session-start hook via configuration manifests that declare the trigger conditions, execution commands, and fallback shells.

### Claude Code: hooks.json
The file `hooks/hooks.json` registers a single `SessionStart` hook rule [hooks/hooks.json:1-18]():

| Field | Value | Description |
|---|---|---|
| `matcher` | `"startup\|clear\|compact"` | Regex matched against session trigger types [hooks/hooks.json:5](). |
| `type` | `"command"` | Execution mode for the hook [hooks/hooks.json:8](). |
| `command` | `"\"${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd\" session-start"` | The command string executed by the harness [hooks/hooks.json:9](). |
| `shell` | `"bash"` | Forces dispatch via Git Bash on Windows, or produces an actionable error if Git Bash is absent [hooks/hooks.json:11](). |
| `async` | `false` | Hook runs synchronously to ensure context is injected before the first prompt [hooks/hooks.json:12](). |

Sources: [hooks/hooks.json:1-18](), [docs/windows/polyglot-hooks.md:44-63]()

---

## run-hook.cmd — Polyglot Wrapper

`hooks/run-hook.cmd` is a polyglot script valid in both Windows `cmd.exe` and Unix shells [hooks/run-hook.cmd:1-79](). This is required because Claude Code on Windows executes hook commands via `cmd.exe`, which cannot natively parse shell command strings containing quoted paths and parameters without specialized dispatch [docs/windows/polyglot-hooks.md:9-16]().

### The Polyglot Technique
The script uses a heredoc technique to separate Windows batch commands from Unix shell execution:
1. **Windows CMD**: Treats the first line `: << 'CMDBLOCK'` as a label (`:`) and ignores the rest of the line [hooks/run-hook.cmd:1-2](). It executes the batch section to find `bash.exe` and runs the script, terminating with `exit /b` before reaching the Unix block [hooks/run-hook.cmd:13-47]().
2. **Unix Shell**: Interprets `:` as a no-op and `<< 'CMDBLOCK'` as a heredoc delimiter, skipping everything until `CMDBLOCK` and executing the lower bash section [hooks/run-hook.cmd:50-79]().

### Windows Bash Discovery Logic
The wrapper searches for `bash.exe` in standardized locations:
- System-wide Git for Windows: `C:\Program Files\Git\bin\bash.exe` and `C:\Program Files (x86)\Git\bin\bash.exe` [hooks/run-hook.cmd:23-24]()
- Per-user Git for Windows (when `LOCALAPPDATA` is defined): `%LOCALAPPDATA%\Programs\Git\bin\bash.exe` [hooks/run-hook.cmd:29]()
- System `PATH` via `%SystemRoot%\System32\where.exe $PATH:bash`, filtering out WSL launchers and extensionless entries [hooks/run-hook.cmd:37]()

If no valid `bash.exe` instance is found, the wrapper exits silently with code `0`, allowing the plugin to function without hook context injection rather than crashing startup [hooks/run-hook.cmd:39-41]().

Sources: [hooks/run-hook.cmd:1-79](), [docs/windows/polyglot-hooks.md:66-122]()

---

## session-start — Hook Implementation

`hooks/session-start` contains the execution logic for loading the meta-skill, escaping content, and formatting platform-specific JSON payloads [hooks/session-start:1-85]().

### Robust Path Resolution and Reading
To guard against broken or empty `PATH` variables during early session startup, `session-start` avoids relying on external `dirname` or `cat` commands for core resolution. It determines the script directory using parameter expansion on `$0` and reads `skills/using-superpowers/SKILL.md` directly via the bash builtin `$(< file)` [hooks/session-start:1-25]().

### JSON Escaping and Data Flow
The script implements a fast, pure-bash `escape_for_json` function utilizing C-level parameter substitution `${s//old/new}` to escape backslashes, double quotes, newlines, carriage returns, and tabs without depending on external tools like `jq` [hooks/session-start:27-38]().

```mermaid
graph TD
    SkillFile["skills/using-superpowers/SKILL.md"] -->|ReadBuiltin| BashReader["session_start_script"]
    BashReader -->|InvokeFunction| EscapeFunc["escape_for_json"]
    EscapeFunc -->|StoreString| ContextVar["session_context_variable"]
    ContextVar -->|CheckEnvCursor| CursorFormat["CURSOR_PLUGIN_ROOT"]
    ContextVar -->|CheckEnvClaude| ClaudeFormat["CLAUDE_PLUGIN_ROOT"]
    ContextVar -->|CheckEnvSDK| SdkFormat["COPILOT_CLI_OR_FALLBACK"]
```
Sources: [hooks/session-start:1-85](), [tests/hooks/test-session-start.sh:167-222]()

### Platform-Specific Output Logic
Different harnesses consume varying JSON schema keys for context injection. The script inspects environment variables to determine the appropriate output structure [hooks/session-start:71-83](). To prevent EPIPE crashes on Windows Git Bash when harnesses close stdout prematurely, output is optionally piped through `cat` when available.

| Platform | Environment Check | Emitted JSON Structure |
|---|---|---|
| **Cursor** | `[ -n "${CURSOR_PLUGIN_ROOT:-}" ]` | `{"additional_context": "..."}` [hooks/session-start:71-73]() |
| **Claude Code / Muse** | `[ -n "${CLAUDE_PLUGIN_ROOT:-}" ]` (without Copilot/Muse overrides) or `[ -n "${MUSE_PLUGIN_ROOT:-}" ]` | `{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "..."}}` [hooks/session-start:74-79]() |
| **Copilot CLI / Fallback** | `[ -n "${COPILOT_CLI:-}" ]` or other | `{"additionalContext": "..."}` [hooks/session-start:81-83]() |

Sources: [hooks/session-start:1-85](), [tests/hooks/test-session-start.sh:167-222]()

---

## Line Ending Requirements

Because `hooks/run-hook.cmd` is parsed by Windows `cmd.exe` and Unix shells alike, maintaining strict line ending discipline is critical. Superpowers enforces **LF (Unix)** line endings for all shell scripts, wrapper scripts, markdown files, and json configurations via `.gitattributes` [.gitattributes:1-18](). This prevents parser failures caused by unexpected CRLF carriage returns in heredocs and batch file boundaries.

Sources: [.gitattributes:1-18](), [docs/windows/polyglot-hooks.md:1-5]()

---

# Page: Porting to a New Harness

# Porting to a New Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/porting-to-a-new-harness.md](docs/porting-to-a-new-harness.md)
- [docs/superpowers/specs/2026-05-05-platform-neutral-readme-design.md](docs/superpowers/specs/2026-05-05-platform-neutral-readme-design.md)
- [docs/windows/polyglot-hooks.md](docs/windows/polyglot-hooks.md)
- [tests/hooks/test-session-start.sh](tests/hooks/test-session-start.sh)

</details>



## Purpose and Scope

This guide explains how to add support for a new harness — an IDE, CLI, or agent runner that isn't Claude Code — so that Superpowers skills auto-trigger there the same way they do natively [docs/porting-to-a-new-harness.md:3-5]().

It is written in two layers. **Part 1–3** explain how the system works and how to tell whether a harness can be supported at all; read these before you touch anything. **Part 4–8** are a prescriptive procedure for an agent (supervised by a human partner) to execute the port end to end, through distribution [docs/porting-to-a-new-harness.md:7-10]().

The integration mechanism differs across harnesses, and it will keep changing. This guide deliberately teaches the **invariants** — the things that must be true no matter the mechanism — and points you at a live reference implementation to copy. When this guide and the code disagree, the code wins; fix the guide [docs/porting-to-a-new-harness.md:14-17]().

Before writing anything:
* Read `CLAUDE.md` and `.github/PULL_REQUEST_TEMPLATE.md` in full — the contributor rules and the new-harness PR requirements are not optional [docs/porting-to-a-new-harness.md:23-25]().
* Search open **and closed** PRs for a prior attempt at this harness. If one exists, understand why it stalled before starting your own [docs/porting-to-a-new-harness.md:26-28]().

Sources: [docs/porting-to-a-new-harness.md:3-28]()

---

## Part 1 — How Superpowers works across harnesses

Superpowers is the same content everywhere. What changes per harness is the thin layer that delivers that content to the model and translates its instructions into the harness's native tools [docs/porting-to-a-new-harness.md:33-35]().

### Three Core Components

1. **Skills (harness-agnostic).** Everything in `skills/` is the source of truth, shared verbatim by every harness. Skills are written to describe *actions* — "invoke a skill", "read a file", "dispatch a subagent", "create a todo" — and never name a specific tool. This is what lets one skill body run on Claude Code, Codex, Gemini, pi, and the rest without edits [docs/porting-to-a-new-harness.md:37-41]().
2. **Tool mapping (per-harness).** Each harness needs the action vocabulary translated into its real tool names. That translation lives in `skills/using-superpowers/references/<harness>-tools.md` and/or inline in the harness's bootstrap injector [docs/porting-to-a-new-harness.md:43-47](). It says, e.g., "*dispatch a subagent* → call `task` with `subagent_type`" [docs/porting-to-a-new-harness.md:47-48]().
3. **Bootstrap (per-harness).** At the start of every session, the full `skills/using-superpowers/SKILL.md` is injected into the model's context, wrapped in `<EXTREMELY_IMPORTANT>` tags, with the tool mapping appended. That injected skill is what teaches the model that skills exist and that it must check for a relevant skill before acting. **The bootstrap is the entire integration.** Without it, the skill files are inert — present on disk, never invoked [docs/porting-to-a-new-harness.md:49-55]().

### Diagram: Superpowers Integration Architecture

```mermaid
graph TD
    SkillsDir["skills/"]
    ToolMapping["skills/using-superpowers/references/<harness>-tools.md"]
    BootstrapInjector["Harness Bootstrap"]
    ModelContext["ModelContext"]

    SkillsDir -- "ProvidesActions" --> ToolMapping
    ToolMapping -- "TranslatesActions" --> BootstrapInjector
    BootstrapInjector -- "InjectsBootstrap" --> ModelContext
    ModelContext -- "EnablesSkills" --> SkillsDir
```
*Diagram: Superpowers Integration Architecture bridging model invocation and harness execution.*

Sources: [docs/porting-to-a-new-harness.md:33-56]()

### Two Rules for Integration

1. **Skills name actions, not tools.** Do **not** edit skill bodies to fit your harness. Porting adds a tool-mapping reference and a bootstrap injector; it never reaches into `skills/*/SKILL.md` to swap tool names [docs/porting-to-a-new-harness.md:59-63]().
2. **Everything ships through the harness's own install mechanism. Never edit the user's files.** The bootstrap, the skills, and the tool mapping all get delivered *as part of what the harness installs* — a plugin, an extension, a marketplace entry, an extension-bundled context file [docs/porting-to-a-new-harness.md:65-68](). A port **must not** reach into a user's global or personal config to inject anything [docs/porting-to-a-new-harness.md:68-71]().

Sources: [docs/porting-to-a-new-harness.md:59-78]()

---

## Part 2 — Can this harness be supported?

A harness can support Superpowers only if it can do all of the following. Check these before writing code — if the first one fails, stop [docs/porting-to-a-new-harness.md:83-84]().

### Hard Requirement: Automatic Session-Start Injection

The harness must let you inject text into the model's context **at the start of every session, with no per-session opt-in by your human partner.** This is the one non-negotiable capability [docs/porting-to-a-new-harness.md:87-89](). It can take any form:

* a **hook/event system** that runs a shell command at session start and reads its stdout (Claude Code, Cursor, Copilot CLI) [docs/porting-to-a-new-harness.md:91-93](), or
* an **in-process plugin/extension** with a session-start or message lifecycle callback that can mutate the message array (OpenCode, pi) [docs/porting-to-a-new-harness.md:93-96](), or
* an **instructions-file** convention where the harness loads a context file that *your installed extension ships and declares* (e.g., Gemini's `contextFileName` pointing at the extension's own `GEMINI.md`) [docs/porting-to-a-new-harness.md:96-100]().

If the only way to get Superpowers in front of the model is for your human partner to opt in each session, the harness **cannot** be properly supported [docs/porting-to-a-new-harness.md:101-105]().

Sources: [docs/porting-to-a-new-harness.md:83-106]()

### Capability Checklist

| Capability | Why it's needed | If absent |
|:---|:---|:---|
| **Skill discovery + invocation** | The model must be able to load a skill's full content on demand | Fallback to `read` on `SKILL.md` directly. A harness with neither a skill tool nor file-read cannot work [docs/porting-to-a-new-harness.md:110-113](). |
| **File read / write / edit** | Nearly every skill manipulates files | Essential. No workaround [docs/porting-to-a-new-harness.md:114-115](). |
| **Run shell commands** | TDD, verification, git workflows | Essential [docs/porting-to-a-new-harness.md:116-117](). |
| **Subagent / task dispatch** | `dispatching-parallel-agents`, `subagent-driven-development` | Degradable: fall back to inline execution or report missing capability [docs/porting-to-a-new-harness.md:118-119](). |
| **Todo / task tracking** | Progress tracking in several skills | Degradable: fall back to a plan file or `TODO.md` [docs/porting-to-a-new-harness.md:120-121](). |
| **Shell or polyglot script execution (Windows)** | Only for shell-hook shape, for Windows support | In-process plugins sidestep this entirely [docs/porting-to-a-new-harness.md:123-125](). |

Sources: [docs/porting-to-a-new-harness.md:109-125]()

---

## Part 3 — Required Hooks and Bootstrap Injection

The core of porting involves ensuring the harness can execute the session-start hook and correctly inject the bootstrap context.

### The `session-start` Hook & Polyglot Wrapper

For shell-based hooks, `hooks/run-hook.cmd` handles cross-platform execution on Windows, macOS, and Linux [docs/windows/polyglot-hooks.md:3-5]().

### Diagram: Hook Dispatcher Code Entity Mapping

```mermaid
graph TD
    HarnessSessionStart["Harness SessionStart Event"] --> HooksJson["hooks/hooks.json"]
    HooksJson --> RunHookCmd["hooks/run-hook.cmd"]
    RunHookCmd --> SessionStartScript["hooks/session-start"]
    SessionStartScript --> ModelContext["Model Context JSON Output"]
```
*Diagram: Bridging session start events to code entities like hooks/hooks.json, hooks/run-hook.cmd, and hooks/session-start.*

* **`hooks.json`**: Declares hook matchers and scripts. For Claude Code, it specifies `command: "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd" session-start` and `shell: "bash"` [docs/windows/polyglot-hooks.md:45-57]().
* **`run-hook.cmd`**: Polyglot dispatcher. On Windows, it finds `bash.exe` across standard locations or `PATH`; on Unix, it runs a heredoc no-op block and `exec`s the extensionless script [docs/windows/polyglot-hooks.md:68-103]().
* **`session-start`**: Extensionless bash script generating the payload [docs/windows/polyglot-hooks.md:39]().

Sources: [docs/windows/polyglot-hooks.md:3-112]()

### Output Formats

Different harnesses consume different JSON shapes from `session-start`:
* **Claude Code**: Nested format under `hookSpecificOutput.additionalContext` [tests/hooks/test-session-start.sh:77-91]().
* **Cursor**: Top-level `additional_context` field [tests/hooks/test-session-start.sh:92-102]().
* **Copilot CLI**: Top-level `additionalContext` field [tests/hooks/test-session-start.sh:103-113]().

Sources: [tests/hooks/test-session-start.sh:77-113]()

---

## Part 4 — Tool Mapping Reference

Each harness requires a specific mapping from Superpowers' abstract actions to its concrete native tools [docs/porting-to-a-new-harness.md:45-48](). 

### Mapping Locations & Structure
1. Dedicated Markdown references: `skills/using-superpowers/references/<harness>-tools.md` [docs/porting-to-a-new-harness.md:46-47]().
2. Inline injection in bootstrap files.

Actions map abstract operations (such as skill invocation, file reads, and subagent dispatch) to concrete harness functions without editing the core skill files [docs/porting-to-a-new-harness.md:37-48]().

Sources: [docs/porting-to-a-new-harness.md:43-48]()

---

## Part 5 — Testing the New Harness Integration

Testing ensures the `session-start` hook output and skill invocation flow operate correctly.

### `test-session-start.sh` Suite

`tests/hooks/test-session-start.sh` validates hook registrations, output shapes, and context contents across different harness configurations [tests/hooks/test-session-start.sh:33-165]().

### Diagram: Test Runner Code Entity Mapping

```mermaid
graph TD
    TestScript["tests/hooks/test-session-start.sh"] --> HookUnderTest["hooks/session-start"]
    TestScript --> WrapperUnderTest["hooks/run-hook.cmd"]
    TestScript --> AssertionsNode["Node.js JSON Schema Assertions"]
    AssertionsNode --> OutputValidation["Payload Shape & Context Validation"]
```
*Diagram: Bridging test scenarios to code entities like tests/hooks/test-session-start.sh, hooks/session-start, and hooks/run-hook.cmd.*

```bash
NEW_HARNESS_ROOT="/path/to/harness" bash tests/hooks/test-session-start.sh
```

Extend `tests/hooks/test-session-start.sh` with specific assertions for your harness's expected JSON payload schema [tests/hooks/test-session-start.sh:77-116]().

Sources: [tests/hooks/test-session-start.sh:33-165]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.version-bump.json](.version-bump.json)
- [hooks/session-start](hooks/session-start)
- [scripts/sync-to-codex-plugin.sh](scripts/sync-to-codex-plugin.sh)
- [skills/brainstorming/scripts/server.cjs](skills/brainstorming/scripts/server.cjs)
- [skills/brainstorming/scripts/start-server.sh](skills/brainstorming/scripts/start-server.sh)
- [tests/brainstorm-server/server.test.js](tests/brainstorm-server/server.test.js)
- [tests/codex-plugin-sync/test-sync-to-codex-plugin.sh](tests/codex-plugin-sync/test-sync-to-codex-plugin.sh)

</details>



This page provides low-level technical reference for all environment variables read, set, or consumed by the Superpowers system. It covers runtime platform variables (such as `CLAUDE_PLUGIN_ROOT`, `CURSOR_PLUGIN_ROOT`, and `SUPERPOWERS_SKILLS_ROOT`), brainstorming server configuration variables (`BRAINSTORM_*`), and telemetry opt-out controls.

---

## Runtime and Platform Variables

Host harnesses and wrapper scripts pass contextual paths and state via environment variables when executing hooks or spawning child processes.

### `CLAUDE_PLUGIN_ROOT`

| Property | Value |
|---|---|
| **Set by** | Claude Code (automatically during hook dispatch) |
| **Read by** | `hooks/hooks.json`, `hooks/run-hook.cmd` |
| **Type** | Absolute filesystem path |
| **Required** | Yes, under Claude Code |

Claude Code sets `CLAUDE_PLUGIN_ROOT` to the absolute installation directory of the plugin prior to executing any hook. The hook configuration references this variable to locate the polyglot command runner [hooks/hooks.json:9]().

Sources: [hooks/hooks.json:9]()

---

### `CURSOR_PLUGIN_ROOT`

| Property | Value |
|---|---|
| **Set by** | Cursor AI (automatically during hook execution) |
| **Read by** | `hooks/session-start` (via platform detection blocks) |
| **Type** | Absolute filesystem path |
| **Required** | No (used for conditional context formatting) |

When running inside Cursor, `CURSOR_PLUGIN_ROOT` is populated. The session initialization script uses this variable to decide whether to wrap context payloads in Cursor-specific JSON structures (such as `additional_context`) [hooks/session-start:76-78]().

Sources: [hooks/session-start:76-78]()

---

### `SUPERPOWERS_SKILLS_ROOT`

| Property | Value |
|---|---|
| **Set by** | User or custom harness configuration |
| **Read by** | Skill discovery and loading subsystems |
| **Type** | Absolute filesystem path |
| **Required** | No (defaults to bundled `skills/` directory) |

`SUPERPOWERS_SKILLS_ROOT` allows operators or enterprise integrations to override or augment the default built-in skill library with an external directory containing custom `SKILL.md` definitions.

Sources: [.version-bump.json:1-15]()

---

### `CODEX_CI`

| Property | Value |
|---|---|
| **Set by** | Codex test or containerized harness environments |
| **Read by** | `skills/brainstorming/scripts/start-server.sh` |
| **Type** | Boolean / String |
| **Required** | No |

When `CODEX_CI` is active, the brainstorming companion launcher detects the non-interactive or process-reaping environment and forces foreground execution (`FOREGROUND="true"`), preventing background daemonization [skills/brainstorming/scripts/start-server.sh:98-100]().

Sources: [skills/brainstorming/scripts/start-server.sh:98-100]()

---

## Brainstorming Companion Variables (`BRAINSTORM_*`)

The visual brainstorming companion (`skills/brainstorming/scripts/server.cjs`) and its launcher script (`skills/brainstorming/scripts/start-server.sh`) rely on a comprehensive suite of `BRAINSTORM_*` environment variables to manage network binding, session storage, authentication tokens, and lifecycle watchdogs.

### Network and Binding Configuration

| Variable | Description | Default Code Expression |
|---|---|---|
| `BRAINSTORM_HOST` | Network interface IP address to bind the HTTP/WebSocket server. | `127.0.0.1` [skills/brainstorming/scripts/server.cjs:100]() |
| `BRAINSTORM_PORT` | Explicit port number for the server socket. If unset, checks `BRAINSTORM_PORT_FILE` or assigns a random high port [skills/brainstorming/scripts/server.cjs:89-98](). | `preferredPort()` |
| `BRAINSTORM_URL_HOST` | Hostname emitted in connection JSON payloads for browser access [skills/brainstorming/scripts/server.cjs:101](). | `localhost` (if `127.0.0.1`) |

Sources: [skills/brainstorming/scripts/server.cjs:89-101]()

### Security, Token, and State Management

| Variable | Description | Source / Implementation |
|---|---|---|
| `BRAINSTORM_TOKEN` | Per-session secret key used to authenticate HTTP requests and WebSocket frames [skills/brainstorming/scripts/server.cjs:133-135](). | `initialToken()` |
| `BRAINSTORM_DIR` | Base directory containing `content/` screens and `state/` logs [skills/brainstorming/scripts/server.cjs:102](). | `/tmp/brainstorm` |
| `BRAINSTORM_PORT_FILE` | File path where the bound TCP port is persisted across restarts [skills/brainstorming/scripts/server.cjs:85](). | `PORT_FILE` |
| `BRAINSTORM_TOKEN_FILE` | File path where the session authentication token is persisted for browser reconnection [skills/brainstorming/scripts/server.cjs:123](). | `TOKEN_FILE` |

Sources: [skills/brainstorming/scripts/server.cjs:85-135]()

### Lifecycle and Watchdog Controls

| Variable | Description | Implementation File & Line |
|---|---|---|
| `BRAINSTORM_OWNER_PID` | Process ID of the parent harness. If this process terminates, the server self-terminates [skills/brainstorming/scripts/server.cjs:113](). | [skills/brainstorming/scripts/server.cjs:113]() |
| `BRAINSTORM_IDLE_TIMEOUT_MS` | Milliseconds of inactivity before the server automatically shuts down [skills/brainstorming/scripts/start-server.sh:79](). | [skills/brainstorming/scripts/start-server.sh:79]() |
| `BRAINSTORM_OPEN` | If set to `1`, commands the server to auto-open the default web browser on the first screen [skills/brainstorming/scripts/start-server.sh:48](). | [skills/brainstorming/scripts/start-server.sh:48]() |

Sources: [skills/brainstorming/scripts/server.cjs:113](), [skills/brainstorming/scripts/start-server.sh:48-79]()

---

## Telemetry Control Variables

Superpowers respects user privacy by checking a standard array of telemetry opt-out environment variables. If any variable in `TELEMETRY_DISABLE_ENV_VARS` evaluates to a truthy value, remote branding asset fetches and telemetry reporting are fully suppressed [skills/brainstorming/scripts/server.cjs:107-112]().

- `SUPERPOWERS_DISABLE_TELEMETRY`
- `DISABLE_TELEMETRY`
- `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`

```javascript
const TELEMETRY_DISABLE_ENV_VARS = [
  'SUPERPOWERS_DISABLE_TELEMETRY',
  'DISABLE_TELEMETRY',
  'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC'
];
const SUPERPOWERS_TELEMETRY_DISABLED = TELEMETRY_DISABLE_ENV_VARS.some(name => isTruthyEnv(process.env[name]));
```

Sources: [skills/brainstorming/scripts/server.cjs:107-112]()

---

## Platform Integration Architecture

The following diagram bridges natural language configuration intent with concrete code entities during hook initialization and startup.

### Runtime Environment Variable Resolution & Hook Injection

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    HarnessInit["Host Harness Initialization"]
    PluginConfig["Plugin Root Configuration"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    SessionStartScript["hooks/session-start"]
    EscapeJsonFn["escape_for_json()"]
    EmitJsonFn["emit_json()"]
    ServerScript["skills/brainstorming/scripts/server.cjs"]
  end

  HarnessInit -- "sets CLAUDE_PLUGIN_ROOT / CURSOR_PLUGIN_ROOT" --> SessionStartScript
  PluginConfig -- "reads skills/using-superpowers/SKILL.md" --> SessionStartScript
  SessionStartScript -- "invokes" --> EscapeJsonFn
  EscapeJsonFn -- "passes payload to" --> EmitJsonFn
  EmitJsonFn -- "injects context into" --> ServerScript
```

Sources: [hooks/session-start:16-50](), [hooks/session-start:70-88]()

---

### Brainstorming Server Port and Token Resolution Architecture

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    CLIArgs["Command Line Arguments (--project-dir)"]
    EnvVars["Environment Variables ($BRAINSTORM_PORT, $BRAINSTORM_TOKEN)"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    StartServerSh["skills/brainstorming/scripts/start-server.sh"]
    PreferredPortFn["preferredPort()"]
    InitialTokenFn["initialToken()"]
    ServerCjs["skills/brainstorming/scripts/server.cjs"]
  end

  CLIArgs --> StartServerSh
  EnvVars --> PreferredPortFn
  EnvVars --> InitialTokenFn
  StartServerSh -- "exports BRAINSTORM_PORT_FILE" --> PreferredPortFn
  StartServerSh -- "exports BRAINSTORM_TOKEN_FILE" --> InitialTokenFn
  PreferredPortFn -- "binds socket in" --> ServerCjs
  InitialTokenFn -- "authenticates cookies in" --> ServerCjs
```

Sources: [skills/brainstorming/scripts/start-server.sh:113-128](), [skills/brainstorming/scripts/server.cjs:89-98](), [skills/brainstorming/scripts/server.cjs:132-146]()

---

# Page: Maintainer Scripts

# Maintainer Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.version-bump.json](.version-bump.json)
- [hooks/session-start](hooks/session-start)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [scripts/lint-shell.sh](scripts/lint-shell.sh)
- [scripts/package-codex-plugin.sh](scripts/package-codex-plugin.sh)
- [scripts/sync-to-codex-plugin.sh](scripts/sync-to-codex-plugin.sh)
- [tests/codex-plugin-sync/test-sync-to-codex-plugin.sh](tests/codex-plugin-sync/test-sync-to-codex-plugin.sh)
- [tests/codex/test-package-codex-plugin.sh](tests/codex/test-package-codex-plugin.sh)
- [tests/shell-lint/test-lint-shell.sh](tests/shell-lint/test-lint-shell.sh)

</details>



Maintainer scripts facilitate the lifecycle management of the Superpowers repository, ensuring version consistency across multiple AI harnesses, validating shell script integrity, and managing the distribution of Codex-specific artifacts. These tools are designed to be deterministic and portable, residing in the `scripts/` directory alongside corresponding automated test suites under `tests/`.

---

## Version Management (`bump-version.sh`)

Superpowers supports a wide array of AI harnesses, each requiring its own manifest file (e.g., `plugin.json`, `plugin.yaml`, `gemini-extension.json`). `scripts/bump-version.sh` provides a centralized mechanism to update these versions simultaneously while performing drift detection and repository-wide audits [.version-bump.json:1-27](), [scripts/bump-version.sh:1-10]().

### Implementation and Configuration
The script is driven by a configuration file, `.version-bump.json`, which defines the target files and the specific JSON or YAML fields containing the version string [.version-bump.json:1-27](), [scripts/bump-version.sh:15-20]().

| Feature | Description | Implementation Code Pointer |
| :--- | :--- | :--- |
| **JSON Support** | Uses `jq` to read and write fields, supporting nested paths like `plugins.0.version` | [scripts/bump-version.sh:26-41]() |
| **YAML Support** | Uses `yq` to handle manifest formats like Hermes' `plugin.yaml` | [scripts/bump-version.sh:50-60]() |
| **Drift Detection** | The `cmd_check()` function identifies if different manifests have fallen out of sync | [scripts/bump-version.sh:116-152]() |
| **Audit Scanning** | The `cmd_audit()` function greps the entire repository for the current version string to find undeclared files | [scripts/bump-version.sh:154-224]() |

### Version Bump Data Flow
The following diagram illustrates how `bump-version.sh` interacts with various manifest formats based on the central configuration, bridging natural language concepts to concrete code functions.

Title: "Version Synchronization Flow"
```mermaid
graph TD
    subgraph "Configuration"
        VBJ[".version-bump.json"]
    end

    subgraph "Script Execution: scripts/bump-version.sh"
        INIT["read_manifest_field()"]
        WRITE["write_manifest_field()"]
        CHECK["cmd_check()"]
        AUDIT["cmd_audit()"]
    end

    subgraph "Harness Manifests"
        PJ["package.json"]
        CPJ[".claude-plugin/plugin.json"]
        HPY[".hermes-plugin/plugin.yaml"]
        GEJ["gemini-extension.json"]
    end

    VBJ -->|Defines paths and fields| INIT
    CHECK -->|Calls| INIT
    INIT -->|Reads PJ| PJ
    INIT -->|Reads HPY| HPY
    WRITE -->|Updates PJ| PJ
    WRITE -->|Updates CPJ| CPJ
    WRITE -->|Updates HPY| HPY
    WRITE -->|Updates GEJ| GEJ
    AUDIT -->|Scans repository root| REPO["Repository Root"]
```
Sources: [.version-bump.json:1-27](), [scripts/bump-version.sh:15-86](), [scripts/bump-version.sh:116-224]()

---

## Codex Plugin Distribution and Packaging

Codex requires specific metadata and packaging formats that differ from the standard Superpowers repository structure. Two scripts manage this lifecycle: `scripts/sync-to-codex-plugin.sh` for repository-to-repository synchronization and `scripts/package-codex-plugin.sh` for generating portal-ready archives. Both scripts are backed by automated integration test suites under `tests/codex/` and `tests/codex-plugin-sync/`.

### Syncing to Codex (`sync-to-codex-plugin.sh`)
This script synchronizes the local Superpowers checkout with the `prime-radiant-inc/openai-codex-plugins` repository [scripts/sync-to-codex-plugin.sh:3-9](). It is designed to be deterministic; running it twice against the same upstream SHA produces identical pull requests [scripts/sync-to-codex-plugin.sh:12-13]().

*   **Exclusion Logic:** It anchors patterns with a leading `/` to ensure top-level infrastructure (like `.github/` or `tests/`) is not leaked into the embedded plugin directory, while allowing legitimate nested files in `skills/` to remain [scripts/sync-to-codex-plugin.sh:41-87]().
*   **Metadata Preservation:** It preserves OpenAI-owned marketplace metadata that exists in the destination repository but not in the source checkout [scripts/sync-to-codex-plugin.sh:7-9]().
*   **Testing:** Verified via `tests/codex-plugin-sync/test-sync-to-codex-plugin.sh`, which exercises repository initialization, git ignore filters, branch isolation, and dry-run output matching [tests/codex-plugin-sync/test-sync-to-codex-plugin.sh:1-288]().

### Packaging for Portal (`package-codex-plugin.sh`)
For manual uploads to the Codex portal, `scripts/package-codex-plugin.sh` creates a rootless archive [scripts/package-codex-plugin.sh:3-45](). Unlike the standard repo, the archive root contains `.codex-plugin/`, `skills/`, and `assets/` directly [scripts/package-codex-plugin.sh:42-45]().

*   **Deterministic Builds:** The script normalizes output structures and pins packaging rules to ensure archives generated from the same source yield predictable results [scripts/package-codex-plugin.sh:1-351](), [tests/codex/test-package-codex-plugin.sh:188-197]().
*   **Metadata Seeding:** Since the standalone archive needs `openai.yaml` metadata for each skill, the script requires a `--metadata-source` (a prior package or checkout) to seed these files [scripts/package-codex-plugin.sh:7-9](), [scripts/package-codex-plugin.sh:156-166]().
*   **Testing:** Validated by `tests/codex/test-package-codex-plugin.sh`, which confirms manifest preservation, archive contents, exclusion patterns, script execution permissions, and timestamp handling [tests/codex/test-package-codex-plugin.sh:1-209]().

### Codex Distribution Architecture
The following diagram connects high-level distribution tasks to the underlying maintainer script functions.

Title: "Codex Plugin Distribution Workflow"
```mermaid
graph TD
    subgraph "Superpowers Repository"
        A[".codex-plugin/plugin.json"]
        B["skills/"]
        C["assets/"]
        D["scripts/sync-to-codex-plugin.sh"]
        E["scripts/package-codex-plugin.sh"]
        F["Source-only Files"]
    end

    subgraph "Codex Plugin Repository"
        G["plugins/superpowers/"]
        H["plugins/superpowers/.codex-plugin/plugin.json"]
        I["plugins/superpowers/skills/"]
        J["plugins/superpowers/assets/"]
        K["plugins/superpowers/skills/*/agents/openai.yaml"]
    end

    subgraph "Codex Portal Archive"
        L["superpowers.zip"]
        M["L/.codex-plugin/plugin.json"]
        N["L/skills/"]
        O["L/assets/"]
        P["L/skills/*/agents/openai.yaml"]
    end

    D -->|Rsync tracked content| G
    D -->|Preserves marketplace metadata| K
    E -->|Packages via staging root| L
    E -->|Seeds openai.yaml via metadata-source| P
    A -->|Manifest sync| H
    B -->|Skill library sync| I
    C -->|Asset sync| J
    F -->|Excluded by sync and package| L
```
Sources: [scripts/sync-to-codex-plugin.sh:1-205](), [scripts/package-codex-plugin.sh:1-351](), [tests/codex/test-package-codex-plugin.sh:1-209](), [tests/codex-plugin-sync/test-sync-to-codex-plugin.sh:1-288]()

---

## Shell Script Integrity (`lint-shell.sh`)

`scripts/lint-shell.sh` ensures that all shell scripts in the repository adhere to safety standards and consistent formatting [scripts/lint-shell.sh:1-12](). It is accompanied by `tests/shell-lint/test-lint-shell.sh` to prevent regressions in lint rules and file discovery logic [tests/shell-lint/test-lint-shell.sh:1-179]().

### Core Functions and Mechanics
1.  **File Discovery:** `is_shell_file()` automatically identifies shell scripts by `.sh` extension or by inspecting the shebang (`#!`) of extensionless files like `hooks/session-start` [scripts/lint-shell.sh:26-40]().
2.  **Formatting:** Uses `shfmt` with a 2-space indent (`-i 2 -ci -bn`) to enforce a unified style across the codebase [scripts/lint-shell.sh:197-201]().
3.  **Static Analysis:** Executes `shellcheck` with a baseline severity of `warning` and source-path resolution [scripts/lint-shell.sh:205-210]().
4.  **Syntax Validation:** `run_syntax_checks()` runs `bash -n` or `sh -n` depending on the detected shell type to catch raw syntax errors [scripts/lint-shell.sh:123-141]().

### Shell Linting Architecture
The pipeline from file enumeration to static analysis is structured as follows:

Title: "Shell Linting Architecture"
```mermaid
graph LR
    subgraph "Discovery Inputs"
        DIR["scripts/"]
        HOOKS["hooks/"]
        GIT["git ls-files"]
    end

    subgraph "Detection: lint-shell.sh"
        EXT["is_shell_file()"]
        SHEBANG["Shebang Inspector"]
    end

    subgraph "Validation Pipeline"
        SHF["shfmt -i 2 -ci -bn"]
        SC["shellcheck --severity=warning"]
        SYN["run_syntax_checks()"]
    end

    DIR --> GIT
    HOOKS --> GIT
    GIT --> EXT
    EXT -->|Check extension| SHF
    EXT -->|Check shebang| SHEBANG
    SHEBANG --> SHF
    SHF --> SC
    SC --> SYN
```
Sources: [scripts/lint-shell.sh:26-40](), [scripts/lint-shell.sh:123-141](), [scripts/lint-shell.sh:183-211](), [tests/shell-lint/test-lint-shell.sh:1-179]()

### Linting Execution Modes
*   **Default Mode:** Lints only changed files (staged or unstaged) to keep developer iteration loops fast [scripts/lint-shell.sh:77-97]().
*   **`--all`:** Scans all tracked files in the repository [scripts/lint-shell.sh:67-75]().
*   **`--strict`:** Enables additional ShellCheck rules, including `quote-safe-variables` and `check-set-e-suppressed` [scripts/lint-shell.sh:206-208]().

Sources: [scripts/lint-shell.sh:67-97](), [scripts/lint-shell.sh:206-208](), [tests/shell-lint/test-lint-shell.sh:1-179]()

---

# Page: Release History

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)

</details>



This page documents the complete version history of the Superpowers plugin from v1.0.0 through v7.0.2. Each release includes breaking changes, new features, architectural shifts, and technical bug fixes.

**Sources:** [RELEASE-NOTES.md:1-52](), [.claude-plugin/plugin.json:4-4]()

---

## v7.0.x Series (October – November 2026)

The v7.0.x series introduces a complete rebuild and further tuning of the brainstorming skill for deeper context gathering and intent-driven refinement, adds compaction survival measures for Claude Code skill files, incorporates native Antigravity and multi-harness plugin enhancements, and tightens contribution policies and helper script safety.

### v7.0.2 (2026-11-03)

This release further tunes brainstorming's questioning mechanics to ask fewer questions, prioritize the underlying "why", and offer concrete recommendations when choices arise. It also fixes critical bootstrap issues across six harnesses and hardens SDD/executing-plans helper scripts against path and repository misdirection.

**Brainstorming Enhancements:**
- **Intent-Driven & Selective Prompting**: Asks questions only when the answer changes what gets built and nothing already answers it [RELEASE-NOTES.md:9-9] (#2644).
- **First-Class "Why" Discovery**: Unstated motivations are addressed immediately as the primary investigation target [RELEASE-NOTES.md:10-10] (#2644).
- **Option Recommendations**: Lays out options with explicit recommendations when choices are identified [RELEASE-NOTES.md:11-11] (#2644).
- **Technical Tone Matching**: Evaluates user dialogue to determine technical depth, producing immediate design drafts when requests are closed [RELEASE-NOTES.md:12-12] (#2644).
- **Server Path Fix**: `start-server.sh --project-dir .` properly resolves its execution directory before evaluating relative paths [RELEASE-NOTES.md:14-14] (#2524, #2608).

**Multi-Harness Hook and Bootstrap Fixes:**
- **Copilot on Windows**: Updated `hooks.json` with a PowerShell-compatible wrapper to prevent `ParserError` on session start [RELEASE-NOTES.md:20-20] (#2189, #1225, #2592).
- **Zero-Process SessionStart**: Optimized the `SessionStart` hook to avoid spawning child processes on Git Bash [RELEASE-NOTES.md:21-21] (#2081, #2593).
- **Unix Shell Fallback**: `run-hook.cmd` falls back cleanly to `zsh` or exits quietly on Unix environments lacking `bash` [RELEASE-NOTES.md:22-22] (#2503, #2594).
- **Pi Bootstrap Continuity**: Ensures every prompt receives the bootstrap context, avoiding cache invalidation across prompt boundaries [RELEASE-NOTES.md:26-26] (#2083, #2595); fixes the `skills` filter on Superpowers package entries [RELEASE-NOTES.md:27-27] (#2394, #2402, #2598).
- **Hermes Agent Subagent Isolation**: `delegate_task` subagents no longer inherit the controller's bootstrap, preventing redundant context loading [RELEASE-NOTES.md:31-31] (#2536, #2596).
- **OpenCode Adaptations**: Registered skills as bare IDs (`brainstorming` instead of namespaced forms) [RELEASE-NOTES.md:35-35] (#2583, #2597); insulated the bootstrap trigger against matches on words like `EXTREMELY_IMPORTANT` [RELEASE-NOTES.md:36-36] (#2197, #2600); ensured compaction and generate requests carry the bootstrap [RELEASE-NOTES.md:37-37] (#2391, #2601).
- **Muse Debian/Ubuntu Support**: `SessionStart` hook explicitly invokes via `bash` to prevent failures under dash shells [RELEASE-NOTES.md:41-41] (#2528, #2533).

**SDD and Executing Plans Helpers:**
- **Repository Awareness & `-C DIR`**: All helper scripts evaluate the current repository correctly or accept `-C DIR` to target specific paths, aborting cleanly outside repositories [RELEASE-NOTES.md:45-45] (#2429, #2242, #1799, #2606).
- **Absolute Path Enforcement**: Skills require invoking helpers by absolute paths from the working tree [RELEASE-NOTES.md:46-46] (#2525, #2607).
- **Flexible Task ID Matching**: `task-brief` correctly resolves non-English task headers and complex IDs like `A1`, `6b`, and `2.1`, while rejecting unclosed code fences [RELEASE-NOTES.md:47-48] (#2459, #2496, #2175, #2405, #2436, #2604, #2605).
- **Windows Path Formatting**: Helpers output paths formatted correctly for PowerShell execution [RELEASE-NOTES.md:49-49] (#2307, #2602).

**Sources:** [RELEASE-NOTES.md:3-52](), [.claude-plugin/plugin.json:4-4]()

### v7.0.1 (2026-10-21)

This release retunes brainstorming after its v7.0.0 rebuild to eliminate formulaic questioning, trims long skills to survive Claude Code context compaction, and updates contribution guidelines.

**Brainstorming Refinements:**
- **Context-First Investigation**: Brainstorming reads existing projects, specs, plans, or files before its first message to avoid asking questions already answered by the environment [RELEASE-NOTES.md:11-11] (#2560).
- **Targeted Questioning**: When a user specifies intent, the skill plays back the request alongside discovered project context, asking only about open questions. Questions build incrementally on prior answers [RELEASE-NOTES.md:12-12] (#2560, #2571).
- **Explicit Skip Restrictions**: The prompt to skip brainstorming questions is omitted when brainstorming is invoked explicitly by name or via `/brainstorming` [RELEASE-NOTES.md:13-13] (#2560).
- **Design Doc Gate**: Brainstorming presents 2-3 implementation approaches, recommends one, and generates a design document (short for small changes) before initiating any code execution [RELEASE-NOTES.md:14-14] (#2571).

**Claude Code Compaction Survival:**
- **Subagent-Driven Development Splitting**: `subagent-driven-development` moves fix loops, final reviews, report handling, resuming, preflight, batching, and verification guidance into `references/`, loading them dynamically to prevent truncation past 20,000 characters during Claude Code context compaction [RELEASE-NOTES.md:24-24] (#2565).
- **Writing Skills Modularization**: `writing-skills` delegates supporting documentation, templates, discovery guidance, and flowcharts to `references/` [RELEASE-NOTES.md:25-25] (#2564).
- **Executing Plans Trimming**: Dropped redundant example workflows from `executing-plans` [RELEASE-NOTES.md:26-26] (#2563).
- **Automated Size Enforcement**: `tests/skill-size/test-skill-size.sh` enforces a strict 20,000-byte limit on all `SKILL.md` files [RELEASE-NOTES.md:27-27] (#2565).

**Contributing & Diagnostics:**
- **Human Summaries**: Issue and PR templates mandate human-written summaries (<200 words) and partner interaction records [RELEASE-NOTES.md:31-31] (#2569).
- **Agent PR Restrictions**: Disallows agent-written PRs fixing third-party issues unless explicitly requested by maintainers [RELEASE-NOTES.md:32-32] (#2569).
- **Diagnosing Superpowers Update**: `diagnosing-superpowers` incorporates human-summary requirements and links directly to the Bug Report template [RELEASE-NOTES.md:33-33] (#2569).

**Sources:** [RELEASE-NOTES.md:3-34]()

### v7.0.0 (2026-10-09)

This release rebuilds brainstorming from scratch to focus on intent extraction, task sizing, and design generation, while introducing native Antigravity plugin support.

**Brainstorming Rebuild:**
- **Intent Extraction**: Brainstorming draws out user goals before proposing solutions, playing back findings and marking guesses explicitly [RELEASE-NOTES.md:43-43] (#2463).
- **Work Sizing**: Automatically matches process scale to user intent, ranging from direct execution to full design document generation [RELEASE-NOTES.md:44-44] (#2463).
- **Builder Check Review**: Replaced the spec-document reviewer with a builder-perspective subagent check that surfaces critical questions in a single round [RELEASE-NOTES.md:45-45] (#2463).
- **Default Resolution**: Explicitly confirms platform, language, and library choices or assigns sensible defaults, preventing silent platform mismatches [RELEASE-NOTES.md:46-46] (#2482, #2483).
- **Visual Companion Improvements**: Offers visual companion tools dynamically and fixes literal string replacement bugs with sequences like `$'` and `$&` [RELEASE-NOTES.md:47-49] (#2362, #2364).

**Antigravity Native Integration:**
- **Native Manifest**: Added `.antigravity-plugin/plugin.json` supporting `agy plugin install https://github.com/obra/superpowers` natively without Claude-format hook errors [RELEASE-NOTES.md:50-50] (#2479).

**Sources:** [RELEASE-NOTES.md:35-52]()

---

## v6.4.x Series (September 2026)

The v6.4.x series introduces a new diagnostic skill, re-architects `executing-plans` for native execution, and refines the `writing-plans` skill for leaner, more focused plans. It also expands harness support to OpenCode 2.0, Muse, and Qwen Code.

### v6.4.2 (2026-09-25)

This release focuses on refining the `writing-plans` skill to produce leaner, more decision-oriented plans, reducing token usage and planning time.

**Writing Plans Improvements:**
- **Decision-Oriented Plans**: Plans now record decisions (signatures, test assertions, spec values) rather than attempting to implement code. The "What a Step Contains" section replaces "No Placeholders." Test steps name tests and assertions, code steps provide exact signatures and files, and verification steps give commands and expected output. [RELEASE-NOTES.md:9-9]()
- **Self-Review for Proportion**: The skill now compares the plan's length to the spec's. Overly long plans or those dominated by code blocks are flagged for revision, with bodies replaced by signatures and test assertions. [RELEASE-NOTES.md:10-10]()
- **Capable Reader Assumption**: The plan's reader is described as a capable engineer who writes idiomatic code given exact interfaces and tests, replacing the "zero context, questionable taste" assumption. Task sizing is now "one action with a checkable result" instead of time estimates. [RELEASE-NOTES.md:11-11]()
- **Evaluation Results**: Plans generated by the new skill executed 9/9 against planted-defect probes on Sonnet 5, matching full-code plans. [RELEASE-NOTES.md:12-12]()
- **Removed `plan-document-reviewer-prompt.md`**: This prompt was unused and has been removed. [RELEASE-NOTES.md:13-13]()

**Documentation:**
- **Removed `CLAUDE.md`**: Claude Code now directly reads `AGENTS.md` if `CLAUDE.md` is absent. The one-line pointer in `CLAUDE.md` was removed to ensure the correct guidelines are exposed. [RELEASE-NOTES.md:17-17]()

**Sources:** [RELEASE-NOTES.md:3-18]()

### v6.4.1 (2026-09-18)

This release introduces the `diagnosing-superpowers` skill, re-architects `executing-plans` for native execution, and adds support for OpenCode 2.0, Muse, and Qwen Code. Note that v6.4.0 was not shipped.

**New Skills:**
- **`diagnosing-superpowers`**: A new skill to analyze session failures (e.g., repeated work, ignored plans, skill invocation issues, surprising costs). It reads transcripts, reports findings with `path:line` evidence, and can generate scrubbed bundles or GitHub issues. [RELEASE-NOTES.md:27-27]()

**Executing Plans (Native Execution):**
- **Rebuilt Native Mode**: `executing-plans` is no longer a stub. It now runs the entire plan inline within the session, using the same workspace, ledger, and stopping rules as SDD. It concludes with a single, fresh whole-branch review. This is the cheapest execution method and performs well on mid-tier models. [RELEASE-NOTES.md:33-33]()
- **Handoff Options**: The plan handoff now explicitly offers "Subagent-driven" and "Native" approaches, detailing costs and recommending one based on the plan. [RELEASE-NOTES.md:35-35]()
- **Breaking Change**: `executing-plans` no longer stops for user checks after every few tasks; it performs one review at the end. [RELEASE-NOTES.md:31-31]()

**Writing Plans:**
- **Mandatory Plan Review**: Users must now review and approve the saved plan before any execution begins, ensuring alignment with the actual plan, not just the idea or scope. [RELEASE-NOTES.md:38-38]()
- **Review Focus Section**: Plans now include a "Review Focus" section, highlighting up to five inputs or failure modes implied by the spec but not covered by task tests. This aims to catch edge cases missed in initial testing. [RELEASE-NOTES.md:39-39]()

**Brainstorming:**
- **Intent-Driven Brainstorming**: Brainstorming now prioritizes understanding user intent before proposing features, reflecting it back for correction. Approval is tied to the actual design and planning stages, preventing premature scaffolding. [RELEASE-NOTES.md:43-43]()

**Code Review:**
- **Behavioral Judgment**: Reviewers now judge behavior not explicitly mentioned in the spec based on reasonable user expectations, preventing "Minor" classifications for crashes on unnamed inputs. A "Declined to judge" list allows the session to decide on skipped items. [RELEASE-NOTES.md:47-47]()
- **`BASE_SHA` Alternative**: The multi-commit `BASE_SHA` now uses `git merge-base origin/main HEAD` to correctly identify the branch point, avoiding phantom deletions. [RELEASE-NOTES.md:48-48]()

**Test-Driven Development:**
- **Project-Wide Test Suite**: The skill now mandates running the project's full test command and reporting all failures by name, including those not directly caused by the current task. This prevents isolated test files from hiding broader issues. [RELEASE-NOTES.md:52-52]()

**Subagent-Driven Development:**
- **Plan-Specific Workspaces**: Workspaces are no longer shared by plans with the same basename (e.g., `docs/alpha/plan.md` and `docs/beta/plan.md`). Each workspace now records its owning plan, and collisions result in a new directory. Existing workspaces are adopted in place. [RELEASE-NOTES.md:56-56]()
- **`review-package` Validation**: `review-package` now rejects empty or non-descendant `BASE..HEAD` ranges (exit 3), preventing "clean" reviews of nothing. [RELEASE-NOTES.md:58-58]()
- **Nested Subagent Controller (Claude Code)**: On Claude Code, the controller can optionally run as a nested subagent on a mid-tier model, reducing cost and wall clock time. This is opt-in. [RELEASE-NOTES.md:59-59]()

**New Harness Support:**
- **OpenCode 2.0.4+**: Supported alongside V1. Skills register via V2's native API, and the bootstrap persists across continuations, restarts, forks, and compaction. Child sessions no longer receive the controller's bootstrap. [RELEASE-NOTES.md:62-62]()
- **Muse**: Added native plugin manifest and `SessionStart` hook. Installation via `muse plugins install ./` and `muse plugins approve superpowers`. [RELEASE-NOTES.md:63-63]()
- **Qwen Code**: Added to install documentation: `qwen extensions install obra/superpowers`. [RELEASE-NOTES.md:64-64]()

**Fixes:**
- **Executable Bits Stripping**: Skills now invoke bundled scripts through their interpreter (e.g., `bash scripts/foo.sh`, `node render-graphs.js`) to ensure functionality even when packagers strip executable bits. SDD helpers also use this method. [RELEASE-NOTES.md:67-67]()

**Sources:** [RELEASE-NOTES.md:20-68]()

---

## v6.3.x Series (August 2026)

The v6.3.x series focuses on expanding the harness ecosystem and refining the efficiency of the Subagent-Driven Development (SDD) and Brainstorming workflows.

### v6.3.0 (2026-08-12)

**Harness Support Expansion:**
- **Devin CLI**: Native support via `devin plugins install obra/superpowers`. Skills now auto-trigger at session start. [RELEASE-NOTES.md:7-7]()
- **Hermes Agent**: Skills register with Hermes' native loader, with the bootstrap loading on the first turn. [RELEASE-NOTES.md:8-8]()
- **Grok Build CLI**: Added to official installation documentation. [RELEASE-NOTES.md:9-9]()

**Brainstorming Scalability:**
- **Tiered Ceremony**: Brainstorming now classifies requests as **spike**, **bounded**, or **architectural**. Small tasks skip the two-document ritual (Design + Spec) while maintaining a mandatory human approval gate before implementation. [RELEASE-NOTES.md:13-13]()

**Subagent-Driven Development (SDD) Refinements:**
- **Conflict Resolution**: Controllers no longer stall on non-catastrophic plan conflicts or ambiguities. They record a ruling in the ledger and continue; only destructive or irreversible actions trigger a human stop. [RELEASE-NOTES.md:17-17]()
- **Batch Dispatching**: Small tasks of similar shape are now batched into a single subagent dispatch, significantly reducing costs for micro-task plans. [RELEASE-NOTES.md:19-19]()
- **Spec-Aware SDD**: Plans now carry a `Spec:` pointer. SDD reads the design specification at setup to resolve conflicts against the original intent rather than guessing. [RELEASE-NOTES.md:21-21]()
- **Subagent Recursion Prevention**: Implementers and reviewers are now restricted from spawning their own subagents to prevent duplicate review loops. [RELEASE-NOTES.md:20-20]()

**Codex Enhancements:**
- **Event-Driven Waits**: Subagent waits in Codex are now event-driven instead of poll-heavy. [RELEASE-NOTES.md:26-26]()
- **Model Pinning**: Spawns now explicitly pin the model and reasoning effort. [RELEASE-NOTES.md:26-26]()

**Safety & Fixes:**
- **Worktree Safety**: `git worktree remove` no longer uses `--force` by default. If untracked files exist, the skill stops and identifies the files for the user. [RELEASE-NOTES.md:30-30]()
- **Cross-Platform Fixes**: `render-graphs.js` fixed for Windows; Hermes manifest added to `bump-version.sh`. [RELEASE-NOTES.md:34-36]()

**Sources:** [RELEASE-NOTES.md:3-38]()

---

## v6.2.x Series (July 2026)

### v6.2.0 (2026-07-23)

**Plan-Scoped Workspaces:**
- **Isolation**: The SDD workspace moved from a generic `.superpowers/sdd/` to a plan-specific directory: `.superpowers/sdd/<plan-basename>/`. This prevents "ledger contamination" where a new plan might read the progress of a previous one. [RELEASE-NOTES.md:48-48]()
- **Lifecycle Management**: Workspaces are now deleted once the final review is clean, relying on Git history as the durable record. [RELEASE-NOTES.md:48-48]()

**Review-Fix Loop Redesign:**
- **Resume Semantics**: Fix rounds now use "resume-the-implementer" semantics rather than fresh dispatches. [RELEASE-NOTES.md:49-49]()
- **Scoped Re-review**: Introduced `re-review-prompt.md` to ensure reviewers focus only on the fixes rather than re-evaluating the entire task. [RELEASE-Notes.md:49-49]()

**Skill Compression Campaign:**
- **Prose Removal**: Removed "Bottom Line," "Key Principles," and persuasive prose across the library to reduce token overhead. Load-bearing arguments were moved into "Common Rationalizations" tables. [RELEASE-NOTES.md:53-59]()
- **TDD Evolution**: `testing-anti-patterns.md` was renamed to `writing-good-tests.md`, focusing on falsifiability and behavior-based testing over text-matching. [RELEASE-NOTES.md:55-55]()

**Windows Session Bootstrapping:**
- **Git Bash Dispatch**: The `SessionStart` hook now explicitly declares `shell: "bash"`. This allows Claude Code (≥ 2.1.81) to resolve Git for Windows directly, bypassing PowerShell and `cmd.exe` quoting issues. [RELEASE-NOTES.md:62-62]()

**Sources:** [RELEASE-NOTES.md:42-66]()

---

## v6.1.x Series (July 2026)

### v6.1.1 (2026-07-02)

**Codex Hook Resolution:**
- **Explicit Hook Declaration**: The Codex manifest now explicitly declares `hooks: {}` to prevent auto-discovery from falling back to Claude Code's `hooks.json`. [RELEASE-NOTES.md:7-7]()
- **Dead Code Removal**: Deleted `hooks/session-start-codex` as Codex transitioned to native skill discovery. [RELEASE-NOTES.md:8-8]()

**Packaging Automation:**
- **`package-codex-plugin.sh`**: A new maintainer script for building deterministic Codex "portal" archives, normalizing timestamps and OpenAI metadata. [RELEASE-NOTES.md:12-12]()

**Sources:** [RELEASE-NOTES.md:3-13]()

### v6.1.0 (2026-06-30)

**Token Cost Optimization:**
- **Bootstrap Compression**: The `using-superpowers` bootstrap was trimmed. Graphviz diagrams were replaced with prose to save tokens. [RELEASE-NOTES.md:20-20]()

**Harness Changes:**
- **Gemini CLI EOL**: Support for Gemini CLI was removed following its end-of-life. [RELEASE-NOTES.md:30-31]()
- **Codex Marketplace**: Added `.agents/plugins/marketplace.json` for direct Codex installation. [RELEASE-NOTES.md:25-25]()

**Sources:** [RELEASE-NOTES.md:14-31]()

---

## v6.0.x Series (June 2026)

### v6.0.0 (2026-06-16)

**SDD Rewrite:**
- **Consolidated Reviewers**: Merged `spec-reviewer-prompt.md` and `code-quality-reviewer-prompt.md` into `task-reviewer-prompt.md`. [RELEASE-NOTES.md:53-56]()
- **New Harnesses**: Added support for Kimi Code, Pi, and Antigravity (`agy`). [RELEASE-NOTES.md:68-70]()

**Sources:** [RELEASE-NOTES.md:32-71]()

---

## v5.0.0 (2026-03-09)

### Visual Brainstorming Companion
Introduced a browser-based companion for brainstorming sessions to display mockups and diagrams.

**Visual Companion Architecture:**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["\"I want to brainstorm a UI\""]
    end

    subgraph "Code Entity Space"
        SkillEntity["skills/brainstorming/SKILL.md"]
        ServerScript["skills/brainstorming/scripts/server.cjs"]
        VisualDoc["skills/brainstorming/visual-companion.md"]
        InfoFile["$SCREEN_DIR/state/.server-info"]
    end

    UserPrompt --> SkillEntity
    SkillEntity -->|Invokes| ServerScript
    ServerScript -->|Writes URL to| InfoFile
    SkillEntity -->|References| VisualDoc
```

**Sources:** [RELEASE-NOTES.md:137-145](), [RELEASE-NOTES.md:29-29]()

---

## v2.0.0 (2025-10-12)

### Repository Separation
Transformed Superpowers into a lightweight shim that clones a dedicated skills repository into `~/.config/superpowers/skills/`.

**Plugin Bootstrapping Flow:**

```mermaid
graph TD
    subgraph "Code Entity Space"
        PluginShim[".claude-plugin/plugin.json"]
        InitScript["lib/initialize-skills.sh"]
        HookScript["hooks/session-start"]
        LocalRepo["~/.config/superpowers/skills/"]
        PolyglotWrapper["hooks/run-hook.cmd"]
    end

    PluginShim -->|Defines Metadata| InitScript
    InitScript -->|Clones/Updates| LocalRepo
    HookScript -->|Injects Context from| LocalRepo
    PolyglotWrapper -->|Executes| HookScript
```

**Sources:** [RELEASE-NOTES.md:774-915](), [.claude-plugin/plugin.json:1-13](), [hooks/run-hook.cmd:1-46]()

---

## Version Metadata Summary

| Version | Release Date | Primary Focus |
|---------|--------------|---------------|
| v7.0.2  | 2026-11-03   | Brainstorming Question Tuning & Cross-Harness Bootstrap Fixes |
| v7.0.1  | 2026-10-21   | Retuned Brainstorming & Compaction Survival |
| v7.0.0  | 2026-10-09   | Intent-Driven Brainstorming & Antigravity Support |
| v6.4.2  | 2026-09-25   | Leaner Writing Plans |
| v6.4.1  | 2026-09-18   | Diagnosing Superpowers, Native Execution, OpenCode/Muse/Qwen Support |
| v6.3.0  | 2026-08-12   | Devin/Hermes Support & SDD Efficiency |
| v6.2.0  | 2026-07-23   | Plan-Scoped Workspaces & Windows Fixes |
| v6.1.1  | 2026-07-02   | Codex Hook Fixes & Packaging |
| v6.1.0  | 2026-06-30   | Token Optimization & Gemini EOL |
| v6.0.0  | 2026-06-16   | SDD Rewrite & New Harnesses |
| v5.1.0  | 2026-04-30   | Legacy Removal & Worktree Safety |
| v5.0.0  | 2026-03-09   | Visual Companion & Review Loops |
| v2.0.0  | 2025-10-12   | Repository Separation |

**Sources:** [RELEASE-NOTES.md:1-52](), [.claude-plugin/plugin.json:4-4]()

---

# Page: Design Specs and Plans Archive

# Design Specs and Plans Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/plans/2025-11-22-opencode-support-implementation.md](docs/plans/2025-11-22-opencode-support-implementation.md)
- [docs/plans/2026-01-17-visual-brainstorming.md](docs/plans/2026-01-17-visual-brainstorming.md)
- [docs/superpowers/specs/2026-01-22-document-review-system-design.md](docs/superpowers/specs/2026-01-22-document-review-system-design.md)
- [docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md](docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md)
- [docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md](docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md)
- [docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md](docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md)

</details>



This page serves as a technical guide to the `docs/superpowers/specs` and `docs/superpowers/plans` directories, which contain the historical design records and implementation plans for major subsystems within the Superpowers codebase. These documents capture the architectural rationale, data flows, and evolution of Subagent-Driven Development (SDD), the visual brainstorming companion, Git worktree isolation, diagnostic tools, and platform neutrality mechanisms.

Sources:
*   `docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md` [docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md:1-25]()
*   `docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md` [docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md:1-50]()

## Subagent-Driven Development (SDD) Design Evolution

The `docs/superpowers/specs` directory houses specifications detailing the Subagent-Driven Development (SDD) lifecycle. Key designs focus on cost optimization, robust review loops, plan-scoped workspaces, and scoped fix cycles.

### Strict-Cost SDD Design and Scoped Workspaces

The strict-cost design specifies an experimental cost-reduction model for plan execution while preserving output quality. It targets cost drivers such as the controller, implementers, and task reviewers, operating under the principle of "cheapen mechanics, never judgment". 

To prevent subagents from adopting stale or foreign ledger entries across sessions, the plan-scoped workspace evaluation introduced plan-scoped progress tracking. Each plan maintains its own execution ledger inside a dedicated directory path (`.superpowers/sdd/<plan-name>/progress.md`).

### SDD Fix-Loop Redesign

The SDD fix-loop redesign spec (`docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md`) establishes deterministic mechanics for handling review failures:
*   **Resume in Place**: The original implementer fixes review findings directly by being resumed in place, maintaining task context `[docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:37-39]()`.
*   **Scoped Re-Reviews**: Re-reviews evaluate specific deltas using `review-package FIX_BASE HEAD` rather than validating the entire codebase `[docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:40-41]()`.
*   **Circuit Breaker**: Enforces a five-round fix limit (three resumes on the initial model tier, followed by two fresh dispatches on an advanced model tier) `[docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:41-42]()`.

### Diagram: SDD Workflow and Fix Loop Code Entity Mapping

```mermaid
graph TD
    Start["Start_SDD_Session"] --> CheckPlan["Check_Plan_Active"]
    CheckPlan --> Workspace["Create_Plan_Scoped_Workspace"]
    Workspace --> InitLedger["Initialize_.superpowers/sdd/progress.md"]
    InitLedger --> Dispatch["Dispatch_Implementer_Task"]
    Dispatch --> Review["Run_Review_Package"]
    Review --> Verdict{"Verdict_Failed"}
    Verdict -- Yes --> FixLoop["Fix_Loop_Resume_In_Place"]
    FixLoop --> Review
    Verdict -- No --> NextTask["Proceed_To_Next_Task"]

    subgraph "Code Entity Space"
        spec_reviewer["skills/brainstorming/spec-document-reviewer-prompt.md"]
        plan_reviewer["skills/writing-plans/plan-document-reviewer-prompt.md"]
        skills_core["lib/skills-core.js"]
    end

    Review -.-> spec_reviewer
    Review -.-> plan_reviewer
    Workspace -.-> skills_core
```

Sources:
*   `docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md` [docs/superpowers/specs/2026-07-15-sdd-fix-loop-redesign-design.md:1-120]()

## Visual Brainstorming Companion

The visual brainstorming companion provides an interactive browser display alongside terminal conversations during brainstorming sessions (`docs/plans/2026-01-17-visual-brainstorming.md`) [docs/plans/2026-01-17-visual-brainstorming.md:1-10]().

### Non-Blocking Refactor Architecture

The refactor spec (`docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md`) transitions the system from a blocking `TaskOutput` feedback loop to a non-blocking browser display model:
*   **Removal of `wait-for-feedback.sh`**: Eliminated entirely in favor of an append-only `.events` interaction stream `[docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md:32-35]().`
*   **Per-Screen Event Stream (`.events`)**: The server (`lib/brainstorm-server/index.js`) appends user interaction events as JSON lines to `$SCREEN_DIR/.events`, which Claude reads during subsequent conversational turns `[docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md:37-53]()`.

### Visual Companion Auth Hardening Design

Security enhancements in `docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md` [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:1-50]() introduce:
*   **Bootstrap Keyed Loads**: `GET /?key=<token>` sets an `HttpOnly` session cookie and sanitizes query parameters `[docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:70-81]()`.
*   **WebSocket Origin Validation**: Upgrade requests enforce matching `Origin` and `Host` validation headers `[docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:94-121]()`.
*   **Path Containment**: Uses `fs.realpathSync` to guarantee served static assets reside strictly within `CONTENT_DIR` `[docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:138-149]()`.

### Diagram: Visual Brainstorming Server and Event Data Flow Mapping

```mermaid
graph TD
    Claude["Claude_Write_HTML"] --> WriteHTML["Write_SCREEN_FILE"]
    WriteHTML --> Chokidar["chokidar.watch_index.js"]
    Chokidar --> ClearEvents["Clear_Events_File"]
    Chokidar --> ReloadWS["WebSocket_Reload_helper.js"]
    ReloadWS --> Browser["Browser_Interactive_Display"]
    Browser --> UserClick["User_Click_Choice"]
    UserClick --> WSServer["WebSocket_Server_index.js"]
    WWS_Server --> AppendEvents["Append_JSON_Line_.events"]
    AppendEvents --> ReadEvents["Claude_Read_Events_Next_Turn"]

    subgraph "Code Entity Space"
        server_idx["lib/brainstorm-server/index.js"]
        helper_js["lib/brainstorm-server/helper.js"]
        frame_tpl["lib/brainstorm-server/frame-template.html"]
    end

    Chokidar -.-> server_idx
    ReloadWS -.-> helper_js
    UserClick -.-> frame_tpl
```

Sources:
*   `docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md` [docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md:1-127]()
*   `docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md` [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:1-189]()
*   `docs/plans/2026-01-17-visual-brainstorming.md` [docs/plans/2026-01-17-visual-brainstorming.md:1-140]()

## Document Review System

The document review system specification (`docs/superpowers/specs/2026-01-22-document-review-system-design.md`) defines two checkpoints in the core workflow:
*   **Spec Document Review**: Executed after brainstorming via `skills/brainstorming/spec-document-reviewer-prompt.md` to verify completeness and YAGNI compliance `[docs/superpowers/specs/2026-01-22-document-review-system-design.md:14-17]()`.
*   **Plan Document Review**: Executed chunk-by-chunk after plan generation via `skills/writing-plans/plan-document-reviewer-prompt.md` to ensure spec alignment and clean task decomposition `[docs/superpowers/specs/2026-01-22-document-review-system-design.md:45-50]()`.

Sources:
*   `docs/superpowers/specs/2026-01-22-document-review-system-design.md` [docs/superpowers/specs/2026-01-22-document-review-system-design.md:1-136]()

## Platform Neutrality and Shared Core Modules

Platform neutrality is achieved by separating core parsing and discovery logic from per-harness shims. As detailed in `docs/plans/2025-11-22-opencode-support-implementation.md`, `lib/skills-core.js` provides centralized utilities across harnesses:
*   `extractFrontmatter(filePath)`: Parses YAML frontmatter headers from skill documentation files `[docs/plans/2025-11-22-opencode-support-implementation.md:30-76]()`.
*   `findSkillsInDir(dir, sourceType, maxDepth)`: Recursively scans directories for `SKILL.md` entities `[docs/plans/2025-11-22-opencode-support-implementation.md:116-151]()`.
*   `resolveSkillPath(skillName, superpowersDir, personalDir)`: Resolves paths while enforcing shadowing rules where personal skills override built-in superpowers `[docs/plans/2025-11-22-opencode-support-implementation.md:190-222]()`.

Sources:
*   `docs/plans/2025-11-22-opencode-support-implementation.md` [docs/plans/2025-11-22-opencode-support-implementation.md:1-1095]()

## Diagnostics, Evaluation, and Session Analysis

The diagnostics infrastructure spans automated compliance benchmarks and post-mortem session analyzers.

*   **Drill Evaluation Lift (`evals/`)**: Migrated the `obra/drill` benchmark suite into `evals/`, driving real `tmux` sessions with simulated LLM actors and verifiers against scenario definitions (`docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md`) `[docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md:1-18]()`.
*   **Diagnosing Superpowers (`diagnosing-superpowers`)**: Established via `docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md` as a core skill for parsing session transcripts, tracking prompt/trigger behavior, gathering harness identity records, and assembling scrubbed diagnostic bundles for bug reporting `[docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md:1-48]()`.

Sources:
*   `docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md` [docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md:1-247]()
*   `docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md` [docs/superpowers/specs/2026-08-27-diagnosing-superpowers-design.md:1-150]()

---

# Page: Visual Companion Server Internals

# Visual Companion Server Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brainstorming/scripts/server.cjs](skills/brainstorming/scripts/server.cjs)
- [skills/brainstorming/scripts/start-server.sh](skills/brainstorming/scripts/start-server.sh)
- [tests/brainstorm-server/server.test.js](tests/brainstorm-server/server.test.js)

</details>



This page provides a high-level overview of the Visual Companion Server, a zero-dependency Node.js server that powers the brainstorming skill's interactive UI [skills/brainstorming/scripts/server.cjs:1-10](). It details the server's architecture, its communication protocols, and how it manages content and user interaction. For in-depth technical specifications, refer to the linked child pages.

The server is designed to be lightweight and self-contained, providing a robust and secure environment for displaying dynamic content and receiving feedback from the user. It handles its own HTTP and WebSocket communication, session management, and content rendering without relying on external frameworks [skills/brainstorming/scripts/server.cjs:1-81]().

Sources:
- skills/brainstorming/scripts/server.cjs
- skills/brainstorming/scripts/start-server.sh

## Server Startup and Shutdown

The Visual Companion Server is launched and managed by shell scripts, primarily `start-server.sh` and `stop-server.sh`. These scripts handle the server's lifecycle, including setting up session directories, managing port binding, and ensuring proper shutdown [skills/brainstorming/scripts/start-server.sh:1-216]().

The `start-server.sh` script [skills/brainstorming/scripts/start-server.sh:1-216]() parses command-line arguments to configure the server, such as specifying a project directory for persistent session files, binding host, and idle timeout [skills/brainstorming/scripts/start-server.sh:29-64](). It determines whether to run the server in the foreground or background, adapting to different environments like Codex CI or Windows-like shells [skills/brainstorming/scripts/start-server.sh:97-107](). It also sets up a unique session directory [skills/brainstorming/scripts/start-server.sh:114-131]() and creates a `server-instance-id` file [skills/brainstorming/scripts/start-server.sh:136-149]() containing details about the running server. The server attempts to reuse a previously bound port and session key if available, ensuring continuity across restarts [skills/brainstorming/scripts/server.cjs:89-98]().

For a detailed explanation of CLI flags, session directories, port binding, and background/foreground operation, see [Server Startup and Shutdown](#11.1).

Sources:
- skills/brainstorming/scripts/start-server.sh
- skills/brainstorming/scripts/server.cjs

## HTTP, WebSocket, and Auth Layer

The Visual Companion Server implements its own HTTP and WebSocket communication layers. It does not rely on external libraries for these protocols, instead providing a hand-rolled implementation of RFC 6455 for WebSocket framing [skills/brainstorming/scripts/server.cjs:6-81]().

### WebSocket Protocol Implementation

```mermaid
graph TD
    A["ClientSendsWebSocketUpgradeRequest"] --> B{"ServerReceivesRequest"};
    B --> C{"ValidateSecWebSocketKey"};
    C -- "InvalidKey" --> D["HTTP400BadRequest"];
    C -- "ValidKey" --> E{"ComputeSecWebSocketAccept"};
    E --> F["ServerSends101SwitchingProtocols"];
    F --> G["WebSocketConnectionEstablished"];
    G -- "ClientSendsData" --> H{"DecodeFrame"};
    H -- "MaskedPayload" --> I["UnmaskPayload"];
    I --> J["ProcessMessage"];
    J -- "ServerSendsData" --> K{"EncodeFrame"};
    K --> L["SendEncodedFrame"];
    G -- "ClientSendsCloseFrame" --> M["ServerClosesConnection"];
    G -- "IdleTimeoutOrOwnerDeath" --> M;
```
Title: "WebSocket Connection Flow"

Sources:
- skills/brainstorming/scripts/server.cjs

The server handles various HTTP endpoints for serving static assets and the main companion page [skills/brainstorming/scripts/server.cjs:153-176](). Authentication is managed through a session key, which is passed as a query parameter (`?key=`) in the initial URL and then mirrored into a cookie for subsequent requests and WebSocket communication [skills/brainstorming/scripts/server.cjs:115-122](). This mechanism ensures secure communication and defeats DNS rebinding attacks. The server also includes idle and owner-death watchdogs to automatically shut down the server when it's no longer needed [skills/brainstorming/scripts/server.cjs:113-114]().

For a deep dive into the RFC 6455 framing, endpoints, session key/cookie authentication, origin checks, and watchdog mechanisms, see [HTTP, WebSocket, and Auth Layer](#11.2).

Sources:
- skills/brainstorming/scripts/server.cjs

## Content Rendering and Event Feedback

The server is responsible for rendering the visual companion's UI and providing a feedback mechanism for events. It uses template assets and client-side helpers to construct the user interface [skills/brainstorming/scripts/server.cjs:159-176]().

The server watches for changes in content fragments within the session directory [skills/brainstorming/scripts/server.cjs:102-104](). When changes are detected, it debounces updates and broadcasts a reload signal to connected WebSocket clients, ensuring the UI is always up-to-date [tests/brainstorm-server/server.test.js:1-48](). User interactions and other events from the client are sent back to the server via a JSONL (JSON Lines) feedback loop, which is written to an `events.jsonl` file within the session's state directory.

For more details on template rendering, content watching, debouncing, reload broadcasts, and the `events.jsonl` feedback loop, see [Content Rendering and Event Feedback](#11.3).

Sources:
- skills/brainstorming/scripts/server.cjs
- tests/brainstorm-server/server.test.js

---

# Page: Server Startup and Shutdown

# Server Startup and Shutdown

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brainstorming/scripts/server.cjs](skills/brainstorming/scripts/server.cjs)
- [skills/brainstorming/scripts/start-server.sh](skills/brainstorming/scripts/start-server.sh)
- [skills/brainstorming/scripts/stop-server.sh](skills/brainstorming/scripts/stop-server.sh)
- [tests/brainstorm-server/lifecycle.test.js](tests/brainstorm-server/lifecycle.test.js)
- [tests/brainstorm-server/server.test.js](tests/brainstorm-server/server.test.js)
- [tests/brainstorm-server/stop-server.test.sh](tests/brainstorm-server/stop-server.test.sh)

</details>



This page documents the server startup and shutdown subsystem for the Superpowers visual brainstorming companion (`skills/brainstorming/scripts/server.cjs`, `start-server.sh`, and `stop-server.sh`). Its scope covers CLI flags, session directory layouts, port binding and fallback resolution, authentication token persistence, owner PID resolution, background vs. foreground execution modes, and PID-ownership safety during termination.

---

## 1. Overview of Server Lifecycle Management

Server lifecycle management for the visual brainstorming companion is divided between a Node.js server core (`skills/brainstorming/scripts/server.cjs`) and two orchestration shell scripts (`skills/brainstorming/scripts/start-server.sh` and `skills/brainstorming/scripts/stop-server.sh`). These components cooperate to establish an isolated runtime environment, bind network ports safely, authenticate local or remote clients via cryptographic session tokens, and ensure processes terminate cleanly without leaking resources or signaling unrelated system processes.

Sources: `skills/brainstorming/scripts/start-server.sh:1-197]`, `skills/brainstorming/scripts/stop-server.sh:1-121]`, `skills/brainstorming/scripts/server.cjs:83-152]`

---

## 2. `start-server.sh` — Launching the Brainstorm Server

### 2.1. Purpose and Parameterization

`start-server.sh` initializes the runtime session, selects or creates the session directory, resolves bind ports, handles daemonization or foreground execution, and emits connection metadata as JSON `[skills/brainstorming/scripts/start-server.sh:1-64]`.

Supported CLI flags include:
- `--project-dir <path>`: Stores session files under `<path>/.superpowers/brainstorm/` instead of `/tmp`, ensuring persistence across server restarts `[skills/brainstorming/scripts/start-server.sh:31-34]`.
- `--host <bind-host>`: Specifies the network interface to bind (default `127.0.0.1`, or `0.0.0.0` for containers) `[skills/brainstorming/scripts/start-server.sh:35-38]`.
- `--url-host <host>`: Overrides the hostname reported in the connection JSON `[skills/brainstorming/scripts/start-server.sh:39-42]`.
- `--idle-timeout-minutes <n>`: Configures automatic shutdown after `n` minutes of inactivity `[skills/brainstorming/scripts/start-server.sh:43-46]`.
- `--open`: Sets `BRAINSTORM_OPEN=1` to auto-open the browser upon initial screen push `[skills/brainstorming/scripts/start-server.sh:47-50]`.
- `--foreground` / `--no-daemon`: Forces foreground execution in the current terminal `[skills/brainstorming/scripts/start-server.sh:51-54]`.
- `--background` / `--daemon`: Forces background execution, overriding automatic foreground heuristics `[skills/brainstorming/scripts/start-server.sh:55-58]`.

Sources: `skills/brainstorming/scripts/start-server.sh:1-64]`

### 2.2. Session Directory Structure and File Layout

Unique session directories are created using process ID and timestamp components: `SESSION_ID="$$-$(date +%s)"` `[skills/brainstorming/scripts/start-server.sh:114]`. Under persistent mode (`--project-dir`), the path resolves to `${PROJECT_DIR}/.superpowers/brainstorm/${SESSION_ID}`; otherwise it defaults to `/tmp/brainstorm-${SESSION_ID}` `[skills/brainstorming/scripts/start-server.sh:116-124]`.

The directory layout includes:
- `${SESSION_DIR}/content/`: Stores HTML fragments and assets pushed by agents `[skills/brainstorming/scripts/start-server.sh:132]`.
- `${SESSION_DIR}/state/server.pid`: Contains the PID of the running Node.js server `[skills/brainstorming/scripts/start-server.sh:127]`.
- `${SESSION_DIR}/state/server-instance-id`: Holds a cryptographic random string serving as a per-start instance identifier for PID verification `[skills/brainstorming/scripts/start-server.sh:129]`, `[skills/brainstorming/scripts/start-server.sh:135-141]`.
- `${SESSION_DIR}/state/server.log`: Captures stdout and stderr from `server.cjs` `[skills/brainstorming/scripts/start-server.sh:128]`.
- `.last-port` and `.last-token`: Stored in persistent `.superpowers/brainstorm/` to maintain stable ports and authentication tokens across restarts `[skills/brainstorming/scripts/start-server.sh:120-121]`.

Sources: `skills/brainstorming/scripts/start-server.sh:113-142]`

### 2.3. Port Binding and Fallback Resolution

Port selection is handled in `skills/brainstorming/scripts/server.cjs` via `preferredPort()` `[skills/brainstorming/scripts/server.cjs:89-98]`. The resolution order is:
1. `BRAINSTORM_PORT` environment variable `[skills/brainstorming/scripts/server.cjs:90]`.
2. The port recorded in `BRAINSTORM_PORT_FILE` (`.last-port`) if valid `[skills/brainstorming/scripts/server.cjs:91-96]`.
3. A random high port between `49152` and `65535` generated via `randomPort()` `[skills/brainstorming/scripts/start-server.sh:5]`, `[skills/brainstorming/scripts/server.cjs:86]`.

Sources: `skills/brainstorming/scripts/server.cjs:83-98]`, `skills/brainstorming/scripts/start-server.sh:1-10]`

### 2.4. Owner PID Resolution and Background vs. Foreground Execution

To prevent zombie or orphaned processes, `start-server.sh` inspects the process tree to identify the harness owner PID (`OWNER_PID`) `[skills/brainstorming/scripts/start-server.sh:153-159]`. On Windows-like shells (`msys`, `cygwin`, `mingw`), POSIX PIDs are hidden from Node.js, so `OWNER_PID` is cleared to disable the owner-death watchdog, relying solely on idle timeouts `[skills/brainstorming/scripts/start-server.sh:82-95]`, `[skills/brainstorming/scripts/start-server.sh:161-167]`.

Environment auto-foreground triggers apply when running under `CODEX_CI` or Windows shells, where detached/background processes are prematurely reaped `[skills/brainstorming/scripts/start-server.sh:97-107]`. If foreground mode is active, the script invokes `node server.cjs` directly and waits; otherwise, it uses `nohup` and `disown` to run in the background while tailing the log for the `server-started` signal `[skills/brainstorming/scripts/start-server.sh:170-197]`.

Sources: `skills/brainstorming/scripts/start-server.sh:82-197]`

---

## 3. `stop-server.sh` — Terminating the Server Safely

### 3.1. Purpose and PID Ownership Safety

`stop-server.sh` terminates a running server instance based on its session directory `[skills/brainstorming/scripts/stop-server.sh:1-14]`. A primary hazard in automated server shutdown is PID recycling—where a stale `server.pid` file references an unrelated process after a system reboot or PID wrap-around.

To prevent signaling wrong processes, `stop-server.sh` implements strict validation via `is_brainstorm_server()` `[skills/brainstorming/scripts/stop-server.sh:65-71]`:
1. Checks if the PID is alive using `kill -0` `[skills/brainstorming/scripts/stop-server.sh:66]`.
2. Reads the expected instance ID from `${SESSION_DIR}/state/server-instance-id` `[skills/brainstorming/scripts/stop-server.sh:26-32]`, `[skills/brainstorming/scripts/stop-server.sh:67]`.
3. Verifies via `/proc/<pid>/cmdline` or `ps` command-line inspection that the process command includes the matching `--brainstorm-server-id=<expected>` argument `[skills/brainstorming/scripts/stop-server.sh:34-61]`, `[skills/brainstorming/scripts/stop-server.sh:68]`.

If validation fails, the stale PID file is removed and status `stale_pid` is returned without signaling the process `[skills/brainstorming/scripts/stop-server.sh:76-83]`.

Sources: `skills/brainstorming/scripts/stop-server.sh:1-121]`, `tests/brainstorm-server/stop-server.test.sh:1-183]`

### 3.2. Graceful Shutdown and Escalation

When PID ownership is confirmed:
1. Sends `SIGTERM` (`kill "$pid"`) `[skills/brainstorming/scripts/stop-server.sh:86]`.
2. Polls up to 2 seconds (`20` iterations of `0.1s`) for process exit `[skills/brainstorming/scripts/stop-server.sh:88-94]`.
3. Escalates to `SIGKILL` (`kill -9`) if the process remains active `[skills/brainstorming/scripts/stop-server.sh:96-102]`.
4. Cleans up `server.pid`, `server-instance-id`, and `server.log`, writing a `server-stopped` metadata record `[skills/brainstorming/scripts/stop-server.sh:20-24]`, `[skills/brainstorming/scripts/stop-server.sh:109-110]`.
5. Removes the session directory only if ephemeral (`/tmp/*`); persistent project directories are retained for review `[skills/brainstorming/scripts/stop-server.sh:112-115]`.

Sources: `skills/brainstorming/scripts/stop-server.sh:73-121]`

---

## 4. Architecture and Code Entity Mapping

### 4.1. Server Startup and Termination Flow

```mermaid
flowchart TD
  subgraph "Natural Language & Scripts"
    Start["start-server.sh"]
    Stop["stop-server.sh"]
  end

  subgraph "Code Entity Space"
    ServerJS["skills/brainstorming/scripts/server.cjs"]
    PrefPort["preferredPort()"]
    InitToken["initialToken()"]
    VerifyPID["is_brainstorm_server()"]
  end

  Start -->|"spawns with env"| ServerJS
  ServerJS --> PrefPort
  ServerJS --> InitToken
  Stop -->|"reads server.pid & instance-id"| VerifyPID
  VerifyPID -->|"signals if valid"| ServerJS
```
Sources: `skills/brainstorming/scripts/start-server.sh:1-197]`, `skills/brainstorming/scripts/stop-server.sh:1-121]`, `skills/brainstorming/scripts/server.cjs:83-152]`

### 4.2. Component Interaction Architecture

```mermaid
classDiagram
  class StartServerScript {
    +parse CLI flags
    +SESSION_ID generation
    +PORT_FILE / TOKEN_FILE setup
    +owner PID resolution
    +background vs foreground execution
  }

  class StopServerScript {
    +SESSION_DIR input
    +read_expected_server_id()
    +command_has_server_id()
    +is_brainstorm_server()
    +SIGTERM / SIGKILL escalation
  }

  class ServerCJS {
    +PORT configuration
    +TOKEN authentication
    +HTTP & WebSocket server
    +Content & State directory watcher
  }

  StartServerScript --> ServerCJS : "launches (node server.cjs)"
  StopServerScript --> ServerCJS : "validates & terminates PID"
```
Sources: `skills/brainstorming/scripts/start-server.sh:1-197]`, `skills/brainstorming/scripts/stop-server.sh:1-121]`, `skills/brainstorming/scripts/server.cjs:1-179]`

---

## Sources

- `skills/brainstorming/scripts/start-server.sh`: Lines 1-197
- `skills/brainstorming/scripts/stop-server.sh`: Lines 1-121
- `skills/brainstorming/scripts/server.cjs`: Lines 83-152
- `tests/brainstorm-server/stop-server.test.sh`: Lines 1-183
- `tests/brainstorm-server/branding.test.js`: Lines 1-105

---

# Page: HTTP, WebSocket, and Auth Layer

# HTTP, WebSocket, and Auth Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md](docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md)
- [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md](docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md)
- [skills/brainstorming/scripts/server.cjs](skills/brainstorming/scripts/server.cjs)
- [skills/brainstorming/scripts/start-server.sh](skills/brainstorming/scripts/start-server.sh)
- [tests/brainstorm-server/server.test.js](tests/brainstorm-server/server.test.js)
- [tests/brainstorm-server/ws-protocol.test.js](tests/brainstorm-server/ws-protocol.test.js)

</details>



This page details the implementation of the HTTP and WebSocket server for the Superpowers visual companion, focusing on its hand-rolled RFC 6455 framing, various endpoints, session key and cookie-based authentication, origin checks, and the idle/owner-death watchdogs. The server is a zero-dependency Node.js application (`skills/brainstorming/scripts/server.cjs`) designed for secure local use.

Sources:
* `skills/brainstorming/scripts/server.cjs`
* `docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md`

## WebSocket Protocol Implementation

The visual companion server implements the WebSocket Protocol (RFC 6455) using only Node.js built-in modules (`crypto`, `http`, `fs`, `path`), avoiding external dependencies [skills/brainstorming/scripts/server.cjs:1-4](). This implementation handles the handshake, frame encoding, and frame decoding for text-based communication.

### Handshake

The WebSocket handshake computes a `Sec-WebSocket-Accept` header based on the client's `Sec-WebSocket-Key` [tests/brainstorm-server/ws-protocol.test.js:50-56](). The function `computeAcceptKey(clientKey)` concatenates the client key with the RFC 6455 magic GUID (`258EAFA5-E914-47DA-95CA-C5AB0DC85B11`) and computes a SHA-1 hash encoded in base64 [skills/brainstorming/scripts/server.cjs:8-14]().

```javascript
function computeAcceptKey(clientKey) {
  return crypto.createHash('sha1').update(clientKey + WS_MAGIC).digest('base64');
}
```

Sources:
* `skills/brainstorming/scripts/server.cjs`
* `tests/brainstorm-server/ws-protocol.test.js`

### Frame Encoding (Server to Client)

The function `encodeFrame(opcode, payload)` constructs server-to-client frames [skills/brainstorming/scripts/server.cjs:16-38](). Server frames are unmasked per RFC 6455 [tests/brainstorm-server/ws-protocol.test.js:139-143](). The encoding logic supports three payload length tiers:
*   **Small payloads:** Length less than 126 bytes [skills/brainstorming/scripts/server.cjs:21-25]()
*   **Medium payloads:** Length between 126 and 65535 bytes, using a 16-bit extended length header [skills/brainstorming/scripts/server.cjs:26-30]()
*   **Large payloads:** Length greater than 65535 bytes, using a 64-bit extended length header [skills/brainstorming/scripts/server.cjs:31-35]()

Sources:
* `skills/brainstorming/scripts/server.cjs`

### Frame Decoding (Client to Server)

The function `decodeFrame(buffer)` parses incoming client buffers [skills/brainstorming/scripts/server.cjs:40-81](). Client frames must be masked; unmasked frames throw an error [skills/brainstorming/scripts/server.cjs:49](). The decoder extracts the 4-byte mask key, unmasks the payload via XOR operations, and enforces `MAX_FRAME_PAYLOAD_BYTES` (10 MB) [skills/brainstorming/scripts/server.cjs:10, 49-80]().

Sources:
* `skills/brainstorming/scripts/server.cjs`

### Opcodes

Supported opcodes defined in `OPCODES` are [skills/brainstorming/scripts/server.cjs:8]():
*   `TEXT` (`0x01`): Text data frames
*   `CLOSE` (`0x08`): Connection termination
*   `PING` (`0x09`): Heartbeat ping
*   `PONG` (`0x0A`): Heartbeat pong

Sources:
* `skills/brainstorming/scripts/server.cjs`

### Diagram: WebSocket Framing and Code Entities

```mermaid
graph TD
    Client["ClientBuffer"] --> Decode["decodeFunction: decodeFrame(buffer)"]
    Decode --> CheckMask["CheckMask: masked === true"]
    CheckMask --> Unmask["XORUnmask: data[i] = buffer[...] ^ mask[i % 4]"]
    Unmask --> Parsed["ParsedFrame: { opcode, payload, bytesConsumed }"]

    ServerData["ServerPayload"] --> Encode["encodeFunction: encodeFrame(opcode, payload)"]
    Encode --> BuildHeader["BuildHeader: 2, 4, or 10 byte header"]
    BuildHeader --> Encoded["Buffer.concat([header, payload])"]

    subgraph "Code Entity Space"
      Decode
      Encode
      computeAcceptKey["computeAcceptKey(clientKey)"]
    end
```
**Figure 1: WebSocket Framing Data Flow and Code Mapping**

Sources:
* `skills/brainstorming/scripts/server.cjs`
* `tests/brainstorm-server/ws-protocol.test.js`

## HTTP Server Endpoints

The HTTP server inside `server.cjs` routes incoming requests to deliver UI fragments, static assets, and handle WebSocket upgrade negotiations [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md:37-45]().

### Root Endpoint (`GET /`)
*   When a request includes `?key=<token>`, the server validates the token, sets an `HttpOnly` session cookie, and returns a bootstrap page that saves the key in `sessionStorage` and navigates to bare `/` [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:71-91]().
*   When a request includes a valid session cookie, it serves the active screen HTML or a waiting page if no screen exists [skills/brainstorming/scripts/server.cjs:161-176]().
*   Invalid authentication returns `FORBIDDEN_PAGE` [skills/brainstorming/scripts/server.cjs:178-179]().

### Static Files Endpoint (`GET /files/*`)
*   Serves assets from the session's `content/` directory [docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md:42]().
*   Enforces realpath containment to prevent symlink traversal or directory escape outside `CONTENT_DIR` [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:138-149]().
*   Maps file extensions using `MIME_TYPES` [skills/brainstorming/scripts/server.cjs:153-157]().

Sources:
* `skills/brainstorming/scripts/server.cjs`
* `docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md`
* `docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md`

## Authentication Layer

The companion server uses session keys, `HttpOnly` cookies, and origin validation to secure communication against cross-origin browser threats [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:20-38]().

### Session Key Management
*   The token is loaded from `BRAINSTORM_TOKEN` environment variable, read from `TOKEN_FILE` (with `0o600` permissions), or generated randomly via `crypto.randomBytes(32)` [skills/brainstorming/scripts/server.cjs:124-146]().
*   Persisted across restarts in `.last-token` when `--project-dir` is active [skills/brainstorming/scripts/start-server.sh:120-121]().

### Cookie and Query Auth
*   Cookies are named dynamically using `COOKIE_NAME = 'brainstorm-key-' + PORT` [skills/brainstorming/scripts/server.cjs:151]().
*   Query parameter `?key=` facilitates initial bootstrap loading [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:71-91]().

### Origin Verification
*   WebSocket upgrades check that any provided `Origin` header matches `http://` + `req.headers.host`, defeating DNS rebinding and cross-port browser attacks [docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md:92-123]().

Sources:
* `skills/brainstorming/scripts/server.cjs`
* `skills/brainstorming/scripts/start-server.sh`
* `docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md`

### Diagram: Authentication and Request Flow with Code Mapping

```mermaid
graph TD
    HttpRequest["IncomingHTTPRequest"] --> CheckRoute{RouteMatching}
    CheckRoute -- "GET /?key=<token>" --> ValidateToken["initialToken() & Token Check"]
    ValidateToken --> SetCookie["Set HttpOnly Cookie (COOKIE_NAME)"]
    SetCookie --> ServeBootstrap["Return Bootstrap HTML Page"]
    
    CheckRoute -- "GET / (Cookie Auth)" --> CheckCookie{CookieValid?}
    CheckCookie -- Yes --> ServeScreen["Serve Screen Content or waitingPage()"]
    CheckCookie -- No --> ServeForbidden["Return FORBIDDEN_PAGE"]

    CheckRoute -- "GET /files/*" --> CheckContainment["realpath Containment Check in CONTENT_DIR"]
    CheckContainment --> ServeFile["Serve Static Asset via MIME_TYPES"]

    UpgradeReq["WebSocketUpgradeRequest"] --> CheckAuth["Validate Query Key or Cookie"]
    CheckAuth --> CheckOrigin["Origin Header Matches Host?"]
    CheckOrigin -- Yes --> EstablishWS["Complete WS Handshake & Listen for Messages"]
    CheckOrigin -- No --> RejectWS["Reject Connection (403 Forbidden)"]

    subgraph "Code Entity Space"
      initialToken["initialToken()"]
      waitingPage["waitingPage()"]
      computeAcceptKey["computeAcceptKey()"]
    end
```
**Figure 2: Authentication and Endpoint Routing Architecture**

Sources:
* `skills/brainstorming/scripts/server.cjs`
* `docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md`

## Watchdogs and Lifecycle Management

The server manages its lifetime through active background watchdogs.

### Idle Timeout Watchdog
*   Configured via `--idle-timeout-minutes` in `start-server.sh`, exporting `BRAINSTORM_IDLE_TIMEOUT_MS` [skills/brainstorming/scripts/start-server.sh:14, 43-46, 74-80]().
*   Tracks HTTP and WebSocket activity, shutting down the process upon expiration.

### Owner Process Death Watchdog
*   `start-server.sh` calculates `OWNER_PID` from parent process inspection [skills/brainstorming/scripts/start-server.sh:153-159]().
*   Passed via `BRAINSTORM_OWNER_PID` to `server.cjs` [skills/brainstorming/scripts/start-server.sh:171, 180]().
*   The server polls `ownerPid` periodically and self-terminates if the parent process dies. Disabled on Windows/MSYS2 environments due to namespace incompatibility [skills/brainstorming/scripts/start-server.sh:161-167]().

Sources:
* `skills/brainstorming/scripts/server.cjs`
* `skills/brainstorming/scripts/start-server.sh`

---

# Page: Content Rendering and Event Feedback

# Content Rendering and Event Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md](docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md)
- [skills/brainstorming/scripts/frame-template.html](skills/brainstorming/scripts/frame-template.html)
- [skills/brainstorming/scripts/helper.js](skills/brainstorming/scripts/helper.js)
- [tests/brainstorm-server/branding.test.js](tests/brainstorm-server/branding.test.js)
- [tests/brainstorm-server/helper.test.js](tests/brainstorm-server/helper.test.js)

</details>



This page details the mechanisms by which the Brainstorm Companion server renders HTML content to the client and handles interactive feedback from the user. It covers the `frame-template.html` structure [skills/brainstorming/scripts/frame-template.html:1-176](), the `helper.js` client-side logic for WebSocket communication and UI updates [skills/brainstorming/scripts/helper.js:1-167](), the server's content fragment watching and debouncing, the reload broadcast mechanism, and the JSONL feedback loop for user interactions.

Sources:
* [skills/brainstorming/scripts/frame-template.html]()
* [skills/brainstorming/scripts/helper.js]()
* [docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md]()

## Frame Template and Styling

The Brainstorm Companion uses `skills/brainstorming/scripts/frame-template.html` as a base for all rendered content [skills/brainstorming/scripts/frame-template.html:1-176](). This template provides a consistent visual frame, including:
* **OS-aware theming:** Supports light and dark modes based on the user's operating system preferences via `:root` and `@media (prefers-color-scheme: dark)` [skills/brainstorming/scripts/frame-template.html:23-54]().
* **Header branding and connection status:** Displays the Superpowers branding and a dynamic connection status pill (`.status`) [skills/brainstorming/scripts/frame-template.html:66-99]().
* **Scrollable main content area:** A dedicated container `div` with `id="frame-content"` [skills/brainstorming/scripts/frame-template.html:77]() where dynamic content fragments are injected.
* **CSS helpers:** Provides styles for common UI patterns like options (`.options`, `.option`), cards (`.cards`, `.card`), mockups, and split views [skills/brainstorming/scripts/frame-template.html:108-176]().

Sources:
* [skills/brainstorming/scripts/frame-template.html]()

## Client-Side Logic: `helper.js`

The `skills/brainstorming/scripts/helper.js` script is injected into the rendered HTML and provides client-side functionality for real-time communication and interaction [skills/brainstorming/scripts/helper.js:1-167]().

### WebSocket Communication

The script establishes a WebSocket connection to the server [skills/brainstorming/scripts/helper.js:80](). It handles:
* **Connection management:** Attempts to reconnect using an exponential backoff strategy (`nextReconnectDelay`) [skills/brainstorming/scripts/helper.js:7-9]() bounded by `MIN_RECONNECT_MS` [skills/brainstorming/scripts/helper.js:2]() and `MAX_RECONNECT_MS` [skills/brainstorming/scripts/helper.js:3]().
* **Session key:** Uses a session key retrieved from `sessionStorage` via `sessionKey()` to authenticate the WebSocket connection [skills/brainstorming/scripts/helper.js:25-30]().
* **Status updates:** Updates the UI element `.status` with the current connection state (`connecting`, `connected`, `reconnecting`, `disconnected`) via `setStatus()` [skills/brainstorming/scripts/helper.js:47-59]().
* **Tombstone overlay:** If disconnected for longer than `TOMBSTONE_AFTER_MS` [skills/brainstorming/scripts/helper.js:4](), `showTombstone()` [skills/brainstorming/scripts/helper.js:62-75]() displays a "Companion paused" overlay (`#bs-tombstone`).
* **Reload on recovery:** If recovery occurs after a tombstone, `reloadAfterRecovery()` [skills/brainstorming/scripts/helper.js:37-44]() reloads the page.
* **Server-initiated reload:** Listens for message payloads with `data.type === 'reload'` to trigger `window.location.reload()` [skills/brainstorming/scripts/helper.js:97-101]().

Sources:
* [skills/brainstorming/scripts/helper.js]()
* [tests/brainstorm-server/helper.test.js]()

### Event Feedback Loop

User interactions are captured and sent back to the server via the WebSocket connection:
* **`sendEvent` function:** Serializes event objects to JSON and transmits them [skills/brainstorming/scripts/helper.js:120-127](). If the socket is closed, events are buffered in `eventQueue` [skills/brainstorming/scripts/helper.js:18]() and flushed upon `ws.onopen` [skills/brainstorming/scripts/helper.js:89-90]().
* **Click events:** Listens for clicks on elements matching `[data-choice]` [skills/brainstorming/scripts/helper.js:130-141](), dispatching a `click` event with choice metadata.
* **`window.brainstorm` API:** Exposes programmatic hooks (`window.brainstorm.send` and `window.brainstorm.choice`) [skills/brainstorming/scripts/helper.js:161-164]().
* **Selection tracking:** Manages selection state via `window.toggleSelect` [skills/brainstorming/scripts/helper.js:146-158]().

Sources:
* [skills/brainstorming/scripts/helper.js]()
* [tests/brainstorm-server/helper.test.js]()

### Client-State Machine and Code Entity Architecture

```mermaid
stateDiagram
    direction LR
    [*] --> Initializing
    Initializing --> Connecting: "connect()"
    Connecting --> Connected: "ws.onopen"
    Connecting --> Reconnecting: "ws.onclose"
    Connected --> Reconnecting: "ws.onclose"
    Reconnecting --> Connecting: "setTimeout(connect, reconnectDelay)"
    Reconnecting --> Disconnected: "TOMBSTONE_AFTER_MS elapsed"
    Disconnected --> Connecting: "setTimeout(connect, reconnectDelay)"
    Connected --> Reloading: "ws.onmessage (type === reload)"
    Reloading --> [*]: "window.location.reload()"

    state Reloading {
        Reloading : "reloadAfterRecovery()"
    }
    state Disconnected {
        Disconnected : "showTombstone()"
    }
```
**Diagram: Client Connection State Machine (`helper.js`)**

Sources:
* [skills/brainstorming/scripts/helper.js]()
* [tests/brainstorm-server/helper.test.js]()

## Server-Side Content Management and Feedback Data Flow

The Brainstorm Companion server manages rendering and event loops through file watchers, debouncers, and JSONL persistence.

### Content Containment and Serving
The server resolves active screen HTML fragments located within `CONTENT_DIR` using strict containment rules [docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md:77-85](). If no safe screen file is detected, `waitingPage()` is rendered.

### Events JSONL Feedback Loop
Received WebSocket messages are processed by `server.cjs` and appended to a persistent JSONL feedback log. The coding agent reads this log to interpret user selections.

Sources:
* [skills/brainstorming/scripts/helper.js]()
* [docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md]()

```mermaid
graph TD
    subgraph BrowserClient ["Browser Space (helper.js)"]
        UserAction[UserClick] --> SendEvt["sendEvent()"]
        SendEvt --> WebSocketClient["WebSocket Client"]
        WebSocketClient --> ServerWS["WebSocket Server (server.cjs)"]
        ServerWS --> ReloadMsg["Reload Broadcast"]
        ReloadMsg --> WebSocketClient
        WebSocketClient --> WindowReload["window.location.reload()"]
    end

    subgraph NodeServer ["Server Space (server.cjs)"]
        ServerWS --> LogJSONL["Append to Events JSONL"]
        ContentDir["CONTENT_DIR"] --> FileWatcher["File System Watcher"]
        FileWatcher --> Debouncer["Debounce Timer"]
        Debouncer --> ServerWS
        HTTPServer["HTTP Server"] --> ServeFrame["Serve frame-template.html"]
    end

    subgraph AgentSpace ["Agent Space"]
        Agent[Agent Process] --> ReadJSONL["Read Events JSONL"]
        ReadJSONL --> Agent
        Agent --> WriteHTML["Write HTML Fragment to CONTENT_DIR"]
    end
```
**Diagram: End-to-End Content Rendering and Event Feedback Data Flow**

Sources:
* [skills/brainstorming/scripts/helper.js]()
* [docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md](docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/subagent-driven-development/SKILL.md](skills/subagent-driven-development/SKILL.md)
- [skills/subagent-driven-development/implementer-prompt.md](skills/subagent-driven-development/implementer-prompt.md)
- [skills/subagent-driven-development/re-review-prompt.md](skills/subagent-driven-development/re-review-prompt.md)
- [skills/subagent-driven-development/task-reviewer-prompt.md](skills/subagent-driven-development/task-reviewer-prompt.md)
- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the Superpowers system. It serves as a technical reference for onboarding engineers to understand the relationships between high-level workflow concepts and their underlying code implementations.

## Core System Terms

### Skill
A **Skill** is a modular, reusable unit of AI guidance. Unlike standard prompts, skills are structured documentation following a specific lifecycle (TDD for documentation) and are stored as `SKILL.md` files within the `skills/` directory [skills/subagent-driven-development/SKILL.md:1-4](). Each skill contains frontmatter for discovery and a body defining the process flow [skills/subagent-driven-development/SKILL.md:6-14]().

*   **Implementation:** Defined by the existence of a `SKILL.md` file in a subdirectory of `skills/` [skills/subagent-driven-development/SKILL.md:1-4]().
*   **Discovery:** The system uses the `description` field in the YAML frontmatter to determine when a skill is relevant to the current task [skills/subagent-driven-development/SKILL.md:3-3]().
Sources: [skills/subagent-driven-development/SKILL.md:1-14]()

### The 1% Rule (Mandatory Skill Check)
A core behavioral protocol requiring the AI agent to invoke a skill if there is even a "1% chance" it might apply. This is enforced by the `using-superpowers` meta-skill [skills/using-superpowers/SKILL.md:10-16]().

*   **Logic:** Enforced via the `using-superpowers` skill which establishes the hierarchy of instructions [skills/using-superpowers/SKILL.md:1-4]().
*   **Enforcement:** Agents must announce "Using [skill] to [purpose]" before proceeding [skills/using-superpowers/SKILL.md:20-25]().
Sources: [skills/using-superpowers/SKILL.md:1-25]()

### Subagent-Driven Development (SDD)
A workflow where a "controller" agent delegates individual tasks from an implementation plan to "fresh" subagents. Each subagent has an isolated context to prevent context pollution [skills/subagent-driven-development/SKILL.md:10-12]().

*   **Implementation:** Orchestrated via the `subagent-driven-development` skill [skills/subagent-driven-development/SKILL.md:6-8]().
*   **Plan-Scoped Workspace:** Each plan owns an isolated directory under `<repo-root>/.superpowers/sdd/` generated via `scripts/sdd-workspace` [skills/subagent-driven-development/SKILL.md:113-117]().
*   **Rulings:** Controllers are instructed to provide "Rulings" on ambiguities rather than stalling for human input, unless the action is destructive [skills/subagent-driven-development/SKILL.md:19-25]().
*   **Cost Optimization:** The per-task spec and quality reviews were merged into a single `task-reviewer-prompt.md` to reduce per-dispatch overhead [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:55-58]().
Sources: [skills/subagent-driven-development/SKILL.md:6-25](), [skills/subagent-driven-development/SKILL.md:113-117](), [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:55-58]()

### Hard-Gate
A synchronization point in the workflow that prevents the agent from proceeding to the next phase without explicit user approval.

*   **Example:** The `brainstorming` skill ensures that brainstorming finds out "why you want the thing before proposing features" and ties approval to design and planning stages [README.md:38-43]().
Sources: [README.md:38-43]()

### Spec/Plan Self-Review
Inline self-review checklists used to catch placeholders and inconsistencies before human review.

*   **Brainstorming:** Brainstorming reflects intent back for correction and ties approval to design and planning stages [README.md:38-43]().
*   **Writing Plans:** Plans carry a Review Focus section to catch implied inputs or failure modes not covered by task tests [skills/writing-skills/SKILL.md:95-103]().
Sources: [README.md:38-43](), [skills/writing-skills/SKILL.md:95-103]()

---

## Technical Entities & Components

### Visual Companion
A browser-based tool offered during architectural brainstorming to visualize complex designs via local HTTP and WebSocket event streams.

*   **Implementation:** Operated via server lifecycle scripts (`start-server.sh`, `stop-server.sh`) and visual companion UI assets [skills/brainstorming/visual-companion.md:35-44]().
Sources: [skills/brainstorming/visual-companion.md:35-44]()

### Harness Adaptation Layer
The configuration and tool-mapping logic that allows the core skills library to run on multiple platforms like Claude Code, Codex, Gemini CLI, and Pi.

*   **Platform Specifics:** Platform specific features map generic tool concepts (such as agent dispatches and file operations) to harness-specific primitives using files in `references/` and `.claude-plugin/plugin.json` [skills/using-superpowers/SKILL.md:56-61](), [skills/using-superpowers/references/gemini-tools.md:5-21]().
*   **Version Management:** The plugin adaptation configuration specifies names, descriptions, and tool mappings across environments [skills/using-superpowers/references/gemini-tools.md:5-21]().
Sources: [skills/using-superpowers/SKILL.md:56-61](), [skills/using-superpowers/references/gemini-tools.md:5-21]()

### Session-Start Hook
A mechanism to inject the `using-superpowers` bootstrap at the beginning of a session across supported harnesses.

*   **Implementation:** Triggered via hooks configuration files (`hooks.json`, `plugin.yaml`, or native extension entrypoints).
Sources: [skills/using-superpowers/SKILL.md:1-4]()

---

## Conceptual Architecture Diagrams

### From Workflow Phase to Code Entity
This diagram maps the natural language phases of development to the specific skills and files that govern them.

Title: "Workflow Phase to Code Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Phase"
        P1["Idea/Design Phase"]
        P2["Task Decomposition"]
        P3["Implementation (SDD)"]
        P4["Implementation (Native/Inline)"]
        P5["Completion"]
    end

    subgraph "Code_Entity_Space_(Skills/Files)"
        S1["skills/brainstorming/SKILL.md"]
        S2["skills/writing-plans/SKILL.md"]
        S3["skills/subagent-driven-development/SKILL.md"]
        S4["skills/executing-plans/SKILL.md"]
        S5["skills/finishing-a-development-branch/SKILL.md"]
    end

    P1 -->|"Invokes"| S1
    P2 -->|"Invokes"| S2
    P3 -->|"Invokes"| S3
    P4 -->|"Invokes"| S4
    P5 -->|"Invokes"| S5

    S1 -.->|"Writes Spec"| SpecFile["docs/superpowers/specs/*.md"]
    S2 -.->|"Writes Plan"| PlanFile["docs/superpowers/plans/*.md"]
```
Sources: [README.md:38-43](), [skills/subagent-driven-development/SKILL.md:6-8]()

### Subagent Lifecycle and Review Flow
This diagram maps the logical "Review" concept to the specific prompt files and status codes used during Subagent-Driven Development.

Title: "SDD Review Logic to File Mapping"
```mermaid
graph TD
    subgraph "Logical_Flow"
        Task["Execute Task"]
        Review["Task Review"]
        Fix["Fix Round"]
        Final["Final Review"]
    end

    subgraph "Code_Entity_(Prompts/Tasks)"
        P_IMP["skills/subagent-driven-development/implementer-prompt.md"]
        P_REV["skills/subagent-driven-development/task-reviewer-prompt.md"]
        P_FIN["skills/subagent-driven-development/re-review-prompt.md"]
    end

    Task -->|"Uses"| P_IMP
    Review -->|"Uses"| P_REV
    Fix -->|"Uses"| P_FIN
    
    P_IMP -.->|"Reports Status"| S_DONE["Status: DONE"]
    P_IMP -.->|"Reports Status"| S_BLOCK["Status: BLOCKED"]
    P_REV -.->|"Reports Verdicts"| V_SPEC["Spec Compliance: Pass/Fail"]
    P_REV -.->|"Reports Verdicts"| V_QUAL["Code Quality: Pass/Fail"]
```
Sources: [skills/subagent-driven-development/SKILL.md:67-91](), [skills/subagent-driven-development/implementer-prompt.md:1-154](), [skills/subagent-driven-development/task-reviewer-prompt.md:1-153]()

---

## Table of Domain Abbreviations

| Abbreviation | Full Term | Definition | Code/Context |
| :--- | :--- | :--- | :--- |
| **SDD** | Subagent-Driven Development | Delegating plan tasks to isolated sub-processes with per-task review. | [skills/subagent-driven-development/SKILL.md:6-12]() |
| **TDD** | Test-Driven Development | The Red-Green-Refactor cycle applied to both code and skill documentation. | [skills/subagent-driven-development/implementer-prompt.md:133-135]() |
| **YAGNI** | You Aren't Gonna Need It | Avoiding over-engineering by building only what is explicitly requested. | [skills/subagent-driven-development/implementer-prompt.md:107-107]() |
| **DRY** | Don't Repeat Yourself | Reducing repetition in implementation plans and codebases. | [skills/subagent-driven-development/task-reviewer-prompt.md:120-120]() |
Sources: [skills/subagent-driven-development/SKILL.md:6-12](), [skills/subagent-driven-development/implementer-prompt.md:107-107](), [skills/subagent-driven-development/implementer-prompt.md:133-135](), [skills/subagent-driven-development/task-reviewer-prompt.md:120-120]()
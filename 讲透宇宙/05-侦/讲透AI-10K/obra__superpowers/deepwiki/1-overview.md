<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 1 Overview · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 4 Automation Systems · fetched 2026-11-22 -->

# Automation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/claude-code-setup/.claude-plugin/plugin.json](plugins/claude-code-setup/.claude-plugin/plugin.json)
- [plugins/claude-code-setup/README.md](plugins/claude-code-setup/README.md)
- [plugins/claude-code-setup/automation-recommender-example.png](plugins/claude-code-setup/automation-recommender-example.png)
- [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md](plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md)
- [plugins/claude-md-management/.claude-plugin/plugin.json](plugins/claude-md-management/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page introduces the repository’s automation recommendation and iterative-development topics. The `claude-automation-recommender` skill analyzes a project and recommends Claude Code automations; the separate Ralph Wiggum topic is covered in [ralph-loop (Iterative Development)](#4.2). For implementation details, see the linked child pages.

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11]()

## System Overview

The recommender connects codebase analysis to suggestions across hooks, subagents, skills, plugins, and MCP servers. Its output is advisory: the skill is read-only and does not create or modify files. For details, see [Automation Recommender](#4.1). The iterative-development system is documented separately; see [ralph-loop (Iterative Development)](#4.2).

| Topic | Role in the automation workflow | Details |
|---|---|---|
| `claude-automation-recommender` | Analyzes a codebase and recommends relevant automations | [Automation Recommender](#4.1) |
| Ralph Wiggum iterative technique | Supports iterative development | [ralph-loop (Iterative Development)](#4.2) |

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11]()

### From a Request to Repository Entities

This diagram maps the recommender’s natural-language use cases to its skill definition and the automation categories it considers.

```mermaid
flowchart LR
    request["User asks for automation recommendations"] --> skill["claude-automation-recommender"]
    skill --> definition["SKILL.md"]
    definition --> hooks["Hooks"]
    definition --> subagents["Subagents"]
    definition --> skills["Skills"]
    definition --> plugins["Plugins"]
    definition --> mcp["MCP Servers"]
```

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-28]()

## Automation Recommender System

The `claude-automation-recommender` skill is packaged in the `claude-code-setup` plugin. It analyzes project context and proposes tailored automations, with guidance to keep general recommendations focused and to provide more options when a user requests a specific type. It does not implement the recommendations itself. For details, see [Automation Recommender](#4.1). [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9]() [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-18]()

The skill’s workflow covers gathering project context and generating recommendations. Its reference material relates observed project signals—such as framework, testing, and CI/CD configuration—to possible automation categories. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:30-64]()

Sources: [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9]() [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-18]()

### Analysis and Recommendation Flow

```mermaid
flowchart LR
    request["User asks about Claude Code setup"] --> skill["claude-automation-recommender"]
    skill --> analysis["Phase 1: Codebase Analysis"]
    analysis --> signals["Project files and patterns"]
    signals --> recommendations["Phase 2: Generate Recommendations"]
    recommendations --> categories["Hooks, subagents, skills, plugins, MCP servers"]
    recommendations --> readOnly["Recommendations only; no file modifications"]
```

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-18]() [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:30-68]()

### Detection and Recommendation Categories

The reference material describes how project signals can inform recommendations. These are examples of the recommender’s guidance, not a fixed list of actions it applies automatically. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:51-64]()

| Project signal or need | Example recommendation category |
|---|---|
| Frameworks, databases, or external APIs | MCP servers |
| Repeated project-specific workflows | Skills |
| Formatting, linting, or protection requirements | Hooks |
| Focused review or analysis tasks | Subagents |
| A collection of related capabilities | Plugins |

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:20-28]() [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:51-64]()

## ralph-loop System

The Ralph Wiggum iterative-development topic is the second automation child page. Its detailed mechanism and repository implementation are covered in [ralph-loop (Iterative Development)](#4.2).

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11]()

---


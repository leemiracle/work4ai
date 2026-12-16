<!-- source: DeepWiki mcp.deepwiki.com · repo revfactory/harness · page 1 Harness Overview · fetched 2026-11-13 -->

# Harness Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [index.html](index.html)
- [privacy.html](privacy.html)

</details>



Harness is the **Team-Architecture Factory** for Claude Code [README.md:20-24](). It operates at the **L3 Meta-Factory** layer of the ecosystem, meaning it is a tool designed to generate other harnesses rather than being a single-purpose automation script [README.md:30-32]().

### What is Harness?

Harness leverages Claude Code's agent team system to decompose complex tasks into coordinated teams of specialized agents [README.md:28](). By saying **"build a harness for this project"**, the plugin analyzes your domain and automatically generates agent definitions (`.claude/agents/`) and skills (`.claude/skills/`) based on one of six pre-defined architectural patterns [README.md:24-28]().

### The "Harness" Concept

In this ecosystem, a "Harness" is a tailored environment where specialized agents collaborate. Harness (the factory) uses a **Harness Evolution Mechanism** to improve its output: it captures the "delta" between an initial generated architecture and the final version used in a successful project, feeding those improvements back into the factory for future generations [README.md:61-74]().

#### Bridging Natural Language to Code Entities

The following diagram shows how a high-level domain description is transformed into concrete code entities within the Claude Code environment.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'Build a harness for full-stack web development'"]
    end

    subgraph "Harness Factory [L3 Layer]"
        SKILL["skills/harness/SKILL.md (6-Phase Workflow)"]
        Patterns["references/agent-design-patterns.md"]
    end

    subgraph "Code Entity Space (Generated)"
        AgentMD[".claude/agents/frontend_dev.md"]
        SkillMD[".claude/skills/deploy_site/SKILL.md"]
        Config["CLAUDE.md (Harness Pointers)"]
    end

    Input -->|"Triggers Meta-Skill"| SKILL
    SKILL -->|"Selects Pattern"| Patterns
    SKILL -->|"Writes Agent Definitions"| AgentMD
    SKILL -->|"Writes Logic"| SkillMD
    SKILL -->|"Registers Pointers"| Config
```
**Sources:** [README.md:24-32](), [README.md:78-90](), [CHANGELOG.md:30-33]()

---

### Core Components

Harness is built upon a structured methodology for agentic orchestration:

1.  **6-Phase Workflow**: A lifecycle that guides the transformation from a domain sentence to a validated team (Analysis, Design, Agent Gen, Skill Gen, Integration, and Validation) [README.md:78-90]().
2.  **Architecture Patterns**: Six coordination models including Pipeline, Fan-out/Fan-in, Expert Pool, Producer-Reviewer, Supervisor, and Hierarchical Delegation [README.md:55-56]().
3.  **Execution Modes**: Flexible deployment via `Agent Teams` (TeamCreate/SendMessage), `Subagents` (Agent tool), or `Hybrid` modes [README.md:142-147](), [CHANGELOG.md:37-38]().
4.  **Progressive Disclosure**: A context-management pattern for skills that splits information into metadata, core logic, and external references to keep agent context windows lean [README.md:57](), [CHANGELOG.md:86]().

**System Architecture & Data Flow**
```mermaid
graph LR
    subgraph "Claude Code Plugin System"
        Plugin["plugin.json (Manifest)"]
        Market["marketplace.json"]
    end

    subgraph "Harness Meta-Skill"
        Main["SKILL.md (Orchestrator)"]
        Guides["references/*.md (Guides & Templates)"]
    end

    subgraph "Filesystem Output"
        Agents[".claude/agents/"]
        Skills[".claude/skills/"]
        Workspace["_workspace/ (Audit/Logs)"]
    end

    Plugin -->|"Defines"| Main
    Main -->|"Uses"| Guides
    Main -->|"Generates"| Agents
    Main -->|"Generates"| Skills
    Main -->|"Logs Deltas"| Workspace
```
**Sources:** [.claude-plugin/plugin.json:1-25](), [README.md:113-130](), [CHANGELOG.md:10]()

---

### Installation & Setup

Harness is currently at version **1.2.0** [README.md:6](). It can be installed through two primary methods:

*   **Marketplace**: Register the `revfactory` marketplace and install via `/plugin install harness@harness` [README.md:94-104]().
*   **Manual**: Copy the `skills/harness` directory directly into the global Claude Code skills path (`~/.claude/skills/harness/`) [README.md:106-111]().

**Note:** Usage of Agent Teams requires the `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` environment variable to be enabled.

For a step-by-step guide, see **[Getting Started & Installation](#1.1)**.

---

### Plugin Manifest & Distribution

The plugin is defined in `.claude-plugin/plugin.json` with a comprehensive set of keywords for discovery, including `harness-factory`, `team-architecture-factory`, and specific pattern names [CHANGELOG.md:23-24](). It is licensed under Apache 2.0 [README.md:7]().

For details on configuration and marketplace metadata, see **[Plugin Manifest & Distribution](#1.2)**.

---

### Use Cases

Harness is optimized for multi-agent collaboration in diverse fields:
*   **Software Engineering**: Parallel code review, full-stack development pipelines, and data pipeline design [README.md:182-187](), [README.md:201-205]().
*   **Content & Creative**: Webtoon production and YouTube content planning [README.md:188-199]().
*   **Research & Analysis**: Deep research with cross-validation and academic sourcing [README.md:176-181]().

**Sources:** [README.md:172-224](), [CHANGELOG.md:90-91]()

---


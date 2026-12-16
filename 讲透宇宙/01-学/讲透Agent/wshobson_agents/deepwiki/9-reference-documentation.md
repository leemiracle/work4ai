<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 9 Reference Documentation · fetched 2026-11-13 -->

# Reference Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)

</details>



This page provides comprehensive catalogs of all components in the Claude Code Plugins repository. Use this reference to quickly locate agents, skills, commands, and plugins available in the ecosystem.

**Scope**: Technical reference material for 80 plugins, 185 agents, 153 skills, and 100 commands. For detailed catalogs, see the child pages: [Agent Catalog](#9.1), [Skills Catalog](#9.2), [Command Reference](#9.3), and [Plugin Directory](#9.4).

## Repository Structure and Component Discovery
The marketplace registry at [.claude-plugin/marketplace.json:1-2015]() defines the 80 plugins and their components. Each plugin is a self-contained unit containing agents (specialized experts), skills (knowledge packages), and commands (tools/orchestrators).

### Natural Language to Code Entity Mapping
The following diagram bridges user-facing concepts to the specific code entities defined in the repository structure.

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        UI["'I need to build a FastAPI backend'"]
        UA["'Review my code for security'"]
        US["'How do I use async Python?'"]
    end

    subgraph "Registry & Metadata (Code Entity Space)"
        MP[".claude-plugin/marketplace.json<br/>Registry [Line 1-2015]"]
        PJ["plugins/<plugin-name>/.claude-plugin/plugin.json<br/>Manifest [Line 73-75]"]
    end

    subgraph "Implementation Entities (File System)"
        AG["plugins/<plugin-name>/agents/*.md<br/>Expert Personas"]
        CM["plugins/<plugin-name>/commands/*.md<br/>Slash Tools"]
        SK["plugins/<plugin-name>/skills/<skill-name>/SKILL.md<br/>Knowledge Layers"]
    end

    UI -->|"Triggers installation of"| MP
    MP -->|"References"| PJ
    PJ -->|"Auto-discovers"| AG
    PJ -->|"Auto-discovers"| CM
    PJ -->|"Auto-discovers"| SK

    UA -->|"Invokes"| AG_REV["plugins/comprehensive-review/agents/architect-review.md"]
    US -->|"Activates"| SK_ASYNC["plugins/python-development/skills/async-python-patterns/SKILL.md"]
```
Sources: [.claude-plugin/marketplace.json:1-2015](), [CLAUDE.md:5-25](), [README.md:11-29]()

---

## 9.1 Agent Catalog

The repository features **185 specialized AI agents** optimized using a four-tier model strategy (Opus 4.7, Sonnet 4.6, Haiku 4.5, and Inherit) [README.md:3]().

### Model Tier Strategy
Agents are assigned models based on the complexity and criticality of their domain [CLAUDE.md:82-89]().

| Tier | Model | Use Case |
| :--- | :--- | :--- |
| **Tier 1** | `Opus` | Architecture, security, code review, production coding |
| **Tier 2** | `Inherit` | Complex tasks — user chooses model |
| **Tier 3** | `Sonnet` | Docs, testing, debugging, support |
| **Tier 4** | `Haiku` | Fast ops, SEO, deployment, simple tasks |

**For the full list of 185 agents, see [Agent Catalog](#9.1).**
Sources: [docs/agents.md:1-21902](), [CLAUDE.md:82-89](), [README.md:112-131]()

---

## 9.2 Skills Catalog

There are **153 agent skills** following the Anthropic Agent Skills Specification [README.md:7](). Skills use a **Progressive Disclosure** architecture to maintain token efficiency [docs/architecture.md:168-198]().

### Skill Component Architecture
Instead of loading massive knowledge bases upfront, skills load in layers:

1.  **Metadata (Frontmatter)**: Name and activation criteria (always loaded) [docs/architecture.md:173]().
2.  **Instructions**: Core guidance and patterns (loaded when activated) [docs/architecture.md:174]().
3.  **Resources**: Examples and templates (loaded on demand) [docs/architecture.md:175]().

**For the full list of 153 skills, see [Skills Catalog](#9.2).**
Sources: [docs/agent-skills.md:1-198](), [README.md:26-38](), [CLAUDE.md:41-58]()

---

## 9.3 Command Reference

The system provides **100 development tools** and **16 multi-agent orchestrators** [README.md:9](). These are invoked via slash commands (e.g., `/full-stack-orchestration:full-stack-feature`) [docs/usage.md:19]().

### Workflow Coordination
Orchestrators like `full-stack-orchestration` coordinate multiple agents through defined phases:

```mermaid
graph LR
    subgraph "Slash Command Invocation"
        CMD["/full-stack-orchestration:full-stack-feature"]
    end

    subgraph "Orchestration Logic [Code Space]"
        ORCH["FullStackOrchestrator<br/>(Logic in command .md)"]
    end

    subgraph "Agent Execution [Persona Space]"
        A1["backend-architect<br/>(Opus)"]
        A2["python-pro<br/>(Sonnet)"]
        A3["code-reviewer<br/>(Opus)"]
    end

    CMD --> ORCH
    ORCH -->|"Phase 1: Design"| A1
    ORCH -->|"Phase 2: Implement"| A2
    ORCH -->|"Phase 3: Review"| A3
```
**For the complete syntax and options for all 100 commands, see [Command Reference](#9.3).**
Sources: [docs/usage.md:1-150](), [plugins/c4-architecture/commands/c4-architecture.md:1-72](), [README.md:18-19]()

---

## 9.4 Plugin Directory

The **80 focused plugins** are organized into 25 categories for easy discovery [README.md:15]().

### Core Categories
*   **Development**: `backend-development`, `frontend-mobile-development`, `debugging-toolkit` [docs/plugins.md:111-120]().
*   **Workflows**: `conductor`, `git-pr-workflows`, `full-stack-orchestration` [docs/plugins.md:129-137]().
*   **Quality & Testing**: `unit-testing`, `comprehensive-review`, `plugin-eval` [docs/plugins.md:138-151]().
*   **Infrastructure**: `kubernetes-operations`, `cloud-infrastructure`, `cicd-automation` [docs/plugins.md:71-80]().

**For the organized directory of all 80 plugins, see [Plugin Directory](#9.4).**
Sources: [docs/plugins.md:1-156](), [.claude-plugin/marketplace.json:12-205](), [README.md:15]()

---

## PluginEval Quality Framework

The repository includes a specialized plugin, `plugin-eval`, for measuring and certifying the quality of other plugins and skills [docs/plugin-eval.md:1-3]().

### Evaluation Architecture
It uses a three-layer pipeline to generate a composite quality score [docs/plugin-eval.md:11-34]():
1.  **Layer 1 (Static Analysis)**: Instant structural checks (e.g., description length, trigger quality) [docs/plugin-eval.md:145-162]().
2.  **Layer 2 (LLM Judge)**: Semantic evaluation of orchestration fitness and output quality [docs/plugin-eval.md:163-174]().
3.  **Layer 3 (Monte Carlo Simulation)**: Statistical reliability testing via repeated simulations [docs/plugin-eval.md:175-185]().

Sources: [docs/plugin-eval.md:1-185](), [README.md:134-152](), [CLAUDE.md:90-141]()

---


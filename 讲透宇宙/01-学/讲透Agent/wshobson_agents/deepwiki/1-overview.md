<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 1 Overview · fetched 2026-11-13 -->

# Overview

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



This document provides a comprehensive introduction to the **claude-code-workflows** repository, a production-ready plugin marketplace for Claude Code that delivers granular automation and multi-agent orchestration across modern software development. The system comprises **80 focused plugins**, **185 specialized agents**, **153 skills**, **16 multi-agent orchestrators**, and **100 commands** organized into **25 categories** [README.md:9-19]().

For detailed information about specific aspects of the system, see: plugin catalog ([Section 9.4]()), agent reference ([Section 9.1]()), skills documentation ([Section 9.2]()), command reference ([Section 9.3]()), and architecture deep-dive ([Section 2]()).

## System Purpose

The repository implements a **plugin marketplace architecture** that enables developers to install only the capabilities they need, minimizing token usage while maintaining access to comprehensive domain expertise. Each plugin is a self-contained unit combining agents (domain experts), commands (executable tools), and skills (progressive knowledge packages) [README.md:32-41]().

The system addresses three key challenges:
1.  **Token efficiency**: Loading only necessary components instead of all 185 agents simultaneously [README.md:32-41]().
2.  **Domain coverage**: Providing specialized expertise across 25 categories from backend development to reverse engineering [README.md:15-19]().
3.  **Cost optimization**: Strategic four-tier model strategy (Opus 4.7/Sonnet 4.6/Haiku 4.5/Inherit) balancing performance and cost [README.md:3]().

Sources: [README.md:1-41](), [.claude-plugin/marketplace.json:1-11](), [CLAUDE.md:1-4]()

## Architecture Overview

**System Architecture**: This diagram illustrates the relationship between the marketplace registry, the physical plugin structure on disk, and the runtime execution tiers.

```mermaid
graph TB
    subgraph "Installation Layer"
        MP["marketplace.json<br/>80 Plugins<br/>25 Categories"]
        CMD1["/plugin marketplace add"]
        CMD2["/plugin install plugin-name"]
    end
    
    subgraph "Plugin Structure"
        P1["Plugin Directory<br/>plugins/{plugin-name}/"]
        P1A["agents/*.md<br/>Domain Experts"]
        P1B["commands/*.md<br/>Executable Tools"]
        P1C["skills/{skill}/SKILL.md<br/>Knowledge Packages"]
    end
    
    subgraph "Runtime Components"
        AG["185 Agents<br/>Specialized Expertise"]
        SK["153 Skills<br/>3-Layer Progressive Disclosure"]
        OR["16 Orchestrators<br/>Multi-Agent Workflows"]
    end
    
    subgraph "Execution Tiers (Four-Tier Strategy)"
        T1["Tier 1: Opus 4.7<br/>Critical Architecture<br/>Security & Review"]
        T2["Tier 2: Inherit<br/>Complex Tasks<br/>User Choice"]
        T3["Tier 3: Sonnet 4.6<br/>Docs & Testing<br/>Support"]
        T4["Tier 4: Haiku 4.5<br/>Fast Ops<br/>Simple Tasks"]
    end
    
    CMD1 -->|"Registers"| MP
    CMD2 -->|"Loads"| P1
    MP -->|"Contains"| P1
    
    P1 --> P1A
    P1 --> P1B
    P1 --> P1C
    
    P1A -->|"Defines"| AG
    P1B -->|"Coordinates"| OR
    P1C -->|"Provides"| SK
    
    AG -->|"Uses"| T1
    AG -->|"Uses"| T2
    AG -->|"Uses"| T3
    AG -->|"Uses"| T4
    
    SK -->|"Activates on demand"| AG
    OR -->|"Orchestrates"| AG
```

Sources: [README.md:3-28](), [CLAUDE.md:81-89](), [.claude-plugin/marketplace.json:1-12](), [docs/architecture.md:49-78]()

## Plugin Marketplace Structure

The marketplace registry at `.claude-plugin/marketplace.json` defines all 80 plugins with metadata including version, category, and source paths. Each plugin follows a strict directory structure defined in the authoring conventions [CLAUDE.md:27-80]().

**Plugin Distribution by Category (Examples)**:

| Category | Count | Examples |
| :--- | :--- | :--- |
| Development | 6 | `debugging-toolkit`, `backend-development`, `frontend-mobile-development`, `ui-design`, `multi-platform-apps` [docs/plugins.md:113-121]() |
| Workflows | 5 | `conductor`, `git-pr-workflows`, `full-stack-orchestration`, `tdd-workflows` [docs/plugins.md:131-138]() |
| Documentation | 4 | `code-documentation`, `documentation-generation`, `c4-architecture` [docs/plugins.md:123-129]() |
| AI & ML | 2+ | `llm-application-dev`, `agent-orchestration`, `machine-learning-ops` [.claude-plugin/marketplace.json:183-196]() |
| Testing | 2 | `unit-testing`, `qa-orchestra` [docs/plugins.md:140-145]() |

**Installation Workflow**:
```mermaid
sequenceDiagram
    participant User
    participant Claude["Claude Code"]
    participant MP["marketplace.json"]
    participant Plugin["Plugin Directory"]
    
    User->>Claude: /plugin marketplace add wshobson/agents
    Claude->>MP: Register marketplace
    MP-->>Claude: 80 plugins available
    
    User->>Claude: /plugin install python-development
    Claude->>MP: Lookup plugin definition
    MP-->>Claude: Metadata (source: ./plugins/python-development)
    Claude->>Plugin: Load agents/, commands/, skills/
    Plugin-->>Claude: Components loaded into context
    Claude-->>User: Plugin installed (~1000 tokens)
```

**Marketplace to Code Mapping**: The `/plugin install` command queries `marketplace.json` entries (e.g., [.claude-plugin/marketplace.json:67]()) to locate plugin source directories, then loads agent definitions from `agents/*.md`, command definitions from `commands/*.md`, and skill metadata from `skills/*/SKILL.md` [CLAUDE.md:77-80]().

Sources: [.claude-plugin/marketplace.json:1-12](), [README.md:44-82](), [CLAUDE.md:148-154](), [docs/plugins.md:1-109]()

## Agent Distribution & Four-Tier Model Strategy

The system implements a **four-tier model assignment strategy** distributing 185 agents across Claude Opus 4.7, Sonnet 4.6, and Haiku 4.5 based on task complexity [README.md:3]().

**Model Tier Assignment Rationale**:

| Tier | Model | Agents (Examples) | Use Case |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Opus 4.7** | `backend-architect`, `security-auditor`, `architect-reviewer` | Critical architecture, security, and production code review [CLAUDE.md:85](). |
| **Tier 2** | **Inherit** | `ai-engineer`, `prompt-engineer`, `ml-engineer` | Complex tasks where the user chooses the model [CLAUDE.md:86](). |
| **Tier 3** | **Sonnet 4.6** | `test-automator`, `docs-architect`, `javascript-pro` | Documentation, testing, and standard development support [CLAUDE.md:87](). |
| **Tier 4** | **Haiku 4.5** | `deployment-engineer`, `seo-content-writer` | Fast operations, SEO, and simple automated tasks [CLAUDE.md:88](). |

**Agent Configuration Mapping**:
```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ["'Use backend-architect to design the API'"]
    end

    subgraph "Code Entity Space"
        FILE["plugins/backend-development/agents/backend-architect.md"]
        ATTR["model: opus"]
    end

    REQ -->|"Triggers"| FILE
    FILE -->|"Specifies"| ATTR
```

Sources: [CLAUDE.md:81-89](), [docs/agents.md:1-100](), [README.md:155-190](), [plugins/functional-programming/agents/haskell-pro.md:1-5]()

## Skills & Progressive Disclosure Architecture

The system implements **153 skills** using a three-layer progressive disclosure pattern to minimize token usage [README.md:7]().

**Progressive Disclosure Layers**:
1.  **Metadata (Frontmatter)**: Name and activation criteria (always loaded) [docs/agent-skills.md:9-11]().
2.  **Instructions**: Core guidance and patterns (loaded when activated) [docs/architecture.md:174]().
3.  **Resources**: Examples and templates (loaded on demand from `references/` or `assets/` directory) [CLAUDE.md:46-48]().

**Skill Activation Mapping**:
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["'Implement async patterns in Python'"]
    end

    subgraph "Code Entity Space"
        SKILL_FILE["plugins/python-development/skills/async-python-patterns/SKILL.md"]
        TRIGGER["description: 'Use when implementing async...'"]
        CONTENT["## Implementation Patterns..."]
    end

    PROMPT -->|"Matches Keywords"| TRIGGER
    TRIGGER -->|"Activates"| CONTENT
```

Sources: [README.md:30-41](), [CLAUDE.md:41-59](), [docs/architecture.md:167-197](), [docs/agent-skills.md:1-12]()

## Multi-Agent Workflow Orchestration

The system includes **16 multi-agent orchestrators** that coordinate specialists through phased workflows [README.md:18]().

**Orchestrator Example: C4 Architecture Documentation**
The `c4-architecture` workflow coordinates four specialized agents to analyze code bottom-up and synthesize documentation [docs/plugins.md:129]().

1.  **Phase 1: Code Level**: `c4-code` agent analyzes subdirectories [docs/agents.md:121]().
2.  **Phase 2: Component Level**: `c4-component` agent synthesizes code docs into logical components [docs/agents.md:122]().
3.  **Phase 3: Container Level**: `c4-container` agent maps components to deployment containers [docs/agents.md:123]().
4.  **Phase 4: Context Level**: `c4-context` agent creates high-level system context [docs/agents.md:124]().

**Command Summary (Examples)**:
- `/full-stack-orchestration:full-stack-feature`: End-to-end feature implementation [docs/usage.md:56]().
- `/comprehensive-review:full-review`: Multi-perspective code analysis [docs/usage.md:73]().
- `/incident-response:incident-response`: Production incident management [docs/usage.md:81]().

Sources: [docs/usage.md:49-150](), [docs/architecture.md:57-62](), [README.md:18-19]()

## Quality Framework: PluginEval

**PluginEval** is a three-layer evaluation framework for measuring and certifying plugin/skill quality [README.md:134-149]().

**Evaluation Layers**:
- **Layer 1: Static Analysis**: Deterministic structural analysis (< 2s) [docs/plugin-eval.md:145]().
- **Layer 2: LLM Judge**: Semantic evaluation via Claude models [docs/plugin-eval.md:162]().
- **Layer 3: Monte Carlo**: Statistical reliability via simulated runs [docs/plugin-eval.md:186]().

**Quality Badges**:
- **Platinum**: ≥ 90 score [CLAUDE.md:129]().
- **Gold**: ≥ 80 score [CLAUDE.md:129]().
- **Silver**: ≥ 70 score [CLAUDE.md:129]().
- **Bronze**: ≥ 60 score [CLAUDE.md:129]().

Sources: [docs/plugin-eval.md:1-34](), [CLAUDE.md:90-134](), [README.md:134-153](), [.github/workflows/validate.yml:71-93]()

---


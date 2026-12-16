<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 4 Plugin Categories & Domains · fetched 2026-11-13 -->

# Plugin Categories & Domains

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



This page documents the organizational structure of the **80 plugins** across **25 categories** and their specialized domains. The category system enables efficient discovery of focused, single-purpose plugins while maintaining clear separation of concerns. For detailed information about individual plugins, agents, and skills within each category, see the sub-pages listed below.

## Category System Overview

The marketplace organizes 80 plugins into 25 functional categories. Each plugin averages **3.6 components** (agents, commands, skills) following Anthropic's recommended 2-8 component pattern. This granular architecture ensures minimal token usage—installing a plugin loads only its specific components, not the entire marketplace. [README.md:15-28](), [README.md:132-155]()

### Category Distribution

```mermaid
graph TB
    subgraph "Core Development - 4 Categories, 14 Plugins"
        DEV["Development"]
        DOC["Documentation"]
        WORK["Workflows"]
        TEST["Testing"]
    end
    
    subgraph "Infrastructure & Operations - 5 Categories, 18 Plugins"
        INFRA["Infrastructure"]
        OPS["Operations"]
        PERF["Performance"]
        SEC["Security"]
        API["API"]
    end
    
    subgraph "Language Ecosystems - 10 Plugins"
        LANG["Languages"]
    end
    
    subgraph "Quality & Maintenance - 3 Categories, 8 Plugins"
        QUAL["Quality"]
        MOD["Modernization"]
        UTIL["Utilities"]
    end
    
    subgraph "Data & Intelligence - 5 Categories, 12 Plugins"
        AIML["AI & ML"]
        DATA["Data"]
        DB["Database"]
        ANALYTICS["Business Analytics"]
        FINANCE["Finance"]
    end
    
    subgraph "Specialized Domains - 8 Categories, 18 Plugins"
        BLOCK["Blockchain"]
        GAME["Gaming"]
        MKT["Marketing"]
        BIZ["Business"]
        SEO["SEO"]
        UI["UI/UX Design"]
        MOBILE["Mobile"]
        GOV["Governance"]
    end
    
    subgraph "Evaluation - 1 Plugin"
        EVAL["PluginEval"]
    end
    
    DEV --> LANG
    INFRA --> OPS
    QUAL --> MOD
    AIML --> DATA
    DATA --> DB
```

**Sources:** [README.md:15-19](), [docs/architecture.md:37-48](), [.claude-plugin/marketplace.json:1-200]()

## Marketplace Structure

The marketplace registry at `.claude-plugin/marketplace.json` defines all plugin metadata, including source paths, versioning, and category assignments. [README.md:44-52]()

### Plugin Registration Pattern

```mermaid
graph LR
    subgraph "marketplace.json Structure"
        MARKET["marketplace.json"]
        META["metadata<br/>name: claude-code-workflows<br/>version: 1.6.0"]
        PLUGINS["plugins array<br/>80 entries"]
    end
    
    subgraph "Plugin Entry Schema"
        ENTRY["plugin object"]
        NAME["name: string"]
        SRC["source: ./plugins/path"]
        CAT["category: string"]
    end
    
    subgraph "File System Entity Space"
        DIR["plugins/ directory"]
        PLUGIN_DIR["plugins/plugin-name/"]
        AGENT_FILES["agents/*.md"]
        CMD_FILES["commands/*.md"]
        SKILL_DIRS["skills/*/SKILL.md"]
        PLUGIN_JSON[".claude-plugin/plugin.json"]
    end
    
    MARKET --> META
    MARKET --> PLUGINS
    PLUGINS --> ENTRY
    ENTRY --> NAME
    ENTRY --> SRC
    ENTRY --> CAT
    
    SRC --> PLUGIN_DIR
    PLUGIN_DIR --> AGENT_FILES
    PLUGIN_DIR --> CMD_FILES
    PLUGIN_DIR --> SKILL_DIRS
    PLUGIN_DIR --> PLUGIN_JSON
```

**Sources:** [.claude-plugin/marketplace.json:1-25](), [CLAUDE.md:9-15](), [docs/architecture.md:79-135]()

## Category-to-Plugin Mapping

The following table maps categories to their primary plugins. Each plugin is isolated with its own agents and tools. [README.md:31-40]()

| Category | Count | Primary Plugins | Registry Lines |
|----------|-------|-----------------|----------------|
| **development** | 5 | `debugging-toolkit`, `backend-development`, `frontend-mobile-development`, `ui-design`, `multi-platform-apps` | [.claude-plugin/marketplace.json:40-90]() |
| **documentation** | 3 | `code-documentation`, `documentation-generation`, `c4-architecture` | [.claude-plugin/marketplace.json:13-38](), [121-127]() |
| **workflows** | 4 | `git-pr-workflows`, `full-stack-orchestration`, `tdd-workflows`, `conductor` | [.claude-plugin/marketplace.json:53-129]() |
| **testing** | 2 | `unit-testing`, `qa-orchestra` | [.claude-plugin/marketplace.json:105-116](), [docs/plugins.md:145]() |
| **ai-ml** | 4 | `llm-application-dev`, `agent-orchestration`, `context-management`, `machine-learning-ops` | [.claude-plugin/marketplace.json:183-200]() |
| **utilities** | 4 | `code-refactoring`, `dependency-management`, `error-debugging`, `team-collaboration` | [.claude-plugin/marketplace.json:131-181]() |
| **languages** | 10 | `python-development`, `javascript-typescript`, `systems-programming`, `jvm-languages`, `functional-programming` | [docs/architecture.md:45](), [docs/agents.md:37-75]() |
| **evaluation** | 1 | `plugin-eval` | [docs/plugin-eval.md:120-123]() |

**Sources:** [docs/plugins.md:109-297](), [.claude-plugin/marketplace.json:1-200]()

## Domain Specialization Architecture

Plugins bridge high-level requirements to specific code entities through domain specialization.

### Architecture Documentation Domain (C4)
The `c4-architecture` plugin implements the four levels of the C4 model through specialized agents and a phased workflow. [docs/usage.md:122]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'Document my system architecture'"]
    end

    subgraph "Code Entity Space: c4-architecture plugin"
        ORCH["/c4-architecture:c4-architecture command"]
        
        A1["c4-code agent (Haiku)"]
        A2["c4-component agent (Sonnet)"]
        A3["c4-container agent (Sonnet)"]
        A4["c4-context agent (Sonnet)"]
        
        SKILL1["c4-code-analysis skill"]
        SKILL2["mermaid-diagram-generation skill"]
    end

    REQ --> ORCH
    ORCH --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    
    A1 -.-> SKILL1
    A2 -.-> SKILL2
```

**Sources:** [docs/usage.md:122](), [docs/agents.md:11-22](), [docs/architecture.md:119-126]()

## Sub-Pages & Detail Guides

This is a parent page. For technical details, refer to the following:

- **[Backend Development Plugins](#4.1)** — Detail backend plugins including Python, Node.js, .NET, FastAPI patterns, and Temporal workflows. [docs/plugins.md:37-45]()
- **[Infrastructure & Cloud Operations](#4.2)** — Cover Kubernetes, AWS/Azure/GCP, Terraform, and observability. [docs/plugins.md:71-80]()
- **[Testing & Quality Assurance](#4.3)** — Document unit testing, TDD workflows, and comprehensive code review. [docs/plugins.md:61-70]()
- **[Security & Reverse Engineering](#4.4)** — Detail security scanning, vulnerability analysis, and binary analysis. [docs/usage.md:88-97]()
- **[AI & ML Engineering](#4.5)** — Cover LLM application development, RAG systems, and LangGraph architectures. [.claude-plugin/marketplace.json:183-194]()
- **[Frontend, Mobile & UI Design](#4.6)** — Document React/Next.js, React Native, Flutter, and UI/UX design plugins. [docs/agents.md:24-36]()
- **[Developer Experience & Tooling](#4.7)** — Cover monorepo management, Git workflows, and the Conductor context-driven development plugin. [docs/plugins.md:19-34]()
- **[Documentation & C4 Architecture](#4.8)** — Detail documentation generation and the C4 architecture workflow. [docs/plugins.md:121-127]()
- **[Business Analytics, Data & Finance](#4.9)** — Cover data pipelines, payment processing, and quantitative trading. [docs/usage.md:107-113]()
- **[SEO, Content Marketing & Business Operations](#4.10)** — Cover SEO analysis, content creation, and HR/legal compliance. [README.md:16]()
- **[Specialized Languages & Platforms](#4.11)** — Cover language-specific plugins from Rust and C++ to Haskell and Elixir. [docs/agents.md:37-75]()

## Model Assignment Strategy

The system utilizes a **four-tier model strategy** (Opus 4.7, Sonnet 4.6, Haiku 4.5) to balance cost and reasoning capability. [README.md:3](), [CLAUDE.md:81-89]()

| Tier | Model | Primary Domains | Rationale |
|------|-------|-----------------|-----------|
| **Tier 1** | **Opus** | Architecture, Security, Code Review | Highest reasoning for critical decisions |
| **Tier 2** | **Inherit** | Implementation, UI/UX | Flexibility based on task complexity |
| **Tier 3** | **Sonnet** | Documentation, Testing, Support | High performance for standard tasks |
| **Tier 4** | **Haiku** | Simple Ops, SEO, Deployment | Speed and cost efficiency for simple tasks |

**Sources:** [CLAUDE.md:81-89](), [docs/agents.md:11-75](), [docs/architecture.md:199-210]()

## Cross-Domain Orchestration

Multi-agent orchestrators bridge multiple categories to handle complex features. [README.md:18-19]()

```mermaid
graph LR
    subgraph "full-stack-orchestration"
        ORCH["/full-stack-feature command"]
    end

    subgraph "Domain Agents Involved"
        A1["backend-architect (Architecture)"]
        A2["python-pro (Languages)"]
        A3["frontend-developer (UI/UX)"]
        A4["test-automator (Testing)"]
        A5["security-auditor (Security)"]
    end

    ORCH --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
```

**Sources:** [docs/usage.md:53-58](), [docs/architecture.md:57-62](), [README.md:78-80]()

---


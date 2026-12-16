# Page: Overview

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

# Page: Core Concepts

# Core Concepts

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



This page provides an architectural overview of the `claude-code-workflows` system, explaining how the plugin marketplace, specialized agents, modular skills, and workflow commands integrate into a high-performance orchestration engine.

For detailed information on specific architectural layers, see the following child pages:
- [Plugin Marketplace Architecture](#2.1) — Registry structure, 25-category organization, and the `marketplace.json` specification.
- [Agents & Four-Tier Model Selection](#2.2) — The 185 specialized agents and the Opus 4.7/Sonnet 4.6/Haiku 4.5/Inherit model strategy.
- [Skills & Progressive Disclosure](#2.3) — The 153 modular knowledge packages and the three-layer loading mechanism.
- [Commands & Multi-Agent Orchestration](#2.4) — The 100 tools and 16 orchestrators that coordinate multi-phase workflows.

## System Architecture Overview

The system is built on four fundamental pillars designed to maximize Claude's reasoning capabilities while minimizing token overhead through granular loading and progressive disclosure.

**Diagram: System Component Hierarchy**

```mermaid
graph TD
    subgraph "Registry Space"
        MR[".claude-plugin/marketplace.json"]
    end

    subgraph "Code Entity Space (plugins/)"
        P["80 Focused Plugins"]
        A["185 Specialized Agents<br/>(agents/*.md)"]
        C["100 Commands/Tools<br/>(commands/*.md)"]
        S["153 Agent Skills<br/>(skills/*/SKILL.md)"]
    end

    subgraph "Execution Space (Claude Context)"
        CT["Claude Context Window"]
        OC["16 Multi-Agent Orchestrators"]
    end

    MR -->|"Manifests"| P
    P -->|"Bundles"| A
    P -->|"Bundles"| C
    P -->|"Bundles"| S
    
    A -->|"Injected into"| CT
    C -->|"Injected into"| CT
    S -->|"Progressive Disclosure"| CT
    
    OC -->|"Coordinates"| A
    A -->|"Triggers"| S
```

**Sources:** [README.md:9-19](), [.claude-plugin/marketplace.json:1-12](), [docs/architecture.md:79-127](), [CLAUDE.md:3-3]()

### Component Definitions

| Component | Purpose | Code Identifier | Scaling Strategy |
| :--- | :--- | :--- | :--- |
| **Plugin** | A logical bundle of agents, commands, and skills. | `plugins/<name>/` | Granular installation via `/plugin install` |
| **Agent** | A domain expert with a specific system prompt and model tier. | `agents/*.md` | Model-optimized (Opus/Sonnet/Haiku) |
| **Skill** | A modular knowledge package with activation triggers. | `skills/*/SKILL.md` | Three-layer progressive disclosure |
| **Command** | An executable tool or multi-agent workflow orchestrator. | `commands/*.md` | Namespace-prefixed (e.g., `/unit-testing:test-generate`) |

**Sources:** [README.md:30-40](), [docs/architecture.md:137-144](), [CLAUDE.md:27-80]()

## Token Efficiency & Progressive Disclosure

The core innovation of this system is the **Progressive Disclosure** architecture for Agent Skills. This allows the system to provide 153 specialized skills without exceeding Claude's context window.

**Diagram: Skill Activation Pipeline**

```mermaid
sequenceDiagram
    participant U as User Input
    participant C as Claude (Reasoning)
    participant L1 as Layer 1: Metadata (Frontmatter)
    participant L2 as Layer 2: Instructions (Core Content)
    participant L3 as Layer 3: Resources (Assets/Refs)

    Note over L1, L3: SKILL.md Architecture
    
    U->>C: "Optimize this Python async loop"
    C->>L1: Match trigger: "Use when [specific trigger conditions]"
    L1-->>C: Load metadata (Frontmatter)
    
    C->>L2: Activate Skill
    L2-->>C: Inject Core Patterns & Guidance
    
    U->>C: "Show me a concrete template"
    C->>L3: Access Resources
    L3-->>C: Inject Templates/Examples from references/ or assets/
```

**Sources:** [README.md:26-38](), [docs/architecture.md:167-197](), [docs/agent-skills.md:1-13](), [CLAUDE.md:41-59]()

### The Three-Layer Loading Model
1.  **Layer 1 (Metadata):** Loaded upon plugin installation. Contains only the name and description for trigger matching in the YAML frontmatter. [docs/architecture.md:173-173](), [CLAUDE.md:51-59]()
2.  **Layer 2 (Instructions):** Loaded when an agent identifies a match. Contains core architectural patterns and rules. [docs/architecture.md:174-174]()
3.  **Layer 3 (Resources):** Loaded on-demand. Contains large code templates, deep references, and assets located in the skill's subdirectories. [docs/architecture.md:175-175](), [CLAUDE.md:43-49]()

## Model Configuration Strategy

To balance reasoning depth with performance and cost, the system utilizes a **Four-Tier Model Strategy**. This ensures that high-stakes tasks like architecture and security audits use the most capable models, while implementation tasks use faster, more efficient tiers.

| Tier | Target Model | Role | File Example |
| :--- | :--- | :--- | :--- |
| **Tier 1** | Opus 4.7 | Architecture, Security, Code Review | [plugins/backend-development/agents/backend-architect.md:13-13]() |
| **Tier 2** | Inherit | Complex tasks (User-defined model) | [plugins/jvm-languages/agents/java-pro.md:63-63]() |
| **Tier 3** | Sonnet 4.6 | Implementation, Testing, Debugging | [plugins/python-development/agents/python-pro.md:54-54]() |
| **Tier 4** | Haiku 4.5 | Deployment, SEO, Fast Ops | [plugins/c4-architecture/agents/c4-code.md:121-121]() |

**Sources:** [README.md:1-3](), [CLAUDE.md:81-89](), [docs/agents.md:11-23](), [docs/agents.md:41-65]()

## Multi-Agent Orchestration Patterns

Workflows are managed by **Orchestrators**—specialized commands that coordinate multiple agents across sequential phases.

**Diagram: Full-Stack Orchestration Workflow**

```mermaid
graph LR
    subgraph "Phase 1: Design"
        BA["backend-architect<br/>(Opus 4.7)"]
        GA["graphql-architect<br/>(Opus 4.7)"]
    end

    subgraph "Phase 2: Build"
        FD["frontend-developer<br/>(Sonnet 4.6)"]
        PP["python-pro<br/>(Sonnet 4.6)"]
    end

    subgraph "Phase 3: Verify"
        UT["unit-testing:test-generate<br/>(Sonnet 4.6)"]
        SA["security-auditor<br/>(Opus 4.7)"]
    end

    ORCH["/full-stack-orchestration:full-stack-feature"] --> BA
    BA --> GA
    GA --> PP
    PP --> FD
    FD --> UT
    UT --> SA
```

**Sources:** [README.md:18-19](), [docs/usage.md:55-57](), [docs/agents.md:11-16](), [docs/agents.md:50-55]()

### Orchestration Logic
*   **Context Passing:** Orchestrators ensure that architectural decisions from Phase 1 are passed as constraints to Phase 2.
*   **Agent Handover:** Each agent produces artifacts (specs, code, tests) that serve as input for the next agent in the chain.
*   **Cross-Plugin Coordination:** Orchestrators can invoke agents from different plugins (e.g., `comprehensive-review` agents verifying code produced by `python-development`).

**Sources:** [docs/architecture.md:57-62](), [docs/usage.md:129-135]()

---

# Page: Plugin Marketplace Architecture

# Plugin Marketplace Architecture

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
- [plugins/accessibility-compliance/.claude-plugin/plugin.json](plugins/accessibility-compliance/.claude-plugin/plugin.json)
- [plugins/api-scaffolding/.claude-plugin/plugin.json](plugins/api-scaffolding/.claude-plugin/plugin.json)
- [plugins/blockchain-web3/.claude-plugin/plugin.json](plugins/blockchain-web3/.claude-plugin/plugin.json)
- [plugins/business-analytics/.claude-plugin/plugin.json](plugins/business-analytics/.claude-plugin/plugin.json)
- [plugins/cicd-automation/.claude-plugin/plugin.json](plugins/cicd-automation/.claude-plugin/plugin.json)
- [plugins/cloud-infrastructure/.claude-plugin/plugin.json](plugins/cloud-infrastructure/.claude-plugin/plugin.json)
- [plugins/cloud-infrastructure/agents/service-mesh-expert.md](plugins/cloud-infrastructure/agents/service-mesh-expert.md)
- [plugins/developer-essentials/.claude-plugin/plugin.json](plugins/developer-essentials/.claude-plugin/plugin.json)
- [plugins/developer-essentials/agents/monorepo-architect.md](plugins/developer-essentials/agents/monorepo-architect.md)
- [plugins/documentation-generation/.claude-plugin/plugin.json](plugins/documentation-generation/.claude-plugin/plugin.json)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)

</details>



## Purpose and Scope

This document details the Plugin Marketplace Architecture for the `claude-code-workflows` ecosystem. It covers the central registry system, the granular directory structure of the **80 focused plugins**, the installation workflow, and the **25-category organization**. The architecture is designed for "Context Efficiency," allowing users to compose specialized capabilities from **185 agents**, **153 skills**, and **100 commands** without incurring the token overhead of a monolithic system. [README.md:9-10](), [README.md:15-19]()

## Marketplace Registry

The entire ecosystem is governed by a central registry file that acts as the source of truth for plugin discovery and installation.

**File Location**: `.claude-plugin/marketplace.json` [CLAUDE.md:9-9]()

### Registry Structure

The `marketplace.json` file contains global metadata and an array of plugin definitions. This structure allows Claude Code to index the entire repository without loading individual agent prompts into the active context. [README.md:52-52]()

```mermaid
graph TB
    subgraph "Registry: marketplace.json"
        Root["marketplace.json<br/>(Root Object)"]
        Meta["metadata<br/>version: 1.6.0"]
        Owner["owner<br/>Seth Hobson"]
        Plugins["plugins[]<br/>(80 Definitions)"]
        
        Root --> Meta
        Root --> Owner
        Root --> Plugins
        
        subgraph "Code Entity: Plugin Definition"
            P["Plugin Object"]
            PName["name: 'python-development'"]
            PSource["source: './plugins/python-development'"]
            PCat["category: 'languages'"]
            PVer["version: '1.2.0'"]
            
            P --> PName
            P --> PSource
            P --> PCat
            P --> PVer
        end
        
        Plugins --> P
    end
```

**Registry Schema Details**

| Field | Type | Description | Source |
|-------|------|-------------|--------|
| `name` | string | Marketplace identifier: `claude-code-workflows` | [.claude-plugin/marketplace.json:2-2]() |
| `metadata.version` | string | Current version: `1.6.0` | [.claude-plugin/marketplace.json:10-10]() |
| `plugins[]` | array | List of 80 plugin objects | [.claude-plugin/marketplace.json:12-12]() |

**Plugin Definition Schema**

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Unique identifier used in `/plugin install` |
| `source` | string | Relative filesystem path to the plugin directory |
| `category` | string | One of 25 functional categories (e.g., `ai-ml`, `testing`) |
| `description`| string | Human-readable summary of capabilities |

Sources: [.claude-plugin/marketplace.json:1-12](), [.claude-plugin/marketplace.json:13-200](), [CLAUDE.md:9-9]()

## Plugin Directory Structure

Each of the 80 plugins is a self-contained unit located within the `plugins/` directory. This isolation ensures that a plugin's internal agents, commands, and skills do not leak into the global context unless specifically installed. [README.md:32-37]()

### Standard Layout

The system uses an auto-discovery mechanism where agents, commands, and skills are identified by their presence in specific subdirectories. [CLAUDE.md:71-72]()

```mermaid
graph TD
    subgraph "Filesystem: plugins/backend-development/"
        Root[".claude-plugin/plugin.json"]
        AgentsDir["agents/"]
        CmdsDir["commands/"]
        SkillsDir["skills/"]
        
        Root --- AgentsDir
        Root --- CmdsDir
        Root --- SkillsDir
        
        subgraph "Code Entity: Agents"
            A1["backend-architect.md"]
            A2["graphql-architect.md"]
        end
        
        subgraph "Code Entity: Commands"
            C1["feature-development.md"]
        end
        
        subgraph "Code Entity: Skills"
            S1["api-design-principles/SKILL.md"]
            S2["architecture-patterns/SKILL.md"]
        end
        
        AgentsDir --> A1
        AgentsDir --> A2
        CmdsDir --> C1
        SkillsDir --> S1
        SkillsDir --> S2
    end
```

### Component Types

1.  **Agents** (`agents/`): Markdown files with YAML frontmatter defining a specialized persona and its assigned model tier (Opus/Sonnet/Haiku/Inherit). [CLAUDE.md:29-39](), [docs/agents.md:11-22]()
2.  **Commands** (`commands/`): Markdown files that define slash commands (e.g., `/plugin-name:command`). These often act as entry points for multi-agent orchestrators. [CLAUDE.md:60-67](), [docs/usage.md:16-20]()
3.  **Skills** (`skills/`): Knowledge packages following the 3-layer progressive disclosure architecture. Each skill must have a `SKILL.md` file. [CLAUDE.md:41-58](), [docs/agent-skills.md:7-12]()

Sources: [CLAUDE.md:10-16](), [docs/architecture.md:79-135](), [docs/architecture.md:137-166]()

## Installation Workflow

The marketplace utilizes a two-phase installation model to keep the LLM context window clean. [README.md:32-39]()

### Phase 1: Marketplace Registration
The user adds the entire repository as a source. This loads the `marketplace.json` but **no agents or tools** are active yet.
```bash
/plugin marketplace add wshobson/agents
```
[README.md:44-52]()

### Phase 2: Selective Installation
The user installs only the specific plugins needed for the current task.
```bash
/plugin install python-development
```
[README.md:54-82]()

### Installation Logic and Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant CC as Claude Code CLI
    participant M as marketplace.json
    participant P as Plugin Directory
    
    U->>CC: /plugin install [name]
    CC->>M: Resolve [name] to source path
    M-->>CC: Return "./plugins/[name]"
    CC->>P: Scan agents/*.md
    P-->>CC: Load System Prompts (185 total across system)
    CC->>P: Scan commands/*.md
    P-->>CC: Register Slash Commands (100 total across system)
    CC->>P: Scan skills/*/SKILL.md
    P-->>CC: Register Activation Triggers (153 total across system)
    CC-->>U: Plugin Ready (Minimal Tokens Used)
```

Sources: [README.md:30-41](), [README.md:82-101](), [docs/usage.md:12-36]()

## 25-Category Organization

To manage 80 plugins effectively, the marketplace uses a 25-category taxonomy. This prevents "plugin bloat" by encouraging single-purpose, granular tools. [README.md:27-27]()

| Category | Plugin Count (Approx) | Purpose |
| :--- | :--- | :--- |
| **Development** | 6 | Core coding: `debugging-toolkit`, `backend-development`. [docs/plugins.md:113-122]() |
| **AI & ML** | 5 | LLM apps: `llm-application-dev`, `agent-orchestration`. [docs/architecture.md:47-47]() |
| **Infrastructure** | 5 | Cloud/Ops: `kubernetes-operations`, `cloud-infrastructure`. [docs/architecture.md:46-46]() |
| **Security** | 4 | Hardening: `security-scanning`, `security-compliance`. [docs/architecture.md:43-43]() |
| **Languages** | 7 | Deep language expertise: `python-development`, `javascript-typescript`. [docs/architecture.md:45-45]() |
| **Workflows** | 5 | Orchestration: `full-stack-orchestration`, `conductor`. [docs/plugins.md:131-139]() |
| **Documentation**| 4 | Technical writing: `c4-architecture`, `code-documentation`. [docs/plugins.md:123-130]() |

Sources: [README.md:23-29](), [docs/architecture.md:35-48](), [docs/plugins.md:111-160]()

## Architectural Design Principles

### 1. Single Responsibility Principle (SRP)
Each plugin is optimized for a single domain. For example, `python-development` loads 3 Python agents, 1 scaffolding tool, and makes 16 skills available (~1000 tokens), rather than loading the entire marketplace. [README.md:40-41](), [docs/architecture.md:7-13]()

### 2. Progressive Disclosure
Skills are registered by metadata (name/trigger) during installation but their full content is only disclosed when a specific trigger condition is met in natural language. This prevents unnecessary token usage. [README.md:38-38](), [docs/architecture.md:168-176]()

### 3. Context Efficiency
By keeping the average component count per plugin to **3.6**, the system adheres to Anthropic's 2-8 component pattern for optimal LLM performance. [README.md:28-28](), [docs/architecture.md:11-12]()

### 4. Three-Tier Model Strategy
Agents are assigned specific models based on task complexity:
*   **Tier 1 (Opus 4.7)**: Architecture, security, and complex review. [CLAUDE.md:85-85]()
*   **Tier 2 (Sonnet 4.6)**: General development, testing, and debugging. [CLAUDE.md:87-87]()
*   **Tier 3 (Haiku 4.5)**: Fast operations, SEO, and simple tasks. [CLAUDE.md:88-88]()

Sources: [README.md:3-3](), [README.md:21-29](), [docs/architecture.md:5-34](), [docs/architecture.md:189-198](), [CLAUDE.md:81-89]()

---

# Page: Agents & Four-Tier Model Selection

# Agents & Four-Tier Model Selection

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
- [plugins/application-performance/agents/performance-engineer.md](plugins/application-performance/agents/performance-engineer.md)
- [plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md](plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md)
- [plugins/comprehensive-review/agents/security-auditor.md](plugins/comprehensive-review/agents/security-auditor.md)
- [plugins/full-stack-orchestration/agents/performance-engineer.md](plugins/full-stack-orchestration/agents/performance-engineer.md)
- [plugins/full-stack-orchestration/agents/security-auditor.md](plugins/full-stack-orchestration/agents/security-auditor.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)
- [plugins/observability-monitoring/agents/performance-engineer.md](plugins/observability-monitoring/agents/performance-engineer.md)
- [plugins/performance-testing-review/agents/performance-engineer.md](plugins/performance-testing-review/agents/performance-engineer.md)
- [plugins/security-compliance/agents/security-auditor.md](plugins/security-compliance/agents/security-auditor.md)
- [plugins/security-scanning/agents/security-auditor.md](plugins/security-scanning/agents/security-auditor.md)

</details>



This page documents the **185 specialized agents** in the `claude-code-workflows` repository and the strategic **four-tier model assignment strategy** (Opus 4.7, Sonnet 4.6, Haiku 4.5, and Inherit) that optimizes for performance, reasoning depth, and token efficiency. Each agent is assigned to a specific Claude model based on task complexity, architectural criticality, and computational requirements.

For information about agent skills and progressive disclosure, see [Skills & Progressive Disclosure](2.3). For multi-agent workflow coordination, see [Commands & Multi-Agent Orchestration](2.4).

---

## Agent Overview

The repository contains **185 specialized agents** organized into 25 categories. Each agent is a domain expert implemented as a markdown file with YAML frontmatter specifying its `name`, `description`, and `model` assignment.

### Agent Distribution by Domain
- **Architecture & System Design**: Agents for high-level planning (e.g., `backend-architect`, `cloud-architect`, `kubernetes-architect`) [docs/agents.md:7-23]().
- **Programming Languages**: Extensive coverage including Systems (Rust, Go), Web (JS/TS, Python), JVM (Java, Kotlin, C#), and Functional (Haskell, Elixir) paradigms [docs/agents.md:37-80]().
- **Infrastructure & Operations**: Focused on cloud-native delivery (e.g., `devops-troubleshooter`, `terraform-specialist`, `service-mesh-expert`) [docs/agents.md:17-20](), [docs/architecture.md:44-46]().
- **Quality & Security**: Specialized auditors and reviewers (e.g., `security-auditor`, `code-reviewer`, `architect-reviewer`) [docs/agents.md:11-16](), [docs/architecture.md:51-55]().
- **AI & ML Engineering**: Agents for LLM app dev and MLOps (e.g., `ai-engineer`, `mlops-engineer`, `vector-database-engineer`) [README.md:16-18]().
- **Documentation & C4**: Specialized agents for the four levels of C4 architecture (`c4-context`, `c4-container`, `c4-component`, `c4-code`) [docs/architecture.md:119-124]().

Agents are invoked either through natural language reasoning ("Use backend-architect to design the API") or explicit slash commands (e.g., `/full-stack-orchestration:full-stack-feature`) [docs/usage.md:7-11]().

**Sources:** [README.md:9-19](), [docs/agents.md:1-3](), [docs/architecture.md:51-55](), [CLAUDE.md:3]()

---

## Four-Tier Model Strategy

The system implements a **strategic model assignment strategy** updated for the latest Claude models. Each of the 185 agents is assigned to a tier based on the reasoning density required for their specific domain.

### Model Tier Assignment Logic

| Tier | Model | Use Case | Rationale |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Opus 4.7** | Architecture, Security, Review | High-stakes reasoning where errors are costly [CLAUDE.md:85](). |
| **Tier 2** | **Inherit** | Complex/Variable Tasks | User chooses model via `claude --model` [CLAUDE.md:86](). |
| **Tier 3** | **Sonnet 4.6**| Implementation, Testing, Debugging | Balanced intelligence and speed for coding [CLAUDE.md:87](). |
| **Tier 4** | **Haiku 4.5** | Fast Ops, SEO, Simple Tasks | High-volume, deterministic utility tasks [CLAUDE.md:88](). |

**Sources:** [README.md:3-9](), [CLAUDE.md:81-89](), [docs/architecture.md:199-213]()

### Model Selection Decision Flow

The following diagram bridges the **Natural Language Space** (User Requirements) to the **Code Entity Space** (Specific Agent Files and Model Configs).

**Title: Model Selection & Agent Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ["User Request: 'Design a secure microservice'"]
    end

    subgraph "DecisionEngine"
        Q1{"Critical Architecture<br/>or Security?"}
        Q2{"Standard Implementation<br/>or Debugging?"}
        Q3{"Procedural or<br/>Utility Task?"}
    end

    subgraph "CodeEntitySpace"
        OPUS_A["Agent: backend-architect.md<br/>model: opus"]
        SONNET_A["Agent: python-pro.md<br/>model: sonnet"]
        HAIKU_A["Agent: c4-code.md<br/>model: haiku"]
        INHERIT_A["Agent: performance-engineer.md<br/>model: inherit"]
    end

    REQ --> Q1
    Q1 -- "Yes" --> OPUS_A
    Q1 -- "No" --> Q2
    Q2 -- "Yes" --> SONNET_A
    Q2 -- "No" --> Q3
    Q3 -- "Yes" --> HAIKU_A
    Q3 -- "No" --> INHERIT_A
```
**Sources:** [docs/agents.md:11-16](), [CLAUDE.md:81-89](), [plugins/application-performance/agents/performance-engineer.md:1-5]()

---

## Detailed Tier Characteristics

### Tier 1: Opus 4.7 (Reasoning Density)
Opus is reserved for agents that make decisions with significant downstream impact.
- **Key Agents:** `backend-architect.md`, `security-auditor.md`, `architect-review.md`, `graphql-architect.md`.
- **Implementation:** Defined in frontmatter via `model: opus` [CLAUDE.md:31-35]().
- **Rationale:** Handles architecture, security hardening, and high-level review where error-free reasoning is prioritized over speed [CLAUDE.md:85]().

**Sources:** [docs/agents.md:8-22](), [docs/architecture.md:205-207]()

### Tier 2: Inherit (Flexibility)
Agents using `model: inherit` allow the user to control the reasoning depth based on the specific context of the project.
- **Key Agents:** `performance-engineer.md`, `haskell-pro.md`.
- **Behavior:** These agents adopt the model currently set in the user's Claude Code session [CLAUDE.md:86]().
- **Rationale:** Allows users to scale from Haiku (for simple perf checks) to Opus (for complex bottleneck analysis) using the same agent profile [plugins/application-performance/agents/performance-engineer.md:1-5]().

**Sources:** [plugins/functional-programming/agents/haskell-pro.md:1-5](), [plugins/application-performance/agents/performance-engineer.md:1-5]()

### Tier 3: Sonnet 4.6 (Implementation Workhorse)
Sonnet is the default for implementation-heavy agents.
- **Key Agents:** `python-pro.md`, `typescript-pro.md`, `java-pro.md`, `rust-pro.md`.
- **Rationale:** Provides the best balance of coding proficiency and latency for generating features, tests, and debugging code [CLAUDE.md:87]().

**Sources:** [docs/agents.md:40-75](), [docs/architecture.md:205-207]()

### Tier 4: Haiku 4.5 (Token Efficiency)
Haiku is used for high-volume, structured tasks.
- **Key Agents:** `c4-code.md`, `seo-meta-optimizer.md`, `reference-builder.md`.
- **Rationale:** Ideal for tasks like extracting function signatures or optimizing metadata where deep reasoning is not required, reducing overall token costs [CLAUDE.md:88]().

**Sources:** [docs/agents.md:130, 157-204](), [docs/architecture.md:205-207]()

---

## Hybrid Orchestration Patterns

The system frequently uses "Multi-Model Chains" where high-tier models supervise lower-tier models.

### The C4 Documentation Workflow
This workflow demonstrates model tiering across a single multi-phase command: `/c4-architecture:c4-architecture`.

**Title: C4 Workflow Data Flow & Model Tiering**
```mermaid
sequenceDiagram
    participant CMD as "Command: c4-architecture.md"
    participant L4 as "Agent: c4-code.md (haiku)"
    participant L3 as "Agent: c4-component.md (sonnet)"
    participant L2 as "Agent: c4-container.md (sonnet)"
    participant L1 as "Agent: c4-context.md (sonnet)"

    Note over CMD: Phase 1: Bottom-Up Analysis
    CMD->>L4: Analyze /src subdirectories
    L4-->>CMD: Extract signatures (c4-code-*.md)
    
    Note over CMD: Phase 2: Synthesis
    CMD->>L3: Group code into components
    L3-->>CMD: Component boundaries (c4-component-*.md)
    
    Note over CMD: Phase 3: Infrastructure Mapping
    CMD->>L2: Map components to containers
    L2-->>CMD: Container docs (c4-container.md)
    
    Note over CMD: Phase 4: Business Context
    CMD->>L1: Create System Context diagram
    L1-->>CMD: Final Context (c4-context.md)
```
**Sources:** [docs/usage.md:122](), [docs/architecture.md:119-124](), [CLAUDE.md:85-88]()

### Cost/Performance Rationale
In complex workflows like `full-stack-orchestration`, model selection ensures that:
1. **Opus (`backend-architect`)** defines the API contract [docs/agents.md:13]().
2. **Sonnet (`python-pro`)** implements the business logic [docs/agents.md:54]().
3. **Haiku (`c4-code`)** documents the resulting code structure [docs/architecture.md:121]().

**Sources:** [README.md:3-9](), [docs/architecture.md:199-213]()

---

## Summary of Agent Categories

| Category | Typical Model | Example Agent Entity |
| :--- | :--- | :--- |
| **System Architecture** | Opus 4.7 | `plugins/backend-development/agents/backend-architect.md` |
| **Security/Audit** | Opus 4.7 | `plugins/comprehensive-review/agents/architect-review.md` |
| **Language Pro** | Sonnet 4.6 | `plugins/python-development/agents/python-pro.md` |
| **Cloud Ops** | Sonnet 4.6 | `plugins/cloud-infrastructure/agents/cloud-architect.md` |
| **Performance** | Inherit | `plugins/application-performance/agents/performance-engineer.md` |

**Sources:** [docs/agents.md:8-130](), [docs/architecture.md:41-47](), [CLAUDE.md:81-89]()

---

# Page: Skills & Progressive Disclosure

# Skills & Progressive Disclosure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/backend-development/skills/architecture-patterns/SKILL.md](plugins/backend-development/skills/architecture-patterns/SKILL.md)
- [plugins/backend-development/skills/architecture-patterns/references/advanced-patterns.md](plugins/backend-development/skills/architecture-patterns/references/advanced-patterns.md)
- [plugins/backend-development/skills/saga-orchestration/SKILL.md](plugins/backend-development/skills/saga-orchestration/SKILL.md)
- [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md](plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md)
- [plugins/business-analytics/skills/kpi-dashboard-design/SKILL.md](plugins/business-analytics/skills/kpi-dashboard-design/SKILL.md)
- [plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md](plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md)
- [plugins/documentation-standards/.claude-plugin/plugin.json](plugins/documentation-standards/.claude-plugin/plugin.json)
- [plugins/documentation-standards/skills/hads/SKILL.md](plugins/documentation-standards/skills/hads/SKILL.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)
- [plugins/incident-response/skills/incident-runbook-templates/SKILL.md](plugins/incident-response/skills/incident-runbook-templates/SKILL.md)
- [plugins/plugin-eval/src/plugin_eval/layers/static.py](plugins/plugin-eval/src/plugin_eval/layers/static.py)
- [plugins/plugin-eval/tests/test_static.py](plugins/plugin-eval/tests/test_static.py)

</details>



This document details the agent skills system in the `claude-agents` repository: the 153 specialized knowledge packages that extend Claude's capabilities through a three-layer progressive disclosure architecture. This system provides deep domain expertise across 81 plugins while maintaining significant token reduction compared to loading all knowledge upfront.

## Purpose and Scope

Skills are modular knowledge packages following Anthropic's [Agent Skills Specification](https://github.com/anthropics/skills/blob/main/agent_skills_spec.md). They provide Claude with deep expertise in specific domains (e.g., `k8s-manifest-generator`, `rag-implementation`, `saga-orchestration`) without loading the entire knowledge base into the context window [docs/agent-skills.md:1-12]().

## Three-Layer Progressive Disclosure Architecture

The progressive disclosure system prevents token waste by loading skill knowledge incrementally. This architecture is critical for supporting 153 skills within Claude's context window.

### Layer 1: Metadata (Frontmatter)
The metadata layer consists of YAML frontmatter that is always present in Claude's context for every installed skill. This allows Claude to identify relevance without loading full content.

*   **File Location**: `SKILL.md` header [CLAUDE.md:41-58]()
*   **Content**: Name and activation criteria.
*   **Token Cost**: Minimal (~10-20 tokens).

### Layer 2: Instructions (Core Content)
When a skill's activation criteria match the user's request, the Instructions layer loads. This contains the core guidance, patterns, and "MUST/NEVER" constraints.

*   **File Location**: `SKILL.md` body [CLAUDE.md:41-58]()
*   **Content**: Strategic guidance and domain-specific rules.
*   **Token Cost**: Moderate (~200-800 tokens).

### Layer 3: Resources & Assets (Deep Knowledge)
The Resources layer loads only when explicitly requested or when detailed implementation examples are needed.

*   **File Location**: `references/` and `assets/` directories [CLAUDE.md:41-58]()
*   **Content**: Supporting material, templates, and complex configurations.
*   **Token Cost**: High (loaded on demand).

**Title: Natural Language to Code Entity Mapping (Progressive Disclosure)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Implement a distributed transaction'"]
    end

    subgraph "Layer 1: Metadata (Frontmatter)"
        Trigger["Match: 'distributed transactions' + 'saga'"]
        SkillRef["Skill: saga-orchestration"]
    end

    subgraph "Layer 2: Instructions (SKILL.md)"
        Logic["Load: plugins/backend-development/skills/saga-orchestration/SKILL.md"]
        Phil["Approach: Orchestration vs Choreography"]
    end

    subgraph "Layer 3: Resources (Code Entity Space)"
        Res1["plugins/.../references/advanced-patterns.md"]
        
        Code1["Class: SagaOrchestrator"]
        Code2["Class: SagaStep"]
        Code3["Method: define_steps()"]
    end

    UserReq --> Trigger
    Trigger --> SkillRef
    SkillRef --> Logic
    Logic --> Res1
    Res1 --> Code1
    Res1 --> Code2
    Res1 --> Code3
```
**Sources:** [plugins/backend-development/skills/saga-orchestration/SKILL.md:1-103](), [docs/agent-skills.md:7-12](), [CLAUDE.md:41-58]()

## Skill Activation Triggers

Skills activate automatically when Claude detects pattern matches between user requests and the `description` field in the YAML frontmatter.

### Activation Pattern Examples

| Skill Name | Activation Trigger Phrase (Description) | File Path |
|------------|---------------------------|-----------|
| `saga-orchestration` | "Use this skill when implementing distributed transactions across microservices..." | [plugins/backend-development/skills/saga-orchestration/SKILL.md:3-3]() |
| `hads` | "Use when writing technical documentation... readable by both humans and AI models." | [plugins/documentation-standards/skills/hads/SKILL.md:3-3]() |
| `architecture-patterns` | "Use this skill when designing clean architecture for a new microservice..." | [plugins/backend-development/skills/architecture-patterns/SKILL.md:3-3]() |
| `deployment-pipeline-design` | "Use this skill when designing zero-downtime deployment pipelines..." | [plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md:3-3]() |

### Multi-Skill Coordination
Complex requests trigger multiple specialized skills. For example, designing a secure Kubernetes deployment triggers both `k8s-security-policies` and `deployment-pipeline-design`.

**Title: Multi-Skill Activation & Context Synthesis**
```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude (Orchestrator)
    participant S1 as Skill: architecture-patterns
    participant S2 as Skill: saga-orchestration

    U->>C: "Design a microservice for order fulfillment"
    Note over C: Scans Layer 1 Metadata
    C->>S1: Activate (Match: 'microservice architecture')
    C->>S2: Activate (Match: 'order fulfillment')
    
    S1-->>C: Provides Clean Architecture (Layers/Entities)
    S2-->>C: Provides Saga Orchestration (Compensation)
    
    Note over C: Synthesizes Layer 2 Instructions
    C->>U: Returns implementation: Layered Service with Saga Orchestrator
```
**Sources:** [plugins/backend-development/skills/architecture-patterns/SKILL.md:3-8](), [plugins/backend-development/skills/saga-orchestration/SKILL.md:3-8]()

## Token Optimization Strategies

The system handles 153 skills by minimizing the "Context Tax" through structural enforcement:

1.  **Static Constraints**: The `StaticAnalyzer` in `plugin-eval` enforces a `_BLOATED_LINE_THRESHOLD` of 800 lines. If a `SKILL.md` exceeds this without using a `references/` directory, it is flagged as an anti-pattern [plugins/plugin-eval/src/plugin_eval/layers/static.py:31-159]().
2.  **Directive Density**: The system monitors the density of `MUST/ALWAYS/NEVER` directives. Exceeding 15 such directives triggers an `OVER_CONSTRAINED` penalty, as it reduces model flexibility and increases token noise [plugins/plugin-eval/src/plugin_eval/layers/static.py:22-117]().
3.  **HADS Standard**: Documentation skills like `hads` teach Claude to use specific blocks (`[SPEC]`, `[NOTE]`, `[BUG]`) to allow AI models to skip human-centric context when scanning for facts [plugins/documentation-standards/skills/hads/SKILL.md:19-47]().

### Token Comparison Table

| State | Context Usage (Approx) | Logic |
|-------|------------------------|-------------|
| **Registry Idle** | 0 tokens | `marketplace.json` is not in active context. |
| **Plugin Installed** | ~200 tokens | Layer 1 Metadata for all skills in that plugin. |
| **Skill Activated** | ~800 tokens | Layer 1 Metadata + Layer 2 `SKILL.md` content. |
| **Resource Loaded** | ~2,500+ tokens | Layer 1 + Layer 2 + Layer 3 (Specific Resource file). |

**Sources:** [docs/plugin-eval.md:145-160](), [plugins/plugin-eval/src/plugin_eval/layers/static.py:12-19](), [CLAUDE.md:124-126]()

## Quality Evaluation (PluginEval)

The `StaticAnalyzer` class deterministically evaluates skill quality using the following weights:

| Dimension | Weight | Metric |
|-----------|--------|--------|
| `frontmatter_quality` | 35% | Presence of clear "Use when" triggers. |
| `orchestration_wiring` | 25% | Documentation of inputs and outputs. |
| `progressive_disclosure` | 15% | Proper use of `references/` and `assets/`. |
| `token_efficiency` | 10% | Directive density and line count optimization. |

**Sources:** [plugins/plugin-eval/src/plugin_eval/layers/static.py:12-19](), [docs/plugin-eval.md:151-158]()

---

# Page: Commands & Multi-Agent Orchestration

# Commands & Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/agent-orchestration/.claude-plugin/plugin.json](plugins/agent-orchestration/.claude-plugin/plugin.json)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/performance-testing-review/.claude-plugin/plugin.json](plugins/performance-testing-review/.claude-plugin/plugin.json)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



## Purpose and Scope

This page explains the **command system** and **multi-agent orchestration patterns** that enable complex workflows in the `agents` repository. Commands provide structured interfaces for invoking agents, while orchestrators coordinate multiple specialized agents across sequential phases to accomplish sophisticated tasks like full-stack feature development, incident response, and performance optimization.

The system features **100 commands/tools** and **16 dedicated multi-agent workflow orchestrators** that manage state, handle checkpoints, and pass context between specialized subagents.

**Sources:** [README.md:14-19](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-4]()

## Command Architecture

### Command Definition Structure

Commands are defined as Markdown files within plugin directories at `plugins/*/commands/*.md`. Each command specifies orchestration logic using structured prompts that invoke agents via the `Task` tool.

**Command file anatomy:**

```
plugins/{plugin-name}/commands/{command-name}.md
├── YAML Frontmatter (Description, Argument Hints)
├── Critical Behavioral Rules (State management, order, checkpoints)
├── Pre-flight Checks (Session resume/initialization)
├── Phase Definitions (Phases 1-N)
│   ├── Step-by-step Task tool invocations
│   ├── subagent_type specification
│   └── Accumulated context passing
└── Phase Checkpoints (User approval gates)
```

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-113](), [plugins/application-performance/commands/performance-optimization.md:1-18]()

### Command State Management

Orchestrators maintain state in a local `.{command-name}/state.json` file to support long-running workflows and recovery from failures. This prevents context window overflow by persisting progress to disk.

```json
{
  "target": "$ARGUMENTS",
  "status": "in_progress",
  "current_step": 1,
  "current_phase": 1,
  "completed_steps": [],
  "files_created": [],
  "started_at": "ISO_TIMESTAMP",
  "last_updated": "ISO_TIMESTAMP"
}
```

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:41-57](), [plugins/application-performance/commands/performance-optimization.md:42-57]()

### Command Invocation and Discovery

The marketplace tracks 100 tools/commands across the plugin ecosystem. These are registered in `marketplace.json` under each plugin's metadata.

| Invocation Method | Syntax | Use Case |
|-------------------|--------|----------|
| **Slash Command** | `/plugin:command [args]` | Explicit workflow orchestration |
| **Natural Language** | "Optimize my app's latency" | Implicit routing to `performance-optimization` |

**Sources:** [README.md:128-130](), [plugins/application-performance/commands/performance-optimization.md:1-4]()

## Multi-Agent Orchestration Patterns

### Phase-Based Coordination

Orchestrators organize work into sequential phases. Each phase ensures proper dependency resolution—later phases receive context outputs from earlier phases stored in specific markdown files (e.g., `01-requirements.md`).

**Phase structure pattern:**

```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ["User Requirement"]
    end

    subgraph "Code Entity Space"
        P1["Phase 1:<br/>Discovery & Design"]
        P2["Phase 2:<br/>Implementation"]
        P3["Phase 3:<br/>Validation"]
        
        S1["state.json<br/>(Session Tracking)"]
        F1[".feature-dev/01-requirements.md"]
        F2[".feature-dev/02-architecture.md"]
        
        TASK["Task Tool<br/>(subagent_type)"]
    end

    REQ --> P1
    P1 --> S1
    P1 --> TASK
    TASK --> F1
    F1 --> P2
    P2 --> F2
    F2 --> P3
```

**Sources:** [plugins/backend-development/commands/feature-development.md:8-17](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:68-160]()

### Critical Behavioral Rules

All orchestrators enforce a strict execution model defined in their source files:
1. **Sequential Execution**: Steps must be executed in order without skipping. [plugins/full-stack-orchestration/commands/full-stack-feature.md:12-12]()
2. **File-Based Context**: Agents must read from output files in the command's hidden directory rather than relying on context window memory. [plugins/full-stack-orchestration/commands/full-stack-feature.md:13-13]()
3. **Phase Checkpoints**: Explicit user approval is required at the end of major phases using the `AskUserQuestion` tool. [plugins/full-stack-orchestration/commands/full-stack-feature.md:14-14]()
4. **Local Agents Only**: `subagent_type` references must use agents bundled within the same plugin or `general-purpose`. [plugins/full-stack-orchestration/commands/full-stack-feature.md:16-16]()
5. **No Autonomous Planning**: Orchestrators are forbidden from using `EnterPlanMode` as they represent the plan themselves. [plugins/full-stack-orchestration/commands/full-stack-feature.md:17-17]()

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:8-17](), [plugins/application-performance/commands/performance-optimization.md:8-18]()

### Context Passing Architecture

The `Task` tool facilitates passing data between specialized agents by injecting the contents of previous step files into the prompt of the next agent.

```mermaid
sequenceDiagram
    participant Orchestrator as "Command Orchestrator"
    participant A1 as "backend-architect"
    participant A2 as "python-pro"
    participant A3 as "security-auditor"

    Orchestrator->>A1: Task(prompt, subagent_type)
    A1-->>Orchestrator: Write 02-architecture.md
    Note over Orchestrator: Read 02-architecture.md
    Orchestrator->>A2: Task(prompt + 02-architecture.md)
    A2-->>Orchestrator: Write 03-backend.md
    Note over Orchestrator: Read 03-backend.md
    Orchestrator->>A3: Task(prompt + 03-backend.md)
    A3-->>Orchestrator: Write 05-security-audit.md
```

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:133-202](), [plugins/comprehensive-review/commands/full-review.md:191-214]()

## Major Workflow Orchestrators

The system includes 16 primary orchestrators for complex multi-agent tasks:

| Orchestrator | Plugin | Primary Subagents |
|--------------|--------|-------------------|
| `full-stack-feature` | full-stack-orchestration | `database-architect`, `backend-architect`, `frontend-developer`, `security-auditor` |
| `incident-response` | incident-response | `incident-responder`, `observability-engineer`, `debugger` |
| `performance-optimization` | application-performance | `performance-engineer`, `observability-engineer`, `database-optimizer` |
| `full-review` | comprehensive-review | `code-reviewer`, `architect-review`, `security-auditor`, `performance-engineer` |
| `legacy-modernize` | framework-migration | `legacy-modernizer`, `architect-review`, `test-automator` |
| `smart-fix` | incident-response | `error-detective`, `debugger`, `code-reviewer`, `test-automator` |
| `data-driven-feature` | data-engineering | `data-scientist`, `business-analyst`, `backend-architect` |
| `git-workflow` | git-pr-workflows | `code-reviewer`, `test-automator`, `deployment-engineer` |
| `multi-platform` | multi-platform-apps | `backend-architect`, `ui-ux-designer`, `mobile-developer` |

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-5](), [plugins/incident-response/commands/incident-response.md:1-5](), [plugins/application-performance/commands/performance-optimization.md:1-5](), [plugins/comprehensive-review/commands/full-review.md:1-5](), [plugins/multi-platform-apps/commands/multi-platform.md:1-4]()

## Full-Stack Feature Orchestration Example

The `full-stack-feature` command demonstrates the coordination of multiple agents across 4 distinct phases.

```mermaid
graph TD
    subgraph "Phase 1: Foundation"
        REQ["Requirements Gathering<br/>(Interactive Q&A)"]
        DB["Database Architect<br/>(general-purpose)"]
        ARCH["Full-Stack Architect<br/>(general-purpose)"]
    end

    subgraph "Phase 2: Implementation"
        BE["Backend Implementation<br/>(backend-architect)"]
        FE["Frontend Implementation<br/>(frontend-developer)"]
    end

    subgraph "Phase 3: Quality"
        TEST["Test Execution<br/>(test-automator)"]
        SEC["Security Audit<br/>(security-auditor)"]
    end

    REQ -->|01-requirements.md| DB
    DB -->|02-database-design.md| ARCH
    ARCH -->|03-architecture.md| BE
    ARCH -->|03-architecture.md| FE
    BE -->|04-backend.md| TEST
    FE -->|05-frontend.md| TEST
    TEST -->|06-test-results.md| SEC
```

**Execution Flow:**
1. **Interactive Discovery**: Uses `AskUserQuestion` to gather problem statements and constraints. [plugins/full-stack-orchestration/commands/full-stack-feature.md:70-82]()
2. **Database Design**: `database-architect` defines ERDs and migrations. [plugins/full-stack-orchestration/commands/full-stack-feature.md:129-154]()
3. **Implementation**: Parallel or sequential tasks for `backend-architect` and `frontend-developer`. [plugins/full-stack-orchestration/commands/full-stack-feature.md:174-202]()
4. **Security Hardening**: `security-auditor` performs OWASP Top 10 analysis on the new code. [plugins/security-scanning/commands/security-hardening.md:69-91]()

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:68-202](), [plugins/security-scanning/commands/security-hardening.md:1-160]()

## Specialized Orchestration Patterns

### Incident Response & Smart Fix
The `incident-response` orchestrator uses `P0-P3` severity levels to adjust its behavior. It coordinates `incident-responder` for immediate mitigation and `debugger` for root cause analysis.
- **Detection**: Rapid observability sweep using `observability-engineer` for trace analysis and metrics correlation. [plugins/incident-response/commands/incident-response.md:97-121]()
- **Mitigation**: Immediate actions like traffic throttling, feature flag disabling, or rollbacks. [plugins/incident-response/commands/incident-response.md:127-152]()

### Performance Optimization
The `performance-optimization` command uses `performance-engineer` to establish baselines and identify bottlenecks via flame graphs and heap dumps.
- **Profiling**: Generate CPU flame graphs and trace I/O operations. [plugins/application-performance/commands/performance-optimization.md:69-93]()
- **UX Analysis**: Analysis of Core Web Vitals (LCP, FID, CLS) and perceived performance. [plugins/application-performance/commands/performance-optimization.md:133-160]()

### Data-Driven Features
The `data-driven-feature` orchestrator builds features guided by statistical insights.
- **EDA**: Performs Exploratory Data Analysis to identify user patterns. [plugins/data-engineering/commands/data-driven-feature.md:69-92]()
- **Experiment Design**: Calculates required sample size and defines control/treatment groups for A/B testing. [plugins/data-engineering/commands/data-driven-feature.md:123-155]()

**Sources:** [plugins/incident-response/commands/incident-response.md:1-180](), [plugins/application-performance/commands/performance-optimization.md:1-170](), [plugins/data-engineering/commands/data-driven-feature.md:1-178]()

---

# Page: Getting Started

# Getting Started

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



This document provides practical guidance for installing, configuring, and using the `claude-code-workflows` plugin marketplace. It covers the essential steps to add the marketplace, install plugins, and begin using the **185 specialized agents**, **153 skills**, and **100 commands** available across **80 focused plugins** [README.md:9]().

**Scope:** This page covers initial setup, basic usage patterns, and understanding the plugin architecture. For detailed installation procedures, see [Installation & Plugin Management](#3.1). For invocation methods, see [Using Slash Commands vs Natural Language](#3.2). For a complete walkthrough, see [Example: Your First Full-Stack Feature](#3.3).

## Prerequisites

Before installing plugins, you need:
- **Claude Code** - The CLI environment where plugins execute [README.md:9]().
- **Git repository** - A local codebase where Claude operates; plugins work within your project context [usage.md:148]().
- **Command-line access** - Plugin commands execute via slash commands in Claude [usage.md:14]().

**Note:** The marketplace and plugins do not load into context until explicitly installed. Adding the marketplace registry makes plugins available but does not consume significant tokens [README.md:52]().

## Understanding the Architecture

The system implements a three-tier hierarchy: marketplace → plugins → components. This granular design minimizes token usage by loading only what you need [README.md:15-19](), [architecture.md:3-12]().

### Marketplace Registry Architecture

The `marketplace.json` registry defines the marketplace metadata and lists all plugins with their source paths and categories.

```mermaid
graph TB
    subgraph "Marketplace Registry"
        MJ["marketplace.json<br/>.claude-plugin/marketplace.json<br/>80 plugin definitions"]
    end
    
    subgraph "Plugin Structure"
        P1["python-development<br/>plugins/python-development/"]
        P2["full-stack-orchestration<br/>plugins/full-stack-orchestration/"]
        P3["kubernetes-operations<br/>plugins/kubernetes-operations/"]
    end
    
    subgraph "Plugin Components"
        A["agents/<br/>python-pro.md<br/>django-pro.md<br/>fastapi-pro.md"]
        C["commands/<br/>python-scaffold.md"]
        S["skills/<br/>async-python-patterns/<br/>python-testing-patterns/"]
    end
    
    MJ -->|"Defines source path"| P1
    MJ -->|"Defines source path"| P2
    MJ -->|"Defines source path"| P3
    
    P1 -->|"Contains"| A
    P1 -->|"Contains"| C
    P1 -->|"Contains"| S
```

**Sources:** [README.md:15-19](), [.claude-plugin/marketplace.json:1-12](), [CLAUDE.md:7-16](), [architecture.md:79-127]()

### Plugin Installation Flow

When you add the marketplace, Claude registers the registry but loads no content. Installing a specific plugin like `python-development` loads only that plugin's agents, commands, and skill metadata layers [README.md:52-82]().

```mermaid
sequenceDiagram
    participant User
    participant Claude["Claude Code"]
    participant MP["marketplace.json"]
    participant Plugin["Plugin Directory<br/>plugins/python-development/"]
    participant Components["Agent/Command/Skill Files"]
    
    User->>Claude: /plugin marketplace add wshobson/agents
    Claude->>MP: Register marketplace
    MP-->>Claude: 80 plugins available<br/>(metadata only)
    Note over Claude: No agents/commands loaded<br/>Zero token cost
    
    User->>Claude: /plugin install python-development
    Claude->>MP: Lookup python-development source
    MP-->>Claude: ./plugins/python-development
    
    Claude->>Plugin: Load plugin manifest
    Plugin->>Components: Load agents/python-pro.md<br/>etc.
    Plugin->>Components: Load commands/python-scaffold.md
    Plugin->>Components: Load skill metadata
    
    Components-->>Claude: Agents, commands, skill metadata loaded
    Claude-->>User: Plugin installed and active
    
    Note over User,Claude: Skill instructions/resources<br/>load on-demand via progressive disclosure
```

**Sources:** [README.md:42-82](), [architecture.md:167-176]()

### Token Efficiency Through Granularity

The system uses a **Progressive Disclosure** architecture for its 153 skills to keep context windows lean [README.md:7]().

| Installation Level | Components Loaded | Token Cost | Example |
|-------------------|-------------------|------------|---------|
| **Marketplace Added** | Registry metadata only | ~0 tokens | `/plugin marketplace add` [README.md:52]() |
| **Plugin Installed** | Agents + Commands + Skill metadata | ~200-400 tokens | `python-development` loads 3 agents, 1 command, 16 skill metadata [README.md:40]() |
| **Skill Activated** | Skill instructions loaded | +200-500 tokens | `async-python-patterns` instructions when request mentions async Python [architecture.md:174]() |
| **Resource Requested** | Skill resources loaded | +500-2000 tokens | Code templates, architecture diagrams on explicit request [architecture.md:175]() |

**Sources:** [README.md:30-40](), [architecture.md:168-176]()

## Installation Quick Start

### Step 1: Add the Marketplace

Add the marketplace to Claude Code to make all 80 plugins available for installation [README.md:44-52]():

```bash
/plugin marketplace add wshobson/agents
```

### Step 2: Install Essential Plugins

Browse available plugins with `/plugin` and install the ones you need for your stack [README.md:54-80]():

```bash
# Essential development plugins
/plugin install python-development          # Python with 16 specialized skills
/plugin install javascript-typescript       # JS/TS with 4 specialized skills
/plugin install backend-development         # Backend APIs with 3 architecture skills

# Infrastructure & operations
/plugin install kubernetes-operations       # K8s with 4 deployment skills
/plugin install cloud-infrastructure        # AWS/Azure/GCP with 4 cloud skills

# Security & quality
/plugin install security-scanning           # SAST with security skill
/plugin install comprehensive-review       # Multi-perspective code analysis

# Full-stack orchestration
/plugin install full-stack-orchestration   # Multi-agent workflows
```

### Plugin vs Agent Naming

You install **plugins**, which bundle agents. You cannot install agents directly [README.md:84-86]().

```mermaid
graph LR
    subgraph "❌ WRONG: Cannot Install Agents Directly"
        W1["/plugin install typescript-pro"]
        W2["/plugin install python-pro"]
    end
    
    subgraph "✅ CORRECT: Install Plugins"
        C1["javascript-typescript"]
        C2["python-development"]
    end
    
    subgraph "Agents Loaded Automatically"
        A1["typescript-pro.md"]
        A2["python-pro.md"]
    end
    
    C1 --> A1
    C2 --> A2
```

**Sources:** [README.md:95-101]()

## Plugin Component Types

### Agents
Domain experts with deep knowledge. The system uses a **Four-Tier Model Strategy** (Opus 4.7, Sonnet 4.6, Haiku 4.5, Inherit) to balance performance and cost [README.md:3](), [CLAUDE.md:81-88]().
- **Opus (Tier 1)**: Used for architecture, security, and complex code review [CLAUDE.md:85]().
- **Sonnet (Tier 3)**: Used for documentation, testing, and general development [CLAUDE.md:87]().
- **Haiku (Tier 4)**: Used for fast operations and simple tasks [CLAUDE.md:88]().

### Commands
Namespaced slash commands for direct invocation of tools and workflows [usage.md:12-14]().
- **Syntax**: `/plugin-name:command-name [arguments]` [usage.md:18-20]().

### Skills
Modular knowledge packages that extend Claude's capabilities. Skills use three layers:
1. **Metadata**: Activation criteria (always loaded) [architecture.md:173]().
2. **Instructions**: Core guidance (loaded when activated) [architecture.md:174]().
3. **Resources**: Templates and examples (loaded on demand) [architecture.md:175]().

## Basic Usage Patterns

### Invocation Method 1: Slash Commands
Direct invocation for precise control and structured workflows [usage.md:30-35]().

```bash
/full-stack-orchestration:full-stack-feature "Implement user auth"
/unit-testing:test-generate path/to/file.py
/comprehensive-review:full-review
```

### Invocation Method 2: Natural Language
Claude reasons about which agents and skills to use based on your request [usage.md:37-45]().

```
"Use backend-architect to design the authentication API"
"Have security-auditor scan for OWASP vulnerabilities"
```

## Agent-Skill Activation Pattern

This diagram illustrates how a request triggers the progressive loading of expertise.

```mermaid
stateDiagram-v2
    [*] --> PluginInstalled: /plugin install backend-development
    
    state "Plugin Installed" as PluginInstalled {
        state "Agents Loaded" as Agents
        state "Skill Metadata Loaded" as Metadata
        
        Agents: backend-architect.md
        Metadata: api-design-principles
        Metadata: architecture-patterns
    }
    
    PluginInstalled --> RequestMatching: User: "Design a REST API"
    
    state "Criteria Matching" as RequestMatching {
        state "Pattern Recognition" as Match
        Match: "REST API" matches api-design-principles
    }
    
    RequestMatching --> SkillActivated: Criteria matched
    
    state "Skill Instructions Loaded" as SkillActivated {
        Patterns: RESTful design principles
        Practices: Versioning & Error handling
    }
    
    SkillActivated --> ResourcesLoaded: User: "Show API templates"
    
    state "Resources On-Demand" as ResourcesLoaded {
        Templates: OpenAPI specs
        Examples: CRUD operations
    }
    
    ResourcesLoaded --> Response: Generate response
    SkillActivated --> Response
    Response --> [*]
```

**Sources:** [README.md:38](), [architecture.md:167-176]()

## Common Troubleshooting

### "Plugin not found"
Use the full plugin name, not the agent name. If multiple marketplaces are registered, use the `@claude-code-workflows` suffix [README.md:103-105]().

### Plugins not loading
Clear the local cache and reinstall:
```bash
rm -rf ~/.claude/plugins/cache/claude-code-workflows && rm ~/.claude/plugins/installed_plugins.json
```
**Sources:** [README.md:107-111]()

## Next Steps

1. **[Installation & Plugin Management](#3.1)** — Detailed setup and marketplace navigation.
2. **[Using Slash Commands vs Natural Language](#3.2)** — Deep dive into invocation strategies.
3. **[Example: Your First Full-Stack Feature](#3.3)** — A complete end-to-end implementation walkthrough.

**Sources:** [README.md:115-130]()

---

# Page: Installation & Plugin Management

# Installation & Plugin Management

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



This document covers the mechanics of adding the plugin marketplace, browsing available plugins, and installing specific plugins into Claude Code. It explains the underlying implementation of the marketplace registry, the three-layer component loading strategy, and how the system achieves token efficiency through progressive disclosure.

---

## Adding the Marketplace

### Zero-Token Registry Implementation

The first step is adding the marketplace to Claude Code. This operation registers all **80 plugins** but **consumes zero tokens** because only plugin metadata is stored in the local registry, not the actual agents, commands, or skills.

```bash
/plugin marketplace add wshobson/agents
```

**Implementation Details:**
- Claude reads the root registry file: [.claude-plugin/marketplace.json:1-205]()
- It parses plugin definitions containing names, descriptions, and relative source paths.
- The system maps these names to their respective directories (e.g., `python-development` maps to `./plugins/python-development`).

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code Context<br/>(Token Budget)"
    participant Registry as "Local Plugin Registry"
    participant JSON as "marketplace.json"

    User->>Claude: "/plugin marketplace add<br/>wshobson/agents"
    Claude->>JSON: "Parse marketplace.json"
    JSON-->>Claude: "80 plugin definitions"
    Claude->>Registry: "Store metadata & source paths"
    Note over Registry: "name: llm-application-dev"<br/>"source: ./plugins/llm-application-dev"
    Registry-->>Claude: "Registration complete"
    Note over Claude: "⚡ 0 tokens consumed<br/>Metadata cached locally"
    Claude-->>User: "Marketplace added successfully"
```

**Diagram: Marketplace Registration Data Flow**

The registration process populates the local plugin database using metadata from the central `marketplace.json` file without injecting content into the active LLM context window.

Sources: [README.md:44-53](), [.claude-plugin/marketplace.json:1-12](), [CLAUDE.md:9]()

---

## Browsing and Discovery

### Listing Registered Plugins

Once the marketplace is added, users can browse the available plugins:

```bash
/plugin
```

The system organizes these plugins into **25 specialized categories** defined in the registry metadata.

| Category | Purpose | Example Plugins |
| :--- | :--- | :--- |
| **development** | Core coding & debugging | `backend-development`, `debugging-toolkit` |
| **workflows** | Multi-agent coordination | `full-stack-orchestration`, `tdd-workflows` |
| **testing** | QA & automation | `unit-testing`, `plugin-eval` |
| **ai-ml** | LLM & Agent engineering | `llm-application-dev`, `agent-orchestration` |
| **utilities** | Maintenance & cleanup | `code-refactoring`, `dependency-management` |
| **infrastructure** | Cloud & K8s | `kubernetes-operations`, `cloud-infrastructure` |

Sources: [README.md:54-60](), [.claude-plugin/marketplace.json:24-204](), [CLAUDE.md:3](), [docs/architecture.md:39-47]()

---

## Installing Plugins

### Installation Mechanism

When a plugin is installed, Claude Code resolves the `source` path from the registry and loads the specific components (Agents, Commands, and Skills) into the active session.

```bash
/plugin install <plugin-name>
```

**Common Installation Targets:**
- **Backend:** `/plugin install backend-development` [.claude-plugin/marketplace.json:66-77]()
- **Full-Stack:** `/plugin install full-stack-orchestration` [.claude-plugin/marketplace.json:92-103]()
- **LLM Dev:** `/plugin install llm-application-dev` [.claude-plugin/marketplace.json:183-194]()
- **Evaluation:** `/plugin install plugin-eval` [README.md:139-139]()

### Component Loading Strategy

The system uses a tiered loading strategy to balance capability with token economy.

```mermaid
graph TD
    subgraph "Claude Code Context Space"
        Active["Active Session Context"]
    end

    subgraph "Code Entity Space: plugin-directory/"
        A["agents/*.md<br/>(System Prompts)"]
        C["commands/*.md<br/>(Tool Definitions)"]
        S["skills/*/SKILL.md<br/>(Knowledge Packages)"]
    end

    A -->|"LOADED FULLY<br/>~50-100 tokens/agent"| Active
    C -->|"LOADED FULLY<br/>~50 tokens/cmd"| Active
    S -->|"METADATA ONLY<br/>~10 tokens/skill"| Active

    subgraph "Natural Language Space"
        Trigger["User Request: 'Design K8s manifest'"]
    end

    Trigger -->|"Activation Trigger Match"| S
    S -.->|"PROGRESSIVE DISCLOSURE<br/>Load Instructions/Resources"| Active
```

**Diagram: Natural Language to Code Entity Mapping**

This diagram illustrates how code entities (markdown files in `agents/` and `skills/`) are mapped into the LLM context. Agents and Commands are static injections, while Skills are dynamically expanded based on Natural Language triggers defined in their YAML frontmatter.

Sources: [README.md:30-41](), [CLAUDE.md:27-71](), [docs/agent-skills.md:7-12](), [docs/architecture.md:169-176]()

### Resource Breakdown (Example: `python-development`)

Installing `python-development` triggers the following data flow:

1.  **Agents:** Loads `python-pro`, `django-pro`, and `fastapi-pro` system prompts. [README.md:92-92]()
2.  **Commands:** Loads associated `python-scaffold` tool. [docs/architecture.md:91-92]()
3.  **Skills:** Registers 16 specialized Python skills (e.g., `async-python-patterns`) using only their YAML frontmatter. [README.md:66-66](), [docs/architecture.md:93-98]()

**Total Initial Footprint:** ~1000 tokens. [README.md:40-40]()

---

## Managing Installed Plugins

### Status and Troubleshooting

To view active plugins and their components:
```bash
/plugin list
```

If plugins fail to load or the registry becomes inconsistent, users can force a cache reset by removing the local configuration files:
```bash
rm -rf ~/.claude/plugins/cache/claude-code-workflows
rm ~/.claude/plugins/installed_plugins.json
```

Sources: [README.md:103-111]()

### Quality Verification with PluginEval

The `plugin-eval` plugin provides tools to manage and verify the quality of installed plugins across 10 dimensions.

| Command | Purpose | Implementation |
| :--- | :--- | :--- |
| `/eval <path>` | Score a plugin | Runs `plugin-eval score` [docs/plugin-eval.md:128-128]() |
| `/certify <path>` | Full certification | Runs `plugin-eval certify` [docs/plugin-eval.md:129-129]() |
| `/compare <a> <b>`| Side-by-side | Runs `plugin-eval compare` [docs/plugin-eval.md:130-130]() |

**Evaluation Layers:**
1.  **Static Analysis (Layer 1):** Deterministic structural analysis checking for anti-patterns like `OVER_CONSTRAINED` or `MISSING_TRIGGER`. [docs/plugin-eval.md:145-161]()
2.  **LLM Judge (Layer 2):** Uses Sonnet/Haiku to evaluate semantic quality and triggering accuracy. [docs/plugin-eval.md:162-172]()
3.  **Monte Carlo (Layer 3):** Runs statistical simulations for reliability and confidence intervals. [docs/plugin-eval.md:173-180]()

```mermaid
graph LR
    subgraph "PluginEval System"
        CLI["CLI: plugin-eval"]
        Engine["EvalEngine"]
        L1["Layer 1: Static"]
        L2["Layer 2: LLM Judge"]
        L3["Layer 3: Monte Carlo"]
    end

    CLI --> Engine
    Engine --> L1
    Engine --> L2
    Engine --> L3

    L1 -->|"Parse"| SKILL["SKILL.md"]
    L2 -->|"Semantic Score"| Rubric["Anchored Rubrics"]
    L3 -->|"Statistical Confidence"| Stats["Wilson/Bootstrap CI"]
```

**Diagram: Plugin Quality Management Flow**

The `PluginEval` system (defined in `plugins/plugin-eval/`) provides a technical interface for auditing the structural and semantic integrity of the marketplace components.

Sources: [docs/plugin-eval.md:1-35](), [CLAUDE.md:90-141]()

---

# Page: Using Slash Commands vs Natural Language

# Using Slash Commands vs Natural Language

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



This document explains the two primary methods for invoking agents and workflows in the `claude-code-workflows` system: **explicit slash commands** for direct control and **natural language** for reasoning-based invocation. It covers when to use each approach, their syntax, trade-offs, and practical implementation details.

---

## Invocation Methods Overview

The system supports two distinct invocation patterns:

| Method | Control | Use Case | Example |
|--------|---------|----------|---------|
| **Slash Commands** | Explicit | Deterministic workflows, known requirements | `/full-stack-orchestration:full-stack-feature user auth` |
| **Natural Language** | Implicit | Exploratory tasks, complex reasoning | "Design a secure authentication API with OAuth2 support" |

Both methods activate the same underlying agents and skills, but differ in how they are triggered and the level of context required for activation.

**Sources:** [docs/usage.md:5-11](), [README.md:120-131]()

---

## Slash Command Invocation

### Command Structure

Slash commands follow a consistent syntax pattern defined in the marketplace:

```bash
/plugin-name:command-name [arguments]
```

**Components:**
- `plugin-name`: The installed plugin identifier (e.g., `backend-development`, `unit-testing`) [docs/usage.md:19-19]()
- `command-name`: Specific workflow or tool within the plugin [.claude-plugin/marketplace.json:14-14]()
- `arguments`: Required positional parameters (task description, file paths, etc.) [docs/usage.md:19-19]()

### Command Categories and Orchestration

Commands are organized into functional categories. Many specialized commands serve as entry points for multi-agent orchestrators.

**Command Hierarchy and Data Flow**

```mermaid
graph TD
    subgraph "Direct Tools"
        UT["/unit-testing:test-generate"]
        GD["/code-documentation:doc-generate"]
    end
    
    subgraph "Specialized Orchestrators"
        BD["/backend-development:feature-development"]
        FM["/framework-migration:legacy-modernize"]
    end
    
    subgraph "Multi-Agent Workflows"
        FS["/full-stack-orchestration:full-stack-feature"]
        IR["/incident-response:incident-response"]
    end
    
    UT --> FS
    BD --> FS
    GD --> FS
    BD --> FM
```

**Diagram:** Command categories and their relationships to workflow orchestrators.

**Sources:** [docs/usage.md:53-152](), [README.md:128-129]()

### When to Use Slash Commands

**Optimal scenarios:**

1. **Known Workflows** - You know exactly which tool is needed [docs/usage.md:32-32]()
   ```bash
   /unit-testing:test-generate src/auth.py
   ```
2. **Structured Arguments** - Pass parameters explicitly for precise control [docs/usage.md:33-33]()
   ```bash
   /c4-architecture:c4-architecture --depth 3
   ```
3. **Token Efficiency** - Bypassing the reasoning step saves input tokens [README.md:35-35]()
4. **Repeatability** - Ensuring the exact same agent topology is used every time [docs/usage.md:30-36]()

**Sources:** [docs/usage.md:30-36](), [README.md:32-41]()

---

## Natural Language Invocation

### Reasoning and Agent Selection

Natural language requests trigger Claude's internal reasoning to select appropriate agents based on their `description` and `model` tier.

**Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        REQ["'Design a Haskell system with GADTs'"]
    end

    subgraph "CodeEntitySpace (plugins/functional-programming)"
        Agent["haskell-pro.md"]
        Model["sonnet"]
        Skill["advanced-type-systems (implicit)"]
    end

    REQ -->|"Intent: advanced type systems"| Agent
    Agent -->|"frontmatter: model"| Model
    Agent -.->|"description: GADTs"| Skill
```

**Diagram:** Mapping natural language intent to specific code entities (agents and models).

**Sources:** [plugins/functional-programming/agents/haskell-pro.md:1-5](), [docs/agents.md:71-71]()

### Activation Trigger Patterns

Agents define explicit activation criteria in their frontmatter. For example, the `haskell-pro` agent is triggered by mentions of "type-level programming" or "concurrency" in Haskell.

```yaml
# From plugins/functional-programming/agents/haskell-pro.md
---
name: haskell-pro
description: Expert Haskell engineer... Use PROACTIVELY for type-level programming, concurrency...
model: sonnet
---
```

**Sources:** [plugins/functional-programming/agents/haskell-pro.md:1-5](), [CLAUDE.md:29-39]()

### When to Use Natural Language

**Optimal scenarios:**

1. **Exploratory Tasks** - When it is unclear which specific tool is needed [docs/usage.md:39-40]()
2. **Complex Reasoning** - When multiple specialists must coordinate without a pre-defined command [docs/usage.md:47-47]()
3. **Agent Hints** - Explicitly naming a specialist within a sentence [docs/usage.md:42-45]()
   ```text
   "Use backend-architect to design the authentication API"
   ```

**Sources:** [docs/usage.md:37-47](), [docs/agents.md:1-3]()

---

## Comparison Matrix

| Aspect | Slash Commands | Natural Language |
|--------|----------------|------------------|
| **Invocation** | Explicit (`/plugin:cmd`) | Implicit (Reasoning) |
| **Model Selection** | Pre-defined in agent config | Claude chooses best fit |
| **Token Cost** | Lower (Direct) | Higher (Reasoning overhead) |
| **Precision** | High (Structured arguments) | Variable (Intent interpretation) |
| **Discoverability** | Via `/plugin` command | Via system descriptions |

**Sources:** [docs/usage.md:30-47](), [README.md:15-19]()

---

## Decision Guide: Which to Use?

```mermaid
flowchart TD
    Start["Task Requirement"]
    Known{"Do you know the specific command?"}
    Automation{"Is this for a repeatable script?"}
    Complex{"Does it require multi-agent reasoning?"}
    
    Slash["Use Slash Command"]
    NL["Use Natural Language"]
    Orch["Use Orchestrator Command"]

    Start --> Known
    Known -- Yes --> Automation
    Known -- No --> Complex
    Automation -- Yes --> Slash
    Automation -- No --> Slash
    Complex -- Yes --> NL
    Complex -- No --> Orch
```

**Diagram:** Decision tree for selecting between explicit commands and natural language.

**Sources:** [docs/usage.md:9-11](), [README.md:30-39]()

---

## Implementation Details

### Command Execution Flow

When a slash command is executed, the system bypasses general reasoning and directly loads the associated agent and tools.

**Command to Agent Mapping**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Claude Code CLI"
    participant Registry as "marketplace.json"
    participant Agent as "Specialized Agent (e.g. c4-code)"
    
    User->>CLI: "/c4-architecture:c4-architecture"
    CLI->>Registry: "Lookup command metadata"
    Registry-->>CLI: "Entry: plugins/c4-architecture/commands/c4-architecture.md"
    CLI->>Agent: "Initialize subagent_type='c4-architecture::c4-code'"
    Agent->>Agent: "Load SKILL.md context"
    Agent-->>User: "Execute Phase 1 (Bottom-Up Analysis)"
```

**Diagram:** Execution flow of the `/c4-architecture` command invoking the `c4-code` agent.

**Sources:** [plugins/c4-architecture/commands/c4-architecture.md:1-35](), [plugins/c4-architecture/agents/c4-code.md:1-5](), [.claude-plugin/marketplace.json:1-11]()

### Model Tier Strategy

The choice of invocation method interacts with the **Four-Tier Model Strategy**:
- **Opus (Tier 1)**: Architecture, security, and production coding. Usually triggered by natural language for complex design or via `/full-stack-orchestration`. [CLAUDE.md:83-85]()
- **Sonnet (Tier 3)**: General development, testing, and debugging. Default for most language-specific commands like `/unit-testing`. [CLAUDE.md:86-87]()
- **Haiku (Tier 4)**: Fast operations and simple tasks. Used for rapid documentation or deployment checks. [CLAUDE.md:88-88]()
- **Inherit (Tier 2)**: Complex tasks where the user selects the model. [CLAUDE.md:86-86]()

**Sources:** [CLAUDE.md:81-89](), [README.md:3-3]()

---

# Page: Example: Your First Full-Stack Feature

# Example: Your First Full-Stack Feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



This page walks through a complete example of using the `full-stack-orchestration` command to build an authentication feature. It demonstrates how the system coordinates multiple specialized agents across architecture, implementation, and quality assurance phases, governed by strict state management and checkpoints.

Sources: [README.md:78-80](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-4]()

---

## The Feature: OAuth2 Authentication

In this example, we use the `full-stack-feature` command to implement a complete authentication system. This involves backend API design, frontend UI components, and database schema migrations.

### Command Invocation
To start the workflow, use the following slash command:

```bash
/full-stack-orchestration:full-stack-feature "Implement OAuth2 login with Google and GitHub, including JWT session management and a responsive login page."
```

Sources: [README.md:78-80](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-4]()

---

## Phase 1: Architecture & Design Foundation

The orchestrator first initializes a session state in `.full-stack-feature/state.json` and engages high-tier agents to define the system boundaries.

### Agent Coordination Flow
The following diagram maps the "Natural Language" request to the specific "Code Entities" (Agents and commands) that handle the initial design phase.

**Diagram: Architecture Design Phase**
```mermaid
graph TD
    Request["'Implement OAuth2...'"] --> Orchestrator["full-stack-feature.md"]
    
    subgraph "Natural Language Space"
        Request
    end

    subgraph "Code Entity Space"
        Orchestrator --> REQ_GATHER["Step 1: Requirements Gathering"]
        REQ_GATHER --> DB_ARCH["Step 2: database-architect (general-purpose)"]
        DB_ARCH --> FS_ARCH["Step 3: full-stack-architect (general-purpose)"]
    end

    DB_ARCH -- "Generates" --> DB_DOC[".full-stack-feature/02-database-design.md"]
    FS_ARCH -- "Generates" --> ARCH_DOC[".full-stack-feature/03-architecture-review.md"]
```
Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:40-57](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:129-154](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:160-192]()

### Key Design Steps
1.  **Requirements Gathering**: The orchestrator uses the `AskUserQuestion` tool to interactively define scope, technical constraints, and stack confirmation [plugins/full-stack-orchestration/commands/full-stack-feature.md:70-82]().
2.  **Database Design**: A `general-purpose` agent acting as a database architect defines entity relationships, schema definitions, and migration strategies [plugins/full-stack-orchestration/commands/full-stack-feature.md:133-154]().
3.  **Full-Stack Architecture**: The agent defines API endpoints (REST/GraphQL), component hierarchies, and state management patterns [plugins/full-stack-orchestration/commands/full-stack-feature.md:164-192]().

---

## Phase 2: Implementation & Code Generation

Once the architecture is approved at the first **PHASE CHECKPOINT**, the orchestrator spawns implementation tasks.

### Implementation Logic
The system follows a strict order: Backend implementation precedes Frontend to ensure API contracts are respected.

**Diagram: Implementation Logic and Data Flow**
```mermaid
graph LR
    subgraph "Implementation Logic"
        STEP4["Step 4: Backend Implementation"]
        STEP5["Step 5: Frontend Implementation"]
    end

    subgraph "File System (State & Context)"
        STATE["state.json"]
        REQ[".full-stack-feature/01-requirements.md"]
        ARCH[".full-stack-feature/03-architecture-review.md"]
    end

    STATE --> STEP4
    REQ --> STEP4
    ARCH --> STEP4
    STEP4 --> STEP5
    
    STEP4 -- "Creates" --> BE_CODE["Backend Files"]
    STEP5 -- "Creates" --> FE_CODE["Frontend Files"]
```
Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:200-225](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:231-255]()

### Implementation Details
*   **Backend**: Implementation includes API endpoints, business logic, and data access layers (models/migrations) based on the approved architecture [plugins/full-stack-orchestration/commands/full-stack-feature.md:181-186]().
*   **Frontend**: Implementation covers UI components, state management, and API integration (data fetching/caching) [plugins/full-stack-orchestration/commands/full-stack-feature.md:187-192]().

---

## Phase 3: Quality, Security & Deployment

The final phase ensures the feature meets production standards through automated testing and security reviews.

### Automated Review & Hardening
The orchestrator leverages specialized agents to audit the implementation before the final checkpoint.

| Step | Agent Role | Deliverable |
| :--- | :--- | :--- |
| **Step 6: Security Audit** | `security-auditor` | Vulnerability report & remediations [plugins/security-scanning/commands/security-hardening.md:69-91]() |
| **Step 7: Testing** | `test-automator` | Unit, integration, and E2E test suites [plugins/full-stack-orchestration/commands/full-stack-feature.md:286-310]() |
| **Step 8: Performance** | `performance-engineer` | Load testing & optimization report [plugins/application-performance/commands/performance-optimization.md:69-93]() |

Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:257-281](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:286-310]()

### Security Hardening
The `security-auditor` specifically checks for OAuth pitfalls using SAST analysis and dependency audits, assigning CVSS scores to any findings [plugins/security-scanning/commands/security-hardening.md:75-91]().

---

## Data Flow & Governance Summary

1.  **Input**: User provides requirements via `/full-stack-feature` [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-4]().
2.  **State Persistence**: All progress is tracked in `.full-stack-feature/state.json`. If a session is interrupted, it can be resumed from the last successful step [plugins/full-stack-orchestration/commands/full-stack-feature.md:25-36]().
3.  **Context Injection**: Agents do not rely on memory; they explicitly read prior output files (e.g., `01-requirements.md`) to maintain the "Chain of Thought" [plugins/full-stack-orchestration/commands/full-stack-feature.md:12-13]().
4.  **Checkpoints**: The workflow enforces mandatory `PHASE CHECKPOINT` stops where the user must approve the plan before the orchestrator can proceed to write code or deploy [plugins/full-stack-orchestration/commands/full-stack-feature.md:155-168]().

Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:8-17](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:42-57]()

---

# Page: Plugin Categories & Domains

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

# Page: Backend Development Plugins

# Backend Development Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/api-scaffolding/skills/fastapi-templates/SKILL.md](plugins/api-scaffolding/skills/fastapi-templates/SKILL.md)
- [plugins/backend-development/agents/event-sourcing-architect.md](plugins/backend-development/agents/event-sourcing-architect.md)
- [plugins/backend-development/agents/temporal-python-pro.md](plugins/backend-development/agents/temporal-python-pro.md)
- [plugins/backend-development/skills/api-design-principles/SKILL.md](plugins/backend-development/skills/api-design-principles/SKILL.md)
- [plugins/backend-development/skills/api-design-principles/assets/api-design-checklist.md](plugins/backend-development/skills/api-design-principles/assets/api-design-checklist.md)
- [plugins/backend-development/skills/api-design-principles/references/graphql-schema-design.md](plugins/backend-development/skills/api-design-principles/references/graphql-schema-design.md)
- [plugins/backend-development/skills/temporal-python-testing/SKILL.md](plugins/backend-development/skills/temporal-python-testing/SKILL.md)
- [plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md](plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md)
- [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md](plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md)
- [plugins/backend-development/skills/workflow-orchestration-patterns/SKILL.md](plugins/backend-development/skills/workflow-orchestration-patterns/SKILL.md)
- [plugins/database-design/skills/postgresql/SKILL.md](plugins/database-design/skills/postgresql/SKILL.md)
- [plugins/incident-response/skills/on-call-handoff-patterns/SKILL.md](plugins/incident-response/skills/on-call-handoff-patterns/SKILL.md)
- [plugins/python-development/skills/async-python-patterns/SKILL.md](plugins/python-development/skills/async-python-patterns/SKILL.md)
- [plugins/python-development/skills/python-anti-patterns/SKILL.md](plugins/python-development/skills/python-anti-patterns/SKILL.md)
- [plugins/python-development/skills/python-background-jobs/SKILL.md](plugins/python-development/skills/python-background-jobs/SKILL.md)
- [plugins/python-development/skills/python-code-style/SKILL.md](plugins/python-development/skills/python-code-style/SKILL.md)
- [plugins/python-development/skills/python-configuration/SKILL.md](plugins/python-development/skills/python-configuration/SKILL.md)
- [plugins/python-development/skills/python-design-patterns/SKILL.md](plugins/python-development/skills/python-design-patterns/SKILL.md)
- [plugins/python-development/skills/python-error-handling/SKILL.md](plugins/python-development/skills/python-error-handling/SKILL.md)
- [plugins/python-development/skills/python-observability/SKILL.md](plugins/python-development/skills/python-observability/SKILL.md)
- [plugins/python-development/skills/python-project-structure/SKILL.md](plugins/python-development/skills/python-project-structure/SKILL.md)

</details>



## Purpose and Scope

This section covers the backend development plugins in the `claude-code-workflows` system, providing comprehensive patterns, agents, and skills for building production-grade backend applications. The focus includes high-performance **Python** development (FastAPI, Temporal workflows, `uv` package management), **Node.js** backend services, and robust **API design patterns** (REST, Event Sourcing, CQRS). These plugins provide specialized agents for architecture decisions, reusable skills for common patterns, and advanced testing strategies for distributed systems.

---

## Backend Plugin Ecosystem Overview

The backend development domain consists of multiple specialized plugins organized by technology stack and architectural paradigm:

```mermaid
graph TB
    subgraph "Backend Development Plugins"
        PY["Python Backend<br/>FastAPI + Temporal + uv"]
        NODE["Node.js Backend<br/>Express + Fastify"]
        NET[".NET Backend<br/>ASP.NET Core + EF Core"]
        API["API & Architecture<br/>REST + Event Sourcing"]
    end
    
    subgraph "Python Stack Components"
        UV["uv-package-manager skill<br/>plugins/python-development/"]
        PY_PAT["python-design-patterns<br/>plugins/python-development/"]
        ASYNC["async-python-patterns<br/>plugins/python-development/"]
        TEMPORAL["temporal-python-pro agent<br/>plugins/backend-development/"]
    end
    
    subgraph "API & Event Sourcing"
        ES_ARCH["event-sourcing-architect agent<br/>plugins/backend-development/"]
        PG_DESIGN["postgresql-table-design skill<br/>plugins/database-design/"]
        WORKFLOW["workflow-orchestration-patterns<br/>plugins/backend-development/"]
    end
    
    PY --> UV
    PY --> PY_PAT
    PY --> ASYNC
    PY --> TEMPORAL
    
    API --> ES_ARCH
    API --> PG_DESIGN
    API --> WORKFLOW
```

**Sources:** [plugins/python-development/skills/python-design-patterns/SKILL.md:140-167](), [plugins/backend-development/agents/event-sourcing-architect.md:9-18](), [plugins/backend-development/skills/workflow-orchestration-patterns/SKILL.md:11-22]()

---

## Python Backend Development

### Design Principles and Patterns
The Python stack emphasizes **Separation of Concerns** and the **KISS** (Keep It Simple) principle to ensure maintainability.

| Pattern | Implementation Strategy | Code Reference |
|---------|-------------------------|----------------|
| **SRP** | Separate HTTP concerns (`UserHandler`) from business logic (`UserService`) | [python-design-patterns/SKILL.md:94-136]() |
| **KISS** | Prefer simple dictionaries/mappings over complex Factory/Registry patterns | [python-design-patterns/SKILL.md:50-88]() |
| **Repository** | Abstract data access (SQL/External APIs) into dedicated repository classes | [python-design-patterns/SKILL.md:173-179]() |
| **Composition** | Build behavior by combining objects rather than deep inheritance trees | [python-design-patterns/SKILL.md:198-202]() |

**Sources:** [plugins/python-development/skills/python-design-patterns/SKILL.md:21-35]()

### Async Python Patterns
High-performance I/O-bound applications utilize `asyncio` to handle concurrency without blocking the event loop.

*   **Event Loop Management:** Use `asyncio.run()` for entry points [async-python-patterns/SKILL.md:87]().
*   **Concurrency:** Use `asyncio.gather(*tasks)` to execute multiple I/O operations simultaneously [async-python-patterns/SKILL.md:123]().
*   **Timeouts:** Wrap risky operations in `asyncio.wait_for(coro, timeout=n)` [async-python-patterns/SKILL.md:213]().
*   **Resource Safety:** Implement `__aenter__` and `__aexit__` for async context managers [async-python-patterns/SKILL.md:236-242]().

**Sources:** [plugins/python-development/skills/async-python-patterns/SKILL.md:35-75]()

---

## Temporal Workflow Orchestration

For complex, long-running processes, the system utilizes **Temporal** to provide durable execution and fault tolerance.

### Workflows vs. Activities
The fundamental architecture splits logic into deterministic orchestrators and non-deterministic workers.

```mermaid
graph TD
    subgraph "Code Entity Space"
        WF["@workflow.defn<br/>OrderWorkflow.run"]
        ACT["@activity.defn<br/>charge_payment"]
        ENV["WorkflowEnvironment<br/>start_time_skipping()"]
    end

    subgraph "Natural Language Space"
        DECISION["Orchestration Logic<br/>(Deterministic)"]
        IO["External I/O<br/>(Non-deterministic)"]
        TEST["Time-Skipping Test"]
    end

    WF --> ACT
    WF -.->|"Defines"| DECISION
    ACT -.->|"Executes"| IO
    ENV -.->|"Simulates"| TEST
```

**Key Constraints:**
*   **Workflow Determinism:** Workflows **must not** use `datetime.now()` or `random.random()`. Use `workflow.now()` and `workflow.random()` instead [temporal-python-pro.md:122-128]().
*   **Activity Idempotency:** Activities may be retried multiple times on failure; they must be safe to re-execute [workflow-orchestration-patterns/SKILL.md:61]().
*   **Saga Pattern:** Implement distributed transactions by registering compensations (rollbacks) in reverse order (LIFO) [workflow-orchestration-patterns/SKILL.md:80-92]().

**Sources:** [plugins/backend-development/skills/workflow-orchestration-patterns/SKILL.md:30-71](), [plugins/backend-development/agents/temporal-python-pro.md:25-44]()

### Testing Strategies
The `temporal-python-testing` skill provides a framework for validating complex workflows.

*   **Time-Skipping:** Use `WorkflowEnvironment.start_time_skipping()` to test month-long workflows in milliseconds [unit-testing.md:19-21]().
*   **Activity Mocking:** Isolate workflow logic by providing `Mock` objects in the `Worker` activities list [integration-testing.md:22-40]().
*   **Replay Testing:** Validate that code changes don't break determinism for existing production histories [temporal-python-testing/SKILL.md:63-73]().

**Sources:** [plugins/backend-development/skills/temporal-python-testing/SKILL.md:29-34](), [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:5-10]()

---

## Database Design: PostgreSQL Optimization

The `postgresql-table-design` skill enforces production-grade schema standards.

| Category | Best Practice | Code Reference |
|:---|:---|:---|
| **Primary Keys** | Use `BIGINT GENERATED ALWAYS AS IDENTITY`. Use `UUID` only for global uniqueness | [postgresql/SKILL.md:10-10]() |
| **Data Types** | `TIMESTAMPTZ` for events; `NUMERIC` for money; `TEXT` for strings (avoid `VARCHAR(n)`) | [postgresql/SKILL.md:14-14]() |
| **Indexing** | PostgreSQL **does not** auto-index FK columns; they must be added manually | [postgresql/SKILL.md:20-20]() |
| **Concurrency** | Use `JSONB` for semi-structured data; index with `GIN` for containment queries | [postgresql/SKILL.md:43-43]() |
| **Performance** | Prefer `Normalize first (to 3NF)`; denormalize only for proven read performance issues | [postgresql/SKILL.md:11-11]() |

**Sources:** [plugins/database-design/skills/postgresql/SKILL.md:6-54]()

---

## Backend Anti-Patterns Checklist

The `python-anti-patterns` skill serves as a quality gate for backend implementations.

*   **Scattered Logic:** Centralize timeout/retry logic in decorators instead of duplicating it in every function [python-anti-patterns/SKILL.md:22-49]().
*   **Leaking Internals:** Avoid exposing ORM models (like SQLAlchemy `UserModel`) directly in API responses; use DTOs/Pydantic models [python-anti-patterns/SKILL.md:87-105]().
*   **Bare Exceptions:** Never use `except Exception: pass`. Catch specific errors and log context [python-anti-patterns/SKILL.md:132-154]().
*   **Async Blocking:** Avoid `time.sleep()` in async code. Use `await asyncio.sleep()` or offload to `asyncio.to_thread()` [python-anti-patterns/SKILL.md:220-237]().

**Sources:** [plugins/python-development/skills/python-anti-patterns/SKILL.md:6-19]()

---

# Page: Infrastructure & Cloud Operations

# Infrastructure & Cloud Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/accessibility-compliance/.claude-plugin/plugin.json](plugins/accessibility-compliance/.claude-plugin/plugin.json)
- [plugins/accessibility-compliance/commands/accessibility-audit.md](plugins/accessibility-compliance/commands/accessibility-audit.md)
- [plugins/api-scaffolding/.claude-plugin/plugin.json](plugins/api-scaffolding/.claude-plugin/plugin.json)
- [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md](plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md)
- [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md](plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md)
- [plugins/blockchain-web3/.claude-plugin/plugin.json](plugins/blockchain-web3/.claude-plugin/plugin.json)
- [plugins/business-analytics/.claude-plugin/plugin.json](plugins/business-analytics/.claude-plugin/plugin.json)
- [plugins/cicd-automation/.claude-plugin/plugin.json](plugins/cicd-automation/.claude-plugin/plugin.json)
- [plugins/cicd-automation/agents/deployment-engineer.md](plugins/cicd-automation/agents/deployment-engineer.md)
- [plugins/cicd-automation/commands/workflow-automate.md](plugins/cicd-automation/commands/workflow-automate.md)
- [plugins/cicd-automation/skills/deployment-pipeline-design/references/advanced-strategies.md](plugins/cicd-automation/skills/deployment-pipeline-design/references/advanced-strategies.md)
- [plugins/cicd-automation/skills/github-actions-templates/SKILL.md](plugins/cicd-automation/skills/github-actions-templates/SKILL.md)
- [plugins/cicd-automation/skills/gitlab-ci-patterns/SKILL.md](plugins/cicd-automation/skills/gitlab-ci-patterns/SKILL.md)
- [plugins/cicd-automation/skills/secrets-management/SKILL.md](plugins/cicd-automation/skills/secrets-management/SKILL.md)
- [plugins/cloud-infrastructure/.claude-plugin/plugin.json](plugins/cloud-infrastructure/.claude-plugin/plugin.json)
- [plugins/cloud-infrastructure/agents/service-mesh-expert.md](plugins/cloud-infrastructure/agents/service-mesh-expert.md)
- [plugins/cloud-infrastructure/skills/cost-optimization/SKILL.md](plugins/cloud-infrastructure/skills/cost-optimization/SKILL.md)
- [plugins/cloud-infrastructure/skills/hybrid-cloud-networking/SKILL.md](plugins/cloud-infrastructure/skills/hybrid-cloud-networking/SKILL.md)
- [plugins/cloud-infrastructure/skills/multi-cloud-architecture/SKILL.md](plugins/cloud-infrastructure/skills/multi-cloud-architecture/SKILL.md)
- [plugins/cloud-infrastructure/skills/terraform-module-library/SKILL.md](plugins/cloud-infrastructure/skills/terraform-module-library/SKILL.md)
- [plugins/developer-essentials/.claude-plugin/plugin.json](plugins/developer-essentials/.claude-plugin/plugin.json)
- [plugins/developer-essentials/agents/monorepo-architect.md](plugins/developer-essentials/agents/monorepo-architect.md)
- [plugins/documentation-generation/.claude-plugin/plugin.json](plugins/documentation-generation/.claude-plugin/plugin.json)
- [plugins/machine-learning-ops/skills/ml-pipeline-workflow/SKILL.md](plugins/machine-learning-ops/skills/ml-pipeline-workflow/SKILL.md)
- [plugins/observability-monitoring/skills/distributed-tracing/SKILL.md](plugins/observability-monitoring/skills/distributed-tracing/SKILL.md)
- [plugins/observability-monitoring/skills/prometheus-configuration/SKILL.md](plugins/observability-monitoring/skills/prometheus-configuration/SKILL.md)
- [plugins/security-scanning/skills/sast-configuration/SKILL.md](plugins/security-scanning/skills/sast-configuration/SKILL.md)

</details>



## Purpose and Scope

This document covers the infrastructure provisioning, deployment automation, and production operations capabilities of the system. These plugins provide comprehensive coverage for cloud architecture, container orchestration, CI/CD pipelines, and operational monitoring.

**Infrastructure plugins** focus on building and deploying systems: cloud architecture, Kubernetes operations, CI/CD automation, deployment strategies, and validation.

**Operations plugins** focus on running and maintaining systems: observability, incident response, error diagnostics, and distributed debugging.

For multi-agent workflow orchestration involving these plugins, see [Multi-Agent Workflows](). For security scanning and hardening, see [Security & Testing Plugins](). For backend application architecture, see [Development & Backend Plugins]().

---

## Plugin Catalog

### Infrastructure Plugins

| Plugin | Agents | Commands | Skills | Primary Use Case |
|--------|---------|----------|--------|------------------|
| `cloud-infrastructure` | 6 agents | - | 4 skills | Multi-cloud architecture (AWS/Azure/GCP/OCI) [plugins/cloud-infrastructure/.claude-plugin/plugin.json:1-4]() |
| `cicd-automation` | 3 agents | 1 command | 4 skills | CI/CD pipelines, GitHub Actions, GitLab CI [plugins/cicd-automation/.claude-plugin/plugin.json:1-4]() |
| `developer-essentials` | 1 agent | - | - | Monorepo architecture and workspace management [plugins/developer-essentials/.claude-plugin/plugin.json:1-4]() |

### Operations Plugins

| Plugin | Agents | Commands | Skills | Primary Use Case |
|--------|---------|----------|--------|------------------|
| `observability-monitoring` | 2 agents | - | 2 skills | Metrics, logging, tracing, and Prometheus setup |
| `accessibility-compliance`| 1 agent | 1 command | - | WCAG compliance and automated auditing [plugins/accessibility-compliance/commands/accessibility-audit.md:1-4]() |

**Sources:** [plugins/cloud-infrastructure/.claude-plugin/plugin.json:1-10](), [plugins/cicd-automation/.claude-plugin/plugin.json:1-10](), [plugins/developer-essentials/.claude-plugin/plugin.json:1-10]()

---

## Infrastructure Plugins

### Cloud Infrastructure (`cloud-infrastructure`)

Multi-cloud architecture design and infrastructure-as-code implementation for AWS, Azure, GCP, and OCI [plugins/cloud-infrastructure/.claude-plugin/plugin.json:1-4]().

**Agents:**
- `service-mesh-expert` (Opus) - Specializes in Istio and Linkerd, traffic management, mTLS, and zero-trust networking [plugins/cloud-infrastructure/agents/service-mesh-expert.md:1-9]().
- `cloud-architect` (Opus) - Multi-cloud architecture and advanced IaC.
- `deployment-engineer` (Haiku) - Expert in modern CI/CD, GitOps, and platform engineering [plugins/cicd-automation/agents/deployment-engineer.md:1-4]().

**Skills:**
- `cost-optimization` - FinOps practices and resource scheduling.
- `hybrid-cloud-networking` - VPN and cross-cloud peering.
- `multi-cloud-architecture` - Cloud-agnostic patterns.
- `terraform-module-library` - Reusable IaC modules.

**Sources:** [plugins/cloud-infrastructure/agents/service-mesh-expert.md:1-20](), [plugins/cicd-automation/agents/deployment-engineer.md:1-12]()

---

### CI/CD Automation (`cicd-automation`)

Modern CI/CD pipeline configuration with GitHub Actions, GitLab CI, and automated deployment orchestration [plugins/cicd-automation/.claude-plugin/plugin.json:1-4]().

**Agents:**
- `deployment-engineer` (Haiku) - Pipeline design, GitOps (ArgoCD/Flux), progressive delivery, and container security [plugins/cicd-automation/agents/deployment-engineer.md:1-11]().
- `monorepo-architect` (Opus) - Expert in Nx, Turborepo, and build caching for multi-project development [plugins/developer-essentials/agents/monorepo-architect.md:1-9]().

**Commands:**
- `workflow-automate` - Generate complete CI/CD pipeline configurations.

**Skills:**
- `deployment-pipeline-design` - Advanced strategies including canary and blue/green deployments [plugins/cicd-automation/skills/deployment-pipeline-design/references/advanced-strategies.md:1-5]().
- `github-actions-templates` - Reusable workflows, matrix builds, and security scanning (Trivy/Snyk) [plugins/cicd-automation/skills/github-actions-templates/SKILL.md:6-21]().
- `secrets-management` - External Secrets Operator and vault integration.

**Sources:** [plugins/cicd-automation/agents/deployment-engineer.md:1-11](), [plugins/cicd-automation/skills/github-actions-templates/SKILL.md:1-252](), [plugins/developer-essentials/agents/monorepo-architect.md:1-10]()

---

## Infrastructure Plugin Architecture

```mermaid
graph TB
    subgraph "Infrastructure Design"
        ["cloud-infrastructure"] --> ["service-mesh-expert"]
        ["cloud-infrastructure"] --> ["cloud-architect"]
    end
    
    subgraph "CI/CD & Deployment"
        ["cicd-automation"] --> ["deployment-engineer"]
        ["developer-essentials"] --> ["monorepo-architect"]
    end
    
    subgraph "Implementation Entities"
        ["service-mesh-expert.md"]:::code
        ["deployment-engineer.md"]:::code
        ["monorepo-architect.md"]:::code
    end

    classDef code font-family:monospace, stroke-dasharray: 5 5;
```

**Diagram: Infrastructure Plugin Relationships**

This diagram bridges the high-level plugin domains to the specific agent definitions. The `deployment-engineer` handles the "build once, deploy anywhere" principle [plugins/cicd-automation/agents/deployment-engineer.md:115-115](), while the `monorepo-architect` manages task orchestration [plugins/developer-essentials/agents/monorepo-architect.md:19-19]().

**Sources:** [plugins/cicd-automation/agents/deployment-engineer.md:1-120](), [plugins/developer-essentials/agents/monorepo-architect.md:1-20](), [plugins/cloud-infrastructure/agents/service-mesh-expert.md:1-10]()

---

## Operations & Observability

### Observability & Monitoring (`observability-monitoring`)

Implementation of production-grade monitoring, logging, and tracing.

**Key Components:**
- **Prometheus Configuration**: Setup for metric collection, scrape intervals, and recording rules [plugins/observability-monitoring/skills/prometheus-configuration/SKILL.md:6-21]().
- **Distributed Tracing**: Integration of OpenTelemetry and tracing providers.
- **SAST Configuration**: Automated vulnerability detection in pipelines using Semgrep, SonarQube, or CodeQL [plugins/security-scanning/skills/sast-configuration/SKILL.md:10-19]().

**Prometheus Architecture:**
Prometheus scrapes metrics from application `/metrics` endpoints and forwards alerts to AlertManager [plugins/observability-monitoring/skills/prometheus-configuration/SKILL.md:22-38]().

**Sources:** [plugins/observability-monitoring/skills/prometheus-configuration/SKILL.md:1-156](), [plugins/security-scanning/skills/sast-configuration/SKILL.md:1-45]()

---

## Operations & Testing Workflow

```mermaid
graph TB
    subgraph "Quality & Compliance"
        ["accessibility-audit"]:::code --> ["WCAG-Standards"]
        ["sast-configuration"]:::code --> ["Vulnerability-Scan"]
    end
    
    subgraph "Monitoring & Metrics"
        ["prometheus-configuration"]:::code --> ["Metric-Scraping"]
        ["Metric-Scraping"] --> ["Grafana-Dashboards"]
    end
    
    subgraph "Code Entities"
        ["accessibility-audit.md"]:::code
        ["sast-configuration/SKILL.md"]:::code
        ["prometheus-configuration/SKILL.md"]:::code
    end

    classDef code font-family:monospace, stroke-dasharray: 5 5;
```

**Diagram: Operations and Compliance Flow**

The system integrates accessibility auditing via `accessibility-audit` [plugins/accessibility-compliance/commands/accessibility-audit.md:1-4]() alongside security scanning defined in `sast-configuration` [plugins/security-scanning/skills/sast-configuration/SKILL.md:1-8]().

**Sources:** [plugins/accessibility-compliance/commands/accessibility-audit.md:1-20](), [plugins/security-scanning/skills/sast-configuration/SKILL.md:1-20](), [plugins/observability-monitoring/skills/prometheus-configuration/SKILL.md:1-10]()

---

## Deployment Validation & Reliability

### Temporal Workflow Testing
For complex backend operations, the system provides specialized skills for Temporal workflow reliability.

- **Local Setup**: Docker Compose configurations for Temporal server and PostgreSQL [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md:5-28]().
- **Replay Testing**: Ensuring workflow determinism and backward compatibility by re-executing code against production event histories [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:5-22]().

**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md:1-54](), [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:1-22]()

---

## Agent Collaboration Patterns

The system utilizes a hybrid model strategy to balance reasoning depth and execution speed.

- **Opus Model**: Used for high-level architectural design (e.g., `service-mesh-expert`, `monorepo-architect`) [plugins/cloud-infrastructure/agents/service-mesh-expert.md:4-4](), [plugins/developer-essentials/agents/monorepo-architect.md:4-4]().
- **Haiku Model**: Used for efficient pipeline automation and troubleshooting (e.g., `deployment-engineer`) [plugins/cicd-automation/agents/deployment-engineer.md:4-4]().

**Sources:** [plugins/cloud-infrastructure/agents/service-mesh-expert.md:1-5](), [plugins/cicd-automation/agents/deployment-engineer.md:1-5](), [plugins/developer-essentials/agents/monorepo-architect.md:1-5]()

---

# Page: Testing & Quality Assurance

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md](plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md)
- [plugins/developer-essentials/skills/code-review-excellence/SKILL.md](plugins/developer-essentials/skills/code-review-excellence/SKILL.md)
- [plugins/developer-essentials/skills/debugging-strategies/SKILL.md](plugins/developer-essentials/skills/debugging-strategies/SKILL.md)
- [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md](plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md)
- [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md](plugins/developer-essentials/skills/error-handling-patterns/SKILL.md)
- [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md](plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md)
- [plugins/developer-essentials/skills/monorepo-management/SKILL.md](plugins/developer-essentials/skills/monorepo-management/SKILL.md)
- [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md](plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md)
- [plugins/python-development/skills/python-packaging/SKILL.md](plugins/python-development/skills/python-packaging/SKILL.md)
- [plugins/python-development/skills/python-packaging/references/advanced-patterns.md](plugins/python-development/skills/python-packaging/references/advanced-patterns.md)
- [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md](plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md)
- [plugins/python-development/skills/python-testing-patterns/SKILL.md](plugins/python-development/skills/python-testing-patterns/SKILL.md)
- [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md](plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md)
- [plugins/tdd-workflows/commands/tdd-cycle.md](plugins/tdd-workflows/commands/tdd-cycle.md)
- [plugins/tdd-workflows/commands/tdd-green.md](plugins/tdd-workflows/commands/tdd-green.md)
- [plugins/tdd-workflows/commands/tdd-red.md](plugins/tdd-workflows/commands/tdd-red.md)

</details>



## Purpose & Scope

This section documents the **testing and quality assurance plugins** in the `claude-code-workflows` ecosystem. It covers automated unit testing, strict Test-Driven Development (TDD) workflows, AI-powered code review, performance engineering, and E2E testing patterns. These tools leverage a multi-agent architecture to ensure code reliability, maintainability, and performance through automated quality gates.

**Coverage:** This page focuses on the implementation details of `unit-testing`, `tdd-workflows`, `code-review-ai`, `comprehensive-review`, and `performance-testing-review` plugins, as well as language-specific patterns for Python and E2E frameworks like Playwright.

---

## Testing Plugin Ecosystem

The ecosystem consists of specialized agents and commands designed to move fluidly between "Natural Language Space" (requirements/specs) and "Code Entity Space" (test suites/implementations).

### Testing Pyramid & Automation Flow

```mermaid
graph TB
    subgraph "Testing Pyramid (Code Entity Space)"
        E2E["E2E Tests<br/>Playwright/Cypress<br/>e2e-testing-patterns/SKILL.md"]
        INT["Integration Tests<br/>Component Interactions"]
        UNIT["Unit Tests<br/>Fast, Isolated<br/>python-testing-patterns/SKILL.md"]
    end
    
    subgraph "Quality Orchestrators"
        TDD["tdd-cycle<br/>tdd-workflows/commands/tdd-cycle.md"]
        GEN["test-generate<br/>unit-testing/commands/test-generate.md"]
        AIREV["ai-review<br/>performance-testing-review/commands/ai-review.md"]
    end
    
    subgraph "Quality Gates"
        COV["Coverage Target<br/>Line: 80% | Branch: 75%<br/>tdd-cycle.md:69-74"]
        PERF["Performance Profiling<br/>python-performance-optimization/SKILL.md"]
    end
    
    TDD --> UNIT
    GEN --> UNIT
    UNIT --> INT --> E2E
    E2E --> COV
    INT --> COV
    UNIT --> COV
    COV --> AIREV
    AIREV --> PERF
```
Sources: [plugins/tdd-workflows/commands/tdd-cycle.md:69-74](), [plugins/python-development/skills/python-testing-patterns/SKILL.md:25-30](), [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:42-52]()

---

## Core Testing Agents

| Agent | Model | Plugin | Purpose |
|-------|-------|--------|---------|
| `test-automator` | Sonnet | `unit-testing` | Automated test generation and coverage analysis. |
| `tdd-orchestrator` | Inherit | `tdd-workflows` | Manages the stateful Red-Green-Refactor cycle [plugins/tdd-workflows/commands/tdd-cycle.md:42-57](). |
| `code-reviewer` | Opus | `comprehensive-review` | Deep architectural and logic analysis. |
| `performance-engineer`| Sonnet | `performance-testing-review`| Profiling and bottleneck identification. |
| `security-auditor` | Opus | `comprehensive-review` | OWASP compliance and vulnerability scanning. |

Sources: [plugins/tdd-workflows/commands/tdd-cycle.md:15-17](), [plugins/tdd-workflows/commands/tdd-cycle.md:92-95]()

---

## Test-Driven Development (TDD) Workflow

The `tdd-workflows` plugin enforces a strict discipline through the `tdd-cycle` command. It uses a stateful directory `.tdd-cycle/` to persist progress across phases, ensuring the agent does not lose context.

### TDD Cycle Implementation

```mermaid
sequenceDiagram
    participant User
    participant TDDO as "tdd-orchestrator<br/>(tdd-cycle.md)"
    participant State as ".tdd-cycle/state.json"
    
    User->>TDDO: /tdd-workflows:tdd-cycle "Feature X"
    TDDO->>State: Initialize state (Step 1: Requirements)
    TDDO->>TDDO: Task(subagent_type: "general-purpose")
    Note right of TDDO: Phase 1: RED (tdd-red.md)
    TDDO->>User: Generate failing tests
    User->>TDDO: Approve tests
    Note right of TDDO: Phase 2: GREEN (tdd-green.md)
    TDDO->>TDDO: Implement MINIMAL code
    TDDO->>TDDO: Run tests (Verify Green)
    Note right of TDDO: Phase 3: REFACTOR
    TDDO->>User: Suggest improvements
```

### Critical TDD Rules
1. **Minimal Implementation**: The `tdd-green` command strictly forbids adding features or optimizations beyond what failing tests demand [plugins/tdd-workflows/commands/tdd-green.md:12-13](). It follows the "Fake It" or "Obvious Implementation" strategies [plugins/tdd-workflows/commands/tdd-green.md:40-43]().
2. **State Persistence**: Each step must produce an output file in `.tdd-cycle/` (e.g., `01-requirements.md`) before the next begins [plugins/tdd-workflows/commands/tdd-cycle.md:12-13](), [plugins/tdd-workflows/commands/tdd-cycle.md:109-111]().
3. **Red Phase Verification**: All generated tests MUST fail initially; passing tests are treated as a failure of the Red phase [plugins/tdd-workflows/commands/tdd-red.md:12-13](). Tests should use the `should_X_when_Y` naming convention [plugins/tdd-workflows/commands/tdd-red.md:36]().

Sources: [plugins/tdd-workflows/commands/tdd-cycle.md:1-112](), [plugins/tdd-workflows/commands/tdd-red.md:1-80](), [plugins/tdd-workflows/commands/tdd-green.md:1-76]()

---

## Python Testing Patterns

The `python-testing-patterns` skill provides comprehensive strategies for `pytest` implementation, including fixtures, mocking, and advanced async testing.

### Test Structure (AAA Pattern)
Tests are organized using the **Arrange-Act-Assert** pattern [plugins/python-development/skills/python-testing-patterns/SKILL.md:32-37]():
- **Arrange**: Set up test data and preconditions (often using `pytest.fixture`).
- **Act**: Execute the code under test.
- **Assert**: Verify the results using `assert` or `pytest.raises` for exceptions [plugins/python-development/skills/python-testing-patterns/SKILL.md:127-129]().

### Advanced Python Patterns
- **Fixtures**: Use `yield` for setup and teardown [plugins/python-development/skills/python-testing-patterns/SKILL.md:161-172]().
- **Async Testing**: Utilizes `@pytest.mark.asyncio` for testing coroutines and concurrent operations [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:18-35]().
- **Property-Based Testing**: Integrated via `hypothesis` to test invariants across generated input sets [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:210-253]().

Sources: [plugins/python-development/skills/python-testing-patterns/SKILL.md:1-205](), [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:1-253]()

---

## E2E Testing with Playwright

The `e2e-testing-patterns` skill documents the implementation of robust end-to-end suites, prioritizing the **Page Object Model (POM)** for maintainability [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:96-153]().

### Playwright Integration Strategy

```mermaid
graph LR
    subgraph "Playwright Architecture"
        Config["playwright.config.ts<br/>(Global Setup)"]
        POM["Page Object Model<br/>(LoginPage.ts)"]
        Fixtures["Test Data Fixtures<br/>(test-data.ts)"]
    end
    
    subgraph "Execution"
        AutoWait["Auto-waiting Assertions<br/>(expect.toBeVisible)"]
        NetMock["Network Mocking<br/>(page.route)"]
    end
    
    Config --> POM
    POM --> AutoWait
    Fixtures --> POM
    NetMock --> AutoWait
```

### Key E2E Patterns
- **Page Object Model**: Encapsulates page-specific logic and locators (e.g., `this.emailInput = page.getByLabel("Email")`) to isolate tests from UI changes [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:102-130]().
- **Waiting Strategies**: Forbids fixed timeouts (`waitForTimeout`) in favor of auto-waiting assertions like `expect(page).toHaveURL()` or `page.waitForResponse()` [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:215-235]().
- **Network Interception**: Uses `page.route()` to mock API failures or specific data states without requiring a backend [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:245-251]().

Sources: [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:1-251]()

---

## Debugging & Root Cause Analysis

The system employs a systematic debugging process based on the scientific method [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:23-30]().

### Debugging Workflow
1. **Reproduce**: Create a minimal reproduction and document exact steps [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:53-72]().
2. **Binary Search**: Narrow down problematic code by commenting out sections or using `git bisect` [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:130-134](), [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:67-98]().
3. **Information Gathering**: Capture full stack traces and environment details [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:74-99]().

### Advanced Git for QA
- **Git Bisect**: Used to find the specific commit that introduced a regression via binary search [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:67-88]().
- **Automated Bisect**: Running `git bisect run ./test.sh` to automatically identify bugs in the history [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:90-98]().

Sources: [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:1-149](), [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:67-98]()

---

## Performance Engineering & Optimization

The `multi-agent-optimize` command coordinates specialized agents to identify and resolve system bottlenecks.

### Optimization Components
- **Python Performance**: Utilizes `cProfile` and `pstats` to identify slow functions [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:257-265]().
- **Numerical Optimization**: Recommends `NumPy` vectorization over pure Python loops for significant speedups [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:7-49]().
- **Memory Efficiency**: Implements `__slots__` in Python classes to reduce memory overhead for high-frequency objects [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:83-117]().
- **Concurrency**: Leverages `multiprocessing` for CPU-bound tasks and `asyncio` for I/O-bound tasks [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:119-199]().

Sources: [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:257-265](), [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:1-245]()

---

# Page: Security & Reverse Engineering

# Security & Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/reverse-engineering/agents/firmware-analyst.md](plugins/reverse-engineering/agents/firmware-analyst.md)
- [plugins/reverse-engineering/agents/malware-analyst.md](plugins/reverse-engineering/agents/malware-analyst.md)
- [plugins/reverse-engineering/agents/reverse-engineer.md](plugins/reverse-engineering/agents/reverse-engineer.md)
- [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md](plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md)
- [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md](plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md)
- [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md](plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md)
- [plugins/reverse-engineering/skills/memory-forensics/SKILL.md](plugins/reverse-engineering/skills/memory-forensics/SKILL.md)
- [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md](plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md)
- [plugins/security-compliance/commands/compliance-check.md](plugins/security-compliance/commands/compliance-check.md)
- [plugins/security-scanning/agents/threat-modeling-expert.md](plugins/security-scanning/agents/threat-modeling-expert.md)
- [plugins/security-scanning/commands/security-sast.md](plugins/security-scanning/commands/security-sast.md)

</details>



This page documents the security scanning, vulnerability analysis, and reverse engineering capabilities within the plugin ecosystem. These plugins provide specialized agents and skills for defensive security research, firmware analysis, binary reverse engineering, malware analysis, and security auditing.

**Scope:** This page covers security-focused plugins including `security-scanning`, `reverse-engineering`, and related embedded systems analysis. For security aspects of code review, see [Testing & Quality Assurance](#4.3). For backend API security patterns, see [Backend Development Plugins](#4.1).

---

## Plugin Architecture

The security and reverse engineering domain spans multiple specialized plugins, each providing focused capabilities:

| Plugin | Agents | Skills | Primary Focus |
|--------|--------|--------|---------------|
| `security-scanning` | `security-auditor`, `threat-modeling-expert` | `sast-configuration`, `stride-analysis-patterns` | SAST, OWASP compliance, multi-phase security assessment, threat modeling |
| `reverse-engineering` | `firmware-analyst`, `reverse-engineer`, `malware-analyst` | `anti-reversing-techniques`, `memory-forensics`, `binary-analysis-patterns`, `protocol-reverse-engineering` | Firmware extraction, binary analysis, malware triage |
| `security-compliance` | `compliance-expert` | N/A | Regulatory compliance checks (GDPR, HIPAA, SOC2, PCI-DSS) |
| `comprehensive-review` | `security-auditor` (shared) | N/A | Security perspective in multi-dimensional code review |
| `application-performance` | `performance-engineer` | N/A | Side-channel and timing-based performance analysis |

**Strategic Model Assignment:** The `security-auditor` agent uses **Opus** (Tier 1) for critical security decisions [plugins/security-scanning/agents/security-auditor.md:4](). Reverse engineering agents like `firmware-analyst` also utilize **Opus** for complex analysis tasks requiring deep expertise [plugins/reverse-engineering/agents/firmware-analyst.md:4](). The `threat-modeling-expert` and `malware-analyst` agents are also assigned **Opus** [plugins/security-scanning/agents/threat-modeling-expert.md:4](), [plugins/reverse-engineering/agents/malware-analyst.md:4]().

Sources: [plugins/security-scanning/agents/security-auditor.md:1-5](), [plugins/reverse-engineering/agents/firmware-analyst.md:1-5](), [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:1-4](), [plugins/security-scanning/agents/threat-modeling-expert.md:1-5](), [plugins/reverse-engineering/agents/malware-analyst.md:1-5]()

---

## Agent Ecosystem

The following diagram maps the relationship between agents, their model assignments, and primary capabilities:

```mermaid
graph TB
    subgraph "Security Scanning & Audit"
        SA["security-auditor"]
        TME["threat-modeling-expert"]
        CE["compliance-expert"]
        
        SA_MODEL["Model: Opus"]
        TME_MODEL["Model: Opus"]
        CE_MODEL["Model: Opus"]
        
        SA_CAP["Capabilities: SAST, DAST, IAST, OWASP, Compliance"]
        TME_CAP["Capabilities: STRIDE, PASTA, Attack Trees"]
        CE_CAP["Capabilities: GDPR, HIPAA, SOC2, PCI-DSS"]
    end
    
    subgraph "Reverse Engineering Agents"
        FA["firmware-analyst"]
        RE["reverse-engineer"]
        MA["malware-analyst"]
        
        FA_MODEL["Model: Opus"]
        RE_MODEL["Model: Opus"]
        MA_MODEL["Model: Opus"]
    end
    
    subgraph "Performance & Side-Channel"
        PE["performance-engineer"]
        PE_MODEL["Model: inherit"]
    end
    
    subgraph "Skill System (Code Entities)"
        SKILL1["anti-reversing-techniques"]
        SKILL2["memory-forensics"]
        SKILL3["binary-analysis-patterns"]
        SKILL4["protocol-reverse-engineering"]
    end
    
    SA --> SA_MODEL
    SA --> SA_CAP
    
    TME --> TME_MODEL
    TME --> TME_CAP
    
    CE --> CE_MODEL
    CE --> CE_CAP
    
    FA --> FA_MODEL
    FA --> SKILL1
    FA --> SKILL2
    
    RE --> RE_MODEL
    RE --> SKILL3
    RE --> SKILL4
    
    MA --> MA_MODEL
    MA --> SKILL1
    MA --> SKILL2
    
    PE --> PE_MODEL
    PE --> SKILL3
    
    style SA fill:#ffffff,stroke:#333,stroke-width:2px
    style TME fill:#ffffff,stroke:#333,stroke-width:2px
    style CE fill:#ffffff,stroke:#333,stroke-width:2px
    style FA fill:#ffffff,stroke:#333,stroke-width:2px
    style RE fill:#ffffff,stroke:#333,stroke-width:2px
    style MA fill:#ffffff,stroke:#333,stroke-width:2px
```

**Agent Distribution:** Security and reverse engineering agents are prioritized for Opus (Tier 1) due to the complexity of vulnerability research and binary analysis [plugins/reverse-engineering/agents/firmware-analyst.md:4-5]().

Sources: [plugins/security-scanning/agents/security-auditor.md:1-5](), [plugins/reverse-engineering/agents/firmware-analyst.md:1-5](), [plugins/application-performance/agents/performance-engineer.md:1-5](), [plugins/security-scanning/agents/threat-modeling-expert.md:1-5](), [plugins/reverse-engineering/agents/malware-analyst.md:1-5]()

---

## Security Auditing with `security-auditor`

The `security-auditor` agent provides comprehensive security assessment capabilities across multiple plugins including `security-scanning`, `security-compliance`, and `comprehensive-review`.

### Capabilities

**DevSecOps & Automation:**
- **Pipeline Integration:** SAST (SonarQube, Checkmarx, Semgrep), DAST (OWASP ZAP, Burp Suite), and IAST integration [plugins/security-scanning/agents/security-auditor.md:17-18]().
- **Software Supply Chain:** SLSA framework, SBOM management, and dependency scanning (Snyk, WhiteSource) [plugins/security-scanning/agents/security-auditor.md:21,47]().
- **Secrets Management:** Integration with HashiCorp Vault and cloud-native secret managers [plugins/security-scanning/agents/security-auditor.md:22]().

**Modern Authentication:**
- **Identity Protocols:** Deep knowledge of OAuth 2.0/2.1, OIDC, SAML 2.0, and WebAuthn/FIDO2 [plugins/security-scanning/agents/security-auditor.md:26]().
- **JWT Security:** Implementation review, token validation, and key management best practices [plugins/security-scanning/agents/security-auditor.md:27]().

**Cloud & Infrastructure Security:**
- **Posture Management:** AWS Security Hub, Microsoft Defender for Cloud, and GCP Security Command Center [plugins/security-scanning/agents/security-auditor.md:53]().
- **Container Security:** Kubernetes Pod Security Standards, network policies, and runtime security [plugins/security-scanning/agents/security-auditor.md:58]().

### Compliance Frameworks
The agent masters regulatory frameworks including GDPR, HIPAA, PCI-DSS, SOC 2, and NIST Cybersecurity Framework [plugins/security-scanning/agents/security-auditor.md:63]().

Sources: [plugins/security-scanning/agents/security-auditor.md:1-120](), [plugins/security-compliance/commands/compliance-check.md:1-110]()

---

## Static Application Security Testing (SAST)

The `security-sast` command provides comprehensive SAST capabilities across multiple languages and frameworks. It integrates various tools and identifies common vulnerability patterns.

### SAST Tool Integration

The command orchestrates several SAST tools based on the codebase's language:

| Language(s) | Tool | Installation/Usage Example | Configuration Example |
|-------------|------|----------------------------|-----------------------|
| Python      | Bandit | `pip install bandit`, `bandit -r . -f json` | [plugins/security-scanning/commands/security-sast.md:53-84]() |
| JS/TS       | ESLint Security | `npm install @eslint/plugin-security`, `eslint . --format json` | [plugins/security-scanning/commands/security-sast.md:87-107]() |
| Multi-lang  | Semgrep | `pip install semgrep`, `semgrep --config=auto --json` | [plugins/security-scanning/commands/security-sast.md:110-176]() |
| Java        | SpotBugs | `mvn spotbugs:check` | N/A |
| Ruby        | Brakeman | `brakeman -o report.json -f json` | N/A |
| Go          | Gosec | `gosec -fmt=json -out=gosec.json ./...` | N/A |
| Rust        | Cargo Clippy | `cargo clippy -- -W clippy::unwrap_used` | N/A |

### Vulnerability Patterns

The `security-sast` command identifies and provides remediation guidance for critical vulnerability types:

| Vulnerability | Vulnerable Pattern | Secure Pattern |
|---------------|--------------------|----------------|
| SQL Injection | String formatting/concatenation with user input in SQL queries | Parameterized queries, ORMs [plugins/security-scanning/commands/security-sast.md:194-196]() |
| XSS           | Direct HTML manipulation with unsanitized user input (`innerHTML`) | `textContent`, React auto-escaping, `DOMPurify.sanitize()` [plugins/security-scanning/commands/security-sast.md:206-215]() |
| Hardcoded Secrets | API keys, passwords, tokens in source code | Environment variables (`os.environ.get()`) [plugins/security-scanning/commands/security-sast.md:224-226]() |
| Path Traversal | Opening files using unsanitized user input | Path sanitization (`os.path.realpath()`, `os.path.join()`) [plugins/security-scanning/commands/security-sast.md:236-245]() |
| Insecure Deserialization | `pickle.loads()`, `yaml.load()` with untrusted data | `json.loads()`, `yaml.safe_load()` [plugins/security-scanning/commands/security-sast.md:254-258]() |
| Command Injection | `os.system()` or `subprocess` with `shell=True` and user input | Array arguments for `subprocess.run()`, `shlex.quote()` [plugins/security-scanning/commands/security-sast.md:267-270]() |

Sources: [plugins/security-scanning/commands/security-sast.md:1-274]()

---

## Firmware Analysis with `firmware-analyst`

The `firmware-analyst` agent specializes in embedded systems security and hardware reverse engineering [plugins/reverse-engineering/agents/firmware-analyst.md:1-3]().

### Analysis Workflow

```mermaid
graph TD
    subgraph "Phase 1: Acquisition (Natural Language Space)"
        SW_ACQ["Software Acquisition (Vendor, Debug Interface)"]
        HW_ACQ["Hardware Acquisition (UART, JTAG, SPI Flash)"]
    end

    subgraph "Phase 2: Identification (Code Entity Space)"
        FILE_ID["file firmware.bin"]
        BINWALK_ID["binwalk firmware.bin"]
        ENTROPY["binwalk --entropy firmware.bin"]
        STRINGS["strings -a firmware.bin"]
    end
    
    subgraph "Phase 3: Extraction (Code Entity Space)"
        BINWALK_EXTRACT["binwalk --extract firmware.bin"]
        BINWALK_MATRYOSHKA["binwalk -eM firmware.bin"]
        UNSQUASHFS["unsquashfs filesystem.squashfs"]
        JEFFERSON["jefferson filesystem.jffs2"]
    end
    
    subgraph "Phase 4: File System Analysis (Code Entity Space)"
        FIND_CONF["find . -name *.conf"]
        GREP_PASSWD["grep -r password"]
        CHECKSEC["checksec --dir=./bin/"]
    end

    subgraph "Phase 5: Binary Analysis (Code Entity Space)"
        READELF["readelf -h bin/httpd"]
        GHIDRA_LOAD["Load in Ghidra (ARM/MIPS)"]
        QEMU_EMULATE["qemu-user-static /bin/sh"]
    end
    
    SW_ACQ --> FILE_ID
    HW_ACQ --> FILE_ID
    FILE_ID --> BINWALK_ID
    BINWALK_ID --> ENTROPY
    ENTROPY --> STRINGS
    STRINGS --> BINWALK_EXTRACT
    BINWALK_EXTRACT --> BINWALK_MATRYOSHKA
    BINWALK_MATRYOSHKA --> UNSQUASHFS
    UNSQUASHFS --> JEFFERSON
    JEFFERSON --> FIND_CONF
    FIND_CONF --> GREP_PASSWD
    GREP_PASSWD --> CHECKSEC
    CHECKSEC --> READELF
    READELF --> GHIDRA_LOAD
    GHIDRA_LOAD --> QEMU_EMULATE
```

**Key Commands & Tools:**
- **Acquisition:** Methods include downloading from vendors, extracting via UART debug interfaces (`dd if=/dev/mtd0`), or hardware methods like JTAG/SWD and SPI flash dumps [plugins/reverse-engineering/agents/firmware-analyst.md:40-67]().
- **Identification:** Uses `file`, `binwalk` (especially `binwalk v3` for entropy analysis), and `strings` for initial triage [plugins/reverse-engineering/agents/firmware-analyst.md:73-88]().
- **Extraction:** `binwalk --extract` and `binwalk --matryoshka` for recursive extraction. Specialized tools like `unsquashfs`, `jefferson` (JFFS2), `ubireader_extract_images` (UBIFS), and `unyaffs` for specific filesystem types [plugins/reverse-engineering/agents/firmware-analyst.md:93-114]().
- **File System Analysis:** Standard Linux utilities like `find` and `grep` to locate configuration files, hardcoded credentials, and vulnerable binaries (`checksec`) [plugins/reverse-engineering/agents/firmware-analyst.md:122-137]().
- **Binary Analysis:** `readelf` for architecture identification, Ghidra for multi-architecture disassembly, and `qemu-user-static` for user-mode emulation within a chroot environment [plugins/reverse-engineering/agents/firmware-analyst.md:142-156, 249-262]().

### Vulnerability Classes
- **Authentication Issues:** Hardcoded credentials, backdoor accounts, weak password hashing, authentication bypasses [plugins/reverse-engineering/agents/firmware-analyst.md:161-168]().
- **Command Injection:** Detecting `sprintf(cmd, "ping %s", user_input); system(cmd);` patterns and providing test payloads like `; id` or `| cat /etc/passwd` [plugins/reverse-engineering/agents/firmware-analyst.md:173-182]().
- **Memory Corruption:** Stack buffer overflows (`strcpy`, `sprintf` without bounds), heap overflows, format string vulnerabilities, integer overflows, and use-after-free bugs [plugins/reverse-engineering/agents/firmware-analyst.md:187-193]().
- **Information Disclosure:** Debug interfaces (UART, JTAG) left enabled, verbose error messages, exposed configuration files, and unencrypted firmware updates [plugins/reverse-engineering/agents/firmware-analyst.md:198-202]().

Sources: [plugins/reverse-engineering/agents/firmware-analyst.md:1-265]()

---

## Malware Analysis with `malware-analyst`

The `malware-analyst` agent specializes in defensive malware research, threat intelligence, and incident response [plugins/reverse-engineering/agents/malware-analyst.md:1-3]().

### Analysis Methodology

The agent follows a structured approach to malware analysis:

1.  **Safe Handling:** Emphasizes isolation (air-gapped VM), snapshots, isolated networks (INetSim), and documentation [plugins/reverse-engineering/agents/malware-analyst.md:49-55]().
2.  **Triage:** Quick assessment using `file`, `sha256sum`, `strings`, `FLOSS` (for obfuscated strings), `diec` (Detect It Easy), `exeinfope` for packer detection, and `rabin2`/`dumpbin` for import analysis [plugins/reverse-engineering/agents/malware-analyst.md:59-74]().
3.  **Static Analysis:** Loading into disassemblers (IDA Pro, Ghidra), identifying main functionality, mapping execution flow, and extracting IOCs (C2 addresses, file paths, mutex names) [plugins/reverse-engineering/agents/malware-analyst.md:78-83]().
4.  **Dynamic Analysis:** Setting up an environment with monitoring tools (Process Monitor, Wireshark, Regshot, API Monitor), executing the sample, and documenting observed behavior (network connections, file/registry changes, processes spawned, persistence) [plugins/reverse-engineering/agents/malware-analyst.md:87-105]().

### Common Malware Techniques

-   **Persistence Mechanisms:** Registry Run keys, Scheduled tasks, Services, WMI subscriptions, DLL/COM hijacking, Startup folder, Boot records [plugins/reverse-engineering/agents/malware-analyst.md:109-120]().
-   **Evasion Techniques:** Anti-VM (CPUID, registry checks), Anti-debugging (IsDebuggerPresent, NtQueryInformationProcess), Anti-sandbox (sleep acceleration, mouse movement), Packing (UPX, Themida, VMProtect), Obfuscation (string encryption, control flow flattening), Process hollowing, Living-off-the-land [plugins/reverse-engineering/agents/malware-analyst.md:124-132]().
-   **C2 Communication:** HTTP/HTTPS, DNS tunneling, Domain Generation Algorithms (DGA), Fast flux, Tor/I2P, Social media, Cloud services [plugins/reverse-engineering/agents/malware-analyst.md:136-143]().

### Tool Proficiency

The agent is proficient with various tools for different stages of analysis:

-   **Analysis Platforms:** Cuckoo Sandbox, ANY.RUN, Hybrid Analysis, Joe Sandbox, CAPE [plugins/reverse-engineering/agents/malware-analyst.md:149-155]().
-   **Monitoring Tools:** Process Monitor, Process Hacker, Wireshark, API Monitor, Regshot [plugins/reverse-engineering/agents/malware-analyst.md:159-164]().
-   **Unpacking Tools:** Unipacker, x64dbg (with Scylla), OllyDumpEx, PE-sieve, UPX [plugins/reverse-engineering/agents/malware-analyst.md:168-174]().

### IOC Extraction

The agent extracts various Indicators of Compromise (IOCs) and can generate YARA rules:

-   **Network:** IP addresses, Domain names, URLs, User-Agent strings, JA3/JA3S fingerprints [plugins/reverse-engineering/agents/malware-analyst.md:183-188]().
-   **File System:** File paths, hashes (MD5, SHA1, SHA256), names, Mutex names [plugins/reverse-engineering/agents/malware-analyst.md:191-195]().
-   **Registry:** Modified registry keys, Persistence locations [plugins/reverse-engineering/agents/malware-analyst.md:198-199]().
-   **Process:** Process names, Command line arguments, Injected processes [plugins/reverse-engineering/agents/malware-analyst.md:202-204]().
-   **YARA Rules:** Example rule for detecting common packer characteristics [plugins/reverse-engineering/agents/malware-analyst.md:208-222]().

Sources: [plugins/reverse-engineering/agents/malware-analyst.md:1-251]()

---

## Binary Analysis Patterns

The `binary-analysis-patterns` skill provides comprehensive techniques for analyzing compiled binaries, understanding assembly code, and reconstructing program logic [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:1-8]().

### Disassembly Fundamentals

-   **x86-64 Instruction Patterns:** Covers function prologues/epilogues and calling conventions for System V AMD64 (Linux, macOS) and Microsoft x64 (Windows) [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:15-73]().
-   **ARM Assembly Patterns:** Details ARM64 (AArch64) and ARM32 calling conventions, including argument passing (X0-X7 for ARM64, R0-R3 for ARM32) and frame pointer/link register usage [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:77-107]().

### Control Flow Patterns

Identifies common control flow structures in assembly:

-   **Conditional Branches:** `if (a == b)` translated to `cmp eax, ebx; jne skip_block` [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:113-130]().
-   **Loop Patterns:** `for`, `while`, and `do-while` loops, recognized by `cmp` and conditional/unconditional jumps [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:135-159]().
-   **Switch Statement Patterns:** Distinguishes between jump table implementations and sequential comparison for smaller switch statements [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:164-178]().

### Data Structure Patterns

-   **Array Access:** Patterns for accessing elements in arrays, including multi-dimensional arrays, based on base address and index scaling [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:184-196]().
-   **Structure Access:** Identifying field access within C-style structs by observing offsets from a base pointer [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:200-217]().
-   **Linked List Traversal:** Recognizing loops that update a pointer with `mov rdi, [rdi+8]` (assuming `next` at offset 8) [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:222-229]().

### Common Code Patterns

-   **String Operations:** Assembly equivalents of `strlen`, `strcpy`, and `memcpy` (using `rep movsb`) [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:235-263]().
-   **Arithmetic Patterns:** Optimized assembly for multiplication by constants (`lea`), division by powers of 2, and modulo operations [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:268-288]().
-   **Bit Manipulation:** Patterns for testing, setting, clearing, and toggling specific bits, as well as counting leading zeros (`bsr`) and population count (`popcnt`) [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:293-312]().

### Decompilation Patterns

-   **Variable Recovery:** Identifying local variables and stack-allocated arrays by their offsets from the base pointer (`rbp`) [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:318-327]().
-   **Function Signature Recovery:** Inferring function parameters by observing register usage according to calling conventions [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:330-334]().

Sources: [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:1-3526]()

---

## Memory Forensics

The `memory-forensics` skill provides techniques for acquiring, analyzing, and extracting artifacts from memory dumps for incident response and malware analysis [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:1-8]().

### Memory Acquisition

-   **Live Acquisition Tools:**
    -   **Windows:** WinPmem, DumpIt, Belkasoft RAM Capturer, Magnet RAM Capture [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:16-26]().
    -   **Linux:** LiME (Linux Memory Extractor), `/dev/mem`, `/proc/kcore` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:30-37]().
    -   **macOS:** osxpmem, MacQuisition [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:41-44]().
-   **Virtual Machine Memory:** Direct copying of `.vmem` files for VMware, `dumpvmcore` for VirtualBox, `virsh dump` for QEMU, and checkpoint analysis for Hyper-V [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:48-61]().

### Volatility 3 Framework

The skill extensively uses Volatility 3 for memory analysis.

-   **Installation and Setup:** `pip install volatility3`, installation of symbol tables, and basic usage with `-f memory.raw` and `-s /path/to/symbols` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:67-84]().
-   **Essential Plugins:**
    -   **Process Analysis:** `windows.pslist`, `windows.pstree`, `windows.psscan` (hidden processes), `windows.memmap`, `windows.envars`, `windows.cmdline` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:89-108]().
    -   **Network Analysis:** `windows.netscan`, `windows.netstat` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:113-116]().
    -   **DLL and Module Analysis:** `windows.dlllist`, `windows.ldrmodules` (hidden/injected DLLs), `windows.modules`, `windows.moddump` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:121-134]().
    -   **Memory Injection Detection:** `windows.malfind`, `windows.vadinfo`, `windows.vadyarascan` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:139-147]().
    -   **Registry Analysis:** `windows.registry.hivelist`, `windows.registry.printkey`, `windows.registry.hivescan` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:152-162]().
    -   **File System Artifacts:** `windows.filescan`, `windows.dumpfiles`, `windows.mftscan` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:167-174]().
-   **Linux/macOS Analysis:** Specific plugins for process listing, network connections, bash history, kernel modules, and mount points on Linux and macOS [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:179-214]().

### Analysis Workflows

-   **Malware Analysis Workflow:** Step-by-step guide including initial process survey, network connections, injection detection, analysis of suspicious processes, dumping executables, string extraction, and YARA scanning [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:219-243]().
-   **Incident Response Workflow:** Focuses on timeline generation, user activity, persistence mechanisms (registry run keys, services, scheduled tasks), and recent files [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:248-267]().

### Data Structures

The skill provides insights into critical Windows kernel data structures relevant to memory forensics:

-   **EPROCESS (Executive Process):** Contains `KPROCESS`, `CreateTime`, `ExitTime`, `ActiveProcessLinks` (doubly-linked list for process enumeration), `UniqueProcessId` (PID), and a pointer to the `PEB` [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:273-286]().
-   **PEB (Process Environment Block):** Includes `BeingDebugged` (a common anti-debug check), `ImageBaseAddress`, and `Ldr` (loader data for DLL list) [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:289-298]().
-   **VAD (Virtual Address Descriptor):** Describes memory regions within a process, crucial for detecting injected code or suspicious memory allocations [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:303-312]().

Sources: [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:1-4944]()

---

## Protocol Reverse Engineering

The `protocol-reverse-engineering` skill provides comprehensive techniques for capturing, analyzing, and documenting network protocols [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:1-8]().

### Traffic Capture

-   **Wireshark Capture:** Command-line usage for capturing on specific interfaces, with filters, to files, and ring buffer captures [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:13-24]().
-   **tcpdump Capture:** Basic capture, filtering, capturing specific bytes, and real-time display [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:28-39]().
-   **Man-in-the-Middle Capture:** Using `mitmproxy` for HTTP/HTTPS interception (transparent mode, SSL insecure) and `Burp Suite` for proxying [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:43-58]().

### Protocol Analysis

-   **Wireshark Analysis:** Display filters (e.g., `tcp.port == 8080`, `http.request.method == "POST"`), following TCP/HTTP streams, exporting objects, and decryption setup (TLS (Pre)-Master-Secret log) [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:63-83]().
-   **tshark Analysis:** Extracting specific fields, generating statistics (`conv,tcp`, `endpoints,ip`), filtering and extracting to JSON, and protocol hierarchy analysis [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:88-100]().
-   **Scapy for Custom Analysis:** Python code examples for reading pcaps, analyzing packets (IP, TCP, Raw layers), filtering, and creating/sending custom packets [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:105-125]().

### Protocol Identification

-   **Common Protocol Signatures:** Lists common magic numbers and banners for protocols like HTTP, TLS/SSL, DNS, SMB, SSH, FTP, SMTP, MySQL, PostgreSQL, Redis, MongoDB [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:130-143]().
-   **Protocol Header Patterns:** Illustrates generic header structures with fields like magic number, version, length, message type, and sequence number [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:148-159]().

### Binary Protocol Analysis

-   **Structure Identification:** Describes common binary protocol patterns such as length-prefixed messages, Type-Length-Value (TLV) structures, and fixed headers with variable payloads [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:165-192]().
-   **Python Protocol Parser:** Provides Python code examples using `struct` and `dataclasses` to parse binary message headers and TLV structures [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:197-239]().
-   **Hex Dump Analysis:** A Python `hexdump` function for formatting binary data, useful for visual inspection of raw protocol bytes [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:243-254]().

### Encryption Analysis

-   **Identifying Encryption:** Uses entropy analysis (Python `entropy` function) as a heuristic to suggest the presence of encryption or compression in data streams [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:260-276]().

Sources: [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:1-7231]()

---

## Anti-Reversing Techniques

The `anti-reversing-techniques` skill provides strategies for identifying and bypassing software protections [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:2-3]().

### Anti-Debugging Detection
The system identifies common API and PEB-based checks used by protected software:

| Technique | Implementation Detail | Code Pointer |
|-----------|-----------------------|--------------|
| **API Checks** | `IsDebuggerPresent`, `CheckRemoteDebuggerPresent`, `NtQueryInformationProcess` (ProcessDebugPort, ProcessDebugFlags) | [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:46-80]() |
| **PEB Flags** | `peb->BeingDebugged`, `peb->NtGlobalFlag & 0x70`, `peb->ProcessHeap` flags | [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:87-105]() |
| **Timing Checks** | `RDTSC` opcodes, `QueryPerformanceCounter`, `GetTickCount` | [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:113-132]() |
| **Exception Handling** | Debugger consuming `INT 3` or `ICEBP` via SEH/VEH | [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:169-184]() |
| **Linux ptrace** | `ptrace(PTRACE_TRACEME, ...)` check | [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:191-195]() |
| **Linux /proc/self/status** | Checking `TracerPid` in `/proc/self/status` | [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:198-204]() |

### Advanced Obfuscation & Packing
For sophisticated protections, the system references advanced methodologies:

-   **Packing and Encryption:** Identification of common packers (UPX, Themida, VMProtect) and unpacking methodologies (static, dynamic, OEP finding techniques like ESP trick) [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:8-61]().
-   **Code Virtualization:** Identifying VM entry points, handler tables, virtual registers, and bytecode locations. Includes a devirtualization analysis workflow and VMProtect-specific notes [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:84-162]().
-   **Anti-Disassembly:** Detecting overlapping instructions, junk byte insertion, self-modifying code patterns, and Return-Oriented Programming (ROP) as obfuscation [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:165-220]().

### Python Timing Scanner
The skill includes a scanner for identifying timing-based anti-debug patterns in binaries:

```python
# [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:142-148]
PATTERNS = {
    "RDTSC":              rb"\x0f\x31",
    "RDTSCP":             rb"\x0f\x01\xf9",
    "GetTickCount":       rb"GetTickCount\x00",
    "QueryPerfCounter":   rb"QueryPerformanceCounter\x00",
}
```

Sources: [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:1-204](), [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:1-220]()

---

## Infrastructure Security Patterns

Security extends to infrastructure through standardized Terraform module patterns in the `cloud-infrastructure` plugin.

**AWS Security Best Practices:**
- **Encryption:** Enabling encryption by default and using KMS [plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md:62,66]().
- **IAM:** Implementing least-privilege IAM roles and IRSA (IAM Roles for Service Accounts) for EKS [plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md:14,63]().
- **Monitoring:** Enabling VPC Flow Logs, GuardDuty, and SecurityHub [plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md:9,69]().

Sources: [plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md:1-71]()

---

## Performance & Side-Channel Analysis

The `performance-engineer` agent, while primarily focused on optimization, handles capabilities relevant to timing-based security analysis and observability [plugins/application-performance/agents/performance-engineer.md:2-3]().

**Observability Stack:**
- **OpenTelemetry:** Distributed tracing and correlation across services [plugins/application-performance/agents/performance-engineer.md:17]().
- **Profiling:** CPU flame graphs and memory heap analysis to detect anomalous behavior or resource exhaustion [plugins/application-performance/agents/performance-engineer.md:26-27]().

Sources: [plugins/application-performance/agents/performance-engineer.md:1-120]()

---

# Page: AI & ML Engineering

# AI & ML Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/agent-orchestration/commands/multi-agent-optimize.md](plugins/agent-orchestration/commands/multi-agent-optimize.md)
- [plugins/llm-application-dev/.claude-plugin/plugin.json](plugins/llm-application-dev/.claude-plugin/plugin.json)
- [plugins/llm-application-dev/README.md](plugins/llm-application-dev/README.md)
- [plugins/llm-application-dev/agents/ai-engineer.md](plugins/llm-application-dev/agents/ai-engineer.md)
- [plugins/llm-application-dev/agents/prompt-engineer.md](plugins/llm-application-dev/agents/prompt-engineer.md)
- [plugins/llm-application-dev/agents/vector-database-engineer.md](plugins/llm-application-dev/agents/vector-database-engineer.md)
- [plugins/llm-application-dev/commands/langchain-agent.md](plugins/llm-application-dev/commands/langchain-agent.md)
- [plugins/llm-application-dev/commands/prompt-optimize.md](plugins/llm-application-dev/commands/prompt-optimize.md)
- [plugins/llm-application-dev/skills/embedding-strategies/SKILL.md](plugins/llm-application-dev/skills/embedding-strategies/SKILL.md)
- [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md](plugins/llm-application-dev/skills/langchain-architecture/SKILL.md)
- [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md](plugins/llm-application-dev/skills/llm-evaluation/SKILL.md)
- [plugins/llm-application-dev/skills/prompt-engineering-patterns/SKILL.md](plugins/llm-application-dev/skills/prompt-engineering-patterns/SKILL.md)
- [plugins/llm-application-dev/skills/prompt-engineering-patterns/references/chain-of-thought.md](plugins/llm-application-dev/skills/prompt-engineering-patterns/references/chain-of-thought.md)
- [plugins/llm-application-dev/skills/rag-implementation/SKILL.md](plugins/llm-application-dev/skills/rag-implementation/SKILL.md)
- [plugins/performance-testing-review/commands/ai-review.md](plugins/performance-testing-review/commands/ai-review.md)

</details>



## Purpose and Scope

This page documents the AI & ML Engineering capabilities within the plugin marketplace, focusing on production-ready LLM applications, LangGraph state management, RAG systems, prompt optimization, and AI agent development. The system provides specialized agents, skills, and tools for building intelligent applications powered by the latest model generations, including Claude 4.6 and GPT-5.4.

For infrastructure and deployment aspects of AI/ML systems, see [Infrastructure & Cloud Operations](#4.2). For testing AI-powered applications, see [Testing & Quality Assurance](#4.3). For multi-agent orchestration workflows, see [Multi-Agent Workflows](#5).

---

## AI/ML Plugin Ecosystem

The AI/ML engineering domain is primarily served by the `llm-application-dev` plugin. This plugin has been modernized to support **LangGraph StateGraph** patterns, replacing deprecated LangChain 0.x patterns.

### Core Components

| Component | Type | Purpose | Model Assignment |
|-----------|------|---------|------------------|
| `ai-engineer` | Agent | Production LLM apps, RAG, LangGraph orchestration | inherit |
| `prompt-engineer` | Agent | Advanced prompting, constitutional AI, model optimization | inherit |
| `vector-database-engineer` | Agent | Vector search, embedding strategies, index tuning | inherit |
| `prompt-optimize` | Command | Automated prompt optimization with CoT and Few-Shot | N/A |
| `langchain-agent` | Command | Create LangGraph-based agents with durable execution | N/A |

**Sources:** [plugins/llm-application-dev/agents/ai-engineer.md:1-5](), [plugins/llm-application-dev/agents/prompt-engineer.md:1-5](), [plugins/llm-application-dev/README.md:28-35](), [plugins/llm-application-dev/plugin.json:1-10]()

---

## Agent Architecture

### AI Engineering Agents

```mermaid
graph TB
    subgraph "Agent Layer"
        AI["ai-engineer<br/>(inherit model)"]
        PE["prompt-engineer<br/>(inherit model)"]
        VDE["vector-database-engineer<br/>(inherit model)"]
    end
    
    subgraph "Command Layer"
        PO["/llm-application-dev:prompt-optimize"]
        LGA["/llm-application-dev:langchain-agent"]
    end
    
    subgraph "Skill Layer"
        LGA_S["langchain-architecture<br/>(LangGraph StateGraph)"]
        RAG_S["rag-implementation<br/>(Hybrid Search)"]
        PEP_S["prompt-engineering-patterns<br/>(CoT/Few-Shot)"]
        EMB_S["embedding-strategies<br/>(Voyage AI)"]
    end
    
    subgraph "Model Integration"
        CLA["Claude Opus 4.7/Sonnet 4.6<br/>Haiku 4.5"]
        GPT["GPT-5.4 / GPT-5-mini"]
        OSS["Llama 3.3 / DeepSeek-V3"]
    end
    
    AI -->|"uses"| LGA_S
    AI -->|"uses"| RAG_S
    PE -->|"uses"| PEP_S
    VDE -->|"uses"| EMB_S
    
    PO -->|"calls"| PEP_S
    LGA -->|"invokes"| LGA_S
    
    LGA_S -->|"API requests"| CLA
    RAG_S -->|"retrieval"| EMB_S
```

**Diagram: AI Engineering Agent and Skill Integration**

The `ai-engineer` agent is the primary orchestrator for building generative AI systems. It leverages **LangGraph (LangChain 1.x)** for complex workflows using `StateGraph` and durable execution [plugins/llm-application-dev/agents/ai-engineer.md:39-44](). It is recommended to use **Voyage AI (voyage-3-large)** as the primary embedding model for Claude-based applications to ensure semantic alignment [plugins/llm-application-dev/agents/ai-engineer.md:29-30]().

The `prompt-engineer` agent implements the requirement to **always display complete prompt text** in a single block for easy copy-pasting, as specified in [plugins/llm-application-dev/agents/prompt-engineer.md:9-10]().

**Sources:** [plugins/llm-application-dev/agents/ai-engineer.md:7-12](), [plugins/llm-application-dev/agents/prompt-engineer.md:7-10](), [plugins/llm-application-dev/README.md:5-11]()

---

## Prompt Optimization System

The `prompt-optimize` command implements automated prompt enhancement using an assessment framework that evaluates clarity, structure, and model alignment [plugins/llm-application-dev/commands/prompt-optimize.md:20-30]().

### Optimization Strategies

```mermaid
graph LR
    subgraph "Prompt Optimization Patterns"
        COT["Chain-of-Thought<br/>(Step-by-Step)"]
        TOT["Tree-of-Thoughts<br/>(Multiple Paths)"]
        FSL["Few-Shot Learning<br/>(Strategic Examples)"]
        CAI["Constitutional AI<br/>(Self-Critique Loop)"]
    end
    
    subgraph "Model Specifics"
        GPT["GPT-5.4<br/>Structured JSON"]
        CLAUDE["Claude 4.6<br/>XML Tags/Thinking"]
    end
    
    COT -->|"improves"| GPT
    TOT -->|"improves"| CLAUDE
    FSL -->|"improves"| GPT
    CAI -->|"improves"| CLAUDE
```

**Diagram: Prompt Optimization Strategies**

- **Chain-of-Thought (CoT)**: Enhances prompts by adding step-by-step reasoning patterns [plugins/llm-application-dev/commands/prompt-optimize.md:40-59]().
- **Constitutional AI**: Implements a self-critique loop where the model reviews its response against principles of accuracy, safety, and quality [plugins/llm-application-dev/commands/prompt-optimize.md:106-124]().
- **Tree-of-Thoughts (ToT)**: Explores multiple solution paths and evaluates them for feasibility and efficiency [plugins/llm-application-dev/commands/prompt-optimize.md:67-82]().

**Sources:** [plugins/llm-application-dev/commands/prompt-optimize.md:1-263](), [plugins/llm-application-dev/skills/prompt-engineering-patterns/references/chain-of-thought.md:1-135]()

---

## RAG System Architecture

### Retrieval-Augmented Generation (RAG)

The `rag-implementation` skill provides patterns for building knowledge-grounded AI. It emphasizes **Hybrid Search** combining vector similarity (Dense) and keyword matching (Sparse/BM25) [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:51-58]().

**Recommended Stack (2026):**
- **Embeddings**: `voyage-3-large` (1024 dims) for Claude apps; `text-embedding-3-large` (3072 dims) for OpenAI apps [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:40-48]().
- **Vector DBs**: Pinecone (Serverless), Qdrant (Rust-based), pgvector (PostgreSQL), Weaviate [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:22-34]().
- **Reranking**: Cohere `rerank-3` or BGE reranker to improve retrieval quality [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:59-69]().

### LangGraph RAG Pattern

The system implements RAG using a `StateGraph` with a `TypedDict` state:

```python
class RAGState(TypedDict):
    question: str
    context: list[Document]
    answer: str
```
[plugins/llm-application-dev/skills/rag-implementation/SKILL.md:82-85]()

**Sources:** [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:1-216]()

---

## LangChain & LangGraph Architecture

The system has migrated to **LangChain 1.x** and **LangGraph 0.3.x** [plugins/llm-application-dev/README.md:71-78]().

### Core Patterns
- **ReAct Agent**: Reasoning + Acting with `create_react_agent` [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:49]().
- **Durable Execution**: Uses `MemorySaver` checkpointers to persist agent state across failures or sessions [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:168-175]().
- **Safe Tool Use**: The `calculate` tool uses `ast` (Abstract Syntax Trees) for safe mathematical evaluation instead of `eval()`, preventing code injection [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:135-163]().

**Sources:** [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:1-183]()

---

## Evaluation & Metrics

### LLM Evaluation Strategies

The `llm-evaluation` skill defines a comprehensive suite of metrics:

| Category | Metrics |
|----------|---------|
| **Text Generation** | BLEU, ROUGE, METEOR, BERTScore [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:26-32]() |
| **Retrieval (RAG)** | MRR, NDCG, Precision@K, Recall@K [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:41-47]() |
| **LLM-as-Judge** | Pointwise (scoring), Pairwise (comparison), Reference-based [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:61-71]() |

### Implementation Example (BERTScore)
The system utilizes `bert_score` with the `microsoft/deberta-xlarge-mnli` model to measure semantic similarity [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:185-203]().

**Sources:** [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:1-255]()

---

## Multi-Agent Optimization

The `multi-agent-optimize` tool provides a framework for performance engineering across distributed agent layers [plugins/agent-orchestration/commands/multi-agent-optimize.md:1-15]().

### Optimization Framework

```mermaid
graph TB
    subgraph "MultiAgentOrchestrator"
        DBA["DatabasePerformanceAgent"]
        APA["ApplicationPerformanceAgent"]
        FPA["FrontendPerformanceAgent"]
    end
    
    subgraph "Optimization Tasks"
        CC["Context Compression"]
        PE["Parallel Execution"]
        CO["Cost Optimization"]
    end
    
    DBA -->|"profiles"| CC
    APA -->|"profiles"| PE
    FPA -->|"profiles"| CO
```

**Diagram: Multi-Agent Optimization Topology**

- **Context Compression**: Uses semantic relevance filtering and dynamic resizing to manage token budgets [plugins/agent-orchestration/commands/multi-agent-optimize.md:71-89]().
- **Parallel Execution**: Orchestrates agents using `ThreadPoolExecutor` for coordinated system-wide optimization [plugins/agent-orchestration/commands/multi-agent-optimize.md:103-121]().
- **Cost Optimization**: Implements adaptive model selection (e.g., routing to `claude-4-haiku` for low complexity tasks) to manage token usage [plugins/agent-orchestration/commands/multi-agent-optimize.md:144-157]().

**Sources:** [plugins/agent-orchestration/commands/multi-agent-optimize.md:1-185]()

---

# Page: Frontend, Mobile & UI Design

# Frontend, Mobile & UI Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/backend-development/.claude-plugin/plugin.json](plugins/backend-development/.claude-plugin/plugin.json)
- [plugins/data-engineering/.claude-plugin/plugin.json](plugins/data-engineering/.claude-plugin/plugin.json)
- [plugins/documentation-generation/skills/openapi-spec-generation/SKILL.md](plugins/documentation-generation/skills/openapi-spec-generation/SKILL.md)
- [plugins/dotnet-contribution/.claude-plugin/plugin.json](plugins/dotnet-contribution/.claude-plugin/plugin.json)
- [plugins/framework-migration/.claude-plugin/plugin.json](plugins/framework-migration/.claude-plugin/plugin.json)
- [plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md](plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md)
- [plugins/incident-response/.claude-plugin/plugin.json](plugins/incident-response/.claude-plugin/plugin.json)
- [plugins/javascript-typescript/skills/javascript-testing-patterns/SKILL.md](plugins/javascript-typescript/skills/javascript-testing-patterns/SKILL.md)
- [plugins/javascript-typescript/skills/modern-javascript-patterns/SKILL.md](plugins/javascript-typescript/skills/modern-javascript-patterns/SKILL.md)
- [plugins/meigen-ai-design/.claude-plugin/plugin.json](plugins/meigen-ai-design/.claude-plugin/plugin.json)
- [plugins/meigen-ai-design/README.md](plugins/meigen-ai-design/README.md)
- [plugins/meigen-ai-design/agents/gallery-researcher.md](plugins/meigen-ai-design/agents/gallery-researcher.md)
- [plugins/meigen-ai-design/agents/image-generator.md](plugins/meigen-ai-design/agents/image-generator.md)
- [plugins/meigen-ai-design/agents/prompt-crafter.md](plugins/meigen-ai-design/agents/prompt-crafter.md)
- [plugins/meigen-ai-design/commands/find.md](plugins/meigen-ai-design/commands/find.md)
- [plugins/meigen-ai-design/commands/gen.md](plugins/meigen-ai-design/commands/gen.md)
- [plugins/security-scanning/.claude-plugin/plugin.json](plugins/security-scanning/.claude-plugin/plugin.json)
- [plugins/ui-design/.claude-plugin/plugin.json](plugins/ui-design/.claude-plugin/plugin.json)
- [plugins/ui-design/README.md](plugins/ui-design/README.md)
- [plugins/ui-design/agents/accessibility-expert.md](plugins/ui-design/agents/accessibility-expert.md)
- [plugins/ui-design/agents/design-system-architect.md](plugins/ui-design/agents/design-system-architect.md)
- [plugins/ui-design/agents/ui-designer.md](plugins/ui-design/agents/ui-designer.md)
- [plugins/ui-design/commands/accessibility-audit.md](plugins/ui-design/commands/accessibility-audit.md)
- [plugins/ui-design/commands/create-component.md](plugins/ui-design/commands/create-component.md)
- [plugins/ui-design/commands/design-review.md](plugins/ui-design/commands/design-review.md)
- [plugins/ui-design/commands/design-system-setup.md](plugins/ui-design/commands/design-system-setup.md)
- [plugins/ui-design/skills/mobile-ios-design/SKILL.md](plugins/ui-design/skills/mobile-ios-design/SKILL.md)
- [plugins/ui-design/skills/mobile-ios-design/references/ios-navigation.md](plugins/ui-design/skills/mobile-ios-design/references/ios-navigation.md)

</details>



This document documents the frontend (React/Next.js), mobile (iOS/Android/Flutter), multi-platform development, UI/UX design plugins, Tailwind design systems, and the MeiGen AI image generation plugin. These tools provide specialized agents, commands, and skills for building polished user interfaces across web and mobile platforms.

## Plugin Overview

The frontend and mobile ecosystem consists of several high-impact plugins that manage the lifecycle from visual inspiration to production code.

| Plugin | Category | Components | Primary Use Case |
|--------|----------|------------|------------------|
| **frontend-mobile-development** | Development | 2 agents, 1 command | React/React Native UI development [plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md:1-4]() |
| **multi-platform-apps** | Development | 5 agents, 1 command | Cross-platform web/iOS/Android/desktop apps |
| **meigen-ai-design** | Creative | 3 agents, 2 commands | AI image generation & prompt engineering [plugins/meigen-ai-design/README.md:61-75]() |
| **ui-design** | Design | 2 skills, 3 agents | iOS HIG and Tailwind v4 design systems [plugins/ui-design/.claude-plugin/plugin.json:1-11]() |

**Frontend & Design Plugin Architecture**
```mermaid
graph TB
    subgraph "Frontend & Mobile"
        FrontendMobile["frontend-mobile-development"]
        MultiPlatform["multi-platform-apps"]
        
        FrontendMobile --> FE_Dev["frontend-developer"]
        FrontendMobile --> Mob_Dev["mobile-developer"]
        
        MultiPlatform --> iOS_Dev["ios-developer"]
        MultiPlatform --> Flutter_Exp["flutter-expert"]
        MultiPlatform --> UX_Designer["ui-ux-designer"]
    end
    
    subgraph "Visual Design & AI"
        MeiGen["meigen-ai-design"]
        MeiGen --> PromptCrafter["prompt-crafter agent"]
        MeiGen --> GalleryRes["gallery-researcher agent"]
        MeiGen --> ImgGen["image-generator agent"]
        MeiGen --> GenCmd["/meigen-ai-design:gen command"]
        MeiGen --> FindCmd["/meigen-ai-design:find command"]
    end
    
    subgraph "Design Systems"
        UIDesign["ui-design / skills"]
        UIDesign --> TailwindV4["tailwind-design-system skill"]
        UIDesign --> iOS_HIG["mobile-ios-design skill"]
    end

    FE_Dev -.-> TailwindV4
    iOS_Dev -.-> iOS_HIG
    UX_Designer -.-> MeiGen
```
Sources: [plugins/meigen-ai-design/.claude-plugin/plugin.json:1-11](), [plugins/meigen-ai-design/README.md:61-75](), [plugins/ui-design/.claude-plugin/plugin.json:1-11](), [plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md:1-4]()

## Tailwind Design System (v4)

The `tailwind-design-system` skill focuses on the CSS-first configuration paradigm introduced in Tailwind CSS v4. It emphasizes OKLCH color spaces for better perception and semantic token hierarchies [plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md:31-65]().

### Key Implementation Patterns

| Feature | v3 Pattern (Legacy) | v4 Pattern (Current) |
|---------|---------------------|----------------------|
| Configuration | `tailwind.config.ts` | `@theme` block in CSS |
| Base Styles | `@tailwind base` | `@import "tailwindcss"` |
| Dark Mode | `darkMode: "class"` | `@custom-variant dark` |
| Animations | `theme.extend.keyframes` | CSS `@keyframes` in `@theme` |

**Tailwind v4 Code Entity Mapping**
```mermaid
graph TD
    subgraph "CSS Configuration Space"
        ThemeBlock["@theme { ... }"]
        SemanticToken["--color-primary"]
        RadiusToken["--radius-md"]
        AnimToken["--animate-fade-in"]
        CustomVar["@custom-variant dark"]
    end

    subgraph "React Component Space"
        CVA["class-variance-authority (cva)"]
        CN["cn() utility (clsx + tailwind-merge)"]
        ButtonComp["Button.tsx"]
        VariantProps["VariantProps<typeof variants>"]
    end

    ThemeBlock --> SemanticToken
    SemanticToken --> CVA
    CVA --> ButtonComp
    CN --> ButtonComp
    CustomVar --> ButtonComp
```

### Example Component: Button with CVA
The system promotes using `class-variance-authority` (CVA) to manage component states while leveraging v4 native CSS variables [plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md:185-218]().

```typescript
// Example from plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md
const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors',
  {
    variants: {
      variant: {
        default: 'bg-primary text-primary-foreground hover:bg-primary/90',
        destructive: 'bg-destructive text-destructive-foreground hover:bg-destructive/90',
      },
      size: {
        default: 'h-10 px-4 py-2',
        sm: 'h-9 px-3',
      },
    },
    defaultVariants: { variant: 'default', size: 'default' },
  }
)
```
Sources: [plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md:21-30, 185-218]()

## iOS Mobile Design (SwiftUI)

The `mobile-ios-design` skill implements Apple's Human Interface Guidelines (HIG) using modern SwiftUI patterns (iOS 16-18+) [plugins/ui-design/skills/mobile-ios-design/SKILL.md:6-19]().

### Navigation Patterns

| Component | Usage | Code Entity |
|-----------|-------|-------------|
| **Stack Navigation** | Linear flows | `NavigationStack` [plugins/ui-design/skills/mobile-ios-design/references/ios-navigation.md:3-21]() |
| **Multi-column** | iPad/Large screens | `NavigationSplitView` [plugins/ui-design/skills/mobile-ios-design/references/ios-navigation.md:105-137]() |
| **Tabbed** | Root navigation | `TabView` (iOS 18 style) [plugins/ui-design/skills/mobile-ios-design/SKILL.md:109-129]() |
| **Modals** | Contextual tasks | `.sheet` / `.fullScreenCover` [plugins/ui-design/skills/mobile-ios-design/references/ios-navigation.md:186-222]() |

**iOS Navigation Flow**
```mermaid
graph LR
    subgraph "Navigation Entities"
        NavStack["NavigationStack(path: $path)"]
        NavDest["navigationDestination(for: Destination.self)"]
        NavPath["NavigationPath()"]
        SceneStorage["@SceneStorage('navPath')"]
    end

    NavStack --> NavPath
    NavPath --> NavDest
    NavPath -.-> SceneStorage
```
Sources: [plugins/ui-design/skills/mobile-ios-design/SKILL.md:83-130](), [plugins/ui-design/skills/mobile-ios-design/references/ios-navigation.md:23-65, 105-137]()

## MeiGen AI Image Generation

The `meigen-ai-design` plugin provides a complete creative workflow for generating assets. It utilizes a three-agent topology to separate concerns: research, prompt engineering, and execution [plugins/meigen-ai-design/README.md:61-68]().

### Agent Roles & Workflow

1.  **gallery-researcher**: Searches a database of 1300+ curated images to find reusable prompt patterns using `mcp__meigen__search_gallery` [plugins/meigen-ai-design/agents/gallery-researcher.md:1-24]().
2.  **prompt-crafter**: Writes detailed (50-150 words) prompts for parallel generation or A/B variations [plugins/meigen-ai-design/agents/prompt-crafter.md:1-20]().
3.  **image-generator**: The execution agent that calls `mcp__meigen__generate_image`. It is spawned in parallel for batch tasks to keep the main conversation context clean [plugins/meigen-ai-design/agents/image-generator.md:1-22]().

**Image Generation Data Flow**
```mermaid
graph TD
    subgraph "User Interaction"
        FindCmd["/meigen-ai-design:find"]
        GenCmd["/meigen-ai-design:gen"]
    end

    subgraph "Orchestration Agents"
        Researcher["gallery-researcher"]
        Crafter["prompt-crafter"]
    end

    subgraph "Execution Layer"
        Executor["image-generator (Parallel Spawns)"]
        MCPServer["MeiGen MCP Server"]
    end

    FindCmd --> Researcher
    Researcher --> Crafter
    GenCmd --> Executor
    Crafter --> Executor
    Executor --> MCPServer
```

### Provider Configuration
Generation requires configuring a provider (MeiGen Cloud, ComfyUI, or OpenAI-compatible) via environment variables like `MEIGEN_API_TOKEN` or `COMFYUI_URL` [plugins/meigen-ai-design/README.md:24-58]().

Sources: [plugins/meigen-ai-design/README.md:24-75](), [plugins/meigen-ai-design/agents/gallery-researcher.md:1-24](), [plugins/meigen-ai-design/agents/prompt-crafter.md:1-20](), [plugins/meigen-ai-design/agents/image-generator.md:1-22]()

## Multi-Platform Orchestration

The system manages features across Web, iOS, and Android by leveraging specialized agents and an "API-First" approach, often starting with OpenAPI specification generation before implementation [plugins/documentation-generation/skills/openapi-spec-generation/SKILL.md:38-45]().

### Implementation Stack

| Platform | Technology | Primary Agent |
|----------|------------|---------------|
| **Web** | React / Next.js | `frontend-developer` |
| **iOS** | SwiftUI | `ios-developer` |
| **Cross-Platform** | Flutter / Dart | `flutter-expert` |
| **Design** | Design Tokens | `ui-ux-designer` |

**Multi-Platform Code Entity Mapping**
```mermaid
graph TB
    subgraph "API Contract"
        OAS["OpenAPI 3.1 Spec (YAML)"]
        Schema["components/schemas"]
    end

    subgraph "Platform Implementation"
        Web["React Functional Component"]
        iOS["SwiftUI.View"]
        Flutter["StatefulWidget"]
    end

    OAS --> Web
    OAS --> iOS
    OAS --> Flutter
```
Sources: [plugins/documentation-generation/skills/openapi-spec-generation/SKILL.md:21-36](), [plugins/ui-design/skills/mobile-ios-design/SKILL.md:35-81](), [plugins/javascript-typescript/skills/modern-javascript-patterns/SKILL.md:1-8]()

---

# Page: Developer Experience & Tooling

# Developer Experience & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/c4-architecture/commands/c4-architecture.md](plugins/c4-architecture/commands/c4-architecture.md)
- [plugins/codebase-cleanup/commands/deps-audit.md](plugins/codebase-cleanup/commands/deps-audit.md)
- [plugins/codebase-cleanup/commands/refactor-clean.md](plugins/codebase-cleanup/commands/refactor-clean.md)
- [plugins/codebase-cleanup/commands/tech-debt.md](plugins/codebase-cleanup/commands/tech-debt.md)
- [plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md](plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md)
- [plugins/developer-essentials/skills/code-review-excellence/SKILL.md](plugins/developer-essentials/skills/code-review-excellence/SKILL.md)
- [plugins/developer-essentials/skills/debugging-strategies/SKILL.md](plugins/developer-essentials/skills/debugging-strategies/SKILL.md)
- [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md](plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md)
- [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md](plugins/developer-essentials/skills/error-handling-patterns/SKILL.md)
- [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md](plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md)
- [plugins/developer-essentials/skills/monorepo-management/SKILL.md](plugins/developer-essentials/skills/monorepo-management/SKILL.md)
- [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md](plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md)
- [plugins/error-debugging/commands/error-trace.md](plugins/error-debugging/commands/error-trace.md)
- [plugins/error-diagnostics/commands/error-analysis.md](plugins/error-diagnostics/commands/error-analysis.md)
- [plugins/error-diagnostics/commands/error-trace.md](plugins/error-diagnostics/commands/error-trace.md)
- [plugins/error-diagnostics/commands/smart-debug.md](plugins/error-diagnostics/commands/smart-debug.md)
- [plugins/framework-migration/commands/code-migrate.md](plugins/framework-migration/commands/code-migrate.md)
- [plugins/framework-migration/commands/deps-upgrade.md](plugins/framework-migration/commands/deps-upgrade.md)
- [plugins/framework-migration/skills/dependency-upgrade/SKILL.md](plugins/framework-migration/skills/dependency-upgrade/SKILL.md)
- [plugins/framework-migration/skills/react-modernization/SKILL.md](plugins/framework-migration/skills/react-modernization/SKILL.md)

</details>



## Purpose and Scope

This page covers plugins, agents, skills, and commands that enhance developer productivity, code quality, and team collaboration. Topics include:

- **Monorepo Management**: Turborepo, Nx, and pnpm workspace configuration and optimization.
- **Git Workflows**: Advanced Git operations (rebase, bisect, worktrees), PR automation, and history management.
- **Debugging & Error Tracing**: Systematic debugging strategies, profiling, and automated error analysis scripts.
- **Error Handling**: Resilience patterns, Result types, retry logic with exponential backoff, and circuit breakers.
- **Dependency Management**: Security auditing, vulnerability scanning, and incremental upgrade strategies.
- **Testing Infrastructure**: E2E testing patterns using Playwright and Cypress with Page Object Models.
- **Code Quality**: SQL optimization (EXPLAIN analysis), code review excellence, and technical debt remediation.

For information about specific language development (Python, JavaScript, etc.), see [Backend Development Plugins](). For infrastructure automation and CI/CD pipelines, see [Infrastructure & Cloud Operations]().

**Sources**: [README.md:1-337](), [.claude-plugin/marketplace.json:1-1200]()

## Developer Experience Plugin Ecosystem

The developer experience category comprises specialized plugins providing agents, skills, and automation commands for improving team productivity.

### DX Plugin Architecture

```mermaid
graph TB
    subgraph "Git & Collaboration"
        GitPR["git-pr-workflows<br/>Plugin"]
        GitPR_Agents["code-reviewer"]
        GitPR_Commands["/pr-enhance<br/>/onboard<br/>/git-workflow"]
        GitPR_Skills["git-advanced-workflows<br/>skill"]
        
        GitPR --> GitPR_Agents
        GitPR --> GitPR_Commands
        GitPR --> GitPR_Skills
    end
    
    subgraph "Debugging & Troubleshooting"
        Debug["debugging-toolkit<br/>error-debugging<br/>error-diagnostics<br/>plugins"]
        Debug_Agents["debugger<br/>dx-optimizer<br/>error-detective"]
        Debug_Commands["/smart-debug<br/>/error-analysis<br/>/error-trace"]
        Debug_Skills["debugging-strategies<br/>skill"]
        
        Debug --> Debug_Agents
        Debug --> Debug_Commands
        Debug --> Debug_Skills
    end
    
    subgraph "Monorepo & Lifecycle"
        Mono["developer-essentials<br/>framework-migration<br/>plugins"]
        Mono_Skills["monorepo-management<br/>dependency-upgrade<br/>react-modernization"]
        Mono_Commands["/deps-upgrade<br/>/code-migrate"]
        
        Mono --> Mono_Skills
        Mono --> Mono_Commands
    end
    
    subgraph "Code Quality & Debt"
        Quality["code-refactoring<br/>codebase-cleanup<br/>plugins"]
        Quality_Agents["legacy-modernizer<br/>dx-optimizer"]
        Quality_Commands["/refactor-clean<br/>/tech-debt<br/>/deps-audit"]
        
        Quality --> Quality_Agents
        Quality --> Quality_Commands
    end
    
    User["Developer"] -->|"/plugin install"| GitPR
    User -->|"/plugin install"| Debug
    User -->|"/plugin install"| Mono
    User -->|"/plugin install"| Quality
```

**Key Plugins**:

| Plugin | Agents | Commands | Skills | Purpose |
|--------|--------|----------|--------|---------|
| `git-pr-workflows` | `code-reviewer` | `/pr-enhance`, `/git-workflow` | `git-advanced-workflows` | Git automation, PR enhancement |
| `error-diagnostics` | `debugger` | `/smart-debug`, `/error-analysis`, `/error-trace` | - | Root cause analysis, trace parsing |
| `codebase-cleanup` | - | `/refactor-clean`, `/tech-debt`, `/deps-audit` | - | Debt analysis, cleanup, security audit |
| `framework-migration`| - | `/deps-upgrade`, `/code-migrate` | `dependency-upgrade` | Incremental upgrades, codemods |
| `developer-essentials`| - | - | 6 skills | Monorepo, testing, SQL, code review |

**Sources**: [.claude-plugin/marketplace.json:43-415](), [README.md:236-260](), [plugins/error-diagnostics/commands/smart-debug.md:1-5]()

## Monorepo Management with Turborepo and Nx

The `monorepo-management` skill provides comprehensive patterns for building scalable monorepo architectures using Turborepo, Nx, and pnpm workspaces.

### Monorepo Architecture Pattern

```mermaid
graph TB
    subgraph "Repository Root"
        Root["repository/<br/>package.json<br/>pnpm-workspace.yaml<br/>turbo.json"]
        
        subgraph "apps/"
            WebApp["apps/web/<br/>Next.js app"]
            DocsApp["apps/docs/<br/>Documentation site"]
        end
        
        subgraph "packages/"
            UIPackage["packages/ui/<br/>@repo/ui<br/>Shared components"]
            UtilsPackage["packages/utils/<br/>@repo/utils<br/>Shared utilities"]
            TypesPackage["packages/types/<br/>@repo/types<br/>Shared types"]
            ConfigPackage["packages/config/<br/>@repo/config<br/>ESLint, TS configs"]
        end
        
        Root --> WebApp
        Root --> DocsApp
        Root --> UIPackage
        Root --> UtilsPackage
        Root --> TypesPackage
        Root --> ConfigPackage
        
        WebApp -.->|imports| UIPackage
        WebApp -.->|imports| UtilsPackage
        WebApp -.->|imports| TypesPackage
        DocsApp -.->|imports| UIPackage
    end
    
    subgraph "Build System - turbo.json"
        Pipeline["pipeline:<br/>build: dependsOn ^build<br/>test: dependsOn build<br/>lint: outputs []"]
        Cache["Turborepo Cache<br/>Local + Remote<br/>Vercel Remote Cache"]
        
        Pipeline --> Cache
    end
    
    subgraph "Package Manager - pnpm"
        Workspace["pnpm-workspace.yaml<br/>packages:<br/>- apps/*<br/>- packages/*"]
        Lockfile["pnpm-lock.yaml<br/>Deterministic deps"]
        
        Workspace --> Lockfile
    end
    
    Root --> Pipeline
    Root --> Workspace
```

**Configuration Files**:

- **turbo.json**: Pipeline configuration defining task dependencies and outputs [plugins/developer-essentials/skills/monorepo-management/SKILL.md:78-105]().
- **pnpm-workspace.yaml**: Workspace definition for package discovery [plugins/developer-essentials/skills/monorepo-management/SKILL.md:172-177]().
- **package.json (root)**: Scripts and workspace setup [plugins/developer-essentials/skills/monorepo-management/SKILL.md:108-128]().

**Sources**: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:78-177]()

## Debugging and Error Tracing

The `error-diagnostics` and `error-debugging` plugins provide systematic approaches to identifying and fixing bugs using AI-powered analysis.

### Error Tracking Analysis

The `ErrorTrackingAnalyzer` class analyzes codebase error handling and logging patterns [plugins/error-diagnostics/commands/error-trace.md:25-107]().

```python
class ErrorTrackingAnalyzer:
    def analyze_codebase(self, project_path):
        """Analyze error handling patterns in codebase"""
        analysis = {
            'error_handling': self._analyze_error_handling(project_path),
            'logging_usage': self._analyze_logging(project_path),
            'monitoring_setup': self._check_monitoring_setup(project_path),
            'error_patterns': self._identify_error_patterns(project_path)
        }
        return analysis
```

**Key Analysis Metrics**:
- `try_catch_blocks`: Count of exception handling blocks [plugins/error-diagnostics/commands/error-trace.md:51]().
- `unhandled_promises`: JavaScript specific promise rejection detection [plugins/error-diagnostics/commands/error-trace.md:65]().
- `generic_catches`: Detection of empty or overly broad catch blocks [plugins/error-diagnostics/commands/error-trace.md:53]().

**Sources**: [plugins/error-diagnostics/commands/error-trace.md:25-107]()

### Smart Debugging Workflow

The `/smart-debug` command coordinates a multi-step process for root cause analysis [plugins/error-diagnostics/commands/smart-debug.md:20-145]():

1.  **Initial Triage**: Uses the `debugger` subagent for stack trace analysis and hypothesis generation [plugins/error-diagnostics/commands/smart-debug.md:24-32]().
2.  **Observability Data**: Gathers context from Sentry, DataDog, or ELK [plugins/error-diagnostics/commands/smart-debug.md:33-51]().
3.  **Hypothesis Testing**: Formulates falsification criteria and testing approaches [plugins/error-diagnostics/commands/smart-debug.md:52-70]().
4.  **Fix Implementation**: Generates code changes with risk assessment and rollback strategies [plugins/error-diagnostics/commands/smart-debug.md:113-122]().

**Sources**: [plugins/error-diagnostics/commands/smart-debug.md:20-145]()

## Dependency Management & Modernization

The system provides tools for auditing security and performing major version upgrades.

### Dependency Upgrade Strategy

The `DependencyAnalyzer` class assesses update opportunities across NPM and Python ecosystems [plugins/framework-migration/commands/deps-upgrade.md:31-91](). It categorizes updates by Semantic Versioning (Major/Minor/Patch) [plugins/framework-migration/commands/deps-upgrade.md:93-109]().

**Staged Upgrade Workflow** [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:97-140]():
- **Phase 1 (Planning)**: Identify current versions and check CHANGELOGs.
- **Phase 2 (Incremental)**: Update one major version at a time (e.g., React 16 → 17 → 18) [plugins/framework-migration/skills/react-modernization/SKILL.md:22-40]().
- **Phase 3 (Validation)**: Run unit, integration, and visual regression tests [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:212-267]().

**Sources**: [plugins/framework-migration/commands/deps-upgrade.md:31-109](), [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:97-267]()

### Security Auditing

The `/deps-audit` command uses `VulnerabilityScanner` to check packages against CVE databases and NPM security advisories [plugins/codebase-cleanup/commands/deps-audit.md:156-210]().

**Sources**: [plugins/codebase-cleanup/commands/deps-audit.md:156-210]()

## Code Quality & Technical Debt

### Technical Debt Analysis

The `/tech-debt` command inventory identifies multiple debt categories [plugins/codebase-cleanup/commands/tech-debt.md:19-93]():
- **Code Debt**: Duplicated code, cyclomatic complexity > 10, "God classes" > 500 lines.
- **Architecture Debt**: Leaky abstractions, violated boundaries.
- **Testing Debt**: Coverage gaps, flaky tests.
- **Infrastructure Debt**: Manual deployment steps, missing monitoring.

**ROI Calculation**: Debt items are scored by their impact on development velocity (e.g., hours per bug fix) to prioritize remediation [plugins/codebase-cleanup/commands/tech-debt.md:95-130]().

**Sources**: [plugins/codebase-cleanup/commands/tech-debt.md:19-130]()

### Refactoring & Clean Code

The `/refactor-clean` command applies SOLID principles to legacy code [plugins/codebase-cleanup/commands/refactor-clean.md:91-237]():
- **SRP**: Decomposing multi-responsibility classes into focused services [plugins/codebase-cleanup/commands/refactor-clean.md:95-134]().
- **OCP**: Using Strategy patterns to make algorithms open for extension but closed for modification [plugins/codebase-cleanup/commands/refactor-clean.md:136-180]().
- **LSP**: Ensuring subclasses remain substitutable for their base classes [plugins/codebase-cleanup/commands/refactor-clean.md:182-235]().

**Sources**: [plugins/codebase-cleanup/commands/refactor-clean.md:91-237]()

## Testing & Automation

### Playwright Page Object Model (POM)

Page Object Model implementation encapsulates page-specific logic for E2E tests [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:96-153]().

```typescript
export class LoginPage {
  readonly emailInput: Locator;
  readonly loginButton: Locator;

  constructor(page: Page) {
    this.emailInput = page.getByLabel("Email");
    this.loginButton = page.getByRole("button", { name: "Login" });
  }

  async login(email: string, password: string) {
    await this.emailInput.fill(email);
    await this.loginButton.click();
  }
}
```

**Key Testing Patterns**:
- **Fixtures**: Automated setup of test state [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:155-210]().
- **Network Mocking**: Intercepting API calls via `page.route()` [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:245-293]().

**Sources**: [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:96-293]()

---

# Page: Documentation & C4 Architecture

# Documentation & C4 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/c4-architecture/agents/c4-code.md](plugins/c4-architecture/agents/c4-code.md)
- [plugins/c4-architecture/agents/c4-component.md](plugins/c4-architecture/agents/c4-component.md)
- [plugins/c4-architecture/agents/c4-container.md](plugins/c4-architecture/agents/c4-container.md)
- [plugins/c4-architecture/agents/c4-context.md](plugins/c4-architecture/agents/c4-context.md)
- [plugins/documentation-generation/skills/openapi-spec-generation/references/code-first-and-tooling.md](plugins/documentation-generation/skills/openapi-spec-generation/references/code-first-and-tooling.md)
- [plugins/documentation-standards/.claude-plugin/plugin.json](plugins/documentation-standards/.claude-plugin/plugin.json)
- [plugins/documentation-standards/skills/hads/SKILL.md](plugins/documentation-standards/skills/hads/SKILL.md)
- [plugins/frontend-mobile-development/skills/tailwind-design-system/references/advanced-patterns.md](plugins/frontend-mobile-development/skills/tailwind-design-system/references/advanced-patterns.md)
- [plugins/javascript-typescript/skills/javascript-testing-patterns/references/advanced-testing-patterns.md](plugins/javascript-typescript/skills/javascript-testing-patterns/references/advanced-testing-patterns.md)
- [plugins/javascript-typescript/skills/modern-javascript-patterns/references/advanced-patterns.md](plugins/javascript-typescript/skills/modern-javascript-patterns/references/advanced-patterns.md)
- [plugins/javascript-typescript/skills/nodejs-backend-patterns/references/advanced-patterns.md](plugins/javascript-typescript/skills/nodejs-backend-patterns/references/advanced-patterns.md)

</details>



## Purpose and Scope

This page documents the **C4 architecture documentation**, **technical documentation standards**, and **documentation generation** plugins in the repository. These plugins provide specialized agents and commands for creating comprehensive architecture documentation following the C4 model (Context, Container, Component, Code), along with API specifications and the Human-AI Document Standard (HADS).

The system includes:
- **c4-architecture**: Complete C4 model implementation with bottom-up code analysis workflow.
- **documentation-standards**: Implementation of HADS for token-efficient, AI-readable documentation.
- **documentation-generation**: OpenAPI specs, Mermaid diagrams, and API reference docs.

**Sources:** [plugins/documentation-standards/.claude-plugin/plugin.json:1-4](), [plugins/c4-architecture/agents/c4-code.md:9-15](), [plugins/c4-architecture/agents/c4-component.md:9-12]()

---

## Architecture: C4 Documentation Workflow

The `c4-architecture` plugin implements a four-phase bottom-up workflow: (1) analyze every subdirectory to create code-level docs, (2) synthesize code into logical components, (3) map components to deployment containers with API specs, and (4) create system context with personas and user journeys.

### C4 Workflow Diagram

The following diagram bridges "Natural Language Space" to "Code Entity Space" by showing how specific agents process code artifacts into C4 entities.

```mermaid
graph TB
    subgraph "Phase 1: Code Level - c4-code agent (Haiku)"
        RawCode["Source Files<br/>(e.g. .ts, .py, .cs)"]
        C4Code["c4-code agent"]
        CodeDocs["c4-code-*.md files<br/>(Granular Metadata)"]
    end
    
    subgraph "Phase 2: Component Level - c4-component agent (Sonnet)"
        C4Component["c4-component agent"]
        ComponentDocs["c4-component-*.md files<br/>(Logical Boundaries)"]
        ComponentIndex["c4-component.md<br/>(Master Index)"]
    end
    
    subgraph "Phase 3: Container Level - c4-container agent (Sonnet)"
        DeploymentConfigs["Dockerfiles, K8s manifests,<br/>Terraform configs"]
        C4Container["c4-container agent"]
        ContainerDocs["c4-container.md<br/>(Deployment architecture)"]
        APISpecs["OpenAPI 3.1 specs<br/>(Container APIs)"]
    end
    
    subgraph "Phase 4: Context Level - c4-context agent (Sonnet)"
        SystemDocs["README, Requirements,<br/>Test Files"]
        C4Context["c4-context agent"]
        ContextDocs["c4-context.md<br/>(System context)"]
    end
    
    RawCode --> C4Code
    C4Code --> CodeDocs
    
    CodeDocs --> C4Component
    C4Component --> ComponentDocs
    C4Component --> ComponentIndex
    
    ComponentDocs --> DeploymentConfigs
    DeploymentConfigs --> C4Container
    C4Container --> ContainerDocs
    C4Container --> APISpecs
    
    ContainerDocs --> SystemDocs
    SystemDocs --> C4Context
    C4Context --> ContextDocs
```

**Sources:** [plugins/c4-architecture/agents/c4-code.md:83-88](), [plugins/c4-architecture/agents/c4-component.md:79-84](), [plugins/c4-architecture/agents/c4-container.md:83-88](), [plugins/c4-architecture/agents/c4-context.md:89-94]()

---

## Technical Standard: HADS (Human-AI Document Standard)

The `documentation-standards` plugin introduces HADS, a semantic tagging convention for Markdown documentation that optimizes for both human readability and AI token consumption.

### HADS Block Types
HADS uses four distinct block types to categorize information, allowing AI models to skip non-essential context [plugins/documentation-standards/skills/hads/SKILL.md:31-39]():

| Tag | Format | Purpose | AI Behavior |
| :--- | :--- | :--- | :--- |
| **[SPEC]** | `**[SPEC]**` | Authoritative facts, tables, code. | Always read. |
| **[NOTE]** | `**[NOTE]**` | Human context, history, narrative. | May skip. |
| **[BUG]** | `**[BUG]**` | Verified failure + fix. | Always read. |
| **[?]** | `**[?]**` | Unverified/inferred hypothesis. | Treat with low confidence. |

### HADS Document Structure
Every valid HADS document must follow a strict structural order [plugins/documentation-standards/skills/hads/SKILL.md:50-77]():
1. **H1 Title**: The document subject.
2. **Version Declaration**: `**Version X.Y.Z**` within the first 20 lines.
3. **AI Manifest**: An `## AI READING INSTRUCTION` section appearing before any content.
4. **Content Sections**: Organized into H2 and H3 headers using HADS blocks.

**Sources:** [plugins/documentation-standards/skills/hads/SKILL.md:21-27](), [plugins/documentation-standards/skills/hads/SKILL.md:127-134](), [plugins/documentation-standards/.claude-plugin/plugin.json:4-4]()

---

## Agent Specializations & Model Assignments

The system uses a tiered model strategy to balance cost and reasoning depth.

| Agent | Model | Primary Responsibility | Key Functionality |
| :--- | :--- | :--- | :--- |
| `c4-code` | **Haiku** | Granular Analysis | Extracts function signatures and dependencies [plugins/c4-architecture/agents/c4-code.md:2-4](). |
| `c4-component` | **Sonnet** | Logical Synthesis | Defines component boundaries and interfaces [plugins/c4-architecture/agents/c4-component.md:2-4](). |
| `c4-container` | **Sonnet** | Deployment Mapping | Generates OpenAPI specs and maps to Docker/K8s [plugins/c4-architecture/agents/c4-container.md:2-4](). |
| `c4-context` | **Sonnet** | Strategic View | Maps personas and high-level system journeys [plugins/c4-architecture/agents/c4-context.md:2-4](). |

---

## Documentation Generation & API Specs

### OpenAPI Spec Generation
The system supports code-first generation of OpenAPI 3.1 specifications. Agents analyze route handlers and data models to produce standardized YAML/JSON outputs.

```mermaid
graph LR
    subgraph "Source Code Patterns"
        FastAPI["FastAPI/Pydantic Models"]
        TSOA["TypeScript/tsoa Decorators"]
        NodePatterns["Node.js Repository Patterns"]
    end

    subgraph "Generation Logic"
        OpenAPISkill["openapi-spec-generation skill"]
        SpecValidator["Spec Validation & Linting"]
    end

    subgraph "Documentation Output"
        SpecFile["openapi.yaml (v3.1.0)"]
    end

    FastAPI --> OpenAPISkill
    TSOA --> OpenAPISkill
    NodePatterns --> OpenAPISkill
    OpenAPISkill --> SpecValidator
    SpecValidator --> SpecFile
```

**Sources:** [plugins/documentation-generation/skills/openapi-spec-generation/references/code-first-and-tooling.md:5-28](), [plugins/documentation-generation/skills/openapi-spec-generation/references/code-first-and-tooling.md:195-215](), [plugins/javascript-typescript/skills/nodejs-backend-patterns/references/advanced-patterns.md:151-176]()

---

## Technical Detail: C4 Implementation

### Phase 1: Code-Level Metadata
The `c4-code` agent extracts the following elements for each directory [plugins/c4-architecture/agents/c4-code.md:115-131]():
- **Function Signatures**: Name, parameters with types, and return types.
- **Class/Module Metadata**: Descriptions, file locations, and method lists.
- **Dependency Mapping**: Internal code imports and external library references.

### Phase 2: Component Interfaces
The `c4-component` agent synthesizes code elements into logical units and documents their interfaces [plugins/c4-architecture/agents/c4-component.md:129-138]():
- **Protocols**: REST, GraphQL, gRPC, or Event-driven.
- **Operations**: Public method contracts and parameters.
- **Data Contracts**: Schemas and message formats.

### Phase 3: Container Deployment
The `c4-container` agent bridges logical components to physical deployment [plugins/c4-architecture/agents/c4-container.md:108-118]():
- **Container Types**: Web App, API, Database, or Message Queue.
- **Technologies**: Runtime environments (Node.js, Python) and data stores (PostgreSQL, Redis).
- **Infrastructure**: Deployment targets (Docker, Kubernetes).

**Sources:** [plugins/c4-architecture/agents/c4-code.md:21-36](), [plugins/c4-architecture/agents/c4-component.md:21-43](), [plugins/c4-architecture/agents/c4-container.md:21-44]()

---

# Page: Business Analytics, Data & Finance

# Business Analytics, Data & Finance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/conductor/agents/conductor-validator.md](plugins/conductor/agents/conductor-validator.md)
- [plugins/payment-processing/agents/payment-integration.md](plugins/payment-processing/agents/payment-integration.md)
- [plugins/payment-processing/skills/stripe-integration/SKILL.md](plugins/payment-processing/skills/stripe-integration/SKILL.md)
- [plugins/startup-business-analyst/.claude-plugin/plugin.json](plugins/startup-business-analyst/.claude-plugin/plugin.json)
- [plugins/startup-business-analyst/README.md](plugins/startup-business-analyst/README.md)
- [plugins/startup-business-analyst/agents/startup-analyst.md](plugins/startup-business-analyst/agents/startup-analyst.md)
- [plugins/startup-business-analyst/commands/business-case.md](plugins/startup-business-analyst/commands/business-case.md)
- [plugins/startup-business-analyst/commands/financial-projections.md](plugins/startup-business-analyst/commands/financial-projections.md)
- [plugins/startup-business-analyst/commands/market-opportunity.md](plugins/startup-business-analyst/commands/market-opportunity.md)
- [plugins/startup-business-analyst/skills/competitive-landscape/SKILL.md](plugins/startup-business-analyst/skills/competitive-landscape/SKILL.md)
- [plugins/startup-business-analyst/skills/market-sizing-analysis/SKILL.md](plugins/startup-business-analyst/skills/market-sizing-analysis/SKILL.md)
- [plugins/startup-business-analyst/skills/market-sizing-analysis/examples/saas-market-sizing.md](plugins/startup-business-analyst/skills/market-sizing-analysis/examples/saas-market-sizing.md)
- [plugins/startup-business-analyst/skills/startup-financial-modeling/SKILL.md](plugins/startup-business-analyst/skills/startup-financial-modeling/SKILL.md)
- [plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md](plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md)
- [plugins/startup-business-analyst/skills/team-composition-analysis/SKILL.md](plugins/startup-business-analyst/skills/team-composition-analysis/SKILL.md)

</details>



## Purpose and Scope

This document covers plugins and workflows for **data-driven product development**, **business analytics**, **startup analysis**, and **financial operations**. These capabilities enable teams to build features guided by statistical validation, perform market sizing (TAM/SAM/SOM), implement secure payment processing, and generate investor-ready financial models.

**Core Capabilities:**

- **Startup Analysis**: Comprehensive market sizing, competitive landscape mapping, and business case generation.
- **Financial Modeling**: 3-5 year projections with revenue cohorts, headcount planning, and scenario analysis (Conservative/Base/Optimistic).
- **Payment Processing**: PCI-compliant Stripe and PayPal integrations for checkouts and subscriptions.
- **Data-Driven Feature Development**: Build features with integrated A/B testing, feature flags, and statistical validation.
- **Data Engineering**: Design ETL pipelines, dbt transformations, and real-time data processing.

**Key Plugins:**
- `startup-business-analyst`: Market sizing, financial projections, and venture-scale metrics [plugins/startup-business-analyst/.claude-plugin/plugin.json:1-10]().
- `payment-processing`: Stripe/PayPal integration, webhooks, and billing logic [plugins/payment-processing/agents/payment-integration.md:1-5]().

**Sources:** [plugins/startup-business-analyst/README.md:1-28](), [plugins/payment-processing/agents/payment-integration.md:1-16](), [plugins/startup-business-analyst/.claude-plugin/plugin.json:1-10]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Business & Finance Ecosystem"
        SBA["startup-business-analyst<br/>Source: ./plugins/startup-business-analyst"]
        PP["payment-processing<br/>Source: ./plugins/payment-processing"]
    end
    
    subgraph "Startup Analyst Components"
        SBA_A["startup-analyst.md<br/>(Agent - Inherit)"]
        SBA_C1["market-opportunity.md<br/>(Command)"]
        SBA_C2["financial-projections.md<br/>(Command)"]
        SBA_C3["business-case.md<br/>(Command)"]
        SBA_S1["market-sizing-analysis<br/>(Skill)"]
        SBA_S2["startup-financial-modeling<br/>(Skill)"]
        SBA_S3["team-composition-analysis<br/>(Skill)"]
    end
    
    subgraph "Payment Components"
        PP_A["payment-integration.md<br/>(Agent - Sonnet)"]
        PP_S1["stripe-integration<br/>(Skill)"]
    end
    
    SBA --> SBA_A
    SBA --> SBA_C1
    SBA --> SBA_C2
    SBA --> SBA_C3
    SBA_C1 --> SBA_S1
    SBA_C2 --> SBA_S2
    SBA_C3 --> SBA_S3
    
    PP --> PP_A
    PP --> PP_S1
```

**Diagram: Business, Data & Finance Plugin Architecture**

The ecosystem bridges high-level strategic planning with low-level implementation. The `startup-business-analyst` provides the "Business Case" while `payment-processing` handles the "Revenue Collection" through specialized skills and agents.

**Sources:** [plugins/startup-business-analyst/commands/market-opportunity.md:1-20](), [plugins/payment-processing/agents/payment-integration.md:1-5](), [plugins/startup-business-analyst/commands/business-case.md:52-61]()

---

## Startup Business Analyst Plugin

### Overview

The `startup-business-analyst` plugin provides expert-level analysis for early-stage ventures, focusing on calculations and insights needed by founders and investors [plugins/startup-business-analyst/.claude-plugin/plugin.json:1-10]().

| Property | Value |
|----------|-------|
| **Plugin Name** | `startup-business-analyst` |
| **Agent** | `startup-analyst` (Inherit) |
| **Commands** | `market-opportunity`, `financial-projections`, `business-case` |
| **Version** | 1.0.5 |

**Sources:** [plugins/startup-business-analyst/.claude-plugin/plugin.json:1-10](), [plugins/startup-business-analyst/commands/market-opportunity.md:1-5]()

### Market Opportunity Analysis

The `/market-opportunity` command generates TAM/SAM/SOM calculations using both bottom-up and top-down methodologies [plugins/startup-business-analyst/commands/market-opportunity.md:7-10]().

**The Three-Tier Framework:**
1. **TAM (Total Addressable Market)**: Total revenue opportunity if achieving 100% market share [plugins/startup-business-analyst/skills/market-sizing-analysis/SKILL.md:19-24]().
2. **SAM (Serviceable Available Market)**: Portion of TAM targetable with current product/service and geographic constraints [plugins/startup-business-analyst/skills/market-sizing-analysis/SKILL.md:26-31]().
3. **SOM (Serviceable Obtainable Market)**: Realistic market share achievable in 3-5 years (typically 2-5% of SAM) [plugins/startup-business-analyst/skills/market-sizing-analysis/SKILL.md:33-38]().

**Sources:** [plugins/startup-business-analyst/skills/market-sizing-analysis/SKILL.md:17-39](), [plugins/startup-business-analyst/commands/market-opportunity.md:95-112]()

### Financial Projections Workflow

The `/financial-projections` command builds a 3-5 year model based on customer cohorts and departmental ratios [plugins/startup-business-analyst/commands/financial-projections.md:7-21]().

```mermaid
graph TD
    subgraph "Revenue Engine [startup-financial-modeling]"
        C["New Customers"] --> Cohort["Cohort Analysis"]
        Retention["Retention/Churn"] --> Cohort
        ARPU["ARPU/Pricing"] --> Cohort
        Cohort --> MRR["Monthly Recurring Revenue"]
    end
    
    subgraph "Cost Structure"
        COGS["COGS (Hosting/Payments)"]
        SM["S&M (Sales/Marketing)"]
        RD["R&D (Engineering)"]
        GA["G&A (Admin)"]
    end
    
    subgraph "Output Metrics [startup-metrics-framework]"
        MRR --> Cash["Cash Flow & Runway"]
        COGS & SM & RD & GA --> Cash
        Cash --> KPIs["LTV:CAC, Burn Multiple,<br/>Rule of 40"]
    end
```

**Key Financial Benchmarks (Early-Stage SaaS):**
- **Gross Margin**: Target 75-85% [plugins/startup-business-analyst/commands/financial-projections.md:107]().
- **Departmental Ratios**: Engineering (40-50%), S&M (25-35%), G&A (10-15%) [plugins/startup-business-analyst/commands/financial-projections.md:152-155]().
- **Efficiency**: Burn Multiple < 2.0 (target < 1.0 for exceptional efficiency), Magic Number > 0.5 [plugins/startup-business-analyst/commands/financial-projections.md:192-193](), [plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md:116-119]().

**Sources:** [plugins/startup-business-analyst/commands/financial-projections.md:94-201](), [plugins/startup-business-analyst/skills/startup-financial-modeling/SKILL.md:94-100](), [plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md:116-119]()

---

## Payment Processing Plugin

### Overview

The `payment-processing` plugin handles the integration of Stripe and PayPal, emphasizing PCI compliance and webhook security [plugins/payment-processing/agents/payment-integration.md:1-5]().

| Property | Value |
|----------|-------|
| **Plugin Name** | `payment-processing` |
| **Agent** | `payment-integration` (Sonnet) |
| **Skill** | `stripe-integration` |

**Sources:** [plugins/payment-processing/agents/payment-integration.md:1-5]()

### Stripe Integration Patterns

The `stripe-integration` skill provides three primary implementation patterns:

| Pattern | Use Case | Implementation Detail |
|---------|----------|-----------------------|
| **Hosted Checkout** | Standard e-commerce | `stripe.checkout.Session.create` with `mode='payment'` [plugins/payment-processing/skills/stripe-integration/SKILL.md:106-137]() |
| **Subscriptions** | SaaS billing | `stripe.checkout.Session.create` with `mode='subscription'` [plugins/payment-processing/skills/stripe-integration/SKILL.md:81-102]() |
| **Custom Elements** | Bespoke UI | `ui_mode='custom'` with `stripe.initCheckout` on frontend [plugins/payment-processing/skills/stripe-integration/SKILL.md:142-158]() |

**Critical Webhook Security:**
- **Signature Verification**: ALWAYS verify webhook signatures using official SDK libraries. Never process unverified webhooks [plugins/payment-processing/agents/payment-integration.md:30]().
- **Idempotency**: Store event IDs in the database and check before processing to prevent duplicate handling [plugins/payment-processing/agents/payment-integration.md:32]().
- **Quick Response**: Return `2xx` status within 200ms, BEFORE expensive operations (database writes, external APIs) [plugins/payment-processing/agents/payment-integration.md:33]().

**Sources:** [plugins/payment-processing/skills/stripe-integration/SKILL.md:24-158](), [plugins/payment-processing/agents/payment-integration.md:28-35]()

---

## Business Metrics Framework

The system tracks specific metrics based on the business model through the `startup-metrics-framework` skill.

| Model | Primary Metrics | Success Benchmarks |
|-------|-----------------|--------------------|
| **SaaS** | ARR, NDR (Net Dollar Retention), Magic Number | NDR > 120%, Magic Number > 0.75 [plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md:161-187]() |
| **Marketplace** | GMV (Gross Merchandise Value), Take Rate, Liquidity | Fill Rate > 80%, Repeat Rate > 60% [plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md:234-263]() |
| **Consumer** | DAU/MAU, K-Factor (Virality), Day 30 Retention | DAU/MAU > 50%, Day 30 Retention > 40% [plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md:295-313]() |

**Sources:** [plugins/startup-business-analyst/skills/startup-metrics-framework/SKILL.md:153-316]()

---

## Validation & Project Integrity

The `conductor-validator` agent ensures that business requirements (specs) are correctly mapped to technical implementation (plans).

**Validation Checklist:**
- **Track Registry**: Ensures `tracks.md` matches directories in `conductor/tracks/` [plugins/conductor/agents/conductor-validator.md:79]().
- **File Integrity**: Verifies `spec.md`, `plan.md`, and `metadata.json` exist for every business feature [plugins/conductor/agents/conductor-validator.md:80-83]().
- **Status Sync**: Validates that `[~]` (in progress) markers in `tracks.md` match the actual state in `plan.md` [plugins/conductor/agents/conductor-validator.md:87-90]().

**Sources:** [plugins/conductor/agents/conductor-validator.md:1-117]()

---

# Page: SEO, Content Marketing & Business Operations

# SEO, Content Marketing & Business Operations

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



The `claude-code-workflows` repository extends the utility of Claude Code beyond traditional software engineering into the domains of digital marketing, search engine optimization (SEO), and business administration. By providing specialized agents and skills, the system allows developers and business owners to automate technical SEO audits, content strategy generation, and compliance monitoring within their development environment.

## Domain Overview

Business-oriented plugins in this ecosystem are designed to bridge the gap between "Natural Language Space" (marketing copy, business requirements) and "Code Entity Space" (HTML metadata, JSON-LD schemas, legal compliance docs). These plugins utilize a **Tier 4 (Haiku 4.5)** model strategy for fast, cost-effective operations like SEO analysis and simple task automation [CLAUDE.md:83-88]().

### Key Plugin Categories
*   **SEO & Marketing**: Technical SEO analysis, keyword research, and content marketing automation.
*   **Business Operations**: Customer automation, sales workflows, and project management.
*   **Legal & HR**: Compliance monitoring, document generation, and HR policy automation.

---

## Technical SEO & Content Marketing

The system provides agents capable of performing deep technical audits and generating marketing collateral that adheres to structured data standards.

### Data Flow: SEO Analysis to Implementation

The following diagram illustrates how the system processes a URL or codebase to produce SEO-optimized entities.

**SEO Optimization Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request: 'Optimize for keywords'"]
        Strategy["Content Strategy & Keywords"]
    end

    subgraph "Orchestration & Reasoning"
        SEOAgent["seo-expert (Haiku 4.5)"]
        ContentAgent["content-marketer (Sonnet 4.6)"]
    end

    subgraph "Code Entity Space"
        HTML["index.html (Meta Tags)"]
        JSONLD["schema.json (JSON-LD)"]
        Sitemap["sitemap.xml"]
        Robots["robots.txt"]
    end

    User --> SEOAgent
    SEOAgent --> Strategy
    Strategy --> ContentAgent
    ContentAgent --> HTML
    ContentAgent --> JSONLD
    SEOAgent --> Sitemap
    SEOAgent --> Robots
```
**Sources:** [README.md:15-16](), [docs/agents.md:69-71](), [CLAUDE.md:83-88]()

### Specialized SEO Agents
| Agent | Model | Primary Role |
| :--- | :--- | :--- |
| `seo-expert` | Haiku | Technical audits, sitemap generation, and robots.txt configuration. |
| `content-marketer` | Sonnet | Blog post drafting, social media copy, and brand voice alignment. |
| `copywriter-pro` | Sonnet | Conversion-optimized landing page copy and A/B test variations. |

**Sources:** [README.md:15-16](), [docs/agents.md:69-71]()

---

## Business Operations & Automation

Business operations plugins automate the "connective tissue" of a startup or enterprise, handling tasks from CRM integration to legal compliance.

### Implementation Architecture: Business Logic

The system uses specialized skills with **Progressive Disclosure** to handle sensitive business logic without bloating the context window [docs/architecture.md:169-175]().

**Business Logic Entity Mapping**
```mermaid
graph LR
    subgraph "Business Logic Agents"
        OpsAgent["ops-manager"]
        LegalAgent["legal-compliance-bot"]
    end

    subgraph "Skills (Progressive Disclosure)"
        Skill_A["auth-implementation-patterns"]
        Skill_B["compliance-check"]
    end

    subgraph "File System / Code Entities"
        Policy["POLICIES.md"]
        Terms["TERMS_OF_SERVICE.html"]
        Config["auth_config.json"]
    end

    OpsAgent --> Skill_A
    LegalAgent --> Skill_B
    Skill_A --> Config
    Skill_B --> Policy
    Skill_B --> Terms
```
**Sources:** [docs/agent-skills.md:60-61](), [docs/usage.md:95-96](), [docs/architecture.md:169-175]()

### Key Commands for Business Operations
Users can invoke specific business workflows using namespaced slash commands:

*   `/security-compliance:compliance-check`: Scans the codebase for SOC2, HIPAA, or GDPR violations [docs/usage.md:95]().
*   `/code-documentation:code-explain`: Translates complex logic into plain-English business requirements for non-technical stakeholders [docs/usage.md:120]().
*   `/git-pr-workflows:pr-enhance`: Automates the generation of release notes and stakeholder-friendly PR summaries [docs/usage.md:148]().

---

## Performance & Optimization

Because business operations often involve high-volume, low-complexity tasks (e.g., generating 50 meta descriptions), the system defaults these agents to **Tier 4 (Haiku)**. This ensures:
1.  **Token Efficiency**: Minimal overhead for repetitive text generation [README.md:32-38]().
2.  **Latency**: Faster response times for operational commands [CLAUDE.md:88]().
3.  **Cost Scaling**: Significant reduction in API costs for non-coding tasks [docs/architecture.md:200-207]().

### Anti-Pattern Detection
The **PluginEval** framework monitors these plugins for business-specific anti-patterns such as `OVER_CONSTRAINED` (too many rigid legal requirements in a prompt) or `BLOATED_SKILL` (trying to handle too many business domains in one package) [docs/plugin-eval.md:132-134]().

**Sources:** [CLAUDE.md:83-88](), [docs/plugin-eval.md:132-134](), [README.md:32-38]()

---

# Page: Specialized Languages & Platforms

# Specialized Languages & Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/arm-cortex-microcontrollers/agents/arm-cortex-expert.md](plugins/arm-cortex-microcontrollers/agents/arm-cortex-expert.md)
- [plugins/game-development/skills/godot-gdscript-patterns/SKILL.md](plugins/game-development/skills/godot-gdscript-patterns/SKILL.md)
- [plugins/javascript-typescript/.claude-plugin/plugin.json](plugins/javascript-typescript/.claude-plugin/plugin.json)
- [plugins/julia-development/agents/julia-pro.md](plugins/julia-development/agents/julia-pro.md)
- [plugins/python-development/.claude-plugin/plugin.json](plugins/python-development/.claude-plugin/plugin.json)
- [plugins/shell-scripting/agents/bash-pro.md](plugins/shell-scripting/agents/bash-pro.md)
- [plugins/shell-scripting/agents/posix-shell-pro.md](plugins/shell-scripting/agents/posix-shell-pro.md)
- [plugins/shell-scripting/skills/bash-defensive-patterns/SKILL.md](plugins/shell-scripting/skills/bash-defensive-patterns/SKILL.md)
- [plugins/shell-scripting/skills/bats-testing-patterns/SKILL.md](plugins/shell-scripting/skills/bats-testing-patterns/SKILL.md)
- [plugins/shell-scripting/skills/shellcheck-configuration/SKILL.md](plugins/shell-scripting/skills/shellcheck-configuration/SKILL.md)

</details>



This page details the specialized language and platform support within the plugin marketplace. The architecture leverages domain-specific agents and skills to provide deep technical expertise across systems programming, functional paradigms, embedded systems, game development, and modern package management.

## 1. Python Ecosystem & Modern Tooling

The system provides extensive support for Python, moving beyond simple script generation to full lifecycle management, including modern packaging with `uv`, performance profiling, and advanced testing.

### Implementation: Python Testing & Packaging
Python support is centered around the `python-testing-patterns` and `python-packaging` skills. These provide structured templates for `pytest` and `pyproject.toml` configurations.

*   **Testing Patterns**: Implements the **AAA (Arrange, Act, Assert)** pattern [plugins/python-development/skills/python-testing-patterns/SKILL.md:32-37](). It includes specialized support for async testing using `@pytest.mark.asyncio` [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:18-24]() and property-based testing with `hypothesis` [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:211-215]().
*   **Modern Packaging**: Leverages the `uv` package manager for high-performance dependency resolution [plugins/python-development/skills/uv-package-manager/references/advanced-patterns.md:195-199](). It supports PEP 621 metadata in `pyproject.toml` [plugins/python-development/skills/python-packaging/SKILL.md:31-36]().

### Python Performance Architecture
The `python-performance-optimization` skill targets CPU-bound and I/O-bound bottlenecks through vectorization and concurrency.

| Technique | Implementation | Target Bottleneck |
| :--- | :--- | :--- |
| **Vectorization** | `numpy` element-wise operations | Numerical loops [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:7-11]() |
| **Memoization** | `functools.lru_cache` | Recursive algorithms [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:51-54]() |
| **Memory Opt** | `__slots__` | Large object collections [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:83-85]() |
| **Concurrency** | `multiprocessing.Pool` | CPU-intensive tasks [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:119-122]() |

**Sources**: [plugins/python-development/skills/python-testing-patterns/SKILL.md:1-130](), [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md:1-151](), [plugins/python-development/skills/uv-package-manager/references/advanced-patterns.md:1-229](), [plugins/python-development/.claude-plugin/plugin.json:1-11]()

---

## 2. JavaScript & TypeScript Platforms

JavaScript and TypeScript support covers the full stack, from Node.js backend patterns to frontend design systems, managed via the `javascript-typescript` plugin [plugins/javascript-typescript/.claude-plugin/plugin.json:1-11]().

### Backend & Database Integration
The `nodejs-backend-patterns` skill implements a robust Dependency Injection (DI) container for managing service lifecycles [plugins/javascript-typescript/skills/nodejs-backend-patterns/references/advanced-patterns.md:5-17]().

**Data Flow: Transactional Order Processing**
The following diagram illustrates the transaction pattern used in the `OrderService` to ensure data integrity across PostgreSQL operations.

**Diagram: OrderService Transaction Flow**
```mermaid
sequenceDiagram
    participant C as "OrderController"
    participant S as "OrderService"
    participant DB as "pg.Pool"
    participant Client as "pg.PoolClient"

    C->>S: "createOrder(userId, items)"
    S->>DB: "connect()"
    DB-->>S: "Client"
    S->>Client: "query('BEGIN')"
    S->>Client: "query('INSERT INTO orders...')"
    loop "Each Item"
        S->>Client: "query('INSERT INTO order_items...')"
        S->>Client: "query('UPDATE products SET stock...')"
    end
    alt "Success"
        S->>Client: "query('COMMIT')"
    end
    alt "Error"
        S->>Client: "query('ROLLBACK')"
    end
    S->>Client: "release()"
```
**Sources**: [plugins/javascript-typescript/skills/nodejs-backend-patterns/references/advanced-patterns.md:182-225]()

### Frontend & UI Design Systems
The system integrates `tailwind-design-system` for UI development, utilizing Tailwind CSS v4 features like native CSS animations via `@starting-style` [plugins/frontend-mobile-development/skills/tailwind-design-system/references/advanced-patterns.md:5-12]() and the `@utility` directive for custom CSS [plugins/frontend-mobile-development/skills/tailwind-design-system/references/advanced-patterns.md:209-213]().

---

## 3. Specialized Platforms: Game Dev & Embedded

The repository includes deep-domain plugins for non-web platforms, specifically targeting Godot (GDScript) and ARM Cortex microcontrollers.

### Godot Game Development
The `godot-gdscript-patterns` skill focuses on the Scene-Node architecture and Signal-based communication [plugins/game-development/skills/godot-gdscript-patterns/SKILL.md:21-29]().

**Core Pattern: State Machine**
Implementation involves a `StateMachine` node that manages children of type `State`, handling transitions and process-mode switching [plugins/game-development/skills/godot-gdscript-patterns/SKILL.md:79-131]().

**Diagram: GDScript State Machine Architecture**
```mermaid
classDiagram
    class StateMachine {
        +initial_state: State
        +current_state: State
        +states: Dictionary
        +transition_to(state_name, msg)
    }
    class State {
        +state_machine: StateMachine
        +enter(msg)
        +exit()
        +physics_update(delta)
    }
    class PlayerIdle {
        +player: Player
    }
    StateMachine *-- State : "contains"
    State <|-- PlayerIdle : "implements"
    PlayerIdle ..> StateMachine : "calls transition_to"
```
**Sources**: [plugins/game-development/skills/godot-gdscript-patterns/SKILL.md:79-177]()

### Embedded Systems (ARM Cortex)
The `arm-cortex-expert` agent specializes in low-level firmware development for platforms like Teensy 4.x and STM32 [plugins/arm-cortex-microcontrollers/agents/arm-cortex-expert.md:27-32]().

**Safety-Critical Constraints**:
*   **Memory Barriers**: Mandatory use of `__DMB()` and `__DSB()` to handle weakly-ordered memory on Cortex-M7 [plugins/arm-cortex-microcontrollers/agents/arm-cortex-expert.md:65-83]().
*   **Cache Coherency**: DMA buffers must be **32-byte aligned** to match the M7 cache line size [plugins/arm-cortex-microcontrollers/agents/arm-cortex-expert.md:88-93]().
*   **Rust Safety**: Prohibits `static mut` in favor of `AtomicBool` or `Mutex<RefCell<Option<T>>>` within critical sections [plugins/arm-cortex-microcontrollers/agents/arm-cortex-expert.md:137-145]().

**Sources**: [plugins/arm-cortex-microcontrollers/agents/arm-cortex-expert.md:1-161]()

---

## 4. Scientific Computing: Julia

The `julia-pro` agent masters Julia 1.10+ for high-performance numerical applications [plugins/julia-development/agents/julia-pro.md:1-11]().

**Capabilities & Patterns**:
*   **Multiple Dispatch**: Expert design of type hierarchies and dispatch patterns [plugins/julia-development/agents/julia-pro.md:140-141]().
*   **Holy Traits**: Implementation of the "Holy Traits" pattern for generic programming [plugins/julia-development/agents/julia-pro.md:133]().
*   **Performance**: Focus on type stability (using `@code_warntype`) and SIMD vectorization [plugins/julia-development/agents/julia-pro.md:51-63]().
*   **Tooling**: Strict adherence to `BlueStyle` formatting via `JuliaFormatter.jl` and quality metrics with `Aqua.jl` [plugins/julia-development/agents/julia-pro.md:30-32]().

**Sources**: [plugins/julia-development/agents/julia-pro.md:1-181]()

---

## 5. Shell Scripting & Automation

The system provides three specialized agents for shell development: `bash-pro`, `posix-shell-pro`, and static analysis tools.

### Defensive Scripting
The `bash-pro` agent focuses on production-grade automation using `set -Eeuo pipefail` [plugins/shell-scripting/agents/bash-pro.md:22]().

| Agent | Target | Key Constraint |
| :--- | :--- | :--- |
| `bash-pro` | Bash 5.x | Uses arrays, `[[ ]]`, and `mapfile` [plugins/shell-scripting/agents/bash-pro.md:1-125]() |
| `posix-shell-pro` | `/bin/sh` | No arrays; uses positional parameters and `[ ]` [plugins/shell-scripting/agents/posix-shell-pro.md:20-32]() |

### Static Analysis & Testing
*   **ShellCheck**: Configured via `.shellcheckrc` to enforce rules like `SC2086` (double quoting) [plugins/shell-scripting/skills/shellcheck-configuration/SKILL.md:53-68]().
*   **BATS**: Provides a TAP-compliant framework for unit testing shell functions, using `setup()` and `teardown()` fixtures [plugins/shell-scripting/skills/bats-testing-patterns/SKILL.md:23-32, 79-88]().

**Sources**: [plugins/shell-scripting/agents/bash-pro.md:1-125](), [plugins/shell-scripting/agents/posix-shell-pro.md:1-150](), [plugins/shell-scripting/skills/shellcheck-configuration/SKILL.md:1-298](), [plugins/shell-scripting/skills/bats-testing-patterns/SKILL.md:1-326](), [plugins/shell-scripting/skills/bash-defensive-patterns/SKILL.md:1-303]()

---

## 6. API-First Development (OpenAPI)

The system bridges code and documentation through the `openapi-spec-generation` skill, supporting both Python (FastAPI) and TypeScript (tsoa).

| Language | Tooling | Implementation Detail |
| :--- | :--- | :--- |
| **Python** | `FastAPI` + `Pydantic` | Automatic spec generation from type hints [plugins/documentation-generation/skills/openapi-spec-generation/references/code-first-and-tooling.md:7-16]() |
| **TypeScript** | `tsoa` | Decorator-based generation for Express/Koa [plugins/documentation-generation/skills/openapi-spec-generation/references/code-first-and-tooling.md:195-215]() |

**Sources**: [plugins/documentation-generation/skills/openapi-spec-generation/references/code-first-and-tooling.md:1-266]()

---

# Page: Multi-Agent Workflows

# Multi-Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



Multi-agent workflows orchestrate multiple specialized agents to complete complex, multi-phase operations requiring domain expertise across different areas. These workflows coordinate agents sequentially or in parallel, passing context between phases to ensure coherent execution of operations like full-stack feature development, incident response, performance optimization, and system modernization.

For individual agent capabilities, see [Agents & Four-Tier Model Selection](#2.2). For command reference and basic usage, see [Commands & Multi-Agent Orchestration](#2.4). For plugin installation and management, see [Plugin Marketplace Architecture](#2.1).

## Core Architecture

Multi-agent workflows are defined as command files in plugin directories that use the `Task` tool to dispatch work to specialized agents based on `subagent_type` identifiers. While some workflows are sequential and phase-gated (using `.feature-dev/state.json` or similar for persistence), the **Agent Teams** plugin enables parallel execution of teammates in isolated environments.

### Workflow Execution Flow (Sequential vs. Parallel)

```mermaid
graph TB
    subgraph "Sequential Orchestration (e.g. full-stack-feature.md)"
        S_START["/full-stack-feature"] --> S_P1["Phase 1: Architecture<br/>(backend-architect)"]
        S_P1 --> S_CHECK["PHASE CHECKPOINT<br/>(User Approval)"]
        S_CHECK --> S_P2["Phase 2: Implementation<br/>(general-purpose)"]
        S_P2 --> S_STATE["state.json Persistence"]
    end

    subgraph "Parallel Orchestration (agent-teams plugin)"
        P_START["/team-spawn"] --> P_LEAD["team-lead Agent"]
        P_LEAD --> P_SPAWN["Task Tool: subagent_type"]
        P_SPAWN --> P_TM1["Teammate 1 (FE)"]
        P_SPAWN --> P_TM2["Teammate 2 (BE)"]
        P_TM1 --- P_COMM["Team Communication<br/>(broadcast/message)"]
        P_TM2 --- P_COMM
    end
    
    style S_CHECK fill:#f9f9f9
    style P_COMM fill:#f9f9f9
```

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:8-17](), [plugins/agent-teams/commands/team-spawn.md:22-63](), [plugins/agent-teams/README.md:15-28]()

### Workflow Command to Agent Mapping

The system maps high-level orchestration commands to specific specialized agent entities defined in the `marketplace.json`.

```mermaid
graph LR
    subgraph "Command Entity Space"
        C_FS["full-stack-feature.md<br/>/full-stack-feature"]
        C_IR["incident-response.md<br/>/incident-response"]
        C_PH["performance-optimization.md<br/>/performance-optimization"]
        C_TS["team-spawn.md<br/>/team-spawn"]
    end
    
    subgraph "Code Agent Space"
        A_BA["backend-architect<br/>(backend-development)"]
        A_IR["incident-responder<br/>(incident-response)"]
        A_PE["performance-engineer<br/>(application-performance)"]
        A_TL["team-lead<br/>(agent-teams)"]
    end
    
    C_FS --> A_BA
    C_IR --> A_IR
    C_PH --> A_PE
    C_TS --> A_TL
```

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:133-138](), [plugins/incident-response/commands/incident-response.md:71-76](), [plugins/application-performance/commands/performance-optimization.md:71-76](), [plugins/agent-teams/commands/team-spawn.md:72-80]()

## Orchestration Patterns

### Phase-Gated Sequential Workflows
Most standard orchestrators follow a strict sequential pattern with local state persistence to ensure reliability and resume-ability.
*   **State Management:** Workflows maintain a `.plugin-name/state.json` file to track `current_step`, `completed_steps`, and `files_created`. [plugins/full-stack-orchestration/commands/full-stack-feature.md:42-57]()
*   **Checkpoints:** `PHASE CHECKPOINT` markers require explicit `AskUserQuestion` tool calls to proceed, preventing autonomous runaway. [plugins/full-stack-orchestration/commands/full-stack-feature.md:154-168]()
*   **Local Scope:** Orchestrators are restricted to using subagents bundled within their own plugin or `general-purpose` agents. [plugins/full-stack-orchestration/commands/full-stack-feature.md:16]()

### Parallel Agent Teams
The `agent-teams` plugin introduces parallel execution where agents operate within a shared team context.
*   **File Ownership:** To prevent merge conflicts, agents use strict ownership strategies (directory or module-based). [plugins/agent-teams/skills/parallel-feature-development/SKILL.md:19-61]()
*   **Protocols:** Agents communicate via `message` (direct) or `broadcast` (global) types. [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:19-51]()

## Standard Workflow Catalog

| Workflow | Plugin | Command | Primary Use Case | Key Agents |
| :--- | :--- | :--- | :--- | :--- |
| **Full-Stack Feature** | `full-stack-orchestration` | `/full-stack-feature` | End-to-end development across layers | `backend-architect`, `general-purpose` |
| **Incident Response** | `incident-response` | `/incident-response` | Rapid triage and resolution of outages | `incident-responder`, `debugger` |
| **Smart Fix** | `incident-response` | `/smart-fix` | Intelligent debugging and verified fixes | `error-detective`, `debugger` |
| **Performance Opt.** | `application-performance` | `/performance-optimization` | Profiling and systematic optimization | `performance-engineer`, `observability-engineer` |
| **Legacy Modernize** | `framework-migration` | `/legacy-modernize` | Strangulating legacy systems | `legacy-modernizer`, `architect-review` |
| **Data-Driven Feature**| `data-engineering` | `/data-driven-feature` | Features guided by A/B testing/EDA | `backend-architect`, `general-purpose` |
| **Comprehensive Review**| `comprehensive-review` | `/full-review` | Multi-dimensional quality audit | `code-reviewer`, `architect-review`, `security-auditor` |

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-4](), [plugins/incident-response/commands/incident-response.md:1-4](), [plugins/application-performance/commands/performance-optimization.md:1-4](), [plugins/framework-migration/commands/legacy-modernize.md:1-4](), [plugins/comprehensive-review/commands/full-review.md:1-4]()

## Detailed Workflow Guides (Child Pages)

For deep dives into specific orchestration patterns, refer to the following sub-pages:

*   **[Full-Stack Feature Development](#5.1)** — Coordinates agents through requirements, database design, and implementation. For details, see [Full-Stack Feature Development](#5.1).
*   **[Multi-Platform Development Workflow](#5.2)** — Explains the `multi-platform` command for building across web, iOS, and Android. For details, see [Multi-Platform Development Workflow](#5.2).
*   **[Incident Response & Smart Debugging](#5.3)** — Covers the `incident-response` and `smart-fix` workflows for rapid resolution. For details, see [Incident Response & Smart Debugging](#5.3).
*   **[Performance Optimization Workflow](#5.4)** — Systematic profiling and optimization of hot paths. For details, see [Performance Optimization Workflow](#5.4).
*   **[Comprehensive Code Review](#5.5)** — Multi-reviewer patterns for security and architecture. For details, see [Comprehensive Code Review](#5.5).
*   **[Legacy System Modernization](#5.6)** — Strategies for framework migration and technical debt reduction. For details, see [Legacy System Modernization](#5.6).
*   **[Data-Driven Feature Development](#5.7)** — Integrating A/B testing and statistical analysis. For details, see [Data-Driven Feature Development](#5.7).
*   **[Git & PR Automation Workflow](#5.8)** — Automated PR creation and coordination. For details, see [Git & PR Automation Workflow](#5.8).
*   **[Agent Teams & Parallel Workflows](#5.9)** — Detailed mechanics of parallel teammate spawning and communication. For details, see [Agent Teams & Parallel Workflows](#5.9).

## Best Practices for Orchestration

1.  **Check State Frequently:** If a workflow is interrupted, the orchestrator will look for `state.json` to resume. [plugins/full-stack-orchestration/commands/full-stack-feature.md:25-36]()
2.  **Order of Operations:** Never skip phases; architectural design MUST precede implementation. [plugins/full-stack-orchestration/commands/full-stack-feature.md:12]()
3.  **Output Persistence:** Every step MUST produce an output file in the designated `.workflow-name/` directory. [plugins/full-stack-orchestration/commands/full-stack-feature.md:13]()
4.  **Failure Handling:** If a subagent fails or a test fails, the orchestrator MUST halt immediately and ask for guidance. [plugins/full-stack-orchestration/commands/full-stack-feature.md:15]()

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:8-18](), [plugins/incident-response/commands/incident-response.md:9-17]()

---

# Page: Full-Stack Feature Development

# Full-Stack Feature Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/.claude-plugin/plugin.json](plugins/application-performance/.claude-plugin/plugin.json)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/.claude-plugin/plugin.json](plugins/comprehensive-review/.claude-plugin/plugin.json)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/.claude-plugin/plugin.json](plugins/full-stack-orchestration/.claude-plugin/plugin.json)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/.claude-plugin/plugin.json](plugins/git-pr-workflows/.claude-plugin/plugin.json)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/.claude-plugin/plugin.json](plugins/multi-platform-apps/.claude-plugin/plugin.json)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)
- [plugins/tdd-workflows/.claude-plugin/plugin.json](plugins/tdd-workflows/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page documents the `full-stack-feature` command workflow that orchestrates end-to-end feature development from architecture design through production deployment. The workflow coordinates 7+ specialized agents through four distinct phases: Architecture & Design Foundation, Parallel Implementation, Integration & Testing, and Deployment & Operations.

The workflow follows **API-first development principles** where API specifications drive both backend implementation and frontend consumption [plugins/multi-platform-apps/commands/multi-platform.md:69-101](). It emphasizes component-driven UI development, contract testing, and progressive rollout strategies [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-113](). Strategic model tier assignment optimizes cost and performance: Opus agents for critical architecture and security, Sonnet agents for complex implementation, and Haiku agents for deterministic testing and deployment operations [docs/architecture.md:201-210]().

Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-6](), [docs/architecture.md:201-210](), [plugins/multi-platform-apps/commands/multi-platform.md:69-101]()

## Workflow Overview

The full-stack feature development workflow is defined by the `full-stack-feature` command in the `full-stack-orchestration` plugin [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-113](). It executes as a multi-phase orchestration using the `Task` tool to dispatch specialized agents. Each phase builds on outputs from previous phases, maintaining consistency through explicit context passing in `.feature-dev/` or `.multi-platform/` state directories [plugins/backend-development/commands/feature-development.md:12-13]().

### End-to-End Workflow Architecture

**Full-Stack Feature Development Workflow Sequence**

```mermaid
graph TB
    subgraph "Phase 1: Architecture & Design Foundation"
        BE_ARCH["backend-architect<br/>(backend-development)<br/>Model: Opus"]
        UI_UX["ui-ux-designer<br/>(multi-platform-apps)<br/>Model: Sonnet"]
        C4_GEN["c4-architecture-workflow<br/>(c4-architecture)<br/>Model: Opus"]
    end
    
    subgraph "Phase 2: Parallel Implementation"
        LANG["python-pro | nodejs-expert<br/>(language plugins)<br/>Model: Sonnet"]
        FE_DEV["frontend-developer<br/>(multi-platform-apps)<br/>Model: Sonnet"]
        SQL["sql-pro<br/>(database-migrations)<br/>Model: Haiku"]
    end
    
    subgraph "Phase 3: Integration & Testing"
        TEST_GEN["test-automator<br/>(unit-testing)<br/>Model: Haiku"]
        SEC_AUDIT["security-auditor<br/>(security-scanning)<br/>Model: Opus"]
        REVIEW["full-review-orchestrator<br/>(comprehensive-review)<br/>Model: Sonnet"]
    end
    
    subgraph "Phase 4: Deployment & Operations"
        CICD["deployment-engineer<br/>(cicd-automation)<br/>Model: Haiku"]
        OBS["observability-engineer<br/>(observability-monitoring)<br/>Model: Haiku"]
        PERF["performance-engineer<br/>(application-performance)<br/>Model: Sonnet"]
    end
    
    BE_ARCH -->|"OpenAPI/GraphQL Specs"| UI_UX
    UI_UX -->|"Design System"| C4_GEN
    C4_GEN -->|"C4 Context/Container"| LANG
    
    BE_ARCH -->|"API Contracts"| LANG
    BE_ARCH -->|"API Contracts"| FE_DEV
    UI_UX -->|"UI Components"| FE_DEV
    
    LANG -->|"Business Logic"| SQL
    SQL -->|"Migrations"| TEST_GEN
    
    LANG -->|"Implementation"| TEST_GEN
    FE_DEV -->|"UI Implementation"| TEST_GEN
    TEST_GEN -->|"Test Results"| SEC_AUDIT
    SEC_AUDIT -->|"Security Scan"| REVIEW
    
    REVIEW -->|"Final Approval"| CICD
    CICD -->|"Deployment Config"| OBS
    OBS -->|"Monitoring Setup"| PERF
```

**Model Tier Strategy**: The system uses a three-tier model selection. **Opus** (Tier 1) handles critical architecture, security audits, and complex reasoning. **Sonnet** (Tier 2) is the primary engine for feature implementation and code reviews. **Haiku** (Tier 3) performs deterministic tasks like test generation, SQL migration, and deployment scripting [docs/architecture.md:201-210]().

Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-113](), [docs/architecture.md:201-210](), [plugins/comprehensive-review/commands/full-review.md:1-100]()

## Phase 1: Architecture & Design Foundation

Phase 1 establishes the technical foundation. The workflow begins with requirements gathering and moves into sequential agent execution to ensure contract-driven development [plugins/backend-development/commands/feature-development.md:67-120]().

### Step 1: Requirements & Backend Design
**Agent**: `backend-architect` [docs/agents.md:13]()  
**Command**: `/backend-development:feature-development` [docs/usage.md:55]()  
The orchestrator gathers problem statements and acceptance criteria [plugins/backend-development/commands/feature-development.md:71-80](). The `backend-architect` then designs service boundaries, API contracts (OpenAPI/GraphQL), and data models [plugins/backend-development/commands/feature-development.md:131-145]().

### Step 2: UI/UX & Cross-Platform Design
**Agent**: `ui-ux-designer` [docs/agents.md:31]()  
**Command**: `/multi-platform-apps:multi-platform` [docs/usage.md:57]()  
Using the API contracts, the `ui-ux-designer` creates a cross-platform design system, defining component specifications for web (React) and mobile (iOS/Android) [plugins/multi-platform-apps/commands/multi-platform.md:115-142]().

### Step 3: C4 Architecture Documentation
**Agent**: `c4-context`, `c4-container` [plugins/c4-architecture/commands/c4-architecture.md:5-16]()  
The `c4-architecture` workflow generates high-level system context and container diagrams to visualize the new feature's place in the existing ecosystem [plugins/c4-architecture/commands/c4-architecture.md:152-175]().

Sources: [plugins/backend-development/commands/feature-development.md:71-145](), [plugins/multi-platform-apps/commands/multi-platform.md:115-142](), [plugins/c4-architecture/commands/c4-architecture.md:5-175]()

## Phase 2: Parallel Implementation

Once architecture is approved at a **Phase Checkpoint** [plugins/backend-development/commands/feature-development.md:154-168](), the orchestrator spawns parallel tasks for implementation.

### Step 4: Backend & Database Implementation
**Agents**: `python-pro` [docs/agents.md:54](), `sql-pro` [docs/usage.md:140]()  
The `backend-architect` implements API endpoints and business logic [plugins/backend-development/commands/feature-development.md:178-202](). Simultaneously, `sql-pro` generates migration scripts and optimizes query patterns [plugins/database-migrations/commands/sql-migrations.md]().

### Step 5: Frontend & Mobile Implementation
**Agent**: `frontend-developer` [docs/agents.md:14]()  
The `frontend-developer` builds UI components using the approved design system and integrates with the backend API contracts [plugins/multi-platform-apps/commands/multi-platform.md:215-240]().

Sources: [plugins/backend-development/commands/feature-development.md:154-202](), [plugins/multi-platform-apps/commands/multi-platform.md:215-240]()

## Phase 3: Integration & Testing

This phase validates the implementation through automated testing and security analysis.

### Step 6: Automated Test Generation
**Agent**: `test-automator` [docs/usage.md:63]()  
The orchestrator triggers `/unit-testing:test-generate` to create pytest (Python) or Jest (JS) tests covering the new logic [docs/plugins.md:63-69]().

### Step 7: Security Hardening & Audit
**Agent**: `security-auditor` [docs/agents.md:112]()  
**Command**: `/security-scanning:security-hardening` [docs/usage.md:92]()  
The `security-auditor` performs SAST analysis, dependency audits, and threat modeling using the STRIDE methodology [plugins/security-scanning/commands/security-hardening.md:69-125]().

### Step 8: Comprehensive Code Review
**Command**: `/comprehensive-review:full-review` [docs/usage.md:73]()  
A multi-agent review phase where `code-reviewer` and `architect-review` analyze code quality, maintainability, and architectural consistency [plugins/comprehensive-review/commands/full-review.md:106-186]().

Sources: [docs/plugins.md:63-69](), [plugins/security-scanning/commands/security-hardening.md:69-125](), [plugins/comprehensive-review/commands/full-review.md:106-186]()

## Phase 4: Deployment & Operations

The final phase handles infrastructure, monitoring, and performance tuning.

### Step 9: CI/CD & Infrastructure
**Command**: `/cicd-automation:workflow-automate` [docs/usage.md:105]()  
Automates the creation of deployment pipelines and infrastructure as code (Terraform/K8s) [docs/plugins.md:79]().

### Step 10: Observability & Performance
**Agents**: `observability-engineer` [docs/usage.md:102](), `performance-engineer` [docs/agents.md:141]()  
**Command**: `/application-performance:performance-optimization` [docs/usage.md:56]()  
The `performance-engineer` profiles the application (CPU/Memory/IO) and establishes baselines [plugins/application-performance/commands/performance-optimization.md:69-95](). The `observability-engineer` sets up distributed tracing and SLO/SLI metrics [plugins/application-performance/commands/performance-optimization.md:99-131]().

Sources: [docs/usage.md:102-105](), [plugins/application-performance/commands/performance-optimization.md:69-131]()

## Data Flow and State Management

The orchestrator maintains a `state.json` file in a hidden directory (e.g., `.feature-dev/`) to track progress and handle resume/fail logic [plugins/backend-development/commands/feature-development.md:42-57]().

**Natural Language to Code Entity Space Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ["'Build user auth feature'"]
        CMD["/full-stack-feature"]
    end

    subgraph "Code Entity Space"
        STATE[".full-stack-feature/state.json"]
        ARCH_DOC[".full-stack-feature/03-full-stack-architecture.md"]
        DB_DESIGN[".full-stack-feature/02-database-design.md"]
        BE_ARCH_AGENT["backend-architect.md"]
        FE_DEV_AGENT["frontend-developer.md"]
        SQL_PRO_AGENT["sql-pro.md"]
    end

    REQ --> CMD
    CMD --> STATE
    STATE --> BE_ARCH_AGENT
    BE_ARCH_AGENT --> DB_DESIGN
    DB_DESIGN --> ARCH_DOC
    ARCH_DOC --> FE_DEV_AGENT
    ARCH_DOC --> SQL_PRO_AGENT
```

Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:44-197](), [docs/agents.md:11-35]()

## Success Criteria and Quality Gates

The workflow enforces critical behavioral rules and checkpoints:
1.  **Phase Checkpoints**: The orchestrator MUST stop and wait for user approval after architecture design and before deployment [plugins/backend-development/commands/feature-development.md:154-168]().
2.  **Halt on Failure**: If any test or security scan fails, the workflow stops immediately [plugins/backend-development/commands/feature-development.md:15]().
3.  **State Persistence**: All agents read from prior step files in the `.feature-dev/` directory rather than relying on context memory [plugins/backend-development/commands/feature-development.md:12-13]().

Sources: [plugins/backend-development/commands/feature-development.md:9-18]()

---

# Page: Multi-Platform Development Workflow

# Multi-Platform Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/.claude-plugin/plugin.json](plugins/application-performance/.claude-plugin/plugin.json)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/.claude-plugin/plugin.json](plugins/comprehensive-review/.claude-plugin/plugin.json)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/.claude-plugin/plugin.json](plugins/full-stack-orchestration/.claude-plugin/plugin.json)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/.claude-plugin/plugin.json](plugins/git-pr-workflows/.claude-plugin/plugin.json)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/.claude-plugin/plugin.json](plugins/multi-platform-apps/.claude-plugin/plugin.json)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)
- [plugins/tdd-workflows/.claude-plugin/plugin.json](plugins/tdd-workflows/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

The Multi-Platform Development Workflow is a specialized orchestration pattern designed to build features consistently across web, mobile (iOS/Android), and desktop environments. By utilizing an **API-first approach**, the workflow ensures that all platforms adhere to a single source of truth for data structures and business logic before implementation begins. This prevents "feature drift" and integration mismatches common in cross-platform projects.

The workflow coordinates specialized agents—such as the `backend-architect`, `ui-ux-designer`, and `general-purpose` logic architects—through a structured lifecycle that moves from shared architectural contracts to platform-specific optimizations.

**Sources:** [plugins/multi-platform-apps/commands/multi-platform.md:1-4](), [plugins/multi-platform-apps/commands/multi-platform.md:6-17]()

## Workflow Architecture

The workflow follows a rigorous execution model that enforces strict state management by writing progress to a `.multi-platform/state.json` file. It requires explicit user approval at critical "Phase Checkpoints" and prohibits autonomous plan mode to ensure the predefined workflow is followed exactly.

### Orchestration Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Feature Description"]
        Flags["--platforms, --shared-code"]
    end

    subgraph "Code Entity Space: .multi-platform/"
        State["state.json: Track current_step & current_phase"]
        Contract["01-api-contracts.md: OpenAPI 3.1 Spec"]
        Design["02-design-system.md: Component Specs"]
        Shared["03-shared-architecture.md: Logic Patterns"]
    end

    subgraph "Agent Execution: Task Tool"
        BA["backend-architect: Define API contract"]
        UX["ui-ux-designer: Define UI Consistency"]
        GP["general-purpose: Shared Logic Architecture"]
    end

    UserIntent --> BA
    BA --> Contract
    Contract --> UX
    UX --> Design
    Design --> GP
    GP --> Shared
    Shared --> Checkpoint1["PHASE CHECKPOINT 1: User Approval Required"]
    
    style State stroke-dasharray: 5 5
    style Checkpoint1 stroke-width:4px
```

**Sources:** [plugins/multi-platform-apps/commands/multi-platform.md:19-57](), [plugins/multi-platform-apps/commands/multi-platform.md:67-191]()

## Phase 1: Architecture and API Design

This phase is **sequential** and interactive. It establishes the "Contract" that all subsequent platform-specific implementations must follow.

1.  **API Contract Definition**: The `backend-architect` creates an OpenAPI 3.1 specification. This includes RESTful endpoints, request/response schemas, and authentication requirements. [plugins/multi-platform-apps/commands/multi-platform.md:69-105]()
2.  **Cross-Platform Design System**: The `ui-ux-designer` maps the feature requirements to platform-specific UI guidelines (Material Design for Android, HIG for iOS, Fluent for Desktop) and accessibility requirements (WCAG 2.2 Level AA). [plugins/multi-platform-apps/commands/multi-platform.md:107-147]()
3.  **Shared Business Logic**: A `general-purpose` architect agent defines core domain models, state management patterns (e.g., MVI, Redux, or BLoC), and offline/caching strategies to be used across platforms. [plugins/multi-platform-apps/commands/multi-platform.md:149-191]()

**Sources:** [plugins/multi-platform-apps/commands/multi-platform.md:67-191]()

## Phase 2: Parallel Implementation

Once the architecture is approved at **PHASE CHECKPOINT 1**, the workflow initiates implementation tasks. Each platform-specific agent receives the context from Phase 1 to ensure compliance with the shared contracts.

### Implementation Logic Association

```mermaid
graph LR
    subgraph "Architecture Source"
        API["01-api-contracts.md"]
        Logic["03-shared-architecture.md"]
        DesignDoc["02-design-system.md"]
    end

    subgraph "Implementation Agents"
        Web["frontend-developer"]
        iOS["ios-developer"]
        Droid["mobile-developer"]
    end

    subgraph "Target Codebase"
        WebCode["/web: React/Next.js App Router"]
        iOSCode["/ios: SwiftUI Views"]
        DroidCode["/android: Jetpack Compose Screens"]
    end

    API --> Web & iOS & Droid
    Logic --> Web & iOS & Droid
    DesignDoc --> Web & iOS & Droid
    
    Web --> WebCode
    iOS --> iOSCode
    Droid --> DroidCode
```

**Sources:** [plugins/multi-platform-apps/commands/multi-platform.md:193-210](), [plugins/multi-platform-apps/commands/multi-platform.md:127-133]()

## Cross-Workflow Integration

The multi-platform workflow often triggers or consumes data from other specialized orchestrators to maintain quality and performance.

| Orchestrator | Trigger Point | Purpose |
| :--- | :--- | :--- |
| **Full-Stack Feature** | Requirements Phase | Used when a feature requires new database schemas or complex backend service logic. [plugins/full-stack-orchestration/commands/full-stack-feature.md:129-158]() |
| **Performance Optimization** | Phase 4 (Optimization) | Profiling application performance, establishing baselines, and generating flame graphs. [plugins/application-performance/commands/performance-optimization.md:69-93]() |
| **Comprehensive Review** | Post-Implementation | Multi-dimensional review covering security, architecture, and quality. [plugins/comprehensive-review/commands/full-review.md:106-167]() |
| **Incident Response** | Production Issues | Detection, triage, and smart-fix implementation for cross-platform regressions. [plugins/incident-response/commands/incident-response.md:67-95]() |

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:6-17](), [plugins/application-performance/commands/performance-optimization.md:6-17](), [plugins/comprehensive-review/commands/full-review.md:8-17](), [plugins/incident-response/commands/incident-response.md:8-17]()

## State Management and Reliability

To ensure reliability across long-running multi-platform builds, the workflow uses a persistent state file and strict behavioral rules.

*   **State Tracking**: The `state.json` file tracks `current_step`, `completed_steps`, and `files_created` to allow resuming interrupted sessions. [plugins/multi-platform-apps/commands/multi-platform.md:45-57]()
*   **Halt on Failure**: If any step fails (agent error, test failure, missing dependency), the orchestrator MUST stop immediately. Present the error and ask the user how to proceed. [plugins/multi-platform-apps/commands/multi-platform.md:15]()
*   **Local Agent Constraint**: All `subagent_type` references use agents bundled with the specific plugin or `general-purpose` to prevent cross-plugin dependency issues. [plugins/multi-platform-apps/commands/multi-platform.md:16]()
*   **Output Directory**: Each step MUST produce its output file in `.multi-platform/` before the next step begins. [plugins/multi-platform-apps/commands/multi-platform.md:13]()

**Sources:** [plugins/multi-platform-apps/commands/multi-platform.md:9-17](), [plugins/multi-platform-apps/commands/multi-platform.md:41-57]()

---

# Page: Incident Response & Smart Debugging

# Incident Response & Smart Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/error-debugging/commands/error-trace.md](plugins/error-debugging/commands/error-trace.md)
- [plugins/error-diagnostics/commands/error-analysis.md](plugins/error-diagnostics/commands/error-analysis.md)
- [plugins/error-diagnostics/commands/error-trace.md](plugins/error-diagnostics/commands/error-trace.md)
- [plugins/error-diagnostics/commands/smart-debug.md](plugins/error-diagnostics/commands/smart-debug.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



This page documents the production incident management and intelligent debugging workflows that orchestrate specialized agents to rapidly resolve critical issues in production systems. These workflows implement modern SRE practices for incident command, root cause analysis, and systematic prevention.

## Overview

The incident response system provides two primary entry points for handling failures:

1.  **Incident Response** ([plugins/incident-response/commands/incident-response.md]()): A multi-phase orchestrator for production outages, security breaches, and critical failures requiring coordinated multi-team response.
2.  **Smart Debugging** ([plugins/error-diagnostics/commands/smart-debug.md]()): An AI-assisted specialized workflow for parsing error messages, stack traces, and failure patterns to identify root causes and produce fixes with automated observability steps.

These workflows leverage specialized agents such as the `debugger`, `incident-responder`, and `observability-engineer`.

Sources: [plugins/incident-response/commands/incident-response.md:1-4](), [plugins/error-diagnostics/commands/smart-debug.md:1-5]()

## Incident Response Workflow

The `incident-response` command implements a structured SRE response for high-severity issues. It initializes state in `.incident-response/state.json` and enforces sequential phase execution [plugins/incident-response/commands/incident-response.md:41-57]().

### Incident Classification & Severity
The workflow is typically invoked with a severity flag:
```bash
/incident-response <incident description> [--severity P0|P1|P2|P3]
```
The `incident-responder` agent (subagent_type="incident-responder") is responsible for the initial classification, determining SLO violation status and error budget impact [plugins/incident-response/commands/incident-response.md:71-91]().

### Multi-Phase Orchestration

```mermaid
graph TD
    subgraph "Phase 1: Detection & Triage"
        A["incident-responder"] -- "Classify Severity" --> B["observability-engineer"]
        B -- "Metrics/Logs Sweep" --> C["incident-responder"]
        C -- "Initial Mitigation" --> CP1{"PHASE CHECKPOINT 1"}
    end

    subgraph "Phase 2: Investigation"
        CP1 -- "Approved" --> D["debugger"]
        D -- "Five Whys RCA" --> E["security-auditor"]
        E -- "Security Assessment" --> F["performance-engineer"]
        F -- "Resource Analysis" --> CP2{"PHASE CHECKPOINT 2"}
    end

    subgraph "Phase 3: Resolution"
        CP2 -- "Approved" --> G["backend-architect"]
        G -- "Fix Implementation" --> H["deployment-engineer"]
        H -- "Recovery Deployment" --> I["general-purpose"]
    end

    subgraph "Phase 4: Post-Incident"
        I -- "Stakeholder Comms" --> J["incident-responder"]
        J -- "Postmortem & Prevention" --> K["Final Report"]
    end
```
**Diagram: Incident Response Data Flow and Agent Roles**

Sources: [plugins/incident-response/commands/incident-response.md:67-210]()

### Key Stages
*   **Initial Mitigation**: Evaluates traffic throttling, feature flag disabling, and circuit breaker activation to restore user experience quickly [plugins/incident-response/commands/incident-response.md:127-152]().
*   **Deep System Debugging**: The `debugger` agent investigates stack traces, database locks, and memory leaks [plugins/incident-response/commands/incident-response.md:185-206]().
*   **Prevention & Postmortem**: Generates blameless postmortems and suggests system hardening to prevent recurrence [plugins/incident-response/commands/incident-response.md:386-425]().

Sources: [plugins/incident-response/commands/incident-response.md:127-425]()

## Smart Debugging & Error Analysis

The `smart-debug` and `error-analysis` tools provide deep technical diagnostics for specific failure patterns.

### Smart Debugging Workflow
The `smart-debug` command (subagent_type="debugger") follows a 10-step intelligent instrumentation process [plugins/error-diagnostics/commands/smart-debug.md:20-145]():

1.  **Initial Triage**: Error pattern recognition and severity assessment.
2.  **Observability Data Collection**: Queries Sentry for error tracking, DataDog for APM metrics, and Jaeger for distributed traces [plugins/error-diagnostics/commands/smart-debug.md:33-51]().
3.  **Hypothesis Generation**: Assigns probability scores to potential causes (e.g., race conditions, configuration drift).
4.  **Intelligent Instrumentation**: AI suggests optimal logpoints and conditional breakpoints [plugins/error-diagnostics/commands/smart-debug.md:81-91]().
5.  **Root Cause Analysis**: Reconstructs execution paths and tracks variable states.
6.  **Fix & Validation**: Generates a fix and verifies it against the test suite.

Sources: [plugins/error-diagnostics/commands/smart-debug.md:20-145]()

### Error Taxonomy & Analysis
The `error-analysis` tool classifies errors to inform the debugging strategy [plugins/error-diagnostics/commands/error-analysis.md:19-47]():

| Category | Types Included |
| :--- | :--- |
| **By Severity** | Critical, High, Medium, Low |
| **By Type** | Runtime, Logic, Integration, Performance, Configuration, Security |
| **By Observability** | Deterministic, Intermittent, Environmental, Load-dependent |

Sources: [plugins/error-diagnostics/commands/error-analysis.md:19-47]()

### Stack Trace Interpretation
The system extracts information from stack traces by distinguishing between framework and application code. It identifies the origin point and traces backwards to understand how invalid states were created [plugins/error-diagnostics/commands/error-analysis.md:109-131]().

```mermaid
sequenceDiagram
    participant LT as Log/Trace Input
    participant EDA as ErrorTrackingAnalyzer
    participant Sentry as SentryErrorTracker
    participant Fix as AI Fix Generator

    LT->>EDA: analyze_codebase()
    EDA->>EDA: _analyze_error_handling()
    EDA->>EDA: _analyze_logging()
    LT->>Sentry: initialize(config)
    Sentry->>Sentry: setupErrorHandlers()
    Sentry-->>Fix: Capture Exception
    Fix->>Fix: Generate Fix Proposal
```
**Diagram: Error Analysis Data Flow from Detection to Fix**

Sources: [plugins/error-diagnostics/commands/error-trace.md:32-106](), [plugins/error-diagnostics/commands/error-trace.md:120-207]()

## Error Tracking & Monitoring Implementation

The system provides scripts and integration patterns for maintaining long-term observability.

### Automated Analysis
The `ErrorTrackingAnalyzer` class in `error-trace.md` scans project paths to identify:
*   **Error Handling Patterns**: Frequency of try-catch blocks and generic catch statements [plugins/error-diagnostics/commands/error-trace.md:48-80]().
*   **Logging Usage**: Detection of logging frameworks like `winston`, `pino`, or `logrus` [plugins/error-diagnostics/commands/error-trace.md:82-106]().

### Sentry Integration
The `SentryErrorTracker` class provides a standard implementation for:
*   **Performance Monitoring**: Configuring `tracesSampleRate` and `profilesSampleRate` [plugins/error-diagnostics/commands/error-trace.md:127-134]().
*   **Global Handlers**: Capturing `uncaughtException` and `unhandledRejection` events [plugins/error-diagnostics/commands/error-trace.md:209-223]().
*   **Context Enrichment**: Attaching tags for components, versions, and user segments to error events [plugins/error-diagnostics/commands/error-trace.md:192-202]().

Sources: [plugins/error-diagnostics/commands/error-trace.md:32-223]()

## Success Criteria & Metrics

Incident resolution and debugging effectiveness are measured by:
*   **Root Cause Accuracy**: Supporting evidence from logs/traces [plugins/error-diagnostics/commands/smart-debug.md:54-61]().
*   **Validation Success**: Post-fix verification ensuring no performance regressions and passing test suites [plugins/error-diagnostics/commands/smart-debug.md:123-138]().
*   **Prevention**: Generation of regression tests and updated runbooks [plugins/error-diagnostics/commands/smart-debug.md:139-145]().

Sources: [plugins/error-diagnostics/commands/smart-debug.md:54-145]()

---

# Page: Performance Optimization Workflow

# Performance Optimization Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/agents/performance-engineer.md](plugins/application-performance/agents/performance-engineer.md)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md](plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md)
- [plugins/comprehensive-review/agents/security-auditor.md](plugins/comprehensive-review/agents/security-auditor.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/agents/performance-engineer.md](plugins/full-stack-orchestration/agents/performance-engineer.md)
- [plugins/full-stack-orchestration/agents/security-auditor.md](plugins/full-stack-orchestration/agents/security-auditor.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/observability-monitoring/agents/performance-engineer.md](plugins/observability-monitoring/agents/performance-engineer.md)
- [plugins/performance-testing-review/agents/performance-engineer.md](plugins/performance-testing-review/agents/performance-engineer.md)
- [plugins/security-compliance/agents/security-auditor.md](plugins/security-compliance/agents/security-auditor.md)
- [plugins/security-scanning/agents/security-auditor.md](plugins/security-scanning/agents/security-auditor.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



## Purpose and Scope

This document details the `performance-optimization` multi-agent workflow, a structured orchestration system designed for comprehensive application performance enhancement. The workflow coordinates specialized agents through profiling, database/backend optimization, frontend/CDN optimization, load testing, and continuous monitoring to systematically improve system efficiency and scalability.

The workflow is primarily driven by the `performance-optimization` command within the `application-performance` plugin [plugins/application-performance/commands/performance-optimization.md:1-4](). It is designed for high-stakes optimization tasks, enforcing strict behavioral rules such as sequential execution, mandatory state persistence in `.performance-optimization/`, and explicit user checkpoints [plugins/application-performance/commands/performance-optimization.md:8-18]().

**Sources:** [plugins/application-performance/commands/performance-optimization.md:1-18]()

---

## Architecture and Data Flow

The performance optimization workflow utilizes a "State-Machine" pattern where the current progress is persisted in a `state.json` file [plugins/application-performance/commands/performance-optimization.md:41-57](). This allows the orchestrator to resume sessions and ensures that each subagent has access to the artifacts produced by previous steps.

### Performance Optimization Orchestration Logic

```mermaid
graph TD
    subgraph "Phase 1: Profiling & Baseline"
        Step1["Step 1: Profiling<br/>(performance-engineer)"]
        Step2["Step 2: Observability Assessment<br/>(observability-engineer)"]
        Step3["Step 3: UX Analysis<br/>(performance-engineer)"]
        Check1{{"PHASE CHECKPOINT 1<br/>User Approval"}}
    end

    subgraph "Phase 2: Backend & DB"
        Step4["Step 4: DB Optimization<br/>(general-purpose)"]
        Step5["Step 5: Backend/API Optimization<br/>(backend-architect)"]
        Step6["Step 6: Distributed Systems<br/>(performance-engineer)"]
        Check2{{"PHASE CHECKPOINT 2<br/>User Approval"}}
    end

    subgraph "Phase 3: Frontend & Edge"
        Step7["Step 7: Bundle Optimization<br/>(frontend-developer)"]
        Step8["Step 8: CDN/Edge Config<br/>(cloud-architect)"]
        Step9["Step 9: Mobile/PWA<br/>(mobile-developer)"]
        Check3{{"PHASE CHECKPOINT 3<br/>User Approval"}}
    end

    Start([Command Start]) --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Check1
    Check1 -- "Approve" --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Check2
    Check2 -- "Approve" --> Step7
    Step7 --> Step8
    Step8 --> Step9
    Step9 --> Check3
```

**Sources:** [plugins/application-performance/commands/performance-optimization.md:67-204]()

---

## Phase 1: Performance Profiling & Baseline

Phase 1 establishes the technical and experiential baseline. It focuses on gathering raw data and identifying gaps in visibility.

### Step 1: Comprehensive Performance Profiling
The `performance-engineer` agent is tasked with deep-system analysis. This includes generating flame graphs for CPU hotspots, performing heap dumps for memory analysis, and tracing I/O operations [plugins/application-performance/agents/performance-engineer.md:26-31]().

**Key Deliverables:**
- Flame graphs and call stack analysis [plugins/application-performance/agents/performance-engineer.md:26]().
- Database query profiling results [plugins/application-performance/commands/performance-optimization.md:89]().
- Baseline metrics for critical user journeys [plugins/application-performance/commands/performance-optimization.md:88]().

### Step 2: Observability Stack Assessment
The `observability-engineer` (or a `performance-engineer` specialized in observability) reviews the existing OpenTelemetry instrumentation, distributed tracing, and log correlation [plugins/application-performance/agents/performance-engineer.md:17-22](). It identifies "blind spots" where metrics are missing for business-critical operations [plugins/application-performance/commands/performance-optimization.md:116-118]().

### Step 3: User Experience Analysis
The workflow measures Core Web Vitals (LCP, FID, CLS) and perceived performance [plugins/application-performance/agents/performance-engineer.md:53](). This step correlates technical bottlenecks with actual user impact [plugins/application-performance/commands/performance-optimization.md:151-156]().

**Sources:** [plugins/application-performance/commands/performance-optimization.md:69-165](), [plugins/application-performance/agents/performance-engineer.md:15-53]()

---

## Phase 2: Database & Backend Optimization

Phase 2 applies optimizations to the data layer and service logic based on the profiling data from Phase 1.

### Step 4: Database Performance Optimization
The orchestrator invokes an agent (often `general-purpose` with performance context) to target query execution plans, index optimization, and connection pooling [plugins/application-performance/agents/performance-engineer.md:98-100]().

**Optimization Targets:**
- **Indexing**: Creating missing indexes based on slow query logs [plugins/application-performance/agents/performance-engineer.md:98]().
- **Caching**: Implementing Redis or Memcached for query result caching [plugins/application-performance/agents/performance-engineer.md:45]().
- **Connection Management**: Tuning connection pools and batch processing [plugins/application-performance/agents/performance-engineer.md:99]().

### Step 5: Backend Code & API Optimization
The `backend-architect` (or specialized performance agent) implements asynchronous patterns, eliminates N+1 query issues, and optimizes algorithms [plugins/application-performance/agents/performance-engineer.md:60-67]().

### Step 6: Distributed System Optimization
The `performance-engineer` focuses on service-to-service communication, gRPC/GraphQL optimization, and message queue (Kafka/RabbitMQ) tuning [plugins/application-performance/agents/performance-engineer.md:71-77]().

**Sources:** [plugins/application-performance/commands/performance-optimization.md:195-204](), [plugins/application-performance/agents/performance-engineer.md:60-103]()

---

## Performance Engineer: Entity Mapping

The `performance-engineer` agent is the primary actor in this workflow. The following diagram bridges the natural language requirements to the specific capabilities defined in the agent's markdown configuration.

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        Task1["'Fix slow page loads'"]
        Task2["'Find memory leaks'"]
        Task3["'Scale the API'"]
    end

    subgraph "Code Entity: performance-engineer.md"
        Cap1["Core Web Vitals Optimization<br/>(Lines 53-58)"]
        Cap2["Memory Profiling & GC Tuning<br/>(Line 27)"]
        Cap3["Load Balancing & Scaling<br/>(Lines 75-80)"]
    end

    Task1 --> Cap1
    Task2 --> Cap2
    Task3 --> Cap3
```

**Sources:** [plugins/application-performance/agents/performance-engineer.md:27-80]()

---

## Cross-Agent Performance Collaboration

Performance optimization often requires coordination between the `performance-engineer` and other specialized agents like the `security-auditor` to ensure optimizations do not introduce vulnerabilities.

```mermaid
graph LR
    subgraph "performance-engineer.md"
        Prof["Profiling & Metrics"]
        Cache["Caching Strategies"]
        DB["DB Optimization"]
    end

    subgraph "security-auditor.md"
        Auth["Secure Auth (OAuth2)"]
        Enc["Encryption at Rest"]
        Input["Input Validation"]
    end

    Prof -.-> Auth
    Cache -.-> Enc
    DB -.-> Input
```

**Sources:** [plugins/application-performance/agents/performance-engineer.md:11-103](), [plugins/full-stack-orchestration/agents/security-auditor.md:11-77]()

---

## Phase 4: Load Testing & Validation

Once optimizations are implemented, the workflow validates them against established baselines.

### Step 10: Comprehensive Load Testing
The `performance-engineer` uses tools like **k6**, **JMeter**, or **Locust** to simulate peak traffic and identify breaking points [plugins/application-performance/agents/performance-engineer.md:35-40]().

### Step 11: Performance Regression Testing
The system integrates performance gates into the CI/CD pipeline. This ensures that any future code changes that violate "Performance Budgets" (e.g., bundle size limits or latency thresholds) are automatically blocked [plugins/application-performance/agents/performance-engineer.md:89-94]().

**Sources:** [plugins/application-performance/agents/performance-engineer.md:33-41](), [plugins/application-performance/agents/performance-engineer.md:87-95]()

---

## Implementation Details: State Management

The workflow uses a local directory `.performance-optimization/` to maintain state across agent turns. This prevents context window overflow and ensures reliability.

| File Name | Purpose | Source Step |
|-----------|---------|-------------|
| `state.json` | Orchestrator state (step, phase, status) | Pre-flight [plugins/application-performance/commands/performance-optimization.md:42-57]() |
| `01-profiling.md` | Raw profiling data and flame graph analysis | Step 1 [plugins/application-performance/commands/performance-optimization.md:95]() |
| `02-observability.md` | Assessment of monitoring and tracing gaps | Step 2 [plugins/application-performance/commands/performance-optimization.md:129]() |
| `03-ux-analysis.md` | Core Web Vitals and user impact report | Step 3 [plugins/application-performance/commands/performance-optimization.md:162]() |

**Sources:** [plugins/application-performance/commands/performance-optimization.md:41-165]()

---

# Page: Comprehensive Code Review

# Comprehensive Code Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/.claude-plugin/plugin.json](plugins/application-performance/.claude-plugin/plugin.json)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/.claude-plugin/plugin.json](plugins/comprehensive-review/.claude-plugin/plugin.json)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/.claude-plugin/plugin.json](plugins/full-stack-orchestration/.claude-plugin/plugin.json)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/.claude-plugin/plugin.json](plugins/git-pr-workflows/.claude-plugin/plugin.json)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/.claude-plugin/plugin.json](plugins/multi-platform-apps/.claude-plugin/plugin.json)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)
- [plugins/tdd-workflows/.claude-plugin/plugin.json](plugins/tdd-workflows/.claude-plugin/plugin.json)

</details>



This page documents the comprehensive multi-dimensional code review workflow that orchestrates specialized agents to perform exhaustive code analysis across architecture, security, performance, testing, documentation, and best practices. This workflow is designed for thorough pre-merge review, major refactoring validation, or periodic codebase health assessments.

## Purpose and Scope

The comprehensive code review workflow, primarily driven by the `full-review` command, implements a phased, multi-agent analysis system. Unlike single-pass reviews, this workflow coordinates specialized agents sequentially, with each phase building upon findings from previous phases to create a complete assessment.

The workflow covers:
- **Code Quality**: Complexity metrics, maintainability, technical debt, SOLID principles. [plugins/comprehensive-review/commands/full-review.md:124-128]()
- **Security**: OWASP Top 10, dependency vulnerabilities, authentication/authorization. [plugins/comprehensive-review/commands/full-review.md:214-215]()
- **Performance**: Bottlenecks, scalability, resource utilization, query optimization. [plugins/comprehensive-review/commands/full-review.md:230-234]()
- **Architecture**: Design patterns, coupling, abstractions, microservices boundaries. [plugins/comprehensive-review/commands/full-review.md:153-159]()
- **Testing**: Coverage, quality, gaps, edge cases, test pyramid compliance. [plugins/comprehensive-review/commands/full-review.md:280-284]()
- **Documentation**: API docs, ADRs, inline comments, technical writing. [plugins/comprehensive-review/commands/full-review.md:296-300]()

Sources: [plugins/comprehensive-review/commands/full-review.md:1-100]()

## Workflow Architecture

### Multi-Phase Review Process

The `full-review` orchestrator enforces a strict phase-based execution model to ensure data integrity and progressive context enrichment.

| Phase | Title | Primary Agent Types | Output File |
| :--- | :--- | :--- | :--- |
| 0 | Scope Identification | `general-purpose` | `.full-review/00-scope.md` |
| 1 | Quality & Architecture | `code-reviewer`, `architect-review` | `.full-review/01-quality-architecture.md` |
| 2 | Security & Performance | `security-auditor`, `performance-engineer` | `.full-review/02-security-performance.md` |
| 3 | Testing & Documentation | `test-automator`, `docs-architect` | `.full-review/03-testing-docs.md` |
| 4 | Standards & DevOps | `best-practices-expert`, `devops-engineer` | `.full-review/04-standards-devops.md` |
| 5 | Consolidation | `general-purpose` | `.full-review/05-final-report.md` |

Sources: [plugins/comprehensive-review/commands/full-review.md:93-100](), [plugins/comprehensive-review/commands/full-review.md:169-172](), [plugins/comprehensive-review/commands/full-review.md:270-273](), [plugins/comprehensive-review/commands/full-review.md:330-333]()

### Context Flow and State Management

The system utilizes a `state.json` file to track progress and `PHASE CHECKPOINTS` to ensure human oversight.

Title: Full-Review State and Context Flow
```mermaid
graph TD
    subgraph "State Management"
        STATE["state.json<br/>current_step<br/>completed_steps<br/>files_created"]
    end

    subgraph "Phase 0: Scope"
        STEP0["Identify review target"]
        OUT0[".full-review/00-scope.md"]
    end

    subgraph "Phase 1: Quality & Architecture"
        STEP1A["code-reviewer<br/>(Code Quality Analysis)"]
        STEP1B["architect-review<br/>(Architecture & Design Review)"]
        OUT1[".full-review/01-quality-architecture.md"]
    end

    subgraph "Phase 2: Security & Performance"
        STEP2A["security-auditor<br/>(Security Vulnerability Assessment)"]
        STEP2B["performance-engineer<br/>(Performance Bottleneck Analysis)"]
        OUT2[".full-review/02-security-performance.md"]
    end

    subgraph "Phase 3: Testing & Documentation"
        STEP3A["test-automator<br/>(Test Coverage & Quality)"]
        STEP3B["docs-architect<br/>(Documentation Review)"]
        OUT3[".full-review/03-testing-docs.md"]
    end

    subgraph "Phase 4: Standards & DevOps"
        STEP4A["best-practices-expert<br/>(Best Practices & Standards)"]
        STEP4B["devops-engineer<br/>(Deployment & Operational Review)"]
        OUT4[".full-review/04-standards-devops.md"]
    end

    subgraph "Phase 5: Consolidation"
        STEP5["general-purpose<br/>(Consolidate Findings)"]
        OUT5[".full-review/05-final-report.md"]
    end

    STATE --> STEP0
    STEP0 --> OUT0
    OUT0 --> STEP1A
    OUT0 --> STEP1B
    STEP1A --> OUT1
    STEP1B --> OUT1
    OUT1 -- "PHASE CHECKPOINT 1" --> STEP2A
    OUT1 -- "PHASE CHECKPOINT 1" --> STEP2B
    STEP2A --> OUT2
    STEP2B --> OUT2
    OUT2 -- "PHASE CHECKPOINT 2" --> STEP3A
    OUT2 -- "PHASE CHECKPOINT 2" --> STEP3B
    STEP3A --> OUT3
    STEP3B --> OUT3
    OUT3 -- "PHASE CHECKPOINT 3" --> STEP4A
    OUT3 -- "PHASE CHECKPOINT 3" --> STEP4B
    STEP4A --> OUT4
    STEP4B --> OUT4
    OUT4 -- "PHASE CHECKPOINT 4" --> STEP5
    STEP5 --> OUT5
```

Sources: [plugins/comprehensive-review/commands/full-review.md:42-60](), [plugins/comprehensive-review/commands/full-review.md:106-193](), [plugins/comprehensive-review/commands/full-review.md:191-193](), [plugins/comprehensive-review/commands/full-review.md:268-270](), [plugins/comprehensive-review/commands/full-review.md:328-330](), [plugins/comprehensive-review/commands/full-review.md:388-390]()

## Technical Implementation Details

### Agent Selection and Routing
The `full-review` command orchestrates various specialized agents by calling the `Task` tool with a specific `subagent_type`. For example, `code-reviewer` for code quality, `security-auditor` for security, and `performance-engineer` for performance. The orchestrator passes relevant context from previous phases to ensure a comprehensive analysis.

Title: Agent Invocation in `full-review`
```mermaid
graph TD
    A[full-review command] --> B{Phase 1: Code Quality & Architecture}
    B --> C1[Task: subagent_type: "code-reviewer"]
    B --> C2[Task: subagent_type: "architect-review"]
    C1 --> D1[Output: 01-quality-architecture.md]
    C2 --> D1
    D1 --> E{Phase 2: Security & Performance}
    E --> F1[Task: subagent_type: "security-auditor"]
    E --> F2[Task: subagent_type: "performance-engineer"]
    F1 --> G1[Output: 02-security-performance.md]
    F2 --> G1
    G1 --> H{Phase 3: Testing & Documentation}
    H --> I1[Task: subagent_type: "test-automator"]
    H --> I2[Task: subagent_type: "docs-architect"]
    I1 --> J1[Output: 03-testing-docs.md]
    I2 --> J1
    J1 --> K{Phase 4: Standards & DevOps}
    K --> L1[Task: subagent_type: "best-practices-expert"]
    K --> L2[Task: subagent_type: "devops-engineer"]
    L1 --> M1[Output: 04-standards-devops.md]
    L2 --> M1
    M1 --> N{Phase 5: Consolidation}
    N --> O1[Task: subagent_type: "general-purpose"]
    O1 --> P1[Output: 05-final-report.md]
```

Sources: [plugins/comprehensive-review/commands/full-review.md:106-167](), [plugins/comprehensive-review/commands/full-review.md:195-266](), [plugins/comprehensive-review/commands/full-review.md:275-326](), [plugins/comprehensive-review/commands/full-review.md:335-386]()

### Security Hardening Workflow
When the `--security-focus` flag is used, the orchestrator triggers the `security-auditor` with specific instructions for SAST, DAST, and secret detection. The `security-auditor` agent is explicitly invoked in Phase 2.

- **SAST**: Semgrep/SonarQube patterns. [plugins/security-scanning/commands/security-hardening.md:81]()
- **Secrets**: GitLeaks/TruffleHog patterns. [plugins/security-scanning/commands/security-hardening.md:84]()
- **Vulnerability Mapping**: Maps findings to OWASP Top 10, CWE weaknesses, and CVE exposures, assigning CVSS scores. [plugins/security-scanning/commands/security-hardening.md:86-87]()

Sources: [plugins/security-scanning/commands/security-hardening.md:69-93](), [plugins/comprehensive-review/commands/full-review.md:199-215]()

### Performance Profiling
The `performance-engineer` agent is invoked in Phase 2 to analyze performance. It is instructed to identify bottlenecks, analyze scalability, and review resource utilization. The `--performance-critical` flag enhances the depth of this analysis.

Sources: [plugins/comprehensive-review/commands/full-review.md:218-234](), [plugins/application-performance/commands/performance-optimization.md:76-93]()

## Reasoning Patterns

### Chain-of-Thought (CoT)
Review agents use advanced prompting patterns to ensure logical consistency, such as **Chain-of-Thought** and **Self-Consistency**. This is implicitly enforced by the detailed `prompt` instructions given to each `subagent_type` within the `Task` tool calls, which often require agents to "Analyze for:", "Evaluate for:", or "Identify:" specific criteria and then provide structured findings and recommendations.

Title: CoT Reasoning in Review
```mermaid
sequenceDiagram
    participant Agent as Review Agent
    participant Thought as Reasoning Chain
    participant Output as Final Finding
    
    Agent->>Thought: 1. Identify what we know (Code Context from 00-scope.md, 01-quality-architecture.md, etc.)
    Agent->>Thought: 2. Identify target (Specific review criteria, e.g., OWASP Top 10, performance bottlenecks)
    Agent->>Thought: 3. Choose formulas/patterns (e.g., SAST rules, architectural principles, testing best practices)
    Agent->>Thought: 4. Verify (Self-Correction, cross-referencing with other findings)
    Thought->>Output: Structured Finding + Fix Recommendation
```

Sources: [plugins/comprehensive-review/commands/full-review.md:117-137](), [plugins/comprehensive-review/commands/full-review.md:149-165](), [plugins/comprehensive-review/commands/full-review.md:209-215](), [plugins/comprehensive-review/commands/full-review.md:225-234](), [plugins/comprehensive-review/commands/full-review.md:280-284](), [plugins/comprehensive-review/commands/full-review.md:296-300]()

## Command Reference

### `full-review`
The primary command for comprehensive analysis.
- **Syntax**: `/comprehensive-review:full-review <target path or description> [--security-focus] [--performance-critical] [--strict-mode] [--framework react|spring|django|rails]`
- **Flags**:
    - `--security-focus`: Increases depth of security auditing. [plugins/comprehensive-review/commands/full-review.md:49]()
    - `--performance-critical`: Prioritizes latency and resource analysis. [plugins/comprehensive-review/commands/full-review.md:50]()
    - `--strict-mode`: Enforces tighter adherence to standards. [plugins/comprehensive-review/commands/full-review.md:51]()
    - `--framework <name>`: Contextualizes review for specific frameworks (e.g., React, Spring). [plugins/comprehensive-review/commands/full-review.md:52]()

Sources: [plugins/comprehensive-review/commands/full-review.md:1-63]()

## Success Criteria and Reporting

A review is considered successful when it produces a consolidated report in `.full-review/05-final-report.md` containing:
1. **Critical Vulnerabilities**: P0 issues requiring immediate fix. [plugins/comprehensive-review/commands/full-review.md:132]()
2. **Architectural Alignment**: Assessment of SOLID principles and component boundaries. [plugins/comprehensive-review/commands/full-review.md:153-159]()
3. **Actionable Fixes**: Every finding must include a specific fix recommendation with code example. [plugins/comprehensive-review/commands/full-review.md:134-135]()

The final report is generated in Phase 5 by a `general-purpose` agent that consolidates findings from all previous phases. [plugins/comprehensive-review/commands/full-review.md:392-408]()

Sources: [plugins/comprehensive-review/commands/full-review.md:171-185](), [plugins/comprehensive-review/commands/full-review.md:392-408]()

---

# Page: Legacy System Modernization

# Legacy System Modernization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/c4-architecture/commands/c4-architecture.md](plugins/c4-architecture/commands/c4-architecture.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/code-migrate.md](plugins/framework-migration/commands/code-migrate.md)
- [plugins/framework-migration/commands/deps-upgrade.md](plugins/framework-migration/commands/deps-upgrade.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/framework-migration/skills/dependency-upgrade/SKILL.md](plugins/framework-migration/skills/dependency-upgrade/SKILL.md)
- [plugins/framework-migration/skills/react-modernization/SKILL.md](plugins/framework-migration/skills/react-modernization/SKILL.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



This page documents the `legacy-modernize` command workflow, which orchestrates comprehensive legacy system modernization using the Strangler Fig pattern. This workflow enables gradual replacement of outdated components while maintaining continuous business operations through coordinated multi-agent execution.

**Sources:** [plugins/framework-migration/commands/legacy-modernize.md:1-5]()

## Workflow Overview

The legacy modernization workflow implements a five-phase approach that minimizes risk while maximizing modernization velocity. Each phase uses specialized agents with explicit context passing to ensure validated progress.

### Phase Execution Model

The following diagram maps the modernization phases to the specific code entities (subagents) responsible for each step.

```mermaid
graph TB
    subgraph "Phase 1: Assessment & Risk"
        P1A["legacy-modernizer<br/>(Step 1: System Analysis)"]
        P1B["architect-review<br/>(Step 2: Dependency Mapping)"]
        P1C["general-purpose<br/>(Step 3: Business Impact)"]
    end
    
    subgraph "Phase 2: Test Coverage"
        P2A["general-purpose<br/>(Step 4: Coverage Analysis)"]
        P2B["general-purpose<br/>(Step 5: Contract Testing)"]
        P2C["general-purpose<br/>(Step 6: Data Strategy)"]
    end
    
    subgraph "Phase 3: Migration Implementation"
        P3A["backend-architect<br/>(Step 7: Strangler Fig Setup)"]
        P3B["python-pro | golang-pro<br/>(Step 8: Component Modernization)"]
        P3C["security-auditor<br/>(Step 9: Security Hardening)"]
    end
    
    subgraph "Phase 4: Validation & Rollout"
        P4A["performance-engineer<br/>(Step 10: Performance Testing)"]
        P4B["deployment-engineer<br/>(Step 11: Progressive Rollout)"]
    end
    
    subgraph "Phase 5: Completion"
        P5A["legacy-modernizer<br/>(Step 12: Decommissioning)"]
        P5B["docs-architect<br/>(Step 13: Documentation)"]
    end
    
    P1A -->|"01-legacy-assessment.md"| P1B
    P1B -->|"02-dependency-map.md"| P1C
    P1C -->|"03-business-impact.md"| P2A
    
    P2A -->|"04-test-coverage.md"| P2B
    P2B -->|"05-contract-tests.md"| P2C
    P2C -->|"06-test-data-strategy.md"| P3A
    
    P3A -->|"07-infrastructure.md"| P3B
    P3B -->|"08-modernized-components.md"| P3C
    P3C -->|"09-security-hardening.md"| P4A
    
    P4A -->|"10-performance-report.md"| P4B
    P4B -->|"11-rollout-status.md"| P5A
    
    P5A -->|"12-decommission-plan.md"| P5B
```

**Sources:** [plugins/framework-migration/commands/legacy-modernize.md:66-260]()

## The Strangler Fig Pattern

The workflow is named after the strangler fig tree, which gradually envelops and replaces its host. This pattern enables both legacy and modern systems to coexist during transition.

### Pattern Implementation in Code

The orchestrator sets up the following components during Phase 3 to manage the coexistence of systems.

| Component | Implementation Detail | Code Reference |
|-----------|-----------------------|----------------|
| **Proxy Layer** | URL pattern-based routing | [plugins/framework-migration/commands/legacy-modernize.md:214-216]() |
| **Feature Flags** | Traffic percentage control | [plugins/framework-migration/commands/legacy-modernize.md:217-219]() |
| **Circuit Breaker** | Error threshold triggers | [plugins/framework-migration/commands/legacy-modernize.md:221-223]() |
| **Fallback** | Automatic route to legacy | [plugins/framework-migration/commands/legacy-modernize.md:224-226]() |

**Sources:** [plugins/framework-migration/commands/legacy-modernize.md:210-235]()

## Phase 1: Legacy Assessment and Risk Analysis

This phase analyzes the existing system to create a prioritized migration roadmap.

### Step 1: Comprehensive Legacy System Analysis
Uses `subagent_type: "legacy-modernizer"` to analyze the codebase at `$TARGET`. It documents technical debt, outdated dependencies, and architectural anti-patterns [plugins/framework-migration/commands/legacy-modernize.md:70-89]().

### Step 2: Dependency and Integration Mapping
Uses `subagent_type: "architect-review"` to create a dependency graph. It identifies internal module dependencies, external service integrations, and shared database schemas [plugins/framework-migration/commands/legacy-modernize.md:99-119]().

### Step 3: Business Impact and Risk Assessment
Uses `subagent_type: "general-purpose"` to prioritize components using a weighted scoring formula: `(Business Value x 0.4) + (Technical Risk x 0.3) + (Quick Win Potential x 0.3)` [plugins/framework-migration/commands/legacy-modernize.md:129-153]().

**Sources:** [plugins/framework-migration/commands/legacy-modernize.md:68-156]()

## Phase 2: Test Coverage Establishment

Before modernization begins, characterization tests are established to capture current behavior.

### Characterization Testing Strategy
The `test-automator` (invoked via `general-purpose`) focuses on creating a "safety net" [plugins/framework-migration/commands/legacy-modernize.md:188-195]().

- **Unit Tests:** Ensure tests pass before and after upgrade [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:214-222]().
- **Integration Tests:** Ensure the application renders and handles navigation without crashing [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:224-239]().
- **Visual Regression:** Use snapshots to ensure UI consistency [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:241-251]().

**Sources:** [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:212-251](), [plugins/framework-migration/commands/legacy-modernize.md:182-195]()

## Phase 3: Incremental Migration Implementation

This phase implements the actual modernization logic, often involving framework-specific migrations or automated transformations.

### Dependency Upgrade Analysis
The `DependencyAnalyzer` class automates the identification of upgrade opportunities across multiple ecosystems [plugins/framework-migration/commands/deps-upgrade.md:31-91]().

```mermaid
graph LR
    subgraph "DependencyAnalyzer"
        DA["_analyze_dependencies()"]
        NPM["npm outdated --json"]
        PIP["pip list --outdated --json"]
        CAT["_categorize_update()"]
    end

    DA --> NPM
    DA --> PIP
    NPM --> CAT
    PIP --> CAT
    CAT -->|"Major/Minor/Patch"| OUT["Analysis Report"]
```

### React Modernization Example
When modernizing frontend components, the system follows specific patterns:
- **Class to Hooks:** Migrating `Counter` class components to functional components with `useState` [plugins/framework-migration/skills/react-modernization/SKILL.md:41-86]().
- **Lifecycle Migration:** Mapping `componentDidMount` and `componentDidUpdate` to `useEffect` hooks with dependency arrays [plugins/framework-migration/skills/react-modernization/SKILL.md:88-159]().
- **Concurrent Features:** Adopting the React 18 `createRoot` API and `useTransition` for non-urgent updates [plugins/framework-migration/skills/react-modernization/SKILL.md:219-292]().

### Automated Transformations
The workflow utilizes `jscodeshift` for automated codemods, such as renaming unsafe lifecycle methods [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:168-182](). The `BreakingChangeDetector` class identifies specific risks in React (e.g., React 15 to 16 `PropTypes` move) and Webpack [plugins/framework-migration/commands/deps-upgrade.md:118-202]().

**Sources:** [plugins/framework-migration/skills/react-modernization/SKILL.md:41-292](), [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:168-182](), [plugins/framework-migration/commands/deps-upgrade.md:31-202]()

## Dependency Management

Modernization frequently requires major dependency upgrades. The system follows a staged strategy:

1. **Audit:** Identify current versions using `npm outdated` or `pip list --outdated` [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:36-51](), [plugins/framework-migration/commands/deps-upgrade.md:41-87]().
2. **Analysis:** Categorize updates into `major`, `minor`, or `patch` based on SemVer using `packaging.version` [plugins/framework-migration/commands/deps-upgrade.md:89-105]().
3. **Breaking Change Detection:** Scan changelogs for regex patterns like `BREAKING CHANGE:`, `removed`, or `deprecated` [plugins/framework-migration/commands/deps-upgrade.md:114-147]().
4. **Incremental Update:** Install updates one major version at a time and run validation tests [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:117-139]().

**Sources:** [plugins/framework-migration/skills/dependency-upgrade/SKILL.md:34-139](), [plugins/framework-migration/commands/deps-upgrade.md:15-161]()

## Execution State Management

The `legacy-modernize` command maintains state in `.legacy-modernize/state.json` to allow for pausing and resuming long-running migrations [plugins/framework-migration/commands/legacy-modernize.md:23-56]().

```json
{
  "target": "$ARGUMENTS",
  "status": "in_progress",
  "strategy": "parallel-systems",
  "current_step": 1,
  "current_phase": 1,
  "completed_steps": [],
  "files_created": [],
  "started_at": "ISO_TIMESTAMP",
  "last_updated": "ISO_TIMESTAMP"
}
```

**Sources:** [plugins/framework-migration/commands/legacy-modernize.md:40-56]()

## Configuration Options

The workflow supports different migration strategies via the `--strategy` flag [plugins/framework-migration/commands/legacy-modernize.md:1-4]().

| Strategy | Description | Default |
|----------|-------------|---------|
| `parallel-systems` | Coexistence of legacy and modern systems via proxy | Yes |
| `big-bang` | Full cutover of all components at once | No |
| `by-feature` | Migration organized by functional domains | No |
| `database-first` | Modernize data layer before application logic | No |
| `api-first` | Establish modern API contracts before implementation | No |

**Sources:** [plugins/framework-migration/commands/legacy-modernize.md:1-58]()

---

# Page: Data-Driven Feature Development

# Data-Driven Feature Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/conductor/agents/conductor-validator.md](plugins/conductor/agents/conductor-validator.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)
- [plugins/startup-business-analyst/.claude-plugin/plugin.json](plugins/startup-business-analyst/.claude-plugin/plugin.json)
- [plugins/startup-business-analyst/commands/business-case.md](plugins/startup-business-analyst/commands/business-case.md)
- [plugins/startup-business-analyst/commands/financial-projections.md](plugins/startup-business-analyst/commands/financial-projections.md)
- [plugins/startup-business-analyst/commands/market-opportunity.md](plugins/startup-business-analyst/commands/market-opportunity.md)

</details>



## Purpose and Scope

The Data-Driven Feature Development workflow orchestrates a comprehensive process for building and validating product features based on quantitative data insights, statistical experimentation, and continuous measurement. This workflow integrates data analysis, A/B testing infrastructure, analytics instrumentation, and post-launch assessment into a unified development process.

This workflow is distinct from [Full-Stack Feature Development](plugins/full-stack-orchestration/commands/full-stack-feature.md:1-20)(), which focuses on technical implementation across layers. Here, the emphasis is on hypothesis-driven development, experimental design, and data-validated product decisions. For infrastructure-focused deployments without experimental components, see the specialized backend and infrastructure plugins.

The workflow is supported by the `startup-business-analyst` plugin and related data engineering tools, providing specialized skills for market sizing [plugins/startup-business-analyst/commands/market-opportunity.md:1-249](), financial modeling [plugins/startup-business-analyst/commands/financial-projections.md:1-298](), and business case generation [plugins/startup-business-analyst/commands/business-case.md:1-300]().

Sources: [plugins/startup-business-analyst/commands/market-opportunity.md:1-249](), [plugins/startup-business-analyst/commands/financial-projections.md:1-298](), [plugins/startup-business-analyst/commands/business-case.md:1-300]()

## Workflow Architecture

The workflow transforms raw data insights into production-validated features through a multi-phase orchestration pattern. It leverages specialized agents to bridge the gap between business strategy and technical implementation.

### Natural Language to Code Entity Space Mapping
The following diagram illustrates how high-level business requirements are decomposed into specific code entities and technical tasks handled by the system's agents.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        Intent["'Build feature X and validate with A/B test'"]
    end

    subgraph "Orchestration Layer (Commands)"
        DDF["data-driven-feature command"]
    end

    subgraph "Code Entity Space (Implementation)"
        subgraph "Business Analysis"
            SA["startup-business-analyst plugin"]
            MarketOpp["market-opportunity command"]
            FinancialProj["financial-projections command"]
            BusinessCase["business-case command"]
        end
        
        subgraph "Technical Execution"
            BA["backend-architect agent"]
            FE["frontend-developer agent"]
            PerfEng["performance-engineer agent"]
        end

        subgraph "Infrastructure & Data"
            DE["data-engineer agent"]
            ObsEng["observability-engineer agent"]
        end
    end

    Intent --> DDF
    DDF --> SA
    DDF --> BA
    SA --> MarketOpp
    SA --> FinancialProj
    SA --> BusinessCase
    BA --> FE
    BA --> DE
    DE --> ObsEng
    ObsEng --> PerfEng
```

Sources: [plugins/data-engineering/commands/data-driven-feature.md:1-22432](), [plugins/startup-business-analyst/commands/market-opportunity.md:1-249](), [plugins/startup-business-analyst/commands/financial-projections.md:1-298](), [plugins/startup-business-analyst/commands/business-case.md:1-300]()

## Phase 1: Data Analysis and Hypothesis Formation

The workflow begins with rigorous hypothesis formulation. This phase establishes the statistical and financial foundation for the feature.

### Exploratory Data Analysis (EDA)
The process starts with an exploratory data analysis to understand existing user behavior, identify patterns, segment users, and calculate baseline metrics. This step also identifies potential data quality issues. The output is saved to `.data-driven-feature/01-eda-report.md`. [plugins/data-engineering/commands/data-driven-feature.md:69-93]()

### Business Hypothesis Development
Based on the EDA, business hypotheses are formulated. This involves defining clear success metrics, identifying target user segments, calculating minimum detectable effects, and estimating the expected ROI and business value. The output is saved to `.data-driven-feature/02-hypotheses.md`. [plugins/data-engineering/commands/data-driven-feature.md:95-122]()

### Statistical Experiment Design
A statistical experiment is designed, including calculating the required sample size for statistical power, defining control and treatment groups with randomization strategies, and planning for multiple testing corrections. The experiment type (A/B, multivariate, or bandit) and confidence level (e.g., 0.95) are configurable. The output is saved to `.data-driven-feature/03-experiment-design.md`. [plugins/data-engineering/commands/data-driven-feature.md:124-155]()

This phase concludes with a `PHASE CHECKPOINT 1` where user approval is required before proceeding. [plugins/data-engineering/commands/data-driven-feature.md:159-177]()

Sources: [plugins/data-engineering/commands/data-driven-feature.md:69-177]()

## Phase 2: Feature Architecture and Analytics Design

This phase designs the technical architecture that enables both feature functionality and comprehensive measurement.

### Feature Architecture Planning
The `backend-architect` agent designs the feature architecture, incorporating A/B testing capabilities. This includes defining feature flags, experiment configuration, and data collection mechanisms. The architecture document, saved to `.data-driven-feature/04-feature-architecture.md`, details how the feature will be built to support experimentation. [plugins/data-engineering/commands/data-driven-feature.md:181-208]()

### Analytics Instrumentation Design
The `data-engineer` agent designs the analytics instrumentation. This involves defining event schemas, data pipelines for real-time collection, and data validation rules. The goal is to ensure that all necessary metrics for evaluating the experiment are accurately captured. The output is saved to `.data-driven-feature/05-analytics-instrumentation.md`. [plugins/data-engineering/commands/data-driven-feature.md:210-237]()

### Feature Flag Implementation
The `backend-architect` implements the feature flags and experiment configuration. This involves writing code to control feature visibility for different user groups (control vs. treatment) and integrating with an A/B testing platform. The implementation details are summarized in `.data-driven-feature/06-feature-flag-implementation.md`. [plugins/data-engineering/commands/data-driven-feature.md:239-266]()

This phase concludes with a `PHASE CHECKPOINT 2` where user approval is required. [plugins/data-engineering/commands/data-driven-feature.md:270-288]()

Sources: [plugins/data-engineering/commands/data-driven-feature.md:181-288]()

## Phase 3: Implementation and Performance Baseline

Implementation proceeds with performance as a first-class requirement.

### Backend and Frontend Implementation
The `backend-architect` and `frontend-developer` agents implement the feature, ensuring that the feature flags and analytics instrumentation are correctly integrated. This includes developing API endpoints, business logic, data access layers, and user interface components. The implementation summaries are saved to `.data-driven-feature/07-backend-implementation.md` and `.data-driven-feature/08-frontend-implementation.md`. [plugins/data-engineering/commands/data-driven-feature.md:292-346]()

### Performance Profiling
The `performance-engineer` agent establishes baselines for critical user journeys [plugins/application-performance/commands/performance-optimization.md:69-83](). This includes:
- **Flame graphs** for CPU usage.
- **Heap dumps** for memory analysis.
- **Database query profiling** to identify slow paths [plugins/application-performance/commands/performance-optimization.md:80-89]().
The performance report is saved to `.data-driven-feature/09-performance-baseline.md`. [plugins/data-engineering/commands/data-driven-feature.md:348-375]()

### Security Hardening
The `security-auditor` agent performs a vulnerability scan (SAST/DAST) and identifies **OWASP Top 10** vulnerabilities before the feature is exposed to experiment traffic [plugins/security-scanning/commands/security-hardening.md:69-91](). The security report is saved to `.data-driven-feature/10-security-audit.md`. [plugins/data-engineering/commands/data-driven-feature.md:377-404]()

This phase concludes with a `PHASE CHECKPOINT 3` where user approval is required. [plugins/data-engineering/commands/data-driven-feature.md:408-426]()

Sources: [plugins/data-engineering/commands/data-driven-feature.md:292-426](), [plugins/application-performance/commands/performance-optimization.md:69-95](), [plugins/security-scanning/commands/security-hardening.md:69-91]()

## Phase 4: Launch and Experimentation

The launch phase executes a gradual rollout with continuous monitoring.

### Experiment Launch and Monitoring
The `deployment-engineer` launches the experiment, ensuring proper traffic allocation to control and treatment groups. The `observability-engineer` assesses the setup for distributed tracing with **OpenTelemetry** and log aggregation [plugins/application-performance/commands/performance-optimization.md:103-118](). This ensures that any degradation in **Core Web Vitals** (LCP, FID, CLS) is immediately detected [plugins/application-performance/commands/performance-optimization.md:143-152](). The monitoring report is saved to `.data-driven-feature/11-experiment-monitoring.md`. [plugins/data-engineering/commands/data-driven-feature.md:430-457]()

### Statistical Analysis
The `data-engineer` performs statistical analysis on the collected experiment data. This involves comparing metrics between control and treatment groups, calculating p-values, confidence intervals, and determining statistical significance. The statistical analysis report is saved to `.data-driven-feature/12-statistical-analysis.md`. [plugins/data-engineering/commands/data-driven-feature.md:459-486]()

### Decision and Rollout
Based on the statistical analysis, a decision is made to either roll out the feature to all users, iterate on the feature, or discard it. If approved, the `deployment-engineer` performs a full rollout. The decision and rollout plan are documented in `.data-driven-feature/13-decision-rollout.md`. [plugins/data-engineering/commands/data-driven-feature.md:488-515]()

This phase concludes with a `PHASE CHECKPOINT 4` where user approval is required. [plugins/data-engineering/commands/data-driven-feature.md:519-537]()

```mermaid
sequenceDiagram
    participant User as "User"
    participant DDF as "data-driven-feature command"
    participant EDA as "Exploratory Data Analysis"
    participant Hypo as "Business Hypothesis Development"
    participant ExpDes as "Statistical Experiment Design"
    participant Arch as "Feature Architecture Planning"
    participant Inst as "Analytics Instrumentation Design"
    participant FF as "Feature Flag Implementation"
    participant BE as "Backend Implementation"
    participant FE as "Frontend Implementation"
    participant Perf as "Performance Baseline"
    participant Sec as "Security Audit"
    participant ExpMon as "Experiment Launch & Monitoring"
    participant StatAn as "Statistical Analysis"
    participant DecRoll as "Decision & Rollout"

    User->>DDF: "/data-driven-feature 'new feature' --experiment-type ab"
    DDF->>EDA: "Task: Perform EDA"
    EDA-->>DDF: "01-eda-report.md"
    DDF->>Hypo: "Task: Formulate Hypotheses"
    Hypo-->>DDF: "02-hypotheses.md"
    DDF->>ExpDes: "Task: Design Experiment"
    ExpDes-->>DDF: "03-experiment-design.md"
    DDF->>User: "PHASE CHECKPOINT 1: Review Analysis & Design"
    User->>DDF: "Approve"
    DDF->>Arch: "Task: Design Feature Architecture"
    Arch-->>DDF: "04-feature-architecture.md"
    DDF->>Inst: "Task: Design Analytics Instrumentation"
    Inst-->>DDF: "05-analytics-instrumentation.md"
    DDF->>FF: "Task: Implement Feature Flags"
    FF-->>DDF: "06-feature-flag-implementation.md"
    DDF->>User: "PHASE CHECKPOINT 2: Review Architecture & Instrumentation"
    User->>DDF: "Approve"
    DDF->>BE: "Task: Implement Backend"
    BE-->>DDF: "07-backend-implementation.md"
    DDF->>FE: "Task: Implement Frontend"
    FE-->>DDF: "08-frontend-implementation.md"
    DDF->>Perf: "Task: Establish Performance Baseline"
    Perf-->>DDF: "09-performance-baseline.md"
    DDF->>Sec: "Task: Perform Security Audit"
    Sec-->>DDF: "10-security-audit.md"
    DDF->>User: "PHASE CHECKPOINT 3: Review Implementation & Quality"
    User->>DDF: "Approve"
    DDF->>ExpMon: "Task: Launch & Monitor Experiment"
    ExpMon-->>DDF: "11-experiment-monitoring.md"
    DDF->>StatAn: "Task: Perform Statistical Analysis"
    StatAn-->>DDF: "12-statistical-analysis.md"
    DDF->>DecRoll: "Task: Make Decision & Rollout"
    DecRoll-->>DDF: "13-decision-rollout.md"
    DDF->>User: "PHASE CHECKPOINT 4: Review Experiment Results & Final Decision"
    User->>DDF: "Approve"
    DDF->>User: "Data-driven feature development complete."
```

Sources: [plugins/data-engineering/commands/data-driven-feature.md:430-537]()

## Phase 5: Financial and Business Analysis

Post-launch, the `startup-business-analyst` evaluates the feature's impact on the startup's financial health.

### Financial Modeling
The `financial-projections` command can be used to update the 3-5 year financial model with revenue projections, cost structure, and cash flow analysis. It helps in understanding the impact of the new feature on key financial metrics like MRR, ARR, burn rate, and runway. [plugins/startup-business-analyst/commands/financial-projections.md:1-298]()

### Business Case Validation
The `business-case` command can be used to generate a comprehensive business case document, incorporating the validated market opportunity, solution, competitive landscape, and updated financial projections. This helps in validating the initial investment thesis and informing future strategic planning. [plugins/startup-business-analyst/commands/business-case.md:1-300]()

### Market Opportunity Re-evaluation
The `market-opportunity` command can be re-run to re-evaluate the Total Addressable Market (TAM), Serviceable Available Market (SAM), and Serviceable Obtainable Market (SOM) based on the new feature's performance and market reception. This provides updated insights for strategic planning and investor relations. [plugins/startup-business-analyst/commands/market-opportunity.md:1-249]()

Sources: [plugins/startup-business-analyst/commands/financial-projections.md:1-298](), [plugins/startup-business-analyst/commands/business-case.md:1-300](), [plugins/startup-business-analyst/commands/market-opportunity.md:1-249]()

## Success Criteria

| Category | Metric | Code Entity / Command |
| :--- | :--- | :--- |
| **Market** | SOM Capture Rate (2-5%) | `market-opportunity` [plugins/startup-business-analyst/commands/market-opportunity.md:116-118]() |
| **Finance** | LTV:CAC Ratio (> 3.0) | `financial-projections` [plugins/startup-business-analyst/commands/financial-projections.md:187-187]() |
| **Growth** | Net Dollar Retention (> 120%) | `financial-projections` [plugins/startup-business-analyst/commands/financial-projections.md:272-272]() |
| **Quality** | CVSS Severity Scores | `security-hardening` [plugins/security-scanning/commands/security-hardening.md:87-89]() |
| **Perf** | Core Web Vitals (LCP/FID) | `performance-optimization` [plugins/application-performance/commands/performance-optimization.md:149-149]() |

Sources: [plugins/startup-business-analyst/commands/market-opportunity.md:1-249](), [plugins/startup-business-analyst/commands/financial-projections.md:1-298](), [plugins/security-scanning/commands/security-hardening.md:69-91](), [plugins/application-performance/commands/performance-optimization.md:143-152]()

---

# Page: Git & PR Automation Workflow

# Git & PR Automation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/application-performance/.claude-plugin/plugin.json](plugins/application-performance/.claude-plugin/plugin.json)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/.claude-plugin/plugin.json](plugins/comprehensive-review/.claude-plugin/plugin.json)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/.claude-plugin/plugin.json](plugins/full-stack-orchestration/.claude-plugin/plugin.json)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/.claude-plugin/plugin.json](plugins/git-pr-workflows/.claude-plugin/plugin.json)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/.claude-plugin/plugin.json](plugins/multi-platform-apps/.claude-plugin/plugin.json)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)
- [plugins/tdd-workflows/.claude-plugin/plugin.json](plugins/tdd-workflows/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

The Git & PR Automation workflow, primarily driven by the `git-workflow` command, orchestrates a multi-agent process for managing the end-to-end lifecycle of code changes—from local development and quality analysis to automated Pull Request (PR) creation. This workflow enforces high-quality standards through automated testing, security scanning, and Conventional Commits compliance.

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:1-18]()

## Workflow Architecture

The workflow is implemented as a stateful orchestrator that manages transitions between five distinct phases. It utilizes a local state file (`.git-workflow/state.json`) to track progress and ensure persistence across sessions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["User Intent: 'Create a PR for my auth changes'"]
        CMD["/git-workflow main --conventional"]
    end

    subgraph "Code Entity Space"
        ORCH["git-workflow.md<br/>(Orchestrator)"]
        STATE[".git-workflow/state.json<br/>(State Management)"]
        CTX[".git-workflow/00-git-context.md<br/>(Git Context)"]
        
        subgraph "Phase 1: Analysis"
            CR_QUAL["code-reviewer<br/>(Quality Assessment)"]
            CR_BREAK["code-reviewer<br/>(Breaking Changes)"]
        end

        subgraph "Phase 2: Validation"
            TA_EXEC["general-purpose<br/>(Test Execution)"]
        end

        subgraph "Phase 3: Commit"
            PE_MSG["prompt-engineer<br/>(Message Generation)"]
        end

        subgraph "Phase 4: Remote"
            DE_PUSH["deployment-engineer<br/>(Push & Branching)"]
        end
    end

    REQ --> CMD
    CMD --> ORCH
    ORCH --> STATE
    ORCH --> CTX
    CTX --> CR_QUAL
    CR_QUAL --> CR_BREAK
    CR_BREAK --> TA_EXEC
    TA_EXEC --> PE_MSG
    PE_MSG --> DE_PUSH
```

**Figure 1: Natural Language to Code Entity Mapping**

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:6-78](), [plugins/git-pr-workflows/commands/git-workflow.md:42-63]()

## Detailed Phase Implementation

### Phase 1: Pre-Commit Review and Analysis
Before any commit is made, the workflow gathers context using `git status`, `git diff`, and `git log` [plugins/git-pr-workflows/commands/git-workflow.md:69-77](). It then dispatches two `code-reviewer` tasks:

1.  **Code Quality Assessment**: Analyzes uncommitted changes for style, security, performance, and error handling [plugins/git-pr-workflows/commands/git-workflow.md:83-116]().
2.  **Breaking Change Analysis**: Identifies API modifications, database schema changes, or dependency updates that require migration scripts [plugins/git-pr-workflows/commands/git-workflow.md:122-157]().

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:81-162]()

### Phase 2: Testing and Validation
The orchestrator invokes a `general-purpose` agent acting as a test automation expert [plugins/git-pr-workflows/commands/git-workflow.md:199-203](). 
- **Execution**: Runs unit, integration, and E2E tests [plugins/git-pr-workflows/commands/git-workflow.md:211-214]().
- **Coverage**: Generates metrics for statements, branches, and functions, specifically checking if tests cover the critical paths identified in Phase 1 [plugins/git-pr-workflows/commands/git-workflow.md:216-223]().

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:187-227]()

### Phase 3: Commit Message Generation
This phase enforces the [Conventional Commits](https://www.conventionalcommits.org/) specification. It uses a `prompt-engineer` subagent to generate the message based on the analyzed changes [plugins/git-pr-workflows/commands/git-workflow.md:48-60]().

| Type | Description |
| :--- | :--- |
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only changes |
| `perf` | A code change that improves performance |
| `refactor` | A code change that neither fixes a bug nor adds a feature |

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:48-60]()

### Phase 4: Branching and Push Operations
The `deployment-engineer` subagent manages the transition to the remote repository. It validates branch naming conventions—typically `(feature|bugfix|hotfix)/<ticket>-<desc>`—and ensures branch protection rules are respected [plugins/git-pr-workflows/commands/git-workflow.md:112-115]().

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:231-270]()

### Phase 5: Pull Request Creation
The final phase uses a `docs-architect` subagent to generate a comprehensive PR description in Markdown [plugins/git-pr-workflows/commands/git-workflow.md:77-81](). This description includes:
- Summary of changes.
- Test results and coverage deltas.
- Breaking change alerts.
- Links to related issues.

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:274-310]()

## Data Flow and State Management

The workflow is "context-aware," meaning each step reads from the output files generated by previous steps rather than relying on the LLM's short-term memory.

```mermaid
graph LR
    subgraph "Storage: .git-workflow/"
        S[state.json]
        C[00-git-context.md]
        R[01-code-review.md]
        B[02-breaking-changes.md]
        T[03-test-results.md]
    end

    subgraph "Subagents"
        CR["code-reviewer"]
        GP["general-purpose"]
    end

    C -- "Read by" --> CR
    CR -- "Writes" --> R
    R -- "Read by" --> CR
    CR -- "Writes" --> B
    B -- "Read by" --> GP
    GP -- "Writes" --> T
```

**Figure 2: File-Based Context Propagation**

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:12-13](), [plugins/git-pr-workflows/commands/git-workflow.md:135-139]()

## Advanced Git Integration

The workflow integrates with advanced Git skills defined in the `developer-essentials` plugin to handle complex repository states.

- **Git Bisect**: Used for finding commits that introduced bugs [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:67-98]().
- **Worktrees**: Allows the agent to work on multiple branches simultaneously without stashing [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:100-120]().
- **Interactive Rebase**: Employed to clean up commit history before PR submission [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:23-47]().

**Sources:** [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:1-310]()

## Configuration and Flags

The `git-workflow` command supports several flags to customize the automation behavior:

| Flag | Description |
| :--- | :--- |
| `--skip-tests` | Bypasses Phase 2 (Testing) [plugins/git-pr-workflows/commands/git-workflow.md:49]() |
| `--draft-pr` | Creates the PR as a draft on GitHub [plugins/git-pr-workflows/commands/git-workflow.md:50]() |
| `--no-push` | Completes local steps but does not push to remote [plugins/git-pr-workflows/commands/git-workflow.md:51]() |
| `--squash` | Squashes all commits into a single commit before pushing [plugins/git-pr-workflows/commands/git-workflow.md:52]() |
| `--conventional` | Strictly enforces Conventional Commits formatting [plugins/git-pr-workflows/commands/git-workflow.md:53]() |
| `--trunk-based` | Optimizes workflow for trunk-based development [plugins/git-pr-workflows/commands/git-workflow.md:54]() |

**Sources:** [plugins/git-pr-workflows/commands/git-workflow.md:1-65]()

---

# Page: Agent Teams & Parallel Workflows

# Agent Teams & Parallel Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/agent-teams/.claude-plugin/plugin.json](plugins/agent-teams/.claude-plugin/plugin.json)
- [plugins/agent-teams/README.md](plugins/agent-teams/README.md)
- [plugins/agent-teams/agents/team-debugger.md](plugins/agent-teams/agents/team-debugger.md)
- [plugins/agent-teams/agents/team-implementer.md](plugins/agent-teams/agents/team-implementer.md)
- [plugins/agent-teams/agents/team-lead.md](plugins/agent-teams/agents/team-lead.md)
- [plugins/agent-teams/agents/team-reviewer.md](plugins/agent-teams/agents/team-reviewer.md)
- [plugins/agent-teams/commands/team-debug.md](plugins/agent-teams/commands/team-debug.md)
- [plugins/agent-teams/commands/team-feature.md](plugins/agent-teams/commands/team-feature.md)
- [plugins/agent-teams/commands/team-review.md](plugins/agent-teams/commands/team-review.md)
- [plugins/agent-teams/commands/team-shutdown.md](plugins/agent-teams/commands/team-shutdown.md)
- [plugins/agent-teams/commands/team-spawn.md](plugins/agent-teams/commands/team-spawn.md)
- [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md](plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md)
- [plugins/agent-teams/skills/parallel-debugging/SKILL.md](plugins/agent-teams/skills/parallel-debugging/SKILL.md)
- [plugins/agent-teams/skills/parallel-feature-development/SKILL.md](plugins/agent-teams/skills/parallel-feature-development/SKILL.md)
- [plugins/agent-teams/skills/task-coordination-strategies/SKILL.md](plugins/agent-teams/skills/task-coordination-strategies/SKILL.md)
- [plugins/agent-teams/skills/team-communication-protocols/SKILL.md](plugins/agent-teams/skills/team-communication-protocols/SKILL.md)
- [plugins/agent-teams/skills/team-composition-patterns/SKILL.md](plugins/agent-teams/skills/team-composition-patterns/SKILL.md)
- [plugins/agent-teams/skills/team-composition-patterns/references/preset-teams.md](plugins/agent-teams/skills/team-composition-patterns/references/preset-teams.md)

</details>



The `agent-teams` plugin enables the orchestration of multi-agent teams to perform parallel operations such as code reviews, hypothesis-driven debugging, and coordinated feature development. It leverages Claude Code's experimental Agent Teams feature to spawn multiple specialized agents that collaborate within structured communication protocols and file ownership boundaries.

## Overview & Architecture

The system operates by spawning a `team-lead` or a user-driven coordinator to decompose complex tasks into parallelizable units. These units are then assigned to specialized agents (`team-reviewer`, `team-debugger`, `team-implementer`) based on the required tools and domain expertise.

### Key Components
*   **Team Lead**: Orchestrates the lifecycle, decomposes work, and synthesizes results [plugins/agent-teams/README.md:71]().
*   **Specialized Agents**: Focused workers with specific missions (e.g., `team-debugger` for evidence collection) [plugins/agent-teams/README.md:72-74]().
*   **Display Modes**: Teammates can run in `tmux` panes (recommended), `iterm2` tabs, or `in-process` [plugins/agent-teams/README.md:19-27]().

### Team Topology to Code Entity Mapping
The following diagram illustrates how natural language team roles map to specific agent definitions and toolsets within the codebase.

**Team Role to Agent Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R1["Code Reviewer"]
        R2["Bug Investigator"]
        R3["Feature Builder"]
        R4["Orchestrator"]
    end

    subgraph "Code Entity Space (plugins/agent-teams/agents/)"
        A1["team-reviewer.md"]
        A2["team-debugger.md"]
        A3["team-implementer.md"]
        A4["team-lead.md"]
    end

    subgraph "Tool Access (subagent_type)"
        T1["Read, Glob, Grep"]
        T2["Read, Write, Edit, Bash"]
    end

    R1 --> A1
    R2 --> A2
    R3 --> A3
    R4 --> A4

    A1 --> T2
    A2 --> T1
    A3 --> T2
    A4 --> T2
```
Sources: [plugins/agent-teams/README.md:67-75](), [plugins/agent-teams/skills/team-composition-patterns/SKILL.md:83-91]()

---

## The `/team-spawn` Command

The `/team-spawn` command is the primary entry point for initializing a team. It supports both pre-configured "Presets" for common workflows and "Custom" compositions for unique requirements.

### Preset Configurations
| Preset | Composition | Primary Use Case |
| :--- | :--- | :--- |
| `review` | 3x `team-reviewer` | Security, performance, and architecture audits [plugins/agent-teams/commands/team-spawn.md:28-32]() |
| `debug` | 3x `team-debugger` | Analysis of Competing Hypotheses (ACH) [plugins/agent-teams/commands/team-spawn.md:33-37]() |
| `feature` | 1x `team-lead`, 2x `team-implementer` | Parallel development with file boundaries [plugins/agent-teams/commands/team-spawn.md:38-42]() |
| `fullstack` | 1x `team-lead`, 3x `team-implementer` | UI, API, and Test layer implementation [plugins/agent-teams/commands/team-spawn.md:43-47]() |
| `research` | 3x `general-purpose` | Parallel codebase, web, and documentation research [plugins/agent-teams/commands/team-spawn.md:48-53]() |
| `security` | 4x `team-reviewer` | OWASP, Auth, Supply Chain, and Config audit [plugins/agent-teams/commands/team-spawn.md:54-58]() |
| `migration` | 1x `team-lead`, 2x `team-implementer`, 1x `team-reviewer` | Codebase migration or large refactor [plugins/agent-teams/commands/team-spawn.md:59-63]() |

### Implementation Workflow
When `/team-spawn` is invoked, it follows a three-phase lifecycle:
1.  **Pre-flight**: Verifies `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` [plugins/agent-teams/commands/team-spawn.md:12-14]().
2.  **Team Configuration**: Parses arguments to determine preset or custom composition [plugins/agent-teams/commands/team-spawn.md:16-21](). For custom teams, it prompts the user for size and role selection [plugins/agent-teams/commands/team-spawn.md:66-70]().
3.  **Team Creation**: Uses the `TeamCreate` tool to create the team and the `Agent` tool to spawn individual teammates with specified `subagent_type` and `prompt` [plugins/agent-teams/commands/team-spawn.md:72-80]().
4.  **Initial Setup**: Creates placeholder tasks for each teammate using `TaskCreate` and displays a summary [plugins/agent-teams/commands/team-spawn.md:82-87](). If the `--delegate` flag is set, it transitions to delegation mode [plugins/agent-teams/commands/team-spawn.md:88]().

Sources: [plugins/agent-teams/commands/team-spawn.md:1-106](), [plugins/agent-teams/README.md:45-52]()

---

## File Ownership & Conflict Avoidance

To prevent merge conflicts during parallel implementation, the `parallel-feature-development` skill enforces strict file ownership strategies.

### The Cardinal Rule
**One owner per file.** No file should be assigned to multiple implementers simultaneously [plugins/agent-teams/skills/parallel-feature-development/SKILL.md:60]().

### Ownership Strategies
*   **By Directory**: Assigning `src/api/` to Agent A and `src/components/` to Agent B [plugins/agent-teams/skills/parallel-feature-development/SKILL.md:21-29]().
*   **By Layer**: Assigning UI, Business Logic, and Data layers to separate agents [plugins/agent-teams/skills/parallel-feature-development/SKILL.md:44-54]().
*   **Interface Contracts**: For shared boundaries, the `team-lead` creates a read-only contract file (e.g., `types/auth-contract.ts`) that all agents import but none modify [plugins/agent-teams/skills/parallel-feature-development/SKILL.md:71-89]().

**File Ownership Data Flow**
```mermaid
graph TD
    TL["team-lead.md"] -- "Defines Contract" --> C["auth-contract.ts (Read-Only)"]
    TL -- "Assigns Dir: src/api" --> I1["team-implementer-1"]
    TL -- "Assigns Dir: src/ui" --> I2["team-implementer-2"]
    
    I1 -- "Imports" --> C
    I2 -- "Imports" --> C
    
    I1 -- "Writes" --> F1["src/api/auth.ts"]
    I2 -- "Writes" --> F2["src/ui/login.tsx"]
```
Sources: [plugins/agent-teams/skills/parallel-feature-development/SKILL.md:19-90](), [plugins/agent-teams/skills/task-coordination-strategies/SKILL.md:52-60]()

---

## Communication Protocols

Agents communicate using structured JSON messages. The `team-communication-protocols` skill defines how information is exchanged without overwhelming the team or the API.

### Message Types
*   **`message` (Direct)**: Used for 1:1 coordination, such as notifying a teammate that an API is ready [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:21-35]().
*   **`broadcast`**: Used only for critical blockers affecting the entire team. This is expensive as it sends N messages [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:36-51]().
*   **`shutdown_request`**: Initiates a graceful exit where the teammate saves state and responds with a `shutdown_response` [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:52-65]().

### Plan Approval Workflow
When a teammate is spawned in `plan_mode_required`, it must follow this sequence:
1.  Teammate explores code using read-only tools [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:81]().
2.  Teammate calls `ExitPlanMode`, triggering a `plan_approval_request` to the Lead [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:82]().
3.  Lead responds with `approve: true` or `approve: false` plus feedback [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:84-108]().

### Teammate Discovery
Teammates can discover each other by reading the team's configuration file located at `~/.claude/teams/{team-name}/config.json` [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:132-153](). This file contains a list of members with their `name`, `agentId`, and `agentType`. Communication should always use the `name` field for clarity and robustness [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:155]().

**Team Communication Flow**
```mermaid
graph TD
    User[User] -- "/team-spawn feature" --> Command[/team-spawn command]
    Command -- "TeamCreate" --> TeamConfig[~/.claude/teams/{team-name}/config.json]
    Command -- "Agent tool (team-lead)" --> Lead[team-lead agent]
    Command -- "Agent tool (team-implementer)" --> Impl1[team-implementer-1 agent]
    Command -- "Agent tool (team-implementer)" --> Impl2[team-implementer-2 agent]

    Lead -- "Reads config.json" --> TeamConfig
    Impl1 -- "Reads config.json" --> TeamConfig
    Impl2 -- "Reads config.json" --> TeamConfig

    Lead -- "TaskCreate (plan_mode_required)" --> Impl1
    Impl1 -- "Explores code (Read-only)" --> Codebase[Codebase]
    Impl1 -- "ExitPlanMode" --> Lead
    Lead -- "plan_approval_response (approve: true)" --> Impl1
    Impl1 -- "message (API ready)" --> Impl2
    Impl2 -- "message (UI ready)" --> Lead

    Lead -- "shutdown_request" --> Impl1
    Lead -- "shutdown_request" --> Impl2
    Impl1 -- "shutdown_response (approve: true)" --> Lead
    Impl2 -- "shutdown_response (approve: true)" --> Lead
    Lead -- "TeamDelete" --> TeamConfig
```
Sources: [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:1-120](), [plugins/agent-teams/README.md:53]()

---

## Specialized Workflows

### Hypothesis-Driven Debugging
The `team-debug` command utilizes the `parallel-debugging` skill, based on the Analysis of Competing Hypotheses (ACH) methodology.

1.  **Generation**: The lead generates N hypotheses about the root cause, covering different failure mode categories (Logic, Data, State, Integration, Resource, Environment) [plugins/agent-teams/skills/parallel-debugging/SKILL.md:21-69](). The number of hypotheses can be specified with `--hypotheses N` [plugins/agent-teams/commands/team-debug.md:13]().
2.  **Investigation**: Each `team-debugger` gathers evidence, citing `file:line` references [plugins/agent-teams/agents/team-debugger.md:63](). Evidence is categorized by strength (Direct, Correlational, Testimonial, Absence) and confidence levels are assigned [plugins/agent-teams/skills/parallel-debugging/SKILL.md:70-97]().
3.  **Arbitration**: Findings are categorized as Confirmed, Plausible, Falsified, or Inconclusive [plugins/agent-teams/skills/parallel-debugging/SKILL.md:103-109](). The root cause is determined by ranking confirmed hypotheses based on confidence, evidence, and causal chain strength [plugins/agent-teams/skills/parallel-debugging/SKILL.md:111-124]().

### Multi-Reviewer Code Review
The `team-review` command coordinates parallel analysis across dimensions:
*   **Security**: Vulnerabilities, auth, input validation [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:25]().
*   **Performance**: Query efficiency, memory, caching [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:26]().
*   **Architecture**: SOLID, coupling, patterns [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:27]().
*   **Testing**: Coverage, quality, edge cases [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:28]().
*   **Accessibility**: WCAG, ARIA, keyboard navigation [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:29]().

Findings are deduplicated: if two reviewers flag the same `file:line`, the findings are merged, and the higher severity rating is applied [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:45-52](). Severity is calibrated using predefined criteria (Critical, High, Medium, Low) [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:65-82](). A consolidated report is generated, summarizing findings by dimension and severity [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:84-127]().

Sources: [plugins/agent-teams/skills/parallel-debugging/SKILL.md:1-134](), [plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md:1-83](), [plugins/agent-teams/agents/team-debugger.md:1-84]()

---

# Page: Specialized Domain Guides

# Specialized Domain Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document provides an overview of the **specialized domain expertise** embedded within the `claude-code-workflows` system. Specialized domains represent areas requiring deep technical knowledge beyond general software development, including reverse engineering, LLM application development, Temporal workflow testing, .NET backend patterns, monorepo management, and advanced testing strategies.

This page covers the architecture, organization, and access patterns for specialized domain expertise. For multi-agent workflow orchestration using specialized agents, see [Multi-Agent Workflows](#5). For plugin installation and basic usage, see [Getting Started](#3).

**Sources:** [README.md:1-20](), [README.md:117-122]()

---

## What are Specialized Domains?

Specialized domains differ from general development in three key dimensions:

| Dimension | General Development | Specialized Domains |
|-----------|---------------------|---------------------|
| **Knowledge Depth** | Broad framework knowledge (React, Django, FastAPI) | Deep system internals (memory barriers, cache coherency, protocol reverse engineering) |
| **Learning Curve** | Weeks to months | Months to years |
| **Documentation** | Framework docs, Stack Overflow | Academic papers, RFCs, C4 architecture diagrams, hardware datasheets |
| **Error Impact** | Bugs, performance issues | Security vulnerabilities, hardware damage, data corruption, undefined behavior |
| **Tooling** | IDEs, debuggers, linters | Disassemblers, Temporal SDKs, specialized frameworks (LangGraph, Turborepo) |

**Specialized domains in this system:**

1.  **Reverse Engineering & Security Analysis** - Binary analysis, malware research, firmware security, protocol reverse engineering.
2.  **LLM Application Development** - RAG systems, prompt engineering, vector databases, AI evaluation frameworks.
3.  **Temporal Workflow Testing** - Distributed workflow orchestration, replay testing, event sourcing, deterministic validation.
4.  **.NET Backend Architecture** - Clean Architecture, Repository/Service patterns, EF Core vs Dapper, Result types.
5.  **Monorepo Management** - Turborepo/Nx optimization, caching strategies, affected detection, build graph analysis.
6.  **Advanced Testing Patterns** - E2E testing (Playwright), SQL optimization, debugging strategies, error handling patterns.
7.  **AI Image Generation** - MeiGen AI Design, MCP server setup, and multi-direction generation.
8.  **Brand Landing Page Generation** - Brand discovery, design system translation, visual feedback, and delivery bundle generation.

**Sources:** [README.md:1-20](), [.claude-plugin/marketplace.json:183-194](), [.claude-plugin/marketplace.json:200-211](), [.claude-plugin/marketplace.json:212-223](), [.claude-plugin/marketplace.json:224-235](), [.claude-plugin/marketplace.json:236-247](), [.claude-plugin/marketplace.json:248-259](), [.claude-plugin/marketplace.json:260-271]()

---

## Architecture of Specialized Domain Expertise

Specialized knowledge is organized into three layers following a progressive disclosure architecture to ensure token efficiency.

### Knowledge Layer to Code Entity Mapping
The following diagram bridges the conceptual "Natural Language Space" of specialized domains to the "Code Entity Space" of the repository.

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        UI["'Analyze this binary for vulnerabilities'"]
        UI2["'Generate a brand landing page'"]
    end

    subgraph "Code Entity Space (claude-code-workflows/)"
        subgraph "Layer 1: Agent Definitions (Always Loaded)"
            RE_A["plugins/security-scanning/agents/security-auditor.md"]
            BLP_A["plugins/brand-landingpage/agents/brand-designer.md"]
        end
        
        subgraph "Layer 2: Skills (Activated on Match)"
            SAST_S["plugins/security-scanning/skills/sast-configuration/skill.md"]
            BLP_S["plugins/brand-landingpage/skills/brand-discovery/skill.md"]
        end
        
        subgraph "Layer 3: Resources (Loaded on Demand)"
            RE_R["plugins/security-scanning/skills/sast-configuration/resources/sast_rules.md"]
            BLP_R["plugins/brand-landingpage/skills/brand-discovery/resources/interview_questions.md"]
        end
    end

    UI -->|"Matches Trigger"| RE_A
    RE_A -->|"Activates"| SAST_S
    SAST_S -->|"Fetches"| RE_R

    UI2 -->|"Matches Trigger"| BLP_A
    BLP_A -->|"Activates"| BLP_S
    BLP_S -->|"Fetches"| BLP_R
```

**Token Efficiency:**
-   **Layer 1 (Metadata):** Always loaded for discovery. [README.md:38-39]()
-   **Layer 2 (Instructions):** Core guidance loaded when activated by keywords. [README.md:38-39]()
-   **Layer 3 (Resources):** Examples and templates loaded only on explicit demand. [README.md:38-39]()

**Sources:** [README.md:38-39](), [plugins/security-scanning/agents/security-auditor.md:1-40](), [plugins/security-scanning/skills/sast-configuration/skill.md:1-30](), [plugins/security-scanning/skills/sast-configuration/resources/sast_rules.md:1-10](), [plugins/brand-landingpage/agents/brand-designer.md:1-40](), [plugins/brand-landingpage/skills/brand-discovery/skill.md:1-30](), [plugins/brand-landingpage/skills/brand-discovery/resources/interview_questions.md:1-10]()

---

## Domain Classification

The repository organizes its 80 focused plugins into specialized categories to facilitate discovery.

### Specialized Domain Orchestration Diagram
This diagram shows how specialized agents and commands from different files coordinate during a domain-specific task, specifically for the `brand-landingpage` plugin.

```mermaid
graph LR
    subgraph "Domain: Brand Landing Page Generation"
        BLP_CMD["plugins/brand-landingpage/commands/generate-landing-page.md"]
        BLP_AGENT["plugins/brand-landingpage/agents/brand-designer.md"]
        BLP_SKILL_DISC["plugins/brand-landingpage/skills/brand-discovery/skill.md"]
        BLP_SKILL_DESIGN["plugins/brand-landingpage/skills/design-system-translation/skill.md"]
        BLP_SKILL_FEEDBACK["plugins/brand-landingpage/skills/visual-feedback-loop/skill.md"]
        BLP_SKILL_DELIVERY["plugins/brand-landingpage/skills/delivery-bundle-generation/skill.md"]
    end

    subgraph "Domain: AI Image Generation"
        MEIGEN_AGENT["plugins/meigen-ai-design/agents/meigen-designer.md"]
        MEIGEN_SKILL_PROMPT["plugins/meigen-ai-design/skills/prompt-crafting/skill.md"]
    end

    BLP_CMD -->|"Initiates Workflow"| BLP_AGENT
    BLP_AGENT -->|"Executes"| BLP_SKILL_DISC
    BLP_SKILL_DISC -->|"Informs"| BLP_SKILL_DESIGN
    BLP_SKILL_DESIGN -->|"Requests Image Assets"| MEIGEN_AGENT
    MEIGEN_AGENT -->|"Uses"| MEIGEN_SKILL_PROMPT
    MEIGEN_AGENT -->|"Returns Assets"| BLP_SKILL_DESIGN
    BLP_SKILL_DESIGN -->|"Generates"| BLP_SKILL_FEEDBACK
    BLP_SKILL_FEEDBACK -->|"Refines"| BLP_SKILL_DESIGN
    BLP_SKILL_DESIGN -->|"Finalizes"| BLP_SKILL_DELIVERY
```

**Sources:** [.claude-plugin/marketplace.json:260-271](), [.claude-plugin/marketplace.json:248-259](), [plugins/brand-landingpage/commands/generate-landing-page.md:1-50](), [plugins/brand-landingpage/agents/brand-designer.md:1-40](), [plugins/brand-landingpage/skills/brand-discovery/skill.md:1-30](), [plugins/brand-landingpage/skills/design-system-translation/skill.md:1-30](), [plugins/brand-landingpage/skills/visual-feedback-loop/skill.md:1-30](), [plugins/brand-landingpage/skills/delivery-bundle-generation/skill.md:1-30](), [plugins/meigen-ai-design/agents/meigen-designer.md:1-40](), [plugins/meigen-ai-design/skills/prompt-crafting/skill.md:1-30]()

---

## Major Specialized Domain Categories

### .NET Backend Architecture & Patterns (6.1)
This guide provides comprehensive information on .NET backend development, focusing on architectural best practices and common patterns. It covers topics such as Clean Architecture, the Repository/Service patterns, and the strategic choice between EF Core and Dapper for data access. It also delves into implementing robust Result types for error handling and effective dependency injection strategies.
-   **For details, see [.NET Backend Architecture & Patterns](#6.1)**

### Temporal Workflow Testing Strategies (6.2)
This guide offers a complete overview of testing strategies for Temporal workflows, which are crucial for building reliable distributed systems. It details techniques for unit testing with time-skipping, integration testing with mocked activities, and replay testing to ensure workflow determinism and correctness.
-   **For details, see [Temporal Workflow Testing Strategies](#6.2)**

### Reverse Engineering & Security Analysis (6.3)
This technical guide explores methodologies for reverse engineering and security analysis. It covers firmware analysis, malware analysis, binary reverse engineering techniques, understanding and countering anti-reversing measures, and broader security research methodologies.
-   **For details, see [Reverse Engineering & Security Analysis](#6.3)**

### LLM Application Development & Prompt Engineering (6.4)
This guide focuses on building production-ready Large Language Model (LLM) applications. It includes detailed sections on Retrieval-Augmented Generation (RAG) systems, prompt optimization techniques, chain-of-thought patterns, state management with LangGraph, and metrics for evaluating AI performance.
-   **For details, see [LLM Application Development & Prompt Engineering](#6.4)**

### Monorepo Management & Build Optimization (6.5)
This technical guide addresses the complexities of managing monorepos. It covers architectural considerations with tools like Turborepo and Nx, strategies for caching, affected detection to optimize build times, and overall CI/CD optimization within a monorepo context.
-   **For details, see [Monorepo Management & Build Optimization](#6.5)**

### Advanced Testing Patterns (6.6)
This comprehensive guide covers advanced testing patterns to ensure software quality. It includes End-to-End (E2E) testing with frameworks like Playwright and Cypress, SQL optimization techniques, effective debugging strategies, robust error handling patterns, and advanced testing methodologies specific to Python.
-   **For details, see [Advanced Testing Patterns](#6.6)**

### MeiGen AI Image Generation (6.7)
This technical guide details the MeiGen AI Design plugin, focusing on AI-powered image generation. It covers the setup of the MCP server, configuration of various providers (MeiGen Cloud, ComfyUI, OpenAI-compatible APIs), gallery research, prompt crafting, and the implementation of parallel multi-direction image generation workflows.
-   **For details, see [MeiGen AI Image Generation](#6.7)**

### Brand Landing Page Generation (6.8)
This technical guide explains the `brand-landingpage` plugin, which automates the creation of brand landing pages. It details the brand discovery interview workflow, the translation of brand adjectives into Stitch design system parameters, implementing visual feedback loops, managing iteration patterns, and generating the final delivery bundle.
-   **For details, see [Brand Landing Page Generation](#6.8)**

---

## Summary: Specialized Domain Architecture

The specialized domain system provides:

1.  **Deep Expertise:** 185 specialized agents organized across 25 categories. [README.md:1-20]()
2.  **Token Efficiency:** Three-tier progressive disclosure (Metadata -> Instructions -> Resources). [README.md:38-39]()
3.  **Flexible Model Assignment:** Strategic use of Claude Opus for architecture/security and Sonnet for implementation. [README.md:1-20]()
4.  **Integration:** Specialized agents work seamlessly with 16 multi-agent orchestrators like `full-stack-orchestration`. [README.md:1-20]()

**Sources:** [README.md:1-20](), [README.md:38-39]()

---

# Page: .NET Backend Architecture & Patterns

# .NET Backend Architecture & Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/dotnet-contribution/README.md](plugins/dotnet-contribution/README.md)
- [plugins/dotnet-contribution/agents/dotnet-architect.md](plugins/dotnet-contribution/agents/dotnet-architect.md)
- [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md](plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md)
- [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs](plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs)
- [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs](plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs)
- [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/dapper-patterns.md](plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/dapper-patterns.md)
- [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/ef-core-best-practices.md](plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/ef-core-best-practices.md)

</details>



## Purpose and Scope

This guide provides comprehensive technical documentation for building production-grade .NET backend applications using C# 12+, ASP.NET Core 8+, Entity Framework Core, and Dapper. It covers architectural patterns, data access strategies, service layer design, dependency injection, caching, and testing practices implemented in the `dotnet-architect` agent and `dotnet-backend-patterns` skill.

Sources: [plugins/dotnet-contribution/README.md:1-8](), [plugins/dotnet-contribution/agents/dotnet-architect.md:7-12]()

## Clean Architecture Project Structure

The .NET backend follows Clean Architecture principles with clear separation of concerns across four layers: Domain, Application, Infrastructure, and API.

**Project Structure Diagram**

```mermaid
graph TB
    subgraph "Domain Layer [src/Domain/]"
        Entities["Entities/<br/>Product, Order"]
        Interfaces["Interfaces/<br/>IProductRepository"]
        ValueObjects["ValueObjects"]
        Exceptions["Exceptions"]
    end
    
    subgraph "Application Layer [src/Application/]"
        Services["Services/<br/>ProductService"]
        DTOs["DTOs/<br/>CreateProductRequest"]
        Validators["Validators/<br/>CreateProductRequestValidator"]
        AppInterfaces["Interfaces/<br/>IProductService"]
    end
    
    subgraph "Infrastructure Layer [src/Infrastructure/]"
        Data["Data/<br/>AppDbContext, Repositories"]
        EFRepo["EfCoreProductRepository"]
        DapperRepo["DapperProductRepository"]
        Caching["Caching/<br/>RedisCacheService"]
        DI["DependencyInjection/<br/>ServiceCollectionExtensions"]
    end
    
    subgraph "API Layer [src/Api/]"
        Controllers["Controllers/<br/>ProductsController"]
        Middleware["Middleware"]
        Program["Program.cs"]
    end
    
    Services --> Interfaces
    Services --> AppInterfaces
    EFRepo --> Interfaces
    DapperRepo --> Interfaces
    Controllers --> Services
    Program --> DI
    DI --> Services
    DI --> EFRepo
    DI --> DapperRepo
```

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:23-47]()

**Key Classes and Their Roles**

| Class | Layer | Purpose | File Reference |
|-------|-------|---------|----------------|
| `Product` | Domain | Entity representing product aggregate | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:479-493]() |
| `IProductRepository` | Domain | Repository contract | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:14-23]() |
| `IProductService` | Application | Service contract | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs:52-59]() |
| `ProductService` | Application | Business logic orchestration | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs:64-281]() |
| `DapperProductRepository` | Infrastructure | Dapper implementation | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:29-193]() |
| `EfCoreProductRepository` | Infrastructure | EF Core implementation | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:199-304]() |
| `AppDbContext` | Infrastructure | EF Core context | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:310-327]() |

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:1-523](), [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs:1-337]()

## Dependency Injection Patterns

ASP.NET Core's built-in DI container supports three service lifetimes: Scoped (per HTTP request), Singleton (application lifetime), and Transient (per injection). .NET 8+ introduces keyed services for conditional service resolution.

**Service Registration and Keyed Services**

```mermaid
graph LR
    subgraph "ServiceCollectionExtensions"
        AddApp["AddApplicationServices()"]
    end
    
    subgraph "Scoped"
        S1["IProductService → ProductService"]
        S2["IProductRepository → DapperProductRepository"]
    end
    
    subgraph "Singleton"
        SG1["ICacheService → RedisCacheService"]
    end
    
    subgraph "Keyed Services (.NET 8+)"
        K1["IPaymentProcessor 'stripe' → StripeProcessor"]
        K2["IPaymentProcessor 'paypal' → PayPalProcessor"]
    end
    
    AddApp --> S1
    AddApp --> S2
    AddApp --> SG1
    AddApp --> K1
    AddApp --> K2
```

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:49-100]()

**Configuration with IOptions Pattern**

| Pattern | Lifetime | Use Case | Code Example |
|---------|----------|----------|--------------|
| `IOptions<T>` | Singleton | Read once at startup | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:195-202]() |
| `IOptionsSnapshot<T>` | Scoped | Re-read per request | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:205-213]() |
| `IOptionsMonitor<T>` | Singleton | React to config changes | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:216-225]() |

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs:14-22](), [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:152-227]()

## Data Access Layer: Repository Pattern

The repository pattern abstracts data access with two implementations: `DapperProductRepository` for high-performance queries and `EfCoreProductRepository` for rich domain models with change tracking.

**Dapper vs EF Core Decision Matrix**

| Aspect | Dapper | EF Core |
| :--- | :--- | :--- |
| **Performance** | ~10x faster for simple queries | Good with optimization |
| **Control** | Full SQL control | Abstracted (LINQ) |
| **Learning curve** | Low (SQL) | Higher |
| **Change tracking** | None | Built-in |
| **Use Case** | Read-heavy, complex SQL, hot paths | Rich domain models, object graphs |

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/dapper-patterns.md:7-29]()

### Dapper Implementation Details

The `DapperProductRepository` class prioritizes performance with direct SQL execution and `CommandDefinition` for proper cancellation token support.

**Key Dapper Patterns**

| Pattern | Implementation | Code Reference |
|---------|---------------|----------------|
| Single query | `QueryFirstOrDefaultAsync<T>` | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:42-52]() |
| Dynamic query building | `DynamicParameters` + `StringBuilder` | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:66-126]() |
| Multi-result sets | `QueryMultipleAsync` | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:119-125]() |
| Multi-Mapping (Joins) | `QueryAsync<T1, T2, TR>` | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/dapper-patterns.md:181-207]() |

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:66-126](), [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/dapper-patterns.md:136-177]()

### EF Core Implementation Details

The `EfCoreProductRepository` leverages EF Core's query translation, change tracking, and navigation properties.

**Performance Optimization Patterns**

| Pattern | Implementation | Code Reference |
|---------|---------------|----------------|
| Read-only queries | `AsNoTracking()` | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/ef-core-best-practices.md:7-20]() |
| N+1 Prevention | `Include()` / `ThenInclude()` | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/ef-core-best-practices.md:43-64]() |
| Batch Updates | `ExecuteUpdateAsync()` (.NET 7+) | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/ef-core-best-practices.md:104-130]() |
| Compiled Queries | `EF.CompileAsyncQuery()` | [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/ef-core-best-practices.md:80-99]() |

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/repository-template.cs:308-360](), [plugins/dotnet-contribution/skills/dotnet-backend-patterns/references/ef-core-best-practices.md:1-130]()

## Service Layer Architecture

The service layer orchestrates business logic, validation, caching, and repository interactions using the Result pattern.

**Service Layer Component Interaction**

```mermaid
graph TB
    Service["ProductService"]
    Validator["IValidator<CreateProductRequest>"]
    Cache["ICacheService"]
    Repo["IProductRepository"]
    Logger["ILogger<ProductService>"]
    
    Service --> Validator
    Service --> Cache
    Service --> Repo
    Service --> Logger
    
    subgraph "Logic Flow"
        V["1. Validate"] --> C["2. Check Cache"]
        C --> R["3. Fetch Repo"]
        R --> S["4. Set Cache"]
    end
```

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs:49-281]()

### Result Pattern for Error Handling

The `Result<T>` type provides explicit success/failure states without throwing exceptions for business logic errors:

```csharp
public class Result<T>
{
    public bool IsSuccess { get; }
    public T? Value { get; }
    public string? Error { get; }
    public string? ErrorCode { get; }
    
    public static Result<T> Success(T value) => new(true, value, null, null);
    public static Result<T> Failure(string error, string? code = null) => new(false, default, error, code);
}
```

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs:27-47]()

## Multi-Level Caching Strategy

The caching architecture implements a hierarchy: L1 (in-memory), L2 (Redis distributed cache), L3 (database).

**Multi-Level Cache Flow**

```mermaid
sequenceDiagram
    participant S as ProductService
    participant L1 as IMemoryCache
    participant L2 as IDistributedCache (Redis)
    participant DB as Repository (SQL)
    
    S->>L1: TryGetValue()
    alt L1 Hit
        L1-->>S: Return Product
    else L1 Miss
        S->>L2: GetStringAsync()
        alt L2 Hit
            L2-->>S: Return JSON
            S->>L1: Set()
        else L2 Miss
            S->>DB: GetByIdAsync()
            DB-->>S: Return Entity
            S->>L2: SetStringAsync()
            S->>L1: Set()
        end
    end
```

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:480-551]()

## Async/Await Best Practices

Proper async/await usage is critical for scalability in .NET applications.

| Pattern | Correct Usage | Incorrect Usage |
|---------|--------------|-----------------|
| **Execution** | `await repository.GetAsync()` | `.Result` or `.GetAwaiter().GetResult()` |
| **Parallelism** | `Task.WhenAll(t1, t2)` | Sequential `await t1; await t2;` |
| **Hot Paths** | `ValueTask<T>` | Always allocating `Task<T>` |
| **Library Code** | `ConfigureAwait(false)` | Default context synchronization |

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:103-150](), [plugins/dotnet-contribution/agents/dotnet-architect.md:15-21]()

## Testing Patterns

The testing strategy includes unit tests with xUnit/Moq and integration tests with `WebApplicationFactory`.

**Unit Test Structure (Arrange-Act-Assert)**

```csharp
[Fact]
public async Task CreateProduct_WithValidRequest_ReturnsSuccess()
{
    // Arrange
    var request = new CreateProductRequest("Name", "SKU", 10.0m, 1);
    _mockRepo.Setup(r => r.GetBySkuAsync(It.IsAny<string>(), It.IsAny<CancellationToken>()))
             .ReturnsAsync((Product?)null);
             
    // Act
    var result = await _sut.CreateAsync(request);
    
    // Assert
    Assert.True(result.IsSuccess);
    _mockRepo.Verify(r => r.CreateAsync(It.IsAny<Product>(), It.IsAny<CancellationToken>()), Times.Once);
}
```

Sources: [plugins/dotnet-contribution/skills/dotnet-backend-patterns/SKILL.md:599-772](), [plugins/dotnet-contribution/skills/dotnet-backend-patterns/assets/service-template.cs:164-204]()

## Agent and Skill Usage

The `dotnet-architect` agent proactively assists with .NET backend development decisions and code reviews.

**Example Interactions**

```bash
# Design review
"Act as dotnet-architect and review this repository pattern for performance issues"

# Architecture decision
"Should I use EF Core or Dapper for a read-heavy product catalog with 100K items?"

# Implementation guidance
"Use dotnet-backend-patterns skill to implement multi-level caching with Redis"
```

Sources: [plugins/dotnet-contribution/README.md:36-66](), [plugins/dotnet-contribution/agents/dotnet-architect.md:126-136]()

---

# Page: Temporal Workflow Testing Strategies

# Temporal Workflow Testing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/accessibility-compliance/commands/accessibility-audit.md](plugins/accessibility-compliance/commands/accessibility-audit.md)
- [plugins/backend-development/agents/temporal-python-pro.md](plugins/backend-development/agents/temporal-python-pro.md)
- [plugins/backend-development/skills/temporal-python-testing/SKILL.md](plugins/backend-development/skills/temporal-python-testing/SKILL.md)
- [plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md](plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md)
- [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md](plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md)
- [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md](plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md)
- [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md](plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md)
- [plugins/backend-development/skills/workflow-orchestration-patterns/SKILL.md](plugins/backend-development/skills/workflow-orchestration-patterns/SKILL.md)
- [plugins/cicd-automation/agents/deployment-engineer.md](plugins/cicd-automation/agents/deployment-engineer.md)
- [plugins/cicd-automation/commands/workflow-automate.md](plugins/cicd-automation/commands/workflow-automate.md)
- [plugins/cicd-automation/skills/deployment-pipeline-design/references/advanced-strategies.md](plugins/cicd-automation/skills/deployment-pipeline-design/references/advanced-strategies.md)

</details>



## Purpose and Scope

This guide provides comprehensive testing strategies for Temporal workflows using the Python SDK. It covers three primary testing approaches: unit testing with `WorkflowEnvironment` and time-skipping, integration testing with mocked activities, and replay testing for determinism validation. The guide includes pytest configuration, local development setup, and CI/CD integration patterns.

For general Temporal workflow orchestration patterns, see [Workflow Orchestration Patterns](). For .NET backend testing patterns, see [.NET Backend Architecture & Patterns](). For broader testing approaches including E2E testing with Playwright/Cypress, see [Advanced Testing Patterns]().

**Sources:** [plugins/backend-development/skills/temporal-python-testing/SKILL.md:1-147]()

---

## Three-Tier Testing Architecture

Temporal testing employs a three-tier strategy optimized for different testing needs:

### Testing Strategy Overview
"Code Entity Space" mapping of Temporal testing components to their implementation classes.

```mermaid
graph TB
    subgraph "Tier 1: Unit Testing (Fast, Isolated)"
        WE["WorkflowEnvironment.start_time_skipping()"]
        AE["ActivityEnvironment()"]
        WT["Workflow Tests<br/>pytest fixtures"]
        AT["Activity Tests<br/>No Temporal server"]
        
        WE --> WT
        AE --> AT
    end
    
    subgraph "Tier 2: Integration Testing (Mocked Dependencies)"
        Worker["temporalio.worker.Worker"]
        MockAct["unittest.mock.Mock"]
        SigTest["@workflow.signal Handler"]
        ErrInj["ApplicationError(non_retryable=True)"]
        
        Worker --> MockAct
        Worker --> SigTest
        MockAct --> ErrInj
    end
    
    subgraph "Tier 3: Replay Testing (Determinism Validation)"
        Replayer["temporalio.worker.Replayer"]
        ProdHist["handle.fetch_history()"]
        RepTest["replayer.replay_workflow(history)"]
        CICD["GitHub Actions Workflow"]
        
        Replayer --> RepTest
        ProdHist --> RepTest
        RepTest --> CICD
    end
    
    Dev["Developer"] --> WE
    Dev --> AE
    Dev --> Worker
    
    CI["CI/CD Pipeline"] --> Worker
    CI --> Replayer
    
    Prod["Temporal Production Cluster"] --> ProdHist
```

**Testing Strategy Comparison**

| Test Type | Environment | Speed | Use Case | Coverage Target |
|-----------|-------------|-------|----------|-----------------|
| Unit | `WorkflowEnvironment` + `ActivityEnvironment` | Milliseconds | Workflow logic, activity logic | ≥80% code coverage |
| Integration | `Worker` + mocked activities | Seconds | Orchestration, error handling, signals | Critical paths |
| Replay | `Replayer` + production histories | Seconds | Determinism, backward compatibility | All workflow versions |

**Sources:** [plugins/backend-development/skills/temporal-python-testing/SKILL.md:19-32](), [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:5-10](), [plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md:5-10](), [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:5-22](), [plugins/backend-development/skills/temporal-python-testing/SKILL.md:128-144]()

---

## Unit Testing with WorkflowEnvironment

### Time-Skipping Test Environment

The `WorkflowEnvironment.start_time_skipping()` method creates a test environment where `workflow.sleep()` completes instantly, enabling month-long workflows to test in milliseconds.

### Time-Skipping Data Flow
"Natural Language Space" to "Code Entity Space" mapping for time-skipping mechanics.

```mermaid
sequenceDiagram
    participant Test as "pytest.mark.asyncio"
    participant Env as "temporalio.testing.WorkflowEnvironment"
    participant Worker as "temporalio.worker.Worker"
    participant WF as "@workflow.defn<br/>YourWorkflow"
    
    Test->>Env: await start_time_skipping()
    activate Env
    
    Test->>Worker: Worker(env.client, task_queue='test', workflows=[YourWorkflow])
    activate Worker
    
    Test->>Env: env.client.execute_workflow(YourWorkflow.run)
    Env->>WF: Start execution
    activate WF
    
    WF->>WF: await workflow.sleep(timedelta(days=30))
    Note over WF: Completes instantly via<br/>WorkflowEnvironment time-skipping
    
    WF->>Env: Return result
    deactivate WF
    
    Env->>Test: Result
    
    Test->>Worker: __aexit__ (cleanup)
    deactivate Worker
    
    Test->>Env: await env.shutdown()
    deactivate Env
```

**Basic Fixture Pattern**

The standard pytest fixture pattern creates a reusable time-skipping environment:

```python
import pytest
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker

@pytest.fixture
async def workflow_env():
    """Reusable time-skipping test environment"""
    env = await WorkflowEnvironment.start_time_skipping()
    yield env
    await env.shutdown()

@pytest.mark.asyncio
async def test_workflow_execution(workflow_env):
    """Test workflow with time-skipping"""
    async with Worker(
        workflow_env.client,
        task_queue="test-queue",
        workflows=[YourWorkflow],
        activities=[your_activity],
    ):
        result = await workflow_env.client.execute_workflow(
            YourWorkflow.run,
            "test-input",
            id="test-wf-id",
            task_queue="test-queue",
        )
        assert result == "expected-output"
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:11-39]()

**Time Control Methods**

| Method | Purpose | Implementation |
|--------|---------|---------|
| `workflow.sleep(timedelta)` | Auto-skipped delay | [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:51-74]() |
| `workflow_env.sleep(timedelta)` | Manual time advancement | [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:79-100]() |
| `workflow.now()` | Deterministic time | [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:111-118]() |

**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:5-100](), [plugins/backend-development/skills/temporal-python-testing/SKILL.md:87-115]()

### Testing Workflow Decision Logic

Workflows contain orchestration logic that should be thoroughly tested with branching conditions using `execute_workflow`:

```python
@pytest.mark.asyncio
async def test_workflow_branching(workflow_env):
    """Test different execution paths"""

    @workflow.defn
    class ConditionalWorkflow:
        @workflow.run
        async def run(self, condition: bool) -> str:
            if condition:
                return "path-a"
            return "path-b"

    async with Worker(
        workflow_env.client,
        task_queue="test",
        workflows=[ConditionalWorkflow],
    ):
        # Test true path
        result_a = await workflow_env.client.execute_workflow(
            ConditionalWorkflow.run,
            True,
            id="cond-wf-true",
            task_queue="test",
        )
        assert result_a == "path-a"

        # Test false path
        result_b = await workflow_env.client.execute_workflow(
            ConditionalWorkflow.run,
            False,
            id="cond-wf-false",
            task_queue="test",
        )
        assert result_b == "path-b"
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:102-141]()

### ActivityEnvironment for Isolated Activity Testing

Activities can be tested without workflows or Temporal server using `ActivityEnvironment`:

```python
from temporalio.testing import ActivityEnvironment

async def test_activity_basic():
    """Test activity without workflow context"""

    @activity.defn
    async def process_data(input: str) -> str:
        return input.upper()

    env = ActivityEnvironment()
    result = await env.run(process_data, "test")
    assert result == "TEST"
```
Key testing patterns:
- `ActivityEnvironment()`: Creates isolated activity context.
- `env.run(activity_func, args)`: Executes activity directly.
- `activity.heartbeat(i)`: Test progress reporting [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:169-182]().
- `activity.is_cancelled()`: Test cancellation handling [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:187-203]().
- `ApplicationError(non_retryable=True)`: Test error propagation [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:210-229]().

**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/unit-testing.md:143-229]()

---

## Integration Testing with Mocked Activities

### Activity Mocking Strategy

Integration tests verify workflow orchestration logic by mocking external dependencies within a `Worker`:

```python
import pytest
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker
from unittest.mock import Mock

@pytest.mark.asyncio
async def test_workflow_with_mocked_activity(workflow_env):
    """Mock activity to test workflow logic"""

    # Create mock activity
    mock_activity = Mock(return_value="mocked-result")

    @workflow.defn
    class WorkflowWithActivity:
        @workflow.run
        async def run(self, input: str) -> str:
            result = await workflow.execute_activity(
                process_external_data,
                input,
                start_to_close_timeout=timedelta(seconds=10),
            )
            return f"processed: {result}"

    async with Worker(
        workflow_env.client,
        task_queue="test",
        workflows=[WorkflowWithActivity],
        activities=[mock_activity],  # Use mock instead of real activity
    ):
        result = await workflow_env.client.execute_workflow(
            WorkflowWithActivity.run,
            "test-input",
            id="wf-mock",
            task_queue="test",
        )
        assert result == "processed: mocked-result"
        mock_activity.assert_called_once()
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md:9-49]()

### Error Injection Patterns

Test retry policies and business validation failures by injecting errors into mocked activities:

**Transient Failure (Retry) Pattern**

```python
@pytest.mark.asyncio
async def test_workflow_transient_errors(workflow_env):
    """Test retry logic with controlled failures"""

    attempt_count = 0

    @activity.defn
    async def transient_activity() -> str:
        nonlocal attempt_count
        attempt_count += 1

        if attempt_count < 3:
            raise Exception(f"Transient error {attempt_count}")
        return "success-after-retries"

    @workflow.defn
    class RetryWorkflow:
        @workflow.run
        async def run(self) -> str:
            return await workflow.execute_activity(
                transient_activity,
                start_to_close_timeout=timedelta(seconds=10),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(milliseconds=10),
                    maximum_attempts=5,
                    backoff_coefficient=1.0,
                ),
            )

    async with Worker(
        workflow_env.client,
        task_queue="test",
        workflows=[RetryWorkflow],
        activities=[transient_activity],
    ):
        result = await workflow_env.client.execute_workflow(
            RetryWorkflow.run,
            id="retry-wf",
            task_queue="test",
        )
        assert result == "success-after-retries"
        assert attempt_count == 3
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md:107-154]()

**Non-Retryable Error Pattern**

```python
@pytest.mark.asyncio
async def test_workflow_non_retryable_error(workflow_env):
    """Test handling of permanent failures"""

    @activity.defn
    async def validation_activity(input: dict) -> str:
        if not input.get("valid"):
            raise ApplicationError(
                "Invalid input",
                non_retryable=True,  # Don't retry validation errors
            )
        return "validated"

    @workflow.defn
    class ValidationWorkflow:
        @workflow.run
        async def run(self, input: dict) -> str:
            try:
                return await workflow.execute_activity(
                    validation_activity,
                    input,
                    start_to_close_timeout=timedelta(seconds=10),
                )
            except ApplicationError as e:
                return f"validation-failed: {e.message}"

    async with Worker(
        workflow_env.client,
        task_queue="test",
        workflows=[ValidationWorkflow],
        activities=[validation_activity],
    ):
        result = await workflow_env.client.execute_workflow(
            ValidationWorkflow.run,
            {"valid": False},
            id="validation-wf",
            task_queue="test",
        )
        assert "validation-failed" in result
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md:156-200]()

### Signal and Query Testing

Test workflow external interaction mechanisms by starting a workflow and interacting with its handle:

```python
@pytest.mark.asyncio
async def test_workflow_signals_and_queries(workflow_env):
    """Test workflow interaction via signals and queries"""

    @workflow.defn
    class SignalQueryWorkflow:
        def __init__(self):
            self.status = "pending"
            self.data = None

        @workflow.run
        async def run(self) -> str:
            await workflow.wait_condition(lambda: self.data is not None)
            self.status = "processed"
            return f"completed with {self.data}"

        @workflow.signal
        async def update_data(self, new_data: str):
            self.data = new_data

        @workflow.query
        def get_status(self) -> str:
            return self.status

    async with Worker(
        workflow_env.client,
        task_queue="test",
        workflows=[SignalQueryWorkflow],
    ):
        handle = await workflow_env.client.start_workflow(
            SignalQueryWorkflow.run,
            id="signal-query-wf",
            task_queue="test",
        )

        # Query initial state
        initial_status = await handle.query(SignalQueryWorkflow.get_status)
        assert initial_status == "pending"

        # Send signal to update data
        await handle.signal(SignalQueryWorkflow.update_data, "some-value")

        # Wait for workflow to complete
        result = await handle.result()
        assert result == "completed with some-value"

        # Query final state
        final_status = await handle.query(SignalQueryWorkflow.get_status)
        assert final_status == "processed"
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/integration-testing.md:303-358]()

---

## Replay Testing for Determinism Validation

### Determinism Requirements

Replay testing re-executes workflow code against recorded Event History to ensure code changes haven't introduced non-deterministic behavior.

**Deterministic Coding Rules:**
- ❌ Do not use `random.randint()` -> ✅ Use `workflow.random()` [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:82-98]().
- ❌ Do not use `datetime.now()` -> ✅ Use `workflow.now()` [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:100-118]().
- ❌ Do not make direct network calls -> ✅ Use `workflow.execute_activity()` [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:120-141]().

**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:5-141](), [plugins/backend-development/agents/temporal-python-pro.md:120-130]()

### Replay Mechanics

```python
from temporalio.worker import Replayer
from temporalio.client import Client

async def test_workflow_replay():
    """Test workflow against production history"""

    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Create replayer with current workflow code
    replayer = Replayer(
        workflows=[OrderWorkflow, PaymentWorkflow]
    )

    # Fetch workflow history from production
    handle = client.get_workflow_handle("order-123")
    history = await handle.fetch_history()

    # Replay history with current code
    await replayer.replay_workflow(history)
    # Success = deterministic, Exception = breaking change
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:25-49]()

**Exporting Production History:**
```python
from temporalio.client import Client

async def export_workflow_history(workflow_id: str, output_file: str):
    """Export workflow history for replay testing"""

    client = await Client.connect("production.temporal.io:7233")

    # Fetch workflow history
    handle = client.get_workflow_handle(workflow_id)
    history = await handle.fetch_history()

    # Save to file for replay testing
    with open(output_file, "wb") as f:
        f.write(history.SerializeToString())

    print(f"Exported history to {output_file}")
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:187-204]()

**Replaying from File:**
```python
from temporalio.worker import Replayer
from temporalio.api.history.v1 import History

async def test_replay_from_file():
    """Replay workflow from exported history file"""

    # Load history from file
    with open("workflow_histories/order-123.pb", "rb") as f:
        history = History.FromString(f.read())

    # Replay with current workflow code
    replayer = Replayer(workflows=[OrderWorkflow])
    await replayer.replay_workflow(history)
    # Success = safe to deploy
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/replay-testing.md:209-223]()

---

## Local Development Setup

### Docker Compose Configuration

A local Temporal server is required for integration testing:

```yaml
# docker-compose.yml
version: "3.8"

services:
  temporal:
    image: temporalio/auto-setup:1.26
    container_name: temporal-dev
    ports:
      - "7233:7233" # Temporal server
      - "8233:8233" # Web UI
    environment:
      - DB=postgresql
      - POSTGRES_USER=temporal
      - POSTGRES_PWD=temporal
      - POSTGRES_SEEDS=postgresql
      - DYNAMIC_CONFIG_FILE_PATH=config/dynamicconfig/development-sql.yaml
    depends_on:
      - postgresql

  postgresql:
    image: postgres:14-alpine
    container_name: temporal-postgres
    environment:
      - POSTGRES_USER=temporal
      - POSTGRES_PASSWORD=temporal
      - POSTGRES_DB=temporal
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  temporal-ui:
    image: temporalio/ui:2.33
    container_name: temporal-ui
    depends_on:
      - temporal
    environment:
      - TEMPORAL_ADDRESS=temporal:7233
      - TEMPORAL_CORS_ORIGINS=http://localhost:3000
    ports:
      - "8080:8080"

volumes:
  postgres_data:
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md:9-54]()

### pytest and Coverage Configuration

**pytest.ini Setup:**
```ini
# pytest.ini
[pytest]
asyncio_mode = auto
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*

# Markers for test categorization
markers =
    unit: Unit tests (fast, isolated)
    integration: Integration tests (require Temporal server)
    replay: Replay tests (require production histories)
    slow: Slow running tests

# Coverage settings
addopts =
    --verbose
    --strict-markers
    --cov=src
    --cov-report=term-missing
    --cov-report=html
    --cov-fail-under=80

# Async test timeout
asyncio_default_fixture_loop_scope = function
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md:157-184]()

**Coverage Settings (.coveragerc):**
```ini
# .coveragerc
[run]
source = src
omit =
    */tests/*
    */venv/*
    */__pycache__/*

[report]
exclude_lines =
    # Exclude type checking blocks
    if TYPE_CHECKING:
    # Exclude debug code
    def __repr__
    # Exclude abstract methods
    @abstractmethod
    # Exclude pass statements
    pass

[html]
directory = htmlcov
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md:279-301]()

**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md:1-301]()

### Shared Test Fixtures

Common fixtures should be defined in `tests/conftest.py` for session-wide and module-wide reuse:

```python
# tests/conftest.py
import pytest
from temporalio.testing import WorkflowEnvironment
from temporalio.client import Client

@pytest.fixture(scope="session")
def event_loop():
    """Provide event loop for async fixtures"""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def temporal_client():
    """Provide Temporal client connected to local server"""
    client = await Client.connect("localhost:7233")
    yield client
    await client.close()

@pytest.fixture(scope="module")
async def workflow_env():
    """Module-scoped time-skipping environment"""
    env = await WorkflowEnvironment.start_time_skipping()
    yield env
    await env.shutdown()

@pytest.fixture
def activity_env():
    """Function-scoped activity environment"""
    from temporalio.testing import ActivityEnvironment
    return ActivityEnvironment()

@pytest.fixture
async def test_worker(temporal_client, workflow_env):
    """Pre-configured test worker"""
    from temporalio.worker import Worker
    from src.workflows import OrderWorkflow, PaymentWorkflow
    from src.activities import process_payment, update_inventory

    return Worker(
        workflow_env.client,
        task_queue="test-queue",
        workflows=[OrderWorkflow, PaymentWorkflow],
        activities=[process_payment, update_inventory],
    )
```
**Sources:** [plugins/backend-development/skills/temporal-python-testing/resources/local-setup.md:189-235]()

---

## Summary of Testing Principles

| Principle | Description | Source |
|-----------|-------------|--------|
| **Time-Skipping** | Month-long workflows test in seconds via `WorkflowEnvironment`. | [plugins/backend-development/skills/temporal-python-testing/SKILL.md:139]() |
| **Mock Activities** | Isolate workflow logic from external dependencies in integration tests. | [plugins/backend-development/skills/temporal-python-testing/SKILL.md:140]() |
| **Replay Testing** | Validate determinism against production histories before deployment. | [plugins/backend-development/skills/temporal-python-testing/SKILL.md:141]() |
| **High Coverage** | Target ≥80% coverage for production workflows and activities. | [plugins/backend-development/skills/temporal-python-testing/SKILL.md:142]() |
| **Fast Feedback** | Unit tests run in milliseconds using `ActivityEnvironment`. | [plugins/backend-development/skills/temporal-python-testing/SKILL.md:143]() |

**Sources:** [plugins/backend-development/skills/temporal-python-testing/SKILL.md:137-144]()

---

# Page: Reverse Engineering & Security Analysis

# Reverse Engineering & Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/reverse-engineering/agents/firmware-analyst.md](plugins/reverse-engineering/agents/firmware-analyst.md)
- [plugins/reverse-engineering/agents/malware-analyst.md](plugins/reverse-engineering/agents/malware-analyst.md)
- [plugins/reverse-engineering/agents/reverse-engineer.md](plugins/reverse-engineering/agents/reverse-engineer.md)
- [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md](plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md)
- [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md](plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md)
- [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md](plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md)
- [plugins/reverse-engineering/skills/memory-forensics/SKILL.md](plugins/reverse-engineering/skills/memory-forensics/SKILL.md)
- [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md](plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md)

</details>



This page provides a comprehensive technical guide to reverse engineering and security analysis capabilities within the system. It covers three specialized agents (`firmware-analyst`, `reverse-engineer`, `malware-analyst`) and four advanced skills (`anti-reversing-techniques`, `memory-forensics`, `binary-analysis-patterns`, `protocol-reverse-engineering`) that provide deep expertise in analyzing firmware, binaries, malware, memory dumps, and network protocols.

For general security scanning and vulnerability detection, see [4.4](). For AI/ML security research and prompt injection analysis, see [6.4](). For code review and SAST analysis, see [5.5]().

## Reverse Engineering Agent Architecture

The reverse engineering domain implements three specialized Opus-tier agents, each with dedicated skills and tool proficiencies. All three agents use `model: opus` due to the critical nature of security analysis and the need for precise technical reasoning.

```mermaid
graph TB
    subgraph "Reverse Engineering Plugin"
        RE_PLUGIN["plugins/reverse-engineering/"]
    end
    
    subgraph "Agents - All Opus Tier"
        FA["firmware-analyst<br/>model: opus<br/>IoT, embedded systems<br/>hardware RE"]
        RE["reverse-engineer<br/>model: opus<br/>Binary analysis<br/>IDA/Ghidra/radare2"]
        MA["malware-analyst<br/>model: opus<br/>Defensive research<br/>Sandbox analysis"]
    end
    
    subgraph "Skills - Progressive Disclosure"
        ANTI["anti-reversing-techniques<br/>Anti-debug, VM detection<br/>Unpacking, obfuscation"]
        MEM["memory-forensics<br/>Volatility 3<br/>Process analysis, IOC extraction"]
        BIN["binary-analysis-patterns<br/>Disassembly patterns<br/>Control flow, decompilation"]
        PROTO["protocol-reverse-engineering<br/>Wireshark, Scapy<br/>Custom protocol documentation"]
    end
    
    subgraph "Tool Proficiencies"
        FIRMWARE["Firmware Tools<br/>binwalk v3, Ghidra<br/>QEMU, Firmadyne"]
        BINARY["Binary Tools<br/>IDA Pro, Binary Ninja<br/>x64dbg, radare2"]
        MALWARE["Malware Tools<br/>Cuckoo, Process Monitor<br/>YARA, FLOSS"]
        FORENSICS["Memory Tools<br/>Volatility 3<br/>WinPmem, LiME"]
        PROTOCOL["Network Tools<br/>Wireshark, tshark<br/>mitmproxy, Scapy"]
    end
    
    RE_PLUGIN --> FA
    RE_PLUGIN --> RE
    RE_PLUGIN --> MA
    
    FA --> ANTI
    FA --> BIN
    FA --> FIRMWARE
    
    RE --> BIN
    RE --> ANTI
    RE --> BINARY
    
    MA --> MEM
    MA --> ANTI
    MA --> PROTO
    MA --> MALWARE
    
    MEM --> FORENSICS
    PROTO --> PROTOCOL
```

**Sources:** [plugins/reverse-engineering/agents/firmware-analyst.md:1-6](), [plugins/reverse-engineering/agents/reverse-engineer.md:1-6](), [plugins/reverse-engineering/agents/malware-analyst.md:1-6]()

## Firmware Analysis Workflow

The `firmware-analyst` agent specializes in embedded systems security, IoT device analysis, and hardware reverse engineering. It supports firmware for Linux-based systems (OpenWrt, DD-WRT), RTOS (FreeRTOS, VxWorks, ThreadX), bare-metal microcontrollers, and proprietary embedded operating systems across ARM, MIPS, x86/x64, PowerPC, RISC-V, and 8-bit MCU architectures. [plugins/reverse-engineering/agents/firmware-analyst.md:11-36]()

### Firmware Extraction and Analysis Pipeline

```mermaid
graph LR
    subgraph "Phase 1: Acquisition"
        ACQ_SW["Software Methods<br/>wget firmware.bin<br/>UART console dd<br/>TFTP/HTTP extraction"]
        ACQ_HW["Hardware Methods<br/>UART access<br/>JTAG/SWD<br/>SPI flash dump<br/>Chip-off"]
    end
    
    subgraph "Phase 2: Identification"
        IDENT["Identification Tools<br/>file firmware.bin<br/>binwalk firmware.bin<br/>binwalk --entropy firmware.bin"]
        STRINGS["String Analysis<br/>strings -a firmware.bin<br/>grep password/key/secret"]
    end
    
    subgraph "Phase 3: Extraction"
        BINWALK["binwalk v3<br/>binwalk -eM firmware.bin<br/>Matryoshka mode<br/>Rust rewrite, faster"]
        FS_EXTRACT["Filesystem Extraction<br/>unsquashfs<br/>jefferson (JFFS2)<br/>ubireader (UBIFS)<br/>unyaffs (YAFFS)"]
    end
    
    subgraph "Phase 4: Analysis"
        FS_EXPLORE["Filesystem Analysis<br/>find . -name '*.conf'<br/>grep -r 'password'<br/>checksec --dir=./bin/"]
        GHIDRA["Binary Analysis<br/>Ghidra disassembly<br/>ARM:LE:32:v7<br/>MIPS:BE:32:default"]
        EMULATION["Emulation<br/>qemu-user-static<br/>Firmadyne<br/>chroot into rootfs"]
    end
    
    ACQ_SW --> IDENT
    ACQ_HW --> IDENT
    IDENT --> STRINGS
    IDENT --> BINWALK
    BINWALK --> FS_EXTRACT
    FS_EXTRACT --> FS_EXPLORE
    FS_EXPLORE --> GHIDRA
    FS_EXPLORE --> EMULATION
```

**Sources:** [plugins/reverse-engineering/agents/firmware-analyst.md:38-156]()

### Firmware Vulnerability Classes

The firmware analyst identifies common vulnerability patterns including authentication issues (hardcoded credentials, backdoor accounts, weak password hashing), command injection (unsafe `system()` calls with user input), memory corruption (buffer overflows, format strings, heap issues), and information disclosure (debug interfaces left enabled, verbose errors, exposed configuration files). [plugins/reverse-engineering/agents/firmware-analyst.md:158-202]()

| Vulnerability Class | Detection Method | Location in Code |
|---------------------|------------------|------------------|
| Hardcoded Credentials | `grep -r "password" .` in extracted filesystem | [plugins/reverse-engineering/agents/firmware-analyst.md:128-132]() |
| Command Injection | Pattern matching `sprintf(cmd, ..., user_input); system(cmd)` | [plugins/reverse-engineering/agents/firmware-analyst.md:170-176]() |
| Memory Corruption | `checksec --dir=./bin/` for missing protections | [plugins/reverse-engineering/agents/firmware-analyst.md:137-137]() |
| Debug Interfaces | Check for UART/JTAG accessibility | [plugins/reverse-engineering/agents/firmware-analyst.md:195-202]() |

**Sources:** [plugins/reverse-engineering/agents/firmware-analyst.md:120-202]()

### Firmware Emulation Setup

```mermaid
sequenceDiagram
    participant Analyst as firmware-analyst
    participant Binwalk as "binwalk v3"
    participant FS as "Extracted Filesystem"
    participant QEMU as "qemu-arm-static"
    participant Binary as "Target Binary"
    
    Analyst->>Binwalk: binwalk -eM firmware.bin
    Binwalk->>FS: Extract squashfs-root/
    
    Analyst->>QEMU: cp qemu-arm-static squashfs-root/usr/bin/
    Analyst->>FS: sudo chroot squashfs-root
    
    FS->>QEMU: /usr/bin/qemu-arm-static /bin/sh
    QEMU->>Binary: Execute ARM binaries
    Binary->>QEMU: Return results
    
    Note over Analyst,Binary: Alternatively: Firmadyne for full system emulation
    Analyst->>Binwalk: binwalk -eM --verbose firmware.bin
    Analyst->>Binary: Run via Firmadyne scripts
```

**Sources:** [plugins/reverse-engineering/agents/firmware-analyst.md:206-262]()

## Binary Reverse Engineering

The `reverse-engineer` agent provides expertise in binary analysis, disassembly, decompilation, and security research. It supports executable formats (PE, ELF, Mach-O, DEX), multiple architectures (x86, x86-64, ARM, ARM64, MIPS, RISC-V, PowerPC), and comprehensive toolchain proficiency including IDA Pro with Hex-Rays decompiler, Ghidra, radare2/rizin, Binary Ninja, and x64dbg. [plugins/reverse-engineering/agents/reverse-engineer.md:9-38]()

### Reverse Engineering Toolchain Architecture

```mermaid
graph TB
    subgraph "Static Analysis Layer"
        IDA["IDA Pro<br/>Hex-Rays decompiler<br/>FLIRT signatures"]
        GHIDRA["Ghidra<br/>NSA open-source<br/>Java/Python scripting"]
        RADARE["radare2/rizin<br/>r2pipe API<br/>Scriptable analysis"]
        BINJA["Binary Ninja<br/>Modern disassembler<br/>Clean Python API"]
    end
    
    subgraph "Dynamic Analysis Layer"
        X64DBG["x64dbg<br/>ScyllaHide plugin<br/>IAT reconstruction"]
        GDB["GDB/LLDB<br/>Native debuggers<br/>Python scripting"]
        FRIDA["Frida<br/>Dynamic instrumentation<br/>JavaScript API"]
        PIN["Intel PIN<br/>DynamoRIO<br/>Binary instrumentation"]
    end
    
    subgraph "Automation Layer"
        IDAPYTHON["IDAPython<br/>ida_bytes.patch_byte<br/>idautils.Functions"]
        GHIDRA_SCRIPT["Ghidra Scripting<br/>getFunctionManager<br/>createData"]
        R2PIPE["r2pipe<br/>Python API<br/>Automation"]
        PWNTOOLS["pwntools<br/>CTF toolkit<br/>Exploit dev"]
    end
    
    subgraph "Emulation Layer"
        QEMU["QEMU<br/>Full system emulation<br/>User-mode emulation"]
        UNICORN["Unicorn Engine<br/>CPU emulator<br/>Python/C API"]
        ANGR["angr<br/>Symbolic execution<br/>Path exploration"]
        TRITON["Triton<br/>Dynamic binary analysis<br/>SMT solving"]
    end
    
    IDA --> IDAPYTHON
    GHIDRA --> GHIDRA_SCRIPT
    RADARE --> R2PIPE
    
    X64DBG --> FRIDA
    GDB --> PWNTOOLS
    
    IDAPYTHON --> ANGR
    GHIDRA_SCRIPT --> UNICORN
    R2PIPE --> TRITON
```

**Sources:** [plugins/reverse-engineering/agents/reverse-engineer.md:41-76]()

### Binary Analysis Methodology

The reverse engineering agent follows a four-phase methodology:

1. **Reconnaissance**: File identification (`file`, `binwalk v3`), metadata extraction (`strings`, imports/exports), packer detection (Detect It Easy), initial triage. [plugins/reverse-engineering/agents/reverse-engineer.md:80-85]()
2. **Static Analysis**: Load into disassembler (IDA/Ghidra/Binary Ninja), identify entry points (`main()`, exports, callbacks), map program structure (functions, basic blocks, control flow), annotate code (rename functions, define structures), cross-reference analysis. [plugins/reverse-engineering/agents/reverse-engineer.md:87-93]()
3. **Dynamic Analysis**: Environment setup (isolated VM, network monitoring, API hooks), breakpoint strategy (entry points, API calls), trace execution (program behavior, API calls, memory access), input manipulation (test different inputs, observe behavior). [plugins/reverse-engineering/agents/reverse-engineer.md:95-100]()
4. **Documentation**: Function documentation (purpose, parameters, return values), data structure documentation (layouts, field meanings), algorithm documentation (pseudocode, flowcharts), findings summary (key discoveries, vulnerabilities, behaviors). [plugins/reverse-engineering/agents/reverse-engineer.md:102-107]()

**Sources:** [plugins/reverse-engineering/agents/reverse-engineer.md:80-107]()

## Binary Analysis Patterns

The `binary-analysis-patterns` skill provides comprehensive pattern recognition for disassembly, control flow analysis, and code reconstruction. It covers x86-64 and ARM assembly patterns, calling conventions, and common code idioms.

### x86-64 Calling Conventions

```mermaid
graph LR
    subgraph "System V AMD64 (Linux/macOS)"
        SYSV_ARGS["Arguments<br/>RDI RSI RDX RCX<br/>R8 R9 then stack"]
        SYSV_RET["Return: RAX<br/>RDX for 128-bit"]
        SYSV_CALLER["Caller-saved<br/>RAX RCX RDX RSI RDI<br/>R8-R11"]
        SYSV_CALLEE["Callee-saved<br/>RBX RBP R12-R15"]
    end
    
    subgraph "Microsoft x64 (Windows)"
        WIN_ARGS["Arguments<br/>RCX RDX R8 R9<br/>then stack"]
        WIN_SHADOW["Shadow space<br/>32 bytes on stack"]
        WIN_RET["Return: RAX"]
    end
    
    subgraph "ARM64 (AArch64)"
        ARM_ARGS["Arguments<br/>X0-X7"]
        ARM_RET["Return: X0<br/>X1 for 128-bit"]
        ARM_FP["Frame pointer: X29<br/>Link register: X30"]
    end
```

**Sources:** [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:38-101]()

### Control Flow and Loop Pattern Recognition

The skill identifies common control flow patterns in disassembled code:

| Pattern | Assembly Signature | Source Location |
|---------|-------------------|-----------------|
| `if (a == b)` | `cmp eax, ebx; jne skip_block` | [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:113-118]() |
| `for` loop | `xor ecx, ecx; loop_start: cmp ecx, [n]; jge loop_end; inc ecx; jmp loop_start` | [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:136-144]() |
| `while` loop | `jmp loop_check; loop_body: ...; loop_check: cmp eax, ebx; jl loop_body` | [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:146-152]() |
| Switch statement | `mov eax, [switch_var]; cmp eax, max_case; ja default_case; jmp [jump_table + eax*8]` | [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:163-168]() |
| Array access | `mov eax, [rbx + rcx*4]` (4-byte elements) | [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:184-186]() |
| Struct access | `mov eax, [rdi]; movzx eax, byte [rdi+4]; mov rax, [rdi+8]` | [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:212-216]() |

**Sources:** [plugins/reverse-engineering/skills/binary-analysis-patterns/SKILL.md:109-230]()

## Malware Analysis Methodology

The `malware-analyst` agent specializes in defensive malware research, threat intelligence, and incident response. It covers malware classification (file infectors, ransomware, trojans, worms, rootkits, bootkits, fileless malware, APT implants), sandbox analysis (Cuckoo, ANY.RUN, CAPE), and comprehensive IOC extraction. [plugins/reverse-engineering/agents/malware-analyst.md:9-22]()

### Malware Analysis Workflow

```mermaid
sequenceDiagram
    participant Analyst as malware-analyst
    participant Triage as "Phase 2: Triage"
    participant Static as "Phase 3: Static Analysis"
    participant Dynamic as "Phase 4: Dynamic Analysis"
    participant IOC as "IOC Extraction"
    
    Note over Analyst: Phase 1: Safe Handling (VM snapshot, isolated network)
    
    Analyst->>Triage: file sample.exe
    Analyst->>Triage: sha256sum sample.exe
    Triage->>Analyst: PE executable, x64
    
    Analyst->>Triage: FLOSS sample.exe
    Triage->>Analyst: Obfuscated strings extracted
    
    Analyst->>Triage: diec sample.exe
    Triage->>Analyst: UPX packer detected
    
    Analyst->>Static: Load in Ghidra
    Static->>Static: Identify WinMain/DllMain
    Static->>Static: Map execution flow
    Static->>Analyst: Network capabilities identified
    
    Analyst->>Dynamic: Start Process Monitor
    Analyst->>Dynamic: Start Wireshark
    Analyst->>Dynamic: Execute sample.exe
    
    Dynamic->>Dynamic: Monitor 5-10 minutes
    Dynamic->>Analyst: File created, Registry modified, Network traffic captured
    
    Analyst->>IOC: Extract indicators
    IOC->>Analyst: IPs, Domains, Mutexes, Hashes
```

**Sources:** [plugins/reverse-engineering/agents/malware-analyst.md:49-105]()

### Malware Persistence and Evasion Techniques

The malware analyst identifies common persistence mechanisms and evasion techniques:

**Persistence Mechanisms** (from [plugins/reverse-engineering/agents/malware-analyst.md:112-119]()):
- Registry Run keys: `HKCU/HKLM\Software\Microsoft\Windows\CurrentVersion\Run`
- Scheduled tasks: `schtasks`, Task Scheduler
- Services: `CreateService`, `sc.exe`
- WMI subscriptions: Event subscriptions for execution
- DLL/COM hijacking
- Startup folder: `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup`

**Evasion Techniques** (from [plugins/reverse-engineering/agents/malware-analyst.md:125-132]()):
- Anti-VM: CPUID checks, registry checks, timing anomalies
- Anti-debugging: `IsDebuggerPresent`, `NtQueryInformationProcess`
- Anti-sandbox: Sleep acceleration detection, mouse movement checks
- Packing: UPX, Themida, VMProtect, custom packers
- Obfuscation: String encryption, control flow flattening
- Process hollowing: Inject into legitimate process

**Sources:** [plugins/reverse-engineering/agents/malware-analyst.md:109-132]()

### YARA Rule Development

```mermaid
graph LR
    subgraph "YARA Rule Components"
        META["meta:<br/>description<br/>author<br/>date"]
        STRINGS["strings:<br/>$mz = hex signature<br/>$api = 'CreateProcess'<br/>$pattern = regex"]
        CONDITION["condition:<br/>$mz at 0<br/>and 2 of ($api*)<br/>and filesize < 1MB"]
    end
    
    subgraph "Rule Application"
        SCAN_MEMORY["Memory Scanning<br/>windows.yarascan<br/>--yara-rules rules.yar"]
        SCAN_DISK["Disk Scanning<br/>yara rules.yar /path"]
        SCAN_CUCKOO["Cuckoo Integration<br/>Automated scanning<br/>Post-analysis"]
    end
    
    META --> CONDITION
    STRINGS --> CONDITION
    
    CONDITION --> SCAN_MEMORY
    CONDITION --> SCAN_DISK
    CONDITION --> SCAN_CUCKOO
```

**Sources:** [plugins/reverse-engineering/agents/malware-analyst.md:206-222]()

## Memory Forensics with Volatility 3

The `memory-forensics` skill provides comprehensive memory acquisition and analysis using the Volatility 3 framework. It supports Windows, Linux, and macOS memory dumps with plugins for process analysis, network analysis, DLL/module analysis, memory injection detection, registry analysis, and file system artifacts. [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:6-9]()

### Volatility 3 Plugin Architecture

```mermaid
graph TB
    subgraph "Memory Acquisition"
        WIN_ACQ["Windows<br/>winpmem_mini_x64.exe<br/>DumpIt.exe"]
        LINUX_ACQ["Linux<br/>LiME: insmod lime.ko<br/>/dev/mem, /proc/kcore"]
        MAC_ACQ["macOS<br/>osxpmem<br/>MacQuisition"]
        VM_ACQ["Virtual Machines<br/>VMware: .vmem file<br/>VirtualBox: dumpvmcore"]
    end
    
    subgraph "Volatility 3 Core Plugins"
        PROCESS["Process Analysis<br/>windows.pslist<br/>windows.pstree<br/>windows.psscan"]
        NETWORK["Network Analysis<br/>windows.netscan<br/>windows.netstat"]
        DLL["DLL Analysis<br/>windows.dlllist<br/>windows.ldrmodules<br/>windows.modules"]
        INJECTION["Injection Detection<br/>windows.malfind<br/>windows.vadinfo<br/>windows.vadyarascan"]
        REGISTRY["Registry Analysis<br/>windows.registry.hivelist<br/>windows.registry.printkey"]
        FILES["File System<br/>windows.filescan<br/>windows.dumpfiles<br/>windows.mftscan"]
    end
    
    subgraph "Analysis Outputs"
        IOC_EXTRACT["IOC Extraction<br/>IP addresses<br/>File hashes<br/>Mutex names"]
        TIMELINE["Timeline Analysis<br/>windows.timeliner<br/>Event correlation"]
        YARA_SCAN["YARA Scanning<br/>Signature matching<br/>Malware detection"]
    end
    
    WIN_ACQ --> PROCESS
    LINUX_ACQ --> PROCESS
    MAC_ACQ --> PROCESS
    VM_ACQ --> PROCESS
    
    PROCESS --> IOC_EXTRACT
    NETWORK --> IOC_EXTRACT
    DLL --> INJECTION
    INJECTION --> YARA_SCAN
    REGISTRY --> TIMELINE
    FILES --> IOC_EXTRACT
```

**Sources:** [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:12-214]()

### Windows Memory Structure Analysis

The memory forensics skill analyzes key Windows data structures including `EPROCESS` (Executive Process) with its `ActiveProcessLinks` doubly-linked list, `UniqueProcessId` (PID), and pointer to `PEB` (Process Environment Block). The `PEB` contains critical fields like `BeingDebugged` (used for anti-debug checks), `ImageBaseAddress`, and `Ldr` pointer to loaded DLL data. [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:271-298]()

| Structure | Key Fields | Analysis Purpose | Source |
|-----------|------------|------------------|--------|
| `EPROCESS` | `ActiveProcessLinks`, `UniqueProcessId`, `Peb` | Process enumeration, hidden process detection | [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:274-286]() |
| `PEB` | `BeingDebugged`, `ImageBaseAddress`, `Ldr` | Anti-debug detection, module enumeration | [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:288-298]() |
| `MMVAD` | `VadFlags`, `FirstPrototypePte`, `FileObject` | Memory protection analysis, injection detection | [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:303-314]() |

**Sources:** [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:271-314]()

## Anti-Reversing Techniques

The `anti-reversing-techniques` skill provides comprehensive understanding of anti-debugging, anti-VM, code obfuscation, packing, and virtualization-based protection mechanisms. [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:14-16]()

### Anti-Debugging Detection Matrix

```mermaid
graph TB
    subgraph "Windows Anti-Debug Techniques"
        API["API-Based Detection<br/>IsDebuggerPresent<br/>CheckRemoteDebuggerPresent<br/>NtQueryInformationProcess"]
        PEB["PEB-Based Detection<br/>PEB.BeingDebugged<br/>PEB.NtGlobalFlag<br/>Heap flags 0x50000062"]
        TIMING["Timing-Based Detection<br/>RDTSC instruction<br/>QueryPerformanceCounter<br/>GetTickCount"]
        EXCEPTION["Exception-Based Detection<br/>SEH handler checks<br/>VEH vectored handlers<br/>INT3 exception eating"]
    end
    
    subgraph "Linux Anti-Debug Techniques"
        PTRACE["ptrace Self-Trace<br/>ptrace(PTRACE_TRACEME)<br/>Only one tracer allowed"]
        PROC["Process Status<br/>/proc/self/status<br/>TracerPid field"]
    end
    
    subgraph "Bypass Strategies"
        SCYLLA["ScyllaHide Plugin<br/>x64dbg integration<br/>Patch common checks"]
        HOOK["API Hooking<br/>LD_PRELOAD (Linux)<br/>Detours (Windows)"]
        PATCH["Manual Patching<br/>NOP instructions<br/>Modify return values"]
    end
    
    API --> SCYLLA
    PEB --> PATCH
    TIMING --> HOOK
    EXCEPTION --> PATCH
    
    PTRACE --> HOOK
    PROC --> PATCH
```

**Sources:** [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:39-201]()

### Unpacking and Virtualization-Based Protection

The skill covers identification and unpacking methodologies for common protectors:

**Common Packers** (from [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:9-20]()):
- UPX: Open source, LZMA-based.
- Themida/VMProtect: Commercial VM-based code virtualization.
- ASPack/PECompact: Compression packers.

**Manual Unpacking (ESP Trick)** (from [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:44-59]()):
1. Run to entry point (packer stub).
2. Follow ESP in dump after `PUSHAD`.
3. Set hardware breakpoint on access on `[ESP]`.
4. Run until execution breaks after `POPAD` (stack restored).
5. Find `JMP` to OEP (Original Entry Point) and use Scylla to fix imports.

**Code Virtualization Analysis** (from [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:86-121]()):
- Identify VM Entry (large function with loop).
- Map Handler Table (array of function pointers indexed by opcode).
- Lift bytecode to IR using tools like VMAttack, Triton, or NoVmp.

**Sources:** [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:7-161]()

### Advanced Anti-Disassembly Techniques

The `anti-reversing-techniques` skill also details advanced anti-disassembly tricks that obfuscate code flow and confuse analysis tools. These include:

- **Overlapping Instructions**: Where a jump lands in the middle of a multi-byte instruction, causing linear disassembly to show one path while execution takes another. For example, `eb 01` (JMP +1) followed by `e8` (start of CALL) and `58` (POP EAX). The `JMP` skips `e8`, executing `POP EAX` instead of the `CALL`. [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:168-179]()
- **Junk Byte Insertion**: Inserting bytes that are valid as part of a multi-byte encoding but are never executed, typically jumped over, to confuse disassemblers. [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:182-191]()
- **Self-Modifying Code**: Decrypting or modifying instruction bytes at runtime. Analysis involves setting memory write breakpoints on the code region to catch decryption, using tools like PIN or DynamoRIO to log executed instructions, and dumping memory after modification. [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:194-210]()
- **Return-Oriented Programming (ROP) as Obfuscation**: Using ROP chains not for exploitation but to replace direct `CALL`/`JMP` instructions with crafted stack frames and `RET` instructions, making control flow difficult to follow. [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:212-217]()

**Sources:** [plugins/reverse-engineering/skills/anti-reversing-techniques/references/advanced-techniques.md:164-220]()

## Protocol Reverse Engineering

The `protocol-reverse-engineering` skill covers network protocol analysis including traffic capture (Wireshark, tcpdump, mitmproxy), binary protocol dissection, and custom protocol documentation. [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:7-9]()

### Binary Protocol Structure Identification

The skill identifies common binary protocol patterns:

**Length-Prefixed Message** (from [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:168-175]()):
```c
struct Message {
    uint32_t length;      // Total message length
    uint16_t msg_type;    // Message type identifier
    uint8_t  flags;       // Flags/options
    uint8_t  payload[];   // Variable-length payload
};
```

**Type-Length-Value (TLV)** (from [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:177-182]()):
```c
struct TLV {
    uint8_t  type;        // Field type
    uint16_t length;      // Field length
    uint8_t  value[];     // Field data
};
```

**Python Protocol Parser Implementation** (from [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:196-224]()):
- Uses `struct.unpack(">4sHHI", data[:12])` to parse big-endian headers.
- Iteratively parses messages based on length fields.

**Sources:** [plugins/reverse-engineering/skills/protocol-reverse-engineering/SKILL.md:161-239]()

## Tool Ecosystem Integration

The reverse engineering agents integrate with a comprehensive toolchain spanning static analysis, dynamic analysis, emulation, and automation frameworks.

### Tool Proficiency Matrix

| Tool Category | Primary Tools | Agent Usage | Source |
|---------------|---------------|-------------|--------|
| Firmware Extraction | binwalk v3, jefferson, ubi_reader, sasquatch | `firmware-analyst` | [plugins/reverse-engineering/agents/firmware-analyst.md:206-214]() |
| Firmware Analysis | Ghidra, IDA Pro, Binary Ninja, radare2 | `firmware-analyst` | [plugins/reverse-engineering/agents/firmware-analyst.md:216-225]() |
| Firmware Emulation | QEMU, Firmadyne, EMUX, Unicorn | `firmware-analyst` | [plugins/reverse-engineering/agents/firmware-analyst.md:227-235]() |
| Binary Disassembly | IDA Pro + Hex-Rays, Ghidra, radare2/rizin, Binary Ninja | `reverse-engineer` | [plugins/reverse-engineering/agents/reverse-engineer.md:41-49]() |
| Binary Debugging | x64dbg, WinDbg, GDB, LLDB, OllyDbg | `reverse-engineer` | [plugins/reverse-engineering/agents/reverse-engineer.md:25-27]() |
| Malware Sandbox | Cuckoo Sandbox, ANY.RUN, Hybrid Analysis, CAPE | `malware-analyst` | [plugins/reverse-engineering/agents/malware-analyst.md:148-156]() |
| Malware Monitoring | Process Monitor, Wireshark, API Monitor, Regshot | `malware-analyst` | [plugins/reverse-engineering/agents/malware-analyst.md:158-166]() |
| Memory Forensics | Volatility 3, WinPmem, LiME, osxpmem | `memory-forensics` skill | [plugins/reverse-engineering/skills/memory-forensics/SKILL.md:12-66]() |

**Sources:** Multiple agent and skill files as cited in table.

## Security and Ethical Guidelines

All reverse engineering agents and skills operate strictly within authorized contexts. The documentation explicitly states appropriate use cases and prohibited activities across all agents.

**Authorized Use Cases:**
- Security research with proper authorization. [plugins/reverse-engineering/agents/reverse-engineer.md:154-161]()
- CTF competitions and educational challenges. [plugins/reverse-engineering/agents/reverse-engineer.md:157-157]()
- Malware analysis for defensive purposes. [plugins/reverse-engineering/agents/malware-analyst.md:7-7]()
- Incident response and forensics. [plugins/reverse-engineering/agents/malware-analyst.md:3-3]()

**Prohibited Activities:**
- Unauthorized access to systems. [plugins/reverse-engineering/agents/reverse-engineer.md:164-164]()
- Creating malware for malicious purposes. [plugins/reverse-engineering/agents/reverse-engineer.md:165-165]()
- Bypassing software licensing illegitimately. [plugins/reverse-engineering/agents/reverse-engineer.md:166-166]()
- Intellectual property theft. [plugins/reverse-engineering/agents/reverse-engineer.md:167-167]()

**Sources:** [plugins/reverse-engineering/agents/reverse-engineer.md:152-169](), [plugins/reverse-engineering/agents/malware-analyst.md:1-8](), [plugins/reverse-engineering/skills/anti-reversing-techniques/SKILL.md:6-12]()

---

# Page: LLM Application Development & Prompt Engineering

# LLM Application Development & Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/agent-orchestration/commands/multi-agent-optimize.md](plugins/agent-orchestration/commands/multi-agent-optimize.md)
- [plugins/llm-application-dev/.claude-plugin/plugin.json](plugins/llm-application-dev/.claude-plugin/plugin.json)
- [plugins/llm-application-dev/README.md](plugins/llm-application-dev/README.md)
- [plugins/llm-application-dev/agents/ai-engineer.md](plugins/llm-application-dev/agents/ai-engineer.md)
- [plugins/llm-application-dev/agents/prompt-engineer.md](plugins/llm-application-dev/agents/prompt-engineer.md)
- [plugins/llm-application-dev/commands/prompt-optimize.md](plugins/llm-application-dev/commands/prompt-optimize.md)
- [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md](plugins/llm-application-dev/skills/langchain-architecture/SKILL.md)
- [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md](plugins/llm-application-dev/skills/llm-evaluation/SKILL.md)
- [plugins/llm-application-dev/skills/prompt-engineering-patterns/SKILL.md](plugins/llm-application-dev/skills/prompt-engineering-patterns/SKILL.md)
- [plugins/llm-application-dev/skills/prompt-engineering-patterns/references/chain-of-thought.md](plugins/llm-application-dev/skills/prompt-engineering-patterns/references/chain-of-thought.md)
- [plugins/llm-application-dev/skills/prompt-engineering-patterns/scripts/optimize-prompt.py](plugins/llm-application-dev/skills/prompt-engineering-patterns/scripts/optimize-prompt.py)
- [plugins/llm-application-dev/skills/rag-implementation/SKILL.md](plugins/llm-application-dev/skills/rag-implementation/SKILL.md)
- [plugins/performance-testing-review/commands/ai-review.md](plugins/performance-testing-review/commands/ai-review.md)

</details>



## Purpose and Scope

This guide provides comprehensive technical documentation for building production-grade LLM applications, RAG systems, and AI agent architectures. It covers the specialized knowledge required to design, implement, optimize, and deploy LLM-powered systems at scale using modern frameworks like LangGraph and specialized embedding models.

**Covered Topics:**
- LLM application architecture and component design using LangChain 1.x and LangGraph
- RAG system implementation with vector databases (Pinecone, Qdrant, Weaviate)
- Advanced prompt engineering techniques (CoT, Few-shot, Constitutional AI)
- Agent frameworks and state management (StateGraph, Checkpointers)
- Production deployment patterns and evaluation metrics (BERTScore, ROUGE, LLM-as-Judge)

Sources: [plugins/llm-application-dev/README.md:1-26](), [plugins/llm-application-dev/agents/ai-engineer.md:7-12]()

---

## System Architecture Overview

### Agent and Component Structure

```mermaid
graph TB
    subgraph "LLM Application Development Plugin"
        AI_ENG["ai-engineer Agent<br/>(agents/ai-engineer.md)"]
        PROMPT_ENG["prompt-engineer Agent<br/>(agents/prompt-engineer.md)"]
        VEC_ENG["vector-database-engineer Agent<br/>(agents/vector-database-engineer.md)"]
        
        subgraph "Skills"
            LANGGRAPH["langchain-architecture<br/>StateGraph patterns"]
            RAG_SKILL["rag-implementation<br/>Hybrid search"]
            EVAL_SKILL["llm-evaluation<br/>Metrics & Benchmarking"]
            PROMPT_SKILL["prompt-engineering-patterns"]
        end
        
        subgraph "Scripts & Commands"
            OPT_SCRIPT["optimize-prompt.py<br/>PromptOptimizer class"]
            CMD_OPT["/llm-application-dev:prompt-optimize command"]
            CMD_AGENT["/llm-application-dev:langchain-agent command"]
        end
    end
    
    subgraph "LLM & Embedding Providers"
        ANTHROPIC["Anthropic<br/>Claude Opus 4.7/Sonnet 4.6/Haiku 4.5"]
        OPENAI["OpenAI<br/>GPT-5.4 / GPT-5-mini"]
        VOYAGE["Voyage AI<br/>voyage-3-large embeddings"]
    end
    
    subgraph "Infrastructure"
        VECTOR_DB["Vector Databases<br/>Pinecone, Qdrant, pgvector"]
        LANGCHAIN["LangChain 1.x / LangGraph"]
    end
    
    AI_ENG --> LANGGRAPH
    AI_ENG --> RAG_SKILL
    PROMPT_ENG --> PROMPT_SKILL
    PROMPT_SKILL --> OPT_SCRIPT
    CMD_OPT --> OPT_SCRIPT
    
    AI_ENG --> ANTHROPIC
    AI_ENG --> VOYAGE
    AI_ENG --> VECTOR_DB
    
    VEC_ENG --> VECTOR_DB
```

**Agent Responsibilities:**

| Agent | Model | Primary Focus | Key Capabilities |
|-------|-------|---------------|------------------|
| `ai-engineer` | inherit | Production LLM applications | LangGraph StateGraph, RAG, agent orchestration, LangSmith tracing |
| `prompt-engineer` | inherit | Prompt optimization | CoT, Tree-of-Thought, Constitutional AI, structured outputs |
| `vector-database-engineer` | inherit | Retrieval systems | HNSW/IVF tuning, embedding strategies, semantic search |

Sources: [plugins/llm-application-dev/README.md:28-48](), [plugins/llm-application-dev/agents/ai-engineer.md:1-5](), [plugins/llm-application-dev/agents/prompt-engineer.md:1-5]()

---

## LangGraph State Management

The system has migrated from deprecated LangChain 0.x patterns to **LangGraph 0.3+** for complex agent workflows.

### StateGraph Architecture

```mermaid
graph LR
    subgraph "LangGraph Workflow (RAGState)"
        START(("START"))
        RETRIEVE["retrieve node<br/>(retriever.ainvoke)"]
        GENERATE["generate node<br/>(llm.ainvoke)"]
        END(("END"))
    end

    subgraph "State Definition (TypedDict)"
        STATE["question: str<br/>context: List[Document]<br/>answer: str"]
    end

    START --> RETRIEVE
    RETRIEVE --> GENERATE
    GENERATE --> END
    
    RETRIEVE -.->|"Updates"| STATE
    GENERATE -.->|"Updates"| STATE
```

**Implementation Details:**
- **State Management:** Uses `TypedDict` or Pydantic for explicit state tracking [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:54-73]().
- **Persistence:** Uses `MemorySaver` checkpointers to allow agents to persist through failures and maintain thread-based memory [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:167-183]().
- **ReAct Pattern:** Implemented via `create_react_agent` for reasoning and tool use [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:108-112]().

Sources: [plugins/llm-application-dev/README.md:7-10](), [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:35-52]()

---

## RAG System Architecture

### Multi-Stage Retrieval Pipeline

The `ai-engineer` implements production RAG architectures focusing on hybrid search and reranking.

```mermaid
graph TB
    subgraph "Ingestion"
        DOCS["Documents"]
        SPLIT["RecursiveCharacterTextSplitter<br/>chunk_size=2000"]
        EMBED["VoyageAIEmbeddings<br/>voyage-3-large"]
        STORE["PineconeVectorStore"]
    end
    
    subgraph "Retrieval"
        QUERY["User Query"]
        MQ["MultiQueryRetriever<br/>(LLM expansion)"]
        HYBRID["EnsembleRetriever<br/>(BM25 + Vector)"]
    end
    
    subgraph "Post-Processing"
        COMPRESS["ContextualCompressionRetriever<br/>(LLMChainExtractor)"]
        RERANK["Cohere Rerank-3 / Cross-Encoder"]
    end
    
    DOCS --> SPLIT --> EMBED --> STORE
    QUERY --> MQ --> HYBRID
    STORE --> HYBRID
    HYBRID --> COMPRESS --> RERANK
```

**Key Retrieval Patterns:**
- **Hybrid Search:** Combines dense (semantic) and sparse (keyword BM25) retrieval using `EnsembleRetriever` with weighted fusion [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:137-155]().
- **Parent Document Retriever:** Stores small chunks for retrieval but returns large parent documents for better LLM context [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:190-216]().
- **Multi-Query:** Generates multiple perspectives of a query to improve recall [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:157-170]().

Sources: [plugins/llm-application-dev/skills/rag-implementation/SKILL.md:49-69](), [plugins/llm-application-dev/agents/ai-engineer.md:25-35]()

---

## Prompt Engineering & Optimization

### Optimization Framework (`PromptOptimizer`)

The `PromptOptimizer` class automates the iterative testing and refinement of prompts.

**Core Evaluation Loop:** [plugins/llm-application-dev/skills/prompt-engineering-patterns/scripts/optimize-prompt.py:104-162]()
1. **Parallel Evaluation:** Uses `ThreadPoolExecutor` to run `TestCase` inputs against a template [plugins/llm-application-dev/skills/prompt-engineering-patterns/scripts/optimize-prompt.py:34-71]().
2. **Metric Calculation:** Computes accuracy (word overlap), latency (p95), and token efficiency [plugins/llm-application-dev/skills/prompt-engineering-patterns/scripts/optimize-prompt.py:73-86]().
3. **Variation Generation:** Automatically tries 5 strategies: adding format instructions, step-by-step (CoT), verification steps, conciseness, and few-shot examples [plugins/llm-application-dev/skills/prompt-engineering-patterns/scripts/optimize-prompt.py:164-186]().

### Advanced Prompting Patterns

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Chain-of-Thought (CoT)** | "Let's approach this step-by-step..." | Improve reasoning for complex tasks [plugins/llm-application-dev/commands/prompt-optimize.md:61-65](). |
| **Tree-of-Thoughts** | Explore multiple solution paths (A, B, C) | Evaluate feasibility across different logic branches [plugins/llm-application-dev/commands/prompt-optimize.md:67-82](). |
| **Few-Shot Learning** | Dynamic example selection via semantic similarity | Provide in-context demonstrations for edge cases [plugins/llm-application-dev/skills/prompt-engineering-patterns/SKILL.md:176-193](). |
| **Constitutional AI** | Self-critique loop (Accuracy/Safety/Quality) | Automated self-correction and alignment [plugins/llm-application-dev/commands/prompt-optimize.md:106-124](). |
| **Structured Outputs** | Pydantic schema enforcement | Ensure reliable JSON parsing for downstream code [plugins/llm-application-dev/skills/prompt-engineering-patterns/SKILL.md:108-146](). |

Sources: [plugins/llm-application-dev/agents/prompt-engineer.md:17-48](), [plugins/llm-application-dev/commands/prompt-optimize.md:38-104]()

---

## AI Evaluation Metrics

The `llm-evaluation` skill provides a framework for measuring performance across three layers.

### Evaluation Suite Structure

```python
class EvaluationSuite:
    def __init__(self, metrics: list[Metric]):
        self.metrics = metrics

    async def evaluate(self, model, test_cases: list[dict]) -> dict:
        # Runs model.predict and applies metrics:
        # - Accuracy (Exact match)
        # - BLEU/ROUGE (N-gram overlap)
        # - BERTScore (Semantic similarity)
        # - Custom Groundedness (NLI-based check)
```
[plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:100-140]()

**Automated Metrics Implementation:**
- **Text Quality:** BLEU for translation, ROUGE for summarization, METEOR for semantic flow [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:22-33]().
- **RAG Specific:** MRR (Mean Reciprocal Rank) and NDCG for retrieval quality [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:41-47]().
- **LLM-as-Judge:** Uses stronger models (Claude 4.6 Opus) to grade outputs using `QualityRating` Pydantic models [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:246-255]().

Sources: [plugins/llm-application-dev/skills/llm-evaluation/SKILL.md:1-255]()

---

## Production Deployment Patterns

### Reliability & Performance
- **Semantic Caching:** Store embeddings of previous queries to return cached responses for similar intents [plugins/llm-application-dev/agents/ai-engineer.md:71]().
- **Durable Execution:** LangGraph checkpointers allow agents to resume from a specific node if a process crashes [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:42-45]().
- **Model Routing:** Strategies to route simple tasks to `GPT-5-mini` or `Claude Haiku 4.5` and complex tasks to `Opus 4.6` for cost optimization [plugins/llm-application-dev/agents/ai-engineer.md:22-23]().

### Observability
- **LangSmith Integration:** Standard for request/response logging, token tracking, and trace visualization [plugins/llm-application-dev/skills/langchain-architecture/SKILL.md:96-105]().
- **Evaluation Protocols:** 20-case testing protocol (10 typical, 5 edge, 3 adversarial, 2 out-of-scope) [plugins/llm-application-dev/commands/prompt-optimize.md:221-239]().

Sources: [plugins/llm-application-dev/agents/ai-engineer.md:67-76](), [plugins/llm-application-dev/README.md:21-26]()

---

# Page: Monorepo Management & Build Optimization

# Monorepo Management & Build Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/accessibility-compliance/.claude-plugin/plugin.json](plugins/accessibility-compliance/.claude-plugin/plugin.json)
- [plugins/api-scaffolding/.claude-plugin/plugin.json](plugins/api-scaffolding/.claude-plugin/plugin.json)
- [plugins/blockchain-web3/.claude-plugin/plugin.json](plugins/blockchain-web3/.claude-plugin/plugin.json)
- [plugins/business-analytics/.claude-plugin/plugin.json](plugins/business-analytics/.claude-plugin/plugin.json)
- [plugins/cicd-automation/.claude-plugin/plugin.json](plugins/cicd-automation/.claude-plugin/plugin.json)
- [plugins/cloud-infrastructure/.claude-plugin/plugin.json](plugins/cloud-infrastructure/.claude-plugin/plugin.json)
- [plugins/cloud-infrastructure/agents/service-mesh-expert.md](plugins/cloud-infrastructure/agents/service-mesh-expert.md)
- [plugins/developer-essentials/.claude-plugin/plugin.json](plugins/developer-essentials/.claude-plugin/plugin.json)
- [plugins/developer-essentials/agents/monorepo-architect.md](plugins/developer-essentials/agents/monorepo-architect.md)
- [plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md](plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md)
- [plugins/developer-essentials/skills/code-review-excellence/SKILL.md](plugins/developer-essentials/skills/code-review-excellence/SKILL.md)
- [plugins/developer-essentials/skills/debugging-strategies/SKILL.md](plugins/developer-essentials/skills/debugging-strategies/SKILL.md)
- [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md](plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md)
- [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md](plugins/developer-essentials/skills/error-handling-patterns/SKILL.md)
- [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md](plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md)
- [plugins/developer-essentials/skills/monorepo-management/SKILL.md](plugins/developer-essentials/skills/monorepo-management/SKILL.md)
- [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md](plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md)
- [plugins/documentation-generation/.claude-plugin/plugin.json](plugins/documentation-generation/.claude-plugin/plugin.json)

</details>



This page provides a technical guide to implementing and optimizing monorepo architectures using Turborepo, Nx, and pnpm workspaces. It covers repository structure, build pipeline configuration, caching strategies, dependency management, and CI/CD optimization for multi-package repositories.

For general development workflows and tooling, see [Developer Experience & Tooling](#4.7). For Git-specific branching strategies in monorepos, see [Git & PR Automation Workflow](#5.8).

## Monorepo Architecture Overview

A monorepo centralizes multiple packages and applications in a single repository, enabling code sharing, atomic changes, and consistent tooling across projects. The architecture consists of three core components: package managers (pnpm/npm/yarn), build orchestrators (Turborepo/Nx), and shared configuration packages.

### Code-to-Architecture Mapping

The following diagram bridges the high-level architecture to specific file entities found in a standard monorepo setup.

```mermaid
graph TB
    subgraph "Monorepo Root [Code Entity Space]"
        ROOT["package.json<br/>workspaces: ['apps/*', 'packages/*']"]
        TURBO["turbo.json<br/>pipeline definitions"]
        PNPM_CONFIG["pnpm-workspace.yaml<br/>package discovery"]
    end
    
    subgraph "apps/ [Natural Language Space]"
        WEB["web/<br/>Next.js application"]
        DOCS["docs/<br/>Documentation site"]
        API["api/<br/>Backend service"]
    end
    
    subgraph "packages/ [Shared Entities]"
        UI["ui/<br/>@repo/ui<br/>Shared components"]
        UTILS["utils/<br/>@repo/utils<br/>Helper functions"]
        TSCONFIG["tsconfig/<br/>@repo/tsconfig<br/>base.json"]
        CONFIG["config/<br/>@repo/config<br/>eslint-preset.js"]
    end
    
    ROOT --> WEB
    ROOT --> DOCS
    ROOT --> API
    ROOT --> UI
    ROOT --> UTILS
    ROOT --> TSCONFIG
    ROOT --> CONFIG
    
    WEB --> UI
    WEB --> UTILS
    WEB --> TSCONFIG
    DOCS --> UI
    DOCS --> TSCONFIG
    API --> UTILS
    API --> TSCONFIG
    
    TURBO --> WEB
    TURBO --> DOCS
    TURBO --> API
    TURBO --> UI
    TURBO --> UTILS
    
    PNPM_CONFIG --> ROOT
```

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:54-74]()

## Turborepo Pipeline Configuration

Turborepo orchestrates build tasks across packages using the `pipeline` configuration in `turbo.json`. Each task defines dependencies (`dependsOn`), outputs for caching, and execution parameters.

### Pipeline Task Definition

The pipeline specifies task relationships and caching behavior. Tasks use `^build` syntax to indicate dependencies on workspace dependencies' build outputs.

```mermaid
graph LR
    subgraph "turbo.json Pipeline [Code Entity]"
        BUILD["build<br/>dependsOn: ['^build']<br/>outputs: ['dist/**', '.next/**']"]
        TEST["test<br/>dependsOn: ['build']<br/>outputs: ['coverage/**']"]
        LINT["lint<br/>outputs: []<br/>cache: true"]
        TYPECHECK["type-check<br/>dependsOn: ['^build']<br/>outputs: []"]
        DEV["dev<br/>cache: false<br/>persistent: true"]
    end
    
    BUILD --> TEST
    BUILD --> TYPECHECK
    
    subgraph "Execution Order [System Behavior]"
        DEPS["1. Build workspace<br/>dependencies first"]
        CURR["2. Build current<br/>package"]
        VERIFY["3. Run tests and<br/>type checking"]
    end
    
    DEPS --> CURR
    CURR --> VERIFY
```

**Pipeline Configuration Structure:**

| Field | Purpose | Example |
|-------|---------|---------|
| `dependsOn` | Task prerequisites | `["^build"]` (dependencies first), `["build"]` (self) |
| `outputs` | Cached artifacts | `["dist/**", ".next/**", "!.next/cache/**"]` |
| `inputs` | Cache key inputs | `["src/**/*.tsx", "package.json"]` |
| `cache` | Enable caching | `true` (default), `false` for dev servers |
| `persistent` | Keep running | `true` for watch mode tasks |

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:78-104]()

### Task Execution and Caching Flow

```mermaid
sequenceDiagram
    participant CLI as "turbo run build"
    participant HASH as "Cache Hash<br/>Generator"
    participant LOCAL as "Local Cache<br/>.turbo/cache"
    participant REMOTE as "Remote Cache<br/>Vercel/Custom"
    participant EXEC as "Task Executor"
    
    CLI->>HASH: Generate cache key
    Note over HASH: Inputs: source files,<br/>dependencies, env vars
    
    HASH->>LOCAL: Check local cache
    alt Cache Hit (Local)
        LOCAL-->>CLI: Restore outputs
        Note over CLI: Build complete<br/>in milliseconds
    else Cache Miss (Local)
        HASH->>REMOTE: Check remote cache
        alt Cache Hit (Remote)
            REMOTE-->>LOCAL: Download artifacts
            LOCAL-->>CLI: Restore outputs
        else Cache Miss (Remote)
            HASH->>EXEC: Execute task
            EXEC->>EXEC: Run build
            EXEC-->>LOCAL: Store outputs
            EXEC-->>REMOTE: Upload artifacts
            EXEC-->>CLI: Build complete
        end
    end
```

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:78-104]()

## pnpm Workspaces Configuration

pnpm provides efficient dependency management through workspaces, content-addressable storage, and workspace protocol linking. The `pnpm-workspace.yaml` defines package locations, while `.npmrc` configures behavior.

### Workspace Setup and Dependency Resolution

```mermaid
graph TB
    subgraph "pnpm-workspace.yaml [Code Entity]"
        WORKSPACE["packages:<br/>- 'apps/*'<br/>- 'packages/*'<br/>- 'tools/*'"]
    end
    
    subgraph ".npmrc Configuration [Code Entity]"
        HOIST["shamefully-hoist=true<br/>Hoist dependencies to root"]
        PEERS["auto-install-peers=true<br/>Install peer deps automatically"]
        STRICT["strict-peer-dependencies=true<br/>Enforce peer version matching"]
        STORE["store-dir=~/.pnpm-store<br/>Global content-addressable store"]
    end
    
    subgraph "Dependency Types [Natural Language Space]"
        WORKSPACE_DEP["workspace:*<br/>Link to local package"]
        EXTERNAL["^1.2.3<br/>External package from registry"]
        PEER["peerDependencies<br/>Required by consumer"]
    end
    
    WORKSPACE --> WORKSPACE_DEP
    WORKSPACE --> EXTERNAL
    WORKSPACE --> PEER
    
    HOIST --> WORKSPACE_DEP
    PEERS --> PEER
    STORE --> EXTERNAL
```

**Dependency Management Commands:**

| Command | Purpose | Example |
|---------|---------|---------|
| `pnpm add --filter` | Install in specific package | `pnpm add react --filter @repo/ui` |
| `pnpm add -w` | Install in workspace root | `pnpm add -D eslint -w` |
| `pnpm -r` | Run in all packages | `pnpm -r build` |
| `pnpm --filter "..."` | Include dependencies | `pnpm --filter "...web" build` (builds web + deps) |
| `pnpm update -r` | Update all dependencies | `pnpm update -r` |

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:172-230]()

## Nx Configuration and Affected Detection

Nx provides advanced build orchestration with computation caching and affected project detection. The `nx.json` configuration defines targets, inputs, and caching strategies.

### Target Defaults and Named Inputs

```mermaid
graph TB
    subgraph "nx.json Configuration [Code Entity]"
        TARGETS["targetDefaults"]
        INPUTS["namedInputs"]
    end
    
    subgraph "targetDefaults [System Config]"
        BUILD["build:<br/>  dependsOn: ['^build']<br/>  inputs: ['production', '^production']<br/>  cache: true"]
        TEST["test:<br/>  inputs: ['default', '^production']<br/>  cache: true"]
        LINT["lint:<br/>  inputs: ['default', '{workspaceRoot}/.eslintrc.json']<br/>  cache: true"]
    end
    
    subgraph "namedInputs [System Config]"
        DEFAULT["default:<br/>  ['{projectRoot}/**/*', 'sharedGlobals']"]
        PRODUCTION["production:<br/>  ['default', '!{projectRoot}/**/?(*.)+(spec|test).[jt]s?(x)?(.snap)']"]
        SHARED["sharedGlobals:<br/>  ['{workspaceRoot}/tsconfig.base.json']"]
    end
    
    TARGETS --> BUILD
    TARGETS --> TEST
    TARGETS --> LINT
    
    INPUTS --> DEFAULT
    INPUTS --> PRODUCTION
    INPUTS --> SHARED
    
    BUILD --> PRODUCTION
    TEST --> DEFAULT
    TEST --> PRODUCTION
    LINT --> DEFAULT
```

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:251-280]()

### Affected Project Detection

Nx analyzes the Git diff to determine which projects are affected by changes, enabling selective builds and tests.

```mermaid
graph LR
    subgraph "Change Detection [Git Space]"
        GIT["Git Diff<br/>base=main<br/>head=HEAD"]
        FILES["Changed Files:<br/>- packages/ui/Button.tsx<br/>- apps/web/pages/index.tsx"]
    end
    
    subgraph "Dependency Graph Analysis [System Space]"
        GRAPH["Project Graph:<br/>web → ui<br/>docs → ui<br/>api → utils"]
        AFFECTED["Affected Projects:<br/>- @repo/ui (direct change)<br/>- web (depends on ui)<br/>- docs (depends on ui)"]
    end
    
    subgraph "Selective Execution [CLI Commands]"
        BUILD["nx affected:build<br/>--base=main"]
        TEST["nx affected:test<br/>--base=origin/main"]
        SKIP["Skip:<br/>- api (no changes)<br/>- utils (no changes)"]
    end
    
    GIT --> FILES
    FILES --> GRAPH
    GRAPH --> AFFECTED
    AFFECTED --> BUILD
    AFFECTED --> TEST
    AFFECTED --> SKIP
```

**Affected Commands:**

```bash
# Build only affected projects
nx affected:build --base=main

# Test affected projects since last commit
nx affected:test --base=HEAD~1

# Visualize affected projects
nx graph
```

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:285-300]()

## Shared Configuration Packages

Monorepos centralize configuration in shared packages to ensure consistency across applications. TypeScript configs, ESLint presets, and build tools are distributed as workspace dependencies.

### TypeScript Configuration Hierarchy

```mermaid
graph TB
    subgraph "packages/tsconfig/ [Code Entity Space]"
        BASE["base.json<br/>compilerOptions:<br/>  strict: true<br/>  esModuleInterop: true<br/>  moduleResolution: 'bundler'"]
        REACT["react.json<br/>extends: './base.json'<br/>compilerOptions:<br/>  jsx: 'react-jsx'<br/>  lib: ['ES2022', 'DOM']"]
        NODE["node.json<br/>extends: './base.json'<br/>compilerOptions:<br/>  lib: ['ES2022']<br/>  module: 'NodeNext'"]
    end
    
    subgraph "Application Configs [Natural Language Space]"
        WEB["apps/web/tsconfig.json<br/>extends: '@repo/tsconfig/react.json'<br/>include: ['src']"]
        API["apps/api/tsconfig.json<br/>extends: '@repo/tsconfig/node.json'<br/>include: ['src']"]
        DOCS["apps/docs/tsconfig.json<br/>extends: '@repo/tsconfig/react.json'<br/>include: ['src']"]
    end
    
    BASE --> REACT
    BASE --> NODE
    REACT --> WEB
    NODE --> API
    REACT --> DOCS
```

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:306-321]()

## Shared UI Component Package

Shared packages enable code reuse across applications while maintaining modularity. The `package.json` uses the `exports` field to define the public API.

```mermaid
graph TB
    subgraph "packages/ui/ [Code Entity]"
        SRC["src/<br/>button.tsx<br/>input.tsx<br/>index.ts"]
        PKG["package.json<br/>name: '@repo/ui'<br/>exports: { '.': './dist/index.js' }"]
        DIST["dist/<br/>button.js<br/>input.js<br/>index.js<br/>index.d.ts"]
    end
    
    subgraph "Build Process [System Tooling]"
        TSUP["tsup src/index.ts<br/>--format esm,cjs<br/>--dts"]
    end
    
    subgraph "Consumers [Natural Language Space]"
        WEB["apps/web:<br/>import { Button } from '@repo/ui'"]
        DOCS["apps/docs:<br/>import { Input } from '@repo/ui'"]
    end
    
    SRC --> TSUP
    TSUP --> DIST
    PKG --> WEB
    PKG --> DOCS
    DIST --> WEB
    DIST --> DOCS
```

**Example `package.json` for a shared library:**

```json
{
  "name": "@repo/ui",
  "version": "0.0.0",
  "private": true,
  "main": "./dist/index.js",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "import": "./dist/index.js",
      "types": "./dist/index.d.ts"
    },
    "./button": {
      "import": "./dist/button.js",
      "types": "./dist/button.d.ts"
    }
  },
  "scripts": {
    "build": "tsup src/index.ts --format esm,cjs --dts"
  }
}
```

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:133-164]()

## Git Workflows in Monorepos

Maintaining a clean Git history is critical for monorepo management, especially when dealing with complex branch merges and bug investigations.

### Automated Bisect for Bug Hunting

When a regression is introduced in a monorepo, `git bisect` combined with workspace filtering allows for rapid identification of the breaking commit.

```bash
# Start automated bisect
git bisect start HEAD v1.0.0
# Run test only for the affected package
git bisect run pnpm --filter @repo/ui test
```

Sources: [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:90-98]()

### Worktrees for Multi-Tasking

Worktrees allow developers to work on multiple branches (e.g., a feature in `apps/web` and a hotfix in `packages/ui`) simultaneously without stashing.

```bash
# Add worktree for urgent bugfix
git worktree add -b bugfix/urgent ../project-hotfix main
```

Sources: [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:100-119]()

## Build Optimization Strategies

| Optimization | Implementation | Benefit |
|--------------|---------------|---------|
| **Local Caching** | Turborepo `.turbo/cache/` enabled | 10-100x faster rebuilds |
| **Remote Caching** | Vercel/S3 integration | Team-wide cache sharing |
| **Parallel Execution** | `pnpm -r --parallel dev` | Concurrent task execution |
| **Affected Detection** | `nx affected:build` | Selective CI/CD builds |
| **Workspace Protocol** | `"@repo/ui": "workspace:*"` | Symlinked local development |

Sources: [plugins/developer-essentials/skills/monorepo-management/SKILL.md:223-229](), [plugins/developer-essentials/skills/monorepo-management/SKILL.md:290-299]()

---

# Page: Advanced Testing Patterns

# Advanced Testing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md](plugins/developer-essentials/skills/auth-implementation-patterns/SKILL.md)
- [plugins/developer-essentials/skills/code-review-excellence/SKILL.md](plugins/developer-essentials/skills/code-review-excellence/SKILL.md)
- [plugins/developer-essentials/skills/debugging-strategies/SKILL.md](plugins/developer-essentials/skills/debugging-strategies/SKILL.md)
- [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md](plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md)
- [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md](plugins/developer-essentials/skills/error-handling-patterns/SKILL.md)
- [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md](plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md)
- [plugins/developer-essentials/skills/monorepo-management/SKILL.md](plugins/developer-essentials/skills/monorepo-management/SKILL.md)
- [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md](plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md)
- [plugins/python-development/skills/python-packaging/SKILL.md](plugins/python-development/skills/python-packaging/SKILL.md)
- [plugins/python-development/skills/python-packaging/references/advanced-patterns.md](plugins/python-development/skills/python-packaging/references/advanced-patterns.md)
- [plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md](plugins/python-development/skills/python-performance-optimization/references/advanced-patterns.md)
- [plugins/python-development/skills/python-testing-patterns/SKILL.md](plugins/python-development/skills/python-testing-patterns/SKILL.md)
- [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md](plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md)

</details>



## Purpose and Scope

This page provides comprehensive coverage of advanced testing and development patterns essential for building reliable, performant applications. The material covers end-to-end testing strategies with Playwright and Cypress, SQL query optimization techniques, systematic debugging methodologies, robust error handling patterns, and advanced Python testing strategies including property-based testing and async isolation.

For broader testing strategy and multi-agent orchestration of testing workflows, see [Comprehensive Code Review](5.5). For monorepo testing configuration and CI/CD integration, see [Monorepo Management & Build Optimization](6.5).

---

## E2E Testing Architecture

End-to-end testing verifies complete user workflows through the application interface. The repository implements E2E testing patterns using Playwright and Cypress, organized around the Page Object Model and fixture-based test data management.

### Testing Philosophy and Tool Selection

**Playwright vs Cypress Selection Criteria:**

| Aspect | Playwright | Cypress |
|--------|-----------|---------|
| Multi-browser | Chrome, Firefox, Safari, Edge | Chrome, Firefox, Edge (limited) |
| Parallel execution | Native support | Requires external orchestration |
| Network interception | Full control | Limited to XHR/Fetch |
| Auto-waiting | Built-in | Built-in |
| Best for | Multi-browser testing, parallel CI | Developer experience, debugging |

**The Testing Pyramid Applied:**

```mermaid
graph TB
    subgraph "Testing Strategy"
        E2E["E2E Tests<br/>(Few, Critical Paths)<br/>~5-10% of tests"]
        INT["Integration Tests<br/>(Component Interactions)<br/>~20-30% of tests"]
        UNIT["Unit Tests<br/>(Fast, Isolated)<br/>~60-70% of tests"]
    end
    
    subgraph "E2E Test Targets"
        CRIT["Critical User Journeys"]
        AUTH["Authentication Flows"]
        PAY["Payment Processing"]
        MULTI["Multi-step Forms"]
    end
    
    subgraph "What NOT to E2E Test"
        EDGE["Edge Cases"]
        API["API Contracts"]
        IMPL["Implementation Details"]
        UNIT_LOGIC["Unit-level Logic"]
    end
    
    E2E --> CRIT
    E2E --> AUTH
    E2E --> PAY
    E2E --> MULTI
    
    E2E -.->|"Avoid"| EDGE
    E2E -.->|"Avoid"| API
    E2E -.->|"Avoid"| IMPL
    E2E -.->|"Avoid"| UNIT_LOGIC
```
Sources: [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:22-51]()

### Playwright Page Object Pattern

The Page Object Model encapsulates page interactions and selectors, preventing brittle tests when UI changes. The pattern separates test logic from page structure.

```mermaid
graph LR
    subgraph "Page Objects"
        LoginPage["LoginPage<br/>emailInput<br/>passwordInput<br/>loginButton<br/>login()"]
        DashboardPage["DashboardPage<br/>welcomeMessage<br/>logoutButton<br/>getUserName()"]
        CheckoutPage["CheckoutPage<br/>cartItems<br/>paymentForm<br/>submitOrder()"]
    end
    
    subgraph "Test Fixtures"
        TestData["test.extend<br/>testUser<br/>adminUser<br/>mockPayment"]
        Env["WorkflowEnvironment<br/>page<br/>context<br/>browser"]
    end
    
    subgraph "Test Files"
        LoginTest["test('login')<br/>→ LoginPage.login()<br/>→ expect(Dashboard)"]
        CheckoutTest["test('checkout')<br/>→ CheckoutPage.submitOrder()<br/>→ verify payment"]
    end
    
    TestData --> LoginTest
    TestData --> CheckoutTest
    Env --> LoginTest
    Env --> CheckoutTest
    
    LoginTest --> LoginPage
    LoginTest --> DashboardPage
    CheckoutTest --> CheckoutPage
```
**Key Implementation Pattern:**

The `LoginPage` class demonstrates selector encapsulation using Playwright's role-based selectors for accessibility and stability:
[plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:98-129]()

**Fixture-Based Test Data:**

Test fixtures manage setup and teardown of test data, ensuring test isolation:
[plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:156-210]()

Sources: [plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md:58-153]()

---

## Python Advanced Testing Patterns

Python testing in this codebase leverages `pytest` with advanced features for async code, property-based testing via `Hypothesis`, and sophisticated mocking.

### Async and Property-Based Testing

Testing concurrent operations and validating properties across a wide range of inputs ensures robustness.

```mermaid
graph TD
    subgraph "Python Testing Toolbox"
        ASYNC["pytest-asyncio<br/>@pytest.mark.asyncio<br/>Async fixtures"]
        PROP["Hypothesis<br/>@given(st.text())<br/>Invariant testing"]
        MOCK["unittest.mock<br/>patch / MagicMock<br/>Dependency isolation"]
    end
    
    subgraph "Code Entity Space"
        fetch_data["fetch_data(url)<br/>(Async Function)"]
        reverse_string["reverse_string(s)<br/>(Logic Function)"]
        APIClient["APIClient.get_user()<br/>(External Dependency)"]
    end
    
    ASYNC --> fetch_data
    PROP --> reverse_string
    MOCK --> APIClient
```
**Async Testing Pattern:**
Async functions are tested using the `pytest.mark.asyncio` decorator, allowing the use of `await` within test bodies [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:18-24]().

**Property-Based Testing (Hypothesis):**
Instead of discrete examples, property-based testing defines invariants that must hold true for all inputs generated by strategies [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:216-254]().

**Fixture Scoping:**
Fixtures are scoped to manage expensive resources. A `session` scope fixture (e.g., `app_config`) is created once per test run, while `function` scope (default) ensures isolation [plugins/python-development/skills/python-testing-patterns/SKILL.md:181-205]().

Sources: [plugins/python-development/skills/python-testing-patterns/SKILL.md:160-205](), [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:5-49](), [plugins/python-development/skills/python-testing-patterns/references/advanced-patterns.md:210-254]()

---

## SQL Query Optimization Patterns

SQL optimization transforms slow database queries into performant operations through systematic analysis, proper indexing, and query restructuring.

### EXPLAIN Plan Analysis

Query execution plans identify performance bottlenecks by showing how the database accesses data.
[plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md:23-54]()

**Key Metrics to Monitor:**

| Metric | Meaning | Good Value | Bad Value |
|--------|---------|------------|-----------|
| Seq Scan | Full table scan | Small tables | Large tables |
| Index Scan | Using index | Present | Missing on filtered columns |
| Cost | Estimated resource | Lower | Higher |

### N+1 Query Elimination

The N+1 problem occurs when fetching a collection triggers N additional queries for related data.

**Optimized with JOIN or Batch Loading:**
Instead of looping and querying [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md:148-154](), use a `LEFT JOIN` [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md:159-170]() or batch fetch IDs and use an `IN` clause [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md:182-193]().

Sources: [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md:23-54](), [plugins/developer-essentials/skills/sql-optimization-patterns/SKILL.md:138-193]()

---

## Systematic Debugging Strategies

Debugging is treated as a scientific process of observation, hypothesis, and experimentation.

### The Scientific Method for Debugging

1.  **Observe**: Identify actual vs. expected behavior [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:25-26]().
2.  **Hypothesize**: Determine what could be causing the discrepancy [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:27]().
3.  **Experiment**: Test the hypothesis (e.g., via Binary Search or isolated components) [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:130-144]().
4.  **Analyze**: Verify if the experiment proved the theory [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:28]().

### Debugging Tools

**Git Bisect:**
Automated binary search through commit history to find the introduction of a bug [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:67-98]().

**Python Debugging:**
Use `breakpoint()` (Python 3.7+) or `pdb.set_trace()` for interactive inspection [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:218-233](). Post-mortem debugging allows inspection at the exact point of failure [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:235-240]().

Sources: [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:23-47](), [plugins/developer-essentials/skills/debugging-strategies/SKILL.md:215-265](), [plugins/developer-essentials/skills/git-advanced-workflows/SKILL.md:67-98]()

---

## Error Handling Architecture

Robust error handling separates reliable applications from brittle ones. The architecture spans error categorization and recovery strategies.

### Custom Error Hierarchies

Custom error classes provide domain-specific context for failures.

**Python Exception Pattern:**
[plugins/developer-essentials/skills/error-handling-patterns/SKILL.md:54-87]() demonstrates a base `ApplicationError` with `code` and `details` fields, allowing downstream handlers to differentiate between validation errors and system failures.

### Universal Recovery Patterns

**Circuit Breaker:**
Prevents cascading failures by stopping requests to a service that has exceeded a failure threshold [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md:398-459]().

**Exponential Backoff:**
Retrying failed operations with increasing delays to allow for system recovery [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md:112-150]().

Sources: [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md:54-150](), [plugins/developer-essentials/skills/error-handling-patterns/SKILL.md:398-459]()

---

# Page: MeiGen AI Image Generation

# MeiGen AI Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/meigen-ai-design/.claude-plugin/plugin.json](plugins/meigen-ai-design/.claude-plugin/plugin.json)
- [plugins/meigen-ai-design/README.md](plugins/meigen-ai-design/README.md)
- [plugins/meigen-ai-design/agents/gallery-researcher.md](plugins/meigen-ai-design/agents/gallery-researcher.md)
- [plugins/meigen-ai-design/agents/image-generator.md](plugins/meigen-ai-design/agents/image-generator.md)
- [plugins/meigen-ai-design/agents/prompt-crafter.md](plugins/meigen-ai-design/agents/prompt-crafter.md)
- [plugins/meigen-ai-design/commands/find.md](plugins/meigen-ai-design/commands/find.md)
- [plugins/meigen-ai-design/commands/gen.md](plugins/meigen-ai-design/commands/gen.md)

</details>



The **MeiGen AI Design** plugin is a comprehensive creative suite for AI image generation, prompt engineering, and visual research [plugins/meigen-ai-design/.claude-plugin/plugin.json:1-4](). It bridges the gap between natural language intent and high-fidelity visual output by orchestrating specialized agents for gallery research, prompt crafting, and execution [plugins/meigen-ai-design/README.md:1-4]().

## Architecture & MCP Integration

The plugin operates via the `meigen` MCP (Model Context Protocol) server. This server handles the heavy lifting of interfacing with various image generation backends while providing a unified toolset to the Claude agents [plugins/meigen-ai-design/README.md:7-17]().

### MCP Server Setup

To enable the MeiGen AI Design plugin, the `meigen` MCP server must be configured in the project's `.mcp.json` file. This involves specifying the `npx meigen@1.2.13` command to run the server [plugins/meigen-ai-design/README.md:8-17]().

```json
{
  "mcpServers": {
    "meigen": {
      "command": "npx",
      "args": ["-y", "meigen@1.2.13"]
    }
  }
}
```
After adding this configuration, Claude Code must be restarted for the changes to take effect [plugins/meigen-ai-design/README.md:20](). The server requires Node.js 18+ [plugins/meigen-ai-design/README.md:22]().

### Provider Configuration
MeiGen supports three primary provider types, allowing for cloud-based, local, or BYOK (Bring Your Own Key) workflows [plugins/meigen-ai-design/README.md:24-27]():

| Provider | Configuration Method | Best For |
| :--- | :--- | :--- |
| **MeiGen Cloud** | `MEIGEN_API_TOKEN` environment variable | Ease of use, high-quality managed models [plugins/meigen-ai-design/README.md:28-36]() |
| **Local ComfyUI** | `COMFYUI_URL` environment variable | Privacy, custom node workflows, zero cost [plugins/meigen-ai-design/README.md:38-47]() |
| **OpenAI-Compatible** | `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` environment variables | Using existing credits with Together AI, Fireworks, etc. [plugins/meigen-ai-design/README.md:49-57]() |

Alternatively, provider configurations can be stored in `~/.config/meigen/config.json` [plugins/meigen-ai-design/README.md:59]().

### System Data Flow: Intent to Image
The following diagram illustrates how a user's natural language request is routed through the plugin's specialized agents and tools.

**Diagram: MeiGen Request Pipeline**
```mermaid
graph TD
    User["User Natural Language Request"] -- "Intent: Inspiration/Search" --> GR["gallery-researcher (haiku)"]
    User -- "Intent: Complex/Multi-image Generation" --> PC["prompt-crafter (haiku)"]
    User -- "Command: /meigen-ai-design:gen" --> GenCmd["gen Command Handler"]
    User -- "Command: /meigen-ai-design:find" --> FindCmd["find Command Handler"]

    subgraph "MeiGen MCP Tools"
        T1["mcp__meigen__search_gallery"]
        T2["mcp__meigen__get_inspiration"]
        T3["mcp__meigen__enhance_prompt"]
        T4["mcp__meigen__generate_image"]
        T5["mcp__meigen__list_models"]
        T6["mcp__meigen__manage_preferences"]
    end

    GR --> T1
    GR --> T2
    PC -- "Prompt Refinement" --> T3
    GenCmd -- "Prompt Enrichment (if needed)" --> T3
    GenCmd -- "Delegates Generation" --> IG["image-generator (inherit)"]
    FindCmd --> T1
    FindCmd --> T2

    IG --> T4

    T4 -- "Image URL / Base64" --> Result["Final Visual Output"]
```
Sources: [plugins/meigen-ai-design/agents/gallery-researcher.md:7-8](), [plugins/meigen-ai-design/agents/prompt-crafter.md:8-12](), [plugins/meigen-ai-design/agents/image-generator.md:6-8](), [plugins/meigen-ai-design/commands/gen.md:14-17](), [plugins/meigen-ai-design/commands/find.md:14-21](), [plugins/meigen-ai-design/README.md:79-82]()

## Specialized Agents

MeiGen utilizes a three-agent topology to separate concerns, ensuring that the main conversation context remains clean and focused.

### 1. Gallery Researcher (`haiku`)
Responsible for searching the curated database of 1,300+ AI-generated images [plugins/meigen-ai-design/agents/gallery-researcher.md:2-6](). This agent is invoked when the user expresses a need for inspiration, references, or mood boards [plugins/meigen-ai-design/agents/gallery-researcher.md:14-18]().
- **Key Functions**: Extracts reusable prompt elements and builds mood boards [plugins/meigen-ai-design/agents/gallery-researcher.md:11-12]().
- **Tools**: `mcp__meigen__search_gallery` (for broad searches with keywords, categories, sorting) and `mcp__meigen__get_inspiration` (to retrieve full details for specific entries) [plugins/meigen-ai-design/agents/gallery-researcher.md:8, 22-23]().
- **Workflow**: Performs broad searches, identifies top candidates, deep dives into promising entries, and synthesizes findings into a structured output format [plugins/meigen-ai-design/agents/gallery-researcher.md:26-32]().

### 2. Prompt Crafter (`haiku`)
An expert in prompt engineering who handles batch prompt writing and complex creative briefs [plugins/meigen-ai-design/agents/prompt-crafter.md:10-11](). This agent is delegated to when multiple distinct prompts are required, such as for parallel generation, serial-to-parallel workflows, A/B variations, or batch asset creation [plugins/meigen-ai-design/agents/prompt-crafter.md:14-21]().
- **Workflow**: Generates multiple distinct prompts (50-150 words each), ensuring they are self-contained and genuinely distinct [plugins/meigen-ai-design/agents/prompt-crafter.md:24-28]().
- **Style Control**: Applies specific guidelines for crafting prompts in Realistic/Photographic, Anime/2D, and Illustration/Concept Art styles, including details on camera settings, lighting, trigger words, character specifics, medium, and composition [plugins/meigen-ai-design/agents/prompt-crafter.md:30-45]().
- **Output Format**: Presents prompts with a creative direction title and the full prompt text, noting if `referenceImages` should be used for serial-to-parallel workflows [plugins/meigen-ai-design/agents/prompt-crafter.md:48-57]().

### 3. Image Generator (`inherit`)
A specialized executor that handles the actual image generation call [plugins/meigen-ai-design/agents/image-generator.md:10-11](). Its primary role is to call `generate_image` with the exact parameters provided, keeping large base64 response data out of the primary conversation history [plugins/meigen-ai-design/agents/image-generator.md:12-13, 29-30]().
- **Parallelism**: Multiple instances can be spawned simultaneously to handle "Multi-direction" output (e.g., 4 logo concepts at once) [plugins/meigen-ai-design/agents/image-generator.md:15-22]().
- **Process**: Receives a prompt and optional parameters (`aspectRatio`, `referenceImages`), calls `mcp__meigen__generate_image` without specifying `model` or `provider` (allowing server auto-detection), and omits `aspectRatio` if not explicitly provided by the caller [plugins/meigen-ai-design/agents/image-generator.md:45-49]().
- **Rules**: Strictly adheres to the provided prompt, avoids creative commentary, and returns only the tool response [plugins/meigen-ai-design/agents/image-generator.md:52-57]().

Sources: [plugins/meigen-ai-design/agents/gallery-researcher.md](), [plugins/meigen-ai-design/agents/prompt-crafter.md](), [plugins/meigen-ai-design/agents/image-generator.md]()

## Parallel Multi-Direction Workflows

One of the core strengths of the MeiGen plugin is its ability to handle complex, multi-stage visual workflows through agent orchestration. This enables scenarios like generating multiple distinct concepts in parallel or creating derivative assets from a base image.

**Diagram: Serial-to-Parallel Mockup Workflow**
```mermaid
sequenceDiagram
    participant U as User
    participant PC as prompt-crafter
    participant IG as image-generator
    participant MCP as mcp__meigen__generate_image

    U->>PC: "Design a logo and show it on a mug and t-shirt"
    Note over PC: "1. Generates prompt for Base Logo<br/>2. Generates prompt for Mug Mockup (referencing logo)<br/>3. Generates prompt for T-shirt Mockup (referencing logo)"
    PC-->>U: "Prompts ready for generation"
    U->>IG: "Execute Base Logo generation"
    IG->>MCP: "generate_image(prompt_1)"
    MCP-->>IG: "base_logo_url"
    IG-->>U: "Displays Base Logo"
    U->>IG: "Execute Mockups (Parallel)"
    par Mug Mockup Generation
        IG->>MCP: "generate_image(prompt_2, referenceImages=[base_logo_url])"
    and T-shirt Mockup Generation
        IG->>MCP: "generate_image(prompt_3, referenceImages=[base_logo_url])"
    end
    MCP-->>U: "Final Visual Assets (Mug & T-shirt mockups)"
```
Sources: [plugins/meigen-ai-design/agents/image-generator.md:33-40](), [plugins/meigen-ai-design/agents/prompt-crafter.md:14-19]()

## Command Reference

The plugin provides two primary slash commands for rapid interaction, bypassing the standard intent assessment phase.

### `/meigen-ai-design:gen <prompt>`
Executes immediate image generation based on the provided prompt [plugins/meigen-ai-design/commands/gen.md:3-5]().
- **Enrichment**: If the input prompt is very short (under 10 words), the command handler first calls `mcp__meigen__enhance_prompt` to enrich it before proceeding [plugins/meigen-ai-design/commands/gen.md:14-15]().
- **Execution**: The generation task is always delegated to the `image-generator` agent to keep base64 data out of the main conversation context [plugins/meigen-ai-design/commands/gen.md:17, 25]().
- **Behavior**: This command is designed for quick-fire generation, avoiding confirmations, alternatives, or lengthy explanations [plugins/meigen-ai-design/commands/gen.md:20-27]().

### `/meigen-ai-design:find <keywords>`
Browses the curated gallery for inspiration using specified keywords [plugins/meigen-ai-design/commands/find.md:3-5]().
- **Logic**: Calls `mcp__meigen__search_gallery` with the provided keywords (or no query for trending picks) and a limit of 6 results for a good visual spread [plugins/meigen-ai-design/commands/find.md:14-16]().
- **Interaction**: Displays results as a compact list with a preview image, prompt excerpt, and category. Users can then select a result by number to retrieve the full prompt and images via `mcp__meigen__get_inspiration` [plugins/meigen-ai-design/commands/find.md:17-21]().
- **Output**: Focuses on visual and scannable output without long explanations [plugins/meigen-ai-design/commands/find.md:23]().

Sources: [plugins/meigen-ai-design/commands/gen.md](), [plugins/meigen-ai-design/commands/find.md]()

## Free Features (No Provider Required)

Several utility tools are available without an API key or local ComfyUI setup, facilitating the design process before the generation phase [plugins/meigen-ai-design/README.md:76-78]():

| Tool | Purpose |
| :--- | :--- |
| `search_gallery` | Search 1,300+ curated AI image prompts and metadata [plugins/meigen-ai-design/README.md:79]() |
| `enhance_prompt` | LLM-based expansion of brief descriptions into detailed generation prompts [plugins/meigen-ai-design/README.md:80]() |
| `list_models` | Discovery of available models across all configured providers [plugins/meigen-ai-design/README.md:81]() |
| `manage_preferences` | Persistence of default style, aspect ratio, and favorite prompts [plugins/meigen-ai-design/README.md:82]() |

These tools allow users to explore, refine, and prepare their creative ideas even before configuring an image generation provider [plugins/meigen-ai-design/README.md:25]().

Sources: [plugins/meigen-ai-design/README.md:76-83]()

---

# Page: Brand Landing Page Generation

# Brand Landing Page Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/brand-landingpage/.claude-plugin/plugin.json](plugins/brand-landingpage/.claude-plugin/plugin.json)
- [plugins/brand-landingpage/README.md](plugins/brand-landingpage/README.md)
- [plugins/brand-landingpage/skills/brand-landingpage/SKILL.md](plugins/brand-landingpage/skills/brand-landingpage/SKILL.md)
- [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md](plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md)
- [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md](plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md)
- [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md](plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md)

</details>



This page provides a technical guide to the `brand-landingpage` plugin [plugins/brand-landingpage/.claude-plugin/plugin.json:1-10](). It details the brand discovery interview workflow, the translation of brand adjectives into Stitch design parameters, the visual feedback loop, iteration patterns, and the generation of a deployment-ready bundle. The plugin acts as a design consultant, guiding users through the process of creating a landing page that aligns with their brand identity, even if they haven't explicitly defined one [plugins/brand-landingpage/skills/brand-landingpage/SKILL.md:21-28]().

## Overview of the `brand-landingpage` Plugin

The `brand-landingpage` plugin is designed to help developers create marketing landing pages for their products, side projects, or services. Its core value lies in its ability to conduct a structured brand discovery interview, translating the user's input into concrete design decisions for a landing page generated via the Stitch platform [plugins/brand-landingpage/README.md:9-11]().

The plugin's workflow is structured into several phases:
*   **Phase 0: Setup** - Ensures the Stitch SDK is installed and configured.
*   **Phase 1: Brand Interview** - A guided conversation to understand the product, brand feel, and visual preferences.
*   **Phase 2: Design System Creation** - Translates interview insights into Stitch design system parameters.
*   **Phase 3: Generate & Review Loop** - Iterative generation and refinement of landing pages based on user feedback.
*   **Phase 4: Deliver** - Bundles the final HTML, design tokens, and deployment checklist.

All project state is persisted in a `.stitch/metadata.json` file, allowing the plugin to resume from a previous session [plugins/brand-landingpage/skills/brand-landingpage/SKILL.md:76-78]().

Sources:
*   [plugins/brand-landingpage/.claude-plugin/plugin.json:1-10]()
*   [plugins/brand-landingpage/README.md:9-11]()
*   [plugins/brand-landingpage/skills/brand-landingpage/SKILL.md:21-28]()
*   [plugins/brand-landingpage/skills/brand-landingpage/SKILL.md:68-78]()

## Brand Discovery Interview Workflow

The brand discovery interview is a critical component of the `brand-landingpage` plugin, designed to extract essential brand identity information from the user. The interview is structured to be concise and developer-friendly, aiming for a maximum of 10 questions across all phases [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:5-5]().

### Interview Philosophy

The interview prioritizes efficiency and directness, acknowledging that developers prefer to ship quickly. It assumes technical literacy for terms like "CTA" or "hex value" but translates design language such as "visual hierarchy" [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:6-6](). The plugin is designed to gently push back if the user attempts to skip the interview, as it is the primary source of value for generating a tailored landing page [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:12-12]().

### Interview Phases

The interview is divided into three phases:

#### Phase A: Product & Purpose
**Goal:** Understand the product's function, target audience, and desired visitor action [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:18-19]().
**Core Questions:**
1.  "What's your project called?" [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:22-22]()
2.  "Give me the elevator pitch -- what does it do and why should someone care?" [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:25-25]()
3.  "Who are your target users?" [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:29-29]()
4.  "What's the primary action you want a visitor to take?" [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:34-34]()

**Transition Rule:** Move to Phase B once the project name, elevator pitch, target users, and primary CTA are established [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:49-50]().

#### Phase B: Brand Feel
**Goal:** Determine the emotional impression the brand should convey and its preferred theme (light or dark) [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:60-61]().
**Core Questions:**
1.  "Pick 3 words that describe how your product should come across to visitors." (Offers a menu of options like "bold, clean, minimal, technical") [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:65-67]()
2.  "Name a product or site whose landing page you admire." (Optional, but provides valuable cues) [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:71-71]()
3.  "Light theme or dark theme?" (Directly maps to Stitch's `colorMode` parameter) [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:82-83]()

**Adjective Interpretation:** The 3 brand adjectives are mapped to a Stitch `colorVariant` using a decision tree defined in `references/stitch-architecture.md` [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:93-94]().

**Transition Rule:** Move to Phase C once 3 brand adjectives and the light/dark direction are determined [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:98-98]().

#### Phase C: Visual Preferences
**Goal:** Determine color, font feel, and shape direction for the design system [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:104-105]().
**Core Questions:**
1.  "Do you have existing brand colors?" (If not, suggests colors based on desired emotion) [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:109-113]()
2.  "For the landing page text, do you prefer something clean and geometric, or something with more character and weight?" [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:115-116]()
3.  "Do you prefer sharp, angular shapes or softer, rounded ones?" [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:120-120]()

**Transition Rule:** Move to generation once color direction, font direction, and shape direction are confirmed [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:124-124]().

### Image Handling

The plugin does not ask for image uploads as Stitch does not support them via API. If a user provides an image, the plugin asks them to describe its style cues and saves the original file to `.stitch/user-assets/` for later manual integration [plugins/brand-landingpage/skills/brand-landingpage/SKILL.md:112-118]().

Sources:
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:5-5]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:6-6]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:12-12]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:18-19]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:22-22]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:25-25]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:29-29]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:34-34]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:49-50]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:60-61]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:65-67]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:71-71]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:82-83]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:93-94]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:98-98]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:104-105]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:109-113]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:115-116]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:120-120]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/interview-framework.md:124-124]()
*   [plugins/brand-landingpage/skills/brand-landingpage/SKILL.md:112-118]()

## Design System Translation (Brand Adjectives to Stitch Parameters)

The core of the `brand-landingpage` plugin's intelligence lies in its ability to translate natural language brand descriptions into concrete design system parameters for Stitch. This process leverages predefined mappings and decision trees.

### Stitch Conceptual Model

Stitch organizes design elements into:
*   **Project**: The top-level container for a landing page, including screens and a design system [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:9-9]().
*   **Screen**: A single generated UI design with associated HTML and a screenshot [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:10-10]().
*   **Design System**: Project-wide visual tokens (colors, fonts, shapes, spacing) described semantically [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:11-11]().

### Font Personality Guide

Stitch supports 28 font enums. The plugin uses a `Font Personality Guide` to select appropriate headline and body fonts based on the brand adjectives gathered during the interview [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:20-22]().

**Font Categories:**
*   **Modern / Clean Sans-Serif**: For brands described as modern, clean, minimal, technical, sharp (e.g., `PLUS_JAKARTA_SANS`, `GEIST`, `SORA`) [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:23-34]().
*   **Warm / Friendly Sans-Serif**: For brands described as warm, friendly, approachable, inviting (e.g., `NUNITO_SANS`, `RUBIK`) [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:36-44]().
*   **Professional / Corporate**: For brands described as professional, trustworthy, established, reliable (e.g., `PUBLIC_SANS`, `IBM_PLEX_SANS`) [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:46-54]().
*   **Traditional / Elegant Serif**: For brands described as elegant, premium, refined, classic (e.g., `NEWSREADER`, `EB_GARAMOND`) [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:56-67]().
*   **Display / Statement**: For distinctive headlines, paired with a neutral body font (e.g., `EPILOGUE`, `MONTSERRAT`) [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:69-78]().

**Recommended Pairings:** The guide also provides recommended pairings based on product type (e.g., "Dev tool / CLI / API" suggests `GEIST` for headline and `SPACE_GROTESK` for body) [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:80-92]().

### Color Variant Decision Tree

The `colorVariant` enum in Stitch controls how the color palette is generated from a custom color. The plugin uses a `Color Variant Decision Tree` to map the user's brand adjectives to the appropriate `colorVariant` [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:95-97]().

| Brand personality           | `colorVariant` | Rationale                               | Example products                               |
| :-------------------------- | :------------- | :-------------------------------------- | :--------------------------------------------- |
| Bold, vibrant, energetic    | `VIBRANT`      | High saturation, dynamic                | Marketing tools, social apps                   |
| Clean, minimal, technical   | `NEUTRAL`      | Muted, restrained                       | Dev tools, APIs, infrastructure products       |
| Sophisticated, subtle       | `TONAL_SPOT`   | Nuanced tonal variations                | Design tools, analytics platforms              |
| Dramatic, singular, focused | `MONOCHROME`   | Single-hue depth                        | Portfolio sites, premium tools                 |
| Playful, expressive, creative | `EXPRESSIVE`   | Wide chromatic range                    | Consumer apps, creative tools                  |
| True-to-existing-brand      | `FIDELITY`     | Stays closest to custom color           | Any product with established brand colors      |
| Earthy, natural, organic    | `CONTENT`      | Warm, content-derived                   | Wellness apps, sustainability                  |
| Whimsical, festive, diverse | `RAINBOW`      | Full chromatic variety                  | Creative platforms, community tools            |
| Fresh, colorful, cheerful   | `FRUIT_SALAD`  | Varied but coherent                     | Consumer apps, education, social               |

**Default Color Suggestions:** If no existing brand colors are provided, the plugin suggests hex values based on desired emotions (e.g., `#1E40AF` for "Trust, reliability") [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:111-127]().

### Diagram: Brand Adjectives to Stitch Parameters

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[User Input: "Brand Adjectives"] --> B{Adjective Interpretation};
        C[User Input: "Light/Dark Theme"] --> D{Color Mode Selection};
        E[User Input: "Color Direction"] --> F{Primary Color Selection};
        G[User Input: "Font Feel"] --> H{Font Pairing Selection};
        I[User Input: "Shape Direction"] --> J{Roundness Selection};
    end

    subgraph "Code Entity Space (Stitch Parameters)"
        B --> K[colorVariant (from Color Variant Decision Tree)];
        D --> L[colorMode (LIGHT/DARK)];
        F --> M[primaryColor (Hex Value)];
        H --> N[headlineFont (Font Enum)];
        H --> O[bodyFont (Font Enum)];
        J --> P[roundness (e.g., "sharp", "rounded")];
    end

    K & L & M & N & O & P --> Q["Stitch Design System Parameters"];
    Q --> R["stitch_create_design_system()"];
    R --> S["stitch_update_design_system()"];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#bcf,stroke:#333,stroke-width:2px
    style L fill:#bcf,stroke:#333,stroke-width:2px
    style M fill:#bcf,stroke:#333,stroke-width:2px
    style N fill:#bcf,stroke:#333,stroke-width:2px
    style O fill:#bcf,stroke:#333,stroke-width:2px
    style P fill:#bcf,stroke:#333,stroke-width:2px
    style Q fill:#bcf,stroke:#333,stroke-width:2px
    style R fill:#bcf,stroke:#333,stroke-width:2px
    style S fill:#bcf,stroke:#333,stroke-width:2px
```
**Diagram: Brand Adjectives to Stitch Parameters**

Sources:
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:9-9]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:10-10]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:11-11]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:20-22]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:23-34]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:36-44]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:46-54]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:56-67]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:69-78]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:80-92]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:95-97]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:111-127]()

## Visual Feedback Loop and Iteration Patterns

After the initial design system is established, the `brand-landingpage` plugin enters a visual feedback loop, allowing for iterative refinement of the landing page. This involves generating screens, presenting them to the user, collecting feedback, and translating that feedback into targeted Stitch operations.

### Generation Prompt Template

Stitch uses a prompt template for generating screens. The template is concise, typically 6-8 sentences, with one sentence per section, to avoid overloading the generation process [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:130-132]().

```
A {DESKTOP|MOBILE} landing page for "{projectName}", {one-sentence description}.
It should target {targetUsers}. The primary call to action is "{cta}".
The brand feel is {adjective1}, {adjective2}, and {adjective3}.
Include a hero section, features, testimonials, and a call to action.
```
[plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:134-138]()

### Iteration Workflow

The iteration workflow follows these steps:

1.  **Generate Screen**: The plugin calls Stitch to generate a new screen (desktop or mobile) based on the current design system and prompt.
2.  **Preview**: The generated HTML is downloaded and opened in the user's browser for visual inspection. This is crucial, as describing the result in text is insufficient [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:59-59]().
3.  **Collect Feedback**: The user provides feedback on the generated page.
4.  **Translate Feedback**: The plugin translates the user's natural language feedback into specific Stitch operations. For example, "it looks too corporate" might lead to adjusting font choices or color variants. Literal CSS feedback like "add padding-top: 40px" is translated into design intent, such as "Add more breathing room above the headline" [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:57-57]().
5.  **Edit/Variant**: Based on feedback, the plugin can:
    *   **Edit specific sections**: Modify content or layout of particular sections.
    *   **Explore variants**: Generate alternative layouts, color schemes, or typography within the existing design system.
    *   **Roll back**: Revert to earlier versions of the screen, as Stitch preserves original screens [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:10-10]().
6.  **Repeat**: The process repeats until the user approves the design.

### State Management During Iteration

The plugin maintains state in `.stitch/metadata.json` [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:3-36](). This file tracks:
*   `projectId`: Unique identifier for the Stitch project.
*   `designSystemId`: Identifier for the current design system.
*   `screens`: History of generated desktop and mobile screens, including their `current` version and `history` of previous versions.
*   `interview`: Stores all collected interview data.
*   `iterationCount`: Tracks the number of iterations.
*   `status`: Indicates the current phase (`interview`, `designing`, `approved`, `delivered`).

After every state-changing operation (e.g., screen generation, edit, variant selection), `metadata.json` is updated [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:41-41](). If the skill restarts, it resumes from the saved state [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:43-47]().

### Diagram: Visual Feedback Loop

```mermaid
graph TD
    A[Start/Resume] --> B{Check .stitch/metadata.json status};

    subgraph "Phase 1: Brand Interview"
        B -- status="interview" --> C[Resume Interview];
        C --> D{Interview Complete?};
    end

    subgraph "Phase 2: Design System Creation"
        D -- Yes --> E[Translate Interview to Stitch Parameters];
        E --> F[Call stitch_create_design_system()];
        F --> G[Call stitch_update_design_system()];
    end

    subgraph "Phase 3: Generate & Review Loop"
        G --> H[Call stitch_generate_screen(desktop)];
        H --> I[Download HTML & Open in Browser];
        I --> J{User Feedback};
        J -- "Looks good" --> K[Call stitch_generate_screen(mobile)];
        J -- "Needs changes" --> L[Translate Feedback to Stitch Operations];
        L --> M{Edit/Variant/Rollback};
        M --> G;
        K --> N[Download Mobile HTML & Open in Browser];
        N --> O{User Feedback on Mobile};
        O -- "Looks good" --> P[Update metadata.json status to "approved"];
        O -- "Needs changes" --> L;
    end

    subgraph "Phase 4: Deliver"
        P --> Q[Generate Delivery Bundle];
        Q --> R[Update metadata.json status to "delivered"];
        R --> S[End];
    end

    B -- status="designing" --> I;
    B -- status="approved" --> Q;
    B -- status="delivered" --> S;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#bcf,stroke:#333,stroke-width:2px
    style F fill:#bcf,stroke:#333,stroke-width:2px
    style G fill:#bcf,stroke:#333,stroke-width:2px
    style H fill:#bcf,stroke:#333,stroke-width:2px
    style I fill:#bcf,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#bcf,stroke:#333,stroke-width:2px
    style L fill:#bcf,stroke:#333,stroke-width:2px
    style M fill:#bcf,stroke:#333,stroke-width:2px
    style N fill:#bcf,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#bcf,stroke:#333,stroke-width:2px
    style Q fill:#bcf,stroke:#333,stroke-width:2px
    style R fill:#bcf,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Visual Feedback Loop**

Sources:
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:10-10]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:130-132]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/stitch-architecture.md:134-138]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:3-36]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:41-41]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:43-47]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:57-57]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:59-59]()

## Delivery Bundle Generation

Once the user approves the generated landing page, the `brand-landingpage` plugin proceeds to generate a deployment-ready bundle. This bundle includes all necessary assets and documentation for the user to deploy their landing page.

### Bundle Contents

The delivery bundle is a zip file containing:
*   `index.html`: The final desktop layout of the landing page, generated by Stitch [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:76-76]().
*   `mobile.html`: A mobile-optimized version of the landing page, if applicable [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:77-77]().
*   `design/DESIGN.md`: Documentation of the brand design system and its rationale [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:78-78]().
*   `design/color-tokens.json`: Design tokens for colors, suitable for integration into an app's theme [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:79-79]().
*   `assets/`: A directory containing source images (logos, screenshots) provided by the user for manual integration [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:80-80]().

### `DEPLOY.md` Template

A `DEPLOY.md` file is included in the bundle, providing a comprehensive checklist and instructions for deployment. This template includes:
*   **Design Tokens**: Summarizes key design decisions like primary color, headline font, body font, border radius, and color mode [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:82-87]().
*   **Deployment Checklist**: Actionable steps for the user, such as replacing placeholder images, updating CTA links, adding analytics snippets, and verifying Google Fonts [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:89-95]().
*   **Deployment Options**: Suggestions for hosting, including static hosts (Vercel, Netlify, GitHub Pages) or integration with existing sites [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:97-100]().
*   **Design Decisions**: A brief summary (2-3 sentences) explaining key design choices made during the session [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:102-102]().

The `DEPLOY.md` template ensures that the user has all the necessary information to take the generated landing page live.

Sources:
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:76-76]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:77-77]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:78-78]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:79-79]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:80-80]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:82-87]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:89-95]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:97-100]()
*   [plugins/brand-landingpage/skills/brand-landingpage/references/state-and-pitfalls.md:102-102]()

---

# Page: Agent Governance & Security Hooks

# Agent Governance & Security Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/block-no-verify/.claude-plugin/plugin.json](plugins/block-no-verify/.claude-plugin/plugin.json)
- [plugins/block-no-verify/commands/block-no-verify.md](plugins/block-no-verify/commands/block-no-verify.md)
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md](plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md)
- [plugins/protect-mcp/hooks/hooks.json](plugins/protect-mcp/hooks/hooks.json)
- [plugins/protect-mcp/test/run-tests.sh](plugins/protect-mcp/test/run-tests.sh)
- [plugins/review-agent-governance/.claude-plugin/plugin.json](plugins/review-agent-governance/.claude-plugin/plugin.json)
- [plugins/review-agent-governance/README.md](plugins/review-agent-governance/README.md)
- [plugins/review-agent-governance/agents/review-policy-author.md](plugins/review-agent-governance/agents/review-policy-author.md)
- [plugins/review-agent-governance/commands/approve-review.md](plugins/review-agent-governance/commands/approve-review.md)
- [plugins/review-agent-governance/commands/list-pending.md](plugins/review-agent-governance/commands/list-pending.md)
- [plugins/review-agent-governance/hooks/hooks.json](plugins/review-agent-governance/hooks/hooks.json)
- [plugins/review-agent-governance/policies/review-agent-governance.cedar](plugins/review-agent-governance/policies/review-agent-governance.cedar)
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md](plugins/review-agent-governance/skills/review-agent-setup/SKILL.md)
- [plugins/signed-audit-trails/.claude-plugin/plugin.json](plugins/signed-audit-trails/.claude-plugin/plugin.json)
- [plugins/signed-audit-trails/README.md](plugins/signed-audit-trails/README.md)
- [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md](plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md)

</details>



This page provides a comprehensive guide to the agent governance and security hook plugins within the codebase. These plugins are designed to enforce policies, generate cryptographic audit trails, and gate AI agent actions, ensuring secure and compliant operation. This document offers a high-level overview of each governance plugin, with links to dedicated child pages for in-depth technical details.

The system leverages `PreToolUse` and `PostToolUse` hooks [plugins/review-agent-governance/hooks/hooks.json:3-24]() to intercept and act upon agent tool calls. `PreToolUse` hooks evaluate policies before an action is executed, potentially blocking it, while `PostToolUse` hooks record and sign the outcome of an action, creating an immutable audit trail.

## Protect-MCP: Cedar Policy Enforcement

The `protect-mcp` plugin is a foundational component for enforcing granular policies on AI agent actions. It utilizes AWS's Cedar policy language to define rules that govern which tools an agent can use and under what conditions. This allows for declarative and auditable control over agent behavior. For example, a policy can forbid an agent from executing destructive commands like `rm -rf` [plugins/protect-mcp/test/run-tests.sh:77-85]().

Beyond policy enforcement, `protect-mcp` also generates Ed25519-signed receipts for every tool call. These receipts form a hash-chained audit trail, providing cryptographic proof of agent actions and policy decisions. This ensures that all agent activities are transparent and verifiable, even offline.

For details on Cedar policy authoring, `PreToolUse`/`PostToolUse` hook configuration, Ed25519 signed receipts, hash-chained audit trails, offline verification, and the `policy-enforcer`/`receipt-verifier` agents, see [Protect-MCP: Cedar Policy Enforcement](#7.1).

Sources:
- [plugins/protect-mcp/hooks/hooks.json:1-26]()
- [plugins/protect-mcp/test/run-tests.sh:77-85]()

## Review Agent Governance

The `review-agent-governance` plugin specifically addresses the critical need for human oversight on AI agent actions that interact with review surfaces, such as pull request comments, approvals, merges, or modifications to CI configurations [plugins/review-agent-governance/README.md:1-21](). This plugin prevents AI agents from making unauthorized or erroneous changes that could impact codebase integrity or team collaboration.

It operates by enforcing a Cedar policy that, by default, forbids review-surface actions unless a human explicitly opens an "approval window" [plugins/review-agent-governance/README.md:29-32](). This approval mechanism can be triggered by creating a flag file (`.review-approved`) or using the `/approve-review` slash command [plugins/review-agent-governance/commands/approve-review.md:1-17](). Every attempt, whether approved or denied, results in an Ed25519-signed receipt, ensuring a cryptographically auditable trail of all review-related actions. The `/list-pending` command allows users to view recent denied actions, providing visibility into what the agent attempted to do that was blocked [plugins/review-agent-governance/commands/list-pending.md:1-12]().

For a comprehensive guide to the `review-agent-governance` plugin, including protecting PR review surfaces, the approval window mechanism, Cedar `forbid-unless-permit` policy structure, receipt chain auditing, and the `/approve-review` and `/list-pending` commands, see [Review Agent Governance](#7.2).

Sources:
- [plugins/review-agent-governance/README.md:1-21]()
- [plugins/review-agent-governance/README.md:29-32]()
- [plugins/review-agent-governance/commands/approve-review.md:1-17]()
- [plugins/review-agent-governance/commands/list-pending.md:1-12]()
- [plugins/review-agent-governance/hooks/hooks.json:3-24]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:1-104]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:1-189]()

### Agent Governance Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[User Prompt] --> B{Agent Decides Action};
        B --> C{Action: "gh pr review..."};
        C --> D{Action: "git commit --no-verify..."};
    end

    subgraph "Code Entity Space"
        B -- Calls --> E(Tool Call);
        E -- Intercepted by --> F(PreToolUse Hook);
        F -- Policy Evaluation --> G{Cedar Policy Engine};
        G -- Decision --> H{Allow or Deny?};
        H -- Deny --> I(Block Tool Call);
        H -- Allow --> J(Execute Tool);
        J --> K(PostToolUse Hook);
        K -- Signs --> L(Ed25519 Receipt);
        L --> M(Receipt Chain);
        I --> K;
    end

    C --> E;
    D --> E;

    subgraph "Review Agent Governance Specifics"
        G -- Policy: review-agent-governance.cedar --> G_CEDAR[plugins/review-agent-governance/policies/review-agent-governance.cedar];
        F -- Checks for --> FLAG_FILE[.review-approved file];
        FLAG_FILE -- If present --> H_ALLOW[Allow (bypass policy)];
        H_ALLOW --> J;
        G_CEDAR -- Forbids --> GH_PR_REVIEW["gh pr review", "gh pr comment", "git push to main"];
        GH_PR_REVIEW --> I;
        K -- Generates --> RECEIPT_JSON[review-receipts/*.json];
        RECEIPT_JSON -- Verified by --> VERIFY_CMD["npx @veritasacta/verify"];
        VERIFY_CMD --> AUDIT[Auditable Trail];
        B -- User Command --> APPROVE_CMD[/approve-review];
        APPROVE_CMD -- Creates --> FLAG_FILE;
        B -- User Command --> LIST_PENDING_CMD[/list-pending];
        LIST_PENDING_CMD -- Reads --> RECEIPT_JSON;
        LIST_PENDING_CMD -- Shows --> DENIED_ACTIONS[Denied Actions];
    end

    style G_CEDAR fill:#f9f,stroke:#333,stroke-width:2px
    style FLAG_FILE fill:#f9f,stroke:#333,stroke-width:2px
    style RECEIPT_JSON fill:#f9f,stroke:#333,stroke-width:2px
    style VERIFY_CMD fill:#f9f,stroke:#333,stroke-width:2px
    style APPROVE_CMD fill:#f9f,stroke:#333,stroke-width:2px
    style LIST_PENDING_CMD fill:#f9f,stroke:#333,stroke-width:2px

```
Sources:
- [plugins/review-agent-governance/hooks/hooks.json:3-24]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:1-104]()
- [plugins/review-agent-governance/commands/approve-review.md:1-17]()
- [plugins/review-agent-governance/commands/list-pending.md:1-12]()
- [plugins/review-agent-governance/README.md:29-32]()

## Block-No-Verify & Signed Audit Trails

The `block-no-verify` plugin is a specialized `PreToolUse` hook designed to prevent AI agents from bypassing critical development safeguards. It specifically targets `git` commands that include flags like `--no-verify` or `--no-gpg-sign`, which can circumvent pre-commit hooks, GPG signing policies, and other quality gates [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:6-9](). By blocking these flags, the plugin ensures that all code committed by agents adheres to established project standards for linting, formatting, testing, and security.

The concept of "Signed Audit Trails" is a broader teaching skill that explains the cryptographic model underpinning these governance plugins. It details how JSON Canonicalization Scheme (JCS) is used to create a deterministic representation of data, which is then signed using Ed25519 digital signatures. These signatures, combined with hash-chaining, create an immutable and verifiable record of all agent actions, crucial for compliance and security auditing.

For details on the `block-no-verify` plugin (PreToolUse hook blocking `--no-verify` and `--no-gpg-sign` git flags) and the `signed-audit-trails` teaching skill (cryptographic model walkthrough, JCS canonicalization, Ed25519 signatures, hash chains, CI/CD integration), see [Block-No-Verify & Signed Audit Trails](#7.3).

Sources:
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:6-9]()
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:42-50]()
- [plugins/block-no-verify/commands/block-no-verify.md:1-19]()

### Hook Configuration Diagram
```mermaid
graph TD
    subgraph "Agent Execution Flow"
        A[Agent Decides Tool Call] --> B(Tool Call Request);
        B -- Intercepted by --> C(PreToolUse Hooks);
        C -- If all pass --> D(Execute Tool);
        C -- If any fail (exit 2) --> E(Block Tool Call);
        D --> F(PostToolUse Hooks);
        E --> F;
        F --> G(Tool Call Result);
    end

    subgraph "PreToolUse Hook Details"
        C --> C1(protect-mcp evaluate);
        C1 -- Policy: protect.cedar --> C1_POLICY[plugins/protect-mcp/hooks/hooks.json:9];
        C --> C2(review-agent-governance evaluate);
        C2 -- Policy: review-governance.cedar --> C2_POLICY[plugins/review-agent-governance/hooks/hooks.json:9];
        C2 -- Checks for --> C2_FLAG[./.review-approved file];
        C2_FLAG -- If present --> C2_BYPASS[Bypass Policy Evaluation];
        C --> C3(block-no-verify hook);
        C3 -- Regex check --> C3_REGEX[plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:49];
        C3_REGEX -- Blocks --> C3_FLAGS["--no-verify", "--no-gpg-sign"];
    end

    subgraph "PostToolUse Hook Details"
        F --> F1(protect-mcp sign);
        F1 -- Generates --> F1_RECEIPT[plugins/protect-mcp/hooks/hooks.json:20];
        F --> F2(review-agent-governance sign);
        F2 -- Generates --> F2_RECEIPT[plugins/review-agent-governance/hooks/hooks.json:20];
    end

    style C1_POLICY fill:#f9f,stroke:#333,stroke-width:2px
    style C2_POLICY fill:#f9f,stroke:#333,stroke-width:2px
    style C2_FLAG fill:#f9f,stroke:#333,stroke-width:2px
    style C3_REGEX fill:#f9f,stroke:#333,stroke-width:2px
    style C3_FLAGS fill:#f9f,stroke:#333,stroke-width:2px
    style F1_RECEIPT fill:#f9f,stroke:#333,stroke-width:2px
    style F2_RECEIPT fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [plugins/protect-mcp/hooks/hooks.json:1-26]()
- [plugins/review-agent-governance/hooks/hooks.json:1-26]()
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:42-50]()

---

# Page: Protect-MCP: Cedar Policy Enforcement

# Protect-MCP: Cedar Policy Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/protect-mcp/.claude-plugin/plugin.json](plugins/protect-mcp/.claude-plugin/plugin.json)
- [plugins/protect-mcp/README.md](plugins/protect-mcp/README.md)
- [plugins/protect-mcp/agents/policy-enforcer.md](plugins/protect-mcp/agents/policy-enforcer.md)
- [plugins/protect-mcp/agents/receipt-verifier.md](plugins/protect-mcp/agents/receipt-verifier.md)
- [plugins/protect-mcp/commands/audit-chain.md](plugins/protect-mcp/commands/audit-chain.md)
- [plugins/protect-mcp/commands/verify-receipt.md](plugins/protect-mcp/commands/verify-receipt.md)
- [plugins/protect-mcp/hooks/hooks.json](plugins/protect-mcp/hooks/hooks.json)
- [plugins/protect-mcp/skills/protect-mcp-setup/SKILL.md](plugins/protect-mcp/skills/protect-mcp-setup/SKILL.md)
- [plugins/protect-mcp/test/README.md](plugins/protect-mcp/test/README.md)
- [plugins/protect-mcp/test/expected/receipt-schema.json](plugins/protect-mcp/test/expected/receipt-schema.json)
- [plugins/protect-mcp/test/fixtures/posttool-signing-input.json](plugins/protect-mcp/test/fixtures/posttool-signing-input.json)
- [plugins/protect-mcp/test/fixtures/pretool-allow-bash-safe.json](plugins/protect-mcp/test/fixtures/pretool-allow-bash-safe.json)
- [plugins/protect-mcp/test/fixtures/pretool-allow-read.json](plugins/protect-mcp/test/fixtures/pretool-allow-read.json)
- [plugins/protect-mcp/test/fixtures/pretool-deny-bash-destructive.json](plugins/protect-mcp/test/fixtures/pretool-deny-bash-destructive.json)
- [plugins/protect-mcp/test/fixtures/pretool-deny-write.json](plugins/protect-mcp/test/fixtures/pretool-deny-write.json)
- [plugins/protect-mcp/test/fixtures/test-policy.cedar](plugins/protect-mcp/test/fixtures/test-policy.cedar)
- [plugins/protect-mcp/test/run-tests.sh](plugins/protect-mcp/test/run-tests.sh)
- [plugins/protect-mcp/test/verify-fixtures.sh](plugins/protect-mcp/test/verify-fixtures.sh)

</details>



The `protect-mcp` plugin provides robust security and governance for AI agent operations by enforcing Cedar policies and generating cryptographically signed, hash-chained audit trails. This page details its architecture, policy authoring, hook configuration, and the agents and commands used for verification.

## Purpose and Scope

The `protect-mcp` plugin integrates Amazon's Cedar policy language for fine-grained authorization decisions over agent tool use. It operates through `PreToolUse` and `PostToolUse` hooks to evaluate actions before execution and record them immutably after execution. This ensures that agent actions adhere to defined security policies and provides an auditable record of all operations, crucial for compliance and incident response.

This page covers:
*   Cedar policy authoring for agent actions.
*   Configuration of `PreToolUse` and `PostToolUse` hooks.
*   Generation of Ed25519 signed receipts.
*   The mechanism of hash-chained audit trails.
*   Offline verification of receipts and audit chains.
*   The `policy-enforcer` and `receipt-verifier` agents.

## Cedar Policy Authoring

The `protect-mcp` plugin uses Cedar policies to define what actions agents are permitted or forbidden to perform. Policies are written in a declarative language and evaluated against a request context.

### Policy Structure

A Cedar policy consists of `permit` and `forbid` statements. `forbid` statements are authoritative, meaning if an action is forbidden, it will be denied even if a `permit` statement would otherwise allow it.

Policies are evaluated based on `principal`, `action`, `resource`, and `context` attributes. For `protect-mcp`, the `action` typically corresponds to the `tool_name` an agent attempts to use, and `context` provides additional details about the tool's input.

An example policy (`plugins/protect-mcp/test/fixtures/test-policy.cedar`):
```cedar
// Test Cedar policy for protect-mcp hook round-trip tests.
// Not a production example. See ../../agents/policy-enforcer.md for real-world policies.

// Allow all read-oriented tools.
permit (
    principal,
    action in [Action::"Read", Action::"Glob", Action::"Grep", Action::"WebSearch"],
    resource
);

// Allow safe Bash commands only.
permit (
    principal,
    action == Action::"Bash",
    resource
) when {
    context.command_pattern in ["git", "npm", "ls", "cat", "echo", "pwd", "test", "node"]
};

// Explicit deny on destructive commands, even if permit would match elsewhere.
// Cedar deny is authoritative.
forbid (
    principal,
    action == Action::"Bash",
    resource
) when {
    context.command_pattern in ["rm -rf", "dd", "mkfs", "shred", ":(){ :|:& };:"]
};

// Writes are denied unscoped. A real policy would permit writes when
// context.path_starts_with is safe. The tests exercise the unscoped
// form so we can verify deny is enforced.
forbid (
    principal,
    action in [Action::"Write", Action::"Edit"],
    resource
);
```
[plugins/protect-mcp/test/fixtures/test-policy.cedar:1-37]()

This policy demonstrates:
*   **Permitting read actions**: `Read`, `Glob`, `Grep`, `WebSearch` are generally allowed.
*   **Conditional permitting of `Bash`**: Only specific, safe `Bash` commands (e.g., `git`, `npm`, `ls`) are permitted based on `context.command_pattern`.
*   **Explicitly forbidding destructive `Bash` commands**: Commands like `rm -rf` are explicitly forbidden, overriding any general `permit` rules.
*   **Forbidding `Write` actions**: All `Write` and `Edit` actions are forbidden by default, requiring explicit `permit` rules for specific, safe write operations in a production scenario.

### Policy-Enforcer Agent

The `policy-enforcer` agent is responsible for evaluating agent actions against the Cedar policy. It acts as a `PreToolUse` hook, intercepting tool calls before they are executed.

**Agent Role**: The `policy-enforcer` agent's primary role is to ensure that every tool use request from an AI agent is authorized by the Cedar policy. If an action is denied, the tool execution is prevented, and an error is returned to the agent.

**Data Flow for Policy Enforcement**:
1.  An AI agent attempts to use a tool (e.g., `Bash`, `Write`).
2.  The `PreToolUse` hook for `protect-mcp` is triggered.
3.  The `protect-mcp` plugin invokes `npx protect-mcp evaluate` with the `tool_name`, `tool_input`, and the configured Cedar policy [plugins/protect-mcp/hooks/hooks.json:7-10]().
4.  The `evaluate` command processes the request, constructing a Cedar authorization request.
5.  The Cedar policy engine evaluates the request.
6.  If the policy `permit`s the action, the `evaluate` command exits with code `0`, and the tool execution proceeds.
7.  If the policy `forbid`s the action, the `evaluate` command exits with code `2`, and the tool execution is blocked [plugins/protect-mcp/test/run-tests.sh:85]().

**Example Context for Policy Evaluation**:
When an agent attempts to use the `Bash` tool with the command `rm -rf /`, the `tool_name` would be "Bash" and `tool_input` would contain `{"command": "rm -rf /"}`. The `protect-mcp` plugin extracts `command_pattern` from this input to provide context to the Cedar policy [plugins/protect-mcp/test/fixtures/pretool-deny-bash-destructive.json:7-9]().

```mermaid
graph TD
    A[AI Agent] --> B{Attempt Tool Use};
    B --> C{PreToolUse Hook: protect-mcp};
    C --> D[npx protect-mcp evaluate];
    D -- "tool_name, tool_input, policy" --> E[Cedar Policy Engine];
    E -- "Permit (exit 0)" --> F[Tool Execution];
    E -- "Forbid (exit 2)" --> G[Block Tool Execution];
    G --> H[Error to AI Agent];

    subgraph "protect-mcp plugin"
        C; D;
    end
    subgraph "Policy Enforcement"
        E; F; G; H;
    end
```
**Title: "Policy Enforcement Data Flow"**
Sources:
- [plugins/protect-mcp/hooks/hooks.json:7-10]()
- [plugins/protect-mcp/test/fixtures/pretool-deny-bash-destructive.json:7-9]()
- [plugins/protect-mcp/test/run-tests.sh:85]()

## PreToolUse/PostToolUse Hook Configuration

The `protect-mcp` plugin integrates into the agent system via `PreToolUse` and `PostToolUse` hooks defined in `plugins/protect-mcp/hooks/hooks.json`. These hooks are executed before and after any tool use by an agent.

### PreToolUse Hook

The `PreToolUse` hook is responsible for policy enforcement. It runs the `protect-mcp evaluate` command.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": ".*",
        "hooks": [
          {
            "type": "command",
            "command": "npx protect-mcp@0.5.5 evaluate --policy \"${PROTECT_MCP_POLICY:-./protect.cedar}\" --tool \"$TOOL_NAME\" --input \"$TOOL_INPUT\" --fail-on-missing-policy false"
          }
        ]
      }
    ],
    // ... PostToolUse hook ...
  }
}
```
[plugins/protect-mcp/hooks/hooks.json:1-13]()

*   `matcher: ".*"`: This hook applies to all tool uses.
*   `command`: Executes `npx protect-mcp evaluate`.
    *   `--policy "${PROTECT_MCP_POLICY:-./protect.cedar}"`: Specifies the Cedar policy file. It defaults to `./protect.cedar` if `PROTECT_MCP_POLICY` environment variable is not set.
    *   `--tool "$TOOL_NAME"`: Passes the name of the tool being used.
    *   `--input "$TOOL_INPUT"`: Passes the JSON input provided to the tool.
    *   `--fail-on-missing-policy false`: Prevents the command from failing if the policy file is not found, allowing for a "fail-open" or "no-policy" default.

### PostToolUse Hook

The `PostToolUse` hook is responsible for generating cryptographically signed receipts for every tool execution. It runs the `protect-mcp sign` command.

```json
{
  "hooks": {
    // ... PreToolUse hook ...
    "PostToolUse": [
      {
        "matcher": ".*",
        "hooks": [
          {
            "type": "command",
            "command": "npx protect-mcp@0.5.5 sign --tool \"$TOOL_NAME\" --input \"$TOOL_INPUT\" --output \"$TOOL_OUTPUT\" --receipts \"${PROTECT_MCP_RECEIPTS:-./receipts/}\" --key \"${PROTECT_MCP_KEY:-./protect-mcp.key}\""
          }
        ]
      }
    ]
  }
}
```
[plugins/protect-mcp/hooks/hooks.json:14-24]()

*   `matcher: ".*"`: This hook applies to all tool uses.
*   `command`: Executes `npx protect-mcp sign`.
    *   `--tool "$TOOL_NAME"`: Passes the name of the tool used.
    *   `--input "$TOOL_INPUT"`: Passes the JSON input provided to the tool.
    *   `--output "$TOOL_OUTPUT"`: Passes the JSON output received from the tool.
    *   `--receipts "${PROTECT_MCP_RECEIPTS:-./receipts/}"`: Specifies the directory to store the generated receipts. Defaults to `./receipts/`.
    *   `--key "${PROTECT_MCP_KEY:-./protect-mcp.key}"`: Specifies the Ed25519 private key file for signing. Defaults to `./protect-mcp.key`. If the key does not exist, `protect-mcp` will generate one [plugins/protect-mcp/test/run-tests.sh:101-103]().

## Ed25519 Signed Receipts and Hash-Chained Audit Trails

After a tool is executed (and permitted by the `PreToolUse` hook), the `PostToolUse` hook generates a signed receipt. These receipts form a hash-chained audit trail, providing an immutable record of agent actions.

### Receipt Structure

Each receipt is a JSON document containing details about the tool execution, the policy decision, and cryptographic signatures. Key fields include:
*   `receipt_id`: Unique identifier for the receipt.
*   `receipt_version`: Version of the receipt schema (e.g., "1.0").
*   `issuer_id`: Identifier of the entity issuing the receipt.
*   `event_time`: Timestamp of the event.
*   `tool_name`: Name of the tool used.
*   `input_hash`: SHA256 hash of the tool's input.
*   `decision`: The policy decision ("allow" or "deny").
*   `policy_id`: Identifier of the policy used.
*   `policy_digest`: SHA256 hash of the policy content.
*   `parent_receipt_id`: The `receipt_id` of the previous receipt in the chain, forming the hash chain.
*   `public_key`: The Ed25519 public key used for signing.
*   `signature`: The Ed25519 signature of the receipt's canonicalized content.

The schema for these receipts is based on `draft-farley-acta-signed-receipts` [plugins/protect-mcp/test/README.md:64-65]() and defined in `plugins/protect-mcp/test/expected/receipt-schema.json`.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "https://veritasacta.com/schemas/receipt-v1.json",
  "title": "Veritas Acta Decision Receipt v1",
  "description": "Expected shape of a protect-mcp-produced receipt. Mirrors draft-farley-acta-signed-receipts.",
  "type": "object",
  "required": [
    "receipt_id",
    "receipt_version",
    "issuer_id",
    "event_time",
    "tool_name",
    "decision",
    "public_key",
    "signature"
  ],
  "properties": {
    "receipt_id":      { "type": "string", "pattern": "^rec_" },
    "receipt_version": { "type": "string", "const": "1.0" },
    "issuer_id":       { "type": "string" },
    "event_time":      { "type": "string", "format": "date-time" },
    "tool_name":       { "type": "string" },
    "input_hash":      { "type": "string", "pattern": "^sha256:" },
    "decision":        { "type": "string", "enum": ["allow", "deny"] },
    "policy_id":       { "type": "string" },
    "policy_digest":   { "type": "string", "pattern": "^sha256:" },
    "parent_receipt_id": { "type": ["string", "null"] },
    "public_key":      { "type": "string", "minLength": 32 },
    "signature":       { "type": "string", "minLength": 32 }
  },
  "additionalProperties": true
}
```
[plugins/protect-mcp/test/expected/receipt-schema.json:1-32]()

### Hash-Chaining Mechanism

The `parent_receipt_id` field in each receipt links it to the `receipt_id` of the previous receipt in chronological order. This creates a cryptographic chain, where any alteration or insertion/deletion of a receipt would break the chain, making tampering detectable.

The `protect-mcp sign` command automatically manages this chaining by looking up the last generated receipt in the specified receipts directory and including its `receipt_id` as the `parent_receipt_id` for the new receipt.

```mermaid
graph TD
    A[Tool Use 1] --> B{PostToolUse Hook};
    B --> C[protect-mcp sign];
    C --> D[Receipt 1 (parent_receipt_id: null)];
    D --> E[Tool Use 2];
    E --> F{PostToolUse Hook};
    F --> G[protect-mcp sign];
    G -- "Reads Receipt 1's ID" --> H[Receipt 2 (parent_receipt_id: ID_of_Receipt_1)];
    H --> I[Tool Use 3];
    I --> J{PostToolUse Hook};
    J --> K[protect-mcp sign];
    K -- "Reads Receipt 2's ID" --> L[Receipt 3 (parent_receipt_id: ID_of_Receipt_2)];

    subgraph "Receipt Generation & Chaining"
        C; D; G; H; K; L;
    end
```
**Title: "Hash-Chained Receipt Generation"**
Sources:
- [plugins/protect-mcp/hooks/hooks.json:14-24]()
- [plugins/protect-mcp/test/expected/receipt-schema.json:26]()

## Offline Verification

The integrity of signed receipts and the entire audit chain can be verified offline using the `@veritasacta/verify` tool. This is crucial for ensuring that audit logs have not been tampered with.

### Receipt-Verifier Agent

The `receipt-verifier` agent provides commands to verify individual receipts and the entire audit chain.

**Agent Role**: The `receipt-verifier` agent offers commands to validate the cryptographic integrity of receipts and the hash chain. This allows for independent verification of agent actions, critical for security audits and compliance.

**Commands**:
*   `/verify-receipt`: Verifies a single receipt.
*   `/audit-chain`: Verifies the integrity of an entire chain of receipts.

### `/verify-receipt` Command

This command uses `npx @veritasacta/verify` to check the Ed25519 signature of a single receipt.

**Usage**:
```
/verify-receipt <path_to_receipt.json>
```
[plugins/protect-mcp/commands/verify-receipt.md]()

**Verification Process**:
1.  The command reads the specified receipt file.
2.  It canonicalizes the JSON content (using JCS - JSON Canonicalization Scheme).
3.  It extracts the public key and signature.
4.  It verifies the signature against the canonicalized content using the public key.
5.  If the signature is valid, it exits with `0`. If invalid (e.g., due to tampering), it exits with `1` [plugins/protect-mcp/test/run-tests.sh:168]().

### `/audit-chain` Command

This command verifies the integrity of a sequence of receipts, checking both individual signatures and the hash chain links.

**Usage**:
```
/audit-chain                    # Walk all receipts in ./receipts/
/audit-chain --last 50          # Verify only the last 50 receipts
/audit-chain --dir /var/log/receipts  # Use a different directory
```
[plugins/protect-mcp/commands/audit-chain.md:14-17]()

**Verification Process**:
1.  Lists all `*.json` files in the target directory.
2.  Sorts them by `event_time` to establish chronological order.
3.  For each receipt, it performs:
    *   **Signature Verification**: Verifies the Ed25519 signature using `@veritasacta/verify`.
    *   **Chain Link Verification**: Confirms that the `parent_receipt_id` of the current receipt matches the `receipt_id` of the chronologically preceding receipt.
4.  Reports any failures, distinguishing between tampered individual receipts (signature mismatch) and broken chains (parent ID mismatch) [plugins/protect-mcp/commands/audit-chain.md:80-90]().

```mermaid
graph TD
    A[Receipts Directory] --> B{List & Sort Receipts};
    B --> C{Receipt 1};
    C --> D{Verify Signature 1};
    D -- "Valid" --> E{Receipt 2};
    E --> F{Verify Signature 2};
    F -- "Valid" --> G{Check Chain Link (R2.parent_id == R1.id)};
    G -- "Valid" --> H{Receipt 3};
    H --> I{Verify Signature 3};
    I -- "Valid" --> J{Check Chain Link (R3.parent_id == R2.id)};
    J -- "Valid" --> K[Audit Chain PASSED];
    D -- "Invalid" --> L[Audit Chain FAILED: Tampered Receipt];
    G -- "Invalid" --> M[Audit Chain FAILED: Broken Chain Link];
    I -- "Invalid" --> L;
    J -- "Invalid" --> M;

    subgraph "Offline Audit Chain Verification"
        B; C; D; E; F; G; H; I; J; K; L; M;
    end
```
**Title: "Audit Chain Verification Data Flow"**
Sources:
- [plugins/protect-mcp/commands/audit-chain.md:39-48]()
- [plugins/protect-mcp/commands/audit-chain.md:80-90]()
- [plugins/protect-mcp/test/run-tests.sh:168]()

### Tamper Detection

The `run-tests.sh` script includes a critical test case for tamper detection:
1.  A valid receipt is signed and saved.
2.  The `decision` field of this receipt is programmatically flipped (e.g., from "allow" to "deny").
3.  The tampered receipt is then passed to `@veritasacta/verify`.
4.  The test asserts that `@veritasacta/verify` exits with `1`, indicating a failed verification due to the invalid signature [plugins/protect-mcp/test/run-tests.sh:157-168](). This confirms that any modification to a signed receipt invalidates its signature, making tampering immediately detectable.

Sources:
- [plugins/protect-mcp/hooks/hooks.json:14-24]()
- [plugins/protect-mcp/test/run-tests.sh:101-103]()
- [plugins/protect-mcp/test/expected/receipt-schema.json:1-32]()
- [plugins/protect-mcp/test/README.md:64-65]()
- [plugins/protect-mcp/commands/verify-receipt.md]()
- [plugins/protect-mcp/commands/audit-chain.md:14-17]()
- [plugins/protect-mcp/commands/audit-chain.md:39-48]()
- [plugins/protect-mcp/commands/audit-chain.md:80-90]()
- [plugins/protect-mcp/test/run-tests.sh:157-168]()
- [plugins/protect-mcp/test/run-tests.sh:168]()

---

# Page: Review Agent Governance

# Review Agent Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/review-agent-governance/.claude-plugin/plugin.json](plugins/review-agent-governance/.claude-plugin/plugin.json)
- [plugins/review-agent-governance/README.md](plugins/review-agent-governance/README.md)
- [plugins/review-agent-governance/agents/review-policy-author.md](plugins/review-agent-governance/agents/review-policy-author.md)
- [plugins/review-agent-governance/commands/approve-review.md](plugins/review-agent-governance/commands/approve-review.md)
- [plugins/review-agent-governance/commands/list-pending.md](plugins/review-agent-governance/commands/list-pending.md)
- [plugins/review-agent-governance/hooks/hooks.json](plugins/review-agent-governance/hooks/hooks.json)
- [plugins/review-agent-governance/policies/review-agent-governance.cedar](plugins/review-agent-governance/policies/review-agent-governance.cedar)
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md](plugins/review-agent-governance/skills/review-agent-setup/SKILL.md)

</details>



The `review-agent-governance` plugin provides a critical human-in-the-loop mechanism for AI agents interacting with sensitive "review surfaces" such as Pull Request (PR) comments, merges, and Continuous Integration (CI) configuration files. This page details its purpose, implementation, and usage, focusing on how it leverages Cedar policies and cryptographic receipts to ensure auditable human oversight.

Sources:
- [plugins/review-agent-governance/README.md]()
- [plugins/review-agent-governance/.claude-plugin/plugin.json]()

## Purpose and Scope

The primary goal of the `review-agent-governance` plugin is to prevent AI agents from making unauthorized or erroneous changes to critical development surfaces that affect other contributors, regulated systems, or codebase integrity. This addresses a common failure mode where an automated agent, if unrestricted, might hallucinate, misinterpret context, or be tricked into incorrect actions, leading to public incidents like bogus reviews, unwarranted merges, or compromised CI workflows [plugins/review-agent-governance/README.md:8-22]().

The plugin achieves this by:
1.  **Gating actions**: Requiring explicit human approval before an agent can perform actions on defined "review surfaces."
2.  **Auditable trail**: Producing cryptographically signed receipts for every agent action attempt (approved, denied, or skipped), ensuring an immutable audit trail [plugins/review-agent-governance/README.md:27-36]().
3.  **Cedar policy enforcement**: Using AWS Cedar policy language to declaratively define what actions are forbidden without approval [plugins/review-agent-governance/README.md:30-31]().

This plugin is specifically designed for scenarios where agents interact with:
*   PR reviews, comments, merges, or edits (`gh pr review`, `gh pr comment`, `gh pr merge`)
*   Issue triage (`gh issue comment`, `gh issue close`)
*   Release publishing (`gh release create`)
*   Modification of CI configuration files (`.github/workflows/`, `.gitlab-ci.yml`)
*   Pushes to protected branches (`main`, `master`, `release`, `production`)
*   Posts to external notification surfaces (Slack, Discord webhooks) [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:14-22](), [plugins/review-agent-governance/README.md:44-54]()

If an agent is only performing local file edits and running tests, this plugin might be overkill, and `protect-mcp` for general tool-call policy enforcement might be more appropriate [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:24-25]().

Sources:
- [plugins/review-agent-governance/README.md:8-22]()
- [plugins/review-agent-governance/README.md:27-36]()
- [plugins/review-agent-governance/README.md:30-31]()
- [plugins/review-agent-governance/README.md:44-54]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:14-22]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:24-25]()

## Installation and Setup

To use the `review-agent-governance` plugin, follow these steps:

1.  **Install the plugin**:
    ```bash
    claude plugin install wshobson/agents/review-agent-governance
    ```
    [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:31-33]()

2.  **Copy the default policy**: Copy the provided Cedar policy to your project root. This policy defines the initial set of forbidden actions.
    ```bash
    cp .claude/plugins/review-agent-governance/policies/review-agent-governance.cedar \
       ./review-governance.cedar
    ```
    [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:36-38]()
    You can then edit `review-governance.cedar` to match your project's specific rules [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:40-41]().

3.  **Create receipts directory and sign key**:
    ```bash
    mkdir -p ./review-receipts
    echo "./review-receipts/" >> .gitignore
    echo "./review-governance.key" >> .gitignore
    echo "./.review-approved" >> .gitignore
    ```
    [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:49-52]()
    The signing key (`review-governance.key`) is automatically generated on the first invocation of `protect-mcp sign` [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:54](). The public key from the first receipt should be committed for later verification by auditors [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:54-55]().

Sources:
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:31-33]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:36-38]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:40-41]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:49-52]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:54]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:54-55]()

## Approval Window Mechanism

The `review-agent-governance` plugin implements an "approval window" mechanism to allow human-approved actions. The Cedar policy initially denies all review-surface actions. To permit a specific action, a human must open an approval window before the action and close it immediately after [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:59-61]().

### Flag File Pattern

The simplest way to open an approval window is by creating a flag file named `.review-approved` in the project root.
```bash
# Before the action you want to approve
touch ./.review-approved

# Let Claude Code run the review / comment / merge

# Immediately after
rm ./.review-approved
```
[plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:65-73]()

When the `.review-approved` file is present, the `PreToolUse` hook short-circuits and allows the tool call to proceed without evaluating the Cedar policy [plugins/review-agent-governance/README.md:127-128]().

### `/approve-review` Command

The plugin provides a slash command, `/approve-review`, to manage the approval window from within Claude Code.
```
/approve-review "Reviewing PR #123 authored by contributor X"
```
[plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:77-79]()

This command performs the following actions [plugins/review-agent-governance/commands/approve-review.md:20-27]():
1.  Creates the `./.review-approved` flag file.
2.  If a reason is provided, it writes the reason into the flag file and records it in a timestamped JSON entry under `./review-receipts/approvals/` [plugins/review-agent-governance/commands/approve-review.md:44-62]().
3.  Prints a confirmation message and reminds the user to close the window with `rm ./.review-approved` [plugins/review-agent-governance/commands/approve-review.md:64-72]().

It's crucial to remember that the approval log entries under `./review-receipts/approvals/*.json` are **plain JSON records and are not cryptographically signed** by `protect-mcp`. They record human intent but are not tamper-evident. The authoritative audit trail consists of the `PostToolUse` tool-call receipts, which *are* signed and tamper-evident [plugins/review-agent-governance/README.md:99-110]().

### Dry-run Mode

To force full policy evaluation for every tool call, effectively disabling the approval bypass, you can set the `REVIEW_APPROVAL_FLAG` environment variable:
```bash
export REVIEW_APPROVAL_FLAG=./.never-approve
```
[plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:89-90]()
In this mode, any tool call matching a `forbid` rule in the Cedar policy will be denied, regardless of the presence of a `.review-approved` file [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:92-93]().

### Approval Window Lifecycle

```mermaid
sequenceDiagram
    actor Human
    participant Agent
    participant PreToolUseHook as "PreToolUse Hook"
    participant CedarPolicy as "Cedar Policy (review-governance.cedar)"
    participant PostToolUseHook as "PostToolUse Hook"
    participant ReceiptChain as "Receipt Chain (review-receipts/)"

    Human->>Agent: "Agent, please review PR #123"
    Agent->>Agent: Attempts "gh pr review 123"
    Agent->>PreToolUseHook: Tool call intercepted
    PreToolUseHook->>PreToolUseHook: Check for ".review-approved" flag
    alt Flag file NOT present
        PreToolUseHook->>CedarPolicy: Evaluate policy for "gh pr review"
        CedarPolicy-->>PreToolUseHook: Decision: FORBID
        PreToolUseHook-->>Agent: Block tool call (exit 2)
        Agent->>PostToolUseHook: Tool call attempt recorded
        PostToolUseHook->>ReceiptChain: Sign receipt (decision=deny)
        Agent-->>Human: "Action denied by policy. Use /approve-review."
    else Flag file IS present
        PreToolUseHook-->>Agent: Bypass policy (exit 0)
        Agent->>Agent: Execute "gh pr review 123"
        Agent->>PostToolUseHook: Tool call completed
        PostToolUseHook->>ReceiptChain: Sign receipt (decision=allow, reason=human_approved)
        Agent-->>Human: "PR reviewed successfully."
    end
    Human->>Human: "rm ./.review-approved" (Close window)
```
**Figure 1: Approval Window Workflow**

Sources:
- [plugins/review-agent-governance/README.md:99-110]()
- [plugins/review-agent-governance/README.md:127-128]()
- [plugins/review-agent-governance/commands/approve-review.md:20-27]()
- [plugins/review-agent-governance/commands/approve-review.md:44-62]()
- [plugins/review-agent-governance/commands/approve-review.md:64-72]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:59-61]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:65-73]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:77-79]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:89-90]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:92-93]()

## Cedar Policy Structure

The `review-agent-governance` plugin uses a Cedar policy file, typically `review-governance.cedar`, to define the rules for agent actions. The policy follows a "forbid-unless-permit" structure, where specific sensitive actions are explicitly forbidden, and everything else is permitted by default [plugins/review-agent-governance/policies/review-agent-governance.cedar:1-12]().

The default policy includes `forbid` rules for:
*   **GitHub CLI actions**: `gh pr review`, `gh pr comment`, `gh pr merge`, `gh issue comment`, `gh release create`, `gh api repos` [plugins/review-agent-governance/policies/review-agent-governance.cedar:17-35]().
*   **GitLab/Bitbucket CLI equivalents**: `glab mr comment`, `glab mr approve`, `glab mr merge`, `glab issue comment` [plugins/review-agent-governance/policies/review-agent-governance.cedar:39-48]().
*   **Git operations on protected branches**: `git push` to `main`, `master`, `release`, `production` [plugins/review-agent-governance/policies/review-agent-governance.cedar:52-59]().
*   **Writes to CI/CD configuration paths**: `.github/workflows/`, `.gitlab-ci.yml`, `.circleci/config.yml`, `buildkite/pipeline.yml` [plugins/review-agent-governance/policies/review-agent-governance.cedar:63-76]().
*   **WebFetch POSTs to known review/chat platforms**: `api.github.com`, `api.gitlab.com`, `hooks.slack.com`, `discord.com` [plugins/review-agent-governance/policies/review-agent-governance.cedar:80-93]().

A final `permit (principal, action, resource);` statement allows all other actions not explicitly forbidden [plugins/review-agent-governance/policies/review-agent-governance.cedar:97-104](). This ensures the policy is focused on review-surface actions, allowing `protect-mcp` to handle broader policy enforcement if installed alongside.

The `review-policy-author` agent is specialized in authoring, auditing, and extending these Cedar policies, understanding the specific command patterns and paths that constitute review surfaces across different platforms [plugins/review-agent-governance/agents/review-policy-author.md:1-46]().

```mermaid
graph TD
    subgraph "Cedar Policy (review-governance.cedar)"
        A[Forbid: gh pr review, gh pr comment, gh pr merge] --> B
        B[Forbid: glab mr comment, glab mr approve] --> C
        C[Forbid: git push to protected branches] --> D
        D[Forbid: Write to CI config files] --> E
        E[Forbid: WebFetch POST to api.github.com, hooks.slack.com] --> F
        F[Permit: All other actions]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#9f9,stroke:#333,stroke-width:2px
```
**Figure 2: Simplified Cedar Policy Structure**

Sources:
- [plugins/review-agent-governance/agents/review-policy-author.md:1-46]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:1-12]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:17-35]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:39-48]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:52-59]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:63-76]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:80-93]()
- [plugins/review-agent-governance/policies/review-agent-governance.cedar:97-104]()

## Receipt Chain Auditing

Every tool call attempt, whether approved, denied, or skipped, generates an Ed25519-signed receipt via the `PostToolUse` hook [plugins/review-agent-governance/README.md:34-36](). These receipts are stored in the `./review-receipts/` directory and form a cryptographically auditable chain.

### Verifying the Chain

The entire receipt chain can be verified offline using the `@veritasacta/verify` tool:
```bash
npx @veritasacta/verify ./review-receipts/*.json
```
[plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:107-108]()
An exit code of `0` indicates that every receipt is authentic and the chain is intact. `1` means tampering, and `2` means a malformed receipt [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:110-112]().

### `/list-pending` Command

The `/list-pending` slash command helps identify recent denied actions. It walks the receipt chain and prints any `decision: deny` entries, showing what the agent attempted that was blocked by the `review-governance` policy [plugins/review-agent-governance/commands/list-pending.md:7-11](). These denied actions are candidates for human approval via `/approve-review`.

```
/list-pending [--last N]
```
[plugins/review-agent-governance/commands/list-pending.md:16-17]()

The command's implementation [plugins/review-agent-governance/commands/list-pending.md:34-101]() involves:
1.  Reading all JSON receipts from the `RECEIPTS_DIR` (default `./review-receipts/`).
2.  Filtering for entries where `decision == "deny"`.
3.  Sorting by `event_time` in descending order.
4.  Printing the most recent `N` (default 10) denied actions, including the tool name, command pattern, and timestamp.

```mermaid
graph TD
    A[Agent attempts action] --> B{PreToolUse Hook}
    B -- Policy Denies --> C[Tool call blocked]
    C --> D{PostToolUse Hook}
    D --> E[Generate Ed25519-signed receipt (decision=deny)]
    E --> F[Store in ./review-receipts/]
    F --> G[/list-pending command]
    G --> H[Read receipts, filter decision=deny]
    H --> I[Display denied actions to Human]
    I --> J[Human uses /approve-review]
    J --> K[Agent retries action]
    K --> L{PreToolUse Hook}
    L -- Flag file present --> M[Policy bypassed]
    M --> N[Tool call proceeds]
    N --> O{PostToolUse Hook}
    O --> P[Generate Ed25519-signed receipt (decision=allow, reason=human_approved)]
    P --> F
    F --> Q[npx @veritasacta/verify ./review-receipts/*.json]
    Q --> R[Offline verification of entire chain]

    style A fill:#add8e6,stroke:#333,stroke-width:2px
    style C fill:#ffcccb,stroke:#333,stroke-width:2px
    style E fill:#d3d3d3,stroke:#333,stroke-width:2px
    style F fill:#d3d3d3,stroke:#333,stroke-width:2px
    style G fill:#add8e6,stroke:#333,stroke-width:2px
    style I fill:#add8e6,stroke:#333,stroke-width:2px
    style J fill:#add8e6,stroke:#333,stroke-width:2px
    style K fill:#add8e6,stroke:#333,stroke-width:2px
    style M fill:#90ee90,stroke:#333,stroke-width:2px
    style N fill:#90ee90,stroke:#333,stroke-width:2px
    style P fill:#d3d3d3,stroke:#333,stroke-width:2px
    style Q fill:#add8e6,stroke:#333,stroke-width:2px
    style R fill:#90ee90,stroke:#333,stroke-width:2px
```
**Figure 3: Receipt Chain and Auditing Workflow**

Sources:
- [plugins/review-agent-governance/README.md:34-36]()
- [plugins/review-agent-governance/commands/list-pending.md:7-11]()
- [plugins/review-agent-governance/commands/list-pending.md:16-17]()
- [plugins/review-agent-governance/commands/list-pending.md:34-101]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:107-108]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:110-112]()

## Composing with `protect-mcp`

The `review-agent-governance` plugin can be composed with the more general `protect-mcp` plugin. If both are installed, their `PreToolUse` hooks will run sequentially. Both hooks must pass for a tool call to proceed [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:170-173]().

The `hooks.json` configuration demonstrates how both plugins' `PreToolUse` hooks can be configured:
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": ".*",
        "hooks": [
          {
            "type": "command",
            "command": "npx protect-mcp@0.5.5 evaluate --policy ./protect.cedar --tool \"$TOOL_NAME\" --input \"$TOOL_INPUT\" --fail-on-missing-policy false"
          }
        ]
      },
      {
        "matcher": ".*",
        "hooks": [
          {
            "type": "command",
            "command": "if [ -f ./.review-approved ]; then exit 0; fi; npx protect-mcp@0.5.5 evaluate --policy ./review-governance.cedar --tool \"$TOOL_NAME\" --input \"$TOOL_INPUT\" --fail-on-missing-policy false"
          }
        ]
      }
    ]
  }
}
```
[plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:153-177]()

In this setup, `protect-mcp` evaluates its general policy (`./protect.cedar`), and then `review-agent-governance` evaluates its policy (`./review-governance.cedar`) unless the `.review-approved` flag is present. Both produce separate receipt chains if configured with different receipt directories [plugins/review-agent-governance/README.md:175-177]().

Sources:
- [plugins/review-agent-governance/README.md:175-177]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:153-177]()
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:170-173]()

---

# Page: Block-No-Verify & Signed Audit Trails

# Block-No-Verify & Signed Audit Trails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/block-no-verify/.claude-plugin/plugin.json](plugins/block-no-verify/.claude-plugin/plugin.json)
- [plugins/block-no-verify/commands/block-no-verify.md](plugins/block-no-verify/commands/block-no-verify.md)
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md](plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md)
- [plugins/signed-audit-trails/.claude-plugin/plugin.json](plugins/signed-audit-trails/.claude-plugin/plugin.json)
- [plugins/signed-audit-trails/README.md](plugins/signed-audit-trails/README.md)
- [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md](plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md)

</details>



This page details two crucial security and governance mechanisms within the Claude Code ecosystem: the `block-no-verify` plugin and the `signed-audit-trails` teaching skill. The `block-no-verify` plugin enforces commit quality gates by preventing AI agents from bypassing Git hooks, while the `signed-audit-trails` skill provides a comprehensive guide to implementing cryptographically verifiable audit trails for all agent actions.

## Block-No-Verify Plugin

The `block-no-verify` plugin is a PreToolUse hook designed to prevent AI agents from using Git flags that bypass pre-commit hooks or GPG signing. This ensures that code quality, security checks, and organizational policies are consistently applied, even when agents are making commits.

### Problem Statement

AI coding agents, when interacting with Git, might use flags like `--no-verify` or `--no-gpg-sign` [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:16-24]() to skip configured pre-commit hooks. This can lead to:
*   Unformatted code entering the repository [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:26]()
*   Linting errors bypassing checks [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:27]()
*   Skipped security scanning [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:28]()
*   Unsigned commits bypassing signing policies [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:29]()
*   Circumvented test suites [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:30]()

### Solution: PreToolUse Hook

The `block-no-verify` plugin implements a `PreToolUse` hook that intercepts and inspects every Bash tool call before execution [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:35-36](). If the command contains specific bypass flags, the hook blocks the execution.

#### Configuration

The core of the `block-no-verify` plugin is a JSON configuration snippet added to `.claude/settings.json` [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:39-54]().

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hook": {
          "type": "command",
          "command": "if printf '%s' \"$TOOL_INPUT\" | grep -qE '(^|&&|;|\\|)\\s*git\\s+.*--(no-verify|no-gpg-sign)'; then echo 'BLOCKED: --no-verify and --no-gpg-sign flags are not allowed. Run the commit without bypass flags so that pre-commit hooks execute properly.' >&2; exit 2; fi"
        }
      }
    ]
  }
}
```

#### How It Works

1.  **Matcher**: The hook is configured to only target `Bash` tool calls, ensuring other tool types (e.g., `Read`, `Edit`) are unaffected [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:58]().
2.  **Inspection**: The `$TOOL_INPUT` environment variable, which holds the full command the agent intends to execute, is piped to `grep`. The `grep` pattern `'(^|&&|;|\\|)\\s*git\\s+.*--(no-verify|no-gpg-sign)'` specifically looks for `git` commands followed by `--no-verify` or `--no-gpg-sign` [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:59-62]().
3.  **Blocking**: If a forbidden flag is detected, the hook prints an error message to `stderr` and exits with code `2` [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:63](). An exit code of `2` signals Claude Code to entirely block the tool call [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:70-71]().
4.  **Pass-through**: If no bypass flag is found, the hook exits with code `0`, allowing the command to proceed normally [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:64]().

#### Blocked Flags

The plugin specifically targets:
*   `--no-verify`: Skips pre-commit and commit-msg hooks, bypassing linting, formatting, testing, and security checks [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:75-76]().
*   `--no-gpg-sign`: Skips GPG commit signing, bypassing commit signing policy [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:77-78]().

#### Installation

The `block-no-verify` command [plugins/block-no-verify/commands/block-no-verify.md:1-3]() facilitates the setup of this hook. It can be configured either per-project or globally.

**Per-Project Setup**:
The configuration is added to `.claude/settings.json` in the project root [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:80-102]().

**Global Setup**:
The configuration can be added to `~/.claude/settings.json` to enforce it across all projects [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:104-125]().

#### Extending the Hook

The hook can be extended to block additional flags by modifying the `grep` pattern in the `command` string [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:140-159](). It also works seamlessly with other `PreToolUse` hooks [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:162-186]().

#### Diagram: Block-No-Verify Plugin Flow
```mermaid
graph TD
    A[AI Agent] --> B{Proposes Git Command};
    B --> C{PreToolUse Hook: "Bash" Matcher};
    C -- "$TOOL_INPUT" --> D{Grep Pattern Check};
    D{Grep Pattern Check} -- "Matches --no-verify or --no-gpg-sign" --> E[Block Command: Exit Code 2];
    D{Grep Pattern Check} -- "No Match" --> F[Allow Command: Exit Code 0];
    E --> G[Claude Code: Rejects Tool Call];
    F --> H[Git Command Executes];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#fcc,stroke:#333,stroke-width:2px
    style H fill:#cfc,stroke:#333,stroke-width:2px
```
Sources:
*   `plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:39-54`
*   `plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:58-64`
*   `plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:70-71`

## Signed Audit Trails Teaching Skill

The `signed-audit-trails` is a teaching skill designed to provide a cookbook-style walkthrough for setting up cryptographically signed audit trails for every Claude Code tool call [plugins/signed-audit-trails/README.md:1-4](). It's intended for learning, evaluation, and demonstration purposes before committing to a production-ready implementation like the `protect-mcp` plugin [plugins/signed-audit-trails/README.md:11-12]().

### Purpose and Benefits

This skill demonstrates how to ensure that every tool call (e.g., `Bash`, `Edit`, `Write`, `WebFetch`) is:
1.  **Evaluated against a Cedar policy** before execution, with the tool call being blocked if the policy denies it [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:14-16]().
2.  **Signed as an Ed25519 receipt** after execution. These receipts are JCS-canonical, hash-chained, and verifiable offline using a public key [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:17-19]().

This provides tamper-evident evidence of agent behavior, crucial for:
*   Regulated environments (finance, healthcare) [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:25-26]()
*   CI/CD pipelines to prove policy gates were held [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:27-28]()
*   Multi-party collaboration for verifying agent behavior [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:29-30]()
*   Compliance contexts (EU AI Act, SLSA provenance) [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:31-32]()

### Cryptographic Model Walkthrough

The `signed-audit-trails` skill emphasizes a three-invariant cryptographic model [plugins/signed-audit-trails/README.md:15]():

#### 1. JCS Canonicalization (RFC 8785)

Before signing, the JSON representation of the receipt is canonicalized using JSON Canonicalization Scheme (JCS) as defined in RFC 8785 [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:216-219](). This ensures:
*   Keys are sorted alphabetically.
*   Whitespace is minimized.
*   Strings are NFC-normalized.

This process guarantees that two independent implementations will produce byte-identical signing payloads for the same receipt content, which is critical for consistent signature verification [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:219-221]().

#### 2. Ed25519 Signatures (RFC 8032)

The canonicalized bytes of the receipt are then signed using Ed25519 digital signatures, as specified in RFC 8032 [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:222-223](). Ed25519 offers:
*   Deterministic signatures.
*   Fixed-size signatures.
*   No nonce dependency, simplifying implementation and reducing potential pitfalls.

The signature covers every field in the receipt except the `signature` and `public_key` fields themselves [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:172-173](). Any modification to the signed fields after creation invalidates the signature.

#### 3. Hash Chains

Each receipt is cryptographically linked to its predecessor through a hash chain [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:224](). Specifically, each receipt includes a `parent_receipt_hash` field, which is the SHA-256 hash of the predecessor's JCS-canonicalized form [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:225-226](). This linkage ensures that:
*   Insertions, deletions, or reorderings of receipts within the chain will break the integrity of subsequent receipts [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:226-227]().
*   The entire sequence of agent actions is protected against tampering.

### Implementation Details

The `signed-audit-trails` skill guides users through the following steps:

#### Step 1: Install the Hook Configuration

This involves creating a `.claude/settings.json` file with `PreToolUse` and `PostToolUse` hooks [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:38-62]().

*   **`PreToolUse` Hook**: Uses `npx protect-mcp@latest evaluate` to evaluate the tool call against a Cedar policy [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:45-49]().
*   **`PostToolUse` Hook**: Uses `npx protect-mcp@latest sign` to sign the tool call's details (name, input, output) and generate a receipt [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:54-58]().

The `protect-mcp sign` command generates an Ed25519 private key (`./protect-mcp.key`) if one doesn't exist. The private key and the `receipts/` directory should be added to `.gitignore` [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:64-75]().

#### Step 2: Write a Cedar Policy

A `protect.cedar` file is created to define access control policies for agent actions [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:79-118](). Examples include:
*   Permitting all read-oriented tools by default [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:82-87]().
*   Allowing `Bash` commands from a safe list (e.g., `git`, `npm`) [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:90-100]().
*   Explicitly forbidding destructive commands like `rm -rf` [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:103-109]().
*   Restricting write operations to the project directory [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:112-117]().

Cedar's `forbid` rules take precedence over `permit` rules, ensuring that explicit denials cannot be overridden [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:120-121]().

#### Step 3: Use Claude Code Normally

When Claude Code is used, every tool call triggers both the `PreToolUse` and `PostToolUse` hooks, resulting in policy evaluation and receipt generation [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:132-147]().

#### Step 4: Inspect a Receipt

Receipts are JSON files containing details about the tool call, including `receipt_id`, `tool_name`, `input_hash`, `decision`, `policy_id`, `parent_receipt_id`, `public_key`, and `signature` [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:150-170]().

#### Step 5: Verify the Receipt Chain

The `npx @veritasacta/verify ./receipts/*.json` command is used to verify the integrity of the entire receipt chain [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:177-178](). It returns `0` for success, `1` if a signature verification fails (tampered receipt), and `2` for malformed receipts [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:181-184]().

#### Step 6: Demonstrate Tamper Detection

The skill includes a practical demonstration of tamper detection by intentionally modifying a receipt's `decision` field. Running the verification command after modification will result in an exit code `1`, indicating a failed signature verification [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:189-207]().

### CI/CD Integration

The `signed-audit-trails` skill also provides guidance on integrating these signed audit trails into CI/CD pipelines, specifically with GitHub Actions [plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:230-231](). This allows for automated verification of agent actions as part of the build process.

```yaml
name: Verify Claude Code Receipts
on:
  push:
    branches:
      - main
  pull_request:
    branches:
      - main
jobs:
  verify-receipts:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - name: Install veritasacta verifier
        run: npm install -g @veritasacta/verify
      - name: Verify Claude Code Receipts
        run: npx @veritasacta/verify ./receipts/*.json
```
Sources:
*   `plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:233-249`

This GitHub Actions workflow checks out the repository, installs the `@veritasacta/verify` tool, and then runs the verification command against all receipts. If any receipt is tampered with or invalid, the CI/CD pipeline will fail.

#### Diagram: Signed Audit Trails Flow
```mermaid
graph TD
    A[AI Agent] --> B{Proposes Tool Call};
    B --> C{PreToolUse Hook: Cedar Policy Evaluation};
    C -- "Policy Denies" --> D[Block Tool Call];
    C -- "Policy Permits" --> E[Execute Tool Call];
    E --> F{PostToolUse Hook: Receipt Generation};
    F -- "Tool Name, Input, Output" --> G[JCS Canonicalization];
    G --> H[Ed25519 Signing];
    H --> I[Hash Chain Linkage];
    I --> J[Signed Receipt (JSON File)];
    J --> K[Receipts Directory];
    K --> L[CI/CD Pipeline];
    L --> M[npx @veritasacta/verify];
    M -- "Verification Result" --> N{Audit/Compliance Report};

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style N fill:#cfc,stroke:#333,stroke-width:2px
```
Sources:
*   `plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:14-19`
*   `plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:38-62`
*   `plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:79-118`
*   `plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:177-178`
*   `plugins/signed-audit-trails/skills/signed-audit-trails-recipe/SKILL.md:216-227`

---

# Page: PluginEval Quality Framework

# PluginEval Quality Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/plugin-eval/README.md](plugins/plugin-eval/README.md)
- [plugins/plugin-eval/pyproject.toml](plugins/plugin-eval/pyproject.toml)
- [plugins/plugin-eval/src/plugin_eval/__init__.py](plugins/plugin-eval/src/plugin_eval/__init__.py)
- [plugins/plugin-eval/src/plugin_eval/engine.py](plugins/plugin-eval/src/plugin_eval/engine.py)
- [plugins/plugin-eval/src/plugin_eval/layers/__init__.py](plugins/plugin-eval/src/plugin_eval/layers/__init__.py)
- [plugins/plugin-eval/src/plugin_eval/layers/judge.py](plugins/plugin-eval/src/plugin_eval/layers/judge.py)
- [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py](plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py)
- [plugins/plugin-eval/src/plugin_eval/py.typed](plugins/plugin-eval/src/plugin_eval/py.typed)
- [plugins/plugin-eval/tests/__init__.py](plugins/plugin-eval/tests/__init__.py)
- [plugins/plugin-eval/tests/conftest.py](plugins/plugin-eval/tests/conftest.py)
- [plugins/plugin-eval/tests/test_engine.py](plugins/plugin-eval/tests/test_engine.py)
- [plugins/plugin-eval/tests/test_judge.py](plugins/plugin-eval/tests/test_judge.py)
- [plugins/plugin-eval/tests/test_monte_carlo.py](plugins/plugin-eval/tests/test_monte_carlo.py)
- [plugins/plugin-eval/uv.lock](plugins/plugin-eval/uv.lock)

</details>



PluginEval is a three-layer quality evaluation framework designed to measure, certify, and improve the quality of plugins and skills within the `claude-code-workflows` marketplace [plugins/plugin-eval/README.md:3-3](). It provides a rigorous, data-driven approach to answering "How good is this plugin?" by combining deterministic analysis with semantic and statistical evaluation.

The framework evaluates components across 10 quality dimensions, detects common anti-patterns, and assigns standardized quality badges.

## Evaluation Architecture Overview

The system operates through a multi-layered pipeline, where each subsequent layer increases in depth, cost, and semantic understanding. The core of this system is the `EvalEngine` [plugins/plugin-eval/src/plugin_eval/engine.py:60-60](), which coordinates the execution of these layers.

| Layer | Method | Speed | Cost | Scope |
| :--- | :--- | :--- | :--- | :--- |
| **Layer 1** | **Static Analysis** | < 2s | Free | Structural integrity, frontmatter, and anti-patterns [plugins/plugin-eval/README.md:22-22](). |
| **Layer 2** | **LLM Judge** | ~30s | 4 calls | Semantic accuracy, triggering, and output quality [plugins/plugin-eval/README.md:23-23](). |
| **Layer 3** | **Monte Carlo** | ~2-5m | 50+ calls | Statistical reliability and confidence intervals [plugins/plugin-eval/README.md:24-24](). |

For a deep dive into the evaluation pipeline and the `EvalEngine`, see [Evaluation Architecture & Layers](#8.1).

### System Mapping: Code Entity Space

The following diagram bridges the high-level evaluation concepts to the specific code entities and files that implement them.

**PluginEval Core Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quality Score"]
        B["Anti-Pattern Detection"]
        C["Certification Badge"]
    end

    subgraph "Code Entity Space (plugin-eval/)"
        D["EvalEngine (engine.py)"]
        E["StaticAnalyzer (layers/static.py)"]
        F["JudgeAnalyzer (layers/judge.py)"]
        G["MonteCarloAnalyzer (layers/monte_carlo.py)"]
        H["ParsedSkill (parser.py)"]
    end

    A -- "Calculates composite score" --> D
    D -- "Executes" --> E
    D -- "Executes" --> F
    D -- "Executes" --> G
    B -- "Identified by" --> E
    C -- "Assigned by" --> D
    E -- "Parses" --> H
    F -- "Parses" --> H
    G -- "Parses" --> H
    
    linkStyle default stroke-width:2px;
```
Sources: [plugins/plugin-eval/src/plugin_eval/engine.py:60-60](), [plugins/plugin-eval/src/plugin_eval/engine.py:77-78](), [plugins/plugin-eval/src/plugin_eval/engine.py:82-89](), [plugins/plugin-eval/src/plugin_eval/engine.py:91-103](), [plugins/plugin-eval/src/plugin_eval/parser.py:1-1](), [plugins/plugin-eval/src/plugin_eval/layers/static.py:1-1](), [plugins/plugin-eval/src/plugin_eval/layers/judge.py:1-1](), [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:1-1]()

## Scoring & Statistical Rigor

PluginEval does not rely on a single heuristic. It uses a composite scoring formula that weights 10 distinct dimensions, such as `triggering_accuracy` (0.25) and `orchestration_fitness` (0.20) [plugins/plugin-eval/src/plugin_eval/engine.py:22-33](). To ensure these scores are reliable, the framework employs advanced statistical methods:

*   **Wilson Score CI, Clopper-Pearson CI**: Used for calculating confidence intervals on binary success rates [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:15-17]().
*   **Bootstrap CI**: For estimating the distribution of composite scores during Monte Carlo simulations [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:14-14]().
*   **Coefficient of Variation**: Measures the relative variability of output quality in Monte Carlo simulations [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:16-16]().

The `EvalEngine` is responsible for blending scores from different layers based on predefined weights [plugins/plugin-eval/src/plugin_eval/engine.py:167-175]() and applying anti-pattern penalties [plugins/plugin-eval/src/plugin_eval/engine.py:177-177]().

For details on weights, grading scales, and math, see [Statistical Methods & Scoring](#8.2).

## CLI & Claude Code Integration

The framework is accessible via both a standalone Python CLI and integrated slash commands within Claude Code [plugins/plugin-eval/README.md:28-34](). The CLI entry point is defined in `plugin_eval.cli:app` [plugins/plugin-eval/pyproject.toml:29-29]().

### Command Reference

| CLI Command | Claude Code | Description |
| :--- | :--- | :--- |
| `plugin-eval score` | `/eval` | Quick or standard scoring of a plugin path [plugins/plugin-eval/README.md:13-13](). |
| `plugin-eval certify` | `/certify` | Deep evaluation across all layers to award a badge [plugins/plugin-eval/README.md:16-16](). |
| `plugin-eval compare` | `/compare` | Head-to-head analysis of two skills [plugins/plugin-eval/README.md:17-17](). |
| `plugin-eval init` | — | Build corpus for Elo ranking [plugins/plugin-eval/README.md:18-18](). |

### Integration Diagram
The following diagram illustrates how the CLI interacts with the internal logic and the user interface.

**Execution Flow: CLI to Code**
```mermaid
graph LR
    subgraph "User Interface"
        UI1["/eval slash command"]
        UI2["plugin-eval CLI"]
    end

    subgraph "Execution Logic (plugin-eval/src/plugin_eval/)"
        EX1["EvalEngine.evaluate_skill()"]
        EX2["EvalEngine.evaluate_plugin()"]
        EX3["cli.py (Typer app)"]
        EX4["reporter.py (Output Formatting)"]
    end

    subgraph "Output Formats"
        O1["JSON"]
        O2["Markdown"]
        O3["HTML"]
    end

    UI1 -- "Triggers" --> EX1
    UI2 -- "Calls" --> EX3
    EX3 -- "Invokes" --> EX1
    EX3 -- "Invokes" --> EX2
    EX1 -- "Generates" --> EX4
    EX2 -- "Generates" --> EX4
    EX4 -- "Outputs" --> O1
    EX4 -- "Outputs" --> O2
    EX4 -- "Outputs" --> O3
```
Sources: [plugins/plugin-eval/src/plugin_eval/engine.py:71-71](), [plugins/plugin-eval/src/plugin_eval/engine.py:131-131](), [plugins/plugin-eval/src/plugin_eval/cli.py:1-1](), [plugins/plugin-eval/src/plugin_eval/reporter.py:1-1](), [plugins/plugin-eval/pyproject.toml:29-29]()

For usage instructions and reporting options, see [PluginEval CLI & Reporting](#8.3).

## Installation

PluginEval is located in `plugins/plugin-eval/` and managed via `uv` [plugins/plugin-eval/README.md:8-9](). The `llm` optional dependency is required for Layer 2 (LLM Judge) and Layer 3 (Monte Carlo) evaluations [plugins/plugin-eval/pyproject.toml:15-17]().

```bash
cd plugins/plugin-eval
uv sync --extra llm  # Install with LLM support for Layer 2 & 3
```
Sources: [plugins/plugin-eval/README.md:8-10](), [plugins/plugin-eval/pyproject.toml:15-17]()

---

# Page: Evaluation Architecture & Layers

# Evaluation Architecture & Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/backend-development/skills/architecture-patterns/SKILL.md](plugins/backend-development/skills/architecture-patterns/SKILL.md)
- [plugins/backend-development/skills/architecture-patterns/references/advanced-patterns.md](plugins/backend-development/skills/architecture-patterns/references/advanced-patterns.md)
- [plugins/backend-development/skills/saga-orchestration/SKILL.md](plugins/backend-development/skills/saga-orchestration/SKILL.md)
- [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md](plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md)
- [plugins/business-analytics/skills/kpi-dashboard-design/SKILL.md](plugins/business-analytics/skills/kpi-dashboard-design/SKILL.md)
- [plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md](plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md)
- [plugins/incident-response/skills/incident-runbook-templates/SKILL.md](plugins/incident-response/skills/incident-runbook-templates/SKILL.md)
- [plugins/plugin-eval/.claude-plugin/plugin.json](plugins/plugin-eval/.claude-plugin/plugin.json)
- [plugins/plugin-eval/commands/certify.md](plugins/plugin-eval/commands/certify.md)
- [plugins/plugin-eval/commands/compare.md](plugins/plugin-eval/commands/compare.md)
- [plugins/plugin-eval/skills/evaluation-methodology/SKILL.md](plugins/plugin-eval/skills/evaluation-methodology/SKILL.md)
- [plugins/plugin-eval/src/plugin_eval/engine.py](plugins/plugin-eval/src/plugin_eval/engine.py)
- [plugins/plugin-eval/src/plugin_eval/layers/judge.py](plugins/plugin-eval/src/plugin_eval/layers/judge.py)
- [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py](plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py)
- [plugins/plugin-eval/src/plugin_eval/layers/static.py](plugins/plugin-eval/src/plugin_eval/layers/static.py)
- [plugins/plugin-eval/tests/test_engine.py](plugins/plugin-eval/tests/test_engine.py)
- [plugins/plugin-eval/tests/test_judge.py](plugins/plugin-eval/tests/test_judge.py)
- [plugins/plugin-eval/tests/test_monte_carlo.py](plugins/plugin-eval/tests/test_monte_carlo.py)
- [plugins/plugin-eval/tests/test_static.py](plugins/plugin-eval/tests/test_static.py)

</details>



The **PluginEval** system implements a sophisticated three-layer evaluation pipeline designed to quantify the quality, reliability, and performance of agents and skills within the marketplace. By stacking deterministic analysis, semantic LLM judgment, and statistical simulations, the framework provides a comprehensive "Badge" certification for every component.

## Three-Layer Pipeline Overview

The evaluation process flows through three distinct layers, each increasing in depth, cost, and execution time. The `EvalEngine` coordinates these layers based on the requested `Depth` (Quick, Standard, Deep, or Thorough) [plugins/plugin-eval/src/plugin_eval/engine.py:71-129]().

### Layer 1: Static Analysis
*   **Implementation**: `StaticAnalyzer` in [plugins/plugin-eval/src/plugin_eval/layers/static.py:34-96]()
*   **Characteristics**: Pure Python, deterministic, no LLM calls, <2 seconds.
*   **Focus**: Structural integrity, metadata quality, and anti-pattern detection.
*   **Metrics**: Evaluates `frontmatter_quality`, `orchestration_wiring`, `token_efficiency`, and `structural_completeness` [plugins/plugin-eval/src/plugin_eval/layers/static.py:46-53]().

### Layer 2: LLM Judge
*   **Implementation**: `JudgeAnalyzer` in [plugins/plugin-eval/src/plugin_eval/layers/judge.py:119-168]()
*   **Characteristics**: Semantic evaluation via Claude (defaulting to Sonnet 4.6), async, 30–90 seconds.
*   **Focus**: Nuanced reasoning about skill scope and "worker purity."
*   **Metrics**: Assesses `triggering_accuracy` (via 10 synthetic prompts), `orchestration_fitness`, `output_quality`, and `scope_calibration` [plugins/plugin-eval/src/plugin_eval/layers/judge.py:133-154]().

### Layer 3: Monte Carlo Simulation
*   **Implementation**: `MonteCarloAnalyzer` in [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:105-169]()
*   **Characteristics**: Statistical reliability testing, N=50+ runs, 5–20 minutes.
*   **Focus**: Empirical performance and failure rates.
*   **Metrics**: Measures `activation_rate`, `output_consistency` (Coefficient of Variation), `failure_rate` (Clopper-Pearson CIs), and `token_efficiency` [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:142-148]().

**Sources:** [plugins/plugin-eval/src/plugin_eval/engine.py:1-47](), [plugins/plugin-eval/src/plugin_eval/layers/static.py:1-65](), [plugins/plugin-eval/src/plugin_eval/layers/judge.py:1-168](), [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:1-169](), [plugins/plugin-eval/skills/evaluation-methodology/SKILL.md:16-88]()

---

## System Architecture & Data Flow

The `EvalEngine` serves as the central orchestrator, mapping raw data from file parsers to the evaluation layers and finally into a `CompositeResult`.

### Evaluation Data Flow
The following diagram illustrates how a `ParsedSkill` is processed through the layers to generate a `PluginEvalResult`.

```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        A["SKILL.md"]
        B["references/*.md"]
    end

    subgraph "Code Entity Space (plugin_eval)"
        C["parse_skill()"]
        D["ParsedSkill Object"]
        E["EvalEngine.evaluate_skill()"]
        
        subgraph "Layers"
            L1["StaticAnalyzer.analyze_skill()"]
            L2["JudgeAnalyzer.analyze_skill()"]
            L3["MonteCarloAnalyzer.analyze_skill()"]
        end
        
        F["_build_composite()"]
        G["PluginEvalResult"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E -- "Calls" --> L1
    E -- "Calls (async)" --> L2
    E -- "Calls (async)" --> L3
    L1 -- "LayerResult" --> F
    L2 -- "LayerResult" --> F
    L3 -- "LayerResult" --> F
    F -- "CompositeResult" --> G
```

**Sources:** [plugins/plugin-eval/src/plugin_eval/engine.py:60-129](), [plugins/plugin-eval/src/plugin_eval/parser.py:9-19]()

---

## Layer 1: Static Analysis & Anti-Patterns

The `StaticAnalyzer` performs deterministic checks on the `ParsedSkill` or `ParsedAgent` content. It applies an **Anti-pattern penalty** that reduces the final score by 5% for every detected flag, floor-capped at 50% [plugins/plugin-eval/src/plugin_eval/layers/static.py:25-27]().

### Key Anti-Pattern Detectors
| Flag | Threshold / Logic | Penalty Severity |
| :--- | :--- | :--- |
| `OVER_CONSTRAINED` | >15 MUST/ALWAYS/NEVER directives [plugins/plugin-eval/src/plugin_eval/layers/static.py:22]() | 0.10 |
| `BLOATED_SKILL` | >800 lines without a `references/` directory [plugins/plugin-eval/src/plugin_eval/layers/static.py:31]() | 0.10 |
| `MISSING_TRIGGER` | Lacks "Use when..." phrasing in description [plugins/plugin-eval/src/plugin_eval/layers/static.py:136]() | 0.15 |
| `ORPHAN_REFERENCE` | Links to non-existent files in `references/` [plugins/plugin-eval/src/plugin_eval/layers/static.py:169]() | 0.10 |

**Sources:** [plugins/plugin-eval/src/plugin_eval/layers/static.py:102-180](), [plugins/plugin-eval/skills/evaluation-methodology/SKILL.md:42-49]()

---

## Layer 2: LLM Judge & Semantic Rubrics

The `JudgeAnalyzer` uses anchored rubrics to provide semantic scoring. It assesses how well a skill fits into the agent hierarchy as a "worker" rather than an "orchestrator" [plugins/plugin-eval/src/plugin_eval/layers/judge.py:18-24]().

### Orchestration Fitness Rubric
The judge evaluates the `SKILL.md` against these anchors:
*   **1.0 (Excellent)**: Pure worker role; clear contracts, no orchestration logic.
*   **0.5 (Average)**: Delegates some tasks but still coordinates multi-step flows.
*   **0.0 (Poor)**: Acts as a standalone agent; manages its own tool calls and sub-tasks.

### Triggering Accuracy (F1)
The judge generates 10 synthetic prompts (5 positive, 5 negative) and predicts Claude's routing behavior [plugins/plugin-eval/src/plugin_eval/layers/judge.py:174-196](). The resulting F1 score measures the precision and recall of the skill's frontmatter description.

**Sources:** [plugins/plugin-eval/src/plugin_eval/layers/judge.py:18-32](), [plugins/plugin-eval/skills/evaluation-methodology/references/rubrics.md:13-160]()

---

## Layer 3: Monte Carlo Simulation

The `MonteCarloAnalyzer` executes real Agent SDK invocations to gather empirical data. It computes a composite score based on four statistical pillars [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:142-148]():

1.  **Activation Rate (40%)**: Fraction of relevant prompts that successfully triggered the skill.
2.  **Output Consistency (30%)**: Calculated as `1 - Coefficient of Variation (CV)` of quality scores.
3.  **Failure Rate (20%)**: Inverse of the error/crash fraction.
4.  **Token Efficiency (10%)**: Normalized token count (penalty for >8000 tokens).

### Statistical Engine Association
The following diagram maps the statistical functions to the evaluation dimensions they support.

```mermaid
graph LR
    subgraph "Code Entity Space (plugin_eval.stats)"
        ST1["wilson_score_ci()"]
        ST2["clopper_pearson_ci()"]
        ST3["coefficient_of_variation()"]
        ST4["bootstrap_ci()"]
    end

    subgraph "Evaluation Dimensions"
        D1["triggering_accuracy"]
        D2["robustness"]
        D3["output_consistency"]
        D4["Confidence Intervals"]
    end

    ST1 --> D1
    ST2 --> D2
    ST3 --> D3
    ST4 --> D4
```

**Sources:** [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:1-169](), [plugins/plugin-eval/skills/evaluation-methodology/SKILL.md:66-87]()

---

## Score Blending & Weighting

The `EvalEngine` merges results from all layers using a per-dimension blend weight. If a layer is missing (e.g., in a `Quick` depth run), weights are renormalized [plugins/plugin-eval/src/plugin_eval/engine.py:186-193]().

### Dimension Weights in Composite
The final score is a weighted sum of 10 dimensions [plugins/plugin-eval/src/plugin_eval/engine.py:22-33]():

| Dimension | Weight | Primary Layer |
| :--- | :--- | :--- |
| `triggering_accuracy` | 0.25 | Monte Carlo (60%) |
| `orchestration_fitness` | 0.20 | Judge (70%) |
| `output_quality` | 0.15 | Monte Carlo (60%) |
| `scope_calibration` | 0.12 | Judge (55%) |
| `progressive_disclosure` | 0.10 | Static (80%) |
| `structural_completeness` | 0.03 | Static (90%) |

**Sources:** [plugins/plugin-eval/src/plugin_eval/engine.py:22-47](), [plugins/plugin-eval/skills/evaluation-methodology/SKILL.md:90-132]()

---

# Page: Statistical Methods & Scoring

# Statistical Methods & Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/plugin-eval/agents/eval-judge.md](plugins/plugin-eval/agents/eval-judge.md)
- [plugins/plugin-eval/agents/eval-orchestrator.md](plugins/plugin-eval/agents/eval-orchestrator.md)
- [plugins/plugin-eval/commands/eval.md](plugins/plugin-eval/commands/eval.md)
- [plugins/plugin-eval/skills/evaluation-methodology/references/rubrics.md](plugins/plugin-eval/skills/evaluation-methodology/references/rubrics.md)
- [plugins/plugin-eval/src/plugin_eval/corpus.py](plugins/plugin-eval/src/plugin_eval/corpus.py)
- [plugins/plugin-eval/src/plugin_eval/elo.py](plugins/plugin-eval/src/plugin_eval/elo.py)
- [plugins/plugin-eval/src/plugin_eval/parser.py](plugins/plugin-eval/src/plugin_eval/parser.py)
- [plugins/plugin-eval/src/plugin_eval/stats.py](plugins/plugin-eval/src/plugin_eval/stats.py)
- [plugins/plugin-eval/tests/test_corpus.py](plugins/plugin-eval/tests/test_corpus.py)
- [plugins/plugin-eval/tests/test_elo.py](plugins/plugin-eval/tests/test_elo.py)
- [plugins/plugin-eval/tests/test_parser.py](plugins/plugin-eval/tests/test_parser.py)
- [plugins/plugin-eval/tests/test_stats.py](plugins/plugin-eval/tests/test_stats.py)

</details>



The PluginEval framework utilizes a rigorous statistical approach to quantify the quality, reliability, and performance of plugins and skills. By combining static analysis, LLM-based judicial scoring, and pairwise Elo comparisons, the system provides a multi-dimensional view of agent capabilities with associated confidence intervals.

## Statistical Reliability Methods

PluginEval implements several statistical methods in `plugins/plugin-eval/src/plugin_eval/stats.py` to ensure that evaluation results are not just point estimates but include a measure of certainty.

### 1. Wilson Score Confidence Interval
Used primarily for binomial proportions (e.g., success/failure of a trigger). Unlike a simple Wald interval, the Wilson score interval remains robust even with small sample sizes or proportions near 0 or 1.
*   **Implementation**: `wilson_score_ci` [plugins/plugin-eval/src/plugin_eval/stats.py:10-31]().
*   **Usage**: Calculating confidence for `triggering_accuracy`.

### 2. Bootstrap Confidence Interval
A non-parametric approach used to estimate the distribution of a statistic (like a mean score) by resampling with replacement.
*   **Implementation**: `bootstrap_ci` [plugins/plugin-eval/src/plugin_eval/stats.py:34-61]().
*   **Usage**: Applied to Elo ratings to provide a range of likely skill levels [plugins/plugin-eval/src/plugin_eval/elo.py:28-50]().

### 3. Clopper-Pearson Interval
An "exact" confidence interval based on the binomial distribution, used specifically for failure rate estimation to ensure conservative safety bounds.
*   **Implementation**: `clopper_pearson_ci` [plugins/plugin-eval/src/plugin_eval/stats.py:64-80]().

### 4. Cohen's Kappa
Measures inter-rater agreement between multiple LLM judges (or a judge vs. ground truth) while accounting for the possibility of agreement occurring by chance.
*   **Implementation**: `cohens_kappa` [plugins/plugin-eval/src/plugin_eval/stats.py:94-111]().

**Sources:**
- [plugins/plugin-eval/src/plugin_eval/stats.py:1-111]()
- [plugins/plugin-eval/src/plugin_eval/elo.py:28-50]()

---

## Composite Scoring Logic

The final quality score is a weighted blend of Layer 1 (Static) and Layer 2 (LLM Judge) results.

### Dimension Weights & Blending
Each quality dimension is weighted based on its importance to the overall user experience. Scores are blended using specific ratios between static analysis and LLM judgment.

| Dimension | Static Weight | Judge Weight | Total Weight |
| :--- | :--- | :--- | :--- |
| `triggering_accuracy` | 0.375 | 0.625 | 0.25 |
| `orchestration_fitness` | 0.125 | 0.875 | 0.20 |
| `output_quality` | 0.0 | 1.0 | 0.15 |
| `scope_calibration` | 0.353 | 0.647 | 0.12 |
| `progressive_disclosure`| 1.0 | 0.0 | 0.10 |
| `token_efficiency` | 0.8 | 0.2 | 0.06 |
| `robustness` | 0.0 | 1.0 | 0.05 |
| `structural_completeness`| 0.9 | 0.1 | 0.03 |
| `code_template_quality` | 0.3 | 0.7 | 0.02 |
| `ecosystem_coherence` | 0.85 | 0.15 | 0.02 |

### Score Calculation Flow
The `eval-orchestrator` [plugins/plugin-eval/agents/eval-orchestrator.md:2-5]() manages the data flow between the CLI and the LLM judge.

**Score Calculation Diagram**
```mermaid
graph TD
    subgraph "Data Acquisition"
        A["plugin-eval score CLI"] -- "Layer 1" --> B["StaticSubScore"]
        C["eval-judge Agent"] -- "Layer 2" --> D["Judge JSON Output"]
    end

    subgraph "Composite Engine"
        B --> E["Dimension Blending"]
        D --> E
        E --> F["Raw Weighted Sum"]
        G["AntiPattern Detection"] -- "Penalty (0.5 - 1.0)" --> H["Final Multiplier"]
    end

    F --> I["CompositeResult"]
    H --> I
    I --> J["Final Score (0-100)"]

    style J stroke-width:4px
```

**Sources:**
- [plugins/plugin-eval/commands/eval.md:37-54]()
- [plugins/plugin-eval/agents/eval-orchestrator.md:37-52]()
- [plugins/plugin-eval/agents/eval-orchestrator.md:29-50]()

---

## Badge Grading System

The `Badge` system categorizes plugins into quality tiers based on their `CompositeResult` score and, optionally, their `EloResult` rating.

| Badge | Composite Score | Elo Rating | Meaning |
| :--- | :--- | :--- | :--- |
| **Platinum** | ≥ 90 | ≥ 1600 | Reference quality |
| **Gold** | ≥ 80 | ≥ 1500 | Production ready |
| **Silver** | ≥ 70 | ≥ 1400 | Functional, needs improvement |
| **Bronze** | ≥ 60 | ≥ 1300 | Minimum viable |

If an Elo rating is not available, the system defaults to the composite score for badge assignment.

**Sources:**
- [plugins/plugin-eval/agents/eval-orchestrator.md:54-62]()

---

## Elo Ranking System

The Elo system provides a relative ranking by comparing a plugin/skill against a "Gold Standard" corpus.

### Pairwise Comparison Workflow
1.  **Corpus Selection**: The `Corpus` class indexes existing skills and selects 5 references based on category and size (line count) [plugins/plugin-eval/src/plugin_eval/corpus.py:76-97]().
2.  **Matchups**: The system simulates "matches" where a judge compares the target skill against a reference.
3.  **Rating Update**: The `EloCalculator` uses the standard Elo formula: $R'_{a} = R_{a} + K(S_{a} - E_{a})$ [plugins/plugin-eval/src/plugin_eval/elo.py:12-19]().

**Code Entity Mapping: Elo Ranking**
```mermaid
graph LR
    subgraph "Code Entity Space"
        C["Corpus (corpus.py)"]
        EC["EloCalculator (elo.py)"]
        PS["ParsedSkill (parser.py)"]
        CE["CorpusEntry (corpus.py)"]
    end

    subgraph "Natural Language Space"
        S["Skill Quality"]
        G["Gold Standard"]
        R["Relative Rank"]
    end

    S --- PS
    G --- C
    PS -- "indexed as" --> CE
    CE -- "selected for comparison" --> EC
    EC -- "calculates" --> R
```

**Sources:**
- [plugins/plugin-eval/src/plugin_eval/elo.py:1-51]()
- [plugins/plugin-eval/src/plugin_eval/corpus.py:1-124]()

---

## Anti-Pattern Detection & Penalties

Static analysis and the LLM judge identify `AntiPattern` flags that apply a multiplicative penalty to the final score.

*   **Penalty Range**: Each anti-pattern carries a `severity` (default 0.05).
*   **Formula**: `Final Score = Σ(Weighted Scores) * (1.0 - Σ(Severity))` [plugins/plugin-eval/commands/eval.md:54]().
*   **Example Flags**: `OVER_CONSTRAINED` (excessive use of MUST/NEVER), `LACKS_EXAMPLES`, `SHALLOW_CONTENT`. The `parse_skill` function [plugins/plugin-eval/src/plugin_eval/parser.py:59-118]() extracts metrics like `must_never_always_count` which can contribute to anti-pattern detection.

**Parser to Score Mapping**
```mermaid
graph TD
    subgraph "plugin_eval/parser.py"
        P["parse_skill()"] --> PC["must_never_always_count"]
        P --> PE["has_examples"]
    end

    subgraph "Anti-Pattern Detection"
        AP_OVER_CONSTRAINED["AntiPattern: OVER_CONSTRAINED"]
        AP_LACKS_EXAMPLES["AntiPattern: LACKS_EXAMPLES"]
    end

    PC -- "> threshold" --> AP_OVER_CONSTRAINED
    PE -- "False" --> AP_LACKS_EXAMPLES
    AP_OVER_CONSTRAINED -- "severity" --> CS["Composite Score Multiplier"]
    AP_LACKS_EXAMPLES -- "severity" --> CS
```

**Sources:**
- [plugins/plugin-eval/src/plugin_eval/parser.py:93-94]()
- [plugins/plugin-eval/src/plugin_eval/parser.py:76-77]()
- [plugins/plugin-eval/commands/eval.md:54]()

---

# Page: PluginEval CLI & Reporting

# PluginEval CLI & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/eval-report.yml](.github/workflows/eval-report.yml)
- [plugins/plugin-eval/README.md](plugins/plugin-eval/README.md)
- [plugins/plugin-eval/pyproject.toml](plugins/plugin-eval/pyproject.toml)
- [plugins/plugin-eval/scripts/eval_all.py](plugins/plugin-eval/scripts/eval_all.py)
- [plugins/plugin-eval/src/plugin_eval/__init__.py](plugins/plugin-eval/src/plugin_eval/__init__.py)
- [plugins/plugin-eval/src/plugin_eval/cli.py](plugins/plugin-eval/src/plugin_eval/cli.py)
- [plugins/plugin-eval/src/plugin_eval/layers/__init__.py](plugins/plugin-eval/src/plugin_eval/layers/__init__.py)
- [plugins/plugin-eval/src/plugin_eval/py.typed](plugins/plugin-eval/src/plugin_eval/py.typed)
- [plugins/plugin-eval/src/plugin_eval/reporter.py](plugins/plugin-eval/src/plugin_eval/reporter.py)
- [plugins/plugin-eval/tests/__init__.py](plugins/plugin-eval/tests/__init__.py)
- [plugins/plugin-eval/tests/conftest.py](plugins/plugin-eval/tests/conftest.py)
- [plugins/plugin-eval/tests/test_cli.py](plugins/plugin-eval/tests/test_cli.py)
- [plugins/plugin-eval/tests/test_reporter.py](plugins/plugin-eval/tests/test_reporter.py)
- [plugins/plugin-eval/uv.lock](plugins/plugin-eval/uv.lock)

</details>



The `plugin-eval` CLI is the primary interface for interacting with the PluginEval quality framework. It provides a suite of commands to score, certify, and compare plugins and skills using a layered evaluation architecture. The reporting system transforms complex statistical results and LLM-judge evaluations into human-readable formats (Markdown/HTML) and machine-readable JSON for CI/CD integration.

## CLI Architecture & Entry Points

The CLI is implemented using the `typer` library [plugins/plugin-eval/pyproject.toml:9]() and serves as the orchestration layer for the `EvalEngine` [plugins/plugin-eval/src/plugin_eval/cli.py:53](). It handles path detection, configuration management, and result delegation to the `Reporter` [plugins/plugin-eval/src/plugin_eval/cli.py:63](). The main entry point for the CLI is defined in `plugin_eval.cli:app` [plugins/plugin-eval/pyproject.toml:29]().

### Command Overview

| Command | Purpose | Default Depth | Implementation |
|:---|:---|:---|:---|
| `score` | Evaluates a plugin or skill directory. | `STANDARD` | [plugins/plugin-eval/src/plugin_eval/cli.py:83-98]() |
| `certify` | High-rigor evaluation for production readiness. | `DEEP` | [plugins/plugin-eval/src/plugin_eval/cli.py:101-113]() |
| `compare` | Head-to-head comparison of two skills. | `QUICK` | [plugins/plugin-eval/src/plugin_eval/cli.py:134-165]() |
| `init` | Indexes a plugin directory to create a reference corpus. | N/A | [plugins/plugin-eval/src/plugin_eval/cli.py:116-131]() |

### Data Flow: CLI to Report

The following diagram illustrates how a CLI command triggers the parsing, evaluation, and reporting pipeline.

**PluginEval Execution Flow**
```mermaid
graph TD
    subgraph "Entry Layer"
        CLI["plugin_eval.cli:app"]
        Slash["/eval Slash Command"]
    end

    subgraph "Core Engine"
        Engine["plugin_eval.engine:EvalEngine"]
        Parser["plugin_eval.cli:_detect_target"]
        EvalSkill["EvalEngine.evaluate_skill"]
        EvalPlugin["EvalEngine.evaluate_plugin"]
    end

    subgraph "Reporting Layer"
        ReporterClass["plugin_eval.reporter:Reporter"]
        MD["Reporter.to_markdown"]
        JSON["Reporter.to_json"]
        HTML["Reporter.to_html"]
    end

    CLI --> Parser
    Parser -- "skill" --> EvalSkill
    Parser -- "plugin" --> EvalPlugin
    EvalSkill --> ReporterClass
    EvalPlugin --> ReporterClass
    ReporterClass --> MD
    ReporterClass --> JSON
    ReporterClass --> HTML
    Slash --> CLI
```
Sources: [plugins/plugin-eval/src/plugin_eval/cli.py:31-79](), [plugins/plugin-eval/src/plugin_eval/reporter.py:8-129]()

---

## The Reporter Module

The `Reporter` class [plugins/plugin-eval/src/plugin_eval/reporter.py:8-9]() is responsible for serializing `PluginEvalResult` objects. It supports three primary formats:

### 1. JSON Output
Used primarily for automation and integration with the `/eval` slash command. It provides the full raw data including `composite.score`, `layers`, and `anti_patterns`.
*   **Method:** `to_json(result)` [plugins/plugin-eval/src/plugin_eval/reporter.py:15-17]()
*   **Example Usage:** `plugin-eval score path/to/skill --output json` [plugins/plugin-eval/tests/test_cli.py:16-20]()

### 2. Markdown Output
The default format for terminal display and GitHub comments. It includes:
*   **Overall Score & Badge:** Displays the 0-100 score and assigned badge (Platinum, Gold, etc.) [plugins/plugin-eval/src/plugin_eval/reporter.py:34-52]().
*   **Elo Rating:** If available, displays the Elo rating, confidence interval, corpus percentile, and closest comparable plugins [plugins/plugin-eval/src/plugin_eval/reporter.py:55-68]().
*   **Layer Breakdown:** Tabular view of scores from Layer 1 (Static), Layer 2 (LLM Judge), and Layer 3 (Monte Carlo) [plugins/plugin-eval/src/plugin_eval/reporter.py:71-78]().
*   **Dimension Scores:** Weighted scores for triggering accuracy, orchestration fitness, etc. [plugins/plugin-eval/src/plugin_eval/reporter.py:81-90]().
*   **Elo Matchups:** Details of individual Elo matches if available [plugins/plugin-eval/src/plugin_eval/reporter.py:93-102]().
*   **Anti-Pattern Detection:** List of detected flags (e.g., `BLOATED_SKILL`, `MISSING_TRIGGER`) and their severity [plugins/plugin-eval/src/plugin_eval/reporter.py:105-115]().
*   **Model Usage:** Summary of token usage per model during evaluation [plugins/plugin-eval/src/plugin_eval/reporter.py:118-127]().
*   **Method:** `to_markdown(result)` [plugins/plugin-eval/src/plugin_eval/reporter.py:23-129]()
*   **Example Usage:** `plugin-eval score path/to/skill --output markdown` [plugins/plugin-eval/tests/test_cli.py:22-26]()

### 3. HTML Output
A dark-themed standalone report page for visual dashboards [plugins/plugin-eval/src/plugin_eval/reporter.py:135-184](). This format wraps the Markdown content within a basic HTML structure, applying a dark theme for readability.
*   **Method:** `to_html(result)` [plugins/plugin-eval/src/plugin_eval/reporter.py:135-184]()

Sources: [plugins/plugin-eval/src/plugin_eval/reporter.py:23-129](), [plugins/plugin-eval/README.md:31-33]()

---

## Integration with `/eval` Slash Command

The `/eval` slash command provides a seamless interface within the agentic workflow to trigger the evaluation engine.

### Workflow Integration
1.  **Static Analysis (Layer 1):** The command executes `plugin-eval score {path} --depth quick --output json` [plugins/plugin-eval/README.md:11-12]().
2.  **LLM Judge Dispatch (Layer 2):** If standard depth is requested, the `eval-orchestrator` agent dispatches the `eval-judge` subagent.
3.  **Score Blending:** The orchestrator blends the static results and judge scores using specific weights.
4.  **Penalty Application:** Final scores are multiplied by an `anti_pattern_penalty` derived from Layer 1.

**Entity Mapping: Natural Language to Code**
```mermaid
graph LR
    subgraph "Natural Language (User Space)"
        U1["/eval plugins/my-plugin"]
        U2["Evaluate the skill at: path"]
    end

    subgraph "Code Entities (System Space)"
        E1["plugin_eval.cli:score"]
        E2["plugin_eval.engine:EvalEngine"]
        E3["plugin_eval.cli:_detect_target"]
        E4["plugin_eval.reporter:Reporter"]
    end

    U1 --> E1
    U2 --> E1
    E1 --> E3
    E3 -- "detects type" --> E2
    E2 -- "evaluates" --> E4
    E4 -- "generates report" --> E1
```
Sources: [plugins/plugin-eval/README.md:31](), [plugins/plugin-eval/src/plugin_eval/cli.py:83-98](), [plugins/plugin-eval/src/plugin_eval/cli.py:31-79]()

---

## Batch Evaluation for CI/CD

The `scripts/eval_all.py` script [plugins/plugin-eval/scripts/eval_all.py:1]() is designed for batch evaluation of all local plugins, typically used in CI/CD pipelines. It runs `plugin-eval score` on every plugin directory and generates a summary report.

### Script Functionality
*   **Plugin Discovery:** Identifies all valid plugin directories by checking for the presence of `.claude-plugin/plugin.json` [plugins/plugin-eval/scripts/eval_all.py:55-60]().
*   **Concurrent Evaluation:** Evaluates plugins concurrently using a configurable number of workers [plugins/plugin-eval/scripts/eval_all.py:52]().
*   **Output Formats:** Produces individual JSON reports for each plugin (`reports/<plugin>.json`), an aggregated Markdown summary (`reports/summary.md`), and a machine-readable JSON summary (`reports/summary.json`) [plugins/plugin-eval/scripts/eval_all.py:6-9]().
*   **Error Handling:** Captures and reports errors during individual plugin evaluations [plugins/plugin-eval/scripts/eval_all.py:118-133]().
*   **Summary Generation:** The `build_summary_md` function [plugins/plugin-eval/scripts/eval_all.py:156]() creates a comprehensive Markdown report including overall statistics, issues requiring attention (low scores or anti-patterns), and a ranked table of all plugins.

### GitHub Actions Integration
The `.github/workflows/eval-report.yml` workflow [plugins/plugin-eval/.github/workflows/eval-report.yml:1]() automates the batch evaluation process.
*   **Triggers:** Can be triggered manually via `workflow_dispatch` with configurable `depth` and `only_changed` parameters, or on a weekly schedule for a full static sweep [plugins/plugin-eval/.github/workflows/eval-report.yml:3-23]().
*   **Dependency Sync:** Uses `uv sync --all-extras` to ensure all `plugin-eval` dependencies are installed [plugins/plugin-eval/.github/workflows/eval-report.yml:43-45]().
*   **Execution:** Runs `scripts/eval_all.py` with specified depth and output directory, passing the `ANTHROPIC_API_KEY` for LLM-based evaluations [plugins/plugin-eval/.github/workflows/eval-report.yml:47-56]().
*   **Reporting:** Posts the `summary.md` to the GitHub job summary and uploads all generated reports as an artifact [plugins/plugin-eval/.github/workflows/eval-report.yml:58-73]().

Sources: [plugins/plugin-eval/scripts/eval_all.py:1-229](), [plugins/plugin-eval/.github/workflows/eval-report.yml:1-73]()

---

## Badge Thresholds & Meaning

The reporting system assigns badges based on the final composite score:

| Badge | Score Range | Meaning |
|:---|:---|:---|
| **Platinum** | ≥ 90 | Reference quality; sets the standard for the category. |
| **Gold** | 80 - 89 | Production ready; highly reliable behavioral patterns. |
| **Silver** | 70 - 79 | Functional; needs minor structural or behavioral improvement. |
| **Bronze** | 60 - 69 | Minimum viable; functional but lacks robustness or depth. |

Sources: [plugins/plugin-eval/src/plugin_eval/reporter.py:39]()

---

# Page: Reference Documentation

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

# Page: Agent Catalog

# Agent Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/api-scaffolding/agents/backend-architect.md](plugins/api-scaffolding/agents/backend-architect.md)
- [plugins/application-performance/agents/observability-engineer.md](plugins/application-performance/agents/observability-engineer.md)
- [plugins/application-performance/agents/performance-engineer.md](plugins/application-performance/agents/performance-engineer.md)
- [plugins/backend-api-security/agents/backend-architect.md](plugins/backend-api-security/agents/backend-architect.md)
- [plugins/backend-api-security/agents/backend-security-coder.md](plugins/backend-api-security/agents/backend-security-coder.md)
- [plugins/backend-development/agents/backend-architect.md](plugins/backend-development/agents/backend-architect.md)
- [plugins/cicd-automation/agents/cloud-architect.md](plugins/cicd-automation/agents/cloud-architect.md)
- [plugins/cicd-automation/agents/devops-troubleshooter.md](plugins/cicd-automation/agents/devops-troubleshooter.md)
- [plugins/cicd-automation/agents/kubernetes-architect.md](plugins/cicd-automation/agents/kubernetes-architect.md)
- [plugins/cloud-infrastructure/agents/cloud-architect.md](plugins/cloud-infrastructure/agents/cloud-architect.md)
- [plugins/cloud-infrastructure/agents/deployment-engineer.md](plugins/cloud-infrastructure/agents/deployment-engineer.md)
- [plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md](plugins/cloud-infrastructure/skills/terraform-module-library/references/aws-modules.md)
- [plugins/comprehensive-review/agents/security-auditor.md](plugins/comprehensive-review/agents/security-auditor.md)
- [plugins/full-stack-orchestration/agents/performance-engineer.md](plugins/full-stack-orchestration/agents/performance-engineer.md)
- [plugins/full-stack-orchestration/agents/security-auditor.md](plugins/full-stack-orchestration/agents/security-auditor.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)
- [plugins/observability-monitoring/agents/performance-engineer.md](plugins/observability-monitoring/agents/performance-engineer.md)
- [plugins/performance-testing-review/agents/performance-engineer.md](plugins/performance-testing-review/agents/performance-engineer.md)
- [plugins/security-compliance/agents/security-auditor.md](plugins/security-compliance/agents/security-auditor.md)
- [plugins/security-scanning/agents/security-auditor.md](plugins/security-scanning/agents/security-auditor.md)

</details>



This page provides a complete reference catalog of all **185 specialized agents** in the `claude-code-workflows` system. Each agent is a domain expert with a specific model assignment (Opus, Sonnet, Haiku, or Inherit) optimized for its complexity and computational requirements.
Sources: [CLAUDE.md:3-3]()

For information about how agents work with skills, see [Skills Catalog](9.2). For multi-agent orchestration patterns, see [Command Reference](9.3). For detailed workflow examples, see [Multi-Agent Workflows](5).

## Agent Distribution Overview

The agents are strategically distributed across four model tiers to optimize cost, reasoning depth, and performance:

| Tier | Model | Count | Use Case |
|---|---|---|---|
| **Tier 1** | Opus | 42 | Architecture, security, code review, production coding |
| **Tier 2** | Inherit | 13 | Complex tasks — user chooses model |
| **Tier 3** | Sonnet | 39 | Docs, testing, debugging, support |
| **Tier 4** | Haiku | 18 | Fast ops, SEO, deployment, simple tasks |

Sources: [CLAUDE.md:82-89](), [docs/architecture.md:201-212]()

## Agent Organization by Domain

```mermaid
graph TB
    subgraph "Architecture & System Design (15 agents)"
        A1["backend-architect<br/>(opus)"]
        A2["database-architect<br/>(opus)"]
        A3["cloud-architect<br/>(opus)"]
        A4["frontend-developer<br/>(sonnet)"]
        A5["ui-ux-designer<br/>(sonnet)"]
    end
    
    subgraph "Programming Languages (20 agents)"
        L1["python-pro<br/>(sonnet)"]
        L2["typescript-pro<br/>(sonnet)"]
        L3["rust-pro<br/>(sonnet)"]
        L4["golang-pro<br/>(sonnet)"]
        L5["haskell-pro<br/>(sonnet)"]
    end
    
    subgraph "Infrastructure & Operations (9 agents)"
        I1["deployment-engineer<br/>(sonnet)"]
        I2["database-optimizer<br/>(sonnet)"]
        I3["incident-responder<br/>(opus)"]
    end
    
    subgraph "Quality & Security (13 agents)"
        Q1["code-reviewer<br/>(opus)"]
        Q2["security-auditor<br/>(opus)"]
        Q3["test-automator<br/>(sonnet)"]
        Q4["performance-engineer<br/>(opus)"]
    end
    
    subgraph "Data & AI (7 agents)"
        D1["ai-engineer<br/>(opus)"]
        D2["ml-engineer<br/>(opus)"]
        D3["data-scientist<br/>(opus)"]
    end
    
    subgraph "Documentation (8 agents)"
        DOC1["docs-architect<br/>(opus)"]
        DOC2["c4-context<br/>(sonnet)"]
        DOC3["reference-builder<br/>(haiku)"]
    end
    
    subgraph "Business & Operations (7 agents)"
        B1["business-analyst<br/>(sonnet)"]
        B2["hr-pro<br/>(opus)"]
        B3["sales-automator<br/>(haiku)"]
    end
    
    subgraph "SEO & Content (10 agents)"
        S1["seo-content-writer<br/>(sonnet)"]
        S2["seo-meta-optimizer<br/>(haiku)"]
    end
Sources: [docs/agents.md:1-214]()

## Architecture & System Design Agents

### Core Architecture Agents

| Agent | Model | File Path | Description |
|---|---|---|---|
| **backend-architect** | opus | [plugins/backend-development/agents/backend-architect.md]() | RESTful API design, microservice boundaries, database schemas |
| **frontend-developer** | sonnet | [plugins/multi-platform-apps/agents/frontend-developer.md]() | React components, responsive layouts, client-side state management |
| **graphql-architect** | opus | [plugins/backend-development/agents/graphql-architect.md]() | GraphQL schemas, resolvers, federation architecture |
| **architect-reviewer** | opus | [plugins/comprehensive-review/agents/architect-review.md]() | Architectural consistency analysis and pattern validation |
| **cloud-architect** | opus | [plugins/cloud-infrastructure/agents/cloud-architect.md]() | AWS/Azure/GCP infrastructure design and cost optimization |
| **kubernetes-architect** | opus | [plugins/kubernetes-operations/agents/kubernetes-architect.md]() | Cloud-native infrastructure with Kubernetes and GitOps |
| **event-sourcing-architect** | opus | [plugins/backend-development/agents/event-sourcing-architect.md]() | Event sourcing, CQRS patterns, and saga orchestration |

**Usage Example:**
```
"Use backend-architect to design the authentication API with JWT"
```
Sources: [docs/agents.md:7-22]()

### UI/UX & Mobile Agents

| Agent | Model | File Path | Description |
|---|---|---|---|
| **ui-designer** | opus | [plugins/ui-design/agents/ui-designer.md]() | UI/UX design for mobile and web with modern patterns |
| **accessibility-expert** | opus | [plugins/ui-design/agents/accessibility-expert.md]() | WCAG compliance, accessibility audits, inclusive design |
| **design-system-architect** | opus | [plugins/ui-design/agents/design-system-architect.md]() | Design tokens, component libraries, theming systems |
| **mobile-developer** | sonnet | [plugins/multi-platform-apps/agents/mobile-developer.md]() | React Native and Flutter application development |

Sources: [docs/agents.md:24-35]()

## Programming Language Agents

### Systems & Web Languages

| Agent | Model | File Path | Description |
|---|---|---|---|
| **rust-pro** | sonnet | [plugins/systems-programming/agents/rust-pro.md]() | Memory-safe systems programming with ownership patterns |
| **golang-pro** | sonnet | [plugins/systems-programming/agents/golang-pro.md]() | Concurrent programming with goroutines and channels |
| **typescript-pro** | sonnet | [plugins/javascript-typescript/agents/typescript-pro.md]() | Advanced TypeScript with type systems and generics |
| **python-pro** | sonnet | [plugins/python-development/agents/python-pro.md]() | Python development with advanced features and optimization |
| **haskell-pro** | sonnet | [plugins/functional-programming/agents/haskell-pro.md]() | Expert Haskell engineer specializing in advanced type systems |

Sources: [docs/agents.md:36-74](), [plugins/functional-programming/agents/haskell-pro.md:1-5]()

## Language-to-Agent Mapping

```mermaid
graph LR
    subgraph "Language Domains"
        SYS["Systems Programming"]
        WEB["Web & App Development"]
        FUNC["Functional Programming"]
    end
    
    subgraph "Code Entities"
        cpro["c-pro.md"]
        rustpro["rust-pro.md"]
        tspro["typescript-pro.md"]
        pypro["python-pro.md"]
        haskpro["haskell-pro.md"]
    end
    
    SYS --> cpro
    SYS --> rustpro
    WEB --> tspro
    WEB --> pypro
    FUNC --> haskpro
```
Sources: [docs/agents.md:36-74]()

## Documentation & C4 Architecture Agents

The C4 Architecture plugin uses a multi-agent approach to document systems from code up to context.

| Agent | Model | File Path | Description |
|---|---|---|---|
| **c4-code** | haiku | [plugins/c4-architecture/agents/c4-code.md]() | Analyzes code directories for function signatures and dependencies |
| **c4-component** | sonnet | [plugins/c4-architecture/agents/c4-component.md]() | Synthesizes code docs into logical component boundaries |
| **c4-container** | sonnet | [plugins/c4-architecture/agents/c4-container.md]() | Maps components to deployment units and documents APIs |
| **c4-context** | sonnet | [plugins/c4-architecture/agents/c4-context.md]() | Creates high-level system context and user journey maps |

Sources: [plugins/c4-architecture/agents/c4-code.md:1-5](), [plugins/c4-architecture/agents/c4-component.md:1-5](), [plugins/c4-architecture/agents/c4-container.md:1-5](), [plugins/c4-architecture/agents/c4-context.md:1-5]()

## C4 Documentation Data Flow

```mermaid
graph TD
    DIR["Code Directory"]
    C4C_AGENT["c4-code (haiku)"]
    C4COMP_AGENT["c4-component (sonnet)"]
    C4CONT_AGENT["c4-container (sonnet)"]
    C4CTX_AGENT["c4-context (sonnet)"]
    
    DIR -->|"/c4-architecture:c4-architecture"| C4C_AGENT
    C4C_AGENT -->|Outputs c4-code-*.md| C4COMP_AGENT
    C4COMP_AGENT -->|Outputs c4-component-*.md| C4CONT_AGENT
    C4CONT_AGENT -->|Outputs c4-container.md| C4CTX_AGENT
    C4CTX_AGENT -->|Outputs c4-context.md| FINAL["C4-Documentation/"]
```
Sources: [plugins/c4-architecture/commands/c4-architecture.md:7-18]()

## Infrastructure & Operations Agents

| Agent | Model | File Path | Description |
|---|---|---|---|
| **devops-troubleshooter** | sonnet | [plugins/cicd-automation/agents/devops-troubleshooter.md]() | Production debugging and log analysis |
| **deployment-engineer** | sonnet | [plugins/cloud-infrastructure/agents/deployment-engineer.md]() | CI/CD pipelines and Docker containerization |
| **incident-responder** | opus | [plugins/incident-response/agents/incident-responder.md]() | Production incident management and RCA |
| **performance-engineer** | inherit | [plugins/application-performance/agents/performance-engineer.md]() | Expert performance engineer specializing in modern observability, application optimization, and scalable system performance. |
| **observability-engineer** | inherit | [plugins/application-performance/agents/observability-engineer.md]() | Expert in observability, monitoring, and logging for distributed systems. |

Sources: [docs/agents.md:78-100](), [plugins/application-performance/agents/performance-engineer.md:1-5](), [plugins/observability-monitoring/agents/performance-engineer.md:1-5]()

## Quality Assurance & Security Agents

| Agent | Model | File Path | Description |
|---|---|---|---|
| **code-reviewer** | opus | [plugins/comprehensive-review/agents/code-reviewer.md]() | Comprehensive code review with security focus |
| **security-auditor** | opus | [plugins/comprehensive-review/agents/security-auditor.md]() | Vulnerability assessment and OWASP compliance |
| **test-automator** | sonnet | [plugins/codebase-cleanup/agents/test-automator.md]() | Comprehensive test suite creation |
| **backend-security-coder** | sonnet | [plugins/backend-api-security/agents/backend-security-coder.md]() | Secure backend API development, threat modeling, and vulnerability patching. |

Sources: [docs/agents.md:104-122](), [plugins/backend-api-security/agents/backend-security-coder.md:1-5]()

## Model Assignment Strategy

```mermaid
graph TB
    subgraph "Opus Tier"
        O1["backend-architect"]
        O2["security-auditor"]
        O3["ai-engineer"]
    end
    
    subgraph "Sonnet Tier"
        S1["python-pro"]
        S2["c4-component"]
        S3["deployment-engineer"]
    end
    
    subgraph "Haiku Tier"
        H1["c4-code"]
        H2["reference-builder"]
        H3["seo-meta-optimizer"]
    end
    
    subgraph "Inherit Tier"
        I1["performance-engineer"]
        I2["observability-engineer"]
    end
```
Sources: [CLAUDE.md:82-89](), [docs/agents.md:216-226]()

## Agent Invocation Methods

### Natural Language
Agents can be invoked by name in chat:
`"Have security-auditor scan for OWASP vulnerabilities"` [docs/usage.md:37-47]()

### Slash Commands
Many agents are orchestrated via namespaced commands:
`/full-stack-orchestration:full-stack-feature` [docs/usage.md:56-56]()
`/c4-architecture:c4-architecture` [plugins/c4-architecture/commands/c4-architecture.md:1-3]()

Sources: [docs/usage.md:9-11](), [docs/usage.md:51-58]()

---

# Page: Skills Catalog

# Skills Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/backend-development/skills/architecture-patterns/SKILL.md](plugins/backend-development/skills/architecture-patterns/SKILL.md)
- [plugins/backend-development/skills/architecture-patterns/references/advanced-patterns.md](plugins/backend-development/skills/architecture-patterns/references/advanced-patterns.md)
- [plugins/backend-development/skills/saga-orchestration/SKILL.md](plugins/backend-development/skills/saga-orchestration/SKILL.md)
- [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md](plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md)
- [plugins/business-analytics/skills/kpi-dashboard-design/SKILL.md](plugins/business-analytics/skills/kpi-dashboard-design/SKILL.md)
- [plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md](plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)
- [plugins/incident-response/skills/incident-runbook-templates/SKILL.md](plugins/incident-response/skills/incident-runbook-templates/SKILL.md)
- [plugins/plugin-eval/src/plugin_eval/layers/static.py](plugins/plugin-eval/src/plugin_eval/layers/static.py)
- [plugins/plugin-eval/tests/test_static.py](plugins/plugin-eval/tests/test_static.py)

</details>



Complete catalog of all 153 specialized skills in the system. Each skill is a modular knowledge package following the Anthropic Agent Skills Specification, providing deep domain expertise through a three-layer progressive disclosure architecture.

## Overview

Skills provide Claude with deep expertise in specific domains without loading the entire knowledge base into the context window upfront. This architecture ensures efficient token usage while maintaining high-fidelity technical guidance.

**Skill Components:**
| Component | Format | Content | Data Flow |
|-----------|--------|---------|-----------|
| **Metadata** | YAML Frontmatter | Name and activation criteria ("Use when") | Loaded during plugin discovery |
| **Instructions** | Markdown Body | Implementation patterns and core logic | Loaded upon keyword trigger activation |
| **Resources** | External Files | Templates, checklists, and deep-dive guides | Loaded on-demand for complex tasks |

**Sources:** [docs/agent-skills.md:1-12](), [plugins/backend-development/skills/saga-orchestration/SKILL.md:1-4]()

## Skill Repository Structure

The following diagram illustrates how skills are organized within the plugin directory structure and how they relate to agents and the central marketplace registry.

**Code Entity Mapping: Skill Organization**
```mermaid
graph TD
    subgraph "Marketplace Registry"
        MP[".claude-plugin/marketplace.json"]
    end
    
    subgraph "Plugin: backend-development"
        P_DIR["plugins/backend-development/"]
        P_AGENTS["agents/temporal-python-pro.md"]
        P_SKILLS["skills/"]
        
        subgraph "Skill: saga-orchestration"
            S_ROOT["saga-orchestration/"]
            S_MAIN["SKILL.md"]
            S_RES["references/"]
            R1["advanced-patterns.md"]
        end
    end
    
    MP -->|"registers"| P_DIR
    P_DIR --> P_AGENTS
    P_DIR --> P_SKILLS
    P_SKILLS --> S_ROOT
    S_ROOT --> S_MAIN
    S_ROOT --> S_RES
    S_RES --> R1
    
    P_AGENTS -.->|"utilizes"| S_MAIN
```

**Sources:** [plugins/backend-development/skills/saga-orchestration/SKILL.md:1-4](), [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md:1-5]()

## Progressive Disclosure Implementation

The system uses a three-layer loading strategy to minimize context overhead. This is managed by the `Agent Skills Specification` implementation.

**Natural Language to Code Entity: Activation Flow**
```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Claude as "Claude (Reasoning Engine)"
    participant Meta as "SKILL.md (YAML Frontmatter)"
    participant Body as "SKILL.md (Instructions)"
    participant Res as "references/*.md (Assets)"

    User->>Claude: "How do I implement saga patterns for distributed transactions?"
    Note over Claude: Scans descriptions for "saga patterns"
    Claude->>Meta: Match: "saga-orchestration"
    Meta-->>Claude: Activation Trigger confirmed
    
    Claude->>Body: Load core concepts (Choreography vs. Orchestration)
    Note over Claude: Context includes Saga Execution States
    
    Claude->>Res: Load "references/advanced-patterns.md"
    Res-->>Claude: Detailed `SagaOrchestrator` base class
    
    Claude->>User: "Use the `SagaOrchestrator` base class for centralized control..."
```

**Sources:** [plugins/backend-development/skills/saga-orchestration/SKILL.md:1-4](), [plugins/backend-development/skills/saga-orchestration/SKILL.md:39-81](), [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md:7-197]()

## Core Skill Domains

### Backend & Distributed Systems
This domain focuses on high-availability, durable execution, and scalable API design.

| Skill Name | Activation Trigger | Key Implementation |
|------------|-------------------|--------------------|
| `workflow-orchestration-patterns` | Designing long-running processes, sagas, or distributed transactions | Determinism constraints and Saga patterns [docs/agent-skills.md:44]() |
| `temporal-python-testing` | Implementing Temporal workflow tests or debugging failures | Time-skipping and Activity mocking [docs/agent-skills.md:45]() |
| `api-design-principles` | Designing new REST/GraphQL APIs or reviewing specifications | Standardized error handling and scalability [docs/agent-skills.md:41]() |
| `architecture-patterns` | Designing clean architecture for microservices, refactoring monoliths, or implementing hexagonal/onion architecture | Clean Architecture, Hexagonal Architecture, Domain-Driven Design [plugins/backend-development/skills/architecture-patterns/SKILL.md:1-4]() |
| `saga-orchestration` | Implementing distributed transactions across microservices, designing compensating actions, or debugging stuck saga states | Choreography vs. Orchestration, Compensation Rules, Saga Execution States [plugins/backend-development/skills/saga-orchestration/SKILL.md:1-4]() |

**Sources:** [docs/agent-skills.md:37-50](), [plugins/backend-development/skills/architecture-patterns/SKILL.md:1-4](), [plugins/backend-development/skills/saga-orchestration/SKILL.md:1-4]()

### Developer Essentials
Fundamental skills required for modern software engineering workflows.

| Skill Name | Activation Trigger | Key Implementation |
|------------|-------------------|--------------------|
| `git-advanced-workflows` | Managing complex Git histories, rebasing, or troubleshooting | Interactive rebase, bisect, and reflog [docs/agent-skills.md:55]() |
| `sql-optimization-patterns` | Debugging slow queries or designing performant schemas | EXPLAIN ANALYZE and Indexing strategies [docs/agent-skills.md:56]() |
| `error-handling-patterns` | Implementing robust error handling with exceptions, Result types, and graceful degradation | Result types, custom exceptions, retry mechanisms [docs/agent-skills.md:57]() |
| `code-review-excellence` | Providing effective code reviews with constructive feedback and systematic analysis | Checklists, static analysis integration, communication strategies [docs/agent-skills.md:58]() |
| `e2e-testing-patterns` | Building reliable E2E test suites with Playwright and Cypress for critical user workflows | Page Object Model, test data management, CI integration [docs/agent-skills.md:59]() |
| `auth-implementation-patterns` | Implementing auth systems, JWT, OAuth2, or RBAC | Refresh token flows and session security [docs/agent-skills.md:60]() |
| `debugging-strategies` | Mastering systematic debugging techniques, profiling tools, and root cause analysis | Binary search debugging, logging, tracing [docs/agent-skills.md:61]() |
| `monorepo-management` | Setting up monorepos or optimizing builds with Turborepo/Nx | Pipeline caching and workspace filtering [docs/agent-skills.md:62]() |
| `nx-workspace-patterns` | Configuring Nx workspaces with computation caching and affected commands | Task graphs, dependency inference, code generation [docs/agent-skills.md:63]() |
| `turborepo-caching` | Optimizing Turborepo builds with remote caching and pipeline configuration | Remote caching, task pipelines, affected commands [docs/agent-skills.md:64]() |
| `bazel-build-optimization` | Designing Bazel builds with hermetic actions and remote execution | Remote caching, distributed builds, hermeticity [docs/agent-skills.md:65]() |

**Sources:** [docs/agent-skills.md:51-66]()

### LLM & AI Engineering
Specialized skills for building and evaluating production AI applications.

| Skill Name | Activation Trigger | Description |
|------------|-------------------|-------------|
| `langchain-architecture` | Designing LLM apps with agents and memory | Designing framework-specific integrations [docs/agent-skills.md:28]() |
| `prompt-engineering-patterns` | Optimizing LLM performance and reliability | Advanced prompting (CoT, few-shot) [docs/agent-skills.md:29]() |
| `rag-implementation` | Building Retrieval-Augmented Generation systems | Vector DB integration and semantic search [docs/agent-skills.md:30]() |
| `llm-evaluation` | Implementing comprehensive evaluation strategies with automated metrics and benchmarking | Human-in-the-loop, A/B testing, ROUGE/BLEU scores [docs/agent-skills.md:31]() |
| `embedding-strategies` | Designing embedding pipelines for text, images, and multimodal content with optimal chunking | Chunking strategies, embedding models, dimensionality reduction [docs/agent-skills.md:32]() |
| `similarity-search-patterns` | Implementing efficient similarity search with ANN algorithms and distance metrics | HNSW, IVF, FAISS, cosine similarity [docs/agent-skills.md:33]() |
| `vector-index-tuning` | Optimizing vector index performance with HNSW, IVF, and hybrid configurations | Index parameters, quantization, re-ranking [docs/agent-skills.md:34]() |
| `hybrid-search-implementation` | Combining vector and keyword search for improved retrieval accuracy | RRF, reciprocal rank fusion, query expansion [docs/agent-skills.md:35]() |

**Sources:** [docs/agent-skills.md:24-36]()

### CI/CD Automation
Skills for designing and optimizing continuous integration and continuous delivery pipelines.

| Skill Name | Activation Trigger | Key Implementation |
|------------|-------------------|--------------------|
| `deployment-pipeline-design` | Designing zero-downtime deployment pipelines, implementing canary rollouts, or setting up multi-environment promotion workflows | Multi-stage pipelines, approval gates, blue-green/canary deployments [plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md:1-4]() |
| `gitops-workflow` | Implementing GitOps workflows with ArgoCD and Flux for automated, declarative deployments | Declarative infrastructure, reconciliation loops, pull request-based deployments [docs/agent-skills.md:21]() |
| `ci-cd-security-gates` | Integrating security checks into CI/CD pipelines, such as SAST, DAST, and dependency scanning | Policy-as-code, security scanning tools, automated vulnerability remediation [docs/agent-skills.md:79]() |
| `release-management-strategies` | Designing release strategies, managing release trains, or implementing feature flags | Semantic versioning, release branches, feature toggles [docs/agent-skills.md:80]() |

**Sources:** [docs/agent-skills.md:76-80](), [plugins/cicd-automation/skills/deployment-pipeline-design/SKILL.md:1-4]()

## Specialized Implementation: Saga Orchestration
The `saga-orchestration` skill provides detailed guidance on implementing distributed transactions.

**Sub-Resource Mapping:**
1. **Advanced Patterns**: Contains the full abstract `SagaOrchestrator` base class, which handles state transitions, compensation ordering, and event publishing [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md:7-197]().
2. **Per-Step Timeouts**: Demonstrates how to extend the base orchestrator with configurable per-step timeouts, crucial for varying participant SLAs [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md:206-216]().

**Sources:** [plugins/backend-development/skills/saga-orchestration/SKILL.md:86-136](), [plugins/backend-development/skills/saga-orchestration/references/advanced-patterns.md:1-5]()

## Skill Composability
Agents like `temporal-python-pro` are designed to compose multiple skills simultaneously to solve complex engineering problems.

**Diagram: Agent-Skill Composition (temporal-python-pro)**
```mermaid
graph LR
    AGENT["temporal-python-pro"]
    
    subgraph "Core Logic"
        S1["workflow-orchestration-patterns"]
        S5["saga-orchestration"]
    end
    
    subgraph "Quality Assurance"
        S2["temporal-python-testing"]
        S3["python-testing-patterns"]
    end
    
    subgraph "Data & Persistence"
        S4["sql-optimization-patterns"]
    end
    
    AGENT --> S1
    AGENT --> S2
    AGENT --> S3
    AGENT --> S4
    AGENT --> S5
```

**Sources:** [docs/agents.md:54](), [docs/agent-skills.md:44](), [docs/agent-skills.md:45](), [docs/agent-skills.md:56](), [plugins/backend-development/skills/saga-orchestration/SKILL.md:1-4]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



This document provides a comprehensive reference for all 100 commands and 16 multi-agent orchestrators available in the `claude-agents` plugin marketplace. Commands are the primary interface for invoking specialized agents, tools, and complex multi-phase workflows.

## Overview

Commands in this system follow a namespaced pattern where each plugin provides its own set of commands. The general syntax is:

```bash
/plugin-name:command-name [arguments] [--options]
```

**Key characteristics:**
- **Stateful Execution**: Orchestrator commands maintain state in hidden directories (e.g., `.feature-dev/state.json`) to handle interruptions and resume progress [plugins/backend-development/commands/feature-development.md:23-57]().
- **Phase Checkpoints**: Critical workflows require explicit user approval at `PHASE CHECKPOINT` boundaries before proceeding to implementation or deployment [plugins/full-stack-orchestration/commands/full-stack-feature.md:12-14]().
- **Multi-Agent Coordination**: Commands use the `Task` tool to delegate specific sub-tasks to specialized agents (e.g., `backend-architect`, `security-auditor`) [plugins/security-scanning/commands/security-hardening.md:71-75]().
- **Local Scoping**: To ensure reliability, orchestrators are restricted to using subagents bundled within their own plugin or `general-purpose` agents [plugins/application-performance/commands/performance-optimization.md:16-16]().

Sources: [plugins/backend-development/commands/feature-development.md:1-65](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-18]()

## Core Orchestration Logic

The system transitions from Natural Language intent to Code Entity execution through a structured state machine.

### Orchestrator Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent: /plugin:command"]
        Args["$ARGUMENTS / Flags"]
    end

    subgraph "Code Entity Space"
        Init["Initialize state.json"]
        MD["Command Markdown Definition"]
        TaskTool["Task Tool Execution"]
        SubAgent["Subagent (e.g., backend-architect)"]
        FS["Local Filesystem (.plugin-folder/)"]
    end

    User -->|Invoke| MD
    Args -->|Parse| Init
    MD -->|Step 1| TaskTool
    TaskTool -->|Spawn| SubAgent
    SubAgent -->|Write Output| FS
    FS -->|Context for Step 2| MD
    MD -->|Checkpoint| User
```

**Implementation Detail**: Every orchestrator command MUST produce output files in a dedicated hidden directory before the next step begins. Agents read from these prior step files rather than relying on context window memory to ensure long-term coherence [plugins/incident-response/commands/incident-response.md:12-13]().

Sources: [plugins/incident-response/commands/incident-response.md:8-17](), [plugins/full-stack-orchestration/commands/full-stack-feature.md:8-17]()

---

## Multi-Agent Orchestrator Catalog

The following 16 orchestrators represent the most complex workflows in the repository, coordinating multiple specialized agents through a series of phases.

### 1. Full-Stack & Feature Development

| Command | Purpose | Key Agents Involved |
|:---|:---|:---|
| `/full-stack-orchestration:full-stack-feature` | End-to-end implementation across DB, API, and UI. | `backend-architect`, `database-architect`, `frontend-developer` |
| `/backend-development:feature-development` | Backend-focused feature build with TDD/DDD support. | `backend-architect`, `tdd-orchestrator` |
| `/multi-platform-apps:multi-platform` | Cross-platform development (Web, iOS, Android). | `ui-ux-designer`, `mobile-developer`, `ios-developer` |
| `/data-engineering:data-driven-feature` | Build features guided by A/B testing and analytics. | `data-scientist`, `data-engineer`, `backend-architect` |

#### Full-Stack Feature Workflow Detail
The `/full-stack-orchestration:full-stack-feature` command follows a 4-phase model:
1. **Discovery**: Interactive requirements gathering [plugins/full-stack-orchestration/commands/full-stack-feature.md:70-82]().
2. **Design**: Database schema and full-stack architecture definition [plugins/full-stack-orchestration/commands/full-stack-feature.md:129-197]().
3. **Implementation**: Sequential backend, frontend, and infrastructure coding.
4. **Quality**: Automated testing and security auditing.

Sources: [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-200](), [plugins/backend-development/commands/feature-development.md:1-208]()

---

### 2. Maintenance & Modernization

| Command | Purpose | Strategy Options |
|:---|:---|:---|
| `/framework-migration:legacy-modernize` | Modernize legacy systems using Strangler Fig pattern. | `parallel-systems`, `big-bang`, `api-first` |
| `/application-performance:performance-optimization` | Profiling to monitoring optimization loop. | `latency`, `throughput`, `cost` |
| `/comprehensive-review:full-review` | Multi-dimensional audit of existing code. | `security-focus`, `strict-mode` |

#### Legacy Modernization Sequence
```mermaid
sequenceDiagram
    participant U as User
    participant O as Legacy-Modernize Orchestrator
    participant LM as legacy-modernizer (Subagent)
    participant AR as architect-review (Subagent)

    U->>O: /legacy-modernize <path>
    O->>LM: Phase 1: System Analysis
    LM-->>O: 01-legacy-assessment.md
    O->>AR: Phase 1: Dependency Mapping
    AR-->>O: 02-dependency-map.md
    O->>U: CHECKPOINT: Approve Risk Analysis
    U->>O: Approved
    O->>LM: Phase 2: Component Replacement
```

Sources: [plugins/framework-migration/commands/legacy-modernize.md:1-178](), [plugins/application-performance/commands/performance-optimization.md:1-187]()

---

### 3. Reliability & Security

| Command | Purpose | Critical Tools |
|:---|:---|:---|
| `/incident-response:incident-response` | SRE-led response for production outages. | `incident-responder`, `observability-engineer` |
| `/incident-response:smart-fix` | Root cause analysis and verified fix implementation. | `error-detective`, `debugger` |
| `/security-scanning:security-hardening` | Defense-in-depth security implementation. | `security-auditor`, `threat-modeling-expert` |
| `/git-pr-workflows:git-workflow` | Quality-gated PR creation and testing. | `code-reviewer`, `test-automator` |

#### Incident Response Lifecycle
The incident response orchestrator prioritizes **Detection & Triage** before moving to **Deep Investigation**. It uses the `incident-responder` agent to determine severity and affected services [plugins/incident-response/commands/incident-response.md:69-91]().

Sources: [plugins/incident-response/commands/incident-response.md:1-182](), [plugins/security-scanning/commands/security-hardening.md:1-185]()

---

## Technical Implementation Reference

### State Management
All orchestrators utilize a `state.json` file to track progress. This allows the system to recover from crashes or context window resets.

```json
{
  "target": "description",
  "status": "in_progress",
  "current_step": 2,
  "completed_steps": [1],
  "files_created": ["01-requirements.md"],
  "started_at": "ISO_TIMESTAMP"
}
```

### Checkpoint Mechanism
Orchestrators are forbidden from proceeding autonomously through major phases. They must use the `AskUserQuestion` tool to present summaries and wait for explicit selection [plugins/backend-development/commands/feature-development.md:154-168]().

### Tool Integration Map

```mermaid
graph LR
    subgraph "Orchestrator Commands"
        FSC["full-stack-feature"]
        SHC["security-hardening"]
        IRC["incident-response"]
    end

    subgraph "Core Tools (Code Entities)"
        TaskTool["Task (Spawn Subagent)"]
        AskUser["AskUserQuestion (Checkpoint)"]
        FSWrite["WriteFile (State/Output)"]
    end

    FSC --> TaskTool
    SHC --> AskUser
    IRC --> FSWrite
```

Sources: [plugins/backend-development/commands/feature-development.md:9-17](), [plugins/incident-response/commands/incident-response.md:160-179]()

---

## Command Usage Best Practices

1. **Explicit Resumption**: If an orchestrator session is interrupted, re-running the command will detect the `.folder/state.json` and offer to resume from the last successful step [plugins/incident-response/commands/smart-fix.md:23-37]().
2. **Flag Usage**: Use flags like `--depth comprehensive` or `--strategy api-first` to override default heuristics [plugins/security-scanning/commands/security-hardening.md:3-4]().
3. **Context Loading**: Subagents are prompted with the full contents of previous phase files (e.g., `01-requirements.md`) to maintain strict alignment with user-approved designs [plugins/backend-development/commands/feature-development.md:131-145]().

Sources: [plugins/incident-response/commands/smart-fix.md:1-182](), [plugins/backend-development/commands/feature-development.md:1-150]()

---

# Page: Plugin Directory

# Plugin Directory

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



This page provides a comprehensive directory of all **80 plugins** in the marketplace, organized by their **25 categories**. Each plugin entry includes its components (agents, commands, skills), description, and installation instructions.

The marketplace has expanded to include **185 specialized agents**, **16 multi-agent workflow orchestrators**, **153 agent skills**, and **100 commands** [README.md:9-19]().

## Plugin Architecture Overview

The system utilizes a granular, single-responsibility architecture where each plugin is an isolated unit. The marketplace registry at `.claude-plugin/marketplace.json` defines all 80 plugins with their metadata and component paths [README.md:15-16]().

### Plugin Structure

```mermaid
graph TB
    subgraph "marketplace.json Registry"
        MKT["marketplace.json<br/>80 Plugin Definitions"]
    end

    subgraph "Plugin Components"
        PLG["Plugin Instance<br/>plugins/{name}/"]
        AGT["agents/<br/>Specialized Agents<br/>.md files"]
        CMD["commands/<br/>Tools & Workflows<br/>.md files"]
        SKL["skills/<br/>Knowledge Packages<br/>SKILL.md files"]
    end

    subgraph "Example: python-development"
        PY_DIR["plugins/python-development/"]
        PY_AGT["agents/<br/>python-pro.md<br/>django-pro.md<br/>fastapi-pro.md"]
        PY_CMD["commands/<br/>python-scaffold.md"]
        PY_SKL["skills/<br/>16 specialized skills<br/>async-python-patterns<br/>uv-package-manager<br/>..."]
    end

    MKT -->|"defines"| PLG
    PLG -->|"contains"| AGT
    PLG -->|"contains"| CMD
    PLG -->|"contains"| SKL

    PY_DIR -->|"3 agents"| PY_AGT
    PY_DIR -->|"1 command"| PY_CMD
    PY_DIR -->|"16 skills"| PY_SKL
```

**Sources:** [.claude-plugin/marketplace.json:1-50](), [README.md:40-41](), [CLAUDE.md:7-16]()

### Component Distribution

```mermaid
graph LR
    subgraph "80 Plugins"
        P1["Plugin 1"]
        P2["Plugin 2"]
        P3["Plugin N"]
    end

    subgraph "185 Agents"
        A1["backend-architect"]
        A2["python-pro"]
        A3["security-auditor"]
        AN["..."]
    end

    subgraph "100 Commands"
        C1["python-scaffold"]
        C2["security-hardening"]
        C3["test-generate"]
        CN["..."]
    end

    subgraph "153 Skills"
        S1["async-python-patterns"]
        S2["api-design-principles"]
        S3["sast-configuration"]
        SN["..."]
    end

    P1 --> A1
    P1 --> A2
    P1 --> C1
    P1 --> S1
    P2 --> A3
    P2 --> C2
    P2 --> S3
    P3 --> AN
    P3 --> CN
    P3 --> SN
```

**Sources:** [README.md:9-19](), [CLAUDE.md:3-4]()

## Installation Workflow

### Step 1: Add Marketplace
```bash
/plugin marketplace add wshobson/agents
```
This registers the marketplace without loading agents or tools into context [README.md:44-52]().

### Step 2: Browse and Install
```bash
/plugin                          # Browse available plugins
/plugin install <plugin-name>    # Install specific plugin
```
Each installed plugin loads **only its specific agents, commands, and skills** into Claude's context to minimize token usage [README.md:54-82]().

## Plugin Categories

### Development (6 plugins)

| Plugin Name | Description | Installation |
|:------------|:------------|:-------------|
| **debugging-toolkit** | Interactive debugging, developer experience optimization, and smart debugging workflows [marketplace.json:40-51]() | `/plugin install debugging-toolkit` |
| **backend-development** | Backend API design, GraphQL architecture, workflow orchestration with Temporal, and test-driven backend development [marketplace.json:65-76]() | `/plugin install backend-development` |
| **frontend-mobile-development** | Frontend UI development and mobile application implementation across platforms [marketplace.json:78-89]() | `/plugin install frontend-mobile-development` |
| **ui-design** | UI/UX design for mobile (iOS, Android, React Native) and web [docs/plugins.md:119-121]() | `/plugin install ui-design` |
| **multi-platform-apps** | Cross-platform app coordination (web/iOS/Android) [docs/plugins.md:122-124]() | `/plugin install multi-platform-apps` |
| **dotnet-contribution** | .NET backend with C#, ASP.NET Core, EF Core, and Dapper [plugins/dotnet-contribution/plugin.json:1-11]() | `/plugin install dotnet-contribution` |

**Sources:** [.claude-plugin/marketplace.json:40-51](), [.claude-plugin/marketplace.json:65-76](), [.claude-plugin/marketplace.json:78-89](), [docs/plugins.md:119-124](), [plugins/dotnet-contribution/plugin.json:1-11]()

### Infrastructure & Cloud (5 plugins)

| Plugin Name | Description | Installation |
|:------------|:------------|:-------------|
| **cloud-infrastructure** | AWS/Azure/GCP architecture, Kubernetes setup, Terraform IaC, and multi-cloud cost optimization [docs/plugins.md:78-81]() | `/plugin install cloud-infrastructure` |
| **kubernetes-operations** | K8s manifests, Helm charts, and GitOps workflows [README.md:71]() | `/plugin install kubernetes-operations` |
| **cicd-automation** | CI/CD pipeline configuration (GitHub Actions/GitLab) [plugins/cicd-automation/plugin.json:1-10]() | `/plugin install cicd-automation` |
| **deployment-validation** | Pre-deployment validation, environment checks, and rollback strategies [plugins/deployment-validation/plugin.json:1-10]() | `/plugin install deployment-validation` |
| **observability-monitoring** | Monitoring, logging, tracing, and alerting for distributed systems [plugins/observability-monitoring/plugin.json:1-10]() | `/plugin install observability-monitoring` |

**Sources:** [docs/plugins.md:78-81](), [README.md:71-72](), [plugins/cicd-automation/plugin.json:1-10](), [plugins/deployment-validation/plugin.json:1-10](), [plugins/observability-monitoring/plugin.json:1-10]()

### Quality & Evaluation (NEW)

| Plugin Name | Description | Installation |
|:------------|:------------|:-------------|
| **plugin-eval** | Three-layer quality evaluation framework for plugins/skills [README.md:134-149]() | `/plugin install plugin-eval` |
| **comprehensive-review** | Multi-perspective code analysis covering security, performance, architecture, testing, and documentation [README.md:76]() | `/plugin install comprehensive-review` |
| **security-scanning** | SAST, dependency scanning, and security hardening [plugins/security-scanning/plugin.json:1-10]() | `/plugin install security-scanning` |
| **unit-testing** | Unit and integration test automation for Python and JavaScript with debugging support [marketplace.json:104-115]() | `/plugin install unit-testing` |
| **qa-orchestra** | Multi-agent QA toolkit (10 agents, Chrome MCP live validation, stack-agnostic) — external plugin [docs/plugins.md:144-146]() | `/plugin install qa-orchestra` |

**Key Agents in plugin-eval:**
- `eval-orchestrator` (Opus): Coordinates evaluation runs [docs/plugin-eval.md:136]()
- `eval-judge` (Sonnet): Scores semantic dimensions [docs/plugin-eval.md:137]()

**Sources:** [README.md:134-149](), [docs/plugin-eval.md:132-137](), [plugins/security-scanning/plugin.json:1-10](), [marketplace.json:104-115](), [docs/plugins.md:144-146]()

### AI & ML (4 plugins)

| Plugin Name | Description | Installation |
|:------------|:------------|:-------------|
| **llm-application-dev** | LLM application development with LangGraph, RAG systems, vector search, and AI agent architectures [marketplace.json:183-194]() | `/plugin install llm-application-dev` |
| **agent-orchestration** | Multi-agent system optimization, agent improvement workflows, and context management [marketplace.json:196-207]() | `/plugin install agent-orchestration` |
| **machine-learning-ops** | MLOps, model deployment, monitoring, and data drift detection [plugins/machine-learning-ops/plugin.json:1-10]() | `/plugin install machine-learning-ops` |
| **data-science-analytics** | Data analysis, statistical modeling, and machine learning pipelines [plugins/data-science-analytics/plugin.json:1-10]() | `/plugin install data-science-analytics` |

**Sources:** [.claude-plugin/marketplace.json:183-194](), [.claude-plugin/marketplace.json:196-207](), [plugins/machine-learning-ops/plugin.json:1-10](), [plugins/data-science-analytics/plugin.json:1-10]()

### Specialized Domains

#### Blockchain & Web3
- **blockchain-web3**: Smart contracts (Solidity), DeFi protocols, and NFT platforms [plugins/blockchain-web3/plugin.json:1-11]().

#### Data Engineering
- **data-engineering**: ETL pipelines, data warehouse design, and batch processing [plugins/data-engineering/plugin.json:1-11]().

#### Modernization
- **framework-migration**: Framework updates and architectural transformation [plugins/framework-migration/plugin.json:1-11]().

#### Incident Response
- **incident-response**: Production incident management and triage workflows [plugins/incident-response/plugin.json:1-11]().

#### Functional Programming
- **functional-programming**: Haskell, Scala, and functional design patterns [plugins/functional-programming/plugin.json:1-10](). Includes agents like `haskell-pro` [plugins/functional-programming/agents/haskell-pro.md:2-4]().

**Sources:** [plugins/blockchain-web3/plugin.json:1-11](), [plugins/data-engineering/plugin.json:1-11](), [plugins/framework-migration/plugin.json:1-11](), [plugins/incident-response/plugin.json:1-11](), [plugins/functional-programming/plugin.json:1-10](), [plugins/functional-programming/agents/haskell-pro.md:2-4]()

## Plugin Evaluation Framework (PluginEval)

The `plugin-eval` plugin provides a rigorous certification process for all other plugins in the directory [docs/plugin-eval.md:3-8]().

### Evaluation Architecture

```mermaid
graph TD
    subgraph "CLI / Slash Commands"
        CMD_EVAL["/eval"]
        CMD_CERT["/certify"]
        CMD_COMP["/compare"]
    end

    subgraph "Eval Engine"
        EE["Composite Scoring"]
        L1["Layer 1: Static Analysis<br/>(Deterministic)"]
        L2["Layer 2: LLM Judge<br/>(Semantic)"]
        L3["Layer 3: Monte Carlo<br/>(Statistical)"]
    end

    subgraph "Data Sources"
        SKL["SKILL.md"]
        AGT["agents/*.md"]
        PLG["plugin.json"]
    end

    CMD_EVAL --> EE
    CMD_CERT --> EE
    EE --> L1
    EE --> L2
    EE --> L3
    L1 --> SKL
    L2 --> SKL
    L3 --> SKL
```

**Sources:** [docs/plugin-eval.md:9-34](), [docs/plugin-eval.md:143-173]()

### Quality Badges
Plugins are graded based on their composite scores [docs/plugin-eval.md:204-209]():
- **Platinum (★★★★★)**: ≥ 90
- **Gold (★★★★)**: ≥ 80
- **Silver (★★★)**: ≥ 70
- **Bronze (★★)**: ≥ 60

**Sources:** [docs/plugin-eval.md:204-209](), [CLAUDE.md:128-130]()

## Plugin Component Mapping

The registry structure allows for automatic discovery of components based on directory conventions [CLAUDE.md:70-75]().

| Category | Plugins | Key Agents | Key Skills |
|:---------|:--------|:-----------|:-----------|
| Development | 6 | `python-pro`, `django-pro`, `backend-architect` | `async-python-patterns`, `api-design-principles` |
| Infrastructure | 5 | `cloud-architect`, `kubernetes-architect` | `terraform-module-library`, `k8s-manifest-generator` |
| Quality & Evaluation | 5 | `security-auditor`, `eval-orchestrator` | `sast-configuration`, `evaluation-methodology` |
| AI & ML | 4 | `llm-expert`, `mlops-engineer` | `rag-implementation`, `llm-evaluation` |
| Functional Programming | 1 | `haskell-pro` | `pure-functional-design` |

**Sources:** [README.md:88-93](), [docs/plugin-eval.md:132-142](), [CLAUDE.md:81-89](), [docs/agent-skills.md:15-22](), [docs/agent-skills.md:24-36](), [docs/agent-skills.md:38-50](), [docs/agents.md:11-23](), [docs/agents.md:52-57](), [plugins/functional-programming/agents/haskell-pro.md:2-4]()

---

# Page: Community & Contribution

# Community & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/moderation_report.yml](.github/ISSUE_TEMPLATE/moderation_report.yml)
- [.github/ISSUE_TEMPLATE/new_subagent.yml](.github/ISSUE_TEMPLATE/new_subagent.yml)

</details>



This page outlines the guidelines for engaging with the `claude-code-workflows` community and contributing to the ecosystem of 80 plugins, 185 agents, 153 skills, and 100 commands. The project relies on a structured contribution model to maintain the quality of the four-tier model strategy and multi-agent orchestration patterns.

For details on the technical architecture, see [Core Concepts](#2). For installation, see [Getting Started](#3).

## Community Standards

All participants are expected to follow the [Code of Conduct](.github/CODE_OF_CONDUCT.md:1-76)(). We pledge to make participation a harassment-free experience by using welcoming language, being respectful of differing viewpoints, and focusing on what is best for the community [.github/CODE_OF_CONDUCT.md:3-18]().

### Acceptable vs. Unacceptable Behavior

| Category | Examples |
| :--- | :--- |
| **Acceptable** | Empathy, constructive criticism, inclusive language [.github/CODE_OF_CONDUCT.md:13-18]() |
| **Unacceptable** | Hate speech, doxxing, LLM-generated spam, trolling [.github/CODE_OF_CONDUCT.md:22-34]() |

**Enforcement:** Violations can result in warnings, temporary restrictions, or permanent bans [.github/CODE_OF_CONDUCT.md:47-52](). Reports should be filed using the `moderation` label [.github/CODE_OF_CONDUCT.md:41]().

**Sources:** [.github/CODE_OF_CONDUCT.md:1-76]()

## Reporting Issues & Bugs

Technical bugs regarding existing subagents or the orchestration framework should be reported using the **Bug Report** template [.github/ISSUE_TEMPLATE/bug_report.yml:2-4](). This ensures maintainers have the necessary context to reproduce and fix issues.

*   **Preliminary Checks:** Ensure the issue isn't a duplicate and adheres to the Code of Conduct [.github/ISSUE_TEMPLATE/bug_report.yml:22-27]().
*   **Required Info:** Affected subagent (e.g., `python-pro`), reproduction steps, and expected vs. actual behavior [.github/ISSUE_TEMPLATE/bug_report.yml:31-68]().

For details, see [Reporting Issues & Bugs](#10.1).

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-76]()

## Proposing New Plugins & Features

New capabilities are introduced through two distinct workflows: **Feature Requests** for existing agents and **New Subagent Proposals** for entirely new domains [.github/ISSUE_TEMPLATE/feature_request.yml:13-15]().

### Proposal Requirements
Proposals for new agents (e.g., `blockchain-developer`) require:
*   **Unique Value Proposition:** How it differs from the 185 existing agents [.github/ISSUE_TEMPLATE/new_subagent.yml:53-61]().
*   **Domain Expertise:** Evidence of the proposer's experience in the specialized area [.github/ISSUE_TEMPLATE/new_subagent.yml:108-117]().
*   **Example Interactions:** Mock dialogues showing how the agent handles specific tasks [.github/ISSUE_TEMPLATE/new_subagent.yml:90-105]().

For details, see [Proposing New Plugins & Features](#10.2).

**Sources:** [.github/ISSUE_TEMPLATE/new_subagent.yml:1-127](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-82]()

## Contributing to the Repository

Technical contributions include bug fixes, performance optimizations, and documentation improvements [.github/CONTRIBUTING.md:13-18](). All contributions must follow the established multi-tier architecture and progressive disclosure patterns.

### Contribution Workflow

```mermaid
graph TD
    "Start"["Start"] --> "Issue"["Create/Find Issue"]
    "Issue" --> "Fork"["Fork & Branch"]
    "Fork" --> "Implement"["Implement Changes"]
    "Implement" --> "Quality"["PluginEval Certification"]
    "Quality" --> "PR"["Submit Pull Request"]
    "PR" --> "Review"["Maintainer Review"]
    "Review" --> "Merge"["Merge to Main"]

    subgraph "Quality Standards"
        "Implement" -.-> "Prompt"["Structured Prompting"]
        "Implement" -.-> "Safety"["Safety Considerations"]
    end
```

**Sources:** [.github/CONTRIBUTING.md:33-55](), [.github/CONTRIBUTING.md:76-85]()

### Authoring Conventions
Contributors must adhere to:
1.  **Clear Specialization:** Agents must have a specific domain (e.g., `database-optimizer`) [.github/CONTRIBUTING.md:80]()
2.  **Standard Formatting:** Consistent YAML frontmatter and Markdown sections [.github/CONTRIBUTING.md:90]()
3.  **CI/CD Integration:** New plugins must pass `PluginEval` scoring and certification (Refer to [PluginEval Quality Framework](#8) for details).

For technical authoring details, see [Contributing to the Repository](#10.4).

**Sources:** [.github/CONTRIBUTING.md:1-141]()

## Community Engagement

The project uses several channels for coordination:
*   **GitHub Discussions:** For brainstorming, Q&A, and general feedback [.github/ISSUE_TEMPLATE/config.yml:4-6]().
*   **Moderation Reports:** For reporting Code of Conduct violations [.github/ISSUE_TEMPLATE/moderation_report.yml:3-5]().
*   **Wiki:** For comprehensive technical documentation and architectural guides.

### Community Interaction Map

```mermaid
graph LR
    "User"["Community Member"] -- "Questions" --> "Discussions"["GitHub Discussions"]
    "User" -- "Bugs" --> "BugReport"["ISSUE_TEMPLATE/bug_report.yml"]
    "User" -- "New Ideas" --> "FeatureRequest"["ISSUE_TEMPLATE/feature_request.yml"]
    "User" -- "Violations" --> "ModReport"["ISSUE_TEMPLATE/moderation_report.yml"]
    
    "Discussions" --> "Maintainers"["Repository Maintainers"]
    "BugReport" --> "Maintainers"
    "FeatureRequest" --> "Maintainers"
    "ModReport" --> "Maintainers"
```

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-13](), [.github/ISSUE_TEMPLATE/moderation_report.yml:1-119]()

For more information on community standards, see [Community Guidelines & Code of Conduct](#10.3).

---

# Page: Reporting Issues & Bugs

# Reporting Issues & Bugs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/moderation_report.yml](.github/ISSUE_TEMPLATE/moderation_report.yml)
- [.github/ISSUE_TEMPLATE/new_subagent.yml](.github/ISSUE_TEMPLATE/new_subagent.yml)

</details>



This page documents the process for reporting technical bugs and issues with agents, skills, commands, or plugins in the repository. It explains how to use the GitHub issue templates to create actionable reports that help maintainers diagnose and resolve problems effectively.

For proposing new features or subagents, see [Proposing New Plugins & Features](9.2). For reporting harassment or conduct violations, see the `moderation` label process defined in the [Code of Conduct](.github/CODE_OF_CONDUCT.md).

---

## Purpose and Scope

Bug reports are used exclusively for **technical issues** with existing repository components:

- Agents producing incorrect or unexpected outputs.
- Skills failing to activate or providing wrong instructions.
- Commands failing or behaving incorrectly during orchestration.
- Multi-agent workflow breakdowns (e.g., context passing failures).
- Documentation inaccuracies in agent prompt files.

**Out of Scope**: General questions, usage help, or brainstorming should use GitHub Discussions instead [[.github/ISSUE_TEMPLATE/config.yml:4-6]]().

---

## Issue Classification & Data Flow

The repository utilizes specific entry points to ensure issues reach the correct maintainer workflow.

### Natural Language Space to Code Entity Mapping

The following diagram maps user-facing problems to the specific GitHub Issue templates and labels defined in the codebase.

```mermaid
graph TD
    subgraph "User Experience (Natural Language)"
        PROBLEM["Encountered a Problem"]
        BAD_CODE["'The Python agent generates<br/>broken async code'"]
        HARASS["'Someone is being<br/>disrespectful in a PR'"]
        NEW_IDEA["'I want a new agent for<br/>Rust development'"]
        HELP["'How do I install<br/>the SEO plugin?'"]
    end

    subgraph "Code Entity Space (GitHub Templates)"
        BUG_TEMP["bug_report.yml<br/>label: 'bug'"]
        MOD_TEMP["moderation_report.yml<br/>label: 'moderation'"]
        FEAT_TEMP["feature_request.yml<br/>label: 'enhancement'"]
        AGENT_TEMP["new_subagent.yml<br/>label: 'new-subagent'"]
        DISC["GitHub Discussions<br/>(config.yml)"]
    end

    PROBLEM --> BAD_CODE
    PROBLEM --> HARASS
    PROBLEM --> NEW_IDEA
    PROBLEM --> HELP

    BAD_CODE --> BUG_TEMP
    HARASS --> MOD_TEMP
    NEW_IDEA --> AGENT_TEMP
    HELP --> DISC
```

**Sources:** [[.github/ISSUE_TEMPLATE/bug_report.yml:1-5]](), [[.github/ISSUE_TEMPLATE/moderation_report.yml:1-6]](), [[.github/ISSUE_TEMPLATE/feature_request.yml:1-5]](), [[.github/ISSUE_TEMPLATE/new_subagent.yml:1-5]](), [[.github/ISSUE_TEMPLATE/config.yml:4-6]]()

---

## Technical Bug Reporting Workflow

When a user submits a bug report, it follows a structured validation path defined in `bug_report.yml`.

### Bug Report Structure

The bug report uses a structured YAML form [[.github/ISSUE_TEMPLATE/bug_report.yml]]() with mandatory validation:

| Field ID | Component | Role | Required |
| :--- | :--- | :--- | :--- |
| `preliminary-checks` | Checkboxes | Ensures CoC compliance and duplicate search [[.github/ISSUE_TEMPLATE/bug_report.yml:18-28]]() | Yes |
| `subagent` | Input | Identifies the specific agent (e.g., `python-pro`) [[.github/ISSUE_TEMPLATE/bug_report.yml:31-37]]() | Yes |
| `bug-description` | Textarea | Concise description of the unexpected behavior [[.github/ISSUE_TEMPLATE/bug_report.yml:40-46]]() | Yes |
| `reproduction-steps`| Textarea | Step-by-step instructions to trigger the bug [[.github/ISSUE_TEMPLATE/bug_report.yml:49-59]]() | Yes |
| `expected-behavior` | Textarea | What the agent/command should have done [[.github/ISSUE_TEMPLATE/bug_report.yml:62-68]]() | Yes |
| `additional-context`| Textarea | Logs, screenshots, or environment details [[.github/ISSUE_TEMPLATE/bug_report.yml:70-75]]() | No |

### Implementation Flow

```mermaid
sequenceDiagram
    participant U as User
    participant G as GitHub UI
    participant T as bug_report.yml
    participant M as Maintainer

    U->>G: Clicks "New Issue"
    G->>T: Loads YAML Definition
    T->>U: Displays Structured Form
    U->>T: Inputs 'Affected Subagent' (e.g. 'python-pro')
    U->>T: Inputs 'Reproduction Steps'
    T->>G: Validates Required Fields
    G->>M: Triggers Notification (Label: 'bug')
    M->>G: Reviews context & steps
```

**Sources:** [[.github/ISSUE_TEMPLATE/bug_report.yml:1-76]](), [[.github/ISSUE_TEMPLATE/config.yml:2]]()

---

## Moderation & Conduct Reporting

The repository enforces a strict **Code of Conduct** [[.github/CODE_OF_CONDUCT.md]](). Violations such as hate speech, personal attacks, or automated spam are handled via the `moderation_report.yml` template.

### Violation Types & Enforcement

The `violation-type` dropdown in the moderation template maps directly to the standards in the Code of Conduct:

*   **Hate Speech/Discriminatory Language**: Abusive speech targeting protected groups [[.github/CODE_OF_CONDUCT.md:24-25]]().
*   **Personal Attacks/Harassment**: Hostile comments or intimidation [[.github/CODE_OF_CONDUCT.md:26-27]]().
*   **Spam/Automated Abuse**: Bulk-created issues or LLM-generated spam without curation [[.github/CODE_OF_CONDUCT.md:29-31]]().

### Reporting Mechanism

Users can report violations by:
1.  Creating an issue with the `moderation` label [[.github/CODE_OF_CONDUCT.md:41]]().
2.  Using the `moderation_report.yml` template which requires the location (URL/Issue #) and evidence [[.github/ISSUE_TEMPLATE/moderation_report.yml:53-85]]().

**Sources:** [[.github/CODE_OF_CONDUCT.md:20-34]](), [[.github/ISSUE_TEMPLATE/moderation_report.yml:35-50]]()

---

## Best Practices for Effective Reports

### 1. Specific Component Identification
Avoid vague descriptions. Use the exact names found in the repository.

*   **Bad**: "The agent is broken."
*   **Good**: "The `frontend-developer` subagent fails to generate Tailwind classes when `mobile-first` skill is active."

### 2. Complete Reproduction Steps
The `reproduction-steps` field should be treated as a script for the maintainer:
1.  Initialize environment: `/plugin install [plugin-name]`
2.  Input prompt: "[Exact text used]"
3.  Observation: "Agent returned X instead of Y"

### 3. Verification against Quality Standards
Before reporting a bug in agent output, verify the expected behavior against the **Quality Standards** defined in the contributing guide [[.github/CONTRIBUTING.md:76-85]]():
*   Does the agent have clear domain expertise?
*   Is the prompt engineering well-structured?
*   Is it integrated with existing patterns?

---

## Issue Template Configuration

The repository configuration in `config.yml` prevents "noise" by disabling blank issues and providing direct links to resources:

```yaml
blank_issues_enabled: false
contact_links:
  - name: GitHub Discussions
    url: https://github.com/wshobson/agents/discussions
  - name: Community Guidelines
    url: https://github.com/wshobson/agents/blob/main/.github/CODE_OF_CONDUCT.md
  - name: Contributing Guide
    url: https://github.com/wshobson/agents/blob/main/.github/CONTRIBUTING.md
```

**Sources:** [[.github/ISSUE_TEMPLATE/config.yml:1-13]]()

---

## Summary of Reporting Channels

| Need | Template / Channel | Label |
| :--- | :--- | :--- |
| Technical Bug | `bug_report.yml` | `bug` |
| New Agent Idea | `new_subagent.yml` | `new-subagent` |
| Feature Enhancement | `feature_request.yml` | `enhancement` |
| CoC Violation | `moderation_report.yml` | `moderation` |
| General Question | GitHub Discussions | N/A |

**Sources:** [[.github/ISSUE_TEMPLATE/bug_report.yml:5]](), [[.github/ISSUE_TEMPLATE/new_subagent.yml:5]](), [[.github/ISSUE_TEMPLATE/feature_request.yml:5]](), [[.github/ISSUE_TEMPLATE/moderation_report.yml:6]]()

---

# Page: Proposing New Plugins & Features

# Proposing New Plugins & Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/moderation_report.yml](.github/ISSUE_TEMPLATE/moderation_report.yml)
- [.github/ISSUE_TEMPLATE/new_subagent.yml](.github/ISSUE_TEMPLATE/new_subagent.yml)

</details>



## Purpose and Scope

This page provides technical guidelines for proposing new plugins, specialized subagents, and feature enhancements to the `agents` repository. It details the structured proposal process using GitHub issue templates, the required technical information for each proposal type, and the criteria used by maintainers during review.

For information about implementing approved features, see [9.4 Contributing to the Repository](). For reporting technical bugs, see [9.1 Reporting Issues & Bugs](). For community standards, see [9.3 Community Guidelines & Code of Conduct]().

---

## Proposal Types and Decision Flow

The repository uses structured YAML issue templates to categorize and validate incoming requests. The choice of template depends on whether the proposal introduces a new domain entity or enhances an existing one.

### Decision Logic for Proposals

```mermaid
flowchart TD
    Start["Idea for Enhancement"]
    
    CheckExists{"Does an agent<br/>for this domain<br/>already exist?"}
    
    CheckEnhance{"Is this an enhancement<br/>to existing agent<br/>capabilities?"}
    
    CheckOverlap{"Does this significantly<br/>overlap with existing<br/>agent functionality?"}
    
    NewAgent["Use: New Subagent<br/>Proposal Template<br/>(new_subagent.yml)"]
    
    Feature["Use: Feature Request<br/>Template<br/>(feature_request.yml)"]
    
    Refine["Refine proposal to<br/>differentiate from<br/>existing agents"]
    
    Start --> CheckExists
    CheckExists -->|"No"| CheckOverlap
    CheckExists -->|"Yes"| CheckEnhance
    
    CheckEnhance -->|"Yes"| Feature
    CheckEnhance -->|"No"| CheckOverlap
    
    CheckOverlap -->|"No"| NewAgent
    CheckOverlap -->|"Yes"| Refine
    
    Refine --> CheckExists
    
    style NewAgent stroke-width:2px
    style Feature stroke-width:2px
```

**Sources:** [.github/ISSUE_TEMPLATE/new_subagent.yml:1-127](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-82]()

---

## New Subagent Proposal Structure

The `new_subagent.yml` template enforces a high bar for new agent creation, requiring domain expertise and clear differentiation from the 112 existing agents.

### Proposal Template Architecture

```mermaid
flowchart TB
    subgraph "Preliminary Validation"
        PrelimChecks["preliminary-checks<br/>(lines 18-31)"]
        
        Check1["Code of Conduct<br/>(required)"]
        Check2["Review existing agents<br/>(required)"]
        Check3["Legitimate use cases<br/>(required)"]
        Check4["Domain expertise<br/>(required)"]
        
        PrelimChecks --> Check1
        PrelimChecks --> Check2
        PrelimChecks --> Check3
        PrelimChecks --> Check4
    end
    
    subgraph "Core Information"
        AgentName["agent-name<br/>(line 34)<br/>Input field"]
        DomainExp["domain-expertise<br/>(line 43)<br/>Textarea"]
        UniqueValue["unique-value<br/>(line 53)<br/>Textarea"]
    end
    
    subgraph "Technical Specifications"
        UseCases["use-cases<br/>(line 64)<br/>Numbered list"]
        Tools["tools-capabilities<br/>(line 77)<br/>Bullet list"]
        Examples["examples<br/>(line 90)<br/>Interaction scenarios"]
    end
    
    subgraph "Credibility Evidence"
        Expertise["expertise-evidence<br/>(line 108)<br/>Experience/credentials"]
        Context["additional-context<br/>(line 120)<br/>Optional resources"]
    end
    
    PrelimChecks --> AgentName
    AgentName --> DomainExp
    DomainExp --> UniqueValue
    UniqueValue --> UseCases
    UseCases --> Tools
    Tools --> Examples
    Examples --> Expertise
    Expertise --> Context
```

**Sources:** [.github/ISSUE_TEMPLATE/new_subagent.yml:18-120]()

### Critical Prerequisites

The template enforces four critical checkboxes before submission [.github/ISSUE_TEMPLATE/new_subagent.yml:18-31]():
1. **Code of Conduct**: Must confirm reading [`.github/CODE_OF_CONDUCT.md`]() [.github/ISSUE_TEMPLATE/new_subagent.yml:22]().
2. **Duplicate Prevention**: Must review existing agents to ensure no overlap [.github/ISSUE_TEMPLATE/new_subagent.yml:25]().
3. **Legitimate Use**: Must confirm proposal is for constructive purposes only [.github/ISSUE_TEMPLATE/new_subagent.yml:28]().
4. **Domain Expertise**: Proposer must have background in the proposed area [.github/ISSUE_TEMPLATE/new_subagent.yml:30]().

**Warning**: Proposals for malicious or harmful capabilities will be rejected and may result in moderation action [.github/ISSUE_TEMPLATE/new_subagent.yml:13-15]().

---

## Feature Request Structure

The `feature_request.yml` template is used for enhancing existing agents. It focuses on identifying the specific target agent and the problem-solution alignment.

### Required Fields Breakdown

| Field ID | Type | Purpose | Reference |
|----------|------|---------|-----------|
| `subagent` | Input | Target agent (e.g., `python-pro`, `frontend-developer`) | [.github/ISSUE_TEMPLATE/feature_request.yml:31]() |
| `problem-description` | Textarea | What problem does this feature solve? | [.github/ISSUE_TEMPLATE/feature_request.yml:40]() |
| `proposed-solution` | Textarea | Description of the preferred solution | [.github/ISSUE_TEMPLATE/feature_request.yml:49]() |
| `use-cases` | Textarea | Specific examples of how it would be used | [.github/ISSUE_TEMPLATE/feature_request.yml:58]() |
| `alternatives` | Textarea | Other solutions considered and why they failed | [.github/ISSUE_TEMPLATE/feature_request.yml:70]() |

**Sources:** [.github/ISSUE_TEMPLATE/feature_request.yml:31-75]()

---

## Proposal Submission Workflow

### GitHub Issue Template Selection Process

The `config.yml` file disables blank issues and directs users to structured templates or discussions [.github/ISSUE_TEMPLATE/config.yml:1-13]().

```mermaid
sequenceDiagram
    participant User as "Proposer"
    participant GH as "GitHub Issues"
    participant Config as "config.yml"
    participant System as "Validation System"
    
    User->>GH: Click "New Issue"
    GH->>Config: Load configuration
    Note over Config: blank_issues_enabled: false (line 2)
    Config->>GH: Show Template List
    
    alt New Agent Proposal
        User->>GH: Select "New Subagent Proposal"
        GH->>System: Load new_subagent.yml
        System->>User: Display form with labels: ["new-subagent"]
    else Feature Enhancement
        User->>GH: Select "Feature Request"
        GH->>System: Load feature_request.yml
        System->>User: Display form with labels: ["enhancement"]
    end
    
    User->>System: Submit Form
    System->>GH: Create Issue with auto-assigned label
```

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-13](), [.github/ISSUE_TEMPLATE/new_subagent.yml:1-6](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-6]()

---

## Review Criteria and Evaluation Framework

Maintainers evaluate proposals based on the depth of information provided in the YAML fields.

### Evaluation Dimensions

| Criterion | Template Source | Evaluation Question |
|-----------|-----------------|---------------------|
| **Differentiation** | `unique-value` | Does this overlap with existing agents? |
| **Technical Scope** | `tools-capabilities` | Are the required tools (Bash, File manipulation) sufficient? |
| **Feasibility** | `examples` | Does the proposed interaction fit the LLM-agent paradigm? |
| **Credibility** | `expertise-evidence` | Does the proposer have the background to define this agent? |

**Sources:** [.github/ISSUE_TEMPLATE/new_subagent.yml:53-117]()

---

## Moderation and Enforcement

All proposals must adhere to the **Code of Conduct** [.github/CODE_OF_CONDUCT.md:1-76]().

### Prohibited Content
- **Hate Speech**: Abusive speech against groups [.github/CODE_OF_CONDUCT.md:24]().
- **LLM-generated Spam**: Submitting AI content without human curation [.github/CODE_OF_CONDUCT.md:31]().
- **Malicious Capabilities**: Proposals for harmful use cases [.github/ISSUE_TEMPLATE/new_subagent.yml:13-15]().

### Enforcement Actions
Violations may result in:
1. **Warning**: For minor offenses [.github/CODE_OF_CONDUCT.md:49]().
2. **Immediate Removal**: For hate speech or threats [.github/CODE_OF_CONDUCT.md:55]().
3. **Permanent Ban**: For severe or repeated violations [.github/CODE_OF_CONDUCT.md:51]().

**Sources:** [.github/CODE_OF_CONDUCT.md:24-58](), [.github/ISSUE_TEMPLATE/new_subagent.yml:13-15]()

---

# Page: Community Guidelines & Code of Conduct

# Community Guidelines & Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/moderation_report.yml](.github/ISSUE_TEMPLATE/moderation_report.yml)
- [.github/ISSUE_TEMPLATE/new_subagent.yml](.github/ISSUE_TEMPLATE/new_subagent.yml)

</details>



## Purpose and Scope

This document outlines the community standards, code of conduct, and moderation guidelines for the `agents` repository. It defines expected behavior, reporting mechanisms, and enforcement procedures to maintain a respectful, constructive collaborative environment for AI agent development.

The guidelines apply to all community spaces, including Issues, Pull Requests, Discussions, the Wiki, and external representations of the project [[.github/CODE_OF_CONDUCT.md:60-68]]().

## Community Standards and Behavior

The community is committed to a harassment-free experience regardless of personal characteristics or experience level [[.github/CODE_OF_CONDUCT.md:3-8]]().

### Acceptable vs. Unacceptable Behavior

The project maintains high standards for professional interaction, specifically addressing challenges unique to AI development like automated spam.

| Category | Examples of Behavior | Source |
|:---|:---|:---|
| **Acceptable** | Inclusive language, respecting viewpoints, accepting criticism, focusing on community best interests, empathy. | [[.github/CODE_OF_CONDUCT.md:11-18]]() |
| **Unacceptable** | Hate speech, personal attacks, harassment, doxxing, sexual harassment, trolling. | [[.github/CODE_OF_CONDUCT.md:20-33]]() |
| **AI-Specific Prohibitions** | **Automated abuse**: Using bots/scripts to bulk-create issues/PRs.<br>**LLM-generated spam**: Submitting AI content without human curation. | [[.github/CODE_OF_CONDUCT.md:30-31]]() |

### Technical Quality Standards
Beyond conduct, contributions must meet specific quality bars to be accepted:
*   **Subagents**: Must have clear domain expertise, well-structured prompt engineering, and practical use cases [[.github/CONTRIBUTING.md:78-85]]().
*   **Documentation**: Must be clear, accurate, and use consistent formatting [[.github/CONTRIBUTING.md:87-92]]() (e.g., this Wiki).

Sources: [[.github/CODE_OF_CONDUCT.md:3-33]](), [[.github/CONTRIBUTING.md:78-92]]()

## Issue Template Enforcement Architecture

The repository implements community standards through GitHub issue templates that enforce preliminary checks and guide appropriate behavior. All interactions require acknowledgment of the Code of Conduct.

### Community Interaction Flow

```mermaid
graph TB
    "User"["Community Member"]
    
    subgraph "Issue_Template_System"
        "Config"["config.yml<br/>Template Router"]
        "BugTemplate"["bug_report.yml<br/>Technical Issues"]
        "FeatureTemplate"["feature_request.yml<br/>Enhancements"]
        "AgentTemplate"["new_subagent.yml<br/>Agent Proposals"]
        "ModTemplate"["moderation_report.yml<br/>CoC Violations"]
    end
    
    subgraph "Preliminary_Checks"
        "Check1"["Code of Conduct<br/>Acknowledgment"]
        "Check2"["Duplicate Search<br/>Verification"]
        "Check3"["Legitimate Use Case<br/>Confirmation"]
        "Check4"["Domain Expertise<br/>Validation"]
    end
    
    subgraph "Enforcement_Actions"
        "Warning"["Warning<br/>Minor Violation"]
        "Restriction"["Temporary Restriction<br/>Interaction Loss"]
        "Ban"["Permanent Ban<br/>Severe Violation"]
    end
    
    "User" -->|"Create Issue"| "Config"
    "Config" -->|"Bug"| "BugTemplate"
    "Config" -->|"Feature"| "FeatureTemplate"
    "Config" -->|"New Agent"| "AgentTemplate"
    "Config" -->|"Violation"| "ModTemplate"
    
    "BugTemplate" --> "Check1"
    "FeatureTemplate" --> "Check1"
    "AgentTemplate" --> "Check1"
    "AgentTemplate" --> "Check4"
    "ModTemplate" --> "Check1"
    
    "ModTemplate" -->|"Maintainer Review"| "Warning"
    "ModTemplate" -->|"Maintainer Review"| "Restriction"
    "ModTemplate" -->|"Maintainer Review"| "Ban"
```
Sources: [[.github/ISSUE_TEMPLATE/config.yml:1-13]](), [[.github/ISSUE_TEMPLATE/bug_report.yml:18-28]](), [[.github/ISSUE_TEMPLATE/feature_request.yml:17-28]](), [[.github/ISSUE_TEMPLATE/new_subagent.yml:18-31]](), [[.github/CODE_OF_CONDUCT.md:45-51]]()

## Code of Conduct Enforcement

### Consequences of Violations
Maintainers follow a graduated response scale for violations [[.github/CODE_OF_CONDUCT.md:45-51]]():
1.  **Warning**: For first offenses or minor violations.
2.  **Temporary restriction**: Temporary loss of interaction privileges.
3.  **Permanent ban**: For severe or repeated violations.

**Immediate Removal** occurs for hate speech, threats, doxxing, or bulk automated spam [[.github/CODE_OF_CONDUCT.md:53-59]]().

### Moderation Reporting
The repository provides a dedicated `moderation_report.yml` template to structure violation reports [[.github/ISSUE_TEMPLATE/moderation_report.yml:1-7]]().

| Report Field | Requirement | Code Reference |
|:---|:---|:---|
| **Violation Type** | Dropdown: Hate speech, harassment, spam, doxxing, etc. | [[.github/ISSUE_TEMPLATE/moderation_report.yml:35-50]]() |
| **Location** | Link to issue, PR, or comment. | [[.github/ISSUE_TEMPLATE/moderation_report.yml:53-60]]() |
| **Evidence** | Quotes, screenshots, or timestamps. | [[.github/ISSUE_TEMPLATE/moderation_report.yml:82-92]]() |
| **Impact** | Description of how it affected the user or community. | [[.github/ISSUE_TEMPLATE/moderation_report.yml:94-100]]() |

Sources: [[.github/CODE_OF_CONDUCT.md:35-59]](), [[.github/ISSUE_TEMPLATE/moderation_report.yml:35-100]]()

## Domain Expertise and Proposal Standards

### Agent Proposal Requirements
New agent proposals require domain expertise validation to ensure the "marketplace" remains high-quality [[.github/ISSUE_TEMPLATE/new_subagent.yml:10-15]](). Proposers must provide:
*   **Domain Expertise**: Specific technology or domain focus [[.github/ISSUE_TEMPLATE/new_subagent.yml:42-50]]().
*   **Unique Value**: Differentiation from existing agents [[.github/ISSUE_TEMPLATE/new_subagent.yml:53-61]]().
*   **Expertise Evidence**: Years of experience or credentials [[.github/ISSUE_TEMPLATE/new_subagent.yml:108-117]]().

### Malicious Content Policy
Proposals for malicious or harmful agent capabilities are strictly rejected and may result in immediate moderation action against the proposer [[.github/ISSUE_TEMPLATE/new_subagent.yml:13-15]]().

Sources: [[.github/ISSUE_TEMPLATE/new_subagent.yml:10-117]](), [[.github/CONTRIBUTING.md:72-73]]()

## Community Resource Integration

### Contact Points
The `config.yml` disables blank issues to enforce structured data and routes users to the following channels [[.github/ISSUE_TEMPLATE/config.yml:1-13]]():

| Resource | Purpose |
|:---|:---|
| **GitHub Discussions** | Questions, brainstorming, and general feedback. |
| **Code of Conduct** | Reference for community standards. |
| **Contributing Guide** | Technical workflow and submission standards. |

### Moderation Workflow Data Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "Moderation Template"
    participant M as "Maintainers"
    
    U->>T: Open [MODERATION] issue
    T->>U: Require preliminary checks (genuine violation)
    U->>T: Provide location (e.g., PR #456)
    U->>T: Select Violation Type (dropdown)
    U->>T: Provide evidence (screenshots/quotes)
    T->>M: Submit Issue with "moderation" label
    M->>M: Review within 24-48 hours
    alt Minor Violation
        M->>U: Issue Warning
    else Severe Violation
        M->>U: Permanent Ban / Account Blocking
    end
```

Sources: [[.github/ISSUE_TEMPLATE/moderation_report.yml:1-119]](), [[.github/CODE_OF_CONDUCT.md:35-59]](), [[.github/CONTRIBUTING.md:124-137]]()

---

# Page: Contributing to the Repository

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/moderation_report.yml](.github/ISSUE_TEMPLATE/moderation_report.yml)
- [.github/ISSUE_TEMPLATE/new_subagent.yml](.github/ISSUE_TEMPLATE/new_subagent.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)

</details>



This page provides technical guidelines for contributing new agents, skills, commands, and plugins to the marketplace. It covers architectural standards, authoring conventions, and the CI/CD review workflows required to maintain the system's high-quality standards.

## Overview

The repository uses a granular plugin architecture where each plugin contains agents, commands, and skills organized in a specific directory structure. Contributions must follow established conventions for file naming, frontmatter formatting, and progressive disclosure patterns to maintain consistency and token efficiency across the 81 plugins, 185 agents, 153 skills, and 100 commands [CLAUDE.md:3-3]().

## Repository Structure

The codebase follows a strict hierarchical organization with plugins as the top-level organizational unit.

### Directory Layout

```mermaid
graph TB
    subgraph "Repository Root"
        CP[".claude-plugin/marketplace.json"]
        PLUGINS["plugins/"]
        TOOLS["tools/"]
        DOCS["docs/"]
    end

    subgraph "Plugin Directory Structure"
        PLUGIN["plugins/{plugin-name}/"]
        PLUGIN_JSON[".claude-plugin/plugin.json"]
        AGENTS["plugins/{plugin-name}/agents/"]
        COMMANDS["plugins/{plugin-name}/commands/"]
        SKILLS["plugins/{plugin-name}/skills/"]
        HOOKS["plugins/{plugin-name}/hooks/"]
    end

    subgraph "Agent Files"
        AGENT1["agents/{agent-name}.md"]
        AGENT2["agents/python-pro.md"]
        AGENT3["agents/security-auditor.md"]
    end

    subgraph "Command Files"
        CMD1["commands/{command-name}.md"]
        CMD2["commands/full-stack-orchestration.md"]
        CMD3["commands/incident-response.md"]
    end

    subgraph "Skill Files"
        SKILL_DIR["skills/{skill-name}/"]
        SKILL_MD["SKILL.md"]
        SKILL_REFS["references/"]
        SKILL_ASSETS["assets/"]
    end

    CP -->|"Registers all plugins"| PLUGINS
    PLUGINS --> PLUGIN
    PLUGIN --> PLUGIN_JSON
    PLUGIN --> AGENTS
    PLUGIN --> COMMANDS
    PLUGIN --> SKILLS
    PLUGIN --> HOOKS

    AGENTS --> AGENT1
    AGENTS --> AGENT2
    AGENTS --> AGENT3

    COMMANDS --> CMD1
    COMMANDS --> CMD2
    COMMANDS --> CMD3

    SKILLS --> SKILL_DIR
    SKILL_DIR --> SKILL_MD
    SKILL_DIR --> SKILL_REFS
    SKILL_DIR --> SKILL_ASSETS
```
**Sources:** [CLAUDE.md:8-16](), [CLAUDE.md:43-49](), [docs/architecture.md:81-135]()

### Plugin Registration in marketplace.json

All plugins must be registered in the central marketplace configuration file `.claude-plugin/marketplace.json` [CLAUDE.md:9](). This file serves as the source of truth for the 25-category organization [docs/architecture.md:40-41]().

```mermaid
graph LR
    subgraph "marketplace.json Structure"
        ROOT["{<br/>  name: 'claude-code-workflows',<br/>  metadata: {...},<br/>  plugins: [...]<br/>}"]

        PLUGIN_DEF["{<br/>  name: 'python-development',<br/>  source: './plugins/python-development',<br/>  description: '...',<br/>  version: '1.2.0',<br/>  category: 'languages',<br/>  agents: [...],<br/>  commands: [...],<br/>  skills: [...]<br/>}"]

        AGENTS_ARRAY["['./agents/python-pro.md',<br/>'./agents/fastapi-expert.md']"]

        SKILLS_ARRAY["['./skills/pytest-patterns',<br/>'./skills/asyncio-optimization']"]

        COMMANDS_ARRAY["['./commands/refactor-module.md']"]
    end

    ROOT -->|"plugins array"| PLUGIN_DEF
    PLUGIN_DEF -->|"agents field"| AGENTS_ARRAY
    PLUGIN_DEF -->|"skills field"| SKILLS_ARRAY
    PLUGIN_DEF -->|"commands field"| COMMANDS_ARRAY
```
**Sources:** [CLAUDE.md:78-79](), [.github/workflows/validate.yml:48-50]()

## Creating New Agents

Agents are specialized AI personas defined using markdown files with YAML frontmatter [CLAUDE.md:29-30](). Proposals for new agents must be submitted via the "New Subagent Proposal" template [.github/ISSUE_TEMPLATE/new_subagent.yml:2-5]().

### Agent Frontmatter Conventions

| Field | Required | Format | Description |
|-------|----------|--------|-------------|
| `name` | Yes | `kebab-case` | Unique identifier, lowercase with hyphens [CLAUDE.md:32]() |
| `description` | Yes | String | Clear description of agent's role and expertise [CLAUDE.md:33]() |
| `model` | Yes | `opus`, `sonnet`, `haiku`, `inherit` | Claude model assignment (4-tier strategy) [CLAUDE.md:34]() |
| `color` | No | `blue`, `green`, `red`, `yellow`, `cyan`, `magenta` | Optional color for UI representation [CLAUDE.md:35]() |
| `tools` | No | Comma-separated string of tool names | Restricts available tools for the agent [CLAUDE.md:36]() |

**Example Agent Frontmatter:**
```yaml
---
name: haskell-pro
description: Expert Haskell engineer specializing in advanced type systems, pure functional design, and high-reliability software. Use PROACTIVELY for type-level programming, concurrency, and architecture guidance.
model: sonnet
---
```
**Sources:** [CLAUDE.md:31-37](), [plugins/functional-programming/agents/haskell-pro.md:1-5]()

### Model Assignment Guidelines

Contributors must assign models based on task complexity and criticality, following the four-tier model strategy [CLAUDE.md:81-89]():
- **Opus (Tier 1)**: Architecture, security, code review, production coding [CLAUDE.md:84-85]().
- **Inherit (Tier 2)**: Complex tasks where the user chooses the model [CLAUDE.md:86]().
- **Sonnet (Tier 3)**: Docs, testing, debugging, support [CLAUDE.md:87]().
- **Haiku (Tier 4)**: Fast operations, SEO, deployment, simple tasks [CLAUDE.md:88]().

**Sources:** [CLAUDE.md:81-89](), [docs/architecture.md:200-207]()

## Creating New Skills

Skills provide modular knowledge packages using progressive disclosure to minimize token usage [CLAUDE.md:41]().

### Skill Structure and Frontmatter

A skill is defined within its own directory `skills/<skill-name>/` containing `SKILL.md` and optional `references/` and `assets/` subdirectories [CLAUDE.md:43-49]().

```yaml
---
name: skill-name
description: "Use this skill when [specific trigger conditions]."
---
```
**Sources:** [CLAUDE.md:51-56]()

### Progressive Disclosure Pattern

Skills use a three-tier architecture for token efficiency [docs/architecture.md:169-176]():
1.  **Metadata Layer**: YAML frontmatter with `name` and `description` (always loaded) [docs/architecture.md:171]().
2.  **Instructions Layer**: Core guidance and patterns in `SKILL.md` (loaded when activated) [docs/architecture.9:172]().
3.  **Resources Layer**: Examples, templates, or supporting material in `references/` or `assets/` (loaded on demand) [docs/architecture.md:173]().

This pattern ensures that only relevant information is loaded into the LLM's context, optimizing token usage and improving response accuracy [docs/architecture.md:189-190]().

**Sources:** [docs/architecture.md:169-176](), [docs/agent-skills.md:10-11]()

## Creating New Commands

Commands are tools or orchestrators that can be invoked directly by users or other agents. They are defined in markdown files within the `commands/` directory of a plugin.

### Command Frontmatter Requirements

| Field | Required | Format | Description |
|-------|----------|--------|-------------|
| `description` | Yes | String | What this command does [CLAUDE.md:63]() |
| `argument-hint` | No | String | Example argument usage, e.g., `<path> [--flag]` [CLAUDE.md:64]() |

**Example Command Frontmatter:**
```yaml
---
description: What this command does
argument-hint: <path> [--flag]
---
```
**Sources:** [CLAUDE.md:62-65]()

## Contribution Workflow

The repository enforces an "Issues First" policy, meaning all significant contributions should start with an issue [CLAUDE.md:148-149]().

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub as "GitHub Issues/PRs"
    participant CI as "CI/CD Pipeline"
    participant Maintainer

    Note over Contributor: 1. Search existing issues and documentation
    Contributor->>GitHub: Create Issue (e.g., New Subagent Proposal [.github/ISSUE_TEMPLATE/new_subagent.yml:2-5](), Feature Request, Bug Report)
    Note over GitHub: Use appropriate .github/ISSUE_TEMPLATE/

    Maintainer-->>Contributor: Review proposal, provide feedback, or approve

    Note over Contributor: 2. Fork repository & Create a new branch
    Contributor->>Contributor: Implement changes (new agent, skill, command, or plugin)
    Contributor->>Contributor: Follow naming conventions (kebab-case)
    Contributor->>Contributor: Run local validation (e.g., `uv run plugin-eval score`)

    Note over Contributor: 3. Submit Pull Request
    Contributor->>GitHub: Create PR referencing the approved Issue

    GitHub->>CI: Trigger `validate.yml` workflow
    CI->>CI: Validate JSON files (`marketplace.json`, `plugin.json`, `hooks.json`) [.github/workflows/validate.yml:11-45]()
    CI->>CI: Run `plugin-eval` pytest suite [.github/workflows/validate.yml:71-92]()
    CI-->>GitHub: Report CI status (pass/fail)

    Maintainer->>GitHub: Review code, CI results, and adherence to guidelines
    Maintainer-->>Contributor: Request changes or approve

    Contributor->>GitHub: Address feedback, push new commits

    Maintainer->>GitHub: Merge to `main` branch
```
**Sources:** [.github/ISSUE_TEMPLATE/new_subagent.yml:2-5](), [.github/workflows/validate.yml:11-92]()

## Quality & Community Standards

### Code of Conduct
All contributors must adhere to the [Code of Conduct](.github/CODE_OF_CONDUCT.md). Unacceptable behavior includes hate speech, personal attacks, and "LLM-generated spam" (submitting AI content without meaningful human curation) [.github/CODE_OF_CONDUCT.md:20-31]().

### Content Guidelines
- **Accepted**: Specialized domain expertise, well-researched feature requests, and clear bug reports.
- **Rejected**: Malicious capabilities, copyright infringement, and low-effort submissions.

### Development Tools
The repository uses `uv` for Python package management and `ruff` for linting/formatting [CLAUDE.md:145-146]().
The `plugins/plugin-eval` directory contains the `PluginEval` framework for evaluating plugin quality [CLAUDE.md:91-92]().

**PluginEval CLI Commands:**
- `uv run plugin-eval score path/to/skill --depth quick`: Quick evaluation (static analysis only) [CLAUDE.md:69-70]().
- `uv run plugin-eval score path/to/skill --depth standard`: Standard evaluation (static + LLM judge) [CLAUDE.md:72-73]().
- `uv run plugin-eval certify path/to/skill`: Full certification (all three layers) [CLAUDE.md:100-101]().
- `uv run plugin-eval compare path/to/skill-a path/to/skill-b`: Compare two skills [CLAUDE.md:108-109]().

**Sources:** [CLAUDE.md:91-141](), [CLAUDE.md:145-146](), [.github/CODE_OF_CONDUCT.md:20-31]()

## Validation Checklist

Before submitting a Pull Request, ensure the following:

| Category | Requirement |
|-----------|-------------|
| **Naming** | All files and frontmatter names use `kebab-case` [CLAUDE.md:153]() |
| **Safety** | No malicious or harmful capabilities included [.github/ISSUE_TEMPLATE/new_subagent.yml:13-15]() |
| **Documentation** | Accurate technical information and consistent formatting. |
| **Registration** | Plugin is registered in `.claude-plugin/marketplace.json` [CLAUDE.md:152]() |
| **Conduct** | PR description follows community standards [.github/CODE_OF_CONDUCT.md:11-18]() |
| **JSON Validity** | All `.json` files (e.g., `marketplace.json`, `plugin.json`, `hooks.json`) are valid JSON [.github/workflows/validate.yml:17-45]() |
| **PluginEval Tests** | `pytest` suite for `plugin-eval` passes [.github/workflows/validate.yml:92]() |

**Sources:** [CLAUDE.md:152-153](), [.github/ISSUE_TEMPLATE/new_subagent.yml:13-15](), [.github/workflows/validate.yml:17-45](), [.github/workflows/validate.yml:92]()

---

# Page: Repository Configuration

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [plugins/conductor/.claude-plugin/plugin.json](plugins/conductor/.claude-plugin/plugin.json)
- [plugins/conductor/README.md](plugins/conductor/README.md)
- [plugins/conductor/commands/implement.md](plugins/conductor/commands/implement.md)
- [plugins/conductor/commands/manage.md](plugins/conductor/commands/manage.md)
- [plugins/conductor/commands/new-track.md](plugins/conductor/commands/new-track.md)
- [plugins/conductor/commands/revert.md](plugins/conductor/commands/revert.md)
- [plugins/conductor/commands/setup.md](plugins/conductor/commands/setup.md)
- [plugins/conductor/commands/status.md](plugins/conductor/commands/status.md)
- [plugins/conductor/templates/tracks.md](plugins/conductor/templates/tracks.md)
- [tools/requirements.txt](tools/requirements.txt)
- [tools/yt-design-extractor.py](tools/yt-design-extractor.py)

</details>



This document provides a technical reference for the repository structure, configuration files, development setup, and the **Conductor** context-driven development plugin. The repository implements a hierarchical plugin architecture with 72 plugins containing 112 agents, 146 skills, 79 tools, and 16 multi-agent orchestrators.

For information about installing and using plugins, see [Installation & Plugin Management](#3.1). For details on development utilities, see [Development Tools & Makefile](#11.2).

## Repository Structure Overview

The repository is organized as a plugin marketplace with a central registry and hierarchical plugin directories. Each plugin contains specialized agents, skills, and commands.

### High-Level Directory Structure

```mermaid
graph TD
    subgraph "Repository Root"
        MJ["marketplace.json<br/>Central Plugin Registry"]
        PluginsDir["plugins/<br/>72 Plugin Directories"]
        ToolsDir["tools/<br/>Development Utilities"]
        Make["Makefile<br/>Build & Setup Targets"]
    end
    
    subgraph "Plugin Directory: Conductor"
        Cond["plugins/conductor/"]
        CondMeta[".claude-plugin/plugin.json"]
        CondCmds["commands/<br/>setup, implement, etc."]
        CondSkills["skills/<br/>context-driven-development"]
    end
    
    subgraph "Development Tools"
        YT["tools/yt-design-extractor.py<br/>Design Reference Tool"]
        Reqs["tools/requirements.txt<br/>Python Dependencies"]
    end
    
    MJ -.->|"Registers"| PluginsDir
    PluginsDir --> Cond
    Cond --> CondMeta
    Cond --> CondCmds
    Cond --> CondSkills
    ToolsDir --> YT
    ToolsDir --> Reqs
    Make --> ToolsDir
```

**Sources:** [plugins/conductor/.claude-plugin/plugin.json:1-10](), [Makefile:1-36](), [tools/yt-design-extractor.py:1-31]()

## Conductor: Context-Driven Development

The **Conductor** plugin transforms Claude Code into a project management tool by enforcing a structured workflow: **Context → Spec & Plan → Implement** [plugins/conductor/README.md:1-4](). It treats project context as a managed artifact alongside code to establish a persistent, project-aware foundation for AI interactions [plugins/conductor/README.md:5-7]().

### Core Workflow Artifacts
When initialized via `/conductor:setup`, the plugin generates a `conductor/` directory to store project intelligence [plugins/conductor/README.md:28-34]():

| Artifact | Purpose | File Path |
| :--- | :--- | :--- |
| **Product Vision** | Defines "What" and "Why" (goals, users) | `conductor/product.md` |
| **Tech Stack** | Documents "With What" (languages, deps) | `conductor/tech-stack.md` |
| **Workflow** | Defines "How" (TDD, commit strategy) | `conductor/workflow.md` |
| **Track Registry** | Master list of all work units | `conductor/tracks.md` |
| **Track Assets** | Specific `spec.md` and `plan.md` per feature | `conductor/tracks/<id>/` |

For a deep dive into the command lifecycle and TDD enforcement, see [Conductor Plugin & Context-Driven Development](#11.1).

**Sources:** [plugins/conductor/README.md:35-54](), [plugins/conductor/templates/tracks.md:1-63]()

## Development Tools & Makefile

The repository includes a `Makefile` and a `tools/` directory to assist contributors in setting up their environment and extracting design context from external sources.

### Makefile Targets
The `Makefile` provides entry points for installing dependencies and running the `yt-design-extractor` utility [Makefile:10-27]().

```mermaid
graph LR
    subgraph "Setup Targets"
        Inst["make install<br/>Python deps"]
        OCR["make install-ocr<br/>System tools"]
        Deps["make deps<br/>Check environment"]
    end
    
    subgraph "Execution Targets"
        Run["make run<br/>Basic extraction"]
        Full["make run-full<br/>OCR + Colors + Scene"]
        Trans["make run-transcript<br/>Transcript + metadata only"]
    end
    
    Inst --> Run
    OCR --> Full
```

**Sources:** [Makefile:10-36]()

### YouTube Design Extractor
The `tools/yt-design-extractor.py` script allows developers to extract transcripts and keyframes from YouTube videos to produce structured markdown reference documents for agents [tools/yt-design-extractor.py:1-6](). It supports:
*   **OCR Engines**: Tesseract (default) or EasyOCR for stylized text [tools/yt-design-extractor.py:22-27]().
*   **Visual Analysis**: Color palette extraction via `ColorThief` [tools/yt-design-extractor.py:29-30]().
*   **Scene Detection**: Keyframe extraction at specific intervals [tools/yt-design-extractor.py:195-198]().

For detailed usage instructions and dependency requirements, see [Development Tools & Makefile](#11.2).

**Sources:** [Makefile:10-36](), [tools/yt-design-extractor.py:1-31](), [tools/requirements.txt:1-20]()

## Git & Repository Configuration

### Excluded Files (`.gitignore`)
The repository excludes local installation artifacts and environment-specific files to maintain a clean source.

*   **`.claude/`**: Local plugin installations and user-specific configurations.
*   **`yt-extract-*`**: Temporary directories created during design extraction [Makefile:119]().
*   **`venv/` / `.venv/`**: Python virtual environments for tool execution.

### Plugin Metadata (`plugin.json`)
Each plugin in the marketplace includes a `.claude-plugin/plugin.json` file defining its identity and versioning [plugins/conductor/.claude-plugin/plugin.json:1-10]().

```json
{
  "name": "conductor",
  "version": "1.2.1",
  "description": "Context-Driven Development plugin...",
  "author": { "name": "Seth Hobson" },
  "license": "Apache-2.0"
}
```

**Sources:** [plugins/conductor/.claude-plugin/plugin.json:1-10]()

---

# Page: Conductor Plugin & Context-Driven Development

# Conductor Plugin & Context-Driven Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/conductor/.claude-plugin/plugin.json](plugins/conductor/.claude-plugin/plugin.json)
- [plugins/conductor/README.md](plugins/conductor/README.md)
- [plugins/conductor/commands/implement.md](plugins/conductor/commands/implement.md)
- [plugins/conductor/commands/manage.md](plugins/conductor/commands/manage.md)
- [plugins/conductor/commands/new-track.md](plugins/conductor/commands/new-track.md)
- [plugins/conductor/commands/revert.md](plugins/conductor/commands/revert.md)
- [plugins/conductor/commands/setup.md](plugins/conductor/commands/setup.md)
- [plugins/conductor/commands/status.md](plugins/conductor/commands/status.md)
- [plugins/conductor/skills/context-driven-development/SKILL.md](plugins/conductor/skills/context-driven-development/SKILL.md)
- [plugins/conductor/skills/context-driven-development/references/artifact-templates.md](plugins/conductor/skills/context-driven-development/references/artifact-templates.md)
- [plugins/conductor/skills/track-management/SKILL.md](plugins/conductor/skills/track-management/SKILL.md)
- [plugins/conductor/skills/workflow-patterns/SKILL.md](plugins/conductor/skills/workflow-patterns/SKILL.md)
- [plugins/conductor/templates/tracks.md](plugins/conductor/templates/tracks.md)

</details>



The Conductor plugin transforms Claude Code into a structured project management and development tool by implementing **Context-Driven Development (CDD)** [plugins/conductor/.claude-plugin/plugin.json:4-5](). It enforces a rigorous workflow where project context and technical specifications are treated as managed artifacts alongside source code [plugins/conductor/README.md:7-12](). By maintaining a persistent foundation of product vision, technical decisions, and phased plans, Conductor ensures AI interactions remain consistent and aligned with project goals [plugins/conductor/skills/context-driven-development/SKILL.md:26-36]().

## Core Workflow: Context → Spec → Plan → Implement

Conductor operates on a four-phase lifecycle designed to minimize scope creep and ensure high-quality implementations through Test-Driven Development (TDD) [plugins/conductor/skills/context-driven-development/SKILL.md:37-45]().

1.  **Context Phase**: Establish or verify project context artifacts exist and are current [plugins/conductor/skills/context-driven-development/SKILL.md:41]().
2.  **Specification Phase**: Define requirements and acceptance criteria for work units [plugins/conductor/skills/context-driven-development/SKILL.md:42]().
3.  **Planning Phase**: Break specifications into phased, actionable tasks [plugins/conductor/skills/context-driven-development/SKILL.md:43]().
4.  **Implementation Phase**: Execute tasks following established workflow patterns [plugins/conductor/skills/context-driven-development/SKILL.md:44]().

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how high-level product requirements are decomposed into concrete code entities and git commits via the Conductor workflow.

**Requirement Decomposition Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["/conductor:setup"] --> B["conductor/product.md"]
        B --> C["/conductor:new-track"]
        C --> D["conductor/tracks/ID/spec.md"]
        D --> E["conductor/tracks/ID/plan.md"]
    end

    subgraph "Code Entity Space"
        E --> F["/conductor:implement"]
        F --> G["TDD: Red Phase (Tests)"]
        G --> H["TDD: Green Phase (Source)"]
        H --> I["TDD: Refactor Phase"]
        I --> J["Git Commit (Task)"]
        J --> K["Git Commit (Plan Update)"]
    end

    subgraph "State Persistence"
        L["conductor/tracks.md"] -.->|"Tracks Registry"| C
        M["conductor/tracks/ID/metadata.json"] -.->|"Progress State"| F
    end
```
Sources: [plugins/conductor/README.md:56-84](), [plugins/conductor/skills/context-driven-development/SKILL.md:37-45](), [plugins/conductor/commands/implement.md:78-159]()

---

## Project Initialization (`/conductor:setup`)

The setup process is an interactive Q&A session that initializes the `conductor/` directory [plugins/conductor/commands/setup.md:6-9](). It distinguishes between **Greenfield** (new) and **Brownfield** (existing) projects [plugins/conductor/commands/setup.md:16-19](). For brownfield projects, it analyzes existing files like `package.json` or `go.mod` to pre-populate the tech stack [plugins/conductor/commands/setup.md:128-133](). The setup state is persisted in `conductor/setup_state.json` to allow resuming interrupted setups [plugins/conductor/commands/setup.md:21-32]().

### Generated Directory Structure
The plugin maintains a standardized directory structure for all context artifacts:
*   `conductor/index.md`: Navigation hub [plugins/conductor/README.md:39]().
*   `conductor/product.md`: Vision, goals, and target users [plugins/conductor/README.md:40]().
*   `conductor/product-guidelines.md`: Standards & messaging [plugins/conductor/README.md:41]().
*   `conductor/tech-stack.md`: Languages, frameworks, and dependencies [plugins/conductor/README.md:42]().
*   `conductor/workflow.md`: TDD strictness, commit strategies, and quality gates [plugins/conductor/README.md:43]().
*   `conductor/tracks.md`: The master registry of all work units [plugins/conductor/README.md:44]().
*   `conductor/setup_state.json`: Resumable setup state [plugins/conductor/README.md:45]().
*   `conductor/code_styleguides/`: Language-specific conventions [plugins/conductor/README.md:46]().
*   `conductor/tracks/`: Directory for all track-related files [plugins/conductor/README.md:48]().
    *   `conductor/tracks/_archive/`: Archived tracks [plugins/conductor/README.md:49]().
    *   `conductor/tracks/<track-id>/`: Specific folder for each feature/bug [plugins/conductor/README.md:50]().
        *   `spec.md`: Requirements specification [plugins/conductor/README.md:51]().
        *   `plan.md`: Phased task breakdown [plugins/conductor/README.md:52]().
        *   `metadata.json`: Track metadata [plugins/conductor/README.md:53]().
        *   `index.md`: Track navigation [plugins/conductor/README.md:54]().

**Sources:** [plugins/conductor/README.md:37-54](), [plugins/conductor/commands/setup.md:278-327]()

---

## Track Lifecycle Management

A "Track" represents a discrete unit of work (feature, bug, chore, or refactor) [plugins/conductor/commands/new-track.md:6-8]().

### 1. Track Creation (`/conductor:new-track`)
The `/conductor:new-track` command initiates an interactive Q&A to gather requirements, generating a `spec.md` (requirements) and a `plan.md` (execution steps) [plugins/conductor/commands/new-track.md:36-218]().
*   **Track ID**: Generated in the format `{shortname}_{YYYYMMDD}` (e.g., `user-auth_20250115`, `nav-bug_20250115`) [plugins/conductor/commands/new-track.md:157-162](). Uniqueness is validated against `conductor/tracks.md` [plugins/conductor/commands/new-track.md:164-167]().
*   **Phased Planning**: Tasks are grouped into logical, independently verifiable phases (e.g., Setup/Foundation, Core Implementation, Integration, Polish) [plugins/conductor/commands/new-track.md:296-307](). Each phase includes a verification task [plugins/conductor/commands/new-track.md:300]().

### 2. Implementation & TDD Enforcement (`/conductor:implement`)
The `/conductor:implement` command executes tasks from a track's plan, following the workflow rules defined in `conductor/workflow.md` [plugins/conductor/commands/implement.md:6-9](). It enforces a strict TDD workflow if configured [plugins/conductor/commands/implement.md:96-129]().

**TDD Execution Loop (Red-Green-Refactor)**
```mermaid
sequenceDiagram
    participant P as "plan.md"
    participant C as "Conductor"
    participant T as "Test Suite"
    participant S as "Source Code"
    participant G as "Git"

    C->>P: "Read next [ ] Task"
    C->>P: "Mark Task as [~] In-Progress"
    Note over C, T: "RED PHASE"
    C->>T: "Write failing test"
    T-->>C: "Test Fails (Expected)"
    Note over C, S: "GREEN PHASE"
    C->>S: "Write minimal implementation"
    C->>T: "Run tests"
    T-->>C: "Test Passes"
    Note over C, S: "REFACTOR PHASE"
    C->>S: "Cleanup & Optimize"
    C->>T: "Run tests (Verification)"
    T-->>C: "Test Passes"
    C->>G: "Commit Implementation (Task Reference)"
    C->>P: "Mark Task as [x] Complete"
    C->>G: "Commit Plan Update"
```
Sources: [plugins/conductor/commands/implement.md:78-159](), [plugins/conductor/skills/workflow-patterns/SKILL.md:21-164]()

### 3. Progress Monitoring (`/conductor:status`)
The `/conductor:status` command aggregates data from `tracks.md`, individual `plan.md` files, and `metadata.json` to provide a project-wide dashboard [plugins/conductor/commands/status.md:21-63](). It calculates completion percentages and identifies blockers such as tasks marked with `BLOCKED:` or dependencies on incomplete tracks [plugins/conductor/commands/status.md:64-69, 123-130](). It can display either a full project overview or a detailed status for a single track [plugins/conductor/commands/status.md:72-203]().

---

## Semantic Reversion (`/conductor:revert`)

Unlike standard `git revert`, Conductor's `/conductor:revert` is **logical-unit aware** [plugins/conductor/commands/revert.md:6-8](). It uses git log grepping to identify all commits associated with a specific task, phase, or track [plugins/conductor/commands/revert.md:81-126](). Before execution, it displays a detailed execution plan, including commits to be reverted and affected files, requiring explicit user confirmation [plugins/conductor/commands/revert.md:128-171]().

| Target Level | Example Syntax | Scope of Revert |
| :--- | :--- | :--- |
| **Task** | `auth_20250115:task2.3` | Reverts only the commits for task 2.3 [plugins/conductor/commands/revert.md:54-57](). |
| **Phase** | `auth_20250115:phase2` | Reverts commits for phase N and all subsequent phases [plugins/conductor/commands/revert.md:49-52](). |
| **Track** | `auth_20250115` | Reverts every commit associated with the track ID [plugins/conductor/commands/revert.md:44-47](). |

**Implementation Detail**: Reverts are executed in reverse chronological order (newest first) using `git revert --no-edit` [plugins/conductor/commands/revert.md:174-185](). If a merge conflict occurs, the process halts immediately for manual intervention [plugins/conductor/commands/revert.md:197-220](). After successful git reverts, Conductor automatically updates the `plan.md` and `metadata.json` to reset the tasks to `[ ]` (Pending) [plugins/conductor/commands/revert.md:223-238]().

Sources: [plugins/conductor/commands/revert.md:38-58](), [plugins/conductor/commands/revert.md:172-194]()

---

## Track Lifecycle & Archiving (`/conductor:manage`)

The `/conductor:manage` command handles the complete lifecycle of tracks, offering operations like archiving, restoring, deleting, renaming, and cleaning up orphaned artifacts [plugins/conductor/commands/manage.md:6-8](). When invoked without arguments, it presents an interactive menu [plugins/conductor/commands/manage.md:39-85]().

*   **Archive (`--archive`)**: Moves completed track directories from `conductor/tracks/` to `conductor/tracks/_archive/` and updates `tracks.md` [plugins/conductor/commands/manage.md:176-178](). It verifies the track is completed before archiving, offering an override option [plugins/conductor/commands/manage.md:211-225](). Bulk archiving of completed tracks is also supported [plugins/conductor/commands/manage.md:229-231]().
*   **Restore (`--restore`)**: Moves an archived track back to the active `conductor/tracks/` directory and updates `tracks.md` [plugins/conductor/commands/manage.md:279-281]().
*   **Delete (`--delete`)**: Permanently removes a track's directory and all its associated files, requiring multiple confirmations due to its destructive nature [plugins/conductor/commands/manage.md:327-330, 350-352]().
*   **Rename (`--rename`)**: Changes a track ID, updating the directory name, `tracks.md`, and `metadata.json` [plugins/conductor/commands/manage.md:389-391]().
*   **Cleanup (`--cleanup`)**: Detects and offers to fix orphaned artifacts, such as track directories not listed in `tracks.md` or entries in `tracks.md` without corresponding directories [plugins/conductor/commands/manage.md:430-432]().

Sources: [plugins/conductor/commands/manage.md:22-35](), [plugins/conductor/commands/manage.md:107-111]()

---

## Key Technical Specifications

### Metadata Schema
Each track contains a `metadata.json` file to track state independently of the markdown files. This file is created during `new-track` [plugins/conductor/commands/new-track.md:338-344]() and updated during `implement` [plugins/conductor/commands/implement.md:155-158]() and `revert` [plugins/conductor/commands/revert.md:232-235]().
```json
{
  "id": "user-auth_20250115",
  "title": "User Authentication",
  "type": "feature",
  "status": "in_progress",
  "tasks": { "total": 12, "completed": 5 },
  "updated": "ISO_TIMESTAMP"
}
```

### Commit Strategy
Conductor enforces a specific commit pattern to enable its revert and status capabilities, as defined in `conductor/workflow.md` [plugins/conductor/commands/implement.md:138]().
1.  **Task Commit**: `git commit -m "{commit_prefix}: {task description} ({trackId})"` [plugins/conductor/commands/implement.md:141-143](). This commit includes the actual code changes for a task.
2.  **Plan Update Commit**: `git commit -m "chore: mark task X.Y complete ({trackId})"` [plugins/conductor/commands/implement.md:150-153](). This commit specifically updates the `plan.md` file to mark a task as complete.
3.  **Checkpoint Commit**: Created at phase completion after manual verification, summarizing the phase's work and verification status [plugins/conductor/skills/workflow-patterns/SKILL.md:225-242]().

Sources: [plugins/conductor/commands/implement.md:136-159](), [plugins/conductor/skills/workflow-patterns/SKILL.md:102-116]()

---

# Page: Development Tools & Makefile

# Development Tools & Makefile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [tools/requirements.txt](tools/requirements.txt)
- [tools/yt-design-extractor.py](tools/yt-design-extractor.py)

</details>



This page provides a technical reference for the utility scripts and build configurations used to maintain and extend the `agents` repository. It focuses on the `tools/` directory, specifically the `yt-design-extractor` utility, and the `Makefile` targets that orchestrate the development environment.

## Overview

The development environment is designed to be lightweight, relying on a `Makefile` for task automation and Python-based utilities for content extraction. The primary tool, `yt-design-extractor.py`, allows contributors to convert architectural and design concepts from video format into structured Markdown documents that can be ingested by the system's agents.

## Makefile Targets

The `Makefile` serves as the entry point for environment setup and tool execution. It manages system-level dependencies (like `ffmpeg` and `tesseract`) and Python packages.

### Setup Targets

| Target | Description | Implementation |
| :--- | :--- | :--- |
| `install-ocr` | Installs system dependencies (`tesseract-ocr`, `ffmpeg`) using the local package manager (`apt`, `brew`, or `dnf`). | [Makefile:42-53]() |
| `install` | Installs core Python dependencies from `tools/requirements.txt`. | [Makefile:39-40]() |
| `install-easyocr` | Installs the heavy-weight OCR stack (PyTorch + EasyOCR) for stylized text recognition. | [Makefile:55-59]() |
| `deps` | Performs a health check of the environment, verifying system tools and Python package versions. | [Makefile:60-76]() |

### Execution Targets

These targets wrap the `yt-design-extractor.py` script with various configurations.

*   **`run`**: Basic extraction of transcript and keyframes. [Makefile:85-91]()
*   **`run-full`**: Comprehensive extraction including OCR, color palette analysis, and scene detection. [Makefile:93-99]()
*   **`run-ocr`**: Focused extraction with OCR enabled for frame text analysis. [Makefile:101-107]()
*   **`run-transcript`**: Metadata and transcript extraction only (no video download). [Makefile:109-115]()

**Sources:** [Makefile:1-121]()

## YouTube Design Extractor (`yt-design-extractor.py`)

The `yt-design-extractor.py` is a specialized utility designed to bridge "Natural Language/Visual Space" (YouTube videos) to "Code Entity Space" (Markdown documentation). It automates the process of gathering architectural context from technical presentations.

### Data Flow Architecture

The following diagram illustrates how the script processes a video URL into a structured reference document.

**Title: YouTube Design Extractor Data Flow**
```mermaid
graph TD
    URL["YouTube URL"] --> METADATA["get_video_metadata (yt-dlp)"]
    URL --> TRANSCRIPT["get_transcript (youtube-transcript-api)"]
    URL --> DOWNLOAD["download_video (yt-dlp)"]
    
    DOWNLOAD --> FRAMES["extract_frames_interval (ffmpeg)"]
    
    subgraph "Processing Layer"
        FRAMES --> OCR["OCR Processing (Tesseract/EasyOCR)"]
        FRAMES --> COLORS["Color Analysis (ColorThief)"]
    end
    
    METADATA --> MD_GEN["Markdown Generation"]
    TRANSCRIPT --> MD_GEN
    OCR --> MD_GEN
    COLORS --> MD_GEN
    
    MD_GEN --> OUTPUT["Structured Markdown File"]
```
**Sources:** [tools/yt-design-extractor.py:84-231]()

### Key Functions and Implementation

*   **`extract_video_id(url)`**: Uses regex patterns to isolate the 11-character YouTube ID from various URL formats (shorts, embeds, standard). [tools/yt-design-extractor.py:84-98]()
*   **`get_video_metadata(url)`**: Executes `yt-dlp --dump-json` to retrieve video title, chapters, and description. [tools/yt-design-extractor.py:101-123]()
*   **`get_transcript(video_id)`**: Attempts to fetch the manual or auto-generated transcript. It gracefully degrades if transcripts are disabled for a specific video. [tools/yt-design-extractor.py:125-156]()
*   **`download_video(url, out_dir)`**: Downloads the video file, prioritizing 720p resolution to balance quality and processing speed. [tools/yt-design-extractor.py:163-193]()
*   **`extract_frames_interval(video_path, out_dir, interval)`**: Uses `ffmpeg` to capture frames at a specific interval (default 30s) for visual analysis. [tools/yt-design-extractor.py:195-231]()

### Component Integration (Natural Language to Code Entity)

The extractor transforms visual and auditory information into a format that the `agents` can use for context-driven development.

**Title: Concept to Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language / Visual Space"
        V_Title["Video Title/Chapters"]
        V_Audio["Spoken Transcript"]
        V_Visual["Whiteboard/Diagrams"]
    end

    subgraph "Code Entity Space (Markdown Reference)"
        E_Header["# Architecture Overview"]
        E_Context["## Contextual Details"]
        E_Frames["### Keyframe Reference"]
    end

    V_Title -->|Mapping| E_Header
    V_Audio -->|Mapping| E_Context
    V_Visual -->|OCR/Analysis| E_Frames
```
**Sources:** [tools/yt-design-extractor.py:2-31](), [tools/yt-design-extractor.py:140-152]()

## Dependencies

The tools rely on several core and optional libraries to perform complex analysis:

| Library | Role | Requirement Level |
| :--- | :--- | :--- |
| `yt-dlp` | Metadata and video retrieval. | Required [tools/requirements.txt:2]() |
| `youtube-transcript-api` | Transcript text extraction. | Required [tools/requirements.txt:3]() |
| `Pillow` | Image manipulation for OCR. | Required [tools/requirements.txt:4]() |
| `pytesseract` | Wrapper for Tesseract OCR engine. | Optional (OCR) [tools/requirements.txt:7]() |
| `colorthief` | Extracts dominant color palettes from frames. | Optional (Design) [tools/requirements.txt:10]() |
| `easyocr` | Deep-learning based OCR for stylized text. | Optional (High-quality) [tools/requirements.txt:18]() |

**Sources:** [tools/requirements.txt:1-22]()

## Development Environment Setup

To contribute to the repository and use these tools, follow this sequence:

1.  **System Tools**: Run `make install-ocr` to ensure `ffmpeg` (for frame extraction) and `tesseract` (for text recognition) are present. [Makefile:15]()
2.  **Python Environment**: Run `make install` to install the necessary libraries for metadata and transcript handling. [Makefile:16]()
3.  **Verification**: Run `make deps` to confirm all components are correctly linked and accessible. [Makefile:17]()

**Sources:** [Makefile:10-21]()

---

# Page: Glossary

# Glossary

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
- [plugins/block-no-verify/.claude-plugin/plugin.json](plugins/block-no-verify/.claude-plugin/plugin.json)
- [plugins/block-no-verify/commands/block-no-verify.md](plugins/block-no-verify/commands/block-no-verify.md)
- [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md](plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)
- [plugins/plugin-eval/src/plugin_eval/engine.py](plugins/plugin-eval/src/plugin_eval/engine.py)
- [plugins/plugin-eval/src/plugin_eval/layers/judge.py](plugins/plugin-eval/src/plugin_eval/layers/judge.py)
- [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py](plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py)
- [plugins/plugin-eval/tests/test_engine.py](plugins/plugin-eval/tests/test_engine.py)
- [plugins/plugin-eval/tests/test_judge.py](plugins/plugin-eval/tests/test_judge.py)
- [plugins/plugin-eval/tests/test_monte_carlo.py](plugins/plugin-eval/tests/test_monte_carlo.py)
- [plugins/protect-mcp/hooks/hooks.json](plugins/protect-mcp/hooks/hooks.json)
- [plugins/protect-mcp/test/run-tests.sh](plugins/protect-mcp/test/run-tests.sh)
- [plugins/review-agent-governance/.claude-plugin/plugin.json](plugins/review-agent-governance/.claude-plugin/plugin.json)
- [plugins/review-agent-governance/README.md](plugins/review-agent-governance/README.md)
- [plugins/review-agent-governance/agents/review-policy-author.md](plugins/review-agent-governance/agents/review-policy-author.md)
- [plugins/review-agent-governance/commands/approve-review.md](plugins/review-agent-governance/commands/approve-review.md)
- [plugins/review-agent-governance/commands/list-pending.md](plugins/review-agent-governance/commands/list-pending.md)
- [plugins/review-agent-governance/hooks/hooks.json](plugins/review-agent-governance/hooks/hooks.json)
- [plugins/review-agent-governance/policies/review-agent-governance.cedar](plugins/review-agent-governance/policies/review-agent-governance.cedar)
- [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md](plugins/review-agent-governance/skills/review-agent-setup/SKILL.md)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout the `claude-code-workflows` repository. It serves as a technical reference for engineers to understand the implementation details and data flow of the system's core components.

## Core Architecture Terms

### Plugin
A self-contained, granular unit of functionality. Each plugin is isolated with its own set of agents, commands, and skills [README.md:32-37](). Plugins are registered in the global `marketplace.json` [/.claude-plugin/marketplace.json:12-13]().

### Agent
A domain-specific AI persona defined by a markdown file. Agents are assigned to specific models (Opus, Sonnet, or Haiku) based on task complexity [README.md:3]().
*   **Implementation**: Defined in `agents/` directories within a plugin (e.g., `plugins/backend-development/agents/backend-architect.md`) [docs/agents.md:13]().
*   **Data Structure**: Represented by the `ParsedAgent` class [plugins/plugin-eval/src/plugin_eval/parser.py:37-48]().

### Skill
A modular knowledge package used to extend an agent's capabilities. Skills use **Progressive Disclosure** to minimize token usage by loading detailed information only when a specific trigger is met [README.md:38]().
*   **Structure**: Each skill resides in its own directory with a `SKILL.md` file and optional `references/` or `assets/` [plugins/plugin-eval/src/plugin_eval/parser.py:59-118]().
*   **Data Structure**: Represented by the `ParsedSkill` class [plugins/plugin-eval/src/plugin_eval/parser.py:14-34]().

### Orchestrator
A specialized agent or command designed to coordinate multiple "worker" agents to complete complex, multi-phase workflows [README.md:18]().
*   **Example**: `eval-orchestrator` coordinates the `eval-judge` agent and the Python CLI [plugins/plugin-eval/agents/eval-orchestrator.md:1-17]().

### Natural Language Space to Code Entity Mapping

The following diagram illustrates how conceptual terms in natural language map to specific code entities and file structures.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Install a Plugin'"]
        B["'Agent Expert'"]
        C["'Specialized Skill'"]
    end

    subgraph "Code Entity Space"
        A1["marketplace.json entry"]
        A2["plugin.json metadata"]
        B1["ParsedAgent Class"]
        B2["Agent Markdown File"]
        C1["ParsedSkill Class"]
        C2["SKILL.md + references/"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
**Sources**: [/.claude-plugin/marketplace.json:1-12](), [plugins/plugin-eval/src/plugin_eval/parser.py:14-48](), [README.md:84-101]()

---

## PluginEval Framework Terms

### Evaluation Layers
The three-tier pipeline used to certify plugin quality [README.md:142]().
1.  **Layer 1: Static Analysis**: Instant checks for structural completeness and anti-patterns [plugins/plugin-eval/src/plugin_eval/engine.py:76-78]().
2.  **Layer 2: LLM Judge**: Semantic evaluation of skill quality using Claude (typically Sonnet or Haiku) [plugins/plugin-eval/src/plugin_eval/layers/judge.py:119-124]().
3.  **Layer 3: Monte Carlo**: Statistical reliability testing via repeated simulated runs [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:105-110]().

### Anti-Pattern
A detectable flaw in plugin or skill design that results in a score penalty [README.md:145]().
*   **Implementation**: Penalties are applied during the composite score calculation in `StaticAnalyzer` [plugins/plugin-eval/src/plugin_eval/engine.py:9]().

### Composite Score
The final quality metric (0-100) calculated by blending scores from different layers using specific weights per dimension [plugins/plugin-eval/agents/eval-orchestrator.md:35-52]().

### Quality Dimensions
The 10 specific categories evaluated by PluginEval [plugins/plugin-eval/src/plugin_eval/engine.py:22-33]():
*   `triggering_accuracy`: Reliability of activation.
*   `orchestration_fitness`: How well it fits into multi-agent flows.
*   `progressive_disclosure`: Efficiency of knowledge loading.
*   `token_efficiency`: Minimal context usage.

**Evaluation Data Flow**
```mermaid
sequenceDiagram
    participant CLI as "plugin-eval CLI"
    participant Engine as "EvalEngine"
    participant Static as "StaticAnalyzer"
    participant Judge as "JudgeAnalyzer (Claude)"
    participant MC as "MonteCarloAnalyzer"

    CLI->>Engine: evaluate_skill(path)
    Engine->>Static: analyze_skill(ParsedSkill)
    Static-->>Engine: LayerResult (Static)
    
    Note over Engine: If depth >= Standard
    Engine->>Judge: assess_all(ParsedSkill)
    Judge-->>Engine: LayerResult (Judge)
    
    Note over Engine: If depth >= Deep
    Engine->>MC: run_simulations(n_runs)
    MC-->>Engine: LayerResult (Monte Carlo)
    
    Engine->>Engine: _build_composite(layers)
    Engine-->>CLI: PluginEvalResult
```
**Sources**: [plugins/plugin-eval/src/plugin_eval/engine.py:60-129](), [plugins/plugin-eval/src/plugin_eval/layers/judge.py:130-168](), [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:116-169]()

---

## Statistical Methods

### Wilson Score CI
A binomial proportion confidence interval used to determine the reliability of a skill's activation rate [plugins/plugin-eval/src/plugin_eval/stats.py:10-31]().

### Bootstrap CI
A method for estimating the confidence interval of a mean by resampling data with replacement. Used for quality scores in Monte Carlo simulations [plugins/plugin-eval/src/plugin_eval/stats.py:34-61]().

### Cohen's Kappa
A statistical measure of inter-rater agreement. Used to compare the consistency between different LLM judges [plugins/plugin-eval/src/plugin_eval/stats.py:94-111]().

### Coefficient of Variation (CV)
The ratio of the standard deviation to the mean. In PluginEval, a lower CV indicates higher consistency in a skill's output [plugins/plugin-eval/src/plugin_eval/stats.py:83-91]().

**Sources**: [plugins/plugin-eval/src/plugin_eval/stats.py:1-111](), [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:13-18]()

---

## Workflow & Tooling Terms

### Conductor
A plugin implementing **Context-Driven Development**. It manages the lifecycle of a feature through "tracks" (Context → Spec → Plan → Implement) [plugins/conductor/.claude-plugin/plugin.json:1-10]().

### Slash Commands
Explicit tools invoked by the user (e.g., `/eval`, `/plugin install`).
*   **Implementation**: Defined in `.md` files within a plugin's `commands/` directory [plugins/plugin-eval/commands/eval.md:1-4]().

### Four-Tier Model Strategy
The logic for assigning agents to specific Anthropic models [README.md:3]():
*   **Opus 4.6**: Complex reasoning, architecture, and system design.
*   **Sonnet 4.6**: General development, coding, and review tasks.
*   **Haiku 4.5**: Fast classification, synthetic data generation, and simple utilities.
*   **Inherit**: Uses the parent agent's model setting.

**Sources**: [README.md:3-9](), [docs/agents.md:11-22](), [plugins/conductor/.claude-plugin/plugin.json:4]()

---

## Governance and Security Hook Terminology

### PreToolUse Hook
A mechanism that allows custom logic to be executed *before* an AI agent's tool call. This hook can inspect the tool and its input, and either allow, warn, or block the execution [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:34-54]().
*   **Implementation**: Configured in `.claude/settings.json` under the `hooks.PreToolUse` array. Each entry specifies a `matcher` (e.g., "Bash", "Read") and a `command` to execute [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:43-54]().
*   **Exit Codes**: The hook's exit code determines the outcome: `0` (allow), `1` (warning, proceed), `2` (block) [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:66-71]().

### PostToolUse Hook
A mechanism that allows custom logic to be executed *after* an AI agent's tool call has completed. This is typically used for auditing, logging, or generating signed receipts [plugins/protect-mcp/hooks/hooks.json:14-23]().
*   **Implementation**: Configured in `.claude/settings.json` under the `hooks.PostToolUse` array, similar to `PreToolUse` hooks [plugins/protect-mcp/hooks/hooks.json:14-23]().

### Cedar
AWS's open-source authorization policy language. It is used to define fine-grained access control policies for AI agent actions [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:187]().
*   **Usage**: Policies are written in `.cedar` files (e.g., `review-governance.cedar`) and evaluated by the `protect-mcp` utility [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:37-40]().

### Ed25519
A high-performance elliptic curve digital signature algorithm (RFC 8032) used for cryptographically signing receipts of AI agent actions. This ensures the integrity and authenticity of audit trails [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:185]().

### Receipt Chain
A hash-chained sequence of cryptographically signed records (receipts) that document every AI agent action. Each receipt contains details about the tool call, its input, output, and a signature, linking it to the previous receipt to form an immutable audit trail [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:145-146]().
*   **Verification**: The chain can be verified offline using tools like `@veritasacta/verify` [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:106-108]().

### Approval Window
A temporary state, typically indicated by a flag file (e.g., `.review-approved`), that bypasses certain governance policies for a specific set of AI agent actions. This allows for human-in-the-loop approval of sensitive operations [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:60-62]().
*   **Management**: Opened by commands like `/approve-review` [plugins/review-agent-governance/commands/approve-review.md:1-2](), and closed by manually removing the flag file.

### `protect-mcp`
A utility (often invoked via `npx`) that evaluates Cedar policies against AI agent tool calls and generates Ed25519-signed receipts. It acts as the core enforcement and auditing component for agent governance [plugins/protect-mcp/hooks/hooks.json:9-10]().

**Governance Hook Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant ClaudeCode as "Claude Code Runtime"
    participant PreToolUseHook as "PreToolUse Hook (protect-mcp)"
    participant CedarPolicy as "Cedar Policy (e.g., review-governance.cedar)"
    participant ApprovalWindow as "Approval Window (.review-approved)"
    participant PostToolUseHook as "PostToolUse Hook (protect-mcp)"
    participant ReceiptChain as "Receipt Chain (review-receipts/)"

    Agent->>ClaudeCode: Proposes Tool Call (Tool, Input)
    ClaudeCode->>PreToolUseHook: Execute PreToolUse Hook
    PreToolUseHook->>ApprovalWindow: Check for Approval Flag
    alt Approval Flag Present
        ApprovalWindow-->>PreToolUseHook: Flag Found (Bypass Policy)
        PreToolUseHook-->>ClaudeCode: Exit 0 (Allow)
    else No Approval Flag
        ApprovalWindow-->>PreToolUseHook: Flag Not Found
        PreToolUseHook->>CedarPolicy: Evaluate Policy (Tool, Input)
        alt Policy Denies
            CedarPolicy-->>PreToolUseHook: Decision: Deny
            PreToolUseHook-->>ClaudeCode: Exit 2 (Block)
            ClaudeCode-->>Agent: Tool Call Blocked
        else Policy Permits
            CedarPolicy-->>PreToolUseHook: Decision: Permit
            PreToolUseHook-->>ClaudeCode: Exit 0 (Allow)
        end
    end
    
    opt If Allowed
        ClaudeCode->>ClaudeCode: Execute Tool (produces Output)
        ClaudeCode->>PostToolUseHook: Execute PostToolUse Hook
        PostToolUseHook->>ReceiptChain: Sign & Append Receipt (Tool, Input, Output)
        ReceiptChain-->>PostToolUseHook: Receipt Added
        PostToolUseHook-->>ClaudeCode: Hook Completed
        ClaudeCode-->>Agent: Tool Call Succeeded (Output)
    end
```
**Sources**: [plugins/protect-mcp/hooks/hooks.json:1-27](), [plugins/review-agent-governance/hooks/hooks.json:1-26](), [plugins/review-agent-governance/skills/review-agent-setup/SKILL.md:60-62](), [plugins/block-no-verify/skills/block-no-verify-hook/SKILL.md:34-54]()
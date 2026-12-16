<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 2 Core Concepts · fetched 2026-11-19 -->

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


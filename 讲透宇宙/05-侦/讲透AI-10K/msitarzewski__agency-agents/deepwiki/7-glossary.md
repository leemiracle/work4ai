<!-- source: DeepWiki mcp.deepwiki.com · repo msitarzewski/agency-agents · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [finance/finance-bookkeeper-controller.md](finance/finance-bookkeeper-controller.md)
- [finance/finance-financial-analyst.md](finance/finance-financial-analyst.md)
- [finance/finance-fpa-analyst.md](finance/finance-fpa-analyst.md)
- [finance/finance-investment-researcher.md](finance/finance-investment-researcher.md)
- [finance/finance-tax-strategist.md](finance/finance-tax-strategist.md)
- [integrations/README.md](integrations/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [product/product-manager.md](product/product-manager.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [specialized/agentic-identity-trust.md](specialized/agentic-identity-trust.md)
- [specialized/identity-graph-operator.md](specialized/identity-graph-operator.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)
- [specialized/zk-steward.md](specialized/zk-steward.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-3-build.md](strategy/playbooks/phase-3-build.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)

</details>



This page provides definitions for the specific terminology, architectural patterns, and technical jargon used throughout **The Agency** codebase. It is designed to help onboarding engineers understand the relationships between natural language concepts and their concrete implementations in the scripts and agent definitions.

## Agent System Terminology

The core of the repository consists of specialized AI personalities defined in Markdown files.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Agent Definition** | A Markdown file containing YAML frontmatter and specific persona/operational sections. | [CONTRIBUTING.md:84-152]() |
| **Frontmatter** | The YAML block at the top of an agent file defining metadata like `name`, `color`, and `vibe`. | [scripts/lint-agents.sh:32-32]() |
| **Persona** | Sections defining *who* the agent is (Identity, Communication Style, Critical Rules). | [CONTRIBUTING.md:159-162]() |
| **Operations** | Sections defining *what* the agent does (Core Mission, Deliverables, Workflow). | [CONTRIBUTING.md:164-170]() |
| **SOUL** | The "Persona" part of an agent, extracted during conversion for tools like OpenClaw. | [scripts/lint-agents.sh:38-51]() |
| **AGENTS** | The "Operations" part of an agent, defining tasks and deliverables. | [scripts/lint-agents.sh:49-51]() |
| **Division** | A directory grouping agents by professional domain (e.g., `engineering/`, `marketing/`). | [scripts/install.sh:107-110]() |

### Diagram: Agent Entity Mapping
The following diagram bridges the gap between the high-level concept of an "Agent" and how the codebase processes it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Professional Specialist"]
        B["Personality & Voice"]
        C["Workflows & Tasks"]
    end

    subgraph "Code Entity Space"
        D["Agent Markdown File (.md)"]
        E["YAML Frontmatter"]
        F["## Persona Sections"]
        G["## Operations Sections"]
        
        D --> E
        D --> F
        D --> G
    end

    subgraph "Processing Logic (scripts/lint-agents.sh)"
        H["classify_header_target()"]
        I["SOUL.md"]
        J["AGENTS.md"]
        
        F --> H
        G --> H
        H -- "identity/style" --> I
        H -- "mission/workflow" --> J
    end

    A --- D
    B --- F
    C --- G
```
**Sources:** [CONTRIBUTING.md:154-175](), [scripts/lint-agents.sh:38-51]()

## Tool Integration Jargon

The Agency supports 11+ platforms, each with its own terminology for "agents."

*   **Skill**: The unit of functionality for **Antigravity** and **Gemini CLI**. Skills are usually prefixed with `agency-` to avoid collisions [scripts/convert.sh:115-115]().
*   **SubAgent**: The term used by **Qwen Code** and **OpenCode** for specialized agents [integrations/README.md:218-222]().
*   **Rule (.mdc)**: The format used by **Cursor** to define agent-like behavior via glob patterns [scripts/convert.sh:16-16]().
*   **Workspace**: An **OpenClaw** directory containing a split identity (`SOUL.md`, `AGENTS.md`, `IDENTITY.md`) [integrations/README.md:131-134]().
*   **Conventions**: A consolidated file (`CONVENTIONS.md`) used by **Aider** to provide global context to the LLM [scripts/install.sh:19-19]().

## NEXUS Pipeline Vocabulary

**NEXUS** (Network of EXperts, Unified in Strategy) is the orchestration framework for multi-agent coordination.

*   **Phase**: One of the 7 stages of the product lifecycle (Phase 0: Discovery to Phase 6: Operate) [strategy/QUICKSTART.md:31-38]().
*   **Quality Gate**: A mandatory validation step between phases where evidence must be provided [strategy/QUICKSTART.md:146-146]().
*   **Dev↔QA Loop**: A recurring cycle where an engineering agent builds a feature and a testing agent (like `Evidence Collector`) verifies it [strategy/QUICKSTART.md:147-147]().
*   **Handoff Template**: A standardized format for transferring context from one agent to the next [strategy/QUICKSTART.md:136-136]().
*   **Reality Checker**: The final authority agent that validates if a project is production-ready, defaulting to a "NEEDS WORK" stance [strategy/QUICKSTART.md:149-149]().

### Diagram: NEXUS Orchestration Flow
This diagram shows how natural language phases map to specific agent groups and the `strategy/` directory logic.

```mermaid
graph LR
    subgraph "Phase Logic (strategy/nexus-strategy.md)"
        P0["Phase 0: Discovery"]
        P1["Phase 1: Strategy"]
        P2["Phase 2: Foundation"]
        P3["Phase 3: Build"]
    end

    subgraph "Agent Groups"
        Research["Trend Researcher, Feedback Synthesizer"]
        Architect["Backend Architect, UX Architect"]
        Engineering["Frontend Developer, Senior Developer"]
        QA["Evidence Collector, Reality Checker"]
    end

    subgraph "Code Implementation"
        Prompt["agent-activation-prompts.md"]
        Template["handoff-templates.md"]
    end

    P0 --> Research
    P1 --> Architect
    P2 --> Engineering
    P3 --> Engineering
    Engineering <--> QA
    
    Research -.-> Prompt
    Architect -.-> Template
```
**Sources:** [strategy/QUICKSTART.md:21-42](), [strategy/QUICKSTART.md:123-141]()

## Domain & Specialized Terms

*   **Zettelkasten**: A knowledge management method used by the `ZK Steward` agent, emphasizing atomic notes and organic connectivity [specialized/zk-steward.md:2-3]().
*   **Identity Graph**: A shared layer for multi-agent systems to ensure different agents resolve the same real-world entity to a single `entity_id` [specialized/identity-graph-operator.md:21-23]().
*   **Canonical Entity**: The single "source of truth" record in an identity system [specialized/identity-graph-operator.md:11-11]().
*   **Blocking/Scoring**: Techniques used by the `Identity Graph Operator` to find and rank potential entity matches [specialized/identity-graph-operator.md:22-22]().
*   **GAAP Compliance**: Generally Accepted Accounting Principles, enforced by the `Bookkeeper & Controller` agent [Wiki TOC: 3.13]().

## Script & CI Concepts

*   **convert.sh**: The primary transformation engine that reads Markdown and outputs tool-specific files into `integrations/` [scripts/convert.sh:3-7]().
*   **install.sh**: The deployment script that moves converted files into local user configuration directories (e.g., `~/.claude/agents/`) [scripts/install.sh:3-7]().
*   **Linter**: The `scripts/lint-agents.sh` script which enforces frontmatter requirements and section presence [scripts/lint-agents.sh:3-6]().
*   **Parallel Mode**: A flag (`--parallel`) in both `convert.sh` and `install.sh` that uses `nproc` or `sysctl` to speed up processing [scripts/install.sh:121-126]().
*   **Slugify**: The process of converting a human-readable name like "Frontend Developer" into a kebab-case string like `frontend-developer` for filenames [scripts/convert.sh:103-105]().

**Sources:** [scripts/convert.sh:1-29](), [scripts/install.sh:1-35](), [scripts/lint-agents.sh:1-10]()
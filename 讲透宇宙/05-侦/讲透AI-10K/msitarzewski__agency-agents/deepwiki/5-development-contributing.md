<!-- source: DeepWiki mcp.deepwiki.com · repo msitarzewski/agency-agents · page 5 Development & Contributing · fetched 2026-11-19 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh-CN.md](CONTRIBUTING_zh-CN.md)
- [product/product-manager.md](product/product-manager.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



This page serves as a high-level guide for contributors looking to expand or improve The Agency's collection of 150+ specialized AI agents. It covers the standards for agent creation, the structured file schema required for tool compatibility, and the workflow for submitting improvements.

---

## Contribution Overview

The Agency thrives on specialized expertise. Contributions are categorized into four primary paths:

| Path | Description |
|:---|:---|
| **New Agent Creation** | Developing a new specialist within an existing or new division. |
| **Agent Refinement** | Updating workflows, adding modern code patterns, or fixing documentation. |
| **Success Stories** | Sharing real-world case studies in [GitHub Discussions](https://github.com/msitarzewski/agency-agents/discussions). |
| **Issue Reporting** | Identifying bugs in agent behavior or tool integration via GitHub Issues. |

Sources: [CONTRIBUTING.md:27-79](), [CONTRIBUTING_zh-CN.md:24-65]()

---

## Agent Architecture & Standards

The repository uses a strict Markdown-based format that allows the `convert.sh` script to transform definitions into platform-specific files (e.g., Cursor `.mdc`, Windsurf `.windsurfrules`).

### The Two Semantic Groups
Agents are conceptually split into two groups to support workspace-aware tools like OpenClaw:
1.  **Persona (Who the agent is):** Identity, Communication Style, and Critical Rules.
2.  **Operations (What the agent does):** Core Mission, Deliverables, Workflow, and Metrics.

For a deep dive into every field, see **[Agent File Structure](#5.1)**.

### Bridging Concepts to Code
The following diagram illustrates how natural language design principles map to specific code entities and sections within an agent file.

**Conceptual Mapping: Design to Code**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P["Personality & Vibe"]
        E["Expertise & Domain"]
        M["Methodology"]
    end

    subgraph "Code Entity Space (Markdown/YAML)"
        YF["YAML Frontmatter\n(vibe, color, emoji)"]
        S1["## 🧠 Your Identity & Memory\n(Role & Experience)"]
        S3["## 🚨 Critical Rules\n(Constraints)"]
        S5["## 🔄 Your Workflow Process\n(Step-by-step)"]
    end

    P -.->|"Defines"| YF
    E -.->|"Populates"| S1
    E -.->|"Informs"| S3
    M -.->|"Structures"| S5
```
Sources: [CONTRIBUTING.md:154-175](), [specialized/specialized-workflow-architect.md:15-107]()

---

## Contribution Workflow

We follow a standard GitHub Fork-and-PR model. To ensure high quality, every PR is evaluated against the NEXUS lifecycle standards and the agent's internal logic.

### Process Summary
1.  **Discovery:** Identify a gap in the [Agent Catalog](#3) or an existing agent needing updates.
2.  **Implementation:** Create or edit the `.md` file in the appropriate division directory (e.g., `engineering/`, `marketing/`).
3.  **Validation:** Run local tests and ensure the agent follows the [Quality Standards](#5.3).
4.  **Submission:** Open a PR using the provided template.

For the step-by-step guide and Chinese-language instructions, see **[Contribution Workflow](#5.2)**.

**Workflow Entity Diagram**
```mermaid
flowchart LR
    subgraph "Contributor Workspace"
        F["fork"]
        B["git checkout -b"]
        A["agent.md"]
    end

    subgraph "Quality Gates"
        L["lint-agents.sh"]
        C["convert.sh"]
    end

    subgraph "Upstream"
        PR["Pull Request"]
        M["Main Branch"]
    end

    F --> B --> A
    A --> L
    L --> C
    C --> PR
    PR --> M
```
Sources: [CONTRIBUTING.md:201-219](), [CONTRIBUTING_zh-CN.md:178-212]()

---

## Quality & Validation

To maintain the "Senior Specialist" tier across 150+ agents, we enforce strict quality gates. Agents must not be generic "helpful assistants"; they must provide:
*   **Concrete Deliverables:** Actual code templates or document frameworks.
*   **Measurable Metrics:** Specific KPIs (e.g., "Page load < 2s").
*   **Proven Workflows:** Battle-tested, phased execution steps.

For details on automated linting and the `lint-agents.sh` rules, see **[Quality Standards](#5.3)**.

### Reference Implementations
When developing, refer to these "Gold Standard" agents for structure and tone:
*   **Engineering:** `engineering/engineering-frontend-developer.md`
*   **Marketing:** `marketing/marketing-reddit-community-builder.md`
*   **Product:** `product/product-manager.md`

Sources: [CONTRIBUTING.md:177-203](), [product/product-manager.md:10-140]()

---


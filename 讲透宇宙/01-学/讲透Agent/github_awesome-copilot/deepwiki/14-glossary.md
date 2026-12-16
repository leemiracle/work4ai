<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [agents/gem-browser-tester.agent.md](agents/gem-browser-tester.agent.md)
- [agents/gem-devops.agent.md](agents/gem-devops.agent.md)
- [agents/gem-documentation-writer.agent.md](agents/gem-documentation-writer.agent.md)
- [agents/gem-implementer.agent.md](agents/gem-implementer.agent.md)
- [agents/gem-orchestrator.agent.md](agents/gem-orchestrator.agent.md)
- [agents/gem-planner.agent.md](agents/gem-planner.agent.md)
- [agents/gem-researcher.agent.md](agents/gem-researcher.agent.md)
- [agents/gem-reviewer.agent.md](agents/gem-reviewer.agent.md)
- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [plugins/external.json](plugins/external.json)
- [plugins/gem-team/.github/plugin/plugin.json](plugins/gem-team/.github/plugin/plugin.json)
- [plugins/gem-team/README.md](plugins/gem-team/README.md)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `awesome-copilot` repository. It is intended to help onboarding engineers navigate the various customization primitives and architectural patterns used to extend GitHub Copilot.

## Core Resource Types

The repository is organized around several primary resource types that extend GitHub Copilot's capabilities.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent** | A specialized persona for Copilot Chat, defined via markdown with frontmatter specifying tools, models, and instructions. | [docs/README.agents.md:1-3]() |
| **Skill** | A self-contained folder containing a `SKILL.md` file and optional assets (scripts, templates) for repeatable tasks. | [docs/README.skills.md:3-5]() |
| **Instruction** | Persistent coding standards and guidelines that apply automatically based on file patterns (`applyTo`). | [docs/README.instructions.md:1-3]() |
| **Plugin** | A curated bundle of agents and skills distributed as a single unit via the marketplace. | [docs/README.plugins.md:1-3]() |
| **Hook** | Deterministic automation triggered by Copilot agent session lifecycle events (e.g., `preToolUse`). | [README.md:25-25]() |
| **Workflow** | AI-powered GitHub Actions (Agentic Workflows) written in markdown and compiled to YAML. | [README.md:26-26]() |
| **Canvas Extension** | Interactive UI experiences built with the Copilot SDK, typically using an `extension.mjs` entry point. | [extensions/signals-dashboard/extension.mjs:1-12]() |

**Sources:** [README.md:19-26](), [docs/README.agents.md:1-3](), [docs/README.skills.md:3-5](), [docs/README.instructions.md:1-3](), [docs/README.plugins.md:1-3](), [extensions/signals-dashboard/extension.mjs:1-12]()

---

## Architectural Concepts

### Model Context Protocol (MCP)
A standard protocol used by **Agents** to access external tools and data sources. Agents define required MCP servers in their frontmatter, and configuration is typically managed in `.vscode/mcp.json`.
*   **Source:** [docs/README.agents.md:14-18]()

### Directed Acyclic Graph (DAG) Plans
Used extensively in multi-agent systems like the **GEM Team**. A DAG plan decomposes a complex objective into atomic tasks with explicit dependencies, organized into execution "waves".
*   **Implementation:** Defined in `plan.yaml` files within `docs/plan/{plan_id}/`.
*   **Key Function:** `gem-planner` generates these plans.
*   **Source:** [agents/gem-planner.agent.md:17-17](), [agents/gem-planner.agent.md:145-191]()

### Context Envelope
A state-management pattern used by the GEM Team to maintain durable "facts", "patterns", and "decisions" across multi-agent sessions. It acts as the canonical execution context for subagents.
*   **File Path:** `docs/plan/{plan_id}/context_envelope.json`.
*   **Source:** [agents/gem-planner.agent.md:105-107](), [agents/gem-orchestrator.agent.md:118-121]()

### Workshop Pattern
A long-running multi-agent coordination system where agents operate at "Desks". State is managed through `journal.md` files and `.signals/` for live dashboard updates.
*   **Source:** [extensions/signals-dashboard/extension.mjs:1-4](), [extensions/signals-dashboard/extension.mjs:50-54]()

---

## Code Entity Mapping

The following diagrams bridge natural language concepts to specific code entities and file structures.

### Resource Discovery and Installation
This diagram shows how the system maps user-facing resource types to their underlying file representations and discovery mechanisms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInstall["'Install a Plugin'"]
        UserSkill["'Use a Skill'"]
    end

    subgraph "Code Entity Space"
        MarketplaceJSON[".github/plugin/marketplace.json"]
        ExternalJSON["plugins/external.json"]
        SkillMD["skills/{name}/SKILL.md"]
        AgentMD["agents/{name}.agent.md"]
    end

    UserInstall --> MarketplaceJSON
    MarketplaceJSON --> ExternalJSON
    UserSkill --> SkillMD
    UserSkill --> AgentMD
```
**Sources:** [.github/plugin/marketplace.json:1-12](), [plugins/external.json:1-10](), [docs/README.skills.md:13-15](), [docs/README.agents.md:10-12]()

### GEM Team Orchestration Flow
The GEM Team utilizes a "Primary" agent to delegate work to "Subagents" based on a strict phase-based workflow.

```mermaid
sequenceDiagram
    participant U as User
    participant O as gem-orchestrator
    participant P as gem-planner
    participant I as gem-implementer

    U->>O: Prompt (Objective)
    Note over O: Phase 0: Init & Clarify
    O->>P: Delegate (plan_id, objective)
    Note over P: Phase 2: Planning
    P-->>O: Return plan.yaml
    loop Phase 3: Execution Loop
        O->>I: Delegate Task (task_id, context)
        I-->>O: Task Result (JSON)
    end
    Note over O: Phase 4: Persist Learnings
    O->>U: Final Status Output
```
**Sources:** [agents/gem-orchestrator.agent.md:17-18](), [agents/gem-orchestrator.agent.md:63-126](), [agents/gem-planner.agent.md:117-137]()

---

## Technical Jargon & Abbreviations

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **CCA** | Copilot Coding Agent | The underlying engine that executes custom agents and instructions. [docs/README.agents.md:3-3]() |
| **ADR** | Architectural Decision Record | Structured documents capturing important design choices, often generated by agents. [docs/README.agents.md:30-30]() |
| **ASI** | Agentic Security Initiative | OWASP standards for AI agent security risks (Top 10). [docs/README.skills.md:38-38]() |
| **MCP** | Model Context Protocol | Protocol for connecting LLMs to external tools. [docs/README.agents.md:14-14]() |
| **TTL** | Time To Live | Used in canvas extensions for stashing session data (e.g., 48hr hold). [extensions/signals-dashboard/extension.mjs:15-15]() |

---

## Directory Conventions

| Path | Purpose |
| :--- | :--- |
| `agents/` | Contains `*.agent.md` files defining custom personas. |
| `instructions/` | Contains `*.instructions.md` files for coding standards. |
| `skills/` | Folders following the `agentskills.io` spec. |
| `plugins/` | Plugin manifests and bundled resources. |
| `extensions/` | Interactive canvas extensions (e.g., `signals-dashboard`). |
| `docs/plan/` | Runtime storage for GEM Team execution plans and context envelopes. |
| `desks/` | Workspace folders for independent agent sessions in the Workshop pattern. |

**Sources:** [docs/README.agents.md:1-3](), [docs/README.skills.md:1-3](), [docs/README.plugins.md:1-3](), [agents/gem-planner.agent.md:104-106](), [extensions/signals-dashboard/extension.mjs:3-4]()
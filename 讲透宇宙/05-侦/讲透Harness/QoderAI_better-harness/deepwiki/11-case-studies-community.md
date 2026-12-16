<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 11 Case Studies & Community · fetched 2026-11-13 -->

# Case Studies & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/browser-verify-loop-en.svg](assets/browser-verify-loop-en.svg)
- [case-studies/project-harness/browser-verify-loop.md](case-studies/project-harness/browser-verify-loop.md)
- [docs/adapters/README.md](docs/adapters/README.md)
- [docs/community.md](docs/community.md)
- [docs/glossary.md](docs/glossary.md)
- [scripts/coding-agent-practices/inventory.mjs](scripts/coding-agent-practices/inventory.mjs)
- [scripts/npm-package/verify-pack.mjs](scripts/npm-package/verify-pack.mjs)

</details>



The **Case Studies & Community** section bridges the core technical architecture with real-world application. It serves as a repository for validated patterns, maturity models, and a structured path for community members to extend the system. By documenting successful implementations and defining clear contribution boundaries, Better Harness ensures that the "Agent Work Loop" can be adapted to diverse project environments while maintaining architectural integrity.

## Case Studies

The `case-studies/` directory contains non-runtime reference material demonstrating how to apply Better Harness principles to specific scenarios. These examples are categorized into agent customization, factory readiness, and project-specific harness implementations.

### Agent-Customize Examples
These studies demonstrate how to configure AI agents using `AGENTS.md` and host-specific assets. Examples include "good" patterns for `AGENTS.md` and specialized bug-diagnosis skills that leverage external configurations like `openai.yaml`.
*   **Key Entity:** `case-studies/agent-customize/` [docs/community.md:39-39]()
*   **Purpose:** Provide a baseline for "Software Fluency" at the L3-L4 levels.

### Factory Readiness Model
This case study outlines the transition from ad-hoc agent usage to a "factory" model where agents operate within structured pipelines. It focuses on the "Operationalize" and "Optimize" support tracks.
*   **Key Entity:** `case-studies/factory/` [scripts/npm-package/verify-pack.mjs:149-149]()

### Project-Harness Examples
Complete examples of project harnesses, including `DESIGN.md` contracts and artifact examples that satisfy the "Project Capability" requirements of the Agent Work Loop. A primary example is the **Browser Verify Loop**, which provides a repeatable cycle for verifying browser journeys through isolated execution and multi-layered evidence collection (UI, Network, Console, and Persisted State) [case-studies/project-harness/browser-verify-loop.md:12-17]().

For detailed breakdowns of these examples, including the four-plane verification model, see [Case Studies](#11.1).

**Sources:**
- [case-studies/project-harness/browser-verify-loop.md:1-120]()
- [docs/community.md:39-39]()
- [scripts/npm-package/verify-pack.mjs:149-149]()

---

## Community Extensibility

Better Harness is designed with a "Thin Host, Thick Core" philosophy. Community members can extend the system across multiple surfaces, ranging from documentation-only guidance to executable analysis capabilities.

### Contribution Surfaces
The system defines specific "Canonical Owners" for different types of contributions to prevent architectural drift.

| Surface | Canonical Owner | Activation Path |
| :--- | :--- | :--- |
| **Shared Workflow** | `skills/<skill>/` | Triggered by host skill loader [docs/community.md:29-29]() |
| **Guidance** | `references/` | Loaded during task execution [docs/community.md:30-30]() |
| **Maturity Model** | `models/` | Selectable via `models/routing.md` [docs/community.md:31-31]() |
| **Executable Capability** | `scripts/<capability>/` | Called by skills/hooks [docs/community.md:33-33]() |
| **Host Adapter** | `scripts/<cap>/platforms/` | Host-specific evidence collection [docs/community.md:34-34]() |
| **Lifecycle Hook** | `hooks/git-scripts/` | Installed via `hooks.json.template` [docs/community.md:35-35]() |

### Contribution Workflow
All contributions must follow the **Technical Honesty** commitment.
1.  **Guidance/Styles:** These are the lowest-friction entry points, requiring only Markdown changes in `references/` or `templates/style/` [docs/community.md:8-13]().
2.  **Executable Behavior:** Requires tests, fixtures, and adherence to the CLI contract in `scripts/` [docs/community.md:33-33]().
3.  **Host Adapters:** Adding a new coding agent host requires defining shell, configured-asset, and session evidence claims [docs/adapters/README.md:11-15]().

For the full extensibility matrix and validation requirements, see [Community Extensibility Guide](#11.2).

**Sources:**
- [docs/community.md:1-40]()
- [docs/adapters/README.md:1-45]()

---

## Mapping Natural Language to Code Entities

The following diagrams illustrate how community-contributed concepts map to specific files and directories.

### Workflow & Guidance Mapping
This diagram shows how a user's intent to "add a skill" or "provide guidance" translates into the directory structure.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["'I want to add a new workflow'"] -- "Intent" --> ["SkillContract"]
        ["'I want to add guidance for a tool'"] -- "Intent" --> ["GuidanceDoc"]
    end

    subgraph "CodeEntitySpace"
        ["SkillContract"] --> ["skills/new-skill/SKILL.md"]
        ["GuidanceDoc"] --> ["references/tool-guidance.md"]
        ["skills/new-skill/SKILL.md"] -.-> ["skills/new-skill/references/"]
    end
```
**Sources:** [docs/community.md:8-10](), [docs/community.md:29-30]()

### Capability & Adapter Mapping
This diagram shows how adding a new analysis capability or supporting a new AI host maps to the `scripts/` architecture.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["'I want to analyze a new metric'"] -- "Extension" --> ["CapabilityCLI"]
        ["'I want to support a new AI IDE'"] -- "Extension" --> ["PlatformAdapter"]
    end

    subgraph "CodeEntitySpace"
        ["CapabilityCLI"] --> ["scripts/new-analysis-capability/cli.mjs"]
        ["PlatformAdapter"] --> ["scripts/session-analysis/platforms/new-host.mjs"]
        ["PlatformAdapter"] --> ["docs/adapters/README.md"]
    end
```
**Sources:** [docs/community.md:33-34](), [docs/adapters/README.md:11-20]()

---

## Community Governance

The project maintains strict standards for contributions to ensure the harness remains a reliable "Source of Truth" for agent evaluation.

*   **Host Adapter Matrix:** Centralizes the status of supported hosts (Claude Code, Codex, Qoder, etc.) and their specific capability claims [docs/adapters/README.md:34-45]().
*   **Inventory Logic:** The system uses `scripts/coding-agent-practices/inventory.mjs` to validate the presence of configured assets and memory settings across platforms [scripts/coding-agent-practices/inventory.mjs:17-30]().
*   **Owner Boundaries:** Changes must respect the ownership rules defined in the Architecture ADR to prevent "umbrella modules" [docs/community.md:44-54]().

**Sources:**
- [docs/community.md:1-75]()
- [docs/adapters/README.md:1-45]()
- [scripts/coding-agent-practices/inventory.mjs:1-186]()

---


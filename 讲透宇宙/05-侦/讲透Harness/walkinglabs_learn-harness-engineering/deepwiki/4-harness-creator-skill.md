<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/learn-harness-engineering · page 4 Harness Creator Skill · fetched 2026-11-13 -->

# Harness Creator Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/skills/index.md](docs/en/skills/index.md)
- [docs/zh/skills/index.md](docs/zh/skills/index.md)
- [skills/README-CN.md](skills/README-CN.md)
- [skills/README.md](skills/README.md)
- [skills/harness-creator/README.md](skills/harness-creator/README.md)
- [skills/harness-creator/SKILL.md](skills/harness-creator/SKILL.md)
- [skills/harness-creator/SKILL.md.en](skills/harness-creator/SKILL.md.en)
- [skills/harness-creator/metadata.json](skills/harness-creator/metadata.json)

</details>



The `harness-creator` skill is a production-grade, reusable package designed for AI coding agents (such as Claude Code, Cursor, and Windsurf) to help them scaffold, assess, and improve their own operating environments [docs/en/skills/index.md:5-7](). It encapsulates the methodology taught in this course into a self-contained prompt template and resource library that agents can load to perform specialized harness engineering tasks [docs/en/skills/index.md:3-4]().

### Purpose and Scope

The primary goal of the `harness-creator` skill is to bridge the gap between a "naked" agent and a reliable, production-ready autonomous worker. It provides the agent with the mental models and file templates necessary to manage its own context, state, and verification [skills/harness-creator/README.md:13-20]().

**Key Capabilities:**
*   **Scaffolding:** Generating `AGENTS.md`, feature lists, and verification workflows from scratch [skills/harness-creator/README.md:16]().
*   **Assessment:** Scoring existing harnesses against the five-subsystem framework to identify bottlenecks [skills/harness-creator/SKILL.md:98-109]().
*   **Continuity Design:** Implementing memory persistence and session handoff procedures to prevent "agent amnesia" [skills/harness-creator/README.md:18]().
*   **Benchmarking:** Quantifying the improvement in agent reliability after applying harness patterns [skills/harness-creator/SKILL.md:149-158]().

### Skill Architecture

The skill follows a standardized structure that allows for progressive disclosure, ensuring the agent is not overwhelmed with information until it is needed [skills/README.md:43-51]().

**Skill Component Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Improve agent reliability'"]
        B["'Create AGENTS.md'"]
        C["'Agent forgets context'"]
    end

    subgraph "Code Entity Space (harness-creator skill)"
        D["metadata.json (Triggers)"]
        E["SKILL.md (Entry Point)"]
        F["templates/ (Scaffolds)"]
        G["references/ (Knowledge Base)"]
        H["evals/ (Test Cases)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
```
Sources: [skills/harness-creator/metadata.json:19-43](), [skills/README.md:43-51]()

### The Five-Subsystem Framework

The `harness-creator` skill organizes all interventions around five core subsystems. When an agent assesses a project, it scores each of these from 1 to 5 to determine where the harness is failing [skills/harness-creator/SKILL.md:70-80]().

| Subsystem | Code Entities / Artifacts | Role |
| :--- | :--- | :--- |
| **Instructions** | `AGENTS.md`, `CLAUDE.md`, `docs/` | The "Recipe Shelf": Routing layer and progressive disclosure [skills/harness-creator/SKILL.md:74](). |
| **State** | `feature_list.json`, `progress.md` | The "Prep Station": Tracking what is done and what remains [skills/harness-creator/SKILL.md:75](). |
| **Verification** | `npm test`, `init.sh`, Type checks | The "Quality Check": Explicit commands the agent MUST run [skills/harness-creator/SKILL.md:76](). |
| **Scope** | `AGENTS.md` (Working Rules) | "Task Boundaries": One-feature-at-a-time policies [skills/harness-creator/SKILL.md:77](). |
| **Lifecycle** | `init.sh`, `session-handoff.md` | "Session Management": Clean-state and handoff procedures [skills/harness-creator/SKILL.md:78](). |

**Harness Evaluation Workflow**

```mermaid
graph LR
    node_start["User Request"] --> node_assess["SKILL.md: Phase 2 Assessment"]
    node_assess --> node_score["Score Subsystems (1-5)"]
    node_score --> node_bottleneck["Identify Bottleneck"]
    node_bottleneck --> node_design["SKILL.md: Phase 3 Design"]
    node_design --> node_impl["Generate Templates"]
    
    subgraph "Subsystem Entities"
        direction TB
        E1["Instructions: AGENTS.md"]
        E2["State: feature_list.json"]
        E3["Verification: init.sh"]
    end
    
    node_impl -.-> E1
    node_impl -.-> E2
    node_impl -.-> E3
```
Sources: [skills/harness-creator/SKILL.md:98-140](), [skills/harness-creator/README.md:22-30]()

### Reference Patterns and Templates

To support its engineering tasks, the skill bundles deep-dive documentation and copy-ready files. These are used by the agent to implement specific fixes (e.g., adding a Tool Registry if the agent is performing dangerous actions).

*   **Harness Patterns Reference:** Six technical guides covering advanced topics like JIT context loading, tool safety pipelines, and multi-agent researcher/implementer workflows. For details, see [Harness Patterns Reference](#4.1).
*   **Harness Templates:** Standardized file structures for `AGENTS.md`, `feature-list.json`, and `progress.md` that ensure consistency across different projects. For details, see [Harness Templates](#4.2).

### Development Methodology

The `harness-creator` was built using Anthropic's **skill-creator** methodology [docs/en/skills/index.md:44-46](). It includes a suite of five built-in evaluation test cases located in `evals/evals.json` to verify that the skill correctly scaffolds harnesses and identifies session continuity gaps [skills/harness-creator/README.md:112-121]().

Sources: [docs/en/skills/index.md:44-46](), [skills/harness-creator/README.md:112-121](), [skills/harness-creator/metadata.json:1-55]()

---


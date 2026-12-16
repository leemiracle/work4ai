<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md](docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/subagent-driven-development/SKILL.md](skills/subagent-driven-development/SKILL.md)
- [skills/subagent-driven-development/implementer-prompt.md](skills/subagent-driven-development/implementer-prompt.md)
- [skills/subagent-driven-development/re-review-prompt.md](skills/subagent-driven-development/re-review-prompt.md)
- [skills/subagent-driven-development/task-reviewer-prompt.md](skills/subagent-driven-development/task-reviewer-prompt.md)
- [skills/using-superpowers/SKILL.md](skills/using-superpowers/SKILL.md)
- [skills/using-superpowers/references/antigravity-tools.md](skills/using-superpowers/references/antigravity-tools.md)
- [skills/using-superpowers/references/claude-code-tools.md](skills/using-superpowers/references/claude-code-tools.md)
- [skills/using-superpowers/references/codex-tools.md](skills/using-superpowers/references/codex-tools.md)
- [skills/using-superpowers/references/gemini-tools.md](skills/using-superpowers/references/gemini-tools.md)
- [skills/using-superpowers/references/pi-tools.md](skills/using-superpowers/references/pi-tools.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the Superpowers system. It serves as a technical reference for onboarding engineers to understand the relationships between high-level workflow concepts and their underlying code implementations.

## Core System Terms

### Skill
A **Skill** is a modular, reusable unit of AI guidance. Unlike standard prompts, skills are structured documentation following a specific lifecycle (TDD for documentation) and are stored as `SKILL.md` files within the `skills/` directory [skills/subagent-driven-development/SKILL.md:1-4](). Each skill contains frontmatter for discovery and a body defining the process flow [skills/subagent-driven-development/SKILL.md:6-14]().

*   **Implementation:** Defined by the existence of a `SKILL.md` file in a subdirectory of `skills/` [skills/subagent-driven-development/SKILL.md:1-4]().
*   **Discovery:** The system uses the `description` field in the YAML frontmatter to determine when a skill is relevant to the current task [skills/subagent-driven-development/SKILL.md:3-3]().
Sources: [skills/subagent-driven-development/SKILL.md:1-14]()

### The 1% Rule (Mandatory Skill Check)
A core behavioral protocol requiring the AI agent to invoke a skill if there is even a "1% chance" it might apply. This is enforced by the `using-superpowers` meta-skill [skills/using-superpowers/SKILL.md:10-16]().

*   **Logic:** Enforced via the `using-superpowers` skill which establishes the hierarchy of instructions [skills/using-superpowers/SKILL.md:1-4]().
*   **Enforcement:** Agents must announce "Using [skill] to [purpose]" before proceeding [skills/using-superpowers/SKILL.md:20-25]().
Sources: [skills/using-superpowers/SKILL.md:1-25]()

### Subagent-Driven Development (SDD)
A workflow where a "controller" agent delegates individual tasks from an implementation plan to "fresh" subagents. Each subagent has an isolated context to prevent context pollution [skills/subagent-driven-development/SKILL.md:10-12]().

*   **Implementation:** Orchestrated via the `subagent-driven-development` skill [skills/subagent-driven-development/SKILL.md:6-8]().
*   **Plan-Scoped Workspace:** Each plan owns an isolated directory under `<repo-root>/.superpowers/sdd/` generated via `scripts/sdd-workspace` [skills/subagent-driven-development/SKILL.md:113-117]().
*   **Rulings:** Controllers are instructed to provide "Rulings" on ambiguities rather than stalling for human input, unless the action is destructive [skills/subagent-driven-development/SKILL.md:19-25]().
*   **Cost Optimization:** The per-task spec and quality reviews were merged into a single `task-reviewer-prompt.md` to reduce per-dispatch overhead [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:55-58]().
Sources: [skills/subagent-driven-development/SKILL.md:6-25](), [skills/subagent-driven-development/SKILL.md:113-117](), [docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:55-58]()

### Hard-Gate
A synchronization point in the workflow that prevents the agent from proceeding to the next phase without explicit user approval.

*   **Example:** The `brainstorming` skill ensures that brainstorming finds out "why you want the thing before proposing features" and ties approval to design and planning stages [README.md:38-43]().
Sources: [README.md:38-43]()

### Spec/Plan Self-Review
Inline self-review checklists used to catch placeholders and inconsistencies before human review.

*   **Brainstorming:** Brainstorming reflects intent back for correction and ties approval to design and planning stages [README.md:38-43]().
*   **Writing Plans:** Plans carry a Review Focus section to catch implied inputs or failure modes not covered by task tests [skills/writing-skills/SKILL.md:95-103]().
Sources: [README.md:38-43](), [skills/writing-skills/SKILL.md:95-103]()

---

## Technical Entities & Components

### Visual Companion
A browser-based tool offered during architectural brainstorming to visualize complex designs via local HTTP and WebSocket event streams.

*   **Implementation:** Operated via server lifecycle scripts (`start-server.sh`, `stop-server.sh`) and visual companion UI assets [skills/brainstorming/visual-companion.md:35-44]().
Sources: [skills/brainstorming/visual-companion.md:35-44]()

### Harness Adaptation Layer
The configuration and tool-mapping logic that allows the core skills library to run on multiple platforms like Claude Code, Codex, Gemini CLI, and Pi.

*   **Platform Specifics:** Platform specific features map generic tool concepts (such as agent dispatches and file operations) to harness-specific primitives using files in `references/` and `.claude-plugin/plugin.json` [skills/using-superpowers/SKILL.md:56-61](), [skills/using-superpowers/references/gemini-tools.md:5-21]().
*   **Version Management:** The plugin adaptation configuration specifies names, descriptions, and tool mappings across environments [skills/using-superpowers/references/gemini-tools.md:5-21]().
Sources: [skills/using-superpowers/SKILL.md:56-61](), [skills/using-superpowers/references/gemini-tools.md:5-21]()

### Session-Start Hook
A mechanism to inject the `using-superpowers` bootstrap at the beginning of a session across supported harnesses.

*   **Implementation:** Triggered via hooks configuration files (`hooks.json`, `plugin.yaml`, or native extension entrypoints).
Sources: [skills/using-superpowers/SKILL.md:1-4]()

---

## Conceptual Architecture Diagrams

### From Workflow Phase to Code Entity
This diagram maps the natural language phases of development to the specific skills and files that govern them.

Title: "Workflow Phase to Code Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Phase"
        P1["Idea/Design Phase"]
        P2["Task Decomposition"]
        P3["Implementation (SDD)"]
        P4["Implementation (Native/Inline)"]
        P5["Completion"]
    end

    subgraph "Code_Entity_Space_(Skills/Files)"
        S1["skills/brainstorming/SKILL.md"]
        S2["skills/writing-plans/SKILL.md"]
        S3["skills/subagent-driven-development/SKILL.md"]
        S4["skills/executing-plans/SKILL.md"]
        S5["skills/finishing-a-development-branch/SKILL.md"]
    end

    P1 -->|"Invokes"| S1
    P2 -->|"Invokes"| S2
    P3 -->|"Invokes"| S3
    P4 -->|"Invokes"| S4
    P5 -->|"Invokes"| S5

    S1 -.->|"Writes Spec"| SpecFile["docs/superpowers/specs/*.md"]
    S2 -.->|"Writes Plan"| PlanFile["docs/superpowers/plans/*.md"]
```
Sources: [README.md:38-43](), [skills/subagent-driven-development/SKILL.md:6-8]()

### Subagent Lifecycle and Review Flow
This diagram maps the logical "Review" concept to the specific prompt files and status codes used during Subagent-Driven Development.

Title: "SDD Review Logic to File Mapping"
```mermaid
graph TD
    subgraph "Logical_Flow"
        Task["Execute Task"]
        Review["Task Review"]
        Fix["Fix Round"]
        Final["Final Review"]
    end

    subgraph "Code_Entity_(Prompts/Tasks)"
        P_IMP["skills/subagent-driven-development/implementer-prompt.md"]
        P_REV["skills/subagent-driven-development/task-reviewer-prompt.md"]
        P_FIN["skills/subagent-driven-development/re-review-prompt.md"]
    end

    Task -->|"Uses"| P_IMP
    Review -->|"Uses"| P_REV
    Fix -->|"Uses"| P_FIN
    
    P_IMP -.->|"Reports Status"| S_DONE["Status: DONE"]
    P_IMP -.->|"Reports Status"| S_BLOCK["Status: BLOCKED"]
    P_REV -.->|"Reports Verdicts"| V_SPEC["Spec Compliance: Pass/Fail"]
    P_REV -.->|"Reports Verdicts"| V_QUAL["Code Quality: Pass/Fail"]
```
Sources: [skills/subagent-driven-development/SKILL.md:67-91](), [skills/subagent-driven-development/implementer-prompt.md:1-154](), [skills/subagent-driven-development/task-reviewer-prompt.md:1-153]()

---

## Table of Domain Abbreviations

| Abbreviation | Full Term | Definition | Code/Context |
| :--- | :--- | :--- | :--- |
| **SDD** | Subagent-Driven Development | Delegating plan tasks to isolated sub-processes with per-task review. | [skills/subagent-driven-development/SKILL.md:6-12]() |
| **TDD** | Test-Driven Development | The Red-Green-Refactor cycle applied to both code and skill documentation. | [skills/subagent-driven-development/implementer-prompt.md:133-135]() |
| **YAGNI** | You Aren't Gonna Need It | Avoiding over-engineering by building only what is explicitly requested. | [skills/subagent-driven-development/implementer-prompt.md:107-107]() |
| **DRY** | Don't Repeat Yourself | Reducing repetition in implementation plans and codebases. | [skills/subagent-driven-development/task-reviewer-prompt.md:120-120]() |
Sources: [skills/subagent-driven-development/SKILL.md:6-12](), [skills/subagent-driven-development/implementer-prompt.md:107-107](), [skills/subagent-driven-development/implementer-prompt.md:133-135](), [skills/subagent-driven-development/task-reviewer-prompt.md:120-120]()